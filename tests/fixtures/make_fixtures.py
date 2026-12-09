#!/usr/bin/env python3
"""Generate the small milestone-1 fixture family; no downloads or dependencies."""
import argparse
import csv
import json
import random
from pathlib import Path

SEED = 20261022


def make_fixtures(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)

    def dna(length):
        return "".join(rng.choice("ACGT") for _ in range(length))

    def fasta(name, records):
        with (out / name).open("w") as handle:
            for seqid, seq in records:
                handle.write(f">{seqid}\n")
                for start in range(0, len(seq), 60):
                    handle.write(seq[start:start + 60] + "\n")

    def gff(name, records):
        (out / name).write_text("##gff-version 3\n" + "".join(
            f"{seqid}\tfixture\tgene\t{start}\t{end}\t.\t+\t.\tID={feature}\n"
            for seqid, start, end, feature in records))

    def table(name, header, records):
        with (out / name).open("w", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            writer.writerows(records)

    reference = dna(18000)
    snp = "ACGT"[("ACGT".index(reference[6000]) + 1) % 4]
    observed_a = reference[:6000] + snp + reference[6001:]
    insertion = dna(120)
    # Reject boundary ambiguity deterministically, before any mapper is involved.
    while insertion[0] == reference[9000] or insertion[-1] == reference[8999]:
        insertion = dna(120)
    assert insertion[0] != reference[9000] and insertion[-1] != reference[8999]
    observed_b = reference[:9000] + insertion + reference[9000:]
    absent = dna(2000)
    circle = dna(10000)
    fasta("reference.fasta", [("ref_chr", reference)])
    fasta("A.fasta", [("query_chr", observed_a)])
    fasta("B.fasta", [("query_chr", observed_b)])
    fasta("donors.fasta", [("exact", reference[2000:4000]), ("changed", reference[5000:7000]), ("absent", absent)])
    fasta("circle.fasta", [("circle_chr", circle)])
    fasta("circle_donor.fasta", [("circle_exact", circle[2000:4000])])
    gff("reference.gff3", [("ref_chr", 101, 300, "reference_gene")])
    gff("query.gff3", [("query_chr", 101, 300, "query_gene")])
    gff("donors.gff3", [("exact", 101, 200, "donor_feature")])
    gff("circle.gff3", [("circle_chr", 101, 300, "circle_gene"), ("circle_chr", 9500, 10200, "origin_crossing")])
    for name in ("ont.fastq", "R1.fastq", "R2.fastq"):
        (out / name).write_text("".join(f"@read{i}\n{reference[i:i+100]}\n+\n{'I' * 100}\n" for i in range(3)))
    table("groups.tsv", ["group", "reference_fasta", "reference_gff", "reference_topology", "donor_fasta", "donor_gff"], [
        ["compare", "reference.fasta", "reference.gff3", "linear", "donors.fasta", "donors.gff3"],
        ["reference_donor", "reference.fasta", "reference.gff3", "linear", "donors.fasta", "donors.gff3"],
        ["observed_donor", "", "", "", "circle_donor.fasta", ""],
        ["read_only", "reference.fasta", "reference.gff3", "linear", "", ""],
    ])
    table("assignments.tsv", ["sample", "group", "assembly_fasta", "assembly_gff", "topology"], [
        ["A", "compare", "A.fasta", "query.gff3", "linear"],
        ["B", "compare", "B.fasta", "query.gff3", "linear"],
        ["C", "compare", "reference.fasta", "reference.gff3", "linear"],
        ["circle_first", "observed_donor", "circle.fasta", "circle.gff3", "circular"],
        ["circle_second", "observed_donor", "circle.fasta", "circle.gff3", "circular"],
        ["read_sample", "read_only", "", "", ""],
    ])
    table("reads.tsv", ["sample", "read_input", "technology", "file", "mate_file"], [
        ["A", "ont", "ont", "ont.fastq", ""],
        ["A", "paired", "illumina", "R1.fastq", "R2.fastq"],
        ["read_sample", "ont", "ont", "ont.fastq", ""],
    ])
    (out / "run.yaml").write_text("groups: groups.tsv\nassignments: assignments.tsv\nreads: reads.tsv\n")
    expected = dict(schema_version=1, seed=SEED,
        coordinates=dict(edits="0-based half-open", assembly_tsv="1-based inclusive", donor_tsv="0-based half-open", gff="1-based inclusive"),
        snp=dict(position=6001, reference=reference[6000], observed=snp, donor_position=1001),
        insertion=dict(reference_junction=9000, query_start=9001, query_end=9120, length=120,
                       bases=insertion, left_boundary_unambiguous=insertion[-1] != reference[8999],
                       right_boundary_unambiguous=insertion[0] != reference[9000], review_bed=[6000, 12120]),
        donor_exact=dict(target_interval=[2000, 4000], gff_interval=[2001, 4000]),
        circle=dict(length=10000, crossing_feature=[9500, 10200], first_sample="circle_first"),
        jobs=dict(comparisons=3, assembly_alignments=3, combined_bams=1, donor_targets=7, bundles=3),
        produced_groups=["compare", "reference_donor", "observed_donor"], no_analysis_groups=["read_only"])
    (out / "expected.json").write_text(json.dumps(expected, indent=2) + "\n")
    return expected


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    make_fixtures(parser.parse_args().out)
