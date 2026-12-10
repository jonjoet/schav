#!/usr/bin/env python3
"""Evaluate the single M2 capstone from retained native outputs, without remapping."""
import csv
import gzip
import json
from collections import Counter
from pathlib import Path
import re
import shlex
import sys

from accept_capstone import sam, table, vcf


def counts(path):
    with gzip.open(path, "rt") as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))


def fasta(path):
    result, name = {}, None
    for line in path.read_text().splitlines():
        if line.startswith(">"):
            name = line[1:].split()[0]
            result[name] = ""
        else:
            result[name] += line.strip().upper()
    return result


def fastq_names(path):
    lines = path.read_text().splitlines()
    return {lines[i][1:].split()[0]: lines[i + 1] for i in range(0, len(lines), 4)}


def check_packaging_links(work, final, trace):
    work_mount = f"{work}:{work}:ro"
    checked = Counter()
    for row in trace:
        name, _, tag = row["name"].partition(" (")
        process, group = name.rsplit(":", 1)[-1], tag.removesuffix(")")
        if process == "READ_PRODUCTS":
            work_reads, published_reads = "products", None
        elif process == "GROUP_PRODUCTS":
            work_reads, published_reads = "products/reads", final / group / "reads"
        elif process == "JBROWSE_BUNDLE":
            work_reads = f"{group}.jbrowse/data/reads"
            published_reads = final / group / work_reads
        else:
            continue
        tasks = list(work.glob(row["hash"] + "*"))
        assert len(tasks) == 1 and tasks[0].is_dir(), (row["name"], row["hash"], tasks)
        reads = tasks[0] / work_reads
        relative_bams = {p.relative_to(reads) for p in reads.rglob("*.bam")}
        if published_reads is None:
            frames = json.loads((reads / "read_evidence.json").read_text())["frames"]
            assert relative_bams == {Path(f"{frame}.bam") for frame in frames}, row["name"]
        else:
            wrapper = tasks[0] / ".command.run"
            docker_run = next((line for line in wrapper.read_text().splitlines() if line.lstrip().startswith("docker run ")), "")
            args = shlex.split(docker_run)
            assert ("-v", work_mount) in zip(args, args[1:]), (wrapper, work_mount)
            if process == "GROUP_PRODUCTS":
                assert "--pull=never" in args, wrapper
            assert relative_bams == {p.relative_to(published_reads) for p in published_reads.rglob("*.bam")}, row["name"]
        for relative in relative_bams:
            staged = reads / relative
            assert staged.is_symlink() and staged.is_file(), staged
            if published_reads is not None:
                published = published_reads / relative
                assert published.is_file() and not published.is_symlink(), published
            checked[process] += 1
    assert checked["GROUP_PRODUCTS"] and checked["JBROWSE_BUNDLE"], checked
    return dict(checked)


