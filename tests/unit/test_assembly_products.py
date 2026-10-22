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
from variants_to_vcf import IndexedFasta


def fasta(root, name, seqid, sequence):
    path = root / name
    path.write_text(f">{seqid}\n{sequence}\n")
    fai = root / (name + ".fai")
    fai.write_text(f"{seqid}\t{len(sequence)}\t{len(seqid) + 2}\t{len(sequence)}\t{len(sequence) + 1}\n")
    return path, fai


class AssemblyProductsTests(unittest.TestCase):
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
        job = dict(meta=meta, options=options(sequence_end_window=5000),
                   reference_contigs=[dict(seqid="r", length=1000, topology="linear")],
                   query_contigs=[dict(seqid="q", length=1000, topology="circular")])
        out = root / "products"
        build_products(job, raw, ref, rfi, qry, qfi, out)
        for frame, path, index, expected in (("reference", ref, rfi, ("A", "C")), ("query", qry, qfi, ("C", "A"))):
            with (out / f"{frame}.differences.tsv").open() as handle:
                reader = csv.DictReader(handle, delimiter="\t")
                self.assertEqual(reader.fieldnames, SCHEMA)
                rows = list(reader)
            self.assertEqual(len(rows), 4)
            self.assertTrue(all(r["frame"] == frame for r in rows))
            self.assertEqual(rows[0]["other_start"], "101")
            records = [line.split("\t") for line in (out / f"{frame}.full.vcf").read_text().splitlines() if not line.startswith("#")]
            self.assertEqual(tuple(records[0][3:5]), expected)
            indexed = IndexedFasta(path, index)
            try:
                for record in records:
                    indexed.validate(record[0], int(record[1]), record[3], record[2])
            finally:
                indexed.close()
            self.assertEqual(sum(not line.startswith("#") for line in (out / f"{frame}.structural.vcf").read_text().splitlines()), 3)
            self.assertTrue(any(r[4] == "<SUB>" for r in records))
            self.assertNotIn("PARENT_STATUS", (out / f"{frame}.full.vcf").read_text())
            filtered = [line for line in (out / f"{frame}.filtered.full.vcf").read_text().splitlines() if not line.startswith("#")]
            self.assertEqual(len(filtered), 4 if frame == "query" else 0)
        self.assertFalse((out / "reference.review_summary.json").exists())
        self.assertEqual(json.loads((out / "query.filtered.review_summary.json").read_text())["excluded_end_events"], 0)
        for path in (raw / "results").glob("*snps.gff"):
            path.write_text("##gff-version 3\n")
        for path in (raw / "results").glob("*struct.gff"):
            path.write_text("##gff-version 3\n")
        empty = root / "empty"
        build_products(job, raw, ref, rfi, qry, qfi, empty)
        self.assertEqual((empty / "query.review_regions.bed").read_text(), "")
        self.assertEqual(json.loads((empty / "query.review_summary.json").read_text())["n_difference_events"], 0)
        for path in empty.glob("*.vcf"):
            self.assertIn("#CHROM\t", path.read_text())
            self.assertTrue(all(line.startswith("#") for line in path.read_text().splitlines()))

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
                options(region_flank=10, region_coalesce_dist=10, region_cap=1), root)
            full = json.loads((root / "query.review_summary.json").read_text())
            filtered = json.loads((root / "query.filtered.review_summary.json").read_text())
            self.assertEqual(full["n_difference_events"], 4)
            self.assertEqual((full["candidate_regions"], full["regions_coalesced"], full["regions_overflow"]), (3, 2, 1))
            self.assertEqual((filtered["excluded_end_events"], filtered["n_difference_events"]), (excluded, count))
            if topology == "circular":
                self.assertEqual((root / "query.review_regions.bed").read_text(), (root / "query.filtered.review_regions.bed").read_text())
        linear = SequenceEndContext({"c": 20000}, {"c": "linear"})
        circular = SequenceEndContext({"c": 20000}, {"c": "circular"})
        for start, end, excluded in ((1, 100, True), (4900, 5001, True), (4900, 5002, False),
                                     (14999, 15100, False), (15000, 15100, True)):
            self.assertEqual(linear.classify("c", start, end)["END_CONTEXT"] == "end_proximal", excluded)
            self.assertEqual(circular.classify("c", start, end)["END_CONTEXT"], "internal")
        short = SequenceEndContext({"c": 8000}, {"c": "linear"})
        self.assertEqual(short.classify("c", 1000, 7000)["END_CONTEXT"], "internal")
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
