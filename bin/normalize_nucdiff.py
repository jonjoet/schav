#!/usr/bin/env python3
"""Normalize both NucDiff coordinate frames with explicit ownership.

Adapted from cc_gcev ff07be6 (MIT; see THIRD_PARTY_LICENSES.txt).
Alleles retain biological reference/observed meaning in both coordinate frames.
"""

import argparse
import base64
import json
import sys

SCHEMA = [
    "variant_id", "group", "sample", "coordinate_assembly", "frame", "chrom", "start", "end",
    "other_assembly", "other_chrom", "other_start", "other_end", "vtype", "vclass", "size",
    "ref_allele", "alt_allele", "is_novel", "caller", "raw_category", "annotation",
]

# Insertion-like labels where query sequence is present but absent from ref.
# `unaligned_sequence` is NucDiff 2.0's label for a whole query contig/region that
# does not align to the reference at all (e.g. an unreferenced plasmid or cassette).
NOVEL_INSERT_LABELS = {
    "insertion", "inserted_gap_sequence", "inserted_gap", "novel",
    "unaligned", "unaligned_region", "unaligned_sequence",
}
DELETION_LABELS = {
    "deletion", "collapsed_repeat", "collapsed_tandem_repeat",
    "deleted_gap_sequence", "gap",
}
SNP_LABELS = {"snp", "substitution"}
DUP_LABELS = {"duplication", "tandem_duplication", "tandem_dup"}
INV_LABELS = {"inversion"}
REARRANGEMENT_VTYPES = {
    "translocation": "TRANS",
    "translocation-insertion": "TRANS_INS",
    "translocation-insertion_atgcn": "TRANS_INS_ATGCN",
    "translocation-inserted_gap": "TRANS_INS_GAP",
    "translocation-overlap": "TRANS_OVERLAP",
    "relocation": "RELOC",
    "relocation-insertion": "RELOC_INS",
    "relocation-insertion_atgcn": "RELOC_INS_ATGCN",
    "relocation-inserted_gap": "RELOC_INS_GAP",
    "relocation-overlap": "RELOC_OVERLAP",
}
RESHUFFLE_LABELS = {"reshuffling", "reshuffling-complex", "complex"}


def parse_attrs(attr_field):
    """Parse a GFF3 column-9 attribute string into a dict (first value wins)."""
    attrs = {}
    for part in attr_field.strip().split(";"):
        part = part.strip()
        if not part or "=" not in part:
            continue
        k, v = part.split("=", 1)
        attrs.setdefault(k.strip(), v.strip())
    return attrs


def _to_int(val):
    if val is None:
        return None
    val = str(val).strip()
    if val in ("", "-", "."):
        return None
    try:
        return int(val)
    except ValueError:
        return None


def _label(gff_type, attrs):
    """Best NucDiff variant label: prefer Name attribute, else GFF column 3."""
    name = attrs.get("Name") or attrs.get("name")
    if name:
        return name
    return gff_type


def classify(label):
    """Map a NucDiff label to (vclass, vtype, is_novel_default)."""
    low = label.lower()
    if low in SNP_LABELS:
        return "point", "SNP", "false"
    if low in NOVEL_INSERT_LABELS:
        # Could be novel (no ref) insertion or a plain insertion; refined later.
        if low in ("unaligned", "unaligned_region", "unaligned_sequence"):
            return "unaligned", "NOTAL", "true"
        return "unaligned", "INS", "true"
    if low in DELETION_LABELS:
        return "point", "DEL", "false"
    if low in DUP_LABELS:
        return "structural", "DUP", "false"
    if low in INV_LABELS:
        return "structural", "INV", "false"
    if low in REARRANGEMENT_VTYPES:
        return "structural", REARRANGEMENT_VTYPES[low], "false"
    if low in RESHUFFLE_LABELS or low.startswith("reshuffling"):
        return "structural", "HDR", "false"
    # Unknown structural-ish label: keep it, classify as structural.
    return "structural", label.upper().replace(" ", "_"), "false"


def _coord(attrs, key):
    """Return a single-position or range attribute as (start, end)."""
    value = attrs.get(key)
    if not value:
        return None, None
    parts = str(value).split("-")
    start = _to_int(parts[0])
    end = _to_int(parts[1]) if len(parts) > 1 else start
    return start, end