def accept(root):
    root = Path(root)
    results, fixtures = root / "results", root / "fixtures"
    expected = json.loads((fixtures / "expected.json").read_text())
    plan = json.loads((results / "pipeline_info/inputs.normalized.json").read_text())["plan"]
    final = results / "final_outputs"
    assert set(p.name for p in final.iterdir()) == set(expected["produced_groups"])
    selection = table(results / "summary/selection.tsv")
    assert any(row["reason"] == "unavailable_release" and row["operation"] == "read_freebayes" for row in selection)
    assert not any(row["reason"] == "unavailable_release" and row["operation"] in ("read_coverage", "read_composition") for row in selection)
    trace = table(results / "pipeline_info/trace.tsv")
    assert trace[0]["name"].endswith("VALIDATE_INPUTS") and trace[0]["task_id"] == "1"
    jobs = Counter(row["name"].split(" (", 1)[0].rsplit(":", 1)[-1] for row in trace)
    for process in ("ALIGN_READS", "READ_COVERAGE", "READ_PILEUP", "FRAME_COMPOSITION"):
        assert jobs[process] == expected["frame_jobs"], (process, jobs)
    for process in ("SELECT_READ_FRAMES", "INDEX_READ_COUNTS", "READ_BIGWIGS", "READ_PRODUCTS"):
        assert jobs[process] == expected["logical_jobs"], (process, jobs)
    assert jobs["PREPARE_READ_FRAME_FILES"] == expected["target_preparations"]
    assert jobs["INDEX_ROTATED_READ_FASTA"] == expected["rotated_indexes"]
    # shared_circle also has its default-on identical reference/own comparison.
    assert jobs["JBROWSE_BUNDLE"] == 4 and jobs["NUCDIFF"] == 2 and jobs["ALIGN_DONORS"] == 2
    for row in trace:
        assert row["status"] == "COMPLETED" and row["exit"] == "0", row
        assert 1 <= int(row["cpus"]) <= 4 and 0 < int(row["memory"]) <= 4 * 1024**3, row
        assert 0 < int(row["time"]) <= 168 * 3600 * 1000, row
    assert jobs["GROUP_PRODUCTS"] == len(expected["produced_groups"])
    linked_bams = check_packaging_links(root / "work", final, trace)
    assert linked_bams["READ_PRODUCTS"] == expected["frame_jobs"], linked_bams
    selected_keys = {(r["group"], r["sample"], r["read_input"], r["target"]) for r in selection
                     if r["operation"] == "read_composition" and r["selection"] == "selected"}
    assert len(selected_keys) == expected["logical_jobs"]
    paths = list(final.glob("*/reads/*/*/*/read_evidence.json"))
    assert {tuple(p.relative_to(final).parts[i] for i in (0, 2, 3, 4)) for p in paths} == selected_keys
    samples = {sample["sample"]: sample for sample in plan["samples"]}
    groups = {group["group"]: group for group in plan["groups"]}
    long_rows = []
    for path in paths:
        report = json.loads(path.read_text())
        meta, directory = report["identity"], path.parent
        key = tuple(meta[field] for field in ("group", "sample", "read_input", "target"))
        assert key in selected_keys
        target = groups[meta["group"]]["reference"] if meta["target"] == "reference" else samples[meta["sample"]]["assembly"]
        assert meta["assembly_key"] == target["assembly_key"]
        sequence = fasta(Path(plan["files"][target["fasta_id"]]["source"]))
        read = next(r for r in samples[meta["sample"]]["read_inputs"] if r["read_input"] == meta["read_input"])
        input_names = fastq_names(Path(plan["files"][read["file_id"]]["source"]))
        actual = counts(directory / "composition.counts.tsv.gz")
        assert [(r["#contig"], int(r["pos"])) for r in actual] == [(name, pos) for name, bases in sequence.items() for pos in range(1, len(bases) + 1)]
        diagnostics = results / "intermediates" / meta["group"] / "reads" / meta["sample"] / meta["read_input"] / meta["target"]
        frame_counts = {frame: {(r["#contig"], int(r["pos"])): r for r in counts(diagnostics / frame / "counts.tsv.gz")} for frame in report["frames"]}
        for row in actual:
            name, pos = row["#contig"], int(row["pos"]) - 1
            length = len(sequence[name])
            original = target["topology"] == "linear" or length // 4 <= pos < (3 * length) // 4
            owner = "original" if original else "rotated"
            frame_pos = pos if original else (pos - length // 2) % length
            expected_row = frame_counts[owner][name, frame_pos + 1]
            assert row["source_frame"] == owner and row["ref"] == sequence[name][pos]
            assert all(value == expected_row[column] for column, value in row.items() if column != "pos"), (key, name, pos)
        by_position = {(r["#contig"], int(r["pos"])): r for r in actual}
        if meta["read_input"] == "ont_simple":
            for site in expected["mapper"]["sites"]:
                if site["contig"] in sequence:
                    row = by_position[site["contig"], site["position"]]
                    assert row["acgt_depth"] == "3" and abs(float(row["ref_fraction"]) - 2 / 3) < 1e-10, (key, site, row)
        if meta["read_input"] == "illumina_single":
            for name in sequence:
                assert by_position[name, 1551]["acgt_depth"] == "1" and by_position[name, 1551]["ref_fraction"] == "1"
        if meta["read_input"] == "paired":
            for name in sequence:
                for pos in range(2101, 2151):
                    assert by_position[name, pos]["acgt_depth"] == "1" and by_position[name, pos]["ref_fraction"] == "1"
        for required in ("original.bam", "original.bam.bai", "frames.tsv", "coverage.bw", "composition.depth.bw", "composition.counts.tsv.gz.tbi"):
            assert (directory / required).stat().st_size > 0, (key, required)
        for frame in report["frames"]:
            records = sam(root / "bam-checks" / directory.relative_to(final) / f"{frame}.bam.sam")
            assert {r[0] for r in records} == set(input_names), (key, frame)
            assert {r[2] for r in records if not int(r[1]) & 4} <= set(sequence)
            if meta["read_input"] == "paired":
                assert {r[0] for r in records if int(r[1]) & 64} == set(input_names)
                assert {r[0] for r in records if int(r[1]) & 128} == set(input_names)
            for name, bases in input_names.items():
                assert any(r[0] == name and len(r[9]) == len(bases) for r in records), (key, frame, name, "full query sequence lost")
            if meta["read_input"] == "ont_long":
                for name, bases in input_names.items():
                    native = [r for r in records if r[0] == name]
                    mapped = [r for r in native if not int(r[1]) & 4]
                    clips = lambda code: ",".join(str(sum(int(size) for size, op in re.findall(r"(\d+)([MIDNSHP=X])", r[5]) if op == code)) for r in native)
                    long_rows.append(dict(group=meta["group"], sample=meta["sample"], read_input=meta["read_input"], target=meta["target"], frame=frame,
                        read=name, input_length=len(bases), nominal_traversals=len(bases) / 4096,
                        nominal_origin_segments=(3500 + len(bases) - 1) // 4096 + 1, mapped_passage_records=len(mapped),
                        primary_records=sum(not int(r[1]) & (4 | 256 | 2048) for r in native),
                        supplementary_records=sum(bool(int(r[1]) & 2048) for r in native), secondary_records=sum(bool(int(r[1]) & 256) for r in native),
                        cigars=",".join(r[5] for r in native), soft_clips=clips("S"), hard_clips=clips("H"),
                        native_sequence_lengths=",".join(str(len(r[9])) for r in native),
                        limitation="mapped passage records are native alignments, not independent molecules or guaranteed nominal traversals"))
        for stage in report["provenance"]:
            assert all(tool["version"] and "__" not in tool["version"] for tool in stage["tools"])
    assert len(long_rows) == 16
    with (root / "long-read-observations.tsv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(long_rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader(); writer.writerows(long_rows)
    coexist = final / "coexist/comparisons/A"
    assert vcf(coexist / "reference.full.vcf.gz")[0][1] == "6001"
    assert vcf(coexist / "query.full.vcf.gz")[0][3:5] == [expected["m1"]["snp"]["observed"], expected["m1"]["snp"]["reference"]]
    for group in expected["produced_groups"]:
        bundle = final / group / f"{group}.jbrowse"
        manifest = json.loads((bundle / "manifest.json").read_text())
        assert manifest["sample_order"] == expected["sample_order"][group]
        assert not manifest["bundle_rotated_reads"]
        assert not any(file["origin_frame"] == "rotated" for file in manifest["files"])
        assert not any(p.is_symlink() for p in (final / group).rglob("*"))
    result = dict(passed=True, jobs=dict(jobs), logical_read_products=len(paths), work_bam_symlinks=linked_bams,
        checks=["full_BAMs", "packaging_work_root_mounts", "known_counts", "all_positions", "owning_frame_rows",
        "native_overlap_integration", "group_coordinates", "read_only_bundles", "M1_coexistence", "caps", "long_read_observations"])
    (root / "acceptance.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    accept(Path(sys.argv[1]))
