# Bounded checks

At the M2 phase 2 checkpoint, run only the affected checks:

```bash
export SCHAV_RUN_BASE="$HOME/qbk-code/tmp"
export SCHAV_RUN_DIR="$SCHAV_RUN_BASE/schav-m2-$(date -u +%Y%m%dT%H%M%SZ)-phase2-units"
tests/unit.sh 'test_read_*.py' test_validate_inputs.py test_group_products.py
# Use a fresh evidence directory for the handcrafted native-tool batch:
export SCHAV_RUN_DIR="$SCHAV_RUN_BASE/schav-m2-$(date -u +%Y%m%dT%H%M%SZ)-phase2-native"
bash tests/read_native.sh
```

This is one 2-CPU/2-GiB container batch. `RUN.txt`, the dirty source snapshot,
retained fixtures and `fast-checks.log` identify the exact tested tree. Read
fixtures cover lengths 1, 2, 3, 10, 11 and 4096, full-context rotation, base identity,
selection switches and read-only bundle eligibility. Group tests check the full
group/sample/read-input/target product identity. Parser/count tests cover strands,
indel markup, N/DEL/SKIP, fractions, missing values and malformed positions with
locations. Synthetic frame tables check full-row ownership, fraction recomputation,
zero filling, modular interval splitting and original REF identity.

`read_native.sh` uses handcrafted SAM (no mapper), preserving complete source BAMs
and asserting exact count/quality/flag/overlap expectations through pinned native
tools. Native expectations are documented beside `make_native_fixture()` from
mosdepth v0.3.14 and linked HTSlib 1.22.1 source, before observed results. All
containers use 2 CPUs/2 GiB, caller UID/GID, no network, and `--rm`. The batch
retains source files, expected JSON, SAM/BAM/pileup/counts/coverage, stderr and
`native-acceptance.json`; no second pileup/CIGAR counter or BigWig reader is added.

`tests/metadata/contracts.nf` also checks exact read/frame job keys, ordered mates
with colliding basenames, reference sample identity, own targets, repeated groups,
frame preparation reuse, the rotated display Boolean and absence of a pipeline
log-scale option. Phase 2 adds exact mapper/pileup/coverage argv and product join
checks, plus shell parsing of contextual error handling. `tests/metadata/check.sh` runs this metadata-only batch, previews
the workflow and checks parser/config behavior; it schedules no processes.
On this host it can run with the existing per-user Nextflow 26.04.6 from an
evidence directory initialized with `tests/lib/provenance.sh`; set `NXF_VER=26.04.6`
and retain stdout/stderr as `fast-checks.log`. Python units remain in Docker.

The older M1 capstone/browser recipes below are historical to that milestone.
They are not M2 acceptance and must not be run at the phase 2 checkpoint. M2's
single capstone and browser pass are reserved for phase 4 of the approved plan.

`make_read_fixtures.py --kind mapper --out <evidence>/mapper-fixture` prepares
check 6 only: seed 20261028, two full-context circles, a linear target, isolated
ONT boundary-neighbor substitutions in `ont_simple`, separate `ont_long` lengths
3500/4096/5000/9000, and exact Illumina single/paired reads. Generation does not map
or evaluate them. Phase 4 evaluates these from its single capstone's retained
frame tables/BAMs; long-read clipping/passage observations are still pending.

## Milestone 1 recipes

Container-only standard-library unit checks, a metadata-only Nextflow v2 batch
and Node bundle file checks provide fast feedback. The integrated fixture and
browser recipes below are bounded task-7 acceptance, run only with authorization.

```bash
export SCHAV_RUN_BASE="$HOME/qbk-code/tmp/schav-m1-checks"
tests/unit.sh
# Optional filename patterns limit reruns to affected unit scripts:
tests/unit.sh 'test_donor_reference.py'
tests/lib/nextflow_docker.sh --metadata-batch
tests/bundle_contract.sh
```

The unit container has 2 CPUs/2 GiB, read-only source, no network and UID/GID-owned
scratch under its evidence directory. It also generates the tiny shared fixture
family and `expected.json`. Every case and log remains inspectable.

The metadata batch has no Docker socket and schedules no tasks. It checks typed
resource/Boolean/numeric/unknown-option decisions, quoted/BOM table discovery,
synchronous report copying before success/invalid/unavailable-only decisions,
copy failure, compilation/preview, and an unset-parser config check. It retains
the pinned 26.04.6 distribution checksum and effective config. This bounded batch
does not claim the complete upstream resource-vector suite.

