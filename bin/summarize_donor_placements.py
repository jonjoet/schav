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

"""Summarize one reference or observed target from canonical SAM-derived PAF.

All target loci come directly from their matching-frame PAF.  Long-cs is
reconciled against the PAF donor/target spans, supplementary segments are
grouped only through unambiguous reciprocal SA links, and stable IDs are
assigned after content sorting.  Coordinates in TSV/JSON details are 0-based,
half-open; GFF3 coordinates are 1-based, closed.
"""

import argparse
import csv
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote, unquote


PAF_TAG_RE = re.compile(r"^([^:]{2}):([AifZHB]):(.*)$")
CIGAR_RE = re.compile(r"(\d+)([MIDNSHP=X])")
SAFE_RE = re.compile(r"[^A-Za-z0-9_.-]+")
COMPLEMENT = str.maketrans(
    "ACGTRYMKBDHVNacgtrymkbdhvn",
    "TGCAYRKMVHDBNtgcayrkmvhdbn",
)

OWNERSHIP_FIELDS = ["group", "sample", "target", "coordinate_assembly"]

TSV_FIELDS = OWNERSHIP_FIELDS + [
    "placement_id",
    "chain_id",
    "donor_id",
    "frame",
    "contig",
    "start",
    "end",
    "strand",
    "donor_start",
    "donor_end",
    "is_secondary",
    "is_supplementary",
    "alignment_class",
    "sam_flag",
    "edit_distance",
    "alignment_score",
    "max_segment_score",
    "primary_chain_score",
    "secondary_chain_score",
    "chaining_anchor_count",
    "ambiguous_bases",
    "minimap_divergence",
    "repetitive_seed_length",
    "placement_rank",
    "chain_rank",
    "donor_length",
    "segment_donor_span",
    "donor_span",
    "aligned_fraction",
    "donor_head_clipping",
    "donor_tail_clipping",
    "terminal_clipping",
    "aligned_bases",
    "alignment_block_length",
    "matching_bases",
    "identity",
    "mismatch_count",
    "insertion_bases",
    "deletion_bases",
    "difference_count",
    "difference_details",
    "features_fully_covered",
    "features_partially_covered",
    "features_missed",
    "span_status",
    "sequence_status",
    "placement_status",
    "mapq",
    "cigar",
    "cs",
]

DIFFERENCE_FIELDS = OWNERSHIP_FIELDS + [
    "placement_id",
    "chain_id",
    "donor_id",
    "frame",
    "kind",
    "donor_start",
    "donor_end",
    "target_contig",
    "target_start",
    "target_end",
    "donor_allele",
    "target_allele",
]

FOCUSED_FIELDS = OWNERSHIP_FIELDS + [
    "donor_id",
    "frame",
    "chain_id",
    "selected_for_focused_tracks",
    "focus_reason",
    "placement_status",
    "span_status",
    "sequence_status",
    "segment_count",
    "near_full_chain_count",
    "partial_chain_count",
    "placement_ids",
    "alignment_classes",
    "regions",
    "donor_length",
    "donor_span",
    "aligned_fraction",
    "matching_bases",
    "alignment_block_length",
    "identity",
    "difference_count",
    "features_fully_covered",
    "features_partially_covered",
    "features_missed",
]

FOCUS_KEY_FIELDS = [
    "donor_id",
    "sam_flag",
    "contig",
    "sam_pos",
    "cigar",
    "placement_id",
    "chain_id",
]

# This is the production policy switch for the additive focused tracks.  The
# full placement evidence is never filtered.  The two independent integration
# contracts intentionally restate the expected statuses, so a policy change
# must update those guards in lockstep rather than making them tautological.
FOCUSED_SPAN_STATUSES = frozenset(("end_to_end", "near_full"))


def reverse_complement(sequence):
    return sequence.translate(COMPLEMENT)[::-1]


def _read_cs_sequence(cs, offset):
    end = offset
    while end < len(cs) and cs[end] not in ":=*+-~":
        if not cs[end].isalpha():
            raise ValueError(f"invalid long-cs sequence character {cs[end]!r}")
        end += 1
    if end == offset:
        raise ValueError("long-cs operation has an empty sequence")
    return cs[offset:end], end


