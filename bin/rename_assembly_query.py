#!/usr/bin/env python3
"""Namespace only the temporary mapper FASTA; retain a reversible source map."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from input_formats import fasta_parts

MANIFEST_FIELDS = ["sample", "read_group", "source_contig", "mapping_qname", "source_assembly", "mapper_preset", "record_filter"]


def rename_query(source, meta, out_fasta, out_map):
    with open(out_fasta, "w") as fasta, open(out_map, "w", newline="") as table:
        writer = csv.DictWriter(table, MANIFEST_FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for header, bases in fasta_parts(source):
            if header is not None:
                seqid = header.split()[0]
                # A fixed-size namespace also supports long otherwise-valid FASTA IDs.
                qname = "q_" + hashlib.sha256(json.dumps([meta["sample"], seqid]).encode()).hexdigest()
                fasta.write(">" + qname + "\n")
                writer.writerow(dict(sample=meta["sample"], read_group="rg_" + meta["sample"],
                    source_contig=seqid, mapping_qname=qname,
                    source_assembly=json.dumps(meta["query_key"], separators=(",", ":")),
                    mapper_preset="asm5", record_filter="none; retain secondary and supplementary"))
            else:
                fasta.write(bases + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--meta", required=True)
    args = parser.parse_args()
    rename_query("input/sequence.fasta", json.loads(Path(args.meta).read_text()), "mapping.fasta", "assembly.manifest.tsv")
