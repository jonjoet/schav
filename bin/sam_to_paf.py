#!/usr/bin/env python3
# MIT License
#
# Copyright (c) 2026 Jonathan Turner
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Convert the mapped records of one canonical donor SAM to deterministic PAF.

The SAM is the authority used to build the published BAM.  This converter does
not realign: it transfers coordinates, CIGAR, MD, long-cs, scoring tags, SA,
and the original SAM flags to PAF.  The accompanying identity TSV provides a
content-sorted audit trail for the transitive SAM -> BAM and SAM -> PAF checks.
"""

import argparse
import csv
import hashlib
import re
import sys


CIGAR_RE = re.compile(r"(\d+)([MIDNSHP=X])")
QUERY_ALIGNED_OPS = frozenset("MI=X")
TARGET_ALIGNED_OPS = frozenset("MDN=X")
BLOCK_OPS = frozenset("MIDN=X")
CLIP_OPS = frozenset("SH")
COPY_TAGS = (
    "MD",
    "cs",
    "NM",
    "AS",
    "ms",
    "s1",
    "s2",
    "cm",
    "nn",
    "de",
    "dv",
    "rl",
    "SA",
    "tp",
)


def read_fai(path):
    lengths = {}
    order = []
    with open(path) as handle:
        for line_number, line in enumerate(handle, 1):
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 2:
                raise ValueError(f"{path}:{line_number}: malformed FAI row")
            try:
                length = int(fields[1])
            except ValueError as exc:
                raise ValueError(f"{path}:{line_number}: invalid FAI length") from exc
            if fields[0] in lengths:
                raise ValueError(f"{path}:{line_number}: duplicate FAI identifier")
            lengths[fields[0]] = length
            order.append(fields[0])
    if not order:
        raise ValueError(f"{path}: empty FAI")
    return lengths, order


def parse_cigar(cigar):
    if cigar == "*":
        raise ValueError("mapped SAM record has no CIGAR")
    operations = [(int(length), op) for length, op in CIGAR_RE.findall(cigar)]
    if not operations or "".join(f"{length}{op}" for length, op in operations) != cigar:
        raise ValueError(f"malformed CIGAR {cigar!r}")
    left_clip = 0
    leading_clip_indexes = set()
    for index, (length, op) in enumerate(operations):
        if op not in CLIP_OPS:
            break
        left_clip += length
        leading_clip_indexes.add(index)
    right_clip = 0
    trailing_clip_indexes = set()
    for index in range(len(operations) - 1, -1, -1):
        length, op = operations[index]
        if op not in CLIP_OPS:
            break
        right_clip += length
        trailing_clip_indexes.add(index)
    # Clipping is legal only at the record ends (H may flank S).
    terminal_clip_indexes = leading_clip_indexes | trailing_clip_indexes
    for index, (_length, op) in enumerate(operations):
        if op in CLIP_OPS and index not in terminal_clip_indexes:
            raise ValueError(f"internal clipping in CIGAR {cigar!r}")
    query_aligned = sum(length for length, op in operations if op in QUERY_ALIGNED_OPS)
    target_aligned = sum(length for length, op in operations if op in TARGET_ALIGNED_OPS)
    block_length = sum(length for length, op in operations if op in BLOCK_OPS)
    exact_matches = sum(length for length, op in operations if op == "=")
    ambiguous_matches = sum(length for length, op in operations if op == "M")
    insertion_bases = sum(length for length, op in operations if op == "I")
    deletion_bases = sum(length for length, op in operations if op in "DN")
    return {
        "operations": operations,
        "left_clip": left_clip,
        "right_clip": right_clip,
        "query_aligned": query_aligned,
        "target_aligned": target_aligned,
        "block_length": block_length,
        "exact_matches": exact_matches,
        "ambiguous_matches": ambiguous_matches,
        "insertion_bases": insertion_bases,
        "deletion_bases": deletion_bases,
    }


def parse_optional(fields):
    tags = {}
    for field in fields:
        parts = field.split(":", 2)
        if len(parts) != 3 or len(parts[0]) != 2:
            raise ValueError(f"malformed SAM optional field {field!r}")
        tag, value_type, value = parts
        if tag in tags:
            raise ValueError(f"duplicate SAM optional tag {tag!r}")
        tags[tag] = (value_type, value)
    return tags


def alignment_class(flag):
    secondary = bool(flag & 0x100)
    supplementary = bool(flag & 0x800)
    if secondary and supplementary:
        return "secondary_supplementary"
    if secondary:
        return "secondary"
    if supplementary:
        return "supplementary"
    return "primary"


def converted_record(fields, donor_lengths, target_lengths):
    if len(fields) < 11:
        raise ValueError("SAM alignment row has fewer than 11 fields")
    qname, flag_text, rname, pos_text, mapq_text, cigar = fields[:6]
    try:
        flag = int(flag_text)
        pos = int(pos_text)
        mapq = int(mapq_text)
    except ValueError as exc:
        raise ValueError(f"{qname}: invalid SAM flag/POS/MAPQ") from exc
    if flag & 0x4:
        return None
    if qname not in donor_lengths:
        raise ValueError(f"{qname}: mapped SAM query is absent from donor FAI")
    if rname not in target_lengths:
        raise ValueError(f"{qname}: SAM target {rname!r} is absent from target FAI")
    if pos < 1 or mapq < 0:
        raise ValueError(f"{qname}: invalid mapped SAM POS/MAPQ")
    tags = parse_optional(fields[11:])
    if "cs" not in tags or tags["cs"][0] != "Z":
        raise ValueError(f"{qname}: mapped SAM record lacks a long-cs Z tag")
    if "MD" not in tags or tags["MD"][0] != "Z":
        raise ValueError(f"{qname}: mapped canonical SAM record lacks an MD Z tag")

    metrics = parse_cigar(cigar)
    qlen = donor_lengths[qname]
    if metrics["left_clip"] + metrics["query_aligned"] + metrics["right_clip"] != qlen:
        raise ValueError(
            f"{qname}: CIGAR query consumption/clipping does not equal donor length {qlen}"
        )
    sequence = fields[9]
    if sequence == "*" or len(sequence) != qlen:
        raise ValueError(
            f"{qname}: mapped primary/secondary/supplementary record must retain "
            f"full donor sequence of length {qlen}"
        )

    reverse = bool(flag & 0x10)
    if reverse:
        qstart = metrics["right_clip"]
        qend = qlen - metrics["left_clip"]
        strand = "-"
    else:
        qstart = metrics["left_clip"]
        qend = qlen - metrics["right_clip"]
        strand = "+"
    tstart = pos - 1
    tend = tstart + metrics["target_aligned"]
    if tend > target_lengths[rname]:
        raise ValueError(f"{qname}: alignment exceeds target contig bounds")

    nmatch = metrics["exact_matches"]
    if metrics["ambiguous_matches"]:
        try:
            nm = int(tags["NM"][1])
        except (KeyError, ValueError) as exc:
            raise ValueError(f"{qname}: M CIGAR requires an integer NM tag") from exc
        mismatches = max(0, nm - metrics["insertion_bases"] - metrics["deletion_bases"])
        nmatch += max(0, metrics["ambiguous_matches"] - mismatches)

    cls = alignment_class(flag)
    optional = [f"cg:Z:{cigar}"]
    for tag in COPY_TAGS:
        if tag in tags:
            value_type, value = tags[tag]
            optional.append(f"{tag}:{value_type}:{value}")
    if "tp" not in tags:
        optional.append(f"tp:A:{'S' if flag & 0x100 else 'P'}")
    optional.extend(
        [
            f"sf:i:{flag}",
            f"ac:Z:{cls}",
            f"is:i:{int(bool(flag & 0x100))}",
            f"su:i:{int(bool(flag & 0x800))}",
        ]
    )
    paf_fields = [
        qname,
        str(qlen),
        str(qstart),
        str(qend),
        strand,
        rname,
        str(target_lengths[rname]),
        str(tstart),
        str(tend),
        str(nmatch),
        str(metrics["block_length"]),
        str(mapq),
        *optional,
    ]
    identity = {
        "query_name": qname,
        "sam_flag": flag,
        "target_name": rname,
        "target_start": tstart,
        "target_end": tend,
        "donor_start": qstart,
        "donor_end": qend,
        "cigar": cigar,
        "cs": tags["cs"][1],
        "md": tags["MD"][1],
        "paf_sha256": hashlib.sha256("\t".join(paf_fields).encode()).hexdigest(),
    }
    return paf_fields, identity


def read_sam(path, donor_lengths, target_lengths, target_order):
    sq = []
    converted = []
    with open(path) as handle:
        for line_number, raw in enumerate(handle, 1):
            line = raw.rstrip("\r\n")
            if not line:
                continue
            if line.startswith("@SQ\t"):
                values = {}
                for field in line.split("\t")[1:]:
                    if ":" in field:
                        key, value = field.split(":", 1)
                        values[key] = value
                try:
                    sq.append((values["SN"], int(values["LN"])))
                except (KeyError, ValueError) as exc:
                    raise ValueError(f"{path}:{line_number}: malformed @SQ header") from exc
                continue
            if line.startswith("@"):
                continue
            try:
                result = converted_record(line.split("\t"), donor_lengths, target_lengths)
            except ValueError as exc:
                raise ValueError(f"{path}:{line_number}: {exc}") from exc
            if result is not None:
                converted.append(result)

    expected_sq = [(name, target_lengths[name]) for name in target_order]
    if sq != expected_sq:
        raise ValueError("canonical SAM @SQ records do not exactly match the target FAI")
    return converted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sam", required=True)
    parser.add_argument("--donor-fai", required=True)
    parser.add_argument("--target-fai", required=True)
    parser.add_argument("--out-paf", required=True)
    parser.add_argument("--out-identity", required=True)
    args = parser.parse_args()

    try:
        donor_lengths, _donor_order = read_fai(args.donor_fai)
        target_lengths, target_order = read_fai(args.target_fai)
        records = read_sam(
            args.sam, donor_lengths, target_lengths, target_order
        )
        with open(args.out_paf, "w") as handle:
            for paf_fields, _identity in records:
                handle.write("\t".join(paf_fields) + "\n")
        identity_rows = sorted(
            (identity for _paf, identity in records),
            key=lambda row: (
                row["query_name"],
                row["target_name"],
                row["target_start"],
                row["target_end"],
                row["sam_flag"],
                row["donor_start"],
                row["donor_end"],
                row["cigar"],
                row["cs"],
            ),
        )
        fields = [
            "query_name",
            "sam_flag",
            "target_name",
            "target_start",
            "target_end",
            "donor_start",
            "donor_end",
            "cigar",
            "cs",
            "md",
            "paf_sha256",
        ]
        with open(args.out_identity, "w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t")
            writer.writeheader()
            writer.writerows(identity_rows)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Converted {len(records)} mapped canonical SAM records", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