def parse_long_cs(cs, qstart, qend, tstart, tend, strand):
    """Parse and reconcile a minimap2 long-cs tag.

    The target cursor always moves from ``tstart`` toward ``tend``.  The donor
    cursor starts at ``qstart`` on plus and ``qend`` on minus.  Difference
    alleles and donor coordinates are returned in donor-forward orientation.
    """
    if strand not in ("+", "-"):
        raise ValueError(f"invalid PAF strand {strand!r}")
    if not (0 <= qstart <= qend) or not (0 <= tstart <= tend):
        raise ValueError("invalid PAF coordinate interval")
    if not cs:
        raise ValueError("empty long-cs tag")

    query_cursor = qstart if strand == "+" else qend
    target_cursor = tstart
    query_consumed = 0
    target_consumed = 0
    matching_bases = 0
    mismatch_count = 0
    insertion_bases = 0
    deletion_bases = 0
    differences = []

    def consume_query(length):
        nonlocal query_cursor, query_consumed
        if strand == "+":
            start = query_cursor
            end = query_cursor + length
            query_cursor = end
        else:
            start = query_cursor - length
            end = query_cursor
            query_cursor = start
        query_consumed += length
        return start, end

    offset = 0
    while offset < len(cs):
        op = cs[offset]
        offset += 1
        if op == ":":
            end = offset
            while end < len(cs) and cs[end].isdigit():
                end += 1
            if end == offset or int(cs[offset:end]) < 1:
                raise ValueError("malformed short-match operation in long-cs tag")
            length = int(cs[offset:end])
            offset = end
            consume_query(length)
            target_cursor += length
            target_consumed += length
            matching_bases += length
        elif op == "=":
            sequence, offset = _read_cs_sequence(cs, offset)
            length = len(sequence)
            consume_query(length)
            target_cursor += length
            target_consumed += length
            matching_bases += length
        elif op == "*":
            if offset + 2 > len(cs):
                raise ValueError("truncated substitution in long-cs tag")
            target_allele = cs[offset]
            query_allele = cs[offset + 1]
            if not target_allele.isalpha() or not query_allele.isalpha():
                raise ValueError("malformed substitution in long-cs tag")
            offset += 2
            donor_start, donor_end = consume_query(1)
            differences.append(
                {
                    "kind": "mismatch",
                    "donor_start": donor_start,
                    "donor_end": donor_end,
                    "target_start": target_cursor,
                    "target_end": target_cursor + 1,
                    "donor_allele": (
                        reverse_complement(query_allele).upper()
                        if strand == "-"
                        else query_allele.upper()
                    ),
                    "target_allele": target_allele.upper(),
                }
            )
            target_cursor += 1
            target_consumed += 1
            mismatch_count += 1
        elif op == "+":
            query_sequence, offset = _read_cs_sequence(cs, offset)
            donor_start, donor_end = consume_query(len(query_sequence))
            differences.append(
                {
                    "kind": "insertion",
                    "donor_start": donor_start,
                    "donor_end": donor_end,
                    "target_start": target_cursor,
                    "target_end": target_cursor,
                    "donor_allele": (
                        reverse_complement(query_sequence).upper()
                        if strand == "-"
                        else query_sequence.upper()
                    ),
                    "target_allele": "",
                }
            )
            insertion_bases += len(query_sequence)
        elif op == "-":
            target_sequence, offset = _read_cs_sequence(cs, offset)
            donor_point = query_cursor
            differences.append(
                {
                    "kind": "deletion",
                    "donor_start": donor_point,
                    "donor_end": donor_point,
                    "target_start": target_cursor,
                    "target_end": target_cursor + len(target_sequence),
                    "donor_allele": "",
                    "target_allele": target_sequence.upper(),
                }
            )
            target_cursor += len(target_sequence)
            target_consumed += len(target_sequence)
            deletion_bases += len(target_sequence)
        elif op == "~":
            match = re.match(r"([A-Za-z]{2})(\d+)([A-Za-z]{2})", cs[offset:])
            if not match or int(match.group(2)) < 1:
                raise ValueError("malformed intron/skipped-region operation in long-cs tag")
            token_length = len(match.group(0))
            length = int(match.group(2))
            differences.append(
                {
                    "kind": "deletion",
                    "donor_start": query_cursor,
                    "donor_end": query_cursor,
                    "target_start": target_cursor,
                    "target_end": target_cursor + length,
                    "donor_allele": "",
                    "target_allele": match.group(0),
                }
            )
            offset += token_length
            target_cursor += length
            target_consumed += length
            deletion_bases += length
        else:
            raise ValueError(f"unknown long-cs operation {op!r}")

    expected_query_cursor = qend if strand == "+" else qstart
    if query_cursor != expected_query_cursor:
        raise ValueError(
            f"long-cs query consumption {query_consumed} does not reconcile with "
            f"PAF donor span {qend - qstart}"
        )
    if target_cursor != tend:
        raise ValueError(
            f"long-cs target consumption {target_consumed} does not reconcile with "
            f"PAF target span {tend - tstart}"
        )
    return {
        "query_consumed": query_consumed,
        "target_consumed": target_consumed,
        "aligned_bases": (
            matching_bases
            + mismatch_count
            + insertion_bases
            + deletion_bases
        ),
        "matching_bases": matching_bases,
        "mismatch_count": mismatch_count,
        "insertion_bases": insertion_bases,
        "deletion_bases": deletion_bases,
        "difference_count": len(differences),
        "differences": differences,
    }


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
                raise ValueError(f"{path}:{line_number}: duplicate donor in FAI")
            lengths[fields[0]] = length
            order.append(fields[0])
    if not order:
        raise ValueError(f"{path}: empty donor FAI")
    return lengths, order


def parse_gff_attrs(text):
    attrs = {}
    for field in text.split(";"):
        if "=" not in field:
            continue
        key, value = field.split("=", 1)
        attrs.setdefault(key, unquote(value))
    return attrs


