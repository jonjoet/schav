"""Query-only difference review; selection/coalescing/cap semantics from gcev (MIT)."""
import csv
import json
from collections import Counter
from pathlib import Path

from sequence_end_context import SequenceEndContext


def event_query_interval0(event):
    try:
        start, end = int(event["start"]), int(event["end"])
    except (KeyError, TypeError, ValueError):
        return None
    return event.get("chrom"), min(start, end) - 1, max(start, end)


def collect_regions(events, flank, min_struct_size):
    regions = []
    for event in events:
        size = int(event.get("size") or 0)
        interval = event_query_interval0(event)
        if size >= min_struct_size and interval is not None:
            chrom, start, end = interval
            regions.append([chrom, max(0, start - flank), end + flank,
                            "difference_" + event.get("vtype", ""), size])
    return regions


def coalesce(regions, coalesce_dist):
    merged = []
    for chrom, start, end, name, score in sorted(regions, key=lambda r: (r[0], r[1], r[2])):
        if merged and merged[-1][0] == chrom and start <= merged[-1][2] + coalesce_dist:
            previous = merged[-1]
            previous[2] = max(previous[2], end)
            if name not in previous[3].split("+"):
                previous[3] += "+" + name
            previous[4] = max(previous[4], score)
        else:
            merged.append([chrom, start, end, name, score])
    return merged


def cap_regions(regions, cap):
    if len(regions) <= cap:
        return regions, 0
    kept = sorted(regions, key=lambda r: (-r[4], r[0], r[1], r[2], r[3]))[:cap]
    return sorted(kept, key=lambda r: (r[0], r[1], r[2])), len(regions) - cap


def summarize(events, meta, options, bed_path, summary_path, provenance=None):
    parameters = {key: options[key] for key in ("region_flank", "region_min_struct_size", "region_coalesce_dist", "region_cap")}
    candidates = collect_regions(events, options["region_flank"], options["region_min_struct_size"])
    merged = coalesce(candidates, options["region_coalesce_dist"])
    kept, overflow = cap_regions(merged, options["region_cap"])
    Path(bed_path).write_text("".join("\t".join(map(str, r[:4])) + "\n" for r in kept))
    summary = dict(schema_version=1, group=meta["group"], sample=meta["sample"],
        coordinate_assembly=json.dumps(meta["query_key"], separators=(",", ":")), frame="query",
        n_difference_events=len(events), events_by_vtype=dict(Counter(e["vtype"] for e in events)),
        events_by_vclass=dict(Counter(e["vclass"] for e in events)), candidate_regions=len(candidates),
        regions_coalesced=len(merged), regions_merged=len(candidates) - len(merged),
        total_regions=len(kept), regions_overflow=overflow, regions_capped=overflow > 0,
        cap=options["region_cap"], selection_parameters=parameters)
    if provenance:
        summary.update(provenance)
    Path(summary_path).write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def review_products(tsv, meta, contigs, options, outdir):
    with open(tsv, newline="") as handle:
        events = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
    if any(e["frame"] != "query" for e in events):
        raise ValueError("review products require query-frame differences")
    outdir = Path(outdir)
    summarize(events, meta, options, outdir / "query.review_regions.bed", outdir / "query.review_summary.json")
    if not options["sequence_end_filter"]:
        return
    classifier = SequenceEndContext({c["seqid"]: c["length"] for c in contigs},
        {c["seqid"]: c["topology"] for c in contigs}, options["sequence_end_window"])
    eligible = [e for e in events if classifier.annotate_review(e)["END_CONTEXT"] == "internal"]
    summarize(eligible, meta, options, outdir / "query.filtered.review_regions.bed",
        outdir / "query.filtered.review_summary.json", dict(source_events=len(events),
        excluded_end_events=len(events) - len(eligible), sequence_end_policy=dict(
            policy="whole_interval_single_end", sequence_end_window=options["sequence_end_window"],
            topology=classifier.topologies, origin_frame="original")))
