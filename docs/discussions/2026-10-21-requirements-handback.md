# Requirements discussion handback — 2026-10-21

Preserved by GPT-6 Astra (`gpt-6-astra`) from the completed report of the delegated
GPT-6 Astra requirements facilitator, Paseo agent
`8fe6aae5-ddd8-4d4f-a836-856251def395`, message
`a9d4c598-af6a-4c73-b178-4b35ec4f0c1d`. This is the facilitator's report of the
whole user discussion, not a verbatim user transcript. Quoted user wording below
was supplied in that report. Accepted decisions supersede conflicting earlier
proposals in the [architecture record](2026-10-13-architecture-record.md),
[planning index](planning-index.md) and older handoffs.

The facilitator stayed read-only and reported that the user requested handback
and expected durable recording. The coordinator owns documentation reconciliation.
The source checkout was branch `docs/design-handoff-2026-10-12`, HEAD
`d35c2060d8dcf4affee9345a2b26ff72979d32d4`, with the coordinator's two approved
uncommitted overview/index refinements. No implementation tasks, experiments,
commits, issues or uploads were performed by the facilitator. The existing
quality/counting decisions, 16-case input matrix, whole-run validation failure
policy and explicit deferrals stand except where expressly refined below.

## Coordinator transcript check and stopping point — 2026-10-21

At the user's request, the coordinator read all 203 activities returned by Paseo
for the facilitator above (`get_agent_activity`, limit 500), checking the claimed
remaining questions against original exchanges and later corrections. The
facilitator's report was based on a compaction summary plus subsequent direct
turns. Paseo's curated timeline exposes ordinary user/assistant text but abbreviates
tool interactions: several late `request_user_input` answers appear only as tool
markers followed by acceptance recaps, including completion checks and the yeast
mitochondrial choice. This is not a lossless audit of every original answer.

The earlier blanket list of remaining questions was too broad:

- Input schemas, identifiers, paths, blanks, duplicates, unassigned reads and GFF
  exception behavior were answered. No specific unanswered validation question
  was identified by this check; newly encountered edge cases belong in later
  milestone planning, not a repeated requirements interview.
- Group-first output organization and explicit read-input naming were accepted.
  Individual basenames and literal target-directory names still need spelling.
- `save_intermediates` is an accepted name, default off; all switches are run-wide.
  The unmatched-GFF option's behavior is settled, but its name is not.
- JBrowse 4.3 is selected. Inspecting 4.3.0 source did not select that patch.
- Representative scale, organisms, coverage and run frequency were answered.
  Exact accessions and small fixtures/expected values remain to select. The user
  delegated finding a suitable plasmid; pSC101 is a candidate, not a requirement
  for a new approval round merely to choose a fixture within the accepted scope.
- Circular rotation/ownership arithmetic is settled. Later caller selection and
  circular-output design retain their explicitly scheduled decision points.

The user then agreed to commit the scoping/planning documents and begin individual
milestone planning in a fresh session, starting with milestone 1 assembly/donor
evidence. Routine naming, version pinning and fixture details can be resolved in
that planning. No milestone task breakdown or implementation was performed here.
The original facilitator report below is retained as history; this clarification
narrows its generic remaining-question wording without changing accepted scope.

## Accepted inputs

- CSV and TSV are accepted. Omit unused tables/YAML keys; header-only tables are
  allowed. Blank input cells mean absent, never inheritance or special `NA`,
  `none` or `-` tokens.
- YAML keys are `groups`, `assignments`, `reads`. Agreed illustrative YAML:

  ```yaml
  groups: /data/project/groups.tsv
  assignments: /data/project/assignments.tsv
  reads: /data/project/reads.tsv
  ```

- Headers:

  | Table | Headers |
  | --- | --- |
  | groups | `group, reference_fasta, reference_gff, reference_topology, donor_fasta, donor_gff` |
  | assignments | `sample, group, assembly_fasta, assembly_gff, topology` |
  | reads | `sample, read_input, technology, file, mate_file` |

- Assembly FASTA/GFF/topology belong in the assignment table, repeated consistently
  when a sample belongs to several groups. Agreed tab-separated example:

  ```tsv
  sample	group	assembly_fasta	assembly_gff	topology
  A	group_1	/data/A.fasta	/data/A.gff	circular
  A	group_2	/data/A.fasta	/data/A.gff	circular
  ```

- Absolute paths are preferred. Relative YAML paths resolve beside the YAML;
  paths in tables resolve beside that table; `./` is optional. Repeated sample
  paths must resolve to the same normalized/expanded path or the same actual
  file when directly checkable. No content-hash equality policy was chosen.
