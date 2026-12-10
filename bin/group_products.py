#!/usr/bin/env python3
"""Publish explicit group evidence and create a source-free bundle input inventory."""
import argparse
import json
import os
from pathlib import Path


def assembly_directory(meta):
    if meta["owner_kind"] == "observed":
        return "observed/" + meta["sample"]
    return "donors" if meta["owner_kind"] == "donor" else "reference"


def copy_annotations(files, destination, prefix):
    for source, suffix in zip(files, ("annotation.source.gff3", "annotation.gff3.gz", "annotation.gff3.gz.tbi")):
        link_payload(source, destination / (prefix + suffix))


def read_key(meta):
    return tuple(meta[field] for field in ("group", "sample", "read_input", "target"))


def link_payload(source, destination):
    source = Path(source).resolve(strict=True)
    if not source.is_file():
        raise ValueError(f"payload is not a regular file: {source}")
    os.symlink(source, destination)


def link_tree(source, destination, *, dirs_exist_ok=False):
    if destination.is_symlink():
        raise FileExistsError(f"payload directory is a symlink: {destination}")
    destination.mkdir(exist_ok=dirs_exist_ok)
    for entry in source.iterdir():
        output = destination / entry.name
        if entry.is_dir():
            link_tree(entry, output, dirs_exist_ok=dirs_exist_ok)
        else:
            link_payload(entry, output)


def build_group(job, root=Path(".")):
    root = Path(root)
    products, assets = root / "products", root / "bundle_assets"
    products.mkdir()
    assets.mkdir()
    manifest = dict(schema_version=1, group=job["group"], sample_order=job["sample_order"], options=job["options"],
                    assemblies=[], comparisons=[], donors=[], reads=[], summary=None)
    for comp in job["comparisons"]:
        sample = comp["meta"]["sample"]
        destination = products / "comparisons" / sample
        destination.parent.mkdir(exist_ok=True)
        link_tree(root / comp["directory"], destination)
        manifest["comparisons"].append(dict(meta=comp["meta"], directory="data/comparisons/" + sample))
    for summary in job["summaries"]:
        destination = products / "comparisons"
        link_tree(root / summary["directory"], destination, dirs_exist_ok=True)
        manifest["summary"] = "data/comparisons"
    for donor in job["donors"]:
        meta = donor["meta"]
        relative = "reference" if meta["target"] == "reference" else "observed/" + meta["sample"]
        destination = products / "donors" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        link_tree(root / donor["directory"], destination)
        manifest["donors"].append(dict(meta=meta, directory="data/donors/" + relative))
    seen_reads = set()
    for read in job.get("reads", []):
        meta = read["meta"]
        key = read_key(meta)
        if meta["group"] != job["group"] or meta["target"] not in ("reference", "observed") or key in seen_reads:
            raise ValueError(f"invalid/duplicate read product identity: {key}")
        seen_reads.add(key)
        relative = "/".join((meta["sample"], meta["read_input"], meta["target"]))
        destination = products / "reads" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        link_tree(root / read["directory"], destination)
        analysis = json.loads((destination / "read_evidence.json").read_text())
        if read_key(analysis["identity"]) != key:
            raise ValueError(f"read product metadata identity differs: {key}")
        manifest["reads"].append(dict(meta=meta, directory="data/reads/" + relative,
            **{field: analysis[field] for field in ("enabled_consumers", "metrics", "frames", "coverage_policy", "composition_policy")}))
    for assembly in job["assemblies"]:
        meta = assembly["meta"]
        annotations = [root / path for path in assembly["annotation_files"]]
        if meta["owner_kind"] == "donor" and job["donors"]:
            destination = products / "donors"
            link_payload(root / assembly["fasta"], destination / "donors.fasta")
            link_payload(root / assembly["fai"], destination / "donors.fasta.fai")
            copy_annotations(annotations, destination, "donors.")
        if meta["owner_kind"] == "reference":
            destination, prefix = products / "comparisons", "reference."
        else:
            destination, prefix = products / "comparisons" / meta["sample"], "query."
        if meta["owner_kind"] != "donor" and destination.is_dir():
            copy_annotations(annotations, destination, prefix)
        if job["options"]["jbrowse_bundle"]:
            relative = "data/assemblies/" + assembly_directory(meta)
            destination = assets / relative
            destination.mkdir(parents=True)
            link_payload(root / assembly["fasta"], destination / "sequence.fasta")
            link_payload(root / assembly["fai"], destination / "sequence.fasta.fai")
            copy_annotations(annotations, destination, "")
            manifest["assemblies"].append(dict(meta=meta, directory=relative, has_annotation=bool(annotations)))
    if job["options"]["jbrowse_bundle"] and job["options"].get("bundle_rotated_reads", False):
        seen = set()
        for entry, read in zip(manifest["reads"], job.get("reads", [])):
            meta = entry["meta"]
            key = json.dumps(meta["assembly_key"])
            if "rotated" not in entry["frames"] or key in seen:
                continue
            seen.add(key)
            relative = "data/assemblies/rotated/" + ("reference" if meta["target"] == "reference" else "observed/" + meta["sample"])
            destination = assets / relative
            destination.mkdir(parents=True)
            source = root / read["directory"]
            link_payload(source / "rotated.fasta", destination / "sequence.fasta")
            link_payload(source / "rotated.fasta.fai", destination / "sequence.fasta.fai")
            coordinate = ["rotated", meta["assembly_key"]]
            rotated = dict(owner_kind="rotated", group=job["group"], sample=meta["sample"] if meta["target"] == "observed" else "",
                target=meta["target"], source_assembly_key=meta["assembly_key"], assembly_key=coordinate,
                coordinate_assembly=json.dumps(coordinate, separators=(",", ":")), origin_frame="rotated", contigs=meta["contigs"])
            manifest["assemblies"].append(dict(meta=rotated, directory=relative, has_annotation=False))
    expected = job["selected_analyses"]
    for selected in expected:
        operation, sample = selected["operation"], selected["sample"]
        present = True
        if operation == "assembly_comparison":
            present = any(c["meta"]["sample"] == sample for c in manifest["comparisons"])
        elif operation == "assembly_summary":
            present = manifest["summary"] is not None
        elif operation in ("donors_to_reference", "donors_to_assembly"):
            target = "reference" if operation == "donors_to_reference" else "observed"
            present = any(d["meta"]["target"] == target and d["meta"]["sample"] == sample for d in manifest["donors"])
        elif operation in ("read_coverage", "read_composition"):
            present = any(read_key(r["meta"]) == read_key(selected) and operation in r["enabled_consumers"] for r in manifest["reads"])
        if not present:
            identity = "/".join(read_key(selected)) if operation in ("read_coverage", "read_composition") else f"{job['group']}/{sample}"
            raise ValueError(f"selected {operation} product missing for {identity}")
    with (root / "bundle_input.json").open("x") as handle:
        handle.write(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", required=True)
    build_group(json.loads(Path(parser.parse_args().job).read_text()))
