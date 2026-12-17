# User architecture feedback — 2026-10-13

Verbatim user message, including the exported Opus worksheet feedback and paper-informed
comments. Preserved by GPT-6 Astra (`gpt-6-astra`). The concise interpretation and source
connections are in [the review record](../../discussions/2026-10-13-architecture-record.md).

## Delegated requirements discussion handed back — 2026-10-21

The complete facilitator report is preserved separately in
[the requirements handback](../../discussions/2026-10-21-requirements-handback.md), with source
agent/message IDs. It summarizes the whole conversation and records accepted
answers, tentative choices and remaining questions; it is not a verbatim transcript.
The coordinator reconciled the overview from that report at the user's request.
Exact user wording quoted by the facilitator includes:

```text
just run what can be run and warn as normal.
```

```text
DO NOT test with full size examples like that frequently. as seldom as makes sense, actually.
```

```text
let's see what happens when we treat the mitochondrial genome as linear, to make sure the current version is usable
```

The first concerns valid requests unavailable in an intermediate release, not
invalid-input failure. The latter two constrain future representative runs: each
needs the user's decision, and the yeast nuclear-plus-mitochondrial linear-mode
example assesses usability without declaring biological linearity or expanding
mixed-topology support. Preserve these qualifications when interpreting the quotes.

## Fresh session before review — 2026-10-17

```text
great, thanks. now, we are low on context and have compacted many times. can you make sure everything is ready for me to start a whole new session and continue from there? My plan is to start that new session, have it get acclimated, then send out the current plan for review
```

Prepare the handoff now; orientation and review dispatch are separate later steps.

## Write the overview and pause — 2026-10-17

```text
oh, i thought we'd already done milestone 1. but i guess we could use more detail. can you just write up this overview plan for all milestones, then pause for further instructions
```

## All milestone requirements before task derivation — 2026-10-17

```text
sounds good for milestone 1. can we define these milestone requirements for all three stages before deriving implementation tasks? because i want to have that overall plan down and submit it for review before we start on the tasks
```

This supersedes deriving milestone-1 tasks immediately after its requirements.

## Delivery sequence accepted — 2026-10-17

After the assistant proposed assembly/donor evidence first, read coverage and
composition second, and callers third, with shared identity/coordinate/file
foundations from the start:

```text
yeah, this seems like a good plan
```

## Validation failure policy accepted — 2026-10-17

```text
yes, one invalid samples should stop the run. you didn't mention it here, but obviously one of the invalid input combinations we just decided should stop the run.
```

## Full input matrix accepted — 2026-10-17

```text
alright. everything else in the 16 row table made sense to me. what's next?
```

Together with reference-plus-donors acceptance, this settles all 16 combinations.

## Minimum-input challenge and reference-plus-donors acceptance — 2026-10-17

```text
what do we do with only observed assemblies and no donors or reference or reads? we currently individually align assemblies to the reference
```

Parent withdrew assembly-only browsing as a proposed valid combination, then
the user requested the full matrix:

```text
now show me the full table of possibilities - reference, donors, assemblies, reads
```

After the 16-case table marked reference plus donors alone as the open case:

```text
my initial instinct was no donors to reference only, but donors and reads to reference feels close to that, and this is a different, simpler check from what crispr drawer will do (read the issues on the crispr drawer repo if you're confused), so let's include it
```

## Donors in observed-only groups accepted — 2026-10-17

After the proposal to allow optional group donors, place them on each observed
assembly, and omit external-reference placement when no reference is supplied:

```text
sounds fine
```

## BAQ off accepted — 2026-10-17

```text
alright, sounds good. BAQ off initially as in PR17
```

## Counting conventions and BAQ question — 2026-10-16

After the proposal to retain native overlap handling, anomalous pairs, uncapped
composition and BAQ off:

```text
All sounds good, but I don't understand BAQ
```

BAQ was a clarification item at this point; the 2026-10-17 response above settles it.

## Coverage quality policy accepted — 2026-10-16

After requesting an Opus opinion and receiving its recommendation to retain
MAPQ0 in coverage, with no added base-quality cutoff and with the limitations
of repeat placement and coverage/composition comparisons explained:

```text
Alright, this makes sense to me
```

## Composition denominator accepted — 2026-10-16

