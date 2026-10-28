import csv
import unittest

from support import scratch
from input_formats import fasta_records
from make_read_fixtures import LENGTHS, make_frame_fixture
from read_frames import frame_row, owning_frame, prepare_frames, to_original, to_rotated


class ReadFrameTests(unittest.TestCase):
    def test_exact_boundaries_and_bijection(self):
        # Expectations are explicit, independent of the implementation's arithmetic.
        bounds = {1: (0, 0, 0), 2: (1, 0, 1), 3: (1, 0, 2),
                  10: (5, 2, 7), 11: (5, 2, 8), 4096: (2048, 1024, 3072)}
        for length in LENGTHS:
            shift, start, end = bounds[length]
            with self.subTest(length=length):
                self.assertEqual(frame_row(dict(seqid="c", length=length, topology="circular")),
                                 ("c", length, shift, start, end))
                self.assertEqual(sorted(to_rotated(p, length) for p in range(length)), list(range(length)))
                self.assertEqual([to_original(to_rotated(p, length), length) for p in range(length)], list(range(length)))
                self.assertEqual([to_rotated(to_original(r, length), length) for r in range(length)], list(range(length)))
                owners = [owning_frame(p, length) for p in range(length)]
                self.assertEqual(owners, ["rotated"] * start + ["original"] * (end - start) + ["rotated"] * (length - end))
                self.assertEqual(len(owners), length)
        self.assertEqual([to_original(r, 10) + 1 for r in range(10)], [6, 7, 8, 9, 10, 1, 2, 3, 4, 5])
        self.assertEqual([to_original(r, 11) + 1 for r in range(11)], [6, 7, 8, 9, 10, 11, 1, 2, 3, 4, 5])

    def test_complete_rotated_fasta_and_reference_identity(self):
        root = scratch("read-frames")
        records, contigs = make_frame_fixture(root)
        prepare_frames(root / "original.fasta", contigs, root)
        rotated = list(fasta_records(root / "rotated.fasta"))
        self.assertEqual([header.split()[0] for header, _ in rotated], [name for name, _ in records])
        for (header, sequence), (name, original) in zip(rotated, records):
            self.assertEqual(header, name + " original description")
            self.assertEqual(len(sequence), len(original))
            self.assertEqual("".join(sequence[to_rotated(p, len(original))] for p in range(len(original))), original)
        with (root / "frames.tsv").open() as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        self.assertEqual([r["contig"] for r in rows], [name for name, _ in records])

    def test_linear_keeps_only_original_and_full_ownership(self):
        root = scratch("read-frames-linear")
        records, contigs = make_frame_fixture(root, circular=False)
        before = (root / "original.fasta").read_bytes()
        prepare_frames(root / "original.fasta", contigs, root)
        self.assertEqual((root / "original.fasta").read_bytes(), before)
        self.assertFalse((root / "rotated.fasta").exists())
        for contig in contigs:
            self.assertEqual(frame_row(contig), (contig["seqid"], contig["length"], 0, 0, contig["length"]))

    def test_mixed_topology_is_not_silently_extended(self):
        root = scratch("read-frames-mixed")
        _, contigs = make_frame_fixture(root)
        contigs[-1]["topology"] = "linear"
        with self.assertRaisesRegex(ValueError, "one declared topology"):
            prepare_frames(root / "original.fasta", contigs, root)