def read_features(path, donor_lengths):
    features = defaultdict(list)
    if path is None:
        return features
    label_counts = defaultdict(int)
    with open(path) as handle:
        for line_number, raw in enumerate(handle, 1):
            line = raw.rstrip("\r\n")
            if line == "##FASTA":
                break
            if not line or line.startswith("#"):
                continue
            fields = line.split("\t")
            if len(fields) != 9:
                raise ValueError(f"{path}:{line_number}: GFF3 feature must have 9 columns")
            donor_id = fields[0]
            try:
                start = int(fields[3]) - 1
                end = int(fields[4])
            except ValueError as exc:
                raise ValueError(f"{path}:{line_number}: invalid feature coordinates") from exc
            if start < 0 or end <= start:
                raise ValueError(f"{path}:{line_number}: invalid feature coordinates")
            # Validation already records opt-in unmatched seqids; they cover no donor.
            if donor_id not in donor_lengths:
                continue
            if end > donor_lengths[donor_id]:
                raise ValueError(f"{path}:{line_number}: feature outside donor bounds")
            attrs = parse_gff_attrs(fields[8])
            base_label = (
                attrs.get("ID")
                or attrs.get("Name")
                or f"{fields[2]}:{start}-{end}"
            )
            label_key = (donor_id, base_label)
            label_counts[label_key] += 1
            label = base_label
            if label_counts[label_key] > 1:
                label = f"{base_label}#{label_counts[label_key]}"
            features[donor_id].append(
                {"label": label, "start": start, "end": end, "type": fields[2]}
            )
    return features


def parse_paf_tags(fields):
    tags = {}
    for field in fields:
        match = PAF_TAG_RE.match(field)
        if not match:
            raise ValueError(f"malformed PAF optional field {field!r}")
        tag, value_type, value = match.groups()
        if tag in tags:
            raise ValueError(f"duplicate PAF tag {tag!r}")
        tags[tag] = (value_type, value)
    return tags


def _int_tag(tags, tag):
    try:
        value_type, value = tags[tag]
        if value_type != "i":
            raise ValueError
        return int(value)
    except (KeyError, ValueError) as exc:
        raise ValueError(f"PAF requires integer {tag} tag") from exc


def _optional_int_tag(tags, tag):
    if tag not in tags:
        return ""
    return _int_tag(tags, tag)


def _optional_float_tag(tags, tag):
    if tag not in tags:
        return ""
    value_type, value = tags[tag]
    if value_type != "f":
        raise ValueError(f"PAF {tag} tag must be floating point")
    try:
        return float(value)
    except ValueError as exc:
        raise ValueError(f"PAF {tag} tag must be floating point") from exc


def read_paf(path, frame, donor_lengths):
    records = []
    with open(path) as handle:
        for line_number, raw in enumerate(handle, 1):
            line = raw.rstrip("\r\n")
            if not line:
                continue
            fields = line.split("\t")
            if len(fields) < 12:
                raise ValueError(f"{path}:{line_number}: PAF row has fewer than 12 columns")
            try:
                qlen, qstart, qend = map(int, fields[1:4])
                tlen, tstart, tend = map(int, fields[6:9])
                nmatch, block_length, mapq = map(int, fields[9:12])
            except ValueError as exc:
                raise ValueError(f"{path}:{line_number}: invalid numeric PAF field") from exc
            donor_id, strand, contig = fields[0], fields[4], fields[5]
            if donor_id not in donor_lengths or qlen != donor_lengths[donor_id]:
                raise ValueError(f"{path}:{line_number}: PAF donor length disagrees with FAI")
            if not (0 <= qstart < qend <= qlen):
                raise ValueError(f"{path}:{line_number}: invalid donor PAF interval")
            if not (0 <= tstart < tend <= tlen):
                raise ValueError(f"{path}:{line_number}: invalid target PAF interval")
            tags = parse_paf_tags(fields[12:])
            flag = _int_tag(tags, "sf")
            secondary = bool(flag & 0x100)
            supplementary = bool(flag & 0x800)
            expected_class = (
                "secondary_supplementary"
                if secondary and supplementary
                else "secondary"
                if secondary
                else "supplementary"
                if supplementary
                else "primary"
            )
            try:
                alignment_class = tags["ac"][1]
                cs = tags["cs"][1]
                cigar = tags["cg"][1]
                md = tags["MD"][1]
            except KeyError as exc:
                raise ValueError(f"{path}:{line_number}: required PAF tag is absent") from exc
            if alignment_class != expected_class:
                raise ValueError(f"{path}:{line_number}: PAF flag/class disagreement")
            if _int_tag(tags, "is") != int(secondary) or _int_tag(tags, "su") != int(supplementary):
                raise ValueError(f"{path}:{line_number}: explicit flag-status tag disagreement")
            cs_metrics = parse_long_cs(cs, qstart, qend, tstart, tend, strand)
            if cs_metrics["matching_bases"] != nmatch:
                raise ValueError(f"{path}:{line_number}: PAF nmatch disagrees with long-cs")
            expected_block = (
                cs_metrics["matching_bases"]
                + cs_metrics["mismatch_count"]
                + cs_metrics["insertion_bases"]
                + cs_metrics["deletion_bases"]
            )
            if expected_block != block_length:
                raise ValueError(f"{path}:{line_number}: PAF block length disagrees with long-cs")
            record = {
                "donor_id": donor_id,
                "donor_length": qlen,
                "donor_start": qstart,
                "donor_end": qend,
                "strand": strand,
                "contig": contig,
                "target_length": tlen,
                "start": tstart,
                "end": tend,
                "matching_bases": nmatch,
                "alignment_block_length": block_length,
                "mapq": mapq,
                "frame": frame,
                "sam_flag": flag,
                "edit_distance": _int_tag(tags, "NM"),
                "alignment_score": _int_tag(tags, "AS"),
                "max_segment_score": _int_tag(tags, "ms"),
                "primary_chain_score": _int_tag(tags, "s1"),
                # minimap2 legitimately omits s2 on some secondary records.
                "secondary_chain_score": _optional_int_tag(tags, "s2"),
                "chaining_anchor_count": _optional_int_tag(tags, "cm"),
                "ambiguous_bases": _optional_int_tag(tags, "nn"),
                "minimap_divergence": (
                    _optional_float_tag(tags, "de")
                    if "de" in tags
                    else _optional_float_tag(tags, "dv")
                ),
                "repetitive_seed_length": _optional_int_tag(tags, "rl"),
                "is_secondary": secondary,
                "is_supplementary": supplementary,
                "alignment_class": alignment_class,
                "cigar": cigar,
                "cs": cs,
                "md": md,
                # Retain canonical-record NM for diagnostics, but never use it
                # as SA segment identity: SA:Z predates calmd recomputation.
                "nm": _int_tag(tags, "NM"),
                "sa": tags.get("SA", ("Z", ""))[1],
                **cs_metrics,
            }
            records.append(record)
    return records