- IDs allow letters, numbers, underscores and hyphens; they are case-sensitive.
  Display IDs themselves, without separate labels. Explicit `read_input` is
  unique within a sample. Automatic filename naming is a future convenience.
- Duplicate assignment/read rows fail validation. Read samples without group
  assignments fail validation. All switches are run-wide.
- GFFs may omit FASTA contigs. Extra GFF seqids fail by default; an opt-in,
  off-by-default switch allows them with clear warnings identifying unmatched
  seqids and affected features. Keep supplied records intact: the user rejected
  filtering browser-prepared GFFs unless an actual problem requires change.
  Unknown sequences will not display; the exact option name remains unsettled.
- Accept standard origin-crossing GFF3 records unchanged for declared circular
  sequences, e.g. 9500–10200 on a sequence of length 10000. Linear out-of-bounds
  coordinates fail. Browser rendering of both portions needs implementation
  verification; no display fix was chosen.

## Accepted execution and delivery

- For valid requests unavailable in an intermediate release, run what is
  available, warn at startup and completion, and stop early if nothing can run.
  Do not distinguish default-on requests from explicit enables. User wording:
  “just run what can be run and warn as normal.” This does not soften whole-run
  failure for invalid inputs.
- Use native Nextflow trace plus a small supplementary selection/skip-reason TSV
  for disabled, missing-input and unavailable-release cases. Do not duplicate
  task-status reporting.
- Milestone 2 delivers both ONT and Illumina coverage/composition.
- Milestone 3 delivers FreeBayes on both technologies, Clair3 ONT clonal calling,
  and Sniffles2 ONT SV calling. A haploid Illumina clonal caller must be selected
  and delivered in milestone 3. Select it after milestone 1/2 delivery but before
  milestone 3 starts; versions, models and remaining settings belong to that
  later discussion.
- JBrowse 4.3 is selected; no exact patch version is selected.

## Accepted products and presentation

- Retain full and focused donor products, including external files, preserving
  existing gcev selection. Full includes partial, split and secondary matches.
  Focused selects end-to-end/near-full matches, including differences, without
  partial chains in focused BAM/GFF.
- Retain complete assembly-difference TSVs and VCFs in reference and query frames.
  Full and structural/indel VCF views are available, initially closed. These are
  distinct from milestone-3 read calls.
- No crosstab, including under `save_intermediates`. The review-region generator
  consumes the query-frame difference TSV directly. Preserve size, padding,
  merge, ranking, cap and end-filter behavior, including circular bypass. Use
  generic difference summary counts rather than parent/expected classifications.
- Review-region tracks and generated review products use observed/query
  coordinates only for now. Do not generate reference-frame review tracks. The
  user requested a future issue considering a shared-reference summary review
  track across assemblies, perhaps GFF; design and aggregation remain unresolved.
  The facilitator did not create the issue.
- Combined assembly SNP/coverage summary starts open. Genuinely attempt
  multisample synteny; accepted fallback is the combined assembly BAM summary
  plus per-sample synteny.
- Observed-assembly views open review regions. An observed-only group starts at
  the first sample in assignment-table order; other assemblies are selectable,
  without a common overlay.
- Open annotation GFFs for any reference/coordinate view with an open track.
- Donor tracks generally start closed. Exception: when donor placements are the
  group's main evidence, initially open focused donor GFF plus annotations;
  donor BAMs remain closed. Opening defaults can be revisited later.
- Existing read defaults stand: summaries open, detailed read BAM, composition
  and call tracks closed.
- Publish extra raw diagnostics only with run-wide `save_intermediates` enabled
  (default off). Retain files necessary for agreed deliverables regardless.
- Accepted group-level output organization:

  ```text
  outdir/final_outputs/<group>/comparisons/<sample>/
  outdir/final_outputs/<group>/donors/
  outdir/final_outputs/<group>/reads/<sample>/<read_input>/<target>/
  outdir/final_outputs/<group>/<group>.jbrowse/
  outdir/summary/
  outdir/pipeline_info/
  outdir/intermediates/       # save_intermediates only
  ```

  Target distinguishes the group reference from the sample's own observed
  assembly. Inner filenames and storage-reuse strategy are not finalized.
- Composition tables cover every position. Undefined fractions use empty cells;
  defined zero is numeric zero. Retain counts/supporting depth. Empty applies to
  a zero ACGT denominator and to reference/non-reference fractions at ambiguous
  reference bases, as already specified.

## Accepted circular arithmetic

