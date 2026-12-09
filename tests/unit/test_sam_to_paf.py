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

"""Contract tests for deterministic conversion of canonical donor SAM to PAF."""

from __future__ import annotations

import os
import csv
import hashlib
from pathlib import Path
import subprocess
import sys
from support import scratch
import unittest


ROOT = Path(__file__).resolve().parents[2]
SCRIPT = Path(
    os.environ.get(
        "SCHAV_SAM_TO_PAF_SCRIPT",
        ROOT / "bin" / "sam_to_paf.py",
    )
)


def optional_tags(fields: list[str]) -> dict[str, tuple[str, str]]:
    tags: dict[str, tuple[str, str]] = {}
    for field in fields:
        name, kind, value = field.split(":", 2)
        if name in tags:
            raise AssertionError(f"duplicate PAF tag: {name}")
        tags[name] = (kind, value)
    return tags


class SamToPafTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = scratch("test_sam_to_paf")

    @staticmethod
    def sam_record(
        query: str,
        flag: int,
        pos: int,
        cigar: str,
        sequence: str,
        *,
        cs: str = "=AC*gt+CA=TT-tc=G",
        sa: str | None = None,
    ) -> str:
        tags = [
            "NM:i:5",
            "MD:Z:2G2^TC1",
            "AS:i:37",
            "ms:i:41",
            "s1:i:45",
            "s2:i:29",
            "cm:i:12",
            "nn:i:0",
            "de:f:0.125",
            "rl:i:7",
            f"cs:Z:{cs}",
            "tp:A:P",
        ]
        if sa is not None:
            tags.append(f"SA:Z:{sa}")
        return "\t".join(
            [
                query,
                str(flag),
                "frame_chr",
                str(pos),
                "60",
                cigar,
                "*",
                "0",
                "0",
                sequence,
                "*",
                *tags,
            ]
        )

    def convert(
        self,
        records: list[str],
        donor_lengths: dict[str, int] | None = None,
        target_fai_text: str = "frame_chr\t1000\t0\t0\t0\n",
    ) -> tuple[subprocess.CompletedProcess[str], Path, Path]:
        self.assertTrue(SCRIPT.is_file(), f"SAM-to-PAF converter is absent: {SCRIPT}")
        sam = self.tmp / "placements.sam"
        sam.write_text(
            "@HD\tVN:1.6\tSO:unsorted\n"
            "@SQ\tSN:frame_chr\tLN:1000\n"
            + "\n".join(records)
            + "\n"
        )
        paf = self.tmp / "placements.paf"
        identity = self.tmp / "placements.identity.tsv"
        if donor_lengths is None:
            donor_lengths = {}
            for record in records:
                fields = record.split("\t")
                sequence = fields[9]
                self.assertNotEqual(
                    sequence,
                    "*",
                    "pass donor_lengths explicitly for a record without SEQ",
                )
                donor_lengths[fields[0]] = len(sequence)
        donor_fai = self.tmp / "donors.fasta.fai"
        donor_fai.write_text(
            "".join(f"{name}\t{length}\t0\t0\t0\n" for name, length in donor_lengths.items())
        )
        target_fai = self.tmp / "frame.fasta.fai"
        target_fai.write_text(target_fai_text)
        result = subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--sam",
                str(sam),
                "--donor-fai",
                str(donor_fai),
                "--target-fai",
                str(target_fai),
                "--out-paf",
                str(paf),
                "--out-identity",
                str(identity),
            ],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        return result, paf, identity

    @staticmethod
    def read_paf(path: Path) -> list[tuple[list[str], dict[str, tuple[str, str]]]]:
        rows = []
        with path.open() as handle:
            for line in handle:
                fields = line.rstrip("\n").split("\t")
                rows.append((fields[:12], optional_tags(fields[12:])))
        return rows

    def test_coordinates_flags_long_cs_scoring_and_sa_are_copied(self) -> None:
        sequence = "AACGTACGTAA"
        records = [
            self.sam_record(
                "plus",
                0,
                101,
                "1S2=1X2I2=2D1=2S",
                sequence,
                sa="frame_chr,401,+,3S8=,50,0;",
            ),
            self.sam_record(
                "minus",
                16,
                201,
                "1S2=1X2I2=2D1=2S",
                sequence,
            ),
            self.sam_record(
                "secondary",
                0x100,
                301,
                "1S2=1X2I2=2D1=2S",
                sequence,
            ),
            self.sam_record(
                "secondary_supplementary",
                0x100 | 0x800,
                401,
                "1S2=1X2I2=2D1=2S",
                sequence,
            ),
        ]
        result, paf, identity = self.convert(records)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = {fields[0]: (fields, tags) for fields, tags in self.read_paf(paf)}
        self.assertEqual(set(rows), {
            "plus", "minus", "secondary", "secondary_supplementary"
        })

        plus, plus_tags = rows["plus"]
        self.assertEqual(
            plus[:12],
            ["plus", "11", "1", "9", "+", "frame_chr", "1000",
             "100", "108", "5", "10", "60"],
        )
        minus, _ = rows["minus"]
        self.assertEqual(minus[1:9], ["11", "2", "10", "-", "frame_chr", "1000", "200", "208"])

        required_copied = {
            "cg": ("Z", "1S2=1X2I2=2D1=2S"),
            "MD": ("Z", "2G2^TC1"),
            "cs": ("Z", "=AC*gt+CA=TT-tc=G"),
            "NM": ("i", "5"),
            "AS": ("i", "37"),
            "ms": ("i", "41"),
            "s1": ("i", "45"),
            "s2": ("i", "29"),
            "cm": ("i", "12"),
            "nn": ("i", "0"),
            "de": ("f", "0.125"),
            "rl": ("i", "7"),
            "SA": ("Z", "frame_chr,401,+,3S8=,50,0;"),
        }
        for tag, expected in required_copied.items():
            self.assertEqual(plus_tags.get(tag), expected, tag)

        expected_flags = {
            "plus": (0, "primary", 0, 0),
            "minus": (16, "primary", 0, 0),
            "secondary": (0x100, "secondary", 1, 0),
            "secondary_supplementary": (
                0x100 | 0x800,
                "secondary_supplementary",
                1,
                1,
            ),
        }
        for query, (flag, alignment_class, secondary, supplementary) in expected_flags.items():
            _, tags = rows[query]
            self.assertEqual(tags["sf"], ("i", str(flag)))
            self.assertEqual(tags["ac"], ("Z", alignment_class))
            self.assertEqual(tags["is"], ("i", str(secondary)))
            self.assertEqual(tags["su"], ("i", str(supplementary)))

        identity_text = identity.read_text()
        for query in expected_flags:
            self.assertIn(query, identity_text)
        self.assertEqual(len(identity_text.rstrip("\n").splitlines()), 5)
        with identity.open() as handle:
            identities = {row["query_name"]: row for row in csv.DictReader(handle, delimiter="\t")}
        for line in paf.read_text().splitlines():
            self.assertEqual(identities[line.split("\t")[0]]["paf_sha256"],
                             hashlib.sha256(line.encode()).hexdigest())

    def test_supplementary_class_is_derived_from_flag_not_tp(self) -> None:
        record = self.sam_record(
            "supplementary",
            0x800,
            101,
            "1S2=1X2I2=2D1=2S",
            "AACGTACGTAA",
        )
        result, paf, _ = self.convert([record])
        self.assertEqual(result.returncode, 0, result.stderr)
        _, tags = self.read_paf(paf)[0]
        self.assertEqual(tags["ac"], ("Z", "supplementary"))
        self.assertEqual(tags["is"], ("i", "0"))
        self.assertEqual(tags["su"], ("i", "1"))

    def test_one_sided_split_clips_are_counted_once(self) -> None:
        sequence = "AACGTACGTA"
        records = [
            self.sam_record(
                "left_segment",
                0,
                101,
                "5=5S",
                sequence,
                cs="=AACGT",
            ),
            self.sam_record(
                "right_segment",
                0x800,
                201,
                "5S5=",
                sequence,
                cs="=ACGTA",
            ),
        ]
        result, paf, _ = self.convert(records)
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = {fields[0]: fields for fields, _tags in self.read_paf(paf)}
        self.assertEqual(
            rows["left_segment"][:12],
            [
                "left_segment", "10", "0", "5", "+", "frame_chr", "1000",
                "100", "105", "5", "5", "60",
            ],
        )
        self.assertEqual(
            rows["right_segment"][:12],
            [
                "right_segment", "10", "5", "10", "+", "frame_chr", "1000",
                "200", "205", "5", "5", "60",
            ],
        )

    def test_missing_long_cs_is_rejected_without_partial_outputs(self) -> None:
        record = self.sam_record(
            "bad",
            0,
            101,
            "8=",
            "AACGTACG",
            cs="=AACCGGTT",
        ).replace("\tcs:Z:=AACCGGTT", "")
        result, paf, identity = self.convert([record])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("cs", result.stderr.lower())
        self.assertFalse(paf.exists())
        self.assertFalse(identity.exists())

    def test_missing_post_calmd_md_is_rejected_without_partial_outputs(self) -> None:
        record = self.sam_record(
            "bad_md",
            0,
            101,
            "8=",
            "AACGTACG",
            cs="=AACCGGTT",
        ).replace("\tMD:Z:2G2^TC1", "")
        result, paf, identity = self.convert([record])
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("md", result.stderr.lower())
        self.assertFalse(paf.exists())
        self.assertFalse(identity.exists())

    def test_mapped_alternative_without_sequence_is_rejected(self) -> None:
        record = self.sam_record("bad_secondary", 0x100, 101, "8=", "*")
        result, paf, identity = self.convert(
            [record], donor_lengths={"bad_secondary": 8}
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("sequence", result.stderr.lower())
        self.assertFalse(paf.exists())
        self.assertFalse(identity.exists())

    def test_wrong_dictionary_order_length_and_coordinate_bounds_are_rejected(self) -> None:
        record = self.sam_record("donor", 0, 101, "8=", "AACGTACG", cs="=AACGTACG")
        for target in ("frame_chr\t999\t0\t0\t0\n",
                       "extra\t10\t0\t0\t0\nframe_chr\t1000\t0\t0\t0\n"):
            with self.subTest(target=target):
                result, paf, identity = self.convert([record], target_fai_text=target)
                self.assertEqual(result.returncode, 2)
                self.assertIn("exactly match", result.stderr)
                self.assertFalse(paf.exists())
                self.assertFalse(identity.exists())
        for invalid, lengths in ((record.replace("\t101\t", "\t999\t"), {"donor": 8}),
                                  (record, {"donor": 9})):
            with self.subTest(invalid=invalid[:30], lengths=lengths):
                result, paf, identity = self.convert([invalid], donor_lengths=lengths)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(paf.exists())
                self.assertFalse(identity.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
