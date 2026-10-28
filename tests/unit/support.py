import csv
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "bin"))
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
from validate_inputs import FILE_COLUMNS, HEADERS, Validator


def options(**overrides):
    result = {name: True for name in (
        "assembly_comparison", "assembly_summary", "review_regions", "donors_to_reference",
        "donors_to_assembly", "jbrowse_bundle", "reads_to_reference", "reads_to_assembly",
        "read_coverage", "read_composition", "read_freebayes", "read_clonal", "read_sv")}
    result.update(allow_unmatched_gff_seqids=False, sequence_end_filter=False, save_intermediates=False, bundle_rotated_reads=False,
                  sequence_end_window=5000, nucmer_minmatch=150, region_flank=3000,
                  region_coalesce_dist=3000, region_min_struct_size=50, region_cap=25,
                  vcf_sv_threshold=50, donor_near_full_fraction=0.95, donor_min_alignment_score=200)
    result.update(overrides)
    return result


def scratch(prefix):
    # Retain every generated case under the caller's evidence-owned TMPDIR.
    return Path(tempfile.mkdtemp(prefix=prefix + "-"))


def write_table(root, name, rows, csv_mode=False, bom=False, header=None):
    path = root / (name + (".csv" if csv_mode else ".tsv"))
    with path.open("w", encoding="utf-8-sig" if bom else "utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="," if csv_mode else "\t", lineterminator="\r\n" if bom else "\n")
        writer.writerow(header or HEADERS[name])
        writer.writerows(rows)
    return path


def staged_manifest(root):
    """Test adapter for already local files; production discovery is Groovy."""
    manifest = dict(tables=[], files=[], bootstrap_errors=[])
    identities = {}
    stage = Path(tempfile.mkdtemp(prefix="staging-", dir=root))
    for name in HEADERS:
        table = next((p for p in (root / (name + ".tsv"), root / (name + ".csv")) if p.exists()), None)
        if not table:
            continue
        separator = "\t" if table.suffix == ".tsv" else ","
        manifest["tables"].append(dict(table=name, source=str(table), staged=table.name, separator=separator))
        with table.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, delimiter=separator)
            header = next(reader, [])
            for number, row in enumerate((row for row in reader if row), 2):
                for col, value in zip(header, row):
                    if col not in FILE_COLUMNS[name] or not value.strip():
                        continue
                    path = Path(value.strip()).expanduser()
                    path = (path if path.is_absolute() else table.parent / path).absolute()
                    entry = dict(table=name, row=number, column=col, spelling=value, source=str(path))
                    if not path.is_file():
                        entry["error"] = "input is missing, unreadable or not a regular file"
                    else:
                        stat = path.stat()
                        identity = f"{stat.st_dev}:{stat.st_ino}"
                        if identity not in identities:
                            identities[identity] = f"f{len(identities) + 1:06d}"
                        staged = stage / ("input-" + str(len(manifest["files"])))
                        staged.symlink_to(path)
                        entry.update(id=identities[identity], identity=identity,
                                     staged=str(staged.relative_to(root)), compressed=path.name.endswith(".gz"))
                    manifest["files"].append(entry)
    return manifest


def validate(root, opts=None, manifest=None):
    return Validator(staged_manifest(root) if manifest is None else manifest, opts or options(), root).validate()
