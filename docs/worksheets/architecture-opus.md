# Architecture sketch — simpler Opus attempt

Open [architecture-opus.html](architecture-opus.html) directly in a browser
(`/home/qbk/qbk-code/schav/docs/worksheets/architecture-opus.html`). It is one
self-contained file: no server, installation or internet connection. If you are
browsing a remote checkout, copy the HTML to the machine where your browser runs.
Keep it private; nothing is hosted or uploaded.

Prepared 2026-10-12 by Opus 5.5 (`claude-opus-5-5`, high effort) from the SCHAV
discussion records at `e1423848d1d68f0f43e4910c97d2addbbc329b51`. The user asked for
an independent, simpler attempt at the original HTML idea as a way of comparing
models. It was designed from the request below, not from the earlier
[worksheet](architecture.html) or [draw.io starter](../diagrams/architecture-start.drawio),
which are preserved unchanged.

> can you dispatch an opus 5.5 high subagent to try its hand at the original HTML idea. Tell it to make it simpler than last time. There are two parts---how plasmidsaurus files (including fasta gff fastq etc), samples, refs, ref and donor files relate, and then how the files combine via various processes to produce output components. Don't worry about the jbrowse bundle this time. If this doesn't work, I'll just tell you what I want.

**This is a discussion aid, not pipeline implementation or a pipeline report.**
Every box and line is a provisional drawing by the assistant. Nothing on the page
is a decision, file format, schema, caller choice or required step. Maintained
decisions stay in the [scope record](../discussions/sequence-analysis-scope.md).

## What it shows

- **Part 1, which file belongs to what.** Left: where a file comes from (your own
  reference and donor files, ASAT, a Plasmidsaurus delivery). Right: one comparison
  group as SCHAV would be handed it — a reference (parent and expected as separate
  roles), optional donors, many samples each with their own files, and per-contig
  topology. The dashed line between them is the explicit-file boundary.
- **Part 2, how the files combine.** Files going in, six separate processes, and the
  track/table files they produce. Colour and wording say whose coordinates each
  output uses. A short list underneath holds things deliberately not drawn.

Output packaging for a browser is left out on purpose.

## Annotating it

1. Select any box. Everything it feeds or depends on stays lit; the rest fades.
2. In the bar at the bottom, mark it **Keep**, **Drop** or **Not sure**, and type a
   note if you want. Select the box again, press **Done** or press Escape to deselect.
3. Use the "Anything else" box under each part for things that have no box.
4. At the bottom, **Copy feedback text** and paste it into the chat, or **Save as a
   text file** and give the agent the file's path.

Marking is optional. Every box has a short ID so you can also just say it in chat:
"drop P4, merge O2 and O3, F3 should connect to P1."

## Limitations

- Boxes and lines cannot be added, moved or rewired in the page. Describe changes in
  a note or in chat; the agent then edits `ITEMS`, `LINKS` and the box placement in
  the HTML source.
- Marks and notes are kept in this browser's local storage where the browser allows
  it. Another browser, a moved file or private browsing will not show them. The
  status line next to the buttons says whether saving works. The feedback text is
  the portable copy; there is no import.
- Copying uses the browser clipboard. If that is refused, the text is selected for
  a manual copy. Saving asks the browser for a download; check that it arrived.
- Laid out for a desktop-width window. Narrow windows scroll each diagram sideways.
- It needs JavaScript. It checks nothing about biological validity and does not
  simulate a Nextflow run.
- The Plasmidsaurus rows restate the dated
  [vendor research](../research/2026-10-11-plasmidsaurus-deliverables.md) and the
  user's reports; no real delivery was inspected for this page.

## Verification

Checked once in headless Chromium with the host's existing `playwright-core`; no
packages were installed. Evidence is listed in the
[continuation handoff](../handoffs/2026-10-12-design-continuation.md). It covers
this page's behaviour only, not any scientific design.
