import gzip
from pathlib import Path
import unittest

from support import scratch
from read_composition import COLUMNS, count_fields, fractions, observation_counts, summarize


def reference(root, records):
    offset = 0
    with (root / "reference.fasta").open("wb") as fasta, (root / "reference.fasta.fai").open("w") as fai:
        for name, sequence in records:
            header = f">{name}\n".encode()
            fasta.write(header)
            offset += len(header)
            fai.write(f"{name}\t{len(sequence)}\t{offset}\t{len(sequence)}\t{len(sequence) + 1}\n")
            fasta.write(sequence.encode() + b"\n")
            offset += len(sequence) + 1
    return root / "reference.fasta", root / "reference.fasta.fai"


class ReadCompositionTests(unittest.TestCase):
    def test_exact_strands_and_fraction_denominator(self):
        counts = observation_counts(b".,Cg", b"????", 4, b"A")
        self.assertEqual(counts, [1, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0])
        self.assertEqual(fractions("A", counts), ["0.5", "0.25", "0.25", "0", "0.5", "0.5"])

    def test_ambiguity_deletion_skip_and_indel_markup(self):
        counts = observation_counts(b".,CN*>", b"??????", 6, b"A")
        self.assertEqual(sum(counts), 6)
        self.assertEqual(sum(counts[:8]), 3)
        self.assertEqual(fractions("A", counts), ["0.666666666667", "0.333333333333", "0", "0", "0.666666666667", "0.333333333333"])
        both = observation_counts(b"^F.+2AC-2gg$,Nn*#><", b"????????", 8, b"A")
        self.assertEqual(both, [1, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1])
        ambiguity = observation_counts(b"AC", b"??", 2, b"N")
        self.assertEqual(fractions("N", ambiguity), ["0.5", "0.5", "0", "0", "", ""])
        self.assertEqual(fractions("A", [0] * 14), [""] * 6)
        self.assertEqual(observation_counts(b"*", b"*", 0, b"A"), [0] * 14)

    def test_full_position_table_and_location_errors(self):
        root = scratch("composition-table")
        fasta, fai = reference(root, [("z", "AN"), ("a_uncovered", "A")])
        valid = b"z\t1\tA\t6\t.,CN*>\t??????\nz\t2\tN\t2\tAC\t??\na_uncovered\t1\tA\t0\t*\t*\n"
        with gzip.open(root / "pileup.gz", "wb") as handle:
            handle.write(valid)
        summarize(root / "pileup.gz", fasta, fai, "original", root / "counts.gz")
        with gzip.open(root / "counts.gz", "rt") as handle:
            rows = [row.rstrip("\n").split("\t") for row in handle]
        self.assertEqual(rows[0], ["#" + COLUMNS[0], *COLUMNS[1:]])
        self.assertEqual(rows[2][-2:], ["", ""])
        self.assertEqual(rows[3][4:6], ["0", "0"])
        self.assertEqual(rows[3][-6:], [""] * 6)
        for invalid, location in ((valid.replace(b".,CN*>", b".,C+2A"), "z:1"),
                (valid.replace(b"z\t2", b"z\t3"), "z:2"), (valid.replace(b"z\t1\tA", b"z\t1\tC"), "z:1"),
                (valid[:-10], "a_uncovered:1")):
            with gzip.open(root / "bad.gz", "wb") as handle:
                handle.write(invalid)
            with self.assertRaisesRegex(ValueError, location):
                summarize(root / "bad.gz", fasta, fai, "original", root / "bad-counts.gz")

    def test_malformed_or_policy_violating_observations_fail(self):
        for bases in (b"^", b".+0A", b".+3AC", b".+1Z", b".$+1A", b".", b".Z", b"..-"):
            with self.subTest(bases=bases), self.assertRaises(ValueError):
                observation_counts(bases, b"??", 2, b"A")
        with self.assertRaisesRegex(ValueError, "quality"):
            observation_counts(b".", b"!", 1, b"A")
