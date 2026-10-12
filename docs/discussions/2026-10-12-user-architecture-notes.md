# User architecture notes — primary conversation excerpts

Preserved 2026-10-12 by GPT-6 Astra (`gpt-6-astra`) before requested compaction.
These are verbatim substantive user messages from the design continuation after
the initial handoff, with editorial section labels outside the quoted blocks.
Trailing whitespace is normalized; wording and spelling are retained.
They are not an assistant-generated requirements specification. Later messages
can revise earlier preferences; the maintained interpretation and reasoning are in
[the scope record](sequence-analysis-scope.md). See the
[continuation handoff](../handoffs/2026-10-12-design-continuation.md) for current state.

## Initial workflow and responses to the four architecture questions

```text
i'll respond to the four choices you presented, but let me first say that I think we need to recreate a subset of current gcev's functionality first: parent vs. observed with the donor sequences option. we need to discuss more detail before moving forward, but that's the general shape. this is the part of gcev that's currently being used. one question i'll have after you've read my responses is what we can build  up piece by piece, according to what we need, vs. what has to be isntituted from the beginning to work properly.

choices responses
1. don't put too much stock in the package name; it was a backronym after all. but validation is certainly a goal. i am not super eager for this package to give verdicts, at least not yet. i want first to present evidence in a convenient and clear way, which we've been doing successfully with jbrowse bundles. tell me if i'm wrong, but i see two overarching modes, which are joined in this package because their constituent operations are highly overlapping: validation, i.e. checking that you made what you wanted to make, and heterogeneity analysis, just comparing reads that are expected to be from a mixed population to the relevant reference. the former, validation, can include a hetereogeneity component: we can, say, call variants under the clonality assumption with clair3 and also present composition analysis under the heterogeneity assumption, allowing the user to see both and assess whether their colony is effectively clonal or not. does this all make sense to you?
2. yes. and i don't want to build plasmidsaurus into the core pipeline, as should be noted in the plannind docs. a key step in this conversation is assigning the plasmidsaurus data to general categories we might want to include and building around that. plasmidsaurus specific imports should probably go elsewhere, or at least be in an example configuration that can be changed
3. refer to gcev. i think it's still a good, if overly complicated, model. this is where i need to know what can be built piecemeal vs. has to be architected from the start. I would start with a generic reference vs. observed, then add the parent vs expected distinction later. let's talk about coordinate handling soon.
4. yes, let's not build the pipeline around these specific ideas, but around general sequence analysis tasks. we can then figure out how and if to add specific modes to the pipeline, vs. the higher level interface i have planned/am dreaming of
```

## Browser scope, multi-sample inputs, reference roles and worksheet request

```text
your last question there brings me to a request: let's leave the igv reports out for now, along with the more general html summaries that are also in gcev.

we want to preserve the central synteny view and difference tracks of gcev, while adding additional tracks and tables. given how little compute it takes to align donors, i think the current alignment to both parent and observed makes sense as the default, but i think i want these things to be individually choosable. what's the best way for you to give me a list of all possible inputs that i can then map to operations and outputs? is there some standard software engineering process we can follow? some tool that will make a drawing interpretable to you?

now breaking down plasmidsaurus files that we could use so we can think about how to include them:

- fasta, gff, fastq: obviously not new, but i forgot to say before that we need to allow multiple samples per reference in schav, as we do in quickalign. i think we can keep it to one bundle per parent or expected (which makes me realize we should probably include that distinction from the beginning after all, and probably also think about the architecture of a run with both parent and expected. we may even need an observed-only version). i like the design of quickalign, with a yaml pointing to tables for each input type. a fasta multi-align track relative to parent/expected makes sense at least for amplicon and plasmid (though we should still think generically). i'll also note that ASAT outputs replace plasmidsaurus fastas and gffs. i don't currently see a reason to put them next to each other
- per base tsv from standard amplicon, premium amplicon, and plasmid service: this should be a track. we'll  use plasmidsaurus's table as a starting point and decide what we want to include and how to convert as necessary. e.g., do we want to use coverage data from this tsv
- for genome data, we mostly just want the fasta and gff. I don't see a use for the busco output summary etc. there is a yaml file in these that includes the topology, but hopefully that's also in the gffs? something to settle later, and we should always allow a per-contig topology override.
- the illumina polished genomes have what seems to be a per-base tsv that must be output by the polisher. i don't think we need that in v1 :-). but keep it in mind for now, and we'll probably write an issue talking about it when we get to that point

ok, i think that's everything we need for the next turn. as i asked earlier in this prompt, how can i map inputs to processes and outputs for you? is there some method that lends itself to like an html i can annotate? let me know before writing anything
```

## Authorization to try the proposed local worksheet

The assistant proposed a local HTML worksheet with editable inventories, relationships,
notes, discussion statuses and JSON export/import. The user replied:

```text
let's try your way first and see how i do
```

The worksheet was delivered, and the user asked for its exact path. The supplied path:

`/home/qbk/qbk-code/schav/docs/worksheets/architecture.html`

No edited worksheet was returned before this preservation step. This source file
does not imply that the user approved every seeded proposal in the worksheet.

## Compaction preparation request

```text
great. now please make sure that everything is ready for me to compact and you to be able to reference what we've done so far so we can recover anything lost in compaction
```
