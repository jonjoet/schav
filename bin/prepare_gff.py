#!/usr/bin/env python3
"""Retain the supplied GFF source; sort only its feature section for tabix."""
import argparse
import gzip
import shutil
from pathlib import Path


def prepare_gff(source, output_source, output_features, compressed=False):
    opener = gzip.open if compressed else open
    with opener(source, "rb") as handle, open(output_source, "wb") as out:
        shutil.copyfileobj(handle, out)
    rows = []
    with open(output_source, encoding="utf-8-sig") as handle:
        for line in handle:
            if line.rstrip("\r\n") == "##FASTA":
                break
            if line.strip() and not line.startswith("#"):
                fields = line.rstrip("\r\n").split("\t")
                rows.append((fields[0], int(fields[3]), int(fields[4]), line.rstrip("\r\n")))
    with open(output_features, "w") as handle:
        handle.write("##gff-version 3\n")
        for _seqid, _start, _end, line in sorted(rows, key=lambda r: r[:3]):
            handle.write(line + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    parser.add_argument("--out-source", required=True)
    parser.add_argument("--out-features", required=True)
    parser.add_argument("--compressed", action="store_true")
    args = parser.parse_args()
    prepare_gff(args.source, args.out_source, args.out_features, args.compressed)


if __name__ == "__main__":
    main()
