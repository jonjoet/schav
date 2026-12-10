# Packaging by reference: work-only symlinks, real copies at publish

Status: approved direction 2026-12-10 (user); plan by claude-opus-5-5. Branch
`fix-packaging-memory` from `678aab8`.

**Decision.** The packaging steps (`READ_PRODUCTS`, `GROUP_PRODUCTS`, `JBROWSE_BUNDLE`)
stop copying or hard-linking payloads into their work directories. They build real
directories containing **file-level symlinks** to their staged inputs. `publishDir
mode: 'copy'` writes real copies to the destination. **Why:** the LEXseq444
run was OOM-killed in `GROUP_PRODUCTS` because copying about 5 GiB per group filled
its 2 GiB container with dirty page cache. The Docker probe reproduced `EXDEV`
across its separate read-only work and writable task mounts. Where the old
fallback copied, a read BAM could incur up to three local packaging copies,
depending on the enabled products. **Out of
scope:** resource tiers, `maxForks`, the publish step itself, cloud-executor testing,
and any change to published layout or content.

## Evidence

Verified facts:
- Probe `~/qbk-code/tmp/schav-publish-symlink-probe-20261210/` (`RUN.txt`, `probe.nf`,
  `probe.config`, `results.txt`; Nextflow 26.04.6, docker, `writableInputMounts = false`):
  - `publishDir mode: 'copy'` turns nested file links, relative links and directory
    links inside a published directory into real, independent, byte-identical files.
  - A downstream Docker task read through those links with the whole work dir
    mounted read-only in the probe.
  - `ln` from a staged input failed with `EXDEV` across the probe's read-only work
    mount and separate writable task mount.
- History: `~/qbk-code/tmp/schav-copyA-history-20261210/findings.md`. No recorded
  reason requires physical copies in work directories. The only recorded constraints
  apply to *published* output.
- The incident report gives exit 137, a `--memory 2048m` container, 1.92 GiB of dirty
  cache, and Python at about 10 MiB RSS.

Inferences:
- Linking payloads removes the copy-related dirty-page pressure from
  `READ_PRODUCTS` and `GROUP_PRODUCTS` at the 2 GiB `process_single` tier.
  `JBROWSE_BUNDLE` uses `process_low` and still writes generated files, including
  a text index whose size depends on the features and indexed attributes. The
  capstone does not establish JBrowse's memory requirements on production data.
- Under Batch-style S3 staging, links target the task's own downloaded inputs and the
  upload copies real bytes. See "Cloud executors"; this is unverified.

## Rules (replace the old link rules)

1. **Keep the channel rule.** Every dependency arrives as a declared Nextflow input.
   A link may target only a path the current task has staged as an input. Never
   construct a path into another task's work dir or into `params.outdir`.
   See Decisions for the temporary exception for nested link targets.
2. **Resolve at run time.** The target is `realpath` of the staged input, absolute,
   taken inside the task. Never link to the staging symlink itself.
3. **Directories are real; only files are links.** Do not link directories. Later
   steps write into these trees (for example `copy_annotations` writes into
   `products/comparisons/<sample>/`), and a directory link would redirect those
   writes into an upstream task.
4. **Never write through a link.** Every file a step writes or `chmod`s is created
   fresh in its own directory. Before writing, check that the destination does not
   already exist as a link.
5. **Published output has no symlinks.** That guarantee now belongs to the publish
   step. The capstone acceptance checks enforce it; they already assert it.

## Steps

### 1. Shared Python helper (`bin/group_products.py`)

1. Replace `copy_read_payload` with `link_payload(source, destination)`. It resolves
   `source` (strict), requires a regular file, and calls
   `os.symlink(resolved, destination)`. There is no copy fallback: a failure raises.
2. Add `link_tree(source, destination)`. It creates real directories (`mkdir`) and
   calls `link_payload` for each file, preserving the `dirs_exist_ok` merge
   currently used for summaries.
3. Replace the payload copies in `build_group` with these helpers. That covers the
   `shutil.copytree` calls for comparisons, summaries, donors and reads,
   `shutil.copyfile` in `copy_annotations` and the assembly/donor FASTA/FAI copies,
   and both `copy_read_payload` calls for rotated assets.
4. `bundle_input.json` is the only file written fresh. Keep it that way.

### 2. `bin/read_products.py`

1. Import and use `link_payload` in `copy()`. The empty-file check stays on the source.
   `files[name].size` may `stat` through the link.
2. `read_evidence.json` is written fresh. No other writes.

### 3. `bin/build_jbrowse_bundle.mjs`

1. Rewrite `copyTree` to create real directories and `fs.symlinkSync(realpathSync(input), output)`
   for each file. Rewrite `copyReadFile` the same way (rename it `linkFile`), with no
   copy fallback. Replace the `copyFileSync` call for the summary files with it.
