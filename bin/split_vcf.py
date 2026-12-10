"""Retain structural/indel and filtered VCF companions, including empty headers.

Predicate and END_CONTEXT guards adapted from cc_gcev ff07be6 (MIT).
"""
import re
from contextlib import ExitStack

LITERAL_ALLELE = re.compile(r"^[A-Za-z]+$")


def parse_info(field):
    return dict(item.split("=", 1) if "=" in item else (item, "true")
                for item in field.split(";") if item and item != ".")


def is_literal_substitution(ref, alt, info):
    return (info.get("VTYPE", "").upper() in {"SNP", "SUB"} and len(ref) == len(alt)
            and bool(LITERAL_ALLELE.fullmatch(ref)) and bool(LITERAL_ALLELE.fullmatch(alt)))


def split_vcf(source, structural, filtered_full=None, filtered_structural=None):
    if (filtered_full is None) != (filtered_structural is None):
        raise ValueError("filtered_full and filtered_structural must be supplied together")
    counts = dict(full=0, structural=0, filtered_full=0, filtered_structural=0)
    saw_header = False
    with ExitStack() as stack:
        source_handle = stack.enter_context(open(source))
        outputs = {"structural": stack.enter_context(open(structural, "w"))}
        if filtered_full is not None:
            outputs["filtered_full"] = stack.enter_context(open(filtered_full, "w"))
            outputs["filtered_structural"] = stack.enter_context(open(filtered_structural, "w"))
        for number, line in enumerate(source_handle, 1):
            if line.startswith("#"):
                for handle in outputs.values():
                    handle.write(line)
                saw_header |= line.startswith("#CHROM\t")
                continue
            if not line.strip():
                continue
            fields = line.rstrip("\n").split("\t")
            if not saw_header or len(fields) < 8:
                raise ValueError(f"{source}:{number}: malformed VCF/header")
            info = parse_info(fields[7])
            end_context = info.get("END_CONTEXT")
            if filtered_full is not None and end_context not in ("end_proximal", "internal"):
                raise ValueError(f"{source}:{number}: missing/invalid END_CONTEXT")
            structural_record = not is_literal_substitution(fields[3], fields[4], info)
            internal = end_context == "internal"
            counts["full"] += 1
            selected = dict(structural=structural_record, filtered_full=internal,
                            filtered_structural=structural_record and internal)
            for name, handle in outputs.items():
                if selected[name]:
                    handle.write(line)
                    counts[name] += 1
    if not saw_header:
        raise ValueError(f"{source}: missing #CHROM header")
    return counts
