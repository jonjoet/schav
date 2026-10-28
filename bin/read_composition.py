#!/usr/bin/env python3
"""Stream exact strand counts from native pileup; adapted from quickalign PR17 426a4fd."""
import argparse
import gzip
from pathlib import Path
import re
import zlib

COUNT_COLUMNS = [f"{base}_{strand}" for base in ("A", "C", "G", "T", "N", "DEL", "SKIP") for strand in ("fwd", "rev")]
FRACTIONS = ["A", "C", "G", "T", "ref", "nonref"]
COLUMNS = ["contig", "pos", "ref", "source_frame", "pileup_depth", "acgt_depth"] + COUNT_COLUMNS + [f"{base}_fraction" for base in FRACTIONS]
BASES = b'ACMGRSVTWYHKDBNacmgrsvtwyhkdbn'
OBSERVATIONS = BASES + b'.,*#><'
INVALID_OBSERVATION = re.compile(rb'[^' + re.escape(OBSERVATIONS) + rb']')
EXCEPTION = re.compile(rb'[\^$+\-]')
DIGITS = re.compile(rb'[0-9]+')
INVALID_QUALITY = re.compile(rb'[^!-~]')
INVALID_REFERENCE = re.compile(rb'[^ACMGRSVTWYHKDBN]')
# htslib's insertion writer uses seq_nt16_str, including BAM code 0 ('=').
INSERTION = re.compile(rb'[=ACMGRSVTWYHKDBNacmgrsvtwyhkdbn*#]+')
DELETION = re.compile(rb'[ACMGRSVTWYHKDBNacmgrsvtwyhkdbn]+')


def observation_counts(bases: bytes, qualities: bytes, depth: int, ref: bytes, min_bq: int = 1) -> list[int]:
    """Remove exceptional markup in linear scans, then count fixed byte alphabets.

    The writer permits insertion followed by deletion on one observation. Start/end
    and indel placement are checked as well as suffix length and alphabet. Positions
    within an indel suffix or the byte following ^ are never scanned as markup.
    """
    if depth == 0:
        if bases != b'*' or qualities != b'*':
            raise ValueError('Zero-depth pileup requires * * placeholders')
        return [0] * 14
    if depth < 0 or not bases or not qualities:
        raise ValueError('Pileup has empty fields or invalid depth')
    runs = []
    cursor = 0
    # State is only needed around exceptional tokens, not per ordinary observation.
    previous = None
    while match := EXCEPTION.search(bases, cursor):
        index, token = match.start(), match.group()
        run = bases[cursor:index]
        if run:
            runs.append(run)
            previous = 'observation'
        if token == b'^':
            if index + 2 >= len(bases) or not 33 <= bases[index + 1] <= 126 or bases[index + 2] not in OBSERVATIONS:
                raise ValueError('Malformed pileup read-start marker')
            cursor, previous = index + 2, 'start'
        elif token == b'$':
            if previous not in ('observation', 'insertion', 'deletion'):
                raise ValueError('Misplaced pileup read-end marker')
            cursor, previous = index + 1, 'end'
        else:
            if previous != 'observation' and not (token == b'-' and previous == 'insertion'):
                raise ValueError('Misplaced pileup indel suffix')
            digits = DIGITS.match(bases, index + 1)
            if digits is None or digits.group().startswith(b'0'):
                raise ValueError('Invalid pileup indel length')
            # Bound against the line before integer conversion (also defeats huge digit strings).
            if len(digits.group()) > len(str(len(bases))):
                raise ValueError('Truncated pileup indel suffix')
            length = int(digits.group())
            start, end = digits.end(), digits.end() + length
            alphabet = INSERTION if token == b'+' else DELETION
            if end > len(bases) or alphabet.fullmatch(bases, start, end) is None:
                raise ValueError('Truncated or invalid pileup indel suffix')
            cursor, previous = end, 'insertion' if token == b'+' else 'deletion'
    if cursor < len(bases):
        runs.append(bases[cursor:])
    observations = b''.join(runs)
    if INVALID_OBSERVATION.search(observations):
        raise ValueError('Invalid pileup observation alphabet')
    if len(observations) != depth or len(qualities) != depth:
        raise ValueError('Pileup depth/observation/quality cardinalities differ')
    if INVALID_QUALITY.search(qualities) or min(qualities) < 33 + min_bq:
        raise ValueError('Pileup qualities violate declared base-quality policy')
    counts = []
    for base in b'ACGT':
        counts.extend((observations.count(base), observations.count(base + 32)))
    n_forward = sum(observations.count(base) for base in b'MRSVWYHKDBN')
    n_reverse = sum(observations.count(base) for base in b'mrsvwyhkdbn')
    if ref in (b'A', b'C', b'G', b'T'):
        index = b'ACGT'.index(ref) * 2
        counts[index] += observations.count(b'.')
        counts[index + 1] += observations.count(b',')
    else:
        n_forward += observations.count(b'.')
        n_reverse += observations.count(b',')
    counts.extend((n_forward, n_reverse, observations.count(b'*'), observations.count(b'#'),
                   observations.count(b'>'), observations.count(b'<')))
    if sum(counts) != depth:
        raise ValueError('Impossible pileup counts')
    return counts


