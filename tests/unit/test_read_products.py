import errno
import json
import os
import unittest
from unittest.mock import patch

from support import scratch
from read_products import package


class ReadProductsTests(unittest.TestCase):
    def case(self, consumers):
        root = scratch("read-products")
        for name in ("bam", "bai", "frames.tsv", "rotated.fa", "rotated.fa.fai"):
            (root / name).write_bytes(b"immutable fixture payload\n")
        for directory in ("selected", "bigwigs", "counts"):
            (root / directory).mkdir()
            (root / directory / "provenance.json").write_text(json.dumps(dict(stage=directory, commands=[], tools=[])))
        metrics = {metric: dict(status="available" if metric == "depth" else "unavailable", reason="" if metric == "depth" else "no_defined_positions")
                   for metric in ("depth", "A", "C", "G", "T", "ref", "nonref")}
        (root / "selected/selection.json").write_text(json.dumps(dict(metrics=metrics if "read_composition" in consumers else {})))
        for name in ("coverage.bw", "composition.depth.bw"):
            (root / "bigwigs" / name).write_bytes(b"binary fixture\n")
        for name in ("composition.counts.tsv.gz", "composition.counts.tsv.gz.tbi"):
            (root / "counts" / name).write_bytes(b"indexed fixture\n")
        frame = dict(bam=str(root / "bam"), bai=str(root / "bai"), frame_map=str(root / "frames.tsv"),
                     fasta=str(root / "rotated.fa"), fai=str(root / "rotated.fa.fai"))
        job = dict(meta=dict(group="g", sample="s", read_input="r", target="observed", technology="ont",
                            assembly_key=["observed", "s"], coordinate_assembly='["observed","s"]'),
                   frames=dict(original=frame, rotated=frame), enabled_consumers=consumers, provenance=[])
        return root, job

    def test_independent_consumers_and_undefined_metrics(self):
        for consumers in (["read_coverage"], ["read_composition"], ["read_coverage", "read_composition"]):
            with self.subTest(consumers=consumers):
                root, job = self.case(consumers)
                report = package(job, root / "selected", root / "bigwigs", root / "counts", root / "products", "utils-test-pin")
                self.assertEqual((root / "products/coverage.bw").exists(), "read_coverage" in consumers)
                self.assertEqual((root / "products/composition.counts.tsv.gz").exists(), "read_composition" in consumers)
                self.assertFalse((root / "products/composition.A.bw").exists())
                self.assertEqual(report["identity"]["read_input"], "r")
                self.assertEqual(report["enabled_consumers"], consumers)
                self.assertEqual((root / "products/rotated.bam").read_bytes(), (root / "bam").read_bytes())
                self.assertFalse((root / "products/original.bam").is_symlink())
                if "read_composition" in consumers:
                    self.assertEqual(report["metrics"]["ref"]["reason"], "no_defined_positions")

    def test_missing_selected_product_fails(self):
        root, job = self.case(["read_composition"])
        (root / "counts/composition.counts.tsv.gz.tbi").unlink()
        with self.assertRaisesRegex(ValueError, "missing/empty required read product.*tbi"):
            package(job, root / "selected", root / "bigwigs", root / "counts", root / "products", "utils-test-pin")

    def test_resolved_payload_links_and_copy_fallback(self):
        for failure in (None, errno.EXDEV, errno.EOPNOTSUPP):
            with self.subTest(link_failure=failure):
                root, job = self.case(["read_coverage", "read_composition"])
                staged = root / "staged.bam"
                staged.symlink_to(root / "bam")
                job["frames"]["original"]["bam"] = str(staged)
                with patch("group_products.os.link", wraps=os.link,
                           side_effect=OSError(failure, "unsupported link") if failure else None):
                    package(job, root / "selected", root / "bigwigs", root / "counts", root / "products", "utils-test-pin")
                for name, source in (("original.bam", "bam"), ("rotated.bam", "bam"), ("rotated.bam.bai", "bai"),
                                     ("rotated.fasta", "rotated.fa"), ("rotated.fasta.fai", "rotated.fa.fai")):
                    output = root / "products" / name
                    self.assertFalse(output.is_symlink())
                    self.assertEqual(output.read_bytes(), (root / source).read_bytes())
                    self.assertEqual(output.stat().st_ino == (root / source).stat().st_ino, failure is None)