def record_sort_key(record):
    return (
        record["donor_id"],
        record["frame"],
        record["contig"],
        record["start"],
        record["end"],
        record["strand"],
        record["donor_start"],
        record["donor_end"],
        record["alignment_class"],
        record["cigar"],
        record["cs"],
    )


def sa_cigar_geometry(cigar):
    """Return terminal clipping plus aligned query/target spans for an SA CIGAR."""
    operations = [(int(length), op) for length, op in CIGAR_RE.findall(cigar)]
    if not operations or "".join(f"{length}{op}" for length, op in operations) != cigar:
        raise ValueError(f"malformed SA/CIGAR value {cigar!r}")
    query_span = sum(length for length, op in operations if op in "MI=X")
    target_span = sum(length for length, op in operations if op in "MDN=X")
    if query_span < 1 or target_span < 1:
        raise ValueError(f"malformed SA/CIGAR value {cigar!r}")
    left_clip = 0
    leading_clip_indexes = set()
    for index, (length, op) in enumerate(operations):
        if op not in "SH":
            break
        left_clip += length
        leading_clip_indexes.add(index)
    right_clip = 0
    trailing_clip_indexes = set()
    for index in range(len(operations) - 1, -1, -1):
        length, op = operations[index]
        if op not in "SH":
            break
        right_clip += length
        trailing_clip_indexes.add(index)
    terminal_clip_indexes = leading_clip_indexes | trailing_clip_indexes
    if any(
        op in "SH" and index not in terminal_clip_indexes
        for index, (_length, op) in enumerate(operations)
    ):
        raise ValueError(f"malformed SA/CIGAR value {cigar!r}")
    # Retain terminal deletions in target_span: they consume the target interval
    # named by SA.  If only one representation drops one, fail rather than infer.
    return left_clip, right_clip, query_span, target_span


def sa_signature(record):
    # samtools calmd can recompute the record-level NM tag after minimap2 has
    # already embedded NM in SA:Z.  NM is therefore not a stable segment
    # identity field.  Minimap2's M-based SA CIGAR can also disagree with its
    # emitted EQX record's internal edit placement while preserving alignment
    # geometry.  SA is used only to link the segment; the record's long-cs stays
    # authoritative for alleles.  Fail on ambiguity rather than guessing.
    return (
        record["contig"],
        record["start"] + 1,
        record["strand"],
        sa_cigar_geometry(record["cigar"]),
        record["mapq"],
    )


def parse_sa(text):
    entries = []
    if not text:
        return entries
    for raw in text.rstrip(";").split(";"):
        if not raw:
            continue
        fields = raw.split(",")
        if len(fields) != 6:
            raise ValueError(f"malformed SA entry {raw!r}")
        try:
            # Parse the sixth (NM) field to retain strict SA validation, but do
            # not use it for matching; see sa_signature().
            _sa_nm = int(fields[5])
            entry = (
                fields[0],
                int(fields[1]),
                fields[2],
                sa_cigar_geometry(fields[3]),
                int(fields[4]),
            )
        except ValueError as exc:
            raise ValueError(f"malformed SA entry {raw!r}") from exc
        if entry[1] < 1 or entry[2] not in ("+", "-"):
            raise ValueError(f"malformed SA entry {raw!r}")
        entries.append(entry)
    if len(entries) != len(set(entries)):
        raise ValueError("duplicate SA entries are ambiguous")
    return entries


