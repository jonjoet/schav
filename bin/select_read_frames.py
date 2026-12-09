#!/usr/bin/env python3
"""Select complete owning-frame rows/intervals with bounded task-local spools."""
import argparse
from contextlib import ExitStack
import csv
import gzip
import json
from pathlib import Path
import shutil

from read_composition import BedGraph, COLUMNS, FRACTIONS, Reference, count_fields
from read_frames import frame_row


def coverage_rows(path, contigs):
    """Zero-fill entirely absent contigs in FAI order, never alphabetically."""
    with gzip.open(path, "rt") as handle:
        line = next(handle, None)
        for name, length, *_ in contigs:
            name = name.decode()
            position = 0
            if line is None or line.split("\t", 1)[0] != name:
                yield name, 0, length, "0"
                continue
            while line is not None and line.split("\t", 1)[0] == name:
                fields = line.rstrip("\n").split("\t")
                if len(fields) != 4:
                    raise ValueError(f"{name}: coverage requires four columns")
                start, end, value = int(fields[1]), int(fields[2]), int(fields[3])
                if start != position or not start < end <= length or value < 0:
                    raise ValueError(f"{name}:{start}: incomplete/invalid frame coverage")
                yield name, start, end, str(value)
                position = end
                line = next(handle, None)
            if position != length:
                raise ValueError(f"{name}: truncated frame coverage")
        if line is not None:
            raise ValueError("coverage contigs differ from FAI order")


def spools(stack, directory, kind):
    directory.mkdir(exist_ok=True)
    handles = [stack.enter_context((directory / f"{kind}.{segment}.tsv").open("w+"))
               for segment in ("low", "middle", "high")]
    return handles


def select_counts(frames, reference, maps, out):
    with ExitStack() as stack:
        sources = {frame: stack.enter_context(gzip.open(paths["counts"], "rt")) for frame, paths in frames.items()}
        for source in sources.values():
            if source.readline().rstrip("\n") != "#" + "\t".join(COLUMNS):
                raise ValueError("frame counts header differs from contract")
        table = stack.enter_context((out / "composition.counts.tsv").open("w"))
        table.write("#" + "\t".join(COLUMNS) + "\n")
        graphs = {metric: BedGraph(stack.enter_context((out / f"composition.{metric}.bedgraph").open("w")))
                  for metric in ["depth", *FRACTIONS]}
        defined = {metric: 0 for metric in graphs}
        for index, ((name, length, *_), (_name, _length, shift, start, end)) in enumerate(zip(reference.contigs, maps)):
            name = name.decode()
            with ExitStack() as segments:
                handles = spools(segments, out / "spools", "counts")
                for frame, source in sources.items():
                    for position in range(length):
                        fields = source.readline().rstrip("\n").split("\t")
                        if len(fields) != len(COLUMNS) or fields[:2] != [name, str(position + 1)] or fields[3] != frame:
                            raise ValueError(f"{name}:{position + 1}: incomplete/invalid {frame} counts")
                        original = position if frame == "original" else (position + shift) % length
                        owned = start <= original < end
                        if owned != (frame == "original"):
                            continue
                        if fields[2] != reference.base(index, original + 1).decode():
                            raise ValueError(f"{name}:{original + 1}: selected REF differs from original FASTA")
                        counts = list(map(int, fields[6:20]))
                        depth = int(fields[4])
                        if any(count < 0 for count in counts) or sum(counts) != depth or sum(counts[:8]) != int(fields[5]):
                            raise ValueError(f"{name}:{original + 1}: inconsistent selected counts")
                        selected = count_fields(name, original + 1, fields[2], frame, depth, counts)
                        segment = 1 if owned else (0 if original < start else 2)
                        handles[segment].write("\t".join(selected) + "\n")
                expected = 1
                for handle in handles:
                    handle.seek(0)
                    for line in handle:
                        fields = line.rstrip("\n").split("\t")
                        if int(fields[1]) != expected:
                            raise ValueError(f"{name}:{expected}: duplicate/missing selected position")
                        table.write(line)
                        values = [fields[5], *fields[20:]]
                        for metric, value in zip(graphs, values):
                            graphs[metric].add(name, expected, value or None)
                            defined[metric] += bool(value)
                        expected += 1
                if expected != length + 1:
                    raise ValueError(f"{name}: incomplete selected counts")
            for graph in graphs.values():
                graph.flush()
        if any(source.read(1) for source in sources.values()):
            raise ValueError("extra frame count positions")
        return {metric: dict(status="available" if count else "unavailable",
                             reason="" if count else "no_defined_positions", defined_positions=count)
                for metric, count in defined.items()}


