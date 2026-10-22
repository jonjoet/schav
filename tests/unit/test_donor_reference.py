import contextlib
import gzip
import io
import unittest

from support import scratch
from input_formats import fasta_records
from prepare_donor_reference import prepare
from prepare_gff import prepare_gff


class DonorReferenceTests(unittest.TestCase):
    def test_circular_headers_warn_preserve_and_stay_linear(self):
        for header in ("donor circular=true", "donor topology=circular"):
            with self.subTest(header=header):
                root = scratch("donor-header")
                fasta = root / "source.fasta"
                fasta.write_text(f">{header}\nAcgTRYSW\n")
                stream = io.StringIO()
                with contextlib.redirect_stderr(stream):
                    inventory = prepare(fasta, root / "donors.fasta", root / "inventory.json")
                self.assertIn("donor", stream.getvalue())
                self.assertIn("linearly", stream.getvalue())
                self.assertEqual(list(fasta_records(root / "donors.fasta")), [(header, "AcgTRYSW")])
                self.assertEqual(inventory["donors"][0]["topology"], "linear")
                self.assertEqual(inventory["donors"][0]["feature_count"], 0)

    def test_gzip_optional_annotations_unmatched_and_source_tail_preserved(self):
        root = scratch("donor-gff")
        fasta = root / "source.fasta.gz"
        with gzip.open(fasta, "wt") as handle:
            handle.write(">d\n" + "A" * 1000 + "\n")
        source = "##gff-version 3\nextra\ts\tgene\t1\t2000\t.\t+\t.\tID=extra\nd\ts\tgene\t101\t200\t.\t+\t.\tID=feature\n##FASTA\n>d\nAAAA\n"
        (root / "annotation.gff3").write_text(source)
        with contextlib.redirect_stderr(io.StringIO()):
            inventory = prepare(fasta, root / "donors.fasta", root / "inventory.json", root / "annotation.gff3",
                compressed=True, allow_unmatched=True, out_source=root / "source.gff3", out_features=root / "features.gff3")
        self.assertEqual((root / "source.gff3").read_text(), source)
        indexed = (root / "features.gff3").read_text()
        self.assertNotIn("##FASTA", indexed)
        self.assertIn("extra\ts\tgene", indexed)
        self.assertEqual(inventory["donors"][0]["feature_count"], 1)
        self.assertEqual(len(inventory["warnings"]), 1)


if __name__ == "__main__":
    unittest.main()