After the assistant proposed PR17's A+C+G+T denominator, retained strand-specific
counts and separate ambiguous/deletion/skip counts, missing fractions at zero
usable depth, and undefined reference/non-reference fractions at ambiguous
reference bases (while retaining A/C/G/T composition):

```text
This all sounds fine
```

The proposal also distinguished composition depth from coverage and caller DP;
no new indel display was proposed.

## Quality policy correction — 2026-10-16

```text
oh wait - i made a mistake. i misunderstood where that bq 0 for overlapping mates comes from. it's part of mpileup. hmmm so we leave both freebayes and clair3 at their defaults, and the mapq 1 bq 1 setting lets us be as broad as possible in our composition calculation while still avoiding double counting overlapping mates
```

This supersedes FreeBayes BQ1 in the earlier side-conversation message below.

## Quality policy from side conversation — 2026-10-16

```text
had a side convo. things to communicate here (some repeated)
- no bam filtering or modification. use filtering settings in each downstream application separately
- for FreeBayes and our composition calculation, use minimum MAPQ 1 (freebayes default) and minimum BQ 1 (not freebayes default). the BQ1 is to avoid double counting overlapping illumina reads.
- Clair3 retains its default settings of MAPQ 5 and Bq 0 (are those numbers correct?). it doesn't get illumina reads, so it doesn't need to worry about overlapping mates.
```

## Full BAMs without upstream filtering — 2026-10-16

After the Clair3 review and proposal to let callers use native quality handling:

```text
right - i see no reason to filter the bams!
```

## Alignment inclusion policy accepted — 2026-10-16

After the assistant described PR17's flag filtering and proposed retaining it,
with quality thresholds and coverage/composition differences still separate:

```text
yes, let's retain the alignment inclusion policy - though the rotation ownership rules mean reads split at origins no longer matter, at least not for illumina.
```

## Query rotation deferred — 2026-10-16

After discussing an initial alignment to choose an offset/orientation, rotating a
temporary query and converting outputs back, the user directed:

```text
Lets skip it for now and leave an issue noting we should address it later.
```

