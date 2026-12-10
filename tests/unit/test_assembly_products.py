import csv
import json
import unittest

from support import options, scratch
from assembly_products import build_products
from input_formats import fasta_records
from normalize_nucdiff import SCHEMA
from rename_assembly_query import rename_query
from review_regions import collect_regions, coalesce, cap_regions, review_products
from sequence_end_context import SequenceEndContext
from split_vcf import parse_info, split_vcf
from variants_to_vcf import IndexedFasta, write_vcf


END_FIELDS = {"END_DISTANCE", "END_SIDE", "END_CONTEXT", "TOPOLOGY"}


def vcf_rows(path):
    return [line for line in path.read_text().splitlines() if not line.startswith("#")]


def product_bytes(directory):
    return {path.name: path.read_bytes() for path in directory.iterdir()}


def fasta(root, name, seqid, sequence):
    path = root / name
    path.write_text(f">{seqid}\n{sequence}\n")
    fai = root / (name + ".fai")
    fai.write_text(f"{seqid}\t{len(sequence)}\t{len(seqid) + 2}\t{len(sequence)}\t{len(sequence) + 1}\n")
    return path, fai


class AssemblyProductsTests(unittest.TestCase):
    def assert_same_vcf_without_end_annotations(self, complete, annotated):
        lines = []
        headers = set()
        for line in annotated.read_text().splitlines():
            if line.startswith("##INFO=<ID="):
                field = line.removeprefix("##INFO=<ID=").split(",", 1)[0]
                if field in END_FIELDS:
                    headers.add(field)
                    continue
            if not line.startswith("#"):
                fields = line.split("\t")
                info = fields[7].split(";")
                self.assertEqual(END_FIELDS & parse_info(fields[7]).keys(), END_FIELDS)
                fields[7] = ";".join(item for item in info if item.split("=", 1)[0] not in END_FIELDS)
                line = "\t".join(fields)
            lines.append(line)
        self.assertEqual(headers, END_FIELDS)
        self.assertEqual(complete.read_text(), "\n".join(lines) + "\n")

    def test_both_frames_complete_partition_and_empty_products(self):
        root = scratch("assembly-products")
        reference = "A" * 1000
        query = reference[:100] + "C" + reference[101:200] + "GG" + reference[200:400] + reference[402:]
        ref, rfi = fasta(root, "reference.fasta", "r", reference)
        qry, qfi = fasta(root, "query.fasta", "q", query)
        raw = root / "raw"
        (raw / "results").mkdir(parents=True)
        (raw / "alignment.delta").write_text("reference.fasta query.fasta\nNUCMER\n")
        for frame, chrom, other in (("query", "q", "ref"), ("ref", "r", "query")):
            (raw / f"results/alignment_{frame}_snps.gff").write_text(
                f"{chrom}\tNucDiff\tSNP\t101\t101\t.\t+\t.\tName=SNP;ref_bases=A;query_bases=C;{other}_sequence={'r' if frame == 'query' else 'q'};{other}_coord=101\n")
            positions = [(201, 202), (400, 400)] if frame == "query" else [(200, 200), (401, 402)]
            (raw / f"results/alignment_{frame}_struct.gff").write_text(
                f"{chrom}\tNucDiff\tinsertion\t{positions[0][0]}\t{positions[0][1]}\t.\t+\t.\tName=insertion;length=2;query_bases=GG;{other}_coord={'200' if frame == 'query' else '201-202'}\n"
                f"{chrom}\tNucDiff\tdeletion\t{positions[1][0]}\t{positions[1][1]}\t.\t+\t.\tName=deletion;length=2;ref_bases=AA;{other}_coord={'401-402' if frame == 'query' else '400'}\n"
                f"{chrom}\tNucDiff\tsubstitution\t501\t510\t.\t+\t.\tName=substitution;length=10;{other}_coord=501-510\n")
            (raw / f"results/alignment_{frame}_blocks.gff").write_text("##gff-version 3\n")
        meta = dict(group="g", sample="A", reference_key=["reference", "g"], query_key=["observed", "A"])
        job = dict(meta=meta,
                   reference_contigs=[dict(seqid="r", length=1000, topology="linear")],
                   query_contigs=[dict(seqid="q", length=1000, topology="circular")])

        def build(name, **overrides):
            destination = root / name
            build_products(dict(job, options=options(**overrides)), raw, ref, rfi, qry, qfi, destination)
            return destination

        off = build("off")
        self.assertFalse(list(off.glob("*.filtered.*")))
        for window in (None, 0, 1):
            self.assertEqual(product_bytes(build(f"off-{window}", sequence_end_window=window)), product_bytes(off))
        out = build("on", sequence_end_filter=True)
        narrow = build("on-narrow", sequence_end_filter=True, sequence_end_window=1)
        for name in ("query.differences.tsv", "reference.differences.tsv", "query.blocks.gff3",
                     "reference.blocks.gff3", "alignment.delta", "query.review_regions.bed",
                     "query.review_summary.json"):
            off_path, on_path = off / name, out / name
            self.assertTrue(off_path.is_file(), off_path)
            self.assertTrue(on_path.is_file(), on_path)
            self.assertEqual(off_path.read_bytes(), on_path.read_bytes(), name)
        for frame, path, index, expected in (("reference", ref, rfi, ("A", "C")), ("query", qry, qfi, ("C", "A"))):
            with (out / f"{frame}.differences.tsv").open() as handle:
                reader = csv.DictReader(handle, delimiter="\t")
                self.assertEqual(reader.fieldnames, SCHEMA)
                rows = list(reader)
            self.assertEqual(len(rows), 4)
            self.assertTrue(all(r["frame"] == frame for r in rows))
            self.assertEqual(rows[0]["other_start"], "101")
            records = [line.split("\t") for line in vcf_rows(out / f"{frame}.full.vcf")]
            self.assertEqual(tuple(records[0][3:5]), expected)
            indexed = IndexedFasta(path, index)
            try:
                for record in records:
                    indexed.validate(record[0], int(record[1]), record[3], record[2])
            finally:
                indexed.close()
            self.assertEqual(len(vcf_rows(out / f"{frame}.structural.vcf")), 3)
            self.assertTrue(any(r[4] == "<SUB>" for r in records))
            self.assertNotIn("PARENT_STATUS", (out / f"{frame}.full.vcf").read_text())
            for partition in ("full", "structural"):
                complete = f"{frame}.{partition}.vcf"
                filtered = f"{frame}.filtered.{partition}.vcf"
                self.assert_same_vcf_without_end_annotations(off / complete, out / complete)
                self.assertEqual(vcf_rows(out / filtered), vcf_rows(out / complete) if frame == "query" else [])
                self.assertEqual(vcf_rows(narrow / filtered), vcf_rows(narrow / complete))
        self.assertFalse((out / "reference.review_summary.json").exists())
        self.assertEqual(json.loads((out / "query.filtered.review_summary.json").read_text())["excluded_end_events"], 0)

        direct = root / "direct.vcf"
        write_vcf(off / "reference.differences.tsv", ref, rfi, direct, "reference", "A", 50,
                  {"r": "linear"}, window=None)
        self.assert_same_vcf_without_end_annotations(direct, out / "reference.full.vcf")
        structural = root / "structural.vcf"
        filtered_full = root / "filtered.full.vcf"
        filtered_structural = root / "filtered.structural.vcf"
        for pair in ((filtered_full, None), (None, filtered_structural)):
            with self.assertRaisesRegex(ValueError, "must be supplied together"):
                split_vcf(direct, structural, *pair)
            self.assertFalse(any(path.exists() for path in (structural, filtered_full, filtered_structural)))
        self.assertEqual(split_vcf(direct, structural), dict(full=4, structural=3, filtered_full=0, filtered_structural=0))
        self.assertEqual(structural.read_bytes(), (off / "reference.structural.vcf").read_bytes())
        with self.assertRaisesRegex(ValueError, "missing/invalid END_CONTEXT"):
            split_vcf(direct, structural, filtered_full, filtered_structural)

        for enabled in (False, True):
            no_review = build(f"no-review-{enabled}", sequence_end_filter=enabled, review_regions=False)
            self.assertFalse(list(no_review.glob("*review*")))
            expected = product_bytes(out if enabled else off)
            self.assertEqual(product_bytes(no_review), {name: data for name, data in expected.items() if "review" not in name})

        job["reference_contigs"][0]["topology"] = "circular"
        circular = build("both-circular", sequence_end_filter=True, region_min_struct_size=1)
        for frame in ("query", "reference"):
            for partition in ("full", "structural"):
                self.assertEqual((circular / f"{frame}.filtered.{partition}.vcf").read_bytes(),
                                 (circular / f"{frame}.{partition}.vcf").read_bytes())
        bed = (circular / "query.review_regions.bed").read_bytes()
        self.assertTrue(bed)
        self.assertEqual((circular / "query.filtered.review_regions.bed").read_bytes(), bed)
        complete = json.loads((circular / "query.review_summary.json").read_text())
        filtered = json.loads((circular / "query.filtered.review_summary.json").read_text())
        self.assertEqual(filtered["excluded_end_events"], 0)
        self.assertEqual(filtered["source_events"], 4)
        for key in ("n_difference_events", "candidate_regions", "total_regions", "regions_overflow"):
            self.assertEqual(filtered[key], complete[key])
        job["reference_contigs"][0]["topology"] = "linear"

        for path in (raw / "results").glob("*snps.gff"):
            path.write_text("##gff-version 3\n")
        for path in (raw / "results").glob("*struct.gff"):
            path.write_text("##gff-version 3\n")
        for enabled in (False, True):
            empty = build(f"empty-{enabled}", sequence_end_filter=enabled)
            self.assertEqual((empty / "query.review_regions.bed").read_text(), "")
            self.assertEqual(json.loads((empty / "query.review_summary.json").read_text())["n_difference_events"], 0)
            self.assertEqual(len(list(empty.glob("*.vcf"))), 8 if enabled else 4)
            for path in empty.glob("*.vcf"):
                self.assertIn("#CHROM\t", path.read_text())
                self.assertEqual(vcf_rows(path), [])
            if enabled:
                self.assertEqual((empty / "query.filtered.review_regions.bed").read_text(), "")
                summary = json.loads((empty / "query.filtered.review_summary.json").read_text())
                self.assertEqual((summary["source_events"], summary["excluded_end_events"], summary["total_regions"]), (0, 0, 0))
            else:
                self.assertFalse(list(empty.glob("*.filtered.*")))

    def test_review_ranking_and_linear_circular_end_boundaries(self):
        events = [dict(frame="query", chrom="c", start=str(start), end=str(end), size=str(size), vtype="INS", vclass="point")
                  for start, end, size in ((101, 200, 100), (211, 270, 60), (1001, 1120, 120), (1501, 1549, 49))]
        candidates = collect_regions(events, 10, 50)
        self.assertEqual(len(candidates), 3)
        merged = coalesce(candidates, 10)
        self.assertEqual([r[1:3] for r in merged], [[90, 280], [990, 1130]])
        kept, overflow = cap_regions(merged, 1)
        self.assertEqual((kept[0][1:3], overflow), ([990, 1130], 1))
        self.assertEqual(cap_regions(merged, 0), ([], 2))
        for topology, excluded, count in (("circular", 0, 4), ("linear", 4, 0)):
            root = scratch("review-" + topology)
            tsv = root / "query.differences.tsv"
            with tsv.open("w", newline="") as handle:
                writer = csv.DictWriter(handle, list(events[0]), delimiter="\t")
                writer.writeheader()
                writer.writerows(events)
            review_products(tsv, dict(group="g", sample="s", query_key=["observed", "s"]),
                [dict(seqid="c", length=20000, topology=topology)],
                options(sequence_end_filter=True, region_flank=10, region_coalesce_dist=10, region_cap=1), root)
            full = json.loads((root / "query.review_summary.json").read_text())
            filtered = json.loads((root / "query.filtered.review_summary.json").read_text())
            self.assertEqual(full["n_difference_events"], 4)
            self.assertEqual((full["candidate_regions"], full["regions_coalesced"], full["regions_overflow"]), (3, 2, 1))
            self.assertEqual((filtered["excluded_end_events"], filtered["n_difference_events"]), (excluded, count))
            self.assertEqual(filtered["source_events"], 4)
            self.assertEqual(filtered["sequence_end_policy"]["sequence_end_window"], 5000)
            if topology == "circular":
                self.assertEqual((root / "query.review_regions.bed").read_text(), (root / "query.filtered.review_regions.bed").read_text())
            else:
                self.assertEqual((root / "query.filtered.review_regions.bed").read_text(), "")
        linear = SequenceEndContext({"c": 20000}, {"c": "linear"})
        circular = SequenceEndContext({"c": 20000}, {"c": "circular"})
        for start, end, excluded in ((1, 100, True), (4900, 5001, True), (4900, 5002, False),
                                     (14999, 15100, False), (15000, 15100, True)):
            self.assertEqual(linear.classify("c", start, end)["END_CONTEXT"] == "end_proximal", excluded)
            self.assertEqual(circular.classify("c", start, end)["END_CONTEXT"], "internal")
        short = SequenceEndContext({"c": 8000}, {"c": "linear"})
        self.assertEqual(short.classify("c", 1000, 7000)["END_CONTEXT"], "internal")
        for invalid in (0, None, -1, True, False, 1.5, "abc"):
            with self.subTest(window=invalid), self.assertRaisesRegex(ValueError, "sequence_end_window must be an integer >= 1"):
                SequenceEndContext({"c": 20000}, {"c": "linear"}, invalid)
        self.assertEqual(SequenceEndContext({"c": 20000}, {"c": "linear"}, 1).window, 1)
        huge = SequenceEndContext({"c": 20000}, {"c": "linear"}, 10**40)
        self.assertEqual(huge.window, 10**40)
        self.assertEqual(huge.classify("c", 4900, 5002)["END_CONTEXT"], "end_proximal")
        with self.assertRaises(ValueError):
            circular.classify("c", 1, 20001)

    def test_mapping_names_preserve_original_sequence_and_sample_identity(self):
        root = scratch("query-names")
        source, _ = fasta(root, "input.fasta", "same:contig", "AcGT")
        names = []
        for sample in ("a_b", "a"):
            renamed, table = root / (sample + ".fasta"), root / (sample + ".tsv")
            rename_query(source, dict(sample=sample, query_key=["observed", sample]), renamed, table)
            records = list(fasta_records(renamed))
            self.assertEqual(records[0][1], "AcGT")
            names.append(records[0][0])
            with table.open() as handle:
                row = next(csv.DictReader(handle, delimiter="\t"))
            self.assertEqual(row["source_contig"], "same:contig")
            self.assertEqual(row["read_group"], "rg_" + sample)
            self.assertEqual(row["mapping_qname"], names[-1])
            self.assertEqual(table.read_text().splitlines()[1].split("\t")[4], '["observed","' + sample + '"]')
        self.assertNotEqual(*names)
        self.assertTrue(source.read_text().startswith(">same:contig\n"))


if __name__ == "__main__":
    unittest.main()
