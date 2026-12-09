#!/usr/bin/env python3
# MIT License
#
# Copyright (c) 2026 Jonathan Turner
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

"""Exact-record selection tests for the additive focused donor BAM."""

from __future__ import annotations

from pathlib import Path
import subprocess
from support import scratch
import unittest


ROOT = Path(__file__).resolve().parents[2]
FILTER = ROOT / "bin" / "filter_donor_sam.awk"
KEY_HEADER = (
    "donor_id\tsam_flag\tcontig\tsam_pos\tcigar\tplacement_id\tchain_id\n"
)
SAM_HEADER = "@HD\tVN:1.6\tSO:coordinate\n@SQ\tSN:chr1\tLN:1000\n"


def sam_record(
    donor: str,
    flag: int,
    pos: int,
    cigar: str,
    sequence: str = "AAAAAAAAAA",
) -> str:
    return (
        f"{donor}\t{flag}\tchr1\t{pos}\t60\t{cigar}\t*\t0\t0\t"
        f"{sequence}\t*\tNM:i:0\n"
    )


class FocusedSamFilterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = scratch("test_filter_donor_sam")

    def run_filter(self, key_text: str, sam_text: str) -> subprocess.CompletedProcess[str]:
        key_path = self.tmp / "focus_keys.tsv"
        key_path.write_text(key_text)
        return subprocess.run(
            ["awk", "-f", str(FILTER), str(key_path), "-"],
            cwd=ROOT,
            input=sam_text,
            text=True,
            capture_output=True,
        )

    def test_selects_exact_primary_and_supplementary_records(self) -> None:
        keys = KEY_HEADER + (
            "donor_main\t0\tchr1\t101\t10=\tp1\tc1\n"
            "donor_split\t2048\tchr1\t301\t5S5=\tp2\tc2\n"
        )
        main = sam_record("donor_main", 0, 101, "10=")
        partial = sam_record("donor_partial", 256, 201, "5=5S")
        split = sam_record("donor_split", 2048, 301, "5S5=")
        result = self.run_filter(keys, SAM_HEADER + main + partial + split)

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, SAM_HEADER + main + split)
        self.assertIn("selected 2 of 2 requested records", result.stderr)

    def test_crlf_key_file_is_accepted(self) -> None:
        keys = (
            KEY_HEADER + "donor_main\t0\tchr1\t101\t10=\tp1\tc1\n"
        ).replace("\n", "\r\n")
        record = sam_record("donor_main", 0, 101, "10=")
        result = self.run_filter(keys, SAM_HEADER + record)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, SAM_HEADER + record)

    def test_header_only_keys_emit_header_only_sam(self) -> None:
        result = self.run_filter(
            KEY_HEADER,
            SAM_HEADER + sam_record("donor_partial", 0, 201, "5=5S"),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, SAM_HEADER)
        self.assertIn("selected 0 of 0 requested records", result.stderr)

    def test_missing_key_is_rejected(self) -> None:
        keys = KEY_HEADER + "donor_main\t0\tchr1\t101\t10=\tp1\tc1\n"
        result = self.run_filter(
            keys,
            SAM_HEADER + sam_record("donor_main", 0, 102, "10="),
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("did not match one SAM record: p1", result.stderr)

    def test_duplicate_key_and_malformed_header_are_rejected(self) -> None:
        row = "donor_main\t0\tchr1\t101\t10=\tp1\tc1\n"
        for keys in (KEY_HEADER + row + row, "donor_id\tsam_flag\n" + row):
            with self.subTest(keys=keys):
                result = self.run_filter(keys, SAM_HEADER)
                self.assertEqual(result.returncode, 2)

    def test_one_key_matching_duplicate_records_is_rejected(self) -> None:
        keys = KEY_HEADER + "donor_main\t0\tchr1\t101\t10=\tp1\tc1\n"
        record = sam_record("donor_main", 0, 101, "10=")
        result = self.run_filter(keys, SAM_HEADER + record + record)
        self.assertEqual(result.returncode, 2)
        self.assertIn("matched multiple SAM records: p1", result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
