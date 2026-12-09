#!/usr/bin/env python3
"""Validate staged SCHAV inputs and report decisions, without launching tools."""

import argparse
import csv
import json
import re
import zlib
from pathlib import Path

from input_formats import first_fastq_record, gff_features, inspect_fasta

HEADERS = {
    "groups": ["group", "reference_fasta", "reference_gff", "reference_topology", "donor_fasta", "donor_gff"],
    "assignments": ["sample", "group", "assembly_fasta", "assembly_gff", "topology"],
    "reads": ["sample", "read_input", "technology", "file", "mate_file"],
}
FILE_COLUMNS = {"groups": ["reference_fasta", "reference_gff", "donor_fasta", "donor_gff"],
                "assignments": ["assembly_fasta", "assembly_gff"], "reads": ["file", "mate_file"]}
VALID_MATRIX = frozenset(("0011", "0110", "0111", "1001", "1010", "1011", "1100", "1101", "1110", "1111"))
SELECTION_FIELDS = ["group", "sample", "read_input", "target", "operation", "selection", "reason", "detail"]
READ_OPERATIONS = ["read_coverage", "read_composition", "read_freebayes", "read_clonal", "read_sv"]
READ_CONSUMERS = frozenset(("read_coverage", "read_composition"))
ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
INPUT_ERRORS = (OSError, ValueError, UnicodeError, EOFError, csv.Error, zlib.error)