def build_split_chains(records):
    """Return reciprocal-SA connected components, rejecting unmatched links."""
    if not records:
        return []
    by_signature = defaultdict(list)
    parsed_sa = []
    for index, record in enumerate(records):
        by_signature[sa_signature(record)].append(index)
        parsed_sa.append(parse_sa(record.get("sa", "")))

    graph = [set() for _record in records]
    for index, entries in enumerate(parsed_sa):
        for entry in entries:
            candidates = [candidate for candidate in by_signature.get(entry, []) if candidate != index]
            if not candidates:
                raise ValueError(
                    f"unmatched SA link on donor {records[index]['donor_id']!r}: {entry}"
                )
            if len(candidates) != 1:
                raise ValueError(
                    f"ambiguous SA link on donor {records[index]['donor_id']!r}: {entry}"
                )
            other = candidates[0]
            if sa_signature(records[index]) not in parsed_sa[other]:
                raise ValueError(
                    f"non-reciprocal SA link on donor {records[index]['donor_id']!r}"
                )
            graph[index].add(other)
            graph[other].add(index)

    components = []
    seen = set()
    for start in range(len(records)):
        if start in seen:
            continue
        stack = [start]
        seen.add(start)
        component = []
        while stack:
            current = stack.pop()
            component.append(records[current])
            for neighbor in sorted(graph[current]):
                if neighbor not in seen:
                    seen.add(neighbor)
                    stack.append(neighbor)
        component.sort(key=record_sort_key)
        components.append(component)
    components.sort(key=lambda component: record_sort_key(component[0]))
    return components


