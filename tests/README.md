# Bounded checks

## Scoped verification recipe for sequence-end companions

Commit the candidate before these checks. Confirm the local build tags for
utils and browser-test and the pinned Nextflow image with `docker image inspect`. From
the isolated checkout, record fresh paths for the two fast batches and the
single enabled capstone. The metadata wrapper prints its own run directory.
The capstone may pull the digest-pinned process images listed in
`conf/modules.config`, including NucDiff and the mulled FASTA-indexing image.

```bash
set -euo pipefail
worktree=$(git rev-parse --show-toplevel)
cd "$worktree"
export SCHAV_RUN_BASE="$HOME/qbk-code/tmp"
stamp=$(date -u +%Y%m%dT%H%M%SZ)
unit_dir="$SCHAV_RUN_BASE/schav-endfilter-$stamp-unit"
node_dir="$SCHAV_RUN_BASE/schav-endfilter-$stamp-node"
cap_dir="$SCHAV_RUN_BASE/schav-endfilter-$stamp-capstone"
printf 'Capstone directory %s\n' "$cap_dir"
SCHAV_RUN_DIR="$unit_dir" tests/unit.sh test_assembly_products.py
SCHAV_RUN_DIR="$node_dir" tests/bundle_contract.sh
tests/lib/nextflow_docker.sh --metadata-batch 2>&1 | tee "$unit_dir/metadata-batch.stdout.log"
```

The unit and Node batches check switch-off acceptance using real product
content and serialized Web and Desktop configs. The metadata batch exercises
window normalization. For the single enabled capstone, confirm the installed
engine and selected images in `conf/modules.config`, then use the exact
`cap_dir` printed above in the following block.

```bash
set -euo pipefail
worktree=$(git rev-parse --show-toplevel)
export SCHAV_RUN_BASE="$HOME/qbk-code/tmp"
cap_dir="<exact capstone directory printed above>"
export SCHAV_RUN_DIR="$cap_dir"
source "$worktree/tests/lib/provenance.sh"
schav_init_run capstone capstone
cd "$cap_dir"
mkdir tmp
export TMPDIR="$cap_dir/tmp" NXF_TEMP="$cap_dir/tmp" NXF_VER=26.04.6
export NXF_OPTS="-Xmx768m -Djava.io.tmpdir=$TMPDIR" NXF_DISABLE_CHECK_LATEST=true
printf "executor { cpus = 4; memory = '4 GB' }\n" > run-resources.config
utils_image_id=$(schav_resolve_and_record_image schav/utils:0.1.0)
docker run --rm --pull=never --network none --cpus 2 --memory 2g \
  --user "$(id -u):$(id -g)" -v "$worktree:$worktree:ro" -v "$cap_dir:$cap_dir" \
  -e PYTHONDONTWRITEBYTECODE=1 --entrypoint python3 \
  "$utils_image_id" \
  "$worktree/tests/fixtures/make_read_fixtures.py" --kind capstone --out "$cap_dir/fixtures"
"$worktree/run.sh" "$cap_dir/fixtures/run.yaml" -c "$cap_dir/run-resources.config" \
  --outdir "$cap_dir/results" --max_cpus 4 --max_memory '4 GB' \
  --sequence_end_filter true --sequence_end_window 6000 \
  --read_coverage false --read_composition false --assembly_summary false \
  --donors_to_reference false --donors_to_assembly false --save_intermediates false \
  2>&1 | tee "$cap_dir/nextflow.log"
```

Check `coexist/A` for the frame-owned SNP at 6001 in both complete VCFs and its
exclusion from filtered VCFs and review. Check `shared_circle/circle_sample` for
valid indexed empty companions and zero exclusions. Check both comparison
bundles for manifest checksums, coordinate owners and observed presets with
filtered review open and VCFs closed. Verify `params.json` and the validation-first
trace with task and executor caps. Retain the command, image IDs, engine log,
`check.py` and `acceptance.log` with the run provenance and products.

The fixture command and local-image test wrappers record the build tag and full
image ID in their `RUN.txt`. The pipeline launcher resolves the utils tag for
its own run and records the ID as `utils_image_id` in
`pipeline_info/software_versions.yml`. JBrowse bundles embed the checked-in
file with static build tags and recipe paths.

Stop after a failed pipeline launch, the second Docker failure or the third
occurrence of the same failure. This checkpoint uses one launch without a
retry, browser pass or full suite.

## Current M2 phase 3 and phase 4 recipes

Phase 3 affected fast checks are `tests/unit.sh test_group_products.py`,
`tests/unit.sh test_read_selection.py` for prepared fixture/selection changes,
`tests/bundle_contract.sh`, and the metadata-only helper when routing changes.
Node contracts cover read ownership/defaults, composition order, rotated on/off,
portable ownership/checksums, staged payload symlink resolution and rejection of
invalid links. They launch no browser. Each fresh run requires its own
`SCHAV_RUN_DIR`, `RUN.txt` and snapshot.
Do not repeat successful scientific/native checks for documentation-only changes;
keep their original commit/dirty provenance distinct from a later candidate.

Only after explicit phase 4 continuation, run **one** small capstone and **one**
default-bundle browser pass per round:

```bash
export SCHAV_RUN_BASE="$HOME/qbk-code/tmp"
export SCHAV_RUN_DIR="$SCHAV_RUN_BASE/schav-m2-$(date -u +%Y%m%dT%H%M%SZ)-capstone"
tests/capstone.sh
# Substitute the exact capstone directory printed above:
export SCHAV_RUN_DIR="$SCHAV_RUN_BASE/schav-m2-$(date -u +%Y%m%dT%H%M%SZ)-browser"
tests/browser.sh /absolute/capstone-directory/results
```

