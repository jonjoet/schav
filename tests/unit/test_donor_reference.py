import contextlib
import io
import unittest

from support import scratch
from input_formats import fasta_records
from prepare_donor_reference import prepare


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


if __name__ == "__main__":
    unittest.main()