def merge_intervals(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged


def interval_overlap(intervals, start, end):
    return sum(max(0, min(stop, end) - max(begin, start)) for begin, stop in intervals)


def feature_coverage(features, intervals):
    fully = []
    partially = []
    missed = []
    for feature in features:
        overlap = interval_overlap(intervals, feature["start"], feature["end"])
        length = feature["end"] - feature["start"]
        if overlap == length:
            fully.append(feature["label"])
        elif overlap:
            partially.append(feature["label"])
        else:
            missed.append(feature["label"])
    return fully, partially, missed


def stable_base(donor_id, frame):
    slug = SAFE_RE.sub("_", donor_id).strip("_") or "donor"
    digest = hashlib.sha1(donor_id.encode()).hexdigest()[:8]
    return f"donor_{slug}_{digest}.{frame}"


def annotate_frame(records, frame, donor_lengths, donor_order, features, near_full_fraction):
    ordered_records = sorted(records, key=record_sort_key)
    for previous, current in zip(ordered_records, ordered_records[1:]):
        if record_sort_key(previous) == record_sort_key(current):
            raise ValueError(
                f"duplicate donor alignment key in {frame} frame for "
                f"{current['donor_id']!r}"
            )
    grouped = defaultdict(list)
    for record in ordered_records:
        grouped[record["donor_id"]].append(record)

    rows = []
    inventory = []
    for donor_id in donor_order:
        donor_records = grouped[donor_id]
        donor_length = donor_lengths[donor_id]
        base = stable_base(donor_id, frame)
        if not donor_records:
            missed = [feature["label"] for feature in features.get(donor_id, [])]
            rows.append(
                {
                    **{field: "" for field in TSV_FIELDS},
                    "placement_id": f"{base}.p0000",
                    "chain_id": f"{base}.c0000",
                    "donor_id": donor_id,
                    "frame": frame,
                    "is_secondary": "false",
                    "is_supplementary": "false",
                    "alignment_class": "not_found",
                    "sam_flag": "",
                    "edit_distance": "",
                    "alignment_score": "",
                    "max_segment_score": "",
                    "primary_chain_score": "",
                    "secondary_chain_score": "",
                    "chaining_anchor_count": "",
                    "ambiguous_bases": "",
                    "minimap_divergence": "",
                    "repetitive_seed_length": "",
                    "placement_rank": 0,
                    "chain_rank": 0,
                    "donor_length": donor_length,
                    "segment_donor_span": 0,
                    "donor_span": 0,
                    "aligned_fraction": 0.0,
                    "donor_head_clipping": donor_length,
                    "donor_tail_clipping": donor_length,
                    "terminal_clipping": donor_length,
                    "aligned_bases": 0,
                    "alignment_block_length": 0,
                    "matching_bases": 0,
                    "identity": 0.0,
                    "mismatch_count": 0,
                    "insertion_bases": 0,
                    "deletion_bases": 0,
                    "difference_count": 0,
                    "difference_details": "[]",
                    "features_fully_covered": "[]",
                    "features_partially_covered": "[]",
                    "features_missed": json.dumps(missed, separators=(",", ":")),
                    "span_status": "not_found",
                    "sequence_status": "not_applicable",
                    "placement_status": "not_found",
                }
            )
            inventory.append(
                {
                    "donor_id": donor_id,
                    "placement_status": "not_found",
                    "chain_count": 0,
                    "near_full_chain_count": 0,
                    "partial_chain_count": 0,
                    "placement_count": 0,
                }
            )
            continue

        for placement_rank, record in enumerate(donor_records, 1):
            record["placement_rank"] = placement_rank
            record["placement_id"] = f"{base}.p{placement_rank:04d}"
        chains = build_split_chains(donor_records)
        chain_summaries = []
        for chain_rank, members in enumerate(chains, 1):
            intervals = merge_intervals(
                [(member["donor_start"], member["donor_end"]) for member in members]
            )
            donor_span = sum(end - start for start, end in intervals)
            aligned_fraction = donor_span / donor_length
            if donor_span == donor_length:
                span_status = "end_to_end"
            elif aligned_fraction >= near_full_fraction:
                span_status = "near_full"
            else:
                span_status = "partial"
            sequence_status = (
                "differences"
                if any(member["difference_count"] for member in members)
                else "exact"
            )
            fully, partially, missed = feature_coverage(
                features.get(donor_id, []), intervals
            )
            chain_summary = {
                "chain_rank": chain_rank,
                "chain_id": f"{base}.c{chain_rank:04d}",
                "members": members,
                "donor_span": donor_span,
                "aligned_fraction": aligned_fraction,
                "head_clipping": intervals[0][0],
                "tail_clipping": donor_length - intervals[-1][1],
                "span_status": span_status,
                "sequence_status": sequence_status,
                "fully": fully,
                "partially": partially,
                "missed": missed,
            }
            chain_summaries.append(chain_summary)

        near_count = sum(
            summary["span_status"] in ("end_to_end", "near_full")
            for summary in chain_summaries
        )
        partial_count = len(chain_summaries) - near_count
        if near_count == 0:
            placement_status = "partial_only"
        elif near_count == 1 and partial_count == 0:
            placement_status = "unique_near_full"
        elif near_count == 1:
            placement_status = "unique_near_full_with_partial_hits"
        else:
            placement_status = "multiple_near_full"

        for summary in chain_summaries:
            for member in summary["members"]:
                rows.append(
                    {
                        "placement_id": member["placement_id"],
                        "chain_id": summary["chain_id"],
                        "donor_id": donor_id,
                        "frame": frame,
                        "contig": member["contig"],
                        "start": member["start"],
                        "end": member["end"],
                        "strand": member["strand"],
                        "donor_start": member["donor_start"],
                        "donor_end": member["donor_end"],
                        "is_secondary": str(member["is_secondary"]).lower(),
                        "is_supplementary": str(member["is_supplementary"]).lower(),
                        "alignment_class": member["alignment_class"],
                        "sam_flag": member["sam_flag"],
                        "edit_distance": member["edit_distance"],
                        "alignment_score": member["alignment_score"],
                        "max_segment_score": member["max_segment_score"],
                        "primary_chain_score": member["primary_chain_score"],
                        "secondary_chain_score": member["secondary_chain_score"],
                        "chaining_anchor_count": member["chaining_anchor_count"],
                        "ambiguous_bases": member["ambiguous_bases"],
                        "minimap_divergence": member["minimap_divergence"],
                        "repetitive_seed_length": member["repetitive_seed_length"],
                        "placement_rank": member["placement_rank"],
                        "chain_rank": summary["chain_rank"],
                        "donor_length": donor_length,
                        "segment_donor_span": member["donor_end"] - member["donor_start"],
                        "donor_span": summary["donor_span"],
                        "aligned_fraction": f"{summary['aligned_fraction']:.9f}",
                        "donor_head_clipping": summary["head_clipping"],
                        "donor_tail_clipping": summary["tail_clipping"],
                        "terminal_clipping": summary["head_clipping"] + summary["tail_clipping"],
                        "aligned_bases": member["aligned_bases"],
                        "alignment_block_length": member["alignment_block_length"],
                        "matching_bases": member["matching_bases"],
                        "identity": f"{member['matching_bases'] / member['alignment_block_length']:.9f}",
                        "mismatch_count": member["mismatch_count"],
                        "insertion_bases": member["insertion_bases"],
                        "deletion_bases": member["deletion_bases"],
                        "difference_count": member["difference_count"],
                        "difference_details": json.dumps(member["differences"], separators=(",", ":")),
                        "features_fully_covered": json.dumps(summary["fully"], separators=(",", ":")),
                        "features_partially_covered": json.dumps(summary["partially"], separators=(",", ":")),
                        "features_missed": json.dumps(summary["missed"], separators=(",", ":")),
                        "span_status": summary["span_status"],
                        "sequence_status": summary["sequence_status"],
                        "placement_status": placement_status,
                        "mapq": member["mapq"],
                        "cigar": member["cigar"],
                        "cs": member["cs"],
                    }
                )
        inventory.append(
            {
                "donor_id": donor_id,
                "placement_status": placement_status,
                "chain_count": len(chain_summaries),
                "near_full_chain_count": near_count,
                "partial_chain_count": partial_count,
                "placement_count": len(donor_records),
            }
        )
    return rows, inventory


def gff_escape(value):
    return quote(str(value), safe="._:-,")


def focused_decision(span_status, sequence_status):
    """Return the focused-track selection and its explicit review reason."""
    if span_status not in FOCUSED_SPAN_STATUSES:
        return False, span_status
    if sequence_status == "exact":
        return True, "main_exact"
    if sequence_status == "differences":
        return True, "main_with_differences"
    raise ValueError(
        "focused-track policy selected an unsupported sequence status: "
        f"span_status={span_status!r}, sequence_status={sequence_status!r}"
    )


def build_focused_chain_table(rows, inventory):
    """Collapse records to chains and select main chains for focused tracks."""
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["donor_id"], row["chain_id"])].append(row)

    focused_rows = []
    selected_members = []
    for donor_summary in inventory:
        donor_id = donor_summary["donor_id"]
        donor_groups = [
            members
            for (group_donor, _chain_id), members in grouped.items()
            if group_donor == donor_id
        ]
        donor_groups.sort(key=lambda members: int(members[0]["chain_rank"]))
        for members in donor_groups:
            members.sort(
                key=lambda row: (
                    row["contig"],
                    int(row["start"] or 0),
                    int(row["end"] or 0),
                    row["placement_id"],
                )
            )
            first = members[0]
            selected, focus_reason = focused_decision(
                first["span_status"], first["sequence_status"]
            )
            if selected:
                selected_members.extend(members)

            located = [
                member for member in members if member["alignment_class"] != "not_found"
            ]
            matching_bases = sum(int(member["matching_bases"]) for member in located)
            block_length = sum(
                int(member["alignment_block_length"]) for member in located
            )
            identity = matching_bases / block_length if block_length else 0.0
            regions = [
                {
                    "contig": member["contig"],
                    "start": int(member["start"]),
                    "end": int(member["end"]),
                    "strand": member["strand"],
                    "placement_id": member["placement_id"],
                }
                for member in located
            ]
            focused_rows.append(
                {
                    **{field: first[field] for field in OWNERSHIP_FIELDS},
                    "donor_id": donor_id,
                    "frame": first["frame"],
                    "chain_id": first["chain_id"],
                    "selected_for_focused_tracks": str(selected).lower(),
                    "focus_reason": focus_reason,
                    "placement_status": first["placement_status"],
                    "span_status": first["span_status"],
                    "sequence_status": first["sequence_status"],
                    "segment_count": len(located),
                    "near_full_chain_count": donor_summary["near_full_chain_count"],
                    "partial_chain_count": donor_summary["partial_chain_count"],
                    "placement_ids": json.dumps(
                        [member["placement_id"] for member in located],
                        separators=(",", ":"),
                    ),
                    "alignment_classes": json.dumps(
                        sorted({member["alignment_class"] for member in located}),
                        separators=(",", ":"),
                    ),
                    "regions": json.dumps(regions, separators=(",", ":")),
                    "donor_length": first["donor_length"],
                    "donor_span": first["donor_span"],
                    "aligned_fraction": first["aligned_fraction"],
                    "matching_bases": matching_bases,
                    "alignment_block_length": block_length,
                    "identity": f"{identity:.9f}",
                    "difference_count": sum(
                        int(member["difference_count"]) for member in located
                    ),
                    "features_fully_covered": first["features_fully_covered"],
                    "features_partially_covered": first["features_partially_covered"],
                    "features_missed": first["features_missed"],
                }
            )
    return focused_rows, selected_members


