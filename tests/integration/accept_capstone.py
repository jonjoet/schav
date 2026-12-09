#!/usr/bin/env python3
"""Assert the approved small fixture's output, identity and scheduling contracts."""
import csv
import gzip
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path


def table(path):
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))


def vcf(path):
    with gzip.open(path, "rt") as handle:
        text = handle.read()
    assert "#CHROM\t" in text, path
    return [line.split("\t") for line in text.splitlines() if not line.startswith("#")]


def sam(path):
    return [line.split("\t") for line in path.read_text().splitlines() if line and not line.startswith("@")]


def accept(root):
    results, expected = root / "results", json.loads((root / "fixtures/expected.json").read_text())
    final = results / "final_outputs"
    assert sorted(p.name for p in final.iterdir()) == sorted(expected["produced_groups"])
    assert not (results / "intermediates").exists()
    assert not any("crosstab" in p.name or p.name.startswith("reference.review") for p in results.rglob("*"))
    validation = json.loads((results / "pipeline_info/validation.json").read_text())
    assert validation["valid"] and validation["runnable"]
    selected = table(results / "summary/selection.tsv")
    assert any(r["group"] == "read_only" and r["reason"] == "unavailable_release" for r in selected)
    text = (root / "nextflow.log").read_text()
    assert "requested read operations unavailable in milestone 1" in text and "Completion:" in text
    trace = table(results / "pipeline_info/trace.tsv")
    assert trace[0]["name"].endswith("VALIDATE_INPUTS") and trace[0]["task_id"] == "1"
    jobs = Counter(r["name"].split(" (", 1)[0].rsplit(":", 1)[-1] for r in trace)
    for process, count in {"NUCDIFF": 3, "ALIGN_ASSEMBLY": 3, "MERGE_ASSEMBLY_BAMS": 1,
                           "ALIGN_DONORS": 7, "JBROWSE_BUNDLE": 3}.items():
        assert jobs[process] == count, (process, jobs)
    for row in trace:
        assert row["status"] == "COMPLETED" and row["exit"] == "0", row
        assert 1 <= int(row["cpus"]) <= 4 and 0 < int(row["memory"]) <= 4 * 1024**3, row
        assert 0 < int(row["time"]) <= 168 * 3600 * 1000, row

    compare = final / "compare/comparisons"
    for sample in ("A", "B", "C"):
        directory = compare / sample
        assert not list(directory.glob("*.bam*")) and not list(directory.glob("*.fasta*"))
        for frame in ("query", "reference"):
            rows = table(directory / f"{frame}.differences.tsv")
            assert len(rows) == (0 if sample == "C" else 1), (sample, frame, rows)
            for row in rows:
                owner = ["observed", sample] if frame == "query" else ["reference", "compare"]
                assert row["group"] == "compare" and row["sample"] == sample and row["frame"] == frame
                assert json.loads(row["coordinate_assembly"]) == owner
            for suffix in ("full", "structural", "filtered.full", "filtered.structural"):
                path = directory / f"{frame}.{suffix}.vcf.gz"
                records = vcf(path)
                assert Path(str(path) + ".tbi").is_file()
                if sample == "C":
                    assert not records
            full = vcf(directory / f"{frame}.full.vcf.gz")
            if sample == "A":
                assert full[0][1] == "6001"
                alleles = [expected["snp"]["reference"], expected["snp"]["observed"]]
                assert full[0][3:5] == (alleles if frame == "reference" else alleles[::-1])
                assert not vcf(directory / f"{frame}.structural.vcf.gz")
            elif sample == "B":
                assert rows[0]["vtype"] == "INS" and int(rows[0]["size"]) == 120
                assert len(vcf(directory / f"{frame}.structural.vcf.gz")) == 1
                if frame == "query":
                    assert [int(rows[0][c]) for c in ("start", "end")] == [9001, 9120]
                else:
                    assert full[0][1] == "9000"
        review = json.loads((directory / "query.review_summary.json").read_text())
        assert review["total_regions"] == (1 if sample == "B" else 0)
        if sample == "B":
            assert [int(x) for x in (directory / "query.review_regions.bed").read_text().split("\t")[1:3]] == [6000, 12120]
        assert (directory / "alignment.delta").is_file()

    manifest = table(compare / "assemblies.manifest.tsv")
    assert {r["sample"] for r in manifest} == {"A", "B", "C"}
    assert len({r["mapping_qname"] for r in manifest}) == 3
    records = sam(root / "bam-checks/compare/comparisons/assemblies.bam.sam")
    assert {r[0] for r in records} == {r["mapping_qname"] for r in manifest}
    assert {tag for r in records for tag in r[11:] if tag.startswith("RG:")} == {"RG:Z:rg_A", "RG:Z:rg_B", "RG:Z:rg_C"}
    assert {r[2] for r in records} == {"ref_chr"}

    targets = list(final.glob("*/donors/reference")) + list(final.glob("*/donors/observed/*"))
    assert len(targets) == 7
    required = {"full.bam", "full.bam.bai", "focused.bam", "focused.bam.bai", "full.placements.tsv",
                "focused.placements.tsv", "differences.tsv", "placement_inventory.json", "alignment_policy.json"}
    required |= {f"{mode}.placements.gff3{suffix}" for mode in ("full", "focused") for suffix in ("", ".gz", ".gz.tbi")}
    for target in targets:
        assert {p.name for p in target.iterdir()} == required, target
        focused, full = table(target / "focused.placements.tsv"), table(target / "full.placements.tsv")
        for name in ("full.placements.tsv", "focused.placements.tsv", "differences.tsv"):
            lines = (target / name).read_text().splitlines()
            for line in lines[1:]:
                json.loads(line.split("\t")[3])
        group = target.relative_to(final).parts[0]
        exact_id = "circle_exact" if group == "observed_donor" else "exact"
        exact = [r for r in full if r["donor_id"] == exact_id and r["start"] != ""]
        assert any([int(r["start"]), int(r["end"])] == [2000, 4000] for r in exact), target
        assert any(r["donor_id"] == exact_id and r["selected_for_focused_tracks"] == "true" for r in focused)
        if exact_id == "exact":
            assert any(r["donor_id"] == "absent" and r["selected_for_focused_tracks"] == "false" for r in focused)
            assert not any(r["donor_id"] == "absent" and r["start"] != "" for r in full), "incidental absent-donor alignment: inspect fixture assumption"
        selected_ids = {pid for row in focused if row["selected_for_focused_tracks"] == "true" for pid in json.loads(row["placement_ids"])}
        keys = {(r["donor_id"], r["sam_flag"], r["contig"], str(int(r["start"]) + 1), r["cigar"]) for r in full if r["placement_id"] in selected_ids}
        bam = sam(root / "bam-checks" / target.relative_to(final) / "focused.bam.sam")
        assert {(r[0], r[1], r[2], r[3], r[5]) for r in bam} == keys
        if target == final / "compare/donors/observed/A":
            assert any(r["donor_id"] == "changed" and r["selected_for_focused_tracks"] == "true" and int(r["difference_count"]) >= 1 for r in focused)
        if group != "compare":
            assert not (final / group / "comparisons").exists()

    for group in expected["produced_groups"]:
        bundle = final / group / f"{group}.jbrowse"
        content = json.loads((bundle / "manifest.json").read_text())
        for entry in content["files"]:
            path = bundle / entry["path"]
            assert path.is_file() and not path.is_symlink()
            assert hashlib.file_digest(path.open("rb"), "sha256").hexdigest() == entry["sha256"]
        assert not any(p.is_symlink() for p in bundle.rglob("*"))
        if group == "observed_donor":
            assert content["sample_order"] == ["circle_first", "circle_second"]
    report = dict(passed=True, jobs=dict(jobs), checks=["known_edits", "both_frames", "review", "empty_products",
        "sample_RG_QNAME", "donor_focus_membership", "ownership", "publication", "caps", "validation_first", "bundle_hashes"])
    (root / "acceptance.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    accept(Path(sys.argv[1]))
