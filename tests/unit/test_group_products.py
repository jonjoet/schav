import unittest
from unittest.mock import patch
import json

from support import options, scratch
from group_products import build_group, copy_read_payload


class GroupPublicationTests(unittest.TestCase):
    def read_report(self, root, directory, meta, frames=None):
        (root / directory / "read_evidence.json").write_text(json.dumps(dict(identity=meta,
            enabled_consumers=["read_coverage", "read_composition"], metrics={}, frames=frames or ["original"],
            coverage_policy={}, composition_policy={})))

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
            meta = dict(group="g", sample="s", read_input=read_input, target=target)
            self.read_report(root, name, meta)
            job["reads"].append(dict(meta=meta, directory=name))
            job["selected_analyses"].append(meta | dict(operation="read_coverage"))
        manifest = build_group(job, root)
        self.assertEqual([r["directory"] for r in manifest["reads"]], [
            "data/reads/s/ont/reference", "data/reads/s/paired/reference", "data/reads/s/ont/observed"])
        self.assertTrue((root / "products/reads/s/ont/observed/read_evidence.json").is_file())
        for mismatch in (dict(group="other"), dict(sample="other"), dict(read_input="other"), dict(target="observed")):
            with self.subTest(mismatch=mismatch):
                root, job = self.case()
                (root / "evidence").mkdir()
                meta = dict(group="g", sample="s", read_input="r", target="reference")
                self.read_report(root, "evidence", meta)
                job["reads"] = [dict(meta=meta, directory="evidence")]
                job["selected_analyses"] = [meta | mismatch | dict(operation="read_composition")]
                with self.assertRaisesRegex(ValueError, "selected read_composition product missing"):
                    build_group(job, root)

    def test_immutable_read_links_resolve_staging_and_copy_on_failure(self):
        root = scratch("read-copy")
        source, staged = root / "source", root / "staged"
        source.write_bytes(b"finished immutable read product\n")
        staged.symlink_to(source)
        before = source.read_bytes()
        copy_read_payload(staged, root / "linked")
        self.assertEqual(source.stat().st_ino, (root / "linked").stat().st_ino)
        self.assertFalse((root / "linked").is_symlink())
        with patch("group_products.os.link", side_effect=OSError("forced cross-mount failure")):
            copy_read_payload(staged, root / "copied")
        self.assertNotEqual(source.stat().st_ino, (root / "copied").stat().st_ino)
        self.assertEqual((root / "copied").read_bytes(), before)
        self.assertEqual(source.read_bytes(), before)

    def test_rotated_coordinates_prepare_once_without_original_annotations(self):
        root, job = self.case()
        job["options"]["bundle_rotated_reads"] = True
        job["reads"] = []
        for name in ("ont", "paired"):
            (root / name).mkdir()
            meta = dict(group="g", sample="s", read_input=name, target="observed", assembly_key=["observed", "s"],
                        contigs=job["assemblies"][0]["meta"]["contigs"])
            self.read_report(root, name, meta, ["original", "rotated"])
            (root / name / "rotated.fasta").write_bytes((root / "fasta").read_bytes())
            (root / name / "rotated.fasta.fai").write_bytes((root / "fai").read_bytes())
            job["reads"].append(dict(meta=meta, directory=name))
        manifest = build_group(job, root)
        rotated = [a for a in manifest["assemblies"] if a["meta"]["owner_kind"] == "rotated"]
        self.assertEqual(len(rotated), 1)
        self.assertEqual(rotated[0]["meta"]["assembly_key"], ["rotated", ["observed", "s"]])
        self.assertFalse(rotated[0]["has_annotation"])
        destination = root / "bundle_assets" / rotated[0]["directory"]
        self.assertEqual({p.name for p in destination.iterdir()}, {"sequence.fasta", "sequence.fasta.fai"})
