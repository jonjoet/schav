#!/usr/bin/env python3
"""Convert one NucDiff pair directly to both coordinate inventories and query review."""
import argparse
import json
import shutil
from pathlib import Path

from normalize_nucdiff import parse_gff, write_tsv
from review_regions import review_products
from split_vcf import split_vcf
from variants_to_vcf import write_vcf


def build_products(job, raw, reference, reference_fai, query, query_fai, outdir):
    meta, options = job["meta"], job["options"]
    filter_ends = options["sequence_end_filter"]
    window = options["sequence_end_window"] if filter_ends else None
    raw, outdir = Path(raw), Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for frame, source_frame, fasta, fai, contigs in (
        ("query", "query", query, query_fai, job["query_contigs"]),
        ("reference", "ref", reference, reference_fai, job["reference_contigs"])):
        counters, rows = {}, []
        for kind in ("snps", "struct"):
            rows += parse_gff(raw / f"results/alignment_{source_frame}_{kind}.gff",
                meta["sample"], meta["group"], counters, kind, frame)
        tsv = outdir / f"{frame}.differences.tsv"
        write_tsv(tsv, rows)
        full = outdir / f"{frame}.full.vcf"
        write_vcf(tsv, fasta, fai, full, frame, meta["sample"], options["vcf_sv_threshold"],
                  {c["seqid"]: c["topology"] for c in contigs}, window=window)
        structural = outdir / f"{frame}.structural.vcf"
        if filter_ends:
            split_vcf(full, structural, outdir / f"{frame}.filtered.full.vcf",
                      outdir / f"{frame}.filtered.structural.vcf")
        else:
            split_vcf(full, structural)
        shutil.copyfile(raw / f"results/alignment_{source_frame}_blocks.gff", outdir / f"{frame}.blocks.gff3")
    shutil.copyfile(raw / "alignment.delta", outdir / "alignment.delta")
    if options["review_regions"]:
        review_products(outdir / "query.differences.tsv", meta, job["query_contigs"], options, outdir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", required=True)
    args = parser.parse_args()
    build_products(json.loads(Path(args.job).read_text()), "raw", "reference/sequence.fasta",
        "reference/sequence.fasta.fai", "query/sequence.fasta", "query/sequence.fasta.fai", "products")
