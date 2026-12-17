# Architecture worksheet

Open [architecture.html](architecture.html) directly in a browser. The one file
contains its data, styling and scripts; it needs no server, package installation or
internet connection. If you are browsing a remote checkout, download/copy the HTML
to the machine where your browser runs. No hosting or public link is required.

This is a discussion aid, not pipeline implementation or a proposed SCHAV report.
The maintained decisions remain in the [scope record](../../discussions/sequence-analysis-scope.md).

**Later, separate attempt (2026-10-12):** the user set this worksheet aside, then
asked for an independent simpler try by Opus 5.5 as a model comparison:
[architecture-opus.html](architecture-opus.html), with its own
[instructions](architecture-opus.md). It does not use this worksheet's schema,
JSON exchange or `verify.cjs`, and it does not replace or modify this file. The
rest of this README describes only the original `architecture.html`.

## Try it

1. In **Operations**, select one operation you know well, such as donor-to-observed
   alignment. Edit its default, connections, coordinate owner, placement or notes.
2. Use **Inputs** and **Outputs** to refine those definitions. Add rows for missing
   categories. Mark unwanted rows **Excluded** rather than deleting their history.
3. Use **Relationships** to discuss multiple samples, sequence roles and bundle
   grouping. Each selected row highlights its connection in the diagram. The entity
   vocabulary is fixed in this first worksheet; propose additional entities in notes.
4. Put broader comments in **Discussion notes**.
5. Click **Export edits**, keep the downloaded JSON, and give its file/path to the
   agent. **Import edits** restores a compatible export after confirmation. Export
   first if you want to keep your current draft before importing or resetting.

Edits save in the browser where storage is available, including across reloads.
Storage is tied to the browser and page location and may be unavailable for local
files or private browsing. Watch the save message and use JSON export as your
portable copy. Moving the HTML or using another browser may not restore that draft.
The page cannot write your edits directly into this repository. Export requests a
browser download; confirm that the file actually arrived in your Downloads folder.

Statuses distinguish user-established direction, proposals, unresolved questions,
later work and current exclusions. A status applies to the broad row topic; the
notes often contain unresolved detail. The starting rationale is retained even if
you change a status. Exports are feedback, not automatically adopted requirements.

Connections represent **categories**, not instances or execution dependencies.
For example, several operations produce read-alignment evidence in different frames.
Connecting several inputs does not mean all must be supplied: describe alternatives
and conditional requirements in the notes. This first worksheet does not simulate a
Nextflow run, enforce biological validity, or settle file schemas.

Prepared by GPT-6 Astra (`gpt-6-astra`), 2026-10-12. The seed cites the starting SCHAV
commit and incorporates the subsequent user discussion. Exports identify format,
schema version, seed revision, starting commit, stable row IDs and export time.
Imports reject incompatible revisions and invalid references without modifying the
current draft. This is intentionally not a universal JSON importer or merge tool.

## Verification

`verify.cjs` exercises the real HTML through Chromium: editing and live connections,
JSON download/import, cancelled and invalid imports, reload persistence, new rows,
relationships, excluded/deferred entries, literal handling of annotation text,
storage-unavailable behavior, offline operation and responsive layout. It uses the
already installed `playwright` or `playwright-core`; it does not install packages.

Before running, create a **new** directory under `$SCHAV_RUN_BASE` and write `RUN.txt`
with the current commit, dirty state, ISO start time and purpose. Do not reuse a
different commit's evidence directory. Then run from the repository root, replacing
the paths with the actual retained directory and installed Chromium binary:

```bash
TMPDIR="$SCHAV_RUN_BASE/<run>" \
  node docs/archive/worksheets/verify.cjs \
  "$SCHAV_RUN_BASE/<run>" \
  "$HOME/.cache/ms-playwright/chromium-<build>/chrome-linux64/chrome"
```

The script requires matching provenance and retains `verification.json`, screenshots,
an exported worksheet and invalid-import fixtures. These verify the worksheet only;
they do not validate any biological pipeline or proposed scientific design.