class Reference:
    """FAI-backed 64 KiB base cache; does not retain a chromosome/genome."""
    def __init__(self, fasta: Path, fai: Path):
        self.contigs = []
        seen = set()
        with fai.open('rb') as handle:
            for line in handle:
                fields = line.rstrip(b'\n').split(b'\t')
                if len(fields) != 5 or not fields[0] or any(DIGITS.fullmatch(x) is None for x in fields[1:]):
                    raise ValueError('Invalid reference FAI')
                name = fields[0]
                length, offset, line_bases, line_bytes = map(int, fields[1:])
                if name in seen or length < 1 or line_bases < 1 or line_bytes < line_bases or any(x <= 32 for x in name):
                    raise ValueError('Invalid reference FAI contig')
                seen.add(name)
                self.contigs.append((name, length, offset, line_bases, line_bytes))
        if not self.contigs:
            raise ValueError('Empty reference FAI')
        self.handle = fasta.open('rb')
        self.cache = b''
        self.cache_key = None

    def close(self):
        self.handle.close()

    def base(self, contig: int, pos: int) -> bytes:
        name, length, offset, width, physical = self.contigs[contig]
        start = (pos - 1) // 65536 * 65536
        key = contig, start
        if key != self.cache_key:
            end = min(start + 65536, length) - 1
            first = offset + start // width * physical + start % width
            last = offset + end // width * physical + end % width
            self.handle.seek(first)
            self.cache = self.handle.read(last - first + 1).replace(b'\n', b'').replace(b'\r', b'').upper()
            if len(self.cache) != end - start + 1 or INVALID_REFERENCE.search(self.cache):
                raise ValueError(f'Invalid reference FASTA/FAI for {name!r}')
            self.cache_key = key
        return self.cache[pos - 1 - start:pos - start]


class BedGraph:
    def __init__(self, handle):
        self.handle = handle
        self.pending = None

    def flush(self):
        if self.pending:
            contig, start, end, value = self.pending
            self.handle.write(f'{contig}\t{start}\t{end}\t{value}\n')
            self.pending = None

    def add(self, contig: str, pos: int, value: str | None):
        if value is None:
            self.flush()
        elif self.pending and self.pending[0] == contig and self.pending[2] == pos - 1 and self.pending[3] == value:
            self.pending[2] = pos
        else:
            self.flush()
            self.pending = [contig, pos - 1, pos, value]


def fractions(ref, counts):
    totals = [counts[i] + counts[i + 1] for i in range(0, 8, 2)]
    depth = sum(totals)
    if not depth:
        return [""] * 6
    values = [format(value / depth, ".12g") for value in totals]
    if ref in "ACGT":
        support = totals["ACGT".index(ref)]
        values += [format(support / depth, ".12g"), format((depth - support) / depth, ".12g")]
    else:
        values += ["", ""]
    return values


def count_fields(contig, pos, ref, frame, depth, counts):
    return list(map(str, [contig, pos, ref, frame, depth, sum(counts[:8]), *counts])) + fractions(ref, counts)


def summarize(pileup, fasta, fai, frame, out):
    reference = Reference(Path(fasta), Path(fai))
    try:
        with gzip.open(pileup, "rb") as source, gzip.open(out, "wt", newline="\n") as table:
            table.write("#" + "\t".join(COLUMNS) + "\n")
            for index, (name, length, *_fai) in enumerate(reference.contigs):
                for pos in range(1, length + 1):
                    location = f"{name.decode()}:{pos}"
                    try:
                        line = source.readline()
                        if not line.endswith(b"\n"):
                            raise ValueError("missing/truncated pileup position")
                        fields = line[:-1].split(b"\t")
                        if len(fields) != 6 or any(not field for field in fields):
                            raise ValueError("pileup requires six nonempty fields")
                        chrom, position, ref, declared, bases, qualities = fields
                        if chrom != name or position != str(pos).encode():
                            raise ValueError("unexpected pileup position/order")
                        if len(ref) != 1 or ref.upper() != reference.base(index, pos):
                            raise ValueError("pileup REF differs from prepared FASTA")
                        if DIGITS.fullmatch(declared) is None or len(declared) > 10 or int(declared) > 2147483647:
                            raise ValueError("invalid pileup depth")
                        depth = int(declared)
                        counts = observation_counts(bases, qualities, depth, ref.upper(), 1)
                        table.write("\t".join(count_fields(chrom.decode(), pos, ref.upper().decode(), frame, depth, counts)) + "\n")
                    except ValueError as exc:
                        raise ValueError(f"{location}: {exc}") from exc
            if source.read(1):
                raise ValueError("extra pileup positions/contigs")
    except (OSError, EOFError, UnicodeError, zlib.error) as exc:
        raise ValueError(f"could not read composition input: {exc}") from exc
    finally:
        reference.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("pileup", "fasta", "fai", "out"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--frame", required=True, choices=("original", "rotated"))
    args = parser.parse_args()
    summarize(args.pileup, args.fasta, args.fai, args.frame, args.out)