def write_focus_keys(path, rows):
    output = []
    seen = set()
    for row in sorted(rows, key=record_sort_key):
        key = (
            row["donor_id"],
            int(row["sam_flag"]),
            row["contig"],
            int(row["start"]) + 1,
            row["cigar"],
        )
        if key in seen:
            raise ValueError(f"duplicate focused BAM selection key: {key!r}")
        seen.add(key)
        output.append(
            {
                "donor_id": key[0],
                "sam_flag": key[1],
                "contig": key[2],
                "sam_pos": key[3],
                "cigar": key[4],
                "placement_id": row["placement_id"],
                "chain_id": row["chain_id"],
            }
        )
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=FOCUS_KEY_FIELDS,
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(output)


def write_gff(path, rows, focused=False):
    located = [row for row in rows if row["alignment_class"] != "not_found"]
    located.sort(
        key=lambda row: (
            row["contig"],
            int(row["start"]),
            int(row["end"]),
            row["placement_id"],
        )
    )
    with open(path, "w") as handle:
        handle.write("##gff-version 3\n")
        for row in located:
            attributes = {
                **{field: row[field] for field in OWNERSHIP_FIELDS},
                "ID": row["placement_id"],
                "Name": row["placement_id"],
                "donor_id": row["donor_id"],
                "chain_id": row["chain_id"],
                "alignment_class": row["alignment_class"],
                "sam_flag": row["sam_flag"],
                "alignment_score": row["alignment_score"],
                "edit_distance": row["edit_distance"],
                "placement_rank": row["placement_rank"],
                "chain_rank": row["chain_rank"],
                "span_status": row["span_status"],
                "sequence_status": row["sequence_status"],
                "placement_status": row["placement_status"],
                "aligned_fraction": row["aligned_fraction"],
                "identity": row["identity"],
                "difference_count": row["difference_count"],
                "is_secondary": str(row["is_secondary"]).lower(),
                "is_supplementary": str(row["is_supplementary"]).lower(),
            }
            if focused:
                attributes["focused"] = "true"
                attributes["display_label"] = (
                    f"{row['donor_id']}:{row['span_status']}:{row['sequence_status']}"
                )
            attr_text = ";".join(
                f"{key}={gff_escape(value)}" for key, value in attributes.items()
            )
            handle.write(
                "\t".join(
                    [
                        str(row["contig"]),
                        "schav",
                        "focused_donor_placement" if focused else "donor_placement",
                        str(int(row["start"]) + 1),
                        str(row["end"]),
                        ".",
                        str(row["strand"]),
                        ".",
                        attr_text,
                    ]
                )
                + "\n"
            )


