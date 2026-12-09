import unittest

from support import options, scratch, validate, write_table
from make_read_fixtures import make_capstone_fixture, make_mapper_fixture
from input_formats import fasta_records


class ReadSelectionTests(unittest.TestCase):
    def test_prepared_capstone_tables_have_exact_logical_and_frame_jobs(self):
        root = scratch("read-capstone-recipe")
        expected = make_capstone_fixture(root)
        normalized, report, rows = validate(root)
        self.assertTrue(normalized["valid"], report)
        plan = normalized["plan"]
        self.assertEqual(plan["produced_groups"], expected["produced_groups"])
        selected = [row for row in rows if row["operation"] == "read_composition" and row["selection"] == "selected"]
        self.assertEqual(len(selected), expected["logical_jobs"])
        groups = {group["group"]: group for group in plan["groups"]}
        samples = {sample["sample"]: sample for sample in plan["samples"]}
        frames = 0
        for row in selected:
            target = groups[row["group"]]["reference"] if row["target"] == "reference" else samples[row["sample"]]["assembly"]
            frames += 2 if target["topology"] == "circular" else 1
        self.assertEqual(frames, expected["frame_jobs"])

    def test_mapper_recipe_prepares_separate_simple_and_long_inputs(self):
        root = scratch("read-mapper-recipe")
        make_mapper_fixture(root)
        self.assertEqual([len(sequence) for _, sequence in fasta_records(root / "circles.fasta")], [4096, 4099])
        long_lines = (root / "ont_long.fastq").read_text().splitlines()
        self.assertEqual([len(sequence) for sequence in long_lines[1::4]], [3500, 4096, 5000, 9000])
        simple_lines = (root / "ont_simple.fastq").read_text().splitlines()
        self.assertEqual(len(simple_lines) // 4, 20)
        self.assertEqual({len(sequence) for sequence in simple_lines[1::4]}, {800})
        self.assertTrue(set(simple_lines[::4]).isdisjoint(long_lines[::4]))

    def case(self):
        root = scratch("read-selection")
        for name in ("ref", "A", "B", "donor"):
            (root / f"{name}.fasta").write_text(f">{name}\nACGTACGTACGT\n")
        for name in ("ont", "single", "R1", "R2"):
            (root / f"{name}.fastq").write_text("@r\nACGT\n+\nIIII\ninvalid later record\n")
        write_table(root, "groups", [
            ["shared", "ref.fasta", "", "circular", "donor.fasta", ""],
            ["repeat", "ref.fasta", "", "circular", "", ""],
            ["own", "", "", "", "", ""],
            ["reference_only", "ref.fasta", "", "linear", "", ""],
        ])
        write_table(root, "assignments", [
            ["A", "shared", "A.fasta", "", "circular"], ["B", "shared", "B.fasta", "", "linear"],
            ["A", "repeat", "A.fasta", "", "circular"],
            ["A", "own", "A.fasta", "", "circular"], ["B", "own", "B.fasta", "", "linear"],
            ["R", "reference_only", "", "", ""],
        ])
        write_table(root, "reads", [
            ["A", "ont", "ont", "ont.fastq", ""],
            ["A", "single", "illumina", "single.fastq", ""],
            ["A", "paired", "illumina", "R1.fastq", "R2.fastq"],
            ["B", "ont", "ont", "ont.fastq", ""], ["R", "ont", "ont", "ont.fastq", ""],
        ])
        return root

    def test_exact_selected_keys_and_read_only_bundles(self):
        normalized, report, rows = validate(self.case())
        self.assertTrue(normalized["valid"], report)
        expected = {
            ("shared", sample, read, target) for sample, read in
            (("A", "ont"), ("A", "single"), ("A", "paired"), ("B", "ont"))
            for target in ("reference", "observed")
        } | {("repeat", "A", read, target) for read in ("ont", "single", "paired") for target in ("reference", "observed")} | {
            ("own", sample, read, "observed") for sample, read in
            (("A", "ont"), ("A", "single"), ("A", "paired"), ("B", "ont"))
        } | {("reference_only", "R", "ont", "reference")}
        for operation in ("read_coverage", "read_composition"):
            selected = [r for r in rows if r["operation"] == operation and r["selection"] == "selected"]
            actual = {(r["group"], r["sample"], r["read_input"], r["target"]) for r in selected}
            self.assertEqual(actual, expected)
            self.assertEqual(len(selected), len(expected))
        plan = normalized["plan"]
        self.assertEqual(plan["produced_groups"], ["shared", "repeat", "own", "reference_only"])
        self.assertEqual(plan["groups_without_analysis"], [])
        self.assertEqual(sum(r["selection"] == "selected" and r["operation"] == "jbrowse_bundle" for r in rows), 4)
        self.assertTrue(all("milestone 2" in r["detail"] for r in rows if r["reason"] == "unavailable_release"))
        paired = next(s for s in plan["samples"] if s["sample"] == "A")["read_inputs"][2]
        self.assertTrue(plan["files"][paired["file_id"]]["source"].endswith("R1.fastq"))
        self.assertTrue(plan["files"][paired["mate_file_id"]]["source"].endswith("R2.fastq"))

    def test_target_and_consumer_switches_remain_independent(self):
        for reference, observed in ((True, False), (False, True), (False, False)):
            normalized, _, rows = validate(self.case(), options(reads_to_reference=reference, reads_to_assembly=observed))
            selected = [r for r in rows if r["operation"] == "read_coverage" and r["selection"] == "selected"]
            self.assertEqual({r["target"] for r in selected},
                             ({"reference"} if reference else set()) | ({"observed"} if observed else set()))
            disabled = [r for r in rows if r["operation"] == "read_composition" and not
                        (reference if r["target"] == "reference" else observed)]
            self.assertTrue(all(r["reason"] == "disabled" for r in disabled))
        _, _, rows = validate(self.case(), options(read_coverage=False, jbrowse_bundle=False, bundle_rotated_reads=True))
        self.assertTrue(any(r["operation"] == "read_composition" and r["selection"] == "selected" for r in rows))
        self.assertTrue(all(r["reason"] == "disabled" for r in rows if r["operation"] in ("read_coverage", "jbrowse_bundle")))

    def test_only_unavailable_callers_does_not_create_mapping_or_bundle(self):
        opts = options(assembly_comparison=False, assembly_summary=False, review_regions=False,
                       donors_to_reference=False, donors_to_assembly=False, read_coverage=False, read_composition=False)
        normalized, report, rows = validate(self.case(), opts)
        self.assertTrue(normalized["valid"])
        self.assertFalse(normalized["runnable"])
        self.assertEqual(normalized["plan"]["selected_analyses"], [])
        self.assertGreater(report["unavailable_release_rows"], 0)
        self.assertTrue(all(r["reason"] == "no_runnable_analysis" for r in rows if r["operation"] == "jbrowse_bundle"))
        self.assertTrue(all(r["reason"] == "unsupported_technology" for r in rows
                            if r["operation"] == "read_sv" and r["read_input"] in ("single", "paired") and
                            r["target"] == "reference" and r["group"] != "own"))