def parse_gff(gff_path, sample, group, counters, kind, frame="query"):
    """Parse one query- or ref-frame NucDiff GFF3 into schema rows."""
    rows = []
    if not gff_path:
        return rows
    with open(gff_path) as fh:
        for lineno, line in enumerate(fh, 1):
            if line.startswith("#") or not line.strip():
                continue
            cols = line.rstrip("\n").split("\t")
            if len(cols) != 9:
                raise ValueError(f"{gff_path}:{lineno}: malformed NucDiff GFF3")
            seqid, _src, gtype, start, end = (
                cols[0], cols[1], cols[2], cols[3], cols[4])
            attrs = parse_attrs(cols[8])

            label = _label(gtype, attrs)
            vclass, vtype, is_novel = classify(label)
            primary_start = _to_int(start)
            primary_end = _to_int(end)

            # NucDiff's sequence attributes are contig names. Alleles always
            # retain biological meaning: ref_bases=target, query_bases=child.
            if frame == "query":
                opposite_chrom = (attrs.get("ref_sequence") or attrs.get("blk_ref")
                                  or attrs.get("ref_chrom") or seqid)
                opposite_start, opposite_end = _coord(attrs, "ref_coord")
                if opposite_start is None:
                    opposite_start = _to_int(attrs.get("ref_start"))
                    opposite_end = _to_int(attrs.get("ref_end")) or opposite_start
                output_frame = "query"
            else:
                opposite_chrom = (attrs.get("query_sequence") or attrs.get("blk_query")
                                  or attrs.get("query_chrom") or seqid)
                opposite_start, opposite_end = _coord(attrs, "query_coord")
                if opposite_start is None:
                    opposite_start = _to_int(attrs.get("query_start"))
                    opposite_end = _to_int(attrs.get("query_end")) or opposite_start
                output_frame = "reference"

            ref_allele = attrs.get("ref_bases", "").strip().upper()
            alt_allele = attrs.get("query_bases", "").strip().upper()
            if ref_allele in ("-", "."):
                ref_allele = ""
            if alt_allele in ("-", "."):
                alt_allele = ""

            if vtype == "INS" and ref_allele:
                vclass, is_novel = "point", "false"

            length_attr = (_to_int(attrs.get("ins_len")) or _to_int(attrs.get("del_len"))
                           or _to_int(attrs.get("subst_len")) or _to_int(attrs.get("length")))
            if length_attr is not None:
                size = length_attr
            elif primary_start is not None and primary_end is not None:
                size = primary_end - primary_start + 1
            else:
                size = max(len(ref_allele), len(alt_allele), 1)

            key = (frame, seqid, vtype)
            idx = counters.get(key, 0)
            counters[key] = idx + 1
            anchor = primary_start if primary_start is not None else 0
            namespace = json.dumps([group, sample, frame, seqid, anchor, vtype, idx], separators=(",", ":"))
            variant_id = "v_" + base64.urlsafe_b64encode(namespace.encode()).decode().rstrip("=")
            reference_key = json.dumps(["reference", group], separators=(",", ":"))
            query_key = json.dumps(["observed", sample], separators=(",", ":"))

            rows.append({
                "variant_id": variant_id,
                "sample": sample,
                "group": group,
                "coordinate_assembly": query_key if frame == "query" else reference_key,
                "other_assembly": reference_key if frame == "query" else query_key,
                "chrom": seqid,
                "start": primary_start if primary_start is not None else "",
                "end": primary_end if primary_end is not None else "",
                "other_chrom": opposite_chrom,
                "other_start": opposite_start if opposite_start is not None else "",
                "other_end": opposite_end if opposite_end is not None else "",
                "vtype": vtype,
                "vclass": vclass,
                "size": size,
                "ref_allele": ref_allele,
                "alt_allele": alt_allele,
                "is_novel": is_novel,
                "caller": "nucdiff",
                "raw_category": label,
                "annotation": "",
                "frame": output_frame,
            })
    print(f"Parsed {len(rows)} rows from {kind} GFF {gff_path}", file=sys.stderr)
    return rows


def write_tsv(out_path, rows):
    with open(out_path, "w") as fh:
        fh.write("\t".join(SCHEMA) + "\n")
        for r in rows:
            fh.write("\t".join(str(r[c]) for c in SCHEMA) + "\n")
    print(f"Wrote {len(rows)} variant rows to {out_path}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--snps-gff", required=True)
    parser.add_argument("--struct-gff", required=True)
    parser.add_argument("--sample", required=True)
    parser.add_argument("--group", required=True)
    parser.add_argument("--frame", choices=("query", "reference"), default="query")
    parser.add_argument("--out-tsv", required=True)
    args = parser.parse_args()

    print(f"Normalizing NucDiff output (sample={args.sample}, group={args.group}, "
          f"frame={args.frame})",
          file=sys.stderr)
    counters = {}
    rows = []
    rows += parse_gff(args.snps_gff, args.sample, args.group, counters, "snps", args.frame)
    rows += parse_gff(args.struct_gff, args.sample, args.group, counters, "struct", args.frame)

    write_tsv(args.out_tsv, rows)
    print("Done.", file=sys.stderr)


if __name__ == "__main__":
    main()
