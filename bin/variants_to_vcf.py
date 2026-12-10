#!/usr/bin/env python3
"""Convert normalized assembly differences into a FASTA-consistent VCF.

The input TSV stores biological target/query alleles. The VCF operation is
computed relative to the selected FASTA frame, so an engineered cassette is an
insertion in target coordinates and a deletion in child/query coordinates.
Every emitted REF is fetched from and validated against the indexed FASTA.
When NucDiff reports a structural substitution without allele sequences, the
event is retained as an approximate symbolic <SUB> region marker.
"""

import argparse
import csv
import json
import re
import sys

from sequence_end_context import SequenceEndContext, INFO_HEADERS as END_INFO_HEADERS


INFO_HEADERS = [
    ("VCLASS", "1", "String", "Caller-agnostic event class"),
    ("VTYPE", "1", "String", "Frame-invariant biological event type"),
    ("SIZE", "1", "Integer", "Frame-invariant biological event size"),
    ("IS_NOVEL", "1", "String", "Whether the biological event is novel sequence"),
    ("EVENT_ID", "1", "String", "Stable source event identifier"),
    ("RAW_CATEGORY", "1", "String", "Raw caller category"),
    ("GROUP", "1", "String", "Group identifier"),
    ("SAMPLE", "1", "String", "Observed sample identifier"),
    ("COORDINATE_ASSEMBLY", "1", "String", "Owning assembly key as JSON"),
    ("FRAME", "1", "String", "query or reference coordinate frame"),
    ("OTHER_ASSEMBLY", "1", "String", "Opposite assembly key as JSON"),
    ("CALLER", "1", "String", "Variant caller"),
    ("DESC", "1", "String", "Human-readable biological event description"),
    ("SVTYPE", "1", "String", "VCF operation relative to this reference FASTA"),
    ("SVLEN", "1", "Integer", "Signed event length relative to this reference FASTA"),
    ("END", "1", "Integer", "End coordinate relative to this reference FASTA"),
]

ALT_HEADERS = {
    "INS": "Insertion relative to this reference",
    "DEL": "Deletion relative to this reference",
    "INV": "Inversion region marker",
    "DUP": "Approximate duplication region marker",
    "TRANS": "Approximate translocation region marker",
    "HDR": "Approximate complex/reshuffling region marker",
    "SUB": "Approximate equal-length substitution region marker",
    "INS:TRANSLOCATION": "Insertion-bearing translocation relative to this reference",
    "DEL:TRANSLOCATION": "Deletion-bearing translocation relative to this reference",
    "INS:TRANSLOCATION:ATGCN": "Mixed-sequence translocation insertion relative to this reference",
    "DEL:TRANSLOCATION:ATGCN": "Mixed-sequence translocation deletion relative to this reference",
    "INS:TRANSLOCATION:GAP": "Gap-bearing translocation insertion relative to this reference",
    "DEL:TRANSLOCATION:GAP": "Gap-bearing translocation deletion relative to this reference",
    "INS:RELOCATION": "Insertion-bearing relocation relative to this reference",
    "DEL:RELOCATION": "Deletion-bearing relocation relative to this reference",
    "INS:RELOCATION:ATGCN": "Mixed-sequence relocation insertion relative to this reference",
    "DEL:RELOCATION:ATGCN": "Mixed-sequence relocation deletion relative to this reference",
    "INS:RELOCATION:GAP": "Gap-bearing relocation insertion relative to this reference",
    "DEL:RELOCATION:GAP": "Gap-bearing relocation deletion relative to this reference",
}

INSERTION_REARRANGEMENTS = {
    "TRANS_INS": "TRANSLOCATION",
    "TRANS_INS_ATGCN": "TRANSLOCATION:ATGCN",
    "TRANS_INS_GAP": "TRANSLOCATION:GAP",
    "RELOC_INS": "RELOCATION",
    "RELOC_INS_ATGCN": "RELOCATION:ATGCN",
    "RELOC_INS_GAP": "RELOCATION:GAP",
}

TRANSLOCATION_MARKERS = {
    "TRANS", "TRANS_OVERLAP", "RELOC", "RELOC_OVERLAP",
}

VTYPE_NAMES = {
    "TRANS": "translocation",
    "TRANS_INS": "translocation insertion",
    "TRANS_INS_ATGCN": "mixed-sequence translocation insertion",
    "TRANS_INS_GAP": "gap-bearing translocation insertion",
    "TRANS_OVERLAP": "overlapping translocation",
    "RELOC": "relocation",
    "RELOC_INS": "relocation insertion",
    "RELOC_INS_ATGCN": "mixed-sequence relocation insertion",
    "RELOC_INS_GAP": "gap-bearing relocation insertion",
    "RELOC_OVERLAP": "overlapping relocation",
}

