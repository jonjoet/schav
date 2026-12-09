#!/usr/bin/env python3
"""Prepare unchanged linear donor sequences.

Adapted from cc_gcev ff07be6 (MIT; see THIRD_PARTY_LICENSES.txt).
Circular header metadata warns; it never changes donor coordinates/topology.
"""
import argparse
import json
import sys
from pathlib import Path

from input_formats import CIRCULAR_HEADER_RE, fasta_records


def prepare(fasta, out_fasta, out_inventory, compressed=False):
    donors, warnings = [], []
    with open(out_fasta, "w") as handle:
        for header, sequence in fasta_records(fasta, compressed):
            donor_id = header.split()[0]
            if CIRCULAR_HEADER_RE.search(header):
                warnings.append(f"{fasta}: donor {donor_id}: circular header metadata ignored; placed linearly")
            handle.write(">" + header + "\n")
            for offset in range(0, len(sequence), 60):
                handle.write(sequence[offset:offset + 60] + "\n")
            donors.append(dict(donor_id=donor_id, length=len(sequence), topology="linear", feature_count=0))
    inventory = dict(schema_version=1, topology="linear", origin_frame="original", donors=donors, warnings=warnings)
    Path(out_inventory).write_text(json.dumps(inventory, indent=2) + "\n")
    for message in warnings:
        print("WARNING: " + message, file=sys.stderr)
    return inventory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fasta", required=True)
    parser.add_argument("--out-fasta", required=True)
    parser.add_argument("--out-inventory", required=True)
    parser.add_argument("--compressed", action="store_true")
    args = parser.parse_args()
    prepare(args.fasta, args.out_fasta, args.out_inventory, args.compressed)


if __name__ == "__main__":
    main()