class Validator:
    def __init__(self, manifest, options, stage_root=Path(".")):
        self.manifest, self.options = manifest, options
        self.root = Path(stage_root).resolve()
        self.errors = list(manifest.get("bootstrap_errors", []))
        self.warnings = []
        self.cells = {}
        self.files = {}
        for entry in manifest.get("files", []):
            key = (entry["table"], entry["row"], entry["column"])
            if key in self.cells:
                self.errors.append(f"duplicate staging entry: {key}")
            self.cells[key] = entry
            if not entry.get("error"):
                self.files[entry["id"]] = {k: entry.get(k) for k in ("source", "identity", "compressed")}
        self.fasta_cache = {}

    def staged(self, entry):
        """Only explicit container-local paths can be opened, even in unit tests."""
        relative = Path(entry["staged"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("unsafe staging-manifest path")
        # Nextflow stages symlinks whose resolved targets are separately mounted.
        return self.root / relative

    def table(self, name):
        tables = [t for t in self.manifest.get("tables", []) if t["table"] == name]
        if not tables:
            return []
        if len(tables) != 1:
            self.errors.append(f"{name}: duplicate staging table")
            return []
        entry = tables[0]
        if entry.get("error"):
            self.errors.append(f"{name}: {entry['error']}")
            return []
        rows = []
        try:
            with self.staged(entry).open(encoding="utf-8-sig", newline="") as handle:
                reader = csv.reader(handle, delimiter=entry["separator"], strict=True)
                header = next(reader, [])
                if len(header) != len(set(header)) or set(header) != set(HEADERS[name]):
                    raise ValueError(f"expected exactly headers {','.join(HEADERS[name])}; found {header}")
                # Match discovery's nonempty CSV-record numbering, not physical lines.
                for row_no, cells in enumerate((row for row in reader if row), 2):
                    if len(cells) != len(header):
                        self.errors.append(f"{name} record {row_no} (blank lines not counted): expected {len(header)} cells, found {len(cells)}")
                        continue
                    row = dict(zip(header, cells))
                    row["_row"] = row_no
                    row["_files"] = {}
                    for col in FILE_COLUMNS[name]:
                        spelling = row[col]
                        if not spelling.strip():
                            row["_files"][col] = None
                            continue
                        staged = self.cells.get((name, row_no, col))
                        if staged is None or staged.get("spelling") != spelling:
                            self.errors.append(f"{name} record {row_no} (blank lines not counted) {col}: absent/mismatched staging manifest entry for {spelling!r}")
                            row["_files"][col] = None
                        elif staged.get("error"):
                            self.errors.append(f"{name} record {row_no} (blank lines not counted) {col}: {staged['error']}")
                            row["_files"][col] = None
                        else:
                            row["_files"][col] = staged
                    rows.append(row)
        except INPUT_ERRORS as exc:
            self.errors.append(f"{name}: {entry.get('source')}: {exc}")
        return rows

    def check_id(self, value, where):
        if not ID_RE.fullmatch(value):
            self.errors.append(f"{where}: invalid ID {value!r}; use [A-Za-z0-9_-]+")

    def assembly(self, row, fasta_col, gff_col, topology_col, owner, group="", sample="", order=0):
        fasta, gff = row["_files"][fasta_col], row["_files"][gff_col]
        topology = "linear" if owner == "donor" else row[topology_col].strip()
        where = f"{owner} group {group!r} sample {sample!r} record {row['_row']} (blank lines not counted)"
        if not row[fasta_col].strip():
            if row[gff_col].strip() or (topology_col and row[topology_col].strip()):
                self.errors.append(f"{where}: GFF/topology requires FASTA")
            if gff:
                self.check_gff(gff, [])
            return None
        if owner != "donor" and topology not in ("linear", "circular"):
            self.errors.append(f"{where}: explicit topology must be linear or circular")
        if not fasta:
            if gff:
                self.check_gff(gff, [])
            return None
        key = (fasta["id"], topology, owner == "donor")
        if key not in self.fasta_cache:
            try:
                contigs, warnings = inspect_fasta(self.staged(fasta), topology, fasta["compressed"], owner == "donor")
                self.warnings.extend(w.replace(str(self.staged(fasta)), fasta["source"]) for w in warnings)
                self.fasta_cache[key] = contigs
            except INPUT_ERRORS as exc:
                self.errors.append(f"{where}: {fasta['source']}: {exc}")
                self.fasta_cache[key] = []
        contigs = self.fasta_cache[key]
        if gff:
            self.check_gff(gff, contigs)
        donor_warnings = [w for w in self.warnings if owner == "donor" and w.startswith(fasta["source"] + ": donor ")]
        return dict(assembly_key=[owner, sample if owner == "observed" else group],
                    owner_kind=owner, group=group, sample=sample, order=order,
                    origin_frame="original", topology=topology, contigs=contigs,
                    fasta_id=fasta["id"], gff_id=gff["id"] if gff else None,
                    warnings=donor_warnings)

    def check_gff(self, entry, contigs):
        try:
            for _line, _fields, warnings in gff_features(self.staged(entry), contigs,
                    self.options["allow_unmatched_gff_seqids"], entry["compressed"]):
                self.warnings.extend(w.replace(str(self.staged(entry)), entry["source"]) for w in warnings)
        except INPUT_ERRORS as exc:
            self.errors.append(f"{entry['source']}: {exc}")

    def identity(self, entry):
        return (entry.get("identity") or entry["source"]) if entry else None

    def validate(self):
        groups, assignments, reads = [self.table(n) for n in HEADERS]
        group_map, sample_map, assignment_keys, read_keys = {}, {}, set(), set()
        for order, row in enumerate(groups):
            group = row["group"].strip()
            self.check_id(group, f"groups record {row['_row']} (blank lines not counted)")
            if group in group_map:
                self.errors.append(f"groups record {row['_row']} (blank lines not counted): duplicate group {group!r}")
            group_map[group] = dict(group=group, order=order,
                reference=self.assembly(row, "reference_fasta", "reference_gff", "reference_topology", "reference", group, order=order),
                donor=self.assembly(row, "donor_fasta", "donor_gff", None, "donor", group, order=order))
        normalized_assignments = []
        signatures = {}
        for order, row in enumerate(assignments):
            sample, group = row["sample"].strip(), row["group"].strip()
            self.check_id(sample, f"assignments record {row['_row']} (blank lines not counted)")
            self.check_id(group, f"assignments record {row['_row']} (blank lines not counted) group")
            if (sample, group) in assignment_keys:
                self.errors.append(f"assignments record {row['_row']} (blank lines not counted): duplicate (sample,group) {(sample, group)}")
            assignment_keys.add((sample, group))
            if group not in group_map:
                self.errors.append(f"assignments record {row['_row']} (blank lines not counted): unknown group {group!r}")
            signature = (self.identity(row["_files"]["assembly_fasta"]),
                         self.identity(row["_files"]["assembly_gff"]), row["topology"].strip())
            if sample in signatures and signature != signatures[sample]:
                self.errors.append(f"assignments record {row['_row']} (blank lines not counted): inconsistent repeated assembly/GFF/topology for sample {sample!r}")
            signatures[sample] = signature
            assembly = self.assembly(row, "assembly_fasta", "assembly_gff", "topology", "observed", sample=sample, order=order)
            if sample not in sample_map:
                sample_map[sample] = dict(sample=sample, order=order, assembly=assembly, read_inputs=[])
            normalized_assignments.append(dict(group=group, sample=sample, order=order))
        checked_reads = set()
        for order, row in enumerate(reads):
            sample, read_id = row["sample"].strip(), row["read_input"].strip()
            self.check_id(sample, f"reads record {row['_row']} (blank lines not counted) sample")
            self.check_id(read_id, f"reads record {row['_row']} (blank lines not counted) read_input")
            if (sample, read_id) in read_keys:
                self.errors.append(f"reads record {row['_row']} (blank lines not counted): duplicate (sample,read_input) {(sample, read_id)}")
            read_keys.add((sample, read_id))
            if sample not in sample_map:
                self.errors.append(f"reads record {row['_row']} (blank lines not counted): unassigned read sample {sample!r}")
            technology = row["technology"].strip()
            if technology not in ("ont", "illumina"):
                self.errors.append(f"reads record {row['_row']} (blank lines not counted): technology must be ont or illumina")
            if not row["file"].strip():
                self.errors.append(f"reads record {row['_row']} (blank lines not counted): file is required")
            primary, mate = row["_files"]["file"], row["_files"]["mate_file"]
            if row["mate_file"].strip() and technology != "illumina":
                self.errors.append(f"reads record {row['_row']} (blank lines not counted): mate_file requires illumina")
            if mate and self.identity(primary) == self.identity(mate):
                self.errors.append(f"reads record {row['_row']} (blank lines not counted): mate_file must differ from file")
            for entry in (primary, mate):
                if entry and entry["id"] not in checked_reads:
                    checked_reads.add(entry["id"])
                    try:
                        first_fastq_record(self.staged(entry), entry["compressed"])
                    except INPUT_ERRORS as exc:
                        self.errors.append(f"reads record {row['_row']} (blank lines not counted): {entry['source']}: {exc}")
            if sample in sample_map:
                sample_map[sample]["read_inputs"].append(dict(read_input=read_id, technology=technology,
                    file_id=primary["id"] if primary else None, mate_file_id=mate["id"] if mate else None, order=order))
        if not group_map:
            self.errors.append("groups: at least one defined group with a valid input combination is required")
        for group in group_map.values():
            members = [a for a in normalized_assignments if a["group"] == group["group"]]
            for assignment in members or [None]:
                sample = sample_map[assignment["sample"]] if assignment else None
                bits = "".join("1" if b else "0" for b in (group["reference"], group["donor"],
                    sample and sample["assembly"], sample and sample["read_inputs"]))
                if bits not in VALID_MATRIX:
                    self.errors.append(f"group {group['group']!r} sample {sample['sample'] if sample else '(none)'!r}: invalid reference,donors,assembly,reads combination {bits}")
        if self.errors:
            return self.result(None, [])
        plan = dict(groups=list(group_map.values()), samples=list(sample_map.values()),
                    assignments=normalized_assignments, files=self.files, options=self.options)
        rows = select_analyses(plan)
        plan["selected_analyses"] = [r for r in rows if r["selection"] == "selected"]
        plan["produced_groups"] = [g["group"] for g in plan["groups"] if any(
            r["group"] == g["group"] and r["selection"] == "selected" and r["operation"] != "jbrowse_bundle" for r in rows)]
        plan["groups_without_analysis"] = [g["group"] for g in plan["groups"] if g["group"] not in plan["produced_groups"]]
        return self.result(plan, rows)

    def result(self, plan, rows):
        valid = not self.errors
        runnable = valid and bool(plan["produced_groups"])
        unavailable = [r for r in rows if r["reason"] == "unavailable_release"]
        report = dict(schema_version=1, valid=valid, runnable=runnable,
                      errors=self.errors, warnings=list(dict.fromkeys(self.warnings)),
                      unavailable_release_rows=len(unavailable))
        normalized = dict(schema_version=1, valid=valid, runnable=runnable, plan=plan)
        return normalized, report, rows


def select_analyses(plan):
    options, rows = plan["options"], []
    samples = {s["sample"]: s for s in plan["samples"]}

    def add(group, sample, target, operation, present=True, prerequisite=None, read=None, technology=True, release=True, detail=""):
        target_option = f"reads_to_{'assembly' if target == 'observed' else 'reference'}"
        if not options[operation] or (operation in READ_OPERATIONS and not options[target_option]):
            reason = "disabled"
            detail = f"disabled switch: {operation if not options[operation] else target_option}"
        elif not present:
            reason = "missing_input"
        elif prerequisite and not options[prerequisite]:
            reason, detail = "disabled_prerequisite", f"requires {prerequisite}"
        elif not technology:
            reason, detail = "unsupported_technology", f"{operation} does not support {read['technology']}"
        elif not release:
            reason, detail = "unavailable_release", f"{operation} on {target} is unavailable in milestone 2"
        else:
            reason, detail = "", ""
        rows.append(dict(group=group, sample=sample, read_input=read["read_input"] if read else "",
                         target=target, operation=operation, selection="skipped" if reason else "selected", reason=reason, detail=detail))

    for g in plan["groups"]:
        group = g["group"]
        members = [samples[a["sample"]] for a in plan["assignments"] if a["group"] == group]
        pairs = [s for s in members if g["reference"] and s["assembly"]]
        for sample in members:
            add(group, sample["sample"], "observed", "assembly_comparison", bool(g["reference"] and sample["assembly"]), detail="requires reference and observed assembly")
        add(group, "", "reference", "assembly_summary", bool(pairs), detail="requires reference and at least one observed assembly")
        for sample in members:
            add(group, sample["sample"], "observed", "review_regions", bool(g["reference"] and sample["assembly"]), prerequisite="assembly_comparison", detail="requires reference and observed assembly")
        add(group, "", "reference", "donors_to_reference", bool(g["reference"] and g["donor"]), detail="requires reference and donors")
        for sample in members:
            add(group, sample["sample"], "observed", "donors_to_assembly", bool(sample["assembly"] and g["donor"]), detail="requires observed assembly and donors")
        for sample in members:
            for read in sample["read_inputs"] or [None]:
                for target, assembly in (("reference", g["reference"]), ("observed", sample["assembly"])):
                    for operation in READ_OPERATIONS:
                        add(group, sample["sample"], target, operation, bool(assembly and read), read=read,
                            technology=not (read and operation == "read_sv" and read["technology"] != "ont"), release=operation in READ_CONSUMERS,
                            detail="requires reads and " + target + " assembly")
        has_analysis = any(r["group"] == group and r["selection"] == "selected" for r in rows)
        add(group, "", "", "jbrowse_bundle")
        if rows[-1]["selection"] == "selected" and not has_analysis:
            rows[-1].update(selection="skipped", reason="no_runnable_analysis", detail="no runnable analyses in milestone 2 for this group")
    return rows


def write_reports(destination, normalized, validation, rows):
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    for name, data in (("inputs.normalized.json", normalized), ("validation.json", validation)):
        (destination / name).write_text(json.dumps(data, indent=2) + "\n")
    with (destination / "selection.tsv").open("w", newline="") as handle:
        handle.write("\t".join(SELECTION_FIELDS) + "\n")
        for row in rows:
            handle.write("\t".join(str(row[field]) for field in SELECTION_FIELDS) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--options", required=True)
    parser.add_argument("--outdir", default=".")
    args = parser.parse_args()
    manifest = json.loads(Path(args.manifest).read_text())
    options = json.loads(Path(args.options).read_text())
    write_reports(args.outdir, *Validator(manifest, options).validate())


if __name__ == "__main__":
    main()