M2 `capstone.sh` generates `--kind capstone`, launches installed Nextflow 26.04.6
through `run.sh` from that evidence directory (all processes still run in Docker),
and sets both per-task `--max_cpus 4 --max_memory '4 GB'` and run-local
`executor { cpus = 4; memory = '4 GB' }`. Java/Nextflow scratch stays under its
recorded `tmp/`; work storage is retained there. It uses all default analyses and
`save_intermediates=true`. The four groups exercise shared reference/own circles,
reference-only reads, two independent observed-only targets and M1 coexistence.
There are 12 logical read jobs/21 frame mappings, two M1 comparisons (one identical,
one known SNP) and two donor targets. No mapper-only pre-run, alternate configuration,
`-resume`, full-size data or additional pileup/CIGAR base counter.

`accept_read_capstone.py` checks exact known interior counts, every coordinate,
whole-row equality with the retained owning-frame table, full read preservation,
native BAM/frame identity and M1 coexistence. It writes `acceptance.json` and
`long-read-observations.tsv`: nominal traversals/origin segments, native mapped
record counts, primary/secondary/supplementary counts, CIGARs and S/H clipping.
Mapped records are not independent molecules or guaranteed traversals. Preserve
`RUN.txt`, `nextflow.log`, `.nextflow.log`, `results/pipeline_info/trace.tsv`,
`bam-checks/`, `acceptance.log/json`, `long-read-observations.tsv`, source snapshots,
all outputs and `work/`. Long-read observations are pending until that capstone.

`inspect_reads.mjs` uses one pinned Chromium instance and only the default rotated-off
bundles/presets, with network restricted to its local byte-range server. It checks
linear coverage and the native UI log menu, closed BAM/composition defaults,
on-demand fractions/depth, reference/own navigation, own-sample overlays and M1
coexistence. Captures wait for all open track blocks and browser paint. Navigation
awaits native `navToLocString` and checks the visible region before rendering checks.
Failed requests remain recorded without overriding native blob URL behavior.
Rotated on/off remains a Node file-contract check. Keep screenshots,
console/network logs, `inspection.json` and `inspection.md`; the agent must inspect
pixels and add observations before accepting the pass. This recipe is prepared,
not executed, at phase 3.
For an authorized browser-only follow-up, use retained analytical products and
the production bundle builder, without remapping/recounting. Record analytical
input SHA/path and builder SHA in the new results' `BUNDLE_PROVENANCE.txt`;
`browser.sh` retains that file and its exact results path with browser provenance.

A failed capstone gets at most one fix/rerun, then stop/report. Stop on Docker
failure twice or the same failure three times. No automatic retries or real-data
run. Independent review is coordinator-owned after phase 4.

## Earlier phase 2 scientific checks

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
retains expected JSON, SAM/BAM/pileup/counts/coverage, stderr and
`native-acceptance.json`; no second pileup/CIGAR counter or BigWig reader is added.
Versioned source URLs/guard anchors remain beside the fixture. Established source
snapshots retain their historical provenance; native runs need no source downloads.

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

## Milestone 1 recipes (historical)

The remainder describes the M1 implementation/acceptance record. Its old capstone
and browser commands require the M1 source revision; current scripts now run the
M2 recipes above. Historical M1 run allowances below do not authorize M2 runs.
M1's `tests/integration/accept_capstone.py` expects four VCF variants per frame,
and M1's `tests/browser/inspect.mjs` expects four query VCF tracks with complete
review open. The current M2 wrappers use `accept_read_capstone.py` and
`inspect_reads.mjs`.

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

`bundle_contract.sh` runs only Node in the local browser-test image and launches
no browser or server. Its metadata-only placeholder files test track ownership,
opening rules, observed ordering, Desktop resolution, checksums and relocation.
It does not test binary indexes, native text indexing or rendering. Those belong
to the integrated run/browser pass. Native multisample synteny renders alongside
the combined-BAM and per-pair presets. Circular origin-crossing features retain
their coordinates and are searchable, but their wrapped portion is not displayed.

The capstone calls `run.sh` to launch the installed Nextflow engine with Docker
tasks. The task mode of `tests/lib/nextflow_docker.sh` has no caller. Preserve explicit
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
It calls `run.sh` from the same recorded run directory, with the pinned engine,
v2 parser and Docker tasks. A run-local executor cap limits aggregate scheduling to
4 CPUs/4 GiB; explicit pipeline caps limit each task too. No test data download.
All default analyses run once: three comparisons, three assembly alignments,
one combined BAM, seven donor targets and three group bundles. The read-only
group gets warnings/selection but no bundle. The run directory retains the
`work/`, command and engine logs.

`tests/integration/accept_capstone.py` checks the known SNP/insertion and both
frames, query review, identical-sample empties, donor exact/focused membership,
SAM RG/QNAME identity, output layout, checksums, validation-first and trace caps.
The mapper container exports SAM and validates BAM/indexes; Python assertions
run in utils. Inspect `acceptance.json`, `acceptance.log`, `bam-checks/`,
`results/pipeline_info/trace.tsv`, `results/summary/selection.tsv` and the matching
RUN.txt. A failed fixture assumption is reported, never tuned away.

The browser recipe runs one Chromium instance in the local Playwright/JBrowse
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
