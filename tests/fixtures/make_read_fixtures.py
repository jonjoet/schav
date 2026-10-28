#!/usr/bin/env python3
"""Small M2 fixtures with independent count truth; mapper fixtures run only in phase 4."""
import argparse
import csv
import json
from pathlib import Path
import random

LENGTHS = (1, 2, 3, 10, 11, 4096)

# Native expectations established BEFORE execution from versioned upstream source:
# mosdepth v0.3.14 mosdepth.nim coverage(), proper_pair guard and inc_coverage():
# https://github.com/brentp/mosdepth/blob/v0.3.14/mosdepth.nim
# overlap subtraction requires proper_pair and excludes supplementary records.
# htslib 1.22.1 sam.c overlap_push()/tweak_overlap_quality():
# https://github.com/samtools/htslib/blob/1.22.1/sam.c
# proper_pair is required; unequal overlapping bases keep 0.8*the higher BQ,
# setting the other BQ to zero. The pinned samtools image reports HTSlib 1.22.1.
# Thus flags 99/147 yield overlap coverage=1/D=1; flags 97/145 (proper bit clear)
# yield overlap coverage=2/D=2. Q30-A/Q10-C proper overlap keeps A at Q24, C=0.
NATIVE_SOURCE = dict(mosdepth="v0.3.14:coverage/proper_pair", htslib="1.22.1:overlap_push/tweak_overlap_quality",
                     proper_flags=[99, 147], anomalous_flags=[97, 145])


