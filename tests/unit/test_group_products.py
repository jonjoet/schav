import unittest

from support import options, scratch
from group_products import build_group


class GroupPublicationTests(unittest.TestCase):
    def case(self):
        root = scratch("group-products")
        (root / "fasta").write_text(">c\nACGT\n")
        (root / "fai").write_text("c\t4\t3\t4\t5\n")
        annotation = ["source.gff3", "annotation.gff3.gz", "annotation.gff3.gz.tbi"]
        for name in annotation:
            (root / name).write_text("metadata fixture\n")
        observed = dict(owner_kind="observed", sample="s", group="", assembly_key=["observed", "s"], contigs=[dict(seqid="c", length=4, topology="circular")])
        job = dict(group="g", sample_order=["s"], options=options(), selected_analyses=[], comparisons=[], summaries=[], donors=[],
            assemblies=[dict(meta=observed, fasta="fasta", fai="fai", annotation_files=annotation)])
        return root, job

    def test_donor_only_has_no_comparisons_and_preserves_sources(self):
        root, job = self.case()
        (root / "placements").mkdir()
        (root / "placements/full.placements.tsv").write_text("donor evidence\n")
        target = dict(group="g", sample="s", target="observed", assembly_key=["observed", "s"])
        job["donors"] = [dict(meta=target, directory="placements")]
        donor_meta = dict(owner_kind="donor", group="g", sample="", assembly_key=["donor", "g"], contigs=job["assemblies"][0]["meta"]["contigs"])
        job["assemblies"].append(dict(meta=donor_meta, fasta="fasta", fai="fai", annotation_files=[]))
        manifest = build_group(job, root)
        self.assertFalse((root / "products/comparisons").exists())
        self.assertTrue((root / "products/donors/observed/s/full.placements.tsv").is_file())
        self.assertTrue((root / "products/donors/donors.fasta").is_file())
        self.assertEqual(manifest["assemblies"][0]["directory"], "data/assemblies/observed/s")
        self.assertEqual((root / "bundle_assets/data/assemblies/observed/s/annotation.source.gff3").read_bytes(), (root / "source.gff3").read_bytes())

    def test_bundle_disabled_retains_external_evidence_without_input_copies(self):
        root, job = self.case()
        job["options"]["jbrowse_bundle"] = False
        (root / "comparison").mkdir()
        (root / "comparison/query.differences.tsv").write_text("difference evidence\n")
        job["comparisons"] = [dict(meta=dict(sample="s"), directory="comparison")]
        manifest = build_group(job, root)
        self.assertTrue((root / "products/comparisons/s/query.differences.tsv").is_file())
        self.assertTrue((root / "products/comparisons/s/query.annotation.source.gff3").is_file())
        self.assertFalse(any((root / "products/comparisons").rglob("*.fasta*")))
        self.assertEqual(list((root / "bundle_assets").iterdir()), [])
        self.assertEqual(manifest["assemblies"], [])

    def test_missing_selected_product_is_not_an_empty_success(self):
        root, job = self.case()
        job["selected_analyses"] = [dict(operation="assembly_comparison", sample="s")]
        with self.assertRaisesRegex(ValueError, "selected assembly_comparison product missing"):
            build_group(job, root)

    def test_reads_have_distinct_input_target_paths_and_full_key_checks(self):
        root, job = self.case()
        job["reads"] = []
        for read_input, target in (("ont", "reference"), ("paired", "reference"), ("ont", "observed")):
            name = read_input + "-" + target
            (root / name).mkdir()
            (root / name / "read_evidence.json").write_text("{}\n")
            meta = dict(group="g", sample="s", read_input=read_input, target=target)
            job["reads"].append(dict(meta=meta, directory=name))
            job["selected_analyses"].append(meta | dict(operation="read_coverage"))
        manifest = build_group(job, root)
        self.assertEqual([r["directory"] for r in manifest["reads"]], [
            "data/reads/s/ont/reference", "data/reads/s/paired/reference", "data/reads/s/ont/observed"])
        self.assertTrue((root / "products/reads/s/ont/observed/read_evidence.json").is_file())
        for mismatch in (dict(group="other"), dict(sample="other"), dict(read_input="other"), dict(target="observed")):
            with self.subTest(mismatch=mismatch):
                root, job = self.case()
                (root / "evidence").mkdir()  # Empty valid result directories still count as products.
                meta = dict(group="g", sample="s", read_input="r", target="reference")
                job["reads"] = [dict(meta=meta, directory="evidence")]
                job["selected_analyses"] = [meta | mismatch | dict(operation="read_composition")]
                with self.assertRaisesRegex(ValueError, "selected read_composition product missing"):
                    build_group(job, root)
