#!/usr/bin/env python3
"""Publish explicit group evidence and create a source-free bundle input inventory."""
import argparse
import json
import shutil
from pathlib import Path


def assembly_directory(meta):
    if meta["owner_kind"] == "observed":
        return "observed/" + meta["sample"]
    return "donors" if meta["owner_kind"] == "donor" else "reference"


def copy_annotations(files, destination, prefix):
    for source, suffix in zip(files, ("annotation.source.gff3", "annotation.gff3.gz", "annotation.gff3.gz.tbi")):
        shutil.copyfile(source, destination / (prefix + suffix))


def build_group(job, root=Path(".")):
    root = Path(root)
    products, assets = root / "products", root / "bundle_assets"
    products.mkdir()
    assets.mkdir()
    manifest = dict(schema_version=1, group=job["group"], sample_order=job["sample_order"], options=job["options"],
                    assemblies=[], comparisons=[], donors=[], summary=None)
    for comp in job["comparisons"]:
        sample = comp["meta"]["sample"]
        destination = products / "comparisons" / sample
        destination.parent.mkdir(exist_ok=True)
        shutil.copytree(root / comp["directory"], destination)
        manifest["comparisons"].append(dict(meta=comp["meta"], directory="data/comparisons/" + sample))
    for summary in job["summaries"]:
        destination = products / "comparisons"
        destination.mkdir(exist_ok=True)
        shutil.copytree(root / summary["directory"], destination, dirs_exist_ok=True)
        manifest["summary"] = "data/comparisons"
    for donor in job["donors"]:
        meta = donor["meta"]
        relative = "reference" if meta["target"] == "reference" else "observed/" + meta["sample"]
        destination = products / "donors" / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(root / donor["directory"], destination)
        manifest["donors"].append(dict(meta=meta, directory="data/donors/" + relative))
    for assembly in job["assemblies"]:
        meta = assembly["meta"]
        annotations = [root / path for path in assembly["annotation_files"]]
        if meta["owner_kind"] == "donor" and job["donors"]:
            destination = products / "donors"
            shutil.copyfile(root / assembly["fasta"], destination / "donors.fasta")
            shutil.copyfile(root / assembly["fai"], destination / "donors.fasta.fai")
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
            shutil.copyfile(root / assembly["fasta"], destination / "sequence.fasta")
            shutil.copyfile(root / assembly["fai"], destination / "sequence.fasta.fai")
            copy_annotations(annotations, destination, "")
            manifest["assemblies"].append(dict(meta=meta, directory=relative, has_annotation=bool(annotations)))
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
        if not present:
            raise ValueError(f"selected {operation} product missing for {job['group']}/{sample}")
    (root / "bundle_input.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", required=True)
    build_group(json.loads(Path(parser.parse_args().job).read_text()))
