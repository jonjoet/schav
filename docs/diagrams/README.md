# Editable architecture starter

Open [architecture-start.drawio](architecture-start.drawio) in the draw.io desktop
app with **File → Open**. Everything is a native editable shape, label or connector;
there are no embedded screenshots. This is a small **draft for discussion**, not
an approved architecture, complete inventory or executable pipeline graph.

The first page starts with parent versus observed, optional donor alignments,
synteny and difference track files. The second page is optional: independent
read-derived and supplied per-base evidence, and a JBrowse bundle grouping idea.
Delete it if it distracts from the initial discussion.

- Rectangles represent files. Green rectangles represent track **data files**;
  a browser track also needs configuration, shown separately on page 2.
- Processes label solid arrows. Where an operation needs several files, their
  lines meet at a small dot before the labelled output arrow. The dot is just
  a connector; the inputs are used together, not independently sufficient.
- Containers represent metadata associations and native coordinate ownership.
  They suggest neither a required folder hierarchy nor a finalized metadata
  schema. Metadata files can include per-contig topology overrides for any
  sequence. Dashed lines show associations, not optional processes; optionality
  is written explicitly in labels.
- Synteny relates the two sequences; it does not lift other files into a different
  coordinate frame. Repeat the observed group and its comparisons for additional
  samples rather than interpreting this single example as a one-sample limit.

Double-click a node or arrow label to edit its text. Drag shapes to move them;
drag connector ends to change their attachments. Click a shape or connector and
press Delete to remove it. Select a group or shapes and use **Edit → Duplicate**
(usually Ctrl/Cmd+D) to copy them. Use the page tabs to switch pages; their context
menus let you duplicate or delete a page. Save with **File → Save As** to a local
`.drawio` file. Keep that editable file when exporting an image or PDF for viewing.

Expected-role / combined-role / observed-only grouping, donor-to-expected defaults,
schemas, callers and unspecified track formats remain open. GFF associations stay
in the owning sequence frame; the optional observed GFF illustrates the notation,
which can also be used for a parent GFF. ASAT FASTA/GFF replace corresponding
vendor files when used, rather than introducing side-by-side source branches.

Prepared by GPT-6.1 Sol (`gpt-6.1-sol`) from the
[user conversation excerpts](../discussions/2026-10-12-user-architecture-notes.md),
[scope record](../discussions/sequence-analysis-scope.md) and
[continuation handoff](../handoffs/2026-10-12-design-continuation.md), starting at
SCHAV `615ce3cf4f11f4e9d17638429405befe32fc56a7`. The user chose draw.io because the
HTML worksheet impeded simplification. This starter was built from the discussion,
not from that worksheet's schema or rows. The old worksheet and its edits remain
untouched; notation choices here add no scientific requirements.

Reviewed by GPT-6 Astra (`gpt-6-astra`). XML structure, references and geometry
were checked, and both pages were rendered using draw.io's renderer locally with
browser network requests blocked. This checks the diagram, not pipeline behavior;
the user's installed desktop app was not driven. Retained final preview evidence:

- `/home/qbk/qbk-code/tmp/schav-drawio-final-20261012-01/RUN.txt`
- `/home/qbk/qbk-code/tmp/schav-drawio-final-20261012-01/render-results.json`
- `/home/qbk/qbk-code/tmp/schav-drawio-final-20261012-01/page-1.png`
- `/home/qbk/qbk-code/tmp/schav-drawio-final-20261012-01/page-2.png`
