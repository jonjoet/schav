import csv
import gzip
import json
import unittest

from support import scratch
from input_formats import fasta_records
from make_read_fixtures import LENGTHS, make_frame_fixture
from read_frames import frame_row, owning_frame, prepare_frames, to_original, to_rotated
from read_composition import COLUMNS, count_fields
from select_read_frames import select, coverage_rows
from test_read_composition import reference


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

    def selected_case(self, lengths=LENGTHS, circular=True, nonconstant=False, uncovered=False):
        root = scratch("frame-selection")
        records = [(f"z{length}", ("ACGTN" * (length // 5 + 1))[:length] if nonconstant else "A" * length) for length in lengths]
        records.append(("a_last", "A" * 11))
        fasta, fai = reference(root, records)
        contigs = [dict(seqid=name, length=len(sequence), topology="circular" if circular else "linear") for name, sequence in records]
        prepare_frames(fasta, contigs, root)
        frames = {}
        for frame in (["original", "rotated"] if circular else ["original"]):
            counts_path, coverage_path = root / (frame + ".counts.gz"), root / (frame + ".coverage.gz")
            with gzip.open(counts_path, "wt") as counts, gzip.open(coverage_path, "wt") as coverage:
                counts.write("#" + "\t".join(COLUMNS) + "\n")
                for name, sequence in records:
                    length = len(sequence)
                    values = [2, 0] + [0] * 12 if frame == "original" else [0, 0, 3, 0] + [0] * 10
                    shifted = sequence if frame == "original" else sequence[length // 2:] + sequence[:length // 2]
                    for pos, ref in enumerate(shifted, 1):
                        fields = count_fields(name, pos, ref, frame, sum(values), values)
                        fields[-6:] = ["999"] * 6  # Fractions must be recomputed from selected counts.
                        counts.write("\t".join(fields) + "\n")
                    if not (uncovered and name == "a_last"):
                        coverage.write(f"{name}\t0\t{length}\t{sum(values)}\n")
            frames[frame] = dict(counts=str(counts_path), coverage=str(coverage_path), fasta=str(fasta), fai=str(fai), frame_map=str(root / "frames.tsv"))
        job = dict(meta=dict(contigs=contigs), frames=frames, enabled_consumers=["read_coverage", "read_composition"])
        return root, job, records

    def test_exact_whole_rows_intervals_and_contig_order(self):
        root, job, records = self.selected_case()
        select(job, root / "selected")
        with (root / "selected/composition.counts.tsv").open() as handle:
            rows = list(csv.DictReader(handle, delimiter="\t"))
        expected = [(name, pos + 1) for name, sequence in records for pos in range(len(sequence))]
        self.assertEqual([(r["#contig"], int(r["pos"])) for r in rows], expected)
        coverage = []
        for line in (root / "selected/coverage.bedgraph").read_text().splitlines():
            name, start, end, value = line.split("\t")
            coverage += [(name, pos + 1, int(value)) for pos in range(int(start), int(end))]
        for row, (name, pos, value) in zip(rows, coverage):
            length = next(len(sequence) for chrom, sequence in records if chrom == name)
            original = length // 4 <= pos - 1 < (3 * length) // 4
            self.assertEqual(row["source_frame"], "original" if original else "rotated")
            self.assertEqual(int(row["acgt_depth"]), 2 if original else 3)
            self.assertEqual(value, 2 if original else 3)
            self.assertEqual([row["A_fwd"], row["C_fwd"], row["ref_fraction"], row["nonref_fraction"]],
                             ["2", "0", "1", "0"] if original else ["0", "3", "0", "1"])
        self.assertEqual(len(coverage), len(expected))

    def test_zero_fill_and_undefined_gaps(self):
        root, job, records = self.selected_case(lengths=(10, 11), nonconstant=True, uncovered=True)
        select(job, root / "selected")
        coverage = (root / "selected/coverage.bedgraph").read_text().splitlines()
        self.assertFalse((root / "selected/spools").exists())
        self.assertEqual(coverage[-1], "a_last\t0\t11\t0")
        # REF=N produces a gap for ref/nonref; defined zeroes remain explicit.
        ref = (root / "selected/composition.ref.bedgraph").read_text()
        self.assertNotIn("z10\t4\t5\t", ref)
        # Sequence ACGTN: rotated C-only rows give REF=0 at A and REF=1 at C;
        # original A-only rows at G/T have defined REF=0, followed by the N gap.
        self.assertIn("z10\t0\t1\t0", ref)
        self.assertIn("z10\t1\t2\t1", ref)
        self.assertIn("z10\t2\t4\t0", ref)

    def test_entire_target_with_no_defined_fractions(self):
        root, job, records = self.selected_case(lengths=(3,))
        job["enabled_consumers"] = ["read_composition"]
        for frame, paths in job["frames"].items():
            with gzip.open(paths["counts"], "wt") as handle:
                handle.write("#" + "\t".join(COLUMNS) + "\n")
                for name, sequence in records:
                    for pos in range(1, len(sequence) + 1):
                        handle.write("\t".join(count_fields(name, pos, "A", frame, 0, [0] * 14)) + "\n")
        select(job, root / "selected")
        report = json.loads((root / "selected/selection.json").read_text())
        self.assertEqual(report["metrics"]["depth"]["status"], "available")
        for metric in ("A", "C", "G", "T", "ref", "nonref"):
            self.assertEqual(report["metrics"][metric]["reason"], "no_defined_positions")
            self.assertEqual((root / f"selected/composition.{metric}.bedgraph").read_bytes(), b"")
        self.assertFalse((root / "selected/coverage.bedgraph").exists())

    def test_interval_splitting_at_ownership_and_modular_wrap(self):
        root, job, records = self.selected_case(lengths=(11,))
        for frame, paths in job["frames"].items():
            with gzip.open(paths["coverage"], "wt") as handle:
                for name, sequence in records:
                    handle.write(f"{name}\t0\t2\t7\n{name}\t2\t8\t9\n{name}\t8\t11\t4\n")
        select(job, root / "selected")
        for line in (root / "selected/coverage.bedgraph").read_text().splitlines():
            name, start, end, value = line.split("\t")
            for p in range(int(start), int(end)):
                source = p if 2 <= p < 8 else (p - 5) % 11
                self.assertEqual(int(value), 7 if source < 2 else (9 if source < 8 else 4))

    def test_linear_and_selected_reference_identity(self):
        root, job, _ = self.selected_case(lengths=(11,), circular=False, nonconstant=True)
        select(job, root / "selected")
        self.assertTrue(all("\toriginal\t" in line for line in (root / "selected/composition.counts.tsv").read_text().splitlines()[1:]))
        root, job, _ = self.selected_case(lengths=(11,), nonconstant=True)
        path = job["frames"]["rotated"]["counts"]
        with gzip.open(path, "rt") as handle:
            text = handle.read()
        lines = text.splitlines()
        # Rotated position 4 maps to original position 9, owned by rotated.
        fields = lines[4].split("\t")
        fields[2] = "Z"
        lines[4] = "\t".join(fields)
        with gzip.open(path, "wt") as handle:
            handle.write("\n".join(lines) + "\n")
        with self.assertRaisesRegex(ValueError, "selected REF"):
            select(job, root / "selected")
        self.assertTrue((root / "selected/spools/counts.middle.tsv").exists())
