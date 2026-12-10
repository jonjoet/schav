"""Frame-owned end geometry, adapted from cc_gcev ff07be6 (MIT notice retained)."""
import re

INFO_HEADERS = [
    ("END_DISTANCE", "1", "Integer", "Distance of original source interval to nearest represented boundary"),
    ("END_SIDE", "1", "String", "Nearest represented boundary: left, right, or both"),
    ("END_CONTEXT", "1", "String", "end_proximal (wholly within one linear end window) or internal"),
    ("TOPOLOGY", "1", "String", "Authoritative coordinate-contig topology: linear or circular"),
]


def nonnegative_integer(value, name):
    if isinstance(value, bool) or not re.fullmatch(r"[0-9]+", str(value)):
        raise ValueError(f"{name} must be a nonnegative integer")
    return int(value)


def read_lengths(path):
    lengths = {}
    with open(path) as handle:
        for number, line in enumerate(handle, 1):
            fields = line.rstrip("\n").split("\t")
            if len(fields) < 2 or not fields[0] or fields[0] in lengths:
                raise ValueError(f"{path}:{number}: invalid/duplicate FAI sequence")
            length = nonnegative_integer(fields[1], "FAI length")
            if not length:
                raise ValueError("FAI length must be positive")
            lengths[fields[0]] = length
    if not lengths:
        raise ValueError(f"{path}: empty FAI")
    return lengths


class SequenceEndContext:
    def __init__(self, lengths, topologies, window=5000):
        if isinstance(window, bool) or not re.fullmatch(r"[0-9]+", str(window)) or int(window) < 1:
            raise ValueError("sequence_end_window must be an integer >= 1")
        self.window = int(window)
        self.lengths = lengths
        if topologies is None or set(topologies) != set(lengths) or any(t not in ("linear", "circular") for t in topologies.values()):
            raise ValueError("explicit topology required for every coordinate contig")
        self.topologies = dict(topologies)

    @classmethod
    def from_fai(cls, fai, topologies, window=5000):
        return cls(read_lengths(fai), topologies, window)

    def classify(self, chrom, start, end):
        start = nonnegative_integer(start, "source start")
        end = nonnegative_integer(end, "source end")
        if chrom not in self.lengths:
            raise ValueError(f"unknown source contig {chrom!r}")
        length = self.lengths[chrom]
        if start < 1 or end < start or end > length:
            raise ValueError(f"invalid source interval {chrom}:{start}-{end} (length {length})")
        left, right = start - 1, length - end
        topology = self.topologies[chrom]
        proximal = end - 1 <= self.window or length - start <= self.window
        return dict(END_DISTANCE=min(left, right),
                    END_SIDE="both" if left == right else "left" if left < right else "right",
                    END_CONTEXT="end_proximal" if topology == "linear" and proximal else "internal",
                    TOPOLOGY=topology)

    def annotate_review(self, row):
        try:
            start = nonnegative_integer(row.get("start"), "source start")
            end = nonnegative_integer(row.get("end"), "source end")
            context = self.classify(row.get("chrom"), min(start, end), max(start, end))
        except ValueError:
            context = dict(END_DISTANCE=None, END_SIDE="unknown", END_CONTEXT="unknown",
                           TOPOLOGY=self.topologies.get(row.get("chrom"), "unknown"))
        return dict(row, **context)
