import gzip
import unittest
from input_formats import fasta_records
from prepare_fasta import prepare_fasta
from support import scratch


class PrepareFastaTests(unittest.TestCase):
    def test_uneven_wrapping_and_blank_lines_preserve_headers_and_bases(self):
        for compressed in (False, True):
            root = scratch("rewrap-fasta")
            source = root / "input.fasta"
            text = ">id:1 description\nAcgT\n\n" + "R" * 75 + "\nC\n>id2\nAA\nA\n"
            if compressed:
                with gzip.open(source, "wt") as handle:
                    handle.write(text)
            else:
                source.write_text(text)
            out = root / "sequence.fasta"
            prepare_fasta(source, out, compressed)
            self.assertEqual(list(fasta_records(out)), [("id:1 description", "AcgT" + "R" * 75 + "C"), ("id2", "AAA")])
            self.assertEqual(out.read_text().splitlines(), [">id:1 description", "AcgT" + "R" * 56, "R" * 19 + "C", ">id2", "AAA"])