def select_coverage(frames, reference, maps, out):
    sources = {frame: iter(coverage_rows(paths["coverage"], reference.contigs)) for frame, paths in frames.items()}
    with (out / "coverage.bedgraph").open("w") as destination:
        for (name, length, *_), (_name, _length, shift, start, end) in zip(reference.contigs, maps):
            name = name.decode()
            with ExitStack() as stack:
                handles = spools(stack, out / "spools", "coverage")
                for frame, source in sources.items():
                    frame_position = 0
                    while frame_position < length:
                        chrom, left, right, value = next(source)
                        if chrom != name or left != frame_position:
                            raise ValueError(f"{name}: invalid frame coverage order")
                        frame_position = right
                        # Constant-size boundary splitting, not a genomic in-memory sort.
                        cuts = {left, right}
                        if frame == "original":
                            cuts.update(bound for bound in (start, end) if left < bound < right)
                        else:
                            cuts.update(bound for bound in (length - shift, (start - shift) % length,
                                                           (end - shift) % length) if left < bound < right)
                        ordered = sorted(cuts)
                        for lo, hi in zip(ordered, ordered[1:]):
                            original = lo if frame == "original" else (lo + shift) % length
                            owned = start <= original < end
                            if owned == (frame == "original"):
                                segment = 1 if owned else (0 if original < start else 2)
                                handles[segment].write(f"{original}\t{original + hi - lo}\t{value}\n")
                position, pending = 0, None
                for handle in handles:
                    handle.seek(0)
                    for line in handle:
                        left, right, value = line.rstrip("\n").split("\t")
                        left, right = int(left), int(right)
                        if left != position or not left < right <= length:
                            raise ValueError(f"{name}:{position}: duplicate/missing selected coverage")
                        if pending and pending[1] == left and pending[2] == value:
                            pending[1] = right
                        else:
                            if pending:
                                destination.write(f"{name}\t{pending[0]}\t{pending[1]}\t{pending[2]}\n")
                            pending = [left, right, value]
                        position = right
                if position != length:
                    raise ValueError(f"{name}: incomplete selected coverage")
                if pending:
                    destination.write(f"{name}\t{pending[0]}\t{pending[1]}\t{pending[2]}\n")
        for source in sources.values():
            if next(source, None) is not None:
                raise ValueError("extra frame coverage contigs")


def select(job, out):
    out = Path(out)
    out.mkdir()
    frames = job["frames"]
    reference = Reference(Path(frames["original"]["fasta"]), Path(frames["original"]["fai"]))
    try:
        with open(frames["original"]["frame_map"]) as handle:
            rows = list(csv.reader(handle, delimiter="\t"))
        if rows[0] != ["contig", "length", "shift", "original_start", "original_end"]:
            raise ValueError("invalid frame map columns")
        maps = [(row[0], *map(int, row[1:])) for row in rows[1:]]
        expected = [frame_row(c) for c in job["meta"]["contigs"]]
        if maps != expected or [(r[0], r[1]) for r in maps] != [(r[0].decode(), r[1]) for r in reference.contigs]:
            raise ValueError("frame map differs from original FAI/metadata")
        circular = any(c["topology"] == "circular" for c in job["meta"]["contigs"])
        if set(frames) != ({"original", "rotated"} if circular else {"original"}):
            raise ValueError("missing/extra read frames")
        metrics = {}
        if "read_composition" in job["enabled_consumers"]:
            metrics = select_counts(frames, reference, maps, out)
        if "read_coverage" in job["enabled_consumers"]:
            select_coverage(frames, reference, maps, out)
        (out / "selection.json").write_text(json.dumps(dict(metrics=metrics), indent=2) + "\n")
        shutil.copyfile(frames["original"]["fai"], out / "sequence.fasta.fai")
        if (out / "spools").exists():
            shutil.rmtree(out / "spools")
    finally:
        reference.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    select(json.loads(Path(args.job).read_text()), args.out)
