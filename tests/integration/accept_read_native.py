#!/usr/bin/env python3
"""Independent expected sites for the handcrafted SAM/tool batch, never a mapper run."""
import csv
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "bin"))
from read_composition import BedGraph, summarize
from select_read_frames import coverage_rows
from read_composition import Reference


def accept(root):
    root = Path(root)
    expected = json.loads((root / "expected.json").read_text())
    assert (root / "mosdepth-version.txt").read_text().strip() == "mosdepth 0.3.14"
    assert (root / "samtools-version.txt").read_text().splitlines()[:2] == ["samtools 1.22.1", "Using htslib 1.22.1"]
    summarize(root / "full.pileup.gz", root / "reference.fasta", root / "reference.fasta.fai", "original", root / "counts.tsv.gz")
    with gzip.open(root / "counts.tsv.gz", "rt") as handle:
        table = {(r["#contig"], int(r["pos"])): r for r in csv.DictReader(handle, delimiter="\t")}
    reference = Reference(root / "reference.fasta", root / "reference.fasta.fai")
    coverage = {(name, p + 1): int(value) for name, start, end, value in coverage_rows(root / "coverage.per-base.bed.gz", reference.contigs)
                for p in range(start, end)}
    reference.close()
    with (root / "coverage.normalized.bedgraph").open("w") as handle:
        reference = Reference(root / "reference.fasta", root / "reference.fasta.fai")
        for name, start, end, value in coverage_rows(root / "coverage.per-base.bed.gz", reference.contigs):
            handle.write(f"{name}\t{start}\t{end}\t{value}\n")
        reference.close()
    for metric in ("depth", "A", "C", "G", "T", "ref", "nonref"):
        with (root / f"composition.{metric}.bedgraph").open("w") as handle:
            graph = BedGraph(handle)
            for (name, pos), row in table.items():
                value = row["acgt_depth"] if metric == "depth" else row[f"{metric}_fraction"]
                graph.add(name, pos, value or None)
            graph.flush()
    exact = table["z_exact", 10]
    assert coverage["z_exact", 10] == 6
    assert int(exact["acgt_depth"]) == 4
    assert [int(exact[column]) for column in ("A_fwd", "A_rev", "C_fwd", "C_rev", "G_fwd", "G_rev", "T_fwd", "T_rev")] == expected["exact"]["counts"]
    assert [exact[f"{base}_fraction"] for base in ("A", "C", "G", "T", "ref", "nonref")] == expected["exact"]["fractions"]
    assert table["z_exact", 20]["acgt_depth"] == "1" and coverage["z_exact", 20] == 1
    for pos in (10, 20, 30):
        assert table["flags", pos]["acgt_depth"] == "1" and coverage["flags", pos] == 1
    assert table["flags", 40]["acgt_depth"] == "2" and coverage["flags", 40] == 2
    for chrom, truth in expected["overlap"].items():
        for pos in range(101, 251):
            overlap = 151 <= pos <= 200
            depth = truth["acgt_depth"] if overlap else 1
            cov = truth["coverage"] if overlap else 1
            assert int(table[chrom, pos]["acgt_depth"]) == depth, (chrom, pos, table[chrom, pos])
            assert coverage[chrom, pos] == cov, (chrom, pos, coverage[chrom, pos])
            if chrom == "disagree" and overlap:
                assert table[chrom, pos]["A_fwd"] == "1" and table[chrom, pos]["C_rev"] == "0"
    assert table["ambiguous", 2]["A_fraction"] == "0.5" and table["ambiguous", 2]["C_fraction"] == "0.5"
    assert table["ambiguous", 2]["ref_fraction"] == table["ambiguous", 2]["nonref_fraction"] == ""
    for pos in range(1, 12):
        assert coverage["a_uncovered", pos] == 0 and table["a_uncovered", pos]["acgt_depth"] == "0"
        assert all(table["a_uncovered", pos][f"{base}_fraction"] == "" for base in ("A", "C", "G", "T", "ref", "nonref"))
    records = (root / "full.export.sam").read_text().splitlines()
    assert len(records) == expected["records"]
    flags = [int(line.split("\t")[1]) for line in records]
    assert all(flag in flags for flag in (4, 256, 512, 1024, 2048, 99, 147, 97, 145))
    result = dict(status="passed", records=len(records), expected=expected, positions=len(table), coverage_positions=len(coverage))
    (root / "native-acceptance.json").write_text(json.dumps(result, indent=2) + "\n")
    print("native count/quality/flag/overlap/zero checks passed")


if __name__ == "__main__":
    accept(sys.argv[1])