def write_differences(path, rows):
    output = []
    for row in rows:
        if row["alignment_class"] == "not_found":
            continue
        for detail in json.loads(row["difference_details"]):
            output.append(
                {
                    **{field: row[field] for field in OWNERSHIP_FIELDS},
                    "placement_id": row["placement_id"],
                    "chain_id": row["chain_id"],
                    "donor_id": row["donor_id"],
                    "frame": row["frame"],
                    "kind": detail["kind"],
                    "donor_start": detail["donor_start"],
                    "donor_end": detail["donor_end"],
                    "target_contig": row["contig"],
                    "target_start": detail["target_start"],
                    "target_end": detail["target_end"],
                    "donor_allele": detail["donor_allele"],
                    "target_allele": detail["target_allele"],
                }
            )
    output.sort(
        key=lambda row: (
            row["placement_id"],
            row["target_start"],
            row["target_end"],
            row["kind"],
            row["donor_start"],
        )
    )
    with open(path, "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=DIFFERENCE_FIELDS, delimiter="\t")
        writer.writeheader()
        writer.writerows(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paf", required=True)
    parser.add_argument("--target-meta", required=True)
    parser.add_argument("--donor-fai", required=True)
    parser.add_argument("--donor-gff")
    parser.add_argument("--alignment-policy", required=True)
    parser.add_argument("--near-full-fraction", required=True, type=float)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--out-focus-keys", required=True)
    args = parser.parse_args()

    try:
        with open(args.target_meta) as handle:
            meta = json.load(handle)
        ownership = {field: meta[field] for field in OWNERSHIP_FIELDS}
        frame = meta["target"]
        if frame not in ("reference", "observed"):
            raise ValueError("target must be reference or observed")
        with open(args.alignment_policy) as handle:
            policy = json.load(handle)
        policy.update(ownership)
        policy.update(origin_frame=meta["origin_frame"], donor_topology="linear",
                      donor_warnings=meta.get("donor_warnings", []))
        donor_lengths, donor_order = read_fai(args.donor_fai)
        features = read_features(args.donor_gff, donor_lengths)
        records = read_paf(args.paf, frame, donor_lengths)
        target_lengths = {contig["seqid"]: contig["length"] for contig in meta["contigs"]}
        if any(target_lengths.get(record["contig"]) != record["target_length"] for record in records):
            raise ValueError("PAF target lengths disagree with target metadata")
        rows, donor_inventory = annotate_frame(
            records, frame, donor_lengths, donor_order, features,
            args.near_full_fraction,
        )
        for row in rows:
            row.update(ownership)
        focused, selected = build_focused_chain_table(rows, donor_inventory)
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        for filename, fields, table in (
            ("full.placements.tsv", TSV_FIELDS, rows),
            ("focused.placements.tsv", FOCUSED_FIELDS, focused),
        ):
            with (out / filename).open("w", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields, delimiter="\t",
                                        lineterminator="\n")
                writer.writeheader()
                writer.writerows(table)
        write_gff(out / "full.placements.gff3", rows)
        write_gff(out / "focused.placements.gff3", selected, focused=True)
        write_focus_keys(args.out_focus_keys, selected)
        write_differences(out / "differences.tsv", rows)
        inventory = {
            "schema_version": 1,
            **ownership,
            "assembly_key": meta["assembly_key"],
            "origin_frame": meta["origin_frame"],
            "contigs": meta["contigs"],
            "near_full_fraction": args.near_full_fraction,
            "alignment_policy": policy,
            "focused_track_policy": {
                "schema_version": 1,
                "selected_span_statuses": sorted(FOCUSED_SPAN_STATUSES),
                "sequence_status_filter": None,
                "partial_and_absent_reported_in_focused_table": True,
                "full_evidence_unchanged": True,
            },
            "frames": {frame: {"donors": donor_inventory}},
        }
        for filename, value in (("placement_inventory.json", inventory),
                                ("alignment_policy.json", policy)):
            with (out / filename).open("w") as handle:
                json.dump(value, handle, indent=2)
                handle.write("\n")
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    print(f"Wrote {len(rows)} {frame} inventory rows; focused tracks select "
          f"{len(selected)} records", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