Assembly conversion tests use hand-authored NucDiff GFFs, indexed tiny FASTAs and
known SNP/indel/structural cases. Review/end checks retain the original interval,
ranking and cap rules with explicit topology. Group publication checks cover
donor-only layouts and bundle-disabled external evidence. The merged donor tests
check canonical lineage and full/focused selection without invoking aligners.

`bundle_contract.sh` runs only Node in the pinned browser-test image; it launches
no browser or server. Its metadata-only placeholder files test track ownership,
opening rules, observed ordering, Desktop resolution, checksums and relocation.
It does not test binary indexes, native text indexing or rendering. Those belong
to the integrated run/browser pass. Native multisample synteny renders alongside
the combined-BAM and per-pair presets. Circular origin-crossing features retain
their coordinates and are searchable, but their wrapped portion is not displayed.

The reused launcher accepts ordinary Nextflow argv too; task mode is reserved for
the task-7 capstone (`SCHAV_NXF_DOCKER_MODE=tasks`) and uses the existing Docker
socket group without changing host groups. Preserve explicit
`--max_cpus 4 --max_memory '4 GB'` and a run-local executor cap of 4 CPUs/4 GiB.
`RUN.txt`, source snapshot/checksum and contract/fixture hashes start each fresh
run directory. Never reuse a result from another commit or dirty snapshot.

## Integrated fixture and browser recipes

```bash
export SCHAV_RUN_BASE="$HOME/qbk-code/tmp/schav-m1-task7"
tests/capstone.sh
# Use the actual capstone directory printed by the previous command:
tests/browser.sh "$SCHAV_RUN_BASE/capstone-<timestamp>-<pid>/results"
```

The capstone starts a fresh RUN.txt before generating the seeded fixture family.
Its Nextflow child starts in another fresh recorded run directory under the same
base, with the pinned engine, v2, Docker socket, source read-only and identical
host/container paths. A run-local executor cap limits aggregate scheduling to
4 CPUs/4 GiB; explicit pipeline caps limit each task too. No test data download.
All default analyses run once: three comparisons, three assembly alignments,
one combined BAM, seven donor targets and three group bundles. The read-only
group gets warnings/selection but no bundle. `nextflow.log` records the child
run path, whose `work/`, command and engine logs remain inspectable.

`tests/integration/accept_capstone.py` checks the known SNP/insertion and both
frames, query review, identical-sample empties, donor exact/focused membership,
SAM RG/QNAME identity, output layout, checksums, validation-first and trace caps.
The mapper container exports SAM and validates BAM/indexes; Python assertions
run in utils. Inspect `acceptance.json`, `acceptance.log`, `bam-checks/`,
`results/pipeline_info/trace.tsv`, `results/summary/selection.tsv` and the matching
RUN.txt. A failed fixture assumption is reported, never tuned away.

The browser recipe runs one Chromium instance in the pinned Playwright/JBrowse
image, serves only the local runtime/bundles with byte ranges and no external
network, and closes browser/server in finally blocks. It captures default combined
coverage, detailed alignments, observed A/B/C review/annotations, both-frame VCFs,
selected donor evidence, per-pair/native multisample synteny, reference-only donor
defaults, observed-only ordering and unchanged circular-GFF ends/search.
It asserts donor GFF/BAM tracks start closed in compare, replaces the coverage
display through the native 4.3 API, and opens one focused donor BAM. Any failed
scenario makes the script exit nonzero after preserving the remaining scenarios.
Screenshots, UI text/state, browser/console/network logs and `inspection.json`
remain under the printed browser directory. A human/agent inspects pixels and
records outcomes in `inspection.md`; JSON/HTTP success alone is insufficient.

Native multisample synteny has a 60-minute bound; circular GFF a 30-minute bound
within that same pass. Rendering failure retains combined BAM/per-pair fallback
and unchanged external GFF; no custom renderer, coordinates or dependency changes.
The capstone has no automatic retries. Follow the coordinator's run budget:
at most two pre-review capstones, fast checks for fixes, stop on repeated failures.
Independent review is coordinator-owned. Exact accepted SHA/state/evidence paths
belong in the completion handoff; do not cite older outputs for a newer tree.