Recorded in private [issue #8](https://github.com/jonjoet/schav/issues/8).

## Donor-origin handling excluded; uncorrected assembly display question — 2026-10-16

```text
Don't worry about donor alignment. It's a case we won't actually encounter because of the dnaA standardization. If we just don't worry about this by default (or by option), what do the alignments look like?
```

This removes special donor-origin handling from the present design work. It asks
about leaving assembly origins unchanged; it does not yet select a default or option.

## Circular assembly alignment research requested — 2026-10-16

```text
Linear chromosomes obviously don't have this problem. Circular chromosomes are expected to be rotated to start at dnaA. dnaapler can rotate plasmids to a consistent starting point, too, but I don't want users to have to do that with all their plasmidsaurus plasmid assemblies before running this. We could put dnaapler in this pipeline, but I down want to. Can nucmer in nucdiff output a rotated alignment? What about MAFFT or other tools?
```

The user requested delegated research before the parent investigated:

```text
Sorry to interrupt. Have subagents do the research. They can be Astra or opus or 6.1 sol, your choice. If you use sol, use it on fast mode
```

Opus 5.5 high examined NucDiff/nucmer; Astra high examined MAFFT and alternatives.
Both were read-only. The split-display proposal was not accepted by this exchange.

## VCF circular-origin representation question — 2026-10-16

```text
Calls that cross the origin - does vcf support this the way that gff does?
```

The user then directed exploration of circular adjacencies:

```text
Right - the quarter ownership rule (which comes from gatk, right?) matters for calls only because we want to output a single vcf that covers both frames. It will only be an issue for the original frame's origin. But I say we should figure out the circular adjacencies.
```

After the assistant distinguished GATK's complementary regions from equal-quarter
ownership, the user asked:

```text
Oh. Please explain gatks approach
```

The user then clarified timing:

```text
Don't figure out vcf circular adjacencies right now. Just note that we'll have to before implementing this part of the project
```

## Read-alignment frame inclusion in bundles — 2026-10-16

When the assistant raised how to retain/display original and rotated read alignments,
the user specified:

```text
Default to just original frame included in bundle, have an option to add the rotated frame. That option will require including the rotated reference itself
```

## Initial event ownership rule proposed for review — 2026-10-16

After Opus's audit found partial substitution-pair evidence but no caller-event
tests, the user wrote:

```text
Let's plan to build it first with a sensible initial approach and then see what happens/run some tests later. Boundary spanning calls can follow their 5 prime-most base. That is, a call in one frame that spans the ownership boundary goes with the rotation that is owned by the half its 5' prime base is in. Does that make sense? Run it by that Claude subagent
```

After Opus agreed the rule was reasonable and recommended using caller-reported
VCF POS, including any padding base, the user confirmed:

```text
Reported POS sounds good to me
```

## Circular coverage: double-counting question — 2026-10-16

After the assistant proposed selecting one frame's complete coverage/composition
row per position, with coordinates translated back to the supplied FASTA:

```text
We'll double count some reads, no? How does gatk handle coverage with the half rotation?
```

The user clarified the exact concern:

```text
I should have been clearer in my question. I was only talking about when a read maps differently in the different rotations, in such a way that two different reference positions get coverage credit from a single read position
```

The user accepted the limitation for now and requested a deferred analysis issue
(created as [#7](https://github.com/jonjoet/schav/issues/7)):

```text
Great. We can accept it for now, but let's add an issue noting that the effect should at some point be analyzed with our test data and with real data
```

## Explicit topology declarations accepted — 2026-10-16

The assistant proposed `reference_topology` in the groups table and `topology` on
observed assembly input rows, blank for reads/annotations. Require explicit
`linear` or `circular` for each reference/observed FASTA, rather than a silent
linear default. Observed assemblies declare their own topology rather than
inheriting the reference's. Table values are authoritative; automatic extraction
from GFF, FASTA headers or vendor YAML is deferred, with external importers able
to populate these fields later. One topology per FASTA and later per-contig
overrides retain the earlier scope. The user replied:

```text
I agree with you. Good thinking
```

## Final viewing defaults: summaries only — 2026-10-15

The assistant asked whether the composition overview and both caller tracks should
start open for every sample, even in groups with many samples. The user corrected
the earlier opening defaults:

```text
Better start with those closed, actually. Just summaries open by default, even with a single sample.
```

## Caller presentation accepted for v1; reconciliation later — 2026-10-15

The assistant proposed separate Clair3/FreeBayes tracks per sample/read input/target,
both initially visible, SNPs and indels together per caller, each VCF retained
outside JBrowse, and no merging into a consensus verdict. The user replied:

```text
Yup, correct for v1. We'll add reconciliation later
```

## No additional indel-display requirement — 2026-10-15

The assistant explained coverage/composition limitations and proposed separate
insertion/deletion support alongside composition and calls. The user replied:

```text
I mean, freebayes and clair3 should spot those. I don't want to add a requirement without a clear solution
```

## Composition granularity and first view — 2026-10-15

After the proposal for retained counts, detailed A/C/G/T fractions with supporting
depth, and a compact non-reference base-fraction overview:

```text
These are all per sample, right?
```

The assistant clarified: separate per sample, read input and alignment target,
with no pooling of samples or technologies; four results for ONT/Illumina each
mapped to reference and own assembly. The compact overview is also per result.

```text
This sounds right. And the reference vs non reference track first makes sense to me.  I guess the coverage tracks account for indels
```

## Coverage presentation accepted; observed-only overlay rule — 2026-10-15

The assistant proposed a shared-reference coverage overlay open by default,
individual coverage tracks available but initially closed, each observed assembly's
coverage open in its own view, retained BigWigs, separate sample/technology/input
labels, absolute depth with linear/log scales, and full indexed read BAMs available
but closed initially. It allowed a conditional shared-coordinate overlay between
observed-only samples; the user explicitly removed that exception:

```text
This sounds good to me. I would say that observed only samples never share a genomic overlay. We don't want to have to determine whether they share coordinates, I think.
```

## Post-compaction answer: generic reference — 2026-10-13

In response to the proposal for one named group with one reference FASTA, optional
reference GFF and one optional donor FASTA/GFF, with group identity distinct from
sequence identity:

```text
yes, and we don't need to specify expected or parent if we're not judging differences between samples and the reference as wanted or unwanted. so we can maybe leave that distinction out of V1 entirely. presumably, it won't be too hard to add more columns to the reference table to allow for one expected sequence per reference group
```

## Observed-only confirmation and bundle preference — 2026-10-13

In response to the proposed case of assembly, optional annotations and reads per
sample, aligning reads back to that assembly for coverage, composition and calls,
without an external-reference comparison:

```text
Yes. And it would be nice to let them all be in one bundle, even though each sample is effectively its own reference.
```

## Working agreement on observed-only groups — 2026-10-13

Asked whether a named group without an external reference, using sample–group
assignments to collect the samples into one bundle, felt natural:

```text
Yeah, I think so.
```

## Read inputs without an additional layer — 2026-10-13

In response to the assistant's proposal for a read-set identity beneath samples,
and its question about combining versus independently analyzing multiple inputs:

```text
If we have both illumina and ont reads, they need to be separate anyway, but I don't think we need to define another layer. We allow more than one file per readset only for paired illumina-R1 and R2. Otherwise, it's your job to combine your fastqs
```

## Input table accepted; one assembly as a standing rule — 2026-10-14

The assistant proposed an input-files table with Sample, Type, Technology, File
and Mate file, and separate rows for reads, assembly and annotation. It asked
whether v1 could allow one observed FASTA (potentially multiple contigs) and its
optional matching GFF per sample, excluding competing assemblies under one ID.

```text
Table looks good. I think we can keep that restriction beyond v1---i can't think of any application that would need multiple assemblies per sample that belongs in this pipeline.
```

## Mixed-topology deferral concern — 2026-10-14

Asked whether mixed linear/circular assemblies are needed in the first useful
release or can wait:

```text
I would love to exclude the mixed case for now, but I'm worried it will be hard to change later. What do you think?
```

## Proceed after mixed-topology recommendation — 2026-10-14

After the recommendation to defer mixed-topology FASTAs/override inputs while
retaining per-contig topology and coordinate metadata internally, the user replied:

```text
Great, thanks. What's next?
```

Recorded as assent to that staging direction, not implementation authorization.

## Read-target defaults accepted — 2026-10-14

Asked whether reads should be analyzed against both the group's reference and
their own sample's observed assembly when available, with independent switches,
separate evidence per target, and ONT/Illumina kept separate:

```text
Yup, sounds right to me.
```

## Preserve gcev review regions as-is — 2026-10-14

Asked whether to retain gcev's automatically selected review regions (BED and
summary JSON) in the initial port or defer the selection layer:

```text
i find the review regions exteremely useful. They work well as is, so let's port them over. We can work on improvements later
```

## Reference-aligned assembly rows accepted — 2026-10-14

Asked whether independently reference-aligned sample rows cover the desired view,
or a joint MSA comparing inserted sequences is needed from the start:

```text
reference-aligned rows sounds good. BAM track or something else?
```

## Assembly mismatch summary and synteny defaults — 2026-10-14

```text
the snp display in the coverage plot is nice though - would be good to see common error regions highlighted. The existing per-sample synteny views remain, but perhaps hidden by default if there's more than one sample. what's this additional synteny track you're discussing? does it handle multiple samples?
```

## Correction: combined assembly BAM plus multisample synteny — 2026-10-14

```text
sorry, we have to backtrack. i said i wanted reference aligned rows rather than a true MSA. that remains true. but, when i said BAM, i meant creating a BAM track with the samples basically treated as reads. this is what we do for the donor alignments, and it matches the approach of mapping all samples to the reference independently. if jbrowse allows a synteny track with multiple alignments to reference in it, it sounds like we should create one of those, too
```

## Sequence-end filtering accepted — 2026-10-14

Asked whether to keep gcev's optional filtering, with complete data retained,
after discussing the 5 kb default and circular sequence boundaries:

```text
keep it, keep it off by default for sure, keep the 5 kb default when it's on, and it shouldn't be hard to just not apply the filter to circular contigs
```

## Filtered track retained; tables accepted; navigation issue requested — 2026-10-14

The proposed external files were complete difference TSVs in reference and observed
coordinates, review-region BEDs/summary JSONs and sample/group identifiers.

```text
sorry - quick note: when we skip the filtering for circular contigs, we should still create the filtered track, just not actually filter. that will be important for assemblies with both linear and circular contigs.

these tables sound fine. clickable navigation will have to be inside the jbrowse version. it can wait, but give it an issue so we get to it soon
```

## Original worksheet feedback

```text
this was pretty good, but i also did some drawing and writing on paper, which informed my overall comments on each part. it's a long prompt, so the most important thing will be making a durable record of the points covered for later reference. you'll also need to refer to gcev and quickalign and the quickalign research to connect these thoughts to what's already been implemented, what needs to be implemented, and the issues we've identified and thought about how to address. please have the opus subagent who made the html take a read only look at your record and at my responses and tell you if it thinks you missed anything. then i'll look through the final record. keep it brief and to the point so i can assess it effectively.

here's the html output:

SCHAV architecture sketch (Opus draft opus-2026-10-12-1): user feedback
Marks and notes are feedback for discussion, not decisions.

Part 1. Which file belongs to what
  NOTE     F3  Expected sequence, FASTA
           note: expected sequence gff should be included, also optional. also, plasmids and amplicons will use expected sequence rather than parent. not sure how this will differ funcitonally yet
  NOTE     F7  Supplied per-base table
           note: this is a good point. scaffolding screws these up. on the very long horizon you could feed these into asat and remap them, but that probably doesn't even deserve an issue. so they're mostly for plasmids and amplicons, which almost never need to be scaffolded.
  NOTE     F8  Donor sequences, FASTA
           note: good question about whole group or single samples. i think this is key, and the answer is whole group. these help define the group. our reference group is either a parent or an expected fasta or both, plus optional associated gffs, plus one optional set of donors. If you have multiple donor files, you have multiple groups, even if you have the same parent. note that donor files are distinct from donor molecules - we allow multifastas. think of this group as equivalent to a transformation. even htough we will use the pipeline for more than checking transformations, this identity definition carries over.
  NOTE     F9  Topology per contig
           note: topology per contig is tricky and might have to be deferred. it is only really important for yeast with a plasmid in them. this wil require discussion
  General: To summarize my thoughts, though they overlap with the above: there are multiple files per sample and multiple samples per ref. Let's define things by input tables. The refs table is one ref per line. each ref line has parent fasta and gff, expected fasta and gff, and donor fasta and gff. not all of these need to be filled. i think we also want a topology column. oh, and in a far future deferred feature we may want to be able to add reference reads (for the parent, of course). I think next is the samples table, and I think it's just two columns: sample and ref. i think we should allow the same sample to go to different refs. Next is the Input files table, which has the file, the type of file, and sample columns. I suppose a fourth column is needed for "sister file" or whatever, for paired reads. Finally, and this must be a topic of discussion, an optional ref contigs or ref seqs file. optional because there are multiple ways to specify topology, including assigning one topology to all sequences in a ref fasta in the refs table. this is something we could potentially autogenerate for users, though maybe that belongs in the interface layer.

Part 2. How the files combine
  KEEP     P1  Compare parent with observed
           note: yes, this is the main thing gcev does currently. we will have to go through the current outputs and decide about each.
  KEEP     P2  Place donors on parent
           note: yes, we will keep the donor placements on both parent and observed
  KEEP     P3  Place donors on observed
           note: definitely keep this
  KEEP     P4  Carry annotations through
           note: gffs carry through. definitely need an issue for adding snpeff (or equivalent) later.
  NOT SURE P5  Convert the supplied per-base table
           note: deferred, in issue.
  KEEP     P6  Count bases from reads
           note: i think, by default, both observed and expected if both are provided. this is a slightly tricky thing we have to talk about - it's easy to have expected with no observed or parent, but we need to think of a way to have observed with neither expected or parent. when you say count, i guess this is distinct from composition? just coverage? definitely by default, regardless of supplied per base input. we can switches to turn almost everything off, though.
  NOTE     O4  Difference table
           note: look back at gcev. we have a version of it. would like it to be navigable in jbrowse somehow. but we will definitely want some stuff saved outside of jbrowse.
  KEEP     X1  Variant calls from reads, assuming a clonal sample
           note: definitely want this, let's start with clair3 for ONT. we will talk about illumina. first functional pipeline might be nanopore only.
  KEEP     X2  Composition from reads, assuming a mixed sample
           note: yes, we explicitly want this. though we also want freebayes, drawn from the deprecated quickalign pr17 branch
  KEEP     X3  Several samples aligned to one reference, as a FASTA track
           note: yeah, i like this one. has to be assemblies. works for amplicons and plasmids, for sure. can consider it for genomes.
  DROP     X4  Reads aligned to donor sequences
           note: we are skipping this for now. alignments to references (parent or expected) and observed (that is, back to the assemblies made from the reads) will be enough, at least for now.
  KEEP     X5  Comparisons that use the expected sequence
           note: as noted above, expected vs. observed will be for plasmids and amplicons out of the gate. mechanically, in first version, basically no difference from parent, i think. three way run should be built/pulled from gcev later - just an issue now
  DROP     X6  Illumina-polisher per-base table
           note: defer, maybe not even in issue
  General: Again, summarizing my thoughts despite overlap:
existing process is nucdiff, one run per requested sample ref pair. this generates the synteny track, the diffs, the summary diffs, etc. we should go through the gcev aoutputs and decide which ones to keep or not. we also want to add a multisample track that aligns observed assemblies to the reference.

next, we align donors to both observed and reference. so, per reference bundles, this is run (n+1) times, where n is the number of samples

reads are associated with samples, and samples can have more than one read file. we should include an option (maybe after first functional version) to align them to their respective samples as well. potentially a lot of BAMs, but there will generally be low read depth when we're doing many samples. here we should look both to gcev and quickalign for alignment displays, including thinking about display tracks and some of the jbrowse display limitations we encountered with gcev, too

next are composition and calls. what's interesting here is that i think we don't need to explicitly distinguish between runs under the clonality vs. mixed population assumption yet (or maybe ever). we just run multiple analyses, each with their respective assumptions. So, starting with ONT reads, we do clair3 calls under the clonal assumption, and we do freebayes calls under the mixed assumption, and we do our composition calculation, which makes no assumption. for illumina, we'll need to find a clonal caller, but we can still use freebayes and the same composition approach as we do for ONT, i believe. here is where we look both to quickalign PR17 and the research and discussions we've had since. and here is where we have to deal with circular topology.

two things i think should be deferred here are comparisons between calls for a sample drawn from different sets of reads.

finally, and probably also deferred at this point, is the tsv stuff - these are per sample tracks.
```

## Follow-up after reviewing the record — 2026-10-13

```text
great, thanks. I'll write notes here as i read through then submit them

- supplying both expected and parent scares me for the first version. we have it in gcev, but we're doing something more complicated here, so it could be a big time sink and we just don't need it yet. the only reason to incorporate it in any form in the first version is if not doing so will block us or overcomplicate things later
- what do you think of my four input tables? correct? baroque? if bad, what alternatives would you suggest?
- thanks for the clarification on p6. i'm still a little confused, but i do want coverage and composition and calls by default. note that we should use the multi-sample coverage summary plot from quickalign here in schav, too.
- the deferred call comparisons deserve an issue like snpeff etc
- actually, make one issue which briefly lists the far-future ideas, even though i said they shouldn't get an issue
- i'll want your thoughts on how we might do observed only
- i'm a little confused about some stuff in the "resolve next" subsection in section 3, we'll have to cover that
- as for the also confirm, sorry about the second deferred thing, i wrote it down elsewhere for myself. my bad just forget it. and "per reference bundles" probably means that there should be one jbrowse bundle per reference, as defined by donor * parent/expected
- we may want html in the future. it's deferred with no issue, i'll bring it up someday if i think we need it.
- ohh, donor and expected could each be combined with parent to define a group - you can get multiple expected from one parent by using different donors. maybe we should omit expected for now and just call "parent" "reference". i know this contradicts earlier sentences in this same prompt. obviously we need to discuss
-  about display - i think you caught the display lessons i was looking for. i think we can defer re-implementing quickalign's display track calculation and generation. object if you think this is a mistake
- i may have more confidence in our research results than you - i think minimap -x sr -B4 and the half rotation plus quarter ownership are almost certainly the way to go, at least for v1. but we can discuss


ok, very nice summary. my comments point to things left to discuss as we build out, i guess, an overall plan for building this complex pipeline. this will need multiple layers of planning before implementation, i think, hopefully you and opus know what to do. i'm a little worried about context windows. how do you propose dividing up and organizing our discussions?
```