2. Replace `assertNoSymlinks(outdir)` (line 380) with `assertResolvedLinks(outdir)`.
   It fails, naming the relative path, on any symlinked directory, any dangling link,
   or any link whose target is not a regular file.
3. Keep exporting `assertNoSymlinks`; tests use it on a published-style
   (dereferenced) copy.
4. `textIndex`, `json(...)`, `writeResolvers`, `README.txt` and `manifest.json` all
   create new files in `outdir`. Confirm none of them can land on a link path (rule 4).

### 4. Tests (light; mandatory checks only)

1. `tests/unit/test_group_products.py` and `tests/unit/test_read_products.py`:
   - Replace the inode/hard-link and forced-EXDEV cases with one positive case: the
     output entry is a symlink to the resolved source, and its bytes are unchanged.
   - Replace them also with one negative case: a missing source or a directory raises.
   - Keep the case where the staging symlink resolves.
2. `tests/node/bundle_contract.mjs`:
   - Replace the link/fallback test (line 332) the same way.
   - Make the relocation test (line 255) dereference when copying, as publish does,
     then keep `assertNoSymlinks(relocated)`.
   - Add a test that `assertResolvedLinks` rejects a dangling link and a directory link.
3. Add a regression check to `tests/integration/accept_read_capstone.py`, the check
   that was missing: in the capstone work dir, `GROUP_PRODUCTS` `products/reads/**.bam`
   and the `JBROWSE_BUNDLE` read BAMs are symlinks, and the published copies of the same
   files are regular files. Locate the tasks from the capstone trace or work tree;
   if neither is available, record the location method as unverified.
4. Run the unit batch (`tests/unit.sh`), the node batch (`tests/bundle_contract.sh`)
   and **one** capstone per `tests/README.md`. Skip the browser pass unless the capstone
   shows a change in published bundle content. Stop rules: the same failure three
   times, or docker failing twice. Do not run real data.

### 5. Docs

1. M1 plan `docs/plans/2026-10-22-milestone-1-plan.md:493-498`: replace "no symlinks
   to work directories, hard-link dependence" with a pointer to this plan. The bundle
   is portable as published. Work-dir intermediates may link to staged inputs.
   Lines 853-860: the relocation check runs on a dereferenced copy.
2. M2 plan `docs/plans/2026-10-28-milestone-2-plan.md:214-228`: mark the hard-link
   paragraph superseded by this plan, with a one-line reason (EXDEV under docker).
3. `README.md:294-295`: describe work-only symlinks, with real copies on publish.
4. Follow the doc-editing rule in `CLAUDE.md`: re-read immediately before each edit and
   use targeted edits.

## Cloud executors (Batch)

The current Docker mount assumes a local or shared-filesystem work dir.
The following describes possible link behavior on Batch.
- The links are a **shared-filesystem optimization**. On AWS Batch with an S3 work dir
  and classic staging, each task downloads its inputs into local scratch. `realpath`
  then points at that local copy, and the output upload (AWS CLI, which follows symlinks
  by default) sends real bytes. The result is correct, with about the same cost as
  copying today. This is unverified.
- Fusion and Google Batch/gcsfuse: symlink semantics are unverified. Probe there first.
- Resolving staged input paths inside the task keeps the link targets local under
  classic staging. Nextflow's workflow `output {}` block is the planned alternative
  described under Decisions.

## Decisions (user, 2026-12-10)

1. **No post-publish symlink scan in the pipeline** (for example `workflow.onComplete`).
   The probe showed that publish dereferences links, and the capstone asserts there are
   no symlinks in published output.
2. **Inputs from outside the work dir: the implementer checks this first** (Step 0).
   The expectation is "none", because assemblies and annotations pass through
   preparation tasks.
3. **Step 0 outcome.** The only external input is `assets/software_versions.yml`, read as text and never linked.
4. **Temporary exception to the channel rule.** Packaging directories arrive
   through channels. `GROUP_PRODUCTS` and `JBROWSE_BUNDLE` reach nested link
   targets through a read-only bind of the whole local or shared-filesystem work
   dir. Issue #17 will use workflow `output {}` to remove the link tree and the mount.

## Step 0 (do first, before any code change): input origin check

1. Trace every file that reaches `GROUP_PRODUCTS` and `JBROWSE_BUNDLE`. Start from
   `groupProductInputs` in `subworkflows/local/route_inputs.nf` and the channels built in
   `workflows/schav.nf`. Find which ones can originate outside the Nextflow work dir,
   such as a raw user FASTA/GFF staged directly from `input_base`.
2. Such a file would be linked from a path that later containers may not mount.
3. **If any exists, stop and report it to the coordinator before implementing.** Give
   the file role, the routing code (file:line) and a proposed handling. Do not choose
   the handling yourself.
4. If none exists, record the finding in one line in your handoff and continue.
