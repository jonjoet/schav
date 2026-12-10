#!/usr/bin/env python3
"""Package explicit, complete read products; never discover published results."""
import argparse
import json
from pathlib import Path
import platform

from group_products import link_payload
from read_composition import FRACTIONS

COVERAGE_POLICY = dict(exclude_flags=1796, min_mapping_quality=0, min_base_quality=None,
                       overlap="mosdepth_native_proper_pairs", supplementary=True, fast_mode=False, fragment_mode=False)
COMPOSITION_POLICY = dict(exclude_flags=1796, min_mapping_quality=1, min_base_quality=1,
                          baq=False, max_depth=0, anomalous_pairs=True, reverse_del=True,
                          overlap="htslib_1.22.1_native_proper_pairs", denominator="A+C+G+T",
                          undefined_fraction="empty", positions="every_original_position")


def package(job, selected, bigwigs, counts, out, image):
    out = Path(out)
    out.mkdir()
    selection = json.loads((Path(selected) / "selection.json").read_text())
    files = {}

    def copy(source, name):
        source = Path(source)
        if not source.is_file() or source.stat().st_size == 0:
            raise ValueError(f"missing/empty required read product: {name}")
        link_payload(source, out / name)
        files[name] = dict(size=(out / name).stat().st_size)

    frames = job["frames"]
    for frame, paths in frames.items():
        copy(paths["bam"], frame + ".bam")
        copy(paths["bai"], frame + ".bam.bai")
        if frame == "rotated":
            copy(paths["fasta"], "rotated.fasta")
            copy(paths["fai"], "rotated.fasta.fai")
    copy(frames["original"]["frame_map"], "frames.tsv")
    consumers = job["enabled_consumers"]
    if "read_coverage" in consumers:
        copy(Path(bigwigs) / "coverage.bw", "coverage.bw")
    if "read_composition" in consumers:
        for name in ("composition.counts.tsv.gz", "composition.counts.tsv.gz.tbi"):
            copy(Path(counts) / name, name)
        for metric in ("depth", *FRACTIONS):
            if selection["metrics"][metric]["status"] == "available":
                name = f"composition.{metric}.bw"
                copy(Path(bigwigs) / name, name)
    provenance = [json.loads(Path(path).read_text()) for path in job["provenance"]]
    for directory in (bigwigs, counts):
        provenance.append(json.loads((Path(directory) / "provenance.json").read_text()))
    provenance.append(json.loads((Path(selected) / "provenance.json").read_text()))
    provenance.append(dict(stage="READ_PRODUCTS", commands=[["python3", "read_products.py", "--job", "job.json", "--selected", "selected",
                           "--bigwigs", "bigwigs", "--counts", "indexed", "--out", "products", "--image", image]],
                           tools=[dict(name="python", version=platform.python_version(), image=image)]))
    identity = {key: value for key, value in job["meta"].items() if key != "origin_frame"}
    identity["coordinate_assembly"] = json.dumps(identity["assembly_key"], separators=(",", ":"))
    report = dict(schema_version=1, kind="read_evidence", identity=identity, enabled_consumers=consumers,
                  source="full_mapper_bam", frames=list(frames), frame_map="frames.tsv",
                  ownership="original [L//4,(3*L)//4); rotated complement; no frame summing",
                  circular_limit="one selected row per coordinate, not one contribution per molecule; BAMs retain native frame coordinates",
                  coverage_policy=COVERAGE_POLICY, composition_policy=COMPOSITION_POLICY,
                  availability={consumer: dict(status="available" if consumer in consumers else "disabled",
                                               reason="" if consumer in consumers else "disabled_switch")
                                for consumer in ("read_coverage", "read_composition")},
                  metrics=selection["metrics"], files=files, provenance=provenance)
    with (out / "read_evidence.json").open("x") as handle:
        handle.write(json.dumps(report, indent=2, allow_nan=False) + "\n")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("job", "selected", "bigwigs", "counts", "out", "image"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    package(json.loads(Path(args.job).read_text()), args.selected, args.bigwigs, args.counts, args.out, args.image)