def make_native_fixture(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    contigs = [("z_exact", "A" * 100), ("flags", "A" * 100), ("proper", "A" * 300),
               ("disagree", "A" * 300), ("anomalous", "A" * 300), ("ambiguous", "N" * 5), ("a_uncovered", "A" * 11)]
    with (out / "reference.fasta").open("w") as handle:
        for name, sequence in contigs:
            handle.write(f">{name}\n{sequence}\n")
    records = []

    def record(name, flag, chrom, pos, sequence, quality=30, mapq=60, mate="*", mate_pos=0, tlen=0):
        records.append([name, flag, chrom, pos, mapq, f"{len(sequence)}M" if chrom != "*" else "*", mate, mate_pos, tlen,
                        sequence, chr(33 + quality) * len(sequence)])

    for name, flag, base, quality, mapq in (("A_f", 0, "A", 30, 60), ("A_r", 16, "A", 30, 60),
            ("C_f", 0, "C", 30, 60), ("G_r", 16, "G", 30, 60), ("mq0", 0, "T", 30, 0), ("bq0", 0, "T", 0, 60)):
        record(name, flag, "z_exact", 10, base, quality, mapq)
    record("quality_one", 0, "z_exact", 20, "A", 1, 1)
    for position, flag in ((10, 256), (20, 512), (30, 1024), (40, 2048)):
        record(f"baseline_{position}", 0, "flags", position, "A")
        record(f"flag_{flag}", flag, "flags", position, "T")
    record("unmapped", 4, "*", 0, "T")
    for chrom, flags, reverse_base, reverse_bq in (("proper", (99, 147), "A", 30),
            ("disagree", (99, 147), "C", 10), ("anomalous", (97, 145), "A", 30)):
        record(chrom, flags[0], chrom, 101, "A" * 100, mate="=", mate_pos=151, tlen=150)
        record(chrom, flags[1], chrom, 151, reverse_base * 100, reverse_bq, mate="=", mate_pos=101, tlen=-150)
    record("amb_A", 0, "ambiguous", 2, "A")
    record("amb_C", 0, "ambiguous", 2, "C")
    with (out / "reads.sam").open("w") as handle:
        handle.write("@HD\tVN:1.6\tSO:unsorted\n")
        for name, sequence in contigs:
            handle.write(f"@SQ\tSN:{name}\tLN:{len(sequence)}\n")
        for row in records:
            handle.write("\t".join(map(str, row)) + "\n")
    expected = dict(source=NATIVE_SOURCE, records=len(records),
        exact=dict(coverage=6, acgt_depth=4, counts=[1, 1, 1, 0, 0, 1, 0, 0], fractions=["0.5", "0.25", "0.25", "0", "0.5", "0.5"]),
        overlap=dict(proper=dict(coverage=1, acgt_depth=1), disagree=dict(coverage=1, acgt_depth=1), anomalous=dict(coverage=2, acgt_depth=2)))
    (out / "expected.json").write_text(json.dumps(expected, indent=2) + "\n")
    return expected


def make_mapper_fixture(out):
    """Prepare check 6; do not map or evaluate before the single phase 4 capstone."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261028)
    circles = [("circle4096", "".join(rng.choice("ACGT") for _ in range(4096))),
               ("circle4099", "".join(rng.choice("ACGT") for _ in range(4099)))]
    linear = "".join(rng.choice("ACGT") for _ in range(6000))
    with (out / "circles.fasta").open("w") as handle:
        for name, sequence in circles:
            handle.write(f">{name}\n{sequence}\n")
    (out / "linear.fasta").write_text(">linear6000\n" + linear + "\n")
    recipes = []
    reads = {key: [] for key in ("ont_simple", "ont_long", "illumina_single", "R1", "R2")}

    def circular(sequence, start, length):
        return "".join(sequence[(start + offset) % len(sequence)] for offset in range(length))

    def add(kind, name, sequence):
        reads[kind].append(f"@{name}\n{sequence}\n+\n{'I' * len(sequence)}\n")

    for name, sequence in circles + [("linear6000", linear)]:
        length = len(sequence)
        for boundary in (length // 4, (3 * length) // 4):
            start = boundary - 400
            original = circular(sequence, start, 800)
            changed = list(original)
            for offset in (399, 400):
                changed[offset] = next(base for base in "ACGT" if base != original[offset])
            for copy in range(3):
                bases = original if copy < 2 else "".join(changed)
                add("ont_simple", f"{name}_boundary{boundary}_copy{copy}", bases)
            for site in (boundary - 1, boundary):
                recipes.append(dict(contig=name, position=site + 1, input="ont_simple", expected_depth=3, ref_fraction="2/3", start=start))
        for start in ((length - 400,) if name != "linear6000" else ()):
            add("ont_simple", name + "_origin", circular(sequence, start, 800))
        # Exact single and a 150-base proper pair with a 50-base overlap, separated from ONT count truth.
        add("illumina_single", name + "_single", sequence[1500:1650])
        add("R1", name + "_pair", sequence[2000:2150])
        reverse = sequence[2100:2250].translate(str.maketrans("ACGT", "TGCA"))[::-1]
        add("R2", name + "_pair", reverse)
    for length in (3500, 4096, 5000, 9000):
        add("ont_long", f"long_{length}", circular(circles[0][1], 3500, length))
    for kind, records in reads.items():
        (out / (kind + ".fastq")).write_text("".join(records))
    (out / "mapper_expectations.json").write_text(json.dumps(dict(seed=20261028, sites=recipes,
        long_lengths=[3500, 4096, 5000, 9000], long_start=3500, evaluation="phase4_capstone_retained_frame_tables_only"), indent=2) + "\n")


def make_capstone_fixture(out):
    """One combined M2 acceptance family, generated only for the authorized capstone."""
    from make_fixtures import make_fixtures
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    make_mapper_fixture(out / "mapper")
    m1 = make_fixtures(out / "m1")
    (out / "circles.gff3").write_text("##gff-version 3\n" + "".join(
        f"{name}\tfixture\tgene\t101\t200\t.\t+\t.\tID={name}_gene\n" for name in ("circle4096", "circle4099")))
    (out / "linear.gff3").write_text("##gff-version 3\nlinear6000\tfixture\tgene\t101\t200\t.\t+\t.\tID=linear_gene\n")

    def table(name, header, rows):
        with (out / name).open("w", newline="") as handle:
            writer = csv.writer(handle, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)

    groups = [
        ["shared_circle", "mapper/circles.fasta", "circles.gff3", "circular", "", ""],
        ["reference_only", "mapper/circles.fasta", "circles.gff3", "circular", "", ""],
        ["own_only", "", "", "", "", ""],
        ["coexist", "m1/reference.fasta", "m1/reference.gff3", "linear", "m1/donors.fasta", "m1/donors.gff3"],
    ]
    assignments = [
        ["circle_sample", "shared_circle", "mapper/circles.fasta", "circles.gff3", "circular"],
        ["shared_reads", "shared_circle", "", "", ""],
        ["reads_only", "reference_only", "", "", ""],
        ["own_linear", "own_only", "mapper/linear.fasta", "linear.gff3", "linear"],
        ["own_circle", "own_only", "mapper/circles.fasta", "circles.gff3", "circular"],
        ["A", "coexist", "m1/A.fasta", "m1/query.gff3", "linear"],
    ]
    reads = []
    for sample, inputs in (("circle_sample", ["ont_simple", "ont_long", "paired"]), ("shared_reads", ["illumina_single"]),
                           ("reads_only", ["ont_simple"]), ("own_linear", ["ont_simple", "illumina_single", "paired"]),
                           ("own_circle", ["illumina_single"])):
        for name in inputs:
            technology = "ont" if name.startswith("ont_") else "illumina"
            reads.append([sample, name, technology, "mapper/" + ("R1" if name == "paired" else name) + ".fastq",
                          "mapper/R2.fastq" if name == "paired" else ""])
    table("groups.tsv", ["group", "reference_fasta", "reference_gff", "reference_topology", "donor_fasta", "donor_gff"], groups)
    table("assignments.tsv", ["sample", "group", "assembly_fasta", "assembly_gff", "topology"], assignments)
    table("reads.tsv", ["sample", "read_input", "technology", "file", "mate_file"], reads)
    (out / "run.yaml").write_text("groups: groups.tsv\nassignments: assignments.tsv\nreads: reads.tsv\nsave_intermediates: true\n")
    expected = dict(schema_version=1, produced_groups=[row[0] for row in groups], mapper=json.loads((out / "mapper/mapper_expectations.json").read_text()),
                    m1=m1, frame_jobs=21, logical_jobs=12, target_preparations=5, rotated_indexes=4,
                    sample_order={group[0]: [row[0] for row in assignments if row[1] == group[0]] for group in groups})
    (out / "expected.json").write_text(json.dumps(expected, indent=2) + "\n")
    return expected


def make_frame_fixture(out, circular=True):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    # Deliberately nonalphabetical FAI order; frame selection must preserve it.
    records = [(f"z{length}", ("AcgTn" * (length // 5 + 1))[:length]) for length in LENGTHS]
    records += [("a_last", "AACCGGTTNAC")]
    with (out / "original.fasta").open("w") as handle:
        for name, sequence in records:
            handle.write(f">{name} original description\n{sequence}\n")
    contigs = [dict(seqid=name, length=len(sequence), topology="circular" if circular else "linear")
               for name, sequence in records]
    (out / "contigs.json").write_text(json.dumps(contigs, indent=2) + "\n")
    return records, contigs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--kind", choices=("frames", "native", "mapper", "capstone"), default="frames")
    args = parser.parse_args()
    {"frames": make_frame_fixture, "native": make_native_fixture, "mapper": make_mapper_fixture, "capstone": make_capstone_fixture}[args.kind](args.out)