- Left rotate by `s = floor(L/2)`: move the first `s` bases to the end.
  At length 10, the order is 6–10, 1–5; at length 11, it is 6–11, 1–5.
- In original zero-based coordinates, the original frame owns
  `[floor(L/4), floor(3L/4))`; the rotated frame owns the exact complement,
  translated back. One-based examples: length 10 original 3–7, rotated 1–2/8–10;
  length 11 original 3–8, rotated 1–2/9–11.
- These are chosen rules, not universal field standards. At length 4096 they
  differ by one base from the historical tracked experiment's `[1023,3071)`
  interval; new boundary verification is necessary.
- Include long-read/short-circle and multi-lap cases within the current
  mapping/counting approach. The user recalls “minimap did well with wrapping
  ONT reads”; the planning/implementing agent should consult the old tests.
  Old artifacts may be gone; recollection is not current evidence. No new
  correction or rejection mechanism is authorized.

## Accepted completion checks and test scale

The user made the following particular checks mandatory. This does not promote
every older overview example into a mandatory gate:

- Milestone 1: small automated input-validation, assembly-difference,
  donor-placement and review-region checks; inspect a representative JBrowse bundle.
- Milestone 2: small ONT/Illumina fixtures with known depth/base counts,
  filters/overlaps, undefined fractions, target routing and circular
  rotation/ownership boundaries; inspect read tracks.
- Milestone 3: each supported caller/technology combination; known SNP/indel/SV
  examples as applicable, coordinate correctness and circular ownership; inspect
  caller tracks. Origin-crossing checks follow the still-parked design. These
  demonstrate behavior, not calibrated detection accuracy.
- Browser inspection means an agent using Playwright to check load/rendering,
  opening defaults and sample/coordinate navigation, retaining screenshots/logs.
  Mandatory manual user inspection is not required.
- The agent should request representative real-data runs at each milestone;
  the user decides each time whether to run. Full-size runs are not automatic
  completion gates.
- Scale: eight samples; a 5–10 kb plasmid, E. coli and S. cerevisiae genome
  examples; donor inserts of 2 kb with 500 bp homology arms, optionally 2 kb arms;
  plasmid 20–40× ONT only; genomes about 100× ONT and 100× Illumina.
- User wording: “DO NOT test with full size examples like that frequently.
  as seldom as makes sense, actually.”
- The latest yeast choice supersedes the proposed nuclear-only fixture: include
  mitochondrial sequence with the nuclear genome and test the input in linear
  mode to assess current-version usability. Inspect and report origin effects;
  do not assume biological linearity or authorize mixed-topology support or a
  new fix. User wording: “let's see what happens when we treat the mitochondrial
  genome as linear, to make sure the current version is usable”. No experiment
  was performed; whether observed limitations are acceptable remains to assess.

## Tentative choices and remaining questions

- pSC101 (`NC_002056`, 9263 bp) was found as a plasmid candidate, not explicitly
  selected by the user. Exact genome strains/accessions remain open.
- Full-size usability, especially for yeast mitochondria, remains unknown.
- Exact optional-switch names, remaining validation edge cases, inner filenames
  and exact JBrowse patch were not comprehensively specified.
- Caller selection/settings timing is as above. Sniffles-specific parameters
  and representation are not designed; do not silently apply small-variant
  assumptions to SVs.
- VCF circular-adjacency design stays parked until before origin-crossing
  call-output implementation. Assembly-origin correction #8 and cross-frame
  placement effects #7 remain deferred. The future reference review-summary
  issue remains to create at handback. No other existing deferrals reopened.
- Exact test fixtures and additional overview examples beyond the mandatory
  sets above remain planning work. No implementation tasks were derived.

## Provenance and affected records

The primary reconciliation target is
[the milestone overview](../plans/2026-10-17-milestone-overview.md): shared inputs,
execution/presentation, each milestone's products and checks, remaining questions,
deferrals and design provenance. The planning index's resume block, discussion
order, initial delivery proposal and deferrals need current-state pointers.
Architecture and user-feedback records should preserve which earlier decisions
these later answers supersede.

Narrow public-only Opus 5.5 advisors supported empty numeric cells and circular
arithmetic discussion. Their recommendations were accepted only where expressly
stated above. Reported circular-GFF sources were the
[GFF3 specification](https://github.com/The-Sequence-Ontology/Specifications/blob/master/gff3.md)
and [NCBI GFF3 documentation](https://www.ncbi.nlm.nih.gov/datasets/docs/v2/reference-docs/file-formats/annotation-files/about-ncbi-gff3/).
These source links are handback provenance, not a new source audit. No private
project material was used in public web queries. No overview review remains pending.
