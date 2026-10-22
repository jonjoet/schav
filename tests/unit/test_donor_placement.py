"""One-target donor selection, ownership, coordinates and exact SAM lineage."""

import copy
import csv
import json
import re
import subprocess
import sys
import unittest
from urllib.parse import unquote

from support import ROOT, scratch
import summarize_donor_placements as donor


def table(path):
    with path.open() as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))


def sam_record(name, flag, pos, cigar, cs, *, sa="", nm=0):
    tags = [f"cs:Z:{cs}", f"NM:i:{nm}", "MD:Z:1000", "AS:i:900", "ms:i:900", "s1:i:900"]
    if sa:
        tags.append(f"SA:Z:{sa}")
    return "\t".join([name, str(flag), "chr", str(pos), "60", cigar,
                       "*", "0", "0", "A" * 1000, "*", *tags])


class DonorPlacementTests(unittest.TestCase):
    def setUp(self):
        self.root = scratch("donor-selection")
        self.names = ["exact", "near", "partial", "secondary", "split", "split_partial", "absent"]
        self.records = [
            sam_record("exact", 0, 101, "1000=", "=" + "A" * 1000),
            sam_record("near", 0, 1501, "499=1X450=50S", "=" + "A" * 499 + "*ac=" + "A" * 450, nm=1),
            sam_record("partial", 0, 3001, "949=51S", "=" + "A" * 949),
            sam_record("secondary", 256, 4501, "1000=", "=" + "A" * 1000),
            sam_record("split", 0, 6001, "500=500S", "=" + "A" * 500,
                       sa="chr,8001,+,500S450M50S,60,17;"),
            sam_record("split", 2048, 8001, "500S200=1X249=50S", "=" + "A" * 200 + "*ac=" + "A" * 249,
                       sa="chr,6001,+,500M500S,60,19;", nm=1),
            sam_record("split_partial", 0, 10001, "400=600S", "=" + "A" * 400,
                       sa="chr,12001,+,400S400M200S,60,0;"),
            sam_record("split_partial", 2048, 12001, "400S400=200S", "=" + "A" * 400,
                       sa="chr,10001,+,400M600S,60,0;"),
        ]
        self.header = "@HD\tVN:1.6\tSO:coordinate\n@SQ\tSN:chr\tLN:20000\n"
        (self.root / "donors.fai").write_text("".join(f"{name}\t1000\t0\t0\t0\n" for name in self.names))
        (self.root / "target.fai").write_text("chr\t20000\t0\t0\t0\n")
        (self.root / "policy.json").write_text(json.dumps({"preset": "asm5", "minimum_peak_dp_score": 200}))

    def convert(self, records):
        sam = self.header + "\n".join(records) + "\n"
        (self.root / "canonical.sam").write_text(sam)
        result = subprocess.run([
            sys.executable, str(ROOT / "bin/sam_to_paf.py"),
            "--sam", str(self.root / "canonical.sam"),
            "--donor-fai", str(self.root / "donors.fai"),
            "--target-fai", str(self.root / "target.fai"),
            "--out-paf", str(self.root / "full.paf"),
            "--out-identity", str(self.root / "identity.tsv"),
        ], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        return sam

    def summarize(self, frame, annotation=False):
        key = ["reference", "g"] if frame == "reference" else ["observed", "s"]
        meta = dict(group="g", sample="" if frame == "reference" else "s", target=frame,
                    assembly_key=key, coordinate_assembly=json.dumps(key, separators=(",", ":")),
                    origin_frame="original", order=0,
                    contigs=[dict(seqid="chr", length=20000, topology="linear")],
                    donor_warnings=["donor circular=true remains linear"])
        (self.root / "meta.json").write_text(json.dumps(meta))
        cmd = [sys.executable, str(ROOT / "bin/summarize_donor_placements.py"),
               "--paf", str(self.root / "full.paf"), "--target-meta", str(self.root / "meta.json"),
               "--donor-fai", str(self.root / "donors.fai"),
               "--alignment-policy", str(self.root / "policy.json"),
               "--near-full-fraction", "0.95", "--out-dir", str(self.root / "products"),
               "--out-focus-keys", str(self.root / "focus_keys.tsv")]
        if annotation:
            source = ("##gff-version 3\nexact\ts\tgene\t101\t200\t.\t+\t.\tID=exact_feature\n"
                      "near\ts\tgene\t901\t1000\t.\t+\t.\tID=near_feature\n"
                      "unknown\ts\tgene\t1\t10000\t.\t+\t.\tID=unmatched\n"
                      "##FASTA\n>exact\nTHIS IS NOT A FEATURE\n")
            (self.root / "source.gff3").write_text(source)
            cmd += ["--donor-gff", str(self.root / "source.gff3")]
        result = subprocess.run(cmd, capture_output=True, text=True)
        (self.root / f"{frame}.summary.stdout").write_text(result.stdout)
        (self.root / f"{frame}.summary.stderr").write_text(result.stderr)
        return result, meta

    def gff_rows(self, mode):
        rows = []
        for line in (self.root / f"products/{mode}.placements.gff3").read_text().splitlines():
            if not line.startswith("#"):
                fields = line.split("\t")
                attrs = {k: unquote(v) for k, v in (item.split("=", 1) for item in fields[8].split(";"))}
                rows.append((fields, attrs))
        return rows

    def test_reference_and_observed_selection_ownership_and_exact_membership(self):
        sam = self.convert(self.records)
        for frame, annotation in (("reference", False), ("observed", True)):
            with self.subTest(frame=frame):
                result, meta = self.summarize(frame, annotation)
                self.assertEqual(result.returncode, 0, result.stderr)
                full = table(self.root / "products/full.placements.tsv")
                focused = table(self.root / "products/focused.placements.tsv")
                diffs = table(self.root / "products/differences.tsv")
                keys = table(self.root / "focus_keys.tsv")
                expected_headers = re.findall(r"```text\n(group,sample,target,[^\n]+)\n```",
                                             (ROOT / "docs/interfaces/donor-evidence.md").read_text())
                for name, expected in zip(("full.placements.tsv", "focused.placements.tsv", "differences.tsv"), expected_headers):
                    self.assertEqual((self.root / "products" / name).read_text().splitlines()[0].split("\t"), expected.split(","))
                    for line in (self.root / "products" / name).read_text().splitlines()[1:]:
                        self.assertEqual(line.split("\t")[3], meta["coordinate_assembly"])
                self.assertEqual(len(expected_headers), 3)
                for row in full + focused + diffs:
                    self.assertEqual(row["frame"], frame)
                    for field in ("group", "sample", "target", "coordinate_assembly"):
                        self.assertEqual(row[field], meta[field])
                self.assertEqual(len(full), 9)  # Eight mapped segments and the absent inventory row.
                self.assertEqual(len(self.gff_rows("full")), 8)
                selected = {row["donor_id"] for row in focused if row["selected_for_focused_tracks"] == "true"}
                self.assertEqual(selected, {"exact", "near", "secondary", "split"})
                by_donor = {row["donor_id"]: row for row in focused}
                self.assertEqual(by_donor["near"]["aligned_fraction"], "0.950000000")
                self.assertEqual(by_donor["near"]["sequence_status"], "differences")
                self.assertEqual(by_donor["partial"]["aligned_fraction"], "0.949000000")
                self.assertEqual(by_donor["absent"]["span_status"], "not_found")
                self.assertEqual(by_donor["split"]["segment_count"], "2")
                self.assertEqual(by_donor["split_partial"]["selected_for_focused_tracks"], "false")
                self.assertEqual(len(keys), 5)
                self.assertIn(("split", "2048"), {(row["donor_id"], row["sam_flag"]) for row in keys})
                self.assertEqual({attrs["ID"] for _, attrs in self.gff_rows("focused")}, {row["placement_id"] for row in keys})
                full_by_id = {row["placement_id"]: row for row in full}
                for key in keys:
                    row = full_by_id[key["placement_id"]]
                    self.assertEqual((key["donor_id"], key["sam_flag"], key["contig"], key["sam_pos"], key["cigar"]),
                                     (row["donor_id"], row["sam_flag"], row["contig"], str(int(row["start"]) + 1), row["cigar"]))
                filtered = subprocess.run(["awk", "-f", str(ROOT / "bin/filter_donor_sam.awk"),
                                           str(self.root / "focus_keys.tsv"), "-"], input=sam, text=True, capture_output=True)
                self.assertEqual(filtered.returncode, 0, filtered.stderr)
                (self.root / f"{frame}.focused.sam").write_text(filtered.stdout)
                actual_keys = set()
                for line in filtered.stdout.splitlines():
                    if not line.startswith("@"):
                        fields = line.split("\t")
                        actual_keys.add(tuple(fields[i] for i in (0, 1, 2, 3, 5)))
                self.assertEqual(actual_keys, {tuple(row[field] for field in donor.FOCUS_KEY_FIELDS[:5]) for row in keys})
                exact = next(row for row in full if row["donor_id"] == "exact")
                self.assertEqual((exact["start"], exact["end"]), ("100", "1100"))
                exact_gff = next(fields for fields, attrs in self.gff_rows("full") if attrs["donor_id"] == "exact")
                self.assertEqual(exact_gff[3:5], ["101", "1100"])
                self.assertEqual({(row["donor_start"], row["donor_end"], row["donor_allele"], row["target_allele"]) for row in diffs},
                                 {("499", "500", "C", "A"), ("700", "701", "C", "A")})
                if annotation:
                    self.assertEqual(json.loads(exact["features_fully_covered"]), ["exact_feature"])
                    self.assertEqual(json.loads(by_donor["near"]["features_partially_covered"]), ["near_feature"])
                else:
                    self.assertTrue(all(row["features_fully_covered"] == "[]" for row in full))
                policy = json.loads((self.root / "products/alignment_policy.json").read_text())
                self.assertEqual(policy["donor_warnings"], meta["donor_warnings"])
                self.assertEqual(policy["donor_topology"], "linear")
                inventory = json.loads((self.root / "products/placement_inventory.json").read_text())
                self.assertEqual(set(inventory["frames"]), {frame})
                before = (self.root / "products/full.placements.tsv").read_bytes()
                paf = self.root / "full.paf"
                paf.write_text("\n".join(reversed(paf.read_text().splitlines())) + "\n")
                self.assertEqual(self.summarize(frame, annotation)[0].returncode, 0)
                self.assertEqual((self.root / "products/full.placements.tsv").read_bytes(), before)

    def test_empty_paf_produces_not_found_and_header_only_tracks(self):
        self.convert([])
        for frame in ("reference", "observed"):
            result, _ = self.summarize(frame)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual({row["placement_status"] for row in table(self.root / "products/full.placements.tsv")}, {"not_found"})
            self.assertEqual(len(table(self.root / "products/focused.placements.tsv")), len(self.names))
            self.assertEqual(table(self.root / "products/differences.tsv"), [])
            self.assertEqual(table(self.root / "focus_keys.tsv"), [])
            self.assertEqual(self.gff_rows("full"), [])
            self.assertEqual(self.gff_rows("focused"), [])

    def test_bad_cs_and_inconsistent_flags_fail_before_product_writing(self):
        self.convert(self.records)
        paf = self.root / "full.paf"
        original = paf.read_text()
        for bad in (original.replace("sf:i:256", "sf:i:0"),
                    original.replace("cs:Z:=", "cs:Z:=C", 1),
                    original.replace("\t20000\t", "\t20001\t")):
            paf.write_text(bad)
            result, _ = self.summarize("reference")
            self.assertEqual(result.returncode, 2)
            self.assertFalse((self.root / "products").exists())

    def test_split_links_reject_missing_nonreciprocal_and_ambiguous_members(self):
        self.convert(self.records)
        records = donor.read_paf(self.root / "full.paf", "observed", {name: 1000 for name in self.names})
        split = [row for row in records if row["donor_id"] == "split"]
        self.assertEqual(len(donor.build_split_chains(split)), 1)
        for case in (split[:1], [split[0], dict(split[1], sa="")], split + [copy.deepcopy(split[1])]):
            with self.subTest(case=len(case)), self.assertRaises(ValueError):
                donor.build_split_chains(case)

    def test_long_cs_reverse_alleles_and_zero_width_indel_anchors(self):
        for strand, coordinates, insertion in (("+", (4, 5), "CA"), ("-", (7, 8), "TG")):
            result = donor.parse_long_cs("=AC*gt+CA=TT-tc=G", 2, 10, 100, 108, strand)
            changes = result["differences"]
            self.assertEqual((changes[0]["donor_start"], changes[0]["donor_end"]), coordinates)
            self.assertEqual(changes[1]["donor_allele"], insertion)
            self.assertEqual(changes[1]["target_start"], changes[1]["target_end"])
            self.assertEqual(changes[2]["donor_start"], changes[2]["donor_end"])
        with self.assertRaises(ValueError):
            donor.parse_long_cs("=ACGT", 0, 3, 0, 4, "+")


if __name__ == "__main__":
    unittest.main()
