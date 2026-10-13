# User architecture feedback — 2026-10-13

Verbatim user message, including the exported Opus worksheet feedback and paper-informed
comments. Preserved by GPT-6 Astra (`gpt-6-astra`). The concise interpretation and source
connections are in [the review record](2026-10-13-architecture-record.md).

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