class VcfError(ValueError):
    pass


def parse_fai(path):
    """Parse a five-column samtools FAI, preserving contig order."""
    contigs = []
    seen = set()
    with open(path, newline="") as fh:
        for lineno, line in enumerate(fh, 1):
            if not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 5:
                raise VcfError(f"{path}:{lineno}: malformed FAI row (need 5 columns)")
            name = fields[0]
            try:
                length, offset, line_bases, line_width = map(int, fields[1:5])
            except ValueError as exc:
                raise VcfError(f"{path}:{lineno}: non-integer FAI field") from exc
            if (not name or name in seen or length <= 0 or offset < 0 or
                    line_bases <= 0 or line_width < line_bases):
                raise VcfError(f"{path}:{lineno}: invalid FAI values")
            seen.add(name)
            contigs.append((name, length, offset, line_bases, line_width))
    if not contigs:
        raise VcfError(f"{path}: no contigs in FAI")
    return contigs


class IndexedFasta:
    def __init__(self, fasta, fai):
        self.fasta_path = fasta
        self.entries = parse_fai(fai)
        self.by_name = {entry[0]: entry for entry in self.entries}
        self.handle = open(fasta, "rb")

    def close(self):
        self.handle.close()

    def fetch(self, chrom, start, end):
        """Fetch a 1-based inclusive sequence using FAI byte offsets."""
        if chrom not in self.by_name:
            raise VcfError(f"unknown contig {chrom!r}")
        name, length, offset, line_bases, line_width = self.by_name[chrom]
        if start < 1 or end < start or end > length:
            raise VcfError(
                f"out-of-range FASTA request {chrom}:{start}-{end} (length {length})")
        remaining = end - start + 1
        pos0 = start - 1
        pieces = []
        while remaining:
            column = pos0 % line_bases
            take = min(remaining, line_bases - column)
            byte_offset = offset + (pos0 // line_bases) * line_width + column
            self.handle.seek(byte_offset)
            data = self.handle.read(take)
            if len(data) != take:
                raise VcfError(f"short FASTA read at {chrom}:{pos0 + 1}")
            pieces.append(data.decode("ascii"))
            pos0 += take
            remaining -= take
        return "".join(pieces).upper()

    def validate(self, chrom, pos, ref, event_id):
        observed = self.fetch(chrom, pos, pos + len(ref) - 1)
        if observed != ref.upper():
            raise VcfError(
                f"REF mismatch for {event_id} at {chrom}:{pos}: "
                f"VCF REF={ref.upper()} FASTA={observed}")


def as_int(value, field, event_id):
    try:
        result = int(value)
    except (TypeError, ValueError) as exc:
        raise VcfError(f"{event_id}: invalid {field}={value!r}") from exc
    if result < 1:
        raise VcfError(f"{event_id}: {field} must be >= 1")
    return result


def clean_allele(value):
    value = (value or "").strip().upper()
    return "" if value in (".", "-") else value


def escape_info(value):
    value = str(value if value not in (None, "") else ".")
    replacements = {
        "%": "%25", ";": "%3B", "=": "%3D", ",": "%2C",
        "\t": "%09", "\n": "%0A", " ": "%20",
    }
    return "".join(replacements.get(char, char) for char in value)


def safe_id(value):
    value = re.sub(r"[\s;=]+", "_", str(value or "event"))
    return value or "event"


def biological_operation(vtype):
    upper = (vtype or "").upper()
    if upper in INSERTION_REARRANGEMENTS:
        return "INS"
    if upper in TRANSLOCATION_MARKERS:
        return "TRANS"
    return "INS" if upper in {"INS", "NOTAL"} else upper


def frame_operation(vtype, frame):
    biological = biological_operation(vtype)
    if frame == "query":
        if biological == "INS":
            return "DEL"
        if biological == "DEL":
            return "INS"
    return biological


def description(vtype, size, frame, operation):
    biological = biological_operation(vtype)
    names = {
        "INS": "insertion", "DEL": "deletion", "SNP": "substitution",
        "SUB": "substitution", "INV": "inversion", "DUP": "duplication",
        "TRANS": "translocation", "HDR": "complex reshuffling",
    }
    event_name = VTYPE_NAMES.get(
        vtype, names.get(biological, biological.lower() or "difference"))
    frame_name = "observed/query" if frame == "query" else "group reference"
    if operation == "SUB":
        return (f"Biological substitution of {size} bp; allele sequences unavailable "
                f"from caller, shown as an approximate region relative to the "
                f"{frame_name} reference")
    if operation != biological and operation in {"INS", "DEL"}:
        return (f"Biological {event_name} of {size} bp; represented as {operation} "
                f"relative to the {frame_name} reference")
    if biological in {"DUP", "TRANS", "HDR"}:
        return (f"Biological {event_name} of {size} bp; approximate region marker "
                f"relative to the {frame_name} reference")
    return f"Biological {event_name} of {size} bp relative to the {frame_name} reference"


def symbolic_alt_id(vtype, operation):
    """Return a declared symbolic ALT ID while keeping SVTYPE frame-relative."""
    subtype = INSERTION_REARRANGEMENTS.get(vtype)
    if subtype and operation in {"INS", "DEL"}:
        return f"{operation}:{subtype}"
    return operation


def make_info(row, event_id, vtype, size, operation, svlen, end, frame, context=None):
    values = {
        "VCLASS": row.get("vclass", "."),
        "VTYPE": vtype,
        "SIZE": size,
        "IS_NOVEL": row.get("is_novel", "."),
        "EVENT_ID": event_id,
        "RAW_CATEGORY": row.get("raw_category", "."),
        "GROUP": row.get("group", "."),
        "SAMPLE": row.get("sample", "."),
        "COORDINATE_ASSEMBLY": row.get("coordinate_assembly", "."),
        "FRAME": frame,
        "OTHER_ASSEMBLY": row.get("other_assembly", "."),
        "CALLER": row.get("caller", "."),
        "DESC": description(vtype, size, frame, operation),
    }
    if operation in ALT_HEADERS:
        values.update({"SVTYPE": operation, "SVLEN": svlen, "END": end})
    values.update(context or {})
    return ";".join(f"{key}={escape_info(value)}" for key, value in values.items())


def construct_record(row, frame, threshold, fasta, classifier):
    event_field = "event_id" if "event_id" in row else "variant_id"
    event_id = safe_id(row.get(event_field))
    row_frame = (row.get("frame") or "").lower()
    expected_frame = "query" if frame == "query" else "reference"
    if row_frame and row_frame != expected_frame:
        raise VcfError(
            f"{event_id}: TSV frame={row_frame} cannot be written as {expected_frame}")

    chrom = (row.get("chrom") or "").strip()
    start = as_int(row.get("start"), "start", event_id)
    end = as_int(row.get("end"), "end", event_id)
    if end < start:
        raise VcfError(f"{event_id}: end precedes start")
    if chrom not in fasta.by_name:
        raise VcfError(f"{event_id}: unknown contig {chrom!r}")
    if end > fasta.by_name[chrom][1]:
        raise VcfError(
            f"{event_id}: end={end} exceeds {chrom} length {fasta.by_name[chrom][1]}")

    context = None if classifier is None else classifier.classify(chrom, start, end)

    vtype = (row.get("vtype") or "").upper()
    size = as_int(row.get("size"), "size", event_id)
    operation = frame_operation(vtype, frame)
    target_allele = clean_allele(row.get("ref_allele"))
    query_allele = clean_allele(row.get("alt_allele"))
    frame_allele, other_allele = (
        (query_allele, target_allele) if frame == "query"
        else (target_allele, query_allele))

    if biological_operation(vtype) in {"SNP", "SUB"}:
        if frame_allele and other_allele and len(frame_allele) == len(other_allele):
            pos, ref, alt, record_end = start, frame_allele, other_allele, end
            fasta.validate(chrom, pos, ref, event_id)
            info = make_info(row, event_id, vtype, size, operation, 0, record_end, frame,
                             context=context)
            return chrom, pos, event_id, ref, alt, info

        # NucDiff's *_struct.gff substitution records legitimately omit both
        # ref_bases and query_bases. Preserve those events as approximate
        # region markers; never invent an allele. One-sided or unequal allele
        # data remains a hard failure because it signals a broken TSV contract.
        if frame_allele or other_allele:
            raise VcfError(
                f"{event_id}: incomplete or unequal SNP/SUB alleles "
                f"(target={target_allele!r} [{len(target_allele)} bp], "
                f"query={query_allele!r} [{len(query_allele)} bp])")
        span = end - start + 1
        if size != span:
            raise VcfError(
                f"{event_id}: allele-free SNP/SUB size={size} does not match "
                f"interval span={span}")
        operation = "SUB"

    literal_indel = (
        operation in {"INS", "DEL"} and size <= threshold and
        vtype not in INSERTION_REARRANGEMENTS and
        bool(frame_allele or other_allele) and len(frame_allele) != len(other_allele))
    if literal_indel:
        pos = start if operation == "INS" else start - 1
        if pos >= 1:
            anchor = fasta.fetch(chrom, pos, pos)
            ref = anchor + frame_allele
            alt = anchor + other_allele
            fasta.validate(chrom, pos, ref, event_id)
            svlen = size if operation == "INS" else -size
            record_end = pos if operation == "INS" else pos + len(ref) - 1
            info = make_info(row, event_id, vtype, size, operation, svlen, record_end, frame,
                         context=context)
            return chrom, pos, event_id, ref, alt, info
        # A contig-start indel cannot be left-padded. Fall through to symbolic.

    if operation not in ALT_HEADERS:
        operation = "HDR"
    if operation == "INS":
        pos, record_end, svlen = start, start, size
    elif operation == "DEL":
        pos = max(1, start - 1)
        record_end = end
        svlen = -size
    else:
        pos, record_end = start, end
        svlen = size if operation == "DUP" else 0
    ref = fasta.fetch(chrom, pos, pos)
    alt = f"<{symbolic_alt_id(vtype, operation)}>"
    fasta.validate(chrom, pos, ref, event_id)
    info = make_info(row, event_id, vtype, size, operation, svlen, record_end, frame,
                     context=context)
    return chrom, pos, event_id, ref, alt, info


def read_rows(path):
    with open(path, newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)
        if not reader.fieldnames:
            raise VcfError(f"{path}: missing TSV header")
        if not ({"variant_id", "event_id"} & set(reader.fieldnames)):
            raise VcfError(f"{path}: expected variant_id or event_id column")
        return list(reader)


def write_vcf(tsv, fasta_path, fai, out, frame, sample, threshold, topologies,
              window=5000):
    classifier = None if window is None else SequenceEndContext.from_fai(fai, topologies, window)
    indexed = IndexedFasta(fasta_path, fai)
    try:
        contig_order = {entry[0]: i for i, entry in enumerate(indexed.entries)}
        records = []
        for row in read_rows(tsv):
            records.append(construct_record(row, frame, threshold, indexed, classifier))
        records.sort(key=lambda record: (contig_order[record[0]], record[1], record[2]))

        with open(out, "w") as handle:
            handle.write("##fileformat=VCFv4.2\n")
            handle.write("##source=SCHAV_NucDiff_assembly_differences\n")
            for name, length, _offset, _bases, _width in indexed.entries:
                handle.write(f"##contig=<ID={name},length={length}>\n")
            info_headers = list(INFO_HEADERS)
            if classifier is not None:
                info_headers.extend(END_INFO_HEADERS)
            for key, number, value_type, desc in info_headers:
                handle.write(
                    f'##INFO=<ID={key},Number={number},Type={value_type},Description="{desc}">\n')
            for key, desc in ALT_HEADERS.items():
                handle.write(f'##ALT=<ID={key},Description="{desc}">\n')
            handle.write(f"##SAMPLE=<ID={safe_id(sample)}>\n")
            handle.write("#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n")
            for chrom, pos, event_id, ref, alt, info in records:
                handle.write(
                    f"{chrom}\t{pos}\t{event_id}\t{ref}\t{alt}\t.\tPASS\t{info}\n")
    finally:
        indexed.close()
    print(f"Wrote {len(records)} FASTA-validated records to {out}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variants", required=True)
    parser.add_argument("--fasta", required=True)
    parser.add_argument("--fai", required=True)
    parser.add_argument("--frame", choices=("query", "reference"), required=True)
    parser.add_argument("--sample", required=True)
    parser.add_argument("--sv-threshold", type=int, default=50)
    parser.add_argument("--topology-json", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--sequence-end-window", type=int, default=5000)
    args = parser.parse_args()
    if args.sv_threshold < 0:
        parser.error("--sv-threshold must be >= 0")
    try:
        write_vcf(args.variants, args.fasta, args.fai, args.out, args.frame,
                  args.sample, args.sv_threshold, json.loads(open(args.topology_json).read()),
                  args.sequence_end_window)
    except (OSError, ValueError) as exc:
        print(f"variants_to_vcf: ERROR: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
