# SCHAV

SCHAV (Sequence comparison, heterogeneity analysis, and validation) is a
Nextflow pipeline that compares assemblies with a group reference, locates homology
donor sequences and calculates coverage and base composition from Oxford
Nanopore (ONT) or Illumina reads. It publishes alignment files, tables and a
portable JBrowse bundle for each group.

## What it does

- **Compares assemblies.** Each sample's assembly is compared with its group's
  reference using NucDiff (nucmer). Differences are reported as TSV and VCF in
  both coordinate frames, with synteny blocks and a set of focused review regions.
- **Places homology donors.** Each homology donor is aligned with minimap2 to the
  reference and to each sample's assembly. Full, partial and split placements
  are kept, and near-complete placements also get focused tracks.
- **Summarizes reads.** Reads are mapped to the reference or to the sample's own
  assembly, then SCHAV calculates coverage (mosdepth) and per-position base
  composition (samtools mpileup). Circular contigs are also mapped in a rotated
  frame, so reads crossing the origin are counted.
- **Packages results** for each group into a self-contained JBrowse 4.3.0 bundle
  with preset views.

## Running SCHAV

Requirements are Linux, Docker and Nextflow **26.04.6 or newer**. Build the
utility image from the repository root:

```bash
docker build -t schav/utils:0.1.0 containers/schav-utils
```

A run is a YAML file pointing to up to three tables:

- **groups**: reference FASTA, GFF and topology for each group, plus optional
  homology donor FASTA and GFF.
- **assignments**: samples in each group, with each sample's assembly if it has one.
- **reads**: read files per sample, ONT or Illumina, single or paired.

Start from [the example YAML](assets/params.example.yaml) and its three tables,
replace the `/data/` paths, and launch from a separate working directory:

```bash
/absolute/path/schav/run.sh /absolute/path/run.yaml \
    --max_cpus 4 --max_memory '4 GB'
```

Launch with `run.sh`; it sets Nextflow's v2 parser and resolves the utility image
to its local ID, which tasks run with `--pull=never`. Leave `docker.registry`
unset so that ID isn't prefixed. Other tool images are pulled by pinned digest.

Table paths in the YAML resolve relative to the YAML file, and file paths in a
table resolve relative to that table. Output goes to `results/` in the launch
directory unless `outdir` is set, and SCHAV refuses to write into a populated
`final_outputs/`. `--max_cpus` and `--max_memory` are per-task limits. Every
analysis can be switched on or off run-wide, in the YAML or on the command line
(for example `--read_composition false`).

The [usage reference](docs/usage.md) covers every table column, option and
default, and how to cap a run's total resources.

### Before launching or resuming

- Put Nextflow's work directory on a local or shared filesystem visible to
  Docker, with no apostrophes in its path. Batch, S3 and Fusion aren't yet
  supported ([PR #19](https://github.com/jonjoet/schav/pull/19)).
- After updating SCHAV, start a fresh run rather than using `-resume`. Changes to
  scripts in `bin/` don't always change Nextflow's task hashes, so stale results
  can be reused ([#18](https://github.com/jonjoet/schav/issues/18)). Resuming can
  also repeat work unnecessarily ([#20](https://github.com/jonjoet/schav/issues/20)).
- Check that each group has both its analysis files and its `<group>.jbrowse/`
  folder. Two publishing steps write to overlapping paths, so depending on their
  order a fresh run can lose the bundle or a resumed run can miss analysis files
  ([#17](https://github.com/jonjoet/schav/issues/17)).

## Outputs

Each group's results are in `final_outputs/<group>/`:

| Folder | Contents |
| --- | --- |
| `comparisons/` | Assembly differences (TSV and VCF), alignments and synteny blocks |
| `donors/` | Homology donor placements against the reference and each assembly |
| `reads/` | Read alignments, coverage and base-composition tracks |
| `<group>.jbrowse/` | The JBrowse bundle |

`pipeline_info/` holds the validation report, normalized inputs, parameters,
software versions and Nextflow's trace. `summary/selection.tsv` records which
analyses were selected or skipped, and why.

Assembly difference tables use 1-based inclusive coordinates; donor placement
tables use 0-based half-open coordinates. The
[usage reference](docs/usage.md#products-and-coordinates) describes every file.

## Viewing results

Move the `<group>.jbrowse` folder as a unit.

- **JBrowse Desktop 4.3.0:** run `./resolve-local.sh` in the folder
  (`resolve-local.cmd` on Windows), then open `<group>.local.jbrowse`. Rerun it
  after moving the folder.
- **JBrowse Web 4.3.0:** serve the folder with byte-range support and load
  `?config=<served-bundle>/config.json`.

The bundle includes named views such as `view.synteny.A`. The
[usage reference](docs/usage.md#view-a-portable-bundle) lists which tracks open
by default.

## Limitations

- GFF features that cross the origin of a circular contig keep their coordinates
  and are searchable, but JBrowse draws only the part up to the sequence end.
- Near a circular origin, long reads on short circles and reads that wrap more
  than once can be lost or counted twice. Reads aren't trimmed, split or corrected.

## More documentation

- [Usage reference](docs/usage.md): inputs, options, outputs, coordinates and
  bundle behavior
- [Test guide](tests/README.md): unit tests, the synthetic demo and verification
  records
- [Documentation index](docs/README.md): interfaces, container versions and
  design history

## License

SCHAV is released under the [MIT License](LICENSE). Code adapted from other
projects is listed, with its notices, in [third-party notices](THIRD_PARTY_LICENSES.txt).
