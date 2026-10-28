#!/usr/bin/env python3
"""Prepare original/half-rotated read frames and their coordinate ownership map."""
import argparse
import csv
import json
from pathlib import Path

from input_formats import fasta_records

FRAME_COLUMNS = ("contig", "length", "shift", "original_start", "original_end")


def frame_row(contig):
    length = contig["length"]
    circular = contig["topology"] == "circular"
    return (contig["seqid"], length, length // 2 if circular else 0,
            length // 4 if circular else 0, (3 * length) // 4 if circular else length)


def to_rotated(position, length):
    return (position - length // 2) % length


def to_original(position, length):
    return (position + length // 2) % length


def owning_frame(position, length):
    return "original" if length // 4 <= position < (3 * length) // 4 else "rotated"


def prepare_frames(source, contigs, out):
    """Keep complete FASTA context, record order, headers, IDs and base case."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    # The public input schema currently declares one topology for the whole FASTA.
    topologies = {c["topology"] for c in contigs}
    if topologies not in ({"linear"}, {"circular"}):
        raise ValueError("read frames require one declared topology per FASTA")
    with (out / "frames.tsv").open("w", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
        writer.writerow(FRAME_COLUMNS)
        writer.writerows(frame_row(c) for c in contigs)
    if topologies == {"linear"}:
        return
    with (out / "rotated.fasta").open("w") as handle:
        records = iter(fasta_records(source))
        for contig in contigs:
            header, sequence = next(records, ("", ""))
            if not header or header.split()[0] != contig["seqid"] or len(sequence) != contig["length"]:
                raise ValueError(f"read frame FASTA differs from validated contig {contig['seqid']!r}")
            # shortcut: rotation holds one sequence contig in memory; use indexed block copying if it exceeds task memory.
            shift = contig["length"] // 2
            sequence = sequence[shift:] + sequence[:shift]
            handle.write(">" + header + "\n")
            for start in range(0, len(sequence), 60):
                handle.write(sequence[start:start + 60] + "\n")
        if next(records, None) is not None:
            raise ValueError("read frame FASTA has extra contigs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fasta", required=True)
    parser.add_argument("--meta", required=True)
    parser.add_argument("--out", default=".")
    args = parser.parse_args()
    prepare_frames(args.fasta, json.loads(Path(args.meta).read_text())["contigs"], args.out)
