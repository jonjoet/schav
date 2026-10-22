#!/usr/bin/env python3
"""Rewrap validated FASTA records without changing headers or bases."""
import argparse
from input_formats import fasta_records


def prepare_fasta(source, destination, compressed=False):
    with open(destination, "w") as handle:
        for header, sequence in fasta_records(source, compressed):
            handle.write(">" + header + "\n")
            for offset in range(0, len(sequence), 60):
                handle.write(sequence[offset:offset + 60] + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--compressed", action="store_true")
    args = parser.parse_args()
    prepare_fasta(args.source, args.out, args.compressed)
