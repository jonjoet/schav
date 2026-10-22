"""Shared streaming input readers; these never resolve or discover source paths."""

import gzip
import math
import re
import zlib
from contextlib import contextmanager

DNA = frozenset("ACGTRYSWKMBDHVNacgtryswkmbdhvn")
CIRCULAR_HEADER_RE = re.compile(
    r"(?:^|[\s\[\](),;])(?:circular\s*=\s*true|topology\s*=\s*circular)"
    r"(?=$|[\s\[\](),;])", re.IGNORECASE,
)


@contextmanager
def open_text(path, compressed=False):
    opener = gzip.open if compressed else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as handle:
        yield handle


def fasta_parts(path, compressed=False):
    """Yield (header, None) or (None, bases), with bounded streaming memory."""
    header, has_bases, seen = None, False, set()
    with open_text(path, compressed) as handle:
        for line_no, raw in enumerate(handle, 1):
            line = raw.rstrip("\r\n")
            if line.startswith(">"):
                if header is not None:
                    if not has_bases:
                        raise ValueError(f"{path}:{line_no}: empty FASTA sequence {header!r}")
                header = line[1:]
                if not header.strip():
                    raise ValueError(f"{path}:{line_no}: empty FASTA header")
                seqid = header.split()[0]
                if seqid in seen:
                    raise ValueError(f"{path}:{line_no}: duplicate FASTA ID {seqid!r}")
                seen.add(seqid)
                has_bases = False
                yield header, None
            elif line.strip():
                if header is None:
                    raise ValueError(f"{path}:{line_no}: sequence before FASTA header")
                bases = "".join(line.split())
                if set(bases) - DNA:
                    raise ValueError(f"{path}:{line_no}: non-DNA-IUPAC bases")
                has_bases = True
                yield None, bases
    if header is None or not has_bases:
        raise ValueError(f"{path}: empty FASTA or sequence")


def fasta_records(path, compressed=False):
    """Materialize one donor molecule at a time for deterministic wrapping."""
    header, chunks = None, []
    for new_header, bases in fasta_parts(path, compressed):
        if new_header is not None:
            if header is not None:
                yield header, "".join(chunks)
            header, chunks = new_header, []
        else:
            chunks.append(bases)
    yield header, "".join(chunks)


def inspect_fasta(path, topology, compressed=False, donor=False):
    contigs, warnings = [], []
    for header, bases in fasta_parts(path, compressed):
        if header is not None:
            seqid = header.split()[0]
            contigs.append(dict(seqid=seqid, length=0, topology=topology))
            if donor and CIRCULAR_HEADER_RE.search(header):
                warnings.append(f"{path}: donor {seqid}: circular header metadata ignored; placed linearly")
        else:
            contigs[-1]["length"] += len(bases)
    return contigs, warnings


def gff_features(path, contigs, allow_unmatched=False, compressed=False):
    lengths = {c["seqid"]: c for c in contigs}
    warnings = []
    with open_text(path, compressed) as handle:
        for line_no, raw in enumerate(handle, 1):
            line = raw.rstrip("\r\n")
            if line == "##FASTA":
                break
            if not line or line.startswith("#"):
                continue
            fields = line.split("\t")
            if len(fields) != 9 or not fields[0] or not fields[2]:
                raise ValueError(f"{path}:{line_no}: GFF3 requires nine fields, seqid and type")
            try:
                start, end = int(fields[3]), int(fields[4])
                if start < 1 or end < start:
                    raise ValueError()
                if fields[5] != "." and not math.isfinite(float(fields[5])):
                    raise ValueError()
            except ValueError as exc:
                raise ValueError(f"{path}:{line_no}: invalid GFF3 coordinates/score") from exc
            if fields[6] not in ("+", "-", ".", "?") or fields[7] not in ("0", "1", "2", "."):
                raise ValueError(f"{path}:{line_no}: invalid GFF3 strand/phase")
            attrs = {}
            if fields[8] != ".":
                for item in fields[8].rstrip(";").split(";"):
                    if "=" not in item or not item.split("=", 1)[0]:
                        raise ValueError(f"{path}:{line_no}: malformed GFF3 attributes")
                    key, value = item.split("=", 1)
                    attrs[key] = value
            contig = lengths.get(fields[0])
            feature = attrs.get("ID", f"line {line_no}/{fields[2]}")
            if contig is None:
                message = f"{path}:{line_no}: unmatched GFF3 seqid {fields[0]!r}, feature {feature}"
                if not allow_unmatched:
                    raise ValueError(message)
                warnings.append(message + "; preserved, bounds unknown")
            else:
                length = contig["length"]
                valid = (start <= length and end - start + 1 <= length
                         if contig["topology"] == "circular" else end <= length)
                if not valid:
                    raise ValueError(f"{path}:{line_no}: feature {feature} outside {contig['topology']} bounds for {fields[0]} (length {length})")
            yield line_no, fields, warnings
            warnings = []


def first_fastq_record(path, compressed=False):
    """Stop at four lines; do not read/validate a gzip trailer or later records."""
    lines = []
    with open(path, "rb") as raw:
        if compressed:
            decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
            prefix = raw.read(2)
            if prefix != b"\x1f\x8b":
                raise ValueError(f"{path}: invalid gzip header")
            decoder.decompress(prefix)
            line = bytearray()
            while len(lines) < 4:
                byte = raw.read(1)
                if not byte:
                    if line:
                        lines.append(bytes(line))
                    break
                # Bytewise input prevents a small first record from validating
                # the trailer or a corrupt second gzip member by read-ahead.
                for char in decoder.decompress(byte):
                    if char == 10:
                        lines.append(bytes(line).rstrip(b"\r"))
                        line.clear()
                        if len(lines) == 4:
                            break
                    else:
                        line.append(char)
        else:
            lines = [raw.readline().rstrip(b"\r\n") for _ in range(4)]
    if (len(lines) != 4 or not lines[0].startswith(b"@") or len(lines[0]) < 2
            or not lines[2].startswith(b"+") or not lines[1]
            or len(lines[1]) != len(lines[3])):
        raise ValueError(f"{path}: malformed first FASTQ record")
