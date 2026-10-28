#!/usr/bin/env python3
"""Small M2 arithmetic fixtures; mapper/count fixtures are added in phase 2."""
import argparse
import json
from pathlib import Path

LENGTHS = (1, 2, 3, 10, 11, 4096)


def make_frame_fixture(out, circular=True):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    # Deliberately nonalphabetical FAI order; frame selection must preserve it.
    records = [(f"z{length}", ("AcgTn" * (length // 5 + 1))[:length]) for length in LENGTHS]
    records += [("a_last", "AACCGGTTNAC")]
    with (out / "original.fasta").open("w") as handle:
        for name, sequence in records:
            handle.write(f">{name} original description\n{sequence}\n")
    contigs = [dict(seqid=name, length=len(sequence), topology="circular" if circular else "linear")
               for name, sequence in records]
    (out / "contigs.json").write_text(json.dumps(contigs, indent=2) + "\n")
    return records, contigs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    make_frame_fixture(parser.parse_args().out)
