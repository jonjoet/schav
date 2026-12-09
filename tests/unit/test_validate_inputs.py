import csv
import gzip
import io
import itertools
import json
import os
import unittest
from unittest.mock import patch

from support import options, scratch, staged_manifest, validate, write_table
from validate_inputs import VALID_MATRIX, write_reports
from make_fixtures import make_fixtures


class ValidationTests(unittest.TestCase):
    def test_blank_csv_records_use_matching_nonempty_record_numbers(self):
        root = self.case("1100", no_sample=True)
        path = root / "groups.tsv"
        header, row = path.read_text().splitlines()
        text = header + "\n" + row + "\n\n" + row.replace("g\t", "g2\t", 1) + "\n"
        path.write_text(text)
        raw = list(csv.reader(io.StringIO(text), delimiter="\t"))
        self.assertEqual([i for i, row in enumerate(raw[1:], 2) if row], [2, 4])
        manifest = staged_manifest(root)
        self.assertEqual(sorted({entry["row"] for entry in manifest["files"]}), [2, 3])
        self.assertTrue(validate(root, manifest=manifest)[0]["valid"])
        missing = dict(manifest, files=[entry for entry in manifest["files"] if entry["row"] != 3])
        _, report, _ = validate(root, manifest=missing)
        self.assertTrue(any("groups record 3 (blank lines not counted) reference_fasta: absent/mismatched" in error for error in report["errors"]))
        path.write_text(text.replace("g2\t", "g\t", 1))
        _, report, _ = validate(root)
        self.assertIn("groups record 3 (blank lines not counted): duplicate group 'g'", report["errors"])

    def case(self, bits="1111", no_sample=False):
        root = scratch("validator")
        (root / "ref.fasta").write_text(">ref:1 description\n" + "A" * 10000 + "\n")
        (root / "query.fasta").write_text(">query:1 description\n" + "C" * 10000 + "\n")
        (root / "donor.fasta").write_text(">donor\n" + "G" * 1000 + "\n")
        (root / "reads.fastq").write_text("@read\nACGT\n+\nIIII\nmalformed later record\n")
        ref, donor, assembly, reads = [x == "1" for x in bits]
        write_table(root, "groups", [["g", "ref.fasta" if ref else "", "", "linear" if ref else "", "donor.fasta" if donor else "", ""]])
        if not no_sample:
            write_table(root, "assignments", [["s", "g", "query.fasta" if assembly else "", "", "linear" if assembly else ""]])
        if reads:
            write_table(root, "reads", [["s", "r", "ont", "reads.fastq", ""]])
        return root

    def test_all_sixteen_matrix_cases(self):
        for values in itertools.product("01", repeat=4):
            bits = "".join(values)
            with self.subTest(bits=bits):
                normalized, report, rows = validate(self.case(bits))
                self.assertEqual(normalized["valid"], bits in VALID_MATRIX, report)
                if bits not in VALID_MATRIX:
                    self.assertIsNone(normalized["plan"])
                    self.assertEqual(rows, [])
                elif bits in ("0011", "1001"):
                    self.assertTrue(normalized["runnable"])
                    self.assertGreater(report["unavailable_release_rows"], 0)

    def test_no_sample_and_header_only(self):
        for bits, expected in (("1100", True), ("1000", False), ("0100", False), ("0000", False)):
            root = self.case(bits, no_sample=True)
            write_table(root, "assignments", [])
            write_table(root, "reads", [])
            self.assertEqual(validate(root)[0]["valid"], expected)

    def test_duplicates_unknown_ids_and_unassigned_reads(self):
        cases = [
            ("groups", [["g", "ref.fasta", "", "linear", "donor.fasta", ""]] * 2, "duplicate group"),
            ("assignments", [["s", "g", "query.fasta", "", "linear"]] * 2, "duplicate (sample,group)"),
            ("reads", [["s", "r", "ont", "reads.fastq", ""]] * 2, "duplicate (sample,read_input)"),
            ("assignments", [["s", "unknown", "query.fasta", "", "linear"]], "unknown group"),
            ("reads", [["unassigned", "r", "ont", "reads.fastq", ""]], "unassigned read sample"),
            ("groups", [["bad.id", "ref.fasta", "", "linear", "donor.fasta", ""]], "invalid ID"),
        ]
        for table, rows, message in cases:
            with self.subTest(message=message):
                root = self.case()
                write_table(root, table, rows)
                normalized, report, _ = validate(root)
                self.assertFalse(normalized["valid"])
                self.assertIn(message, "; ".join(report["errors"]))

    def test_repeated_sample_identity_absence_and_topology(self):
        for change, expected in (("alias", True), ("other", False), ("absence", False), ("topology", False)):
            with self.subTest(change=change):
                root = self.case()
                os.link(root / "query.fasta", root / "alias.fasta")
                (root / "other.fasta").write_bytes((root / "query.fasta").read_bytes())
                write_table(root, "groups", [["g", "ref.fasta", "", "linear", "", ""], ["g2", "ref.fasta", "", "linear", "", ""]])
                fasta = {"alias": "alias.fasta", "other": "other.fasta", "absence": "", "topology": "query.fasta"}[change]
                topology = "circular" if change == "topology" else "linear" if fasta else ""
                write_table(root, "assignments", [["s", "g", "query.fasta", "", "linear"], ["s", "g2", fasta, "", topology]])
                self.assertEqual(validate(root)[0]["valid"], expected)

    def test_table_syntax_csv_bom_crlf_and_quoted_relative_path(self):
        root = self.case("1100", no_sample=True)
        (root / "ref.fasta").rename(root / "ref, space.fasta")
        (root / "groups.tsv").unlink()
        header = ["donor_gff", "reference_topology", "reference_fasta", "group", "donor_fasta", "reference_gff"]
        write_table(root, "groups", [["", "linear", "./ref, space.fasta", "g", "donor.fasta", ""]], csv_mode=True, bom=True, header=header)
        self.assertTrue(validate(root)[0]["valid"])
        for header, row in ((["group"] * 6, ["g"] * 6), (["group", "unknown"], ["g", "x"]), (None, ["g"])):
            write_table(root, "groups", [row], csv_mode=True, header=header)
            self.assertFalse(validate(root)[0]["valid"])

    def test_missing_manifest_cell_cannot_open_original(self):
        root = self.case("1100", no_sample=True)
        manifest = staged_manifest(root)
        manifest["files"] = []
        with patch("validate_inputs.inspect_fasta") as reader:
            result, report, _ = validate(root, manifest=manifest)
            self.assertFalse(result["valid"])
            reader.assert_not_called()
        self.assertIn("staging manifest", "; ".join(report["errors"]))
        manifest = staged_manifest(root)
        manifest["files"][0]["spelling"] += "different"
        self.assertFalse(validate(root, manifest=manifest)[0]["valid"])

    def test_missing_files_literal_tokens_and_no_topology_default(self):
        for spelling in ("missing.fasta", "NA", "none", "-"):
            root = self.case("1100", no_sample=True)
            write_table(root, "groups", [["g", spelling, "", "linear", "donor.fasta", ""]])
            self.assertFalse(validate(root)[0]["valid"])
        root = self.case("1100", no_sample=True)
        write_table(root, "groups", [["g", "ref.fasta", "", "", "donor.fasta", ""]])
        self.assertFalse(validate(root)[0]["valid"])

    def test_fasta_gzip_ids_and_bases(self):
        for text, valid in ((">seq:1\nACGTRYSWKMBDHVN\n", True), (">x\nAC\n>x\nGT\n", False), (">x\n", False), (">x\nACZ\n", False)):
            root = self.case("1100", no_sample=True)
            with gzip.open(root / "ref.fasta.gz", "wt") as handle:
                handle.write(text)
            write_table(root, "groups", [["g", "ref.fasta.gz", "", "linear", "donor.fasta", ""]])
            normalized, _, _ = validate(root)
            self.assertEqual(normalized["valid"], valid)

    def test_gff_bounds_unmatched_and_embedded_fasta(self):
        cases = [("circular", 9500, 10200, True), ("linear", 9500, 10200, False),
                 ("circular", 9500, 19500, False), ("circular", 10001, 10002, False)]
        for topology, start, end, expected in cases:
            root = self.case("1100", no_sample=True)
            (root / "ref.gff3").write_text(f"##gff-version 3\nref:1\ts\tgene\t{start}\t{end}\t.\t+\t.\tID=feature\n##FASTA\n>ref:1\nINVALID TAIL\n")
            write_table(root, "groups", [["g", "ref.fasta", "ref.gff3", topology, "donor.fasta", ""]])
            self.assertEqual(validate(root)[0]["valid"], expected)
        root = self.case("1100", no_sample=True)
        (root / "extra.gff3").write_text("extra\ts\tgene\t1\t20000\t.\t+\t.\tID=unmatched\n")
        write_table(root, "groups", [["g", "ref.fasta", "extra.gff3", "linear", "donor.fasta", ""]])
        self.assertFalse(validate(root)[0]["valid"])
        normalized, report, _ = validate(root, options(allow_unmatched_gff_seqids=True))
        self.assertTrue(normalized["valid"])
        self.assertIn("extra", report["warnings"][0])
        self.assertIn("unmatched", report["warnings"][0])
        (root / "extra.gff3").write_text("extra\ts\tgene\t0\t20\t.\t+\t.\tID=bad\n")
        self.assertFalse(validate(root, options(allow_unmatched_gff_seqids=True))[0]["valid"])

    def test_read_validation_is_bounded_and_pair_rules(self):
        for data, compressed, expected in ((b"@r\nAC\n+\nII\nmalformed later\n", False, True),
                (b"@r\nAC\n+\nI\n", False, False), (b"bad gzip", True, False),
                (gzip.compress(b"@r\nAC\n+\nII\n")[:-8] + b"broken trailer", True, True)):
            root = self.case("1001")
            name = "reads.fastq.gz" if compressed else "reads.fastq"
            (root / name).write_bytes(data)
            write_table(root, "reads", [["s", "r", "ont", name, ""]])
            self.assertEqual(validate(root)[0]["valid"], expected)
        for technology, mate, expected in (("illumina", "", True), ("illumina", "mate.fastq", True),
                ("illumina", "reads.fastq", False), ("ont", "mate.fastq", False), ("ONT", "", False)):
            root = self.case("1001")
            (root / "mate.fastq").write_bytes((root / "reads.fastq").read_bytes())
            write_table(root, "reads", [["s", "r", technology, "reads.fastq", mate]])
            self.assertEqual(validate(root)[0]["valid"], expected)

    def test_supplied_inputs_validate_even_when_operations_are_disabled(self):
        root = self.case()
        (root / "donor.fasta").write_text(">invalid\nAZZZ\n")
        normalized, report, _ = validate(root, options(donors_to_reference=False, donors_to_assembly=False))
        self.assertFalse(normalized["valid"])
        self.assertIn("non-DNA-IUPAC", "; ".join(report["errors"]))
        root = self.case("0110")
        (root / "query.gff3").write_text("query:1\ts\tgene\t1\t10\t.\t+\t.\tID=x\n")
        for fasta, gff, topology in (("", "query.gff3", ""), ("", "", "linear")):
            write_table(root, "assignments", [["s", "g", fasta, gff, topology]])
            self.assertFalse(validate(root)[0]["valid"])

    def test_selection_defaults_explicit_disabling_and_precedence(self):
        root = self.case()
        normalized, report, rows = validate(root)
        self.assertTrue(normalized["runnable"])
        self.assertGreater(report["unavailable_release_rows"], 0)
        self.assertEqual(rows, validate(root, options(assembly_comparison=True))[2])
        _, _, rows = validate(root, options(assembly_comparison=False, reads_to_reference=False))
        review = next(r for r in rows if r["operation"] == "review_regions")
        self.assertEqual(review["reason"], "disabled_prerequisite")
        self.assertTrue(all(r["reason"] == "disabled" for r in rows if r["operation"].startswith("read_") and r["target"] == "reference"))
        write_table(root, "reads", [["s", "r", "illumina", "reads.fastq", ""]])
        _, _, rows = validate(root)
        self.assertTrue(all(r["reason"] == "unsupported_technology" for r in rows if r["operation"] == "read_sv"))

    def test_invalid_one_of_many_retains_reports_without_selected_work(self):
        root = scratch("fixtures-invalid")
        make_fixtures(root)
        with (root / "assignments.tsv").open("a") as handle:
            handle.write("broken\tcompare\tmissing.fasta\t\tlinear\n")
        normalized, report, rows = validate(root)
        destination = root / "reports"
        write_reports(destination, normalized, report, rows)
        self.assertFalse(normalized["valid"])
        self.assertIsNone(normalized["plan"])
        self.assertEqual(rows, [])
        self.assertTrue((destination / "inputs.normalized.json").is_file())
        self.assertFalse(json.loads((destination / "validation.json").read_text())["valid"])
        self.assertEqual(len((destination / "selection.tsv").read_text().splitlines()), 1)

    def test_fixture_contract_and_shared_file_identity(self):
        root = scratch("fixtures")
        expected = make_fixtures(root)
        self.assertTrue(expected["insertion"]["left_boundary_unambiguous"])
        self.assertTrue(expected["insertion"]["right_boundary_unambiguous"])
        # Preserve M1 fixture expectations when its read consumers are disabled.
        normalized, report, rows = validate(root, options(read_coverage=False, read_composition=False))
        self.assertTrue(normalized["valid"], report)
        plan = normalized["plan"]
        self.assertEqual(plan["produced_groups"], expected["produced_groups"])
        self.assertEqual(plan["groups_without_analysis"], ["read_only"])
        self.assertEqual(sum(r["selection"] == "selected" and r["operation"].startswith("donors_to_") for r in rows), 7)
        reference = plan["groups"][0]["reference"]
        sample_c = next(s["assembly"] for s in plan["samples"] if s["sample"] == "C")
        self.assertEqual(reference["fasta_id"], sample_c["fasta_id"])
        self.assertNotEqual(reference["assembly_key"], sample_c["assembly_key"])


if __name__ == "__main__":
    unittest.main()
