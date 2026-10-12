# Plasmidsaurus evidence for sequence verification

Vendor research checked 2026-10-11; discussion additions through 2026-10-12.
Research: GPT-6.1 Sol (`gpt-6.1-sol`, Fast/priority). Synthesis and key-source checks:
GPT-6 Astra (`gpt-6-astra`).

These are documented deliverables, not unconditional sequencing-success guarantees.
No complete example result ZIP was inspected. A format absent from a public inventory
is not proven unavailable. Service descriptions may change after the research date.

The [complete original research response](sources/2026-10-11-plasmidsaurus-research-agent.md)
preserves the detailed inventory and dated software/service descriptions. Its early
package recommendations are historical; the scope record governs current boundaries.

## Service comparison

| Service | Documented sequence and supporting outputs | Consequence for analysis |
| --- | --- | --- |
| Bacterial WGS | All raw ONT FASTQ; polished contigs, GenBank/EMBL, Bakta GFF, protein/gene FASTA; identification and assembly reports; bacterial reference comparison. Optional Illumina hybrid polishing. | Can supply reads and assembly independently. Exact hybrid-read packaging and exported reference-analysis BAM/VCF remain unresolved. [Genome documentation](https://plasmidsaurus.com/technical-documentation/genome) |
| Fungal WGS | Separate yeast and broader eukaryotic offerings; all ONT FASTQ, polished FASTA, GFF, HTML, metrics TSV, BUSCO summary and contig graph/metrics. Yeast offers hybrid sequencing; broader eukaryotic service does not currently list it. | Do not assume a single fungal service contract or bacterial output inventory. [Genome documentation](https://plasmidsaurus.com/technical-documentation/genome) |
| Plasmid | Circular consensus FASTA/GenBank, pLannotate HTML map, coverage and length plots, AB1, per-base TSV, summary TXT/CSV; separate FASTQ ZIP. | FASTQ explicitly excludes reads not aligning to the consensus. TSV includes depth, nucleotide calls and indel information. [Plasmid documentation](https://plasmidsaurus.com/technical-documentation/plasmid) |
| Standard amplicon, Linear/PCR | One linear consensus FASTA/GenBank, annotation map, AB1, coverage, per-base TSV, reference-comparison TSV and separate consensus-aligned FASTQ. | Rapid barcoding fragments the input. Mixtures can produce a blended or dominant-species consensus; terminal sequence can be missing. [Amplicon FAQ](https://plasmidsaurus.com/faq/amplicon) |
| Premium amplicon, Premium PCR | End-ligation preparation preserves full-length reads; FASTQ and one consensus with associated files when obtainable. Complex mixtures may have no consensus. | Supports sequencing mixtures, but does not promise separate minority/haplotype consensuses. Read-filtering wording is ambiguous. [Service page](https://plasmidsaurus.com/amplicon), [FAQ](https://plasmidsaurus.com/faq/amplicon) |

Premium's listed depth tiers are **up to** 3,000/6,000/12,000 reads, not stated
minority-detection guarantees. The service page describes sample reads, whereas the
shared FAQ describes consensus-aligned FASTQ; the public wording does not settle
the population returned for every Premium outcome.
[Amplicon FAQ](https://plasmidsaurus.com/faq/amplicon)

Bacterial plasmid recovery is not guaranteed. The genome FAQ's size-filter wording
and the technical bacterial pipeline's thresholds are not fully consistent; do not
infer reliable small-plasmid recovery from a genome order.
[Genome FAQ](https://plasmidsaurus.com/faq/genome)

Customer-reference comparisons are described for bacteria, plasmids and both amplicon
services; an equivalent fungal workflow was not established. Bacterial comparison
is described for isolates, not mixed-population frequency estimation.
[Genome documentation](https://plasmidsaurus.com/technical-documentation/genome),
[plasmid service](https://plasmidsaurus.com/plasmid),
[amplicon service](https://plasmidsaurus.com/amplicon)

## Additional genotyping service

Genotyping Analysis is distinct from Premium PCR. It supplies allele FASTA, count
tables and variant TSVs. The FAQ describes merging some low-frequency sequences
into major alleles and rescaling reported frequencies to 100%; its 5%/10% threshold
wording is inconsistent. These are processed allele estimates, not interchangeable
with unadjusted per-base observations. Exact thresholds need clarification before
using them as a contract. This service was discovered during research, not selected
for pipeline support.
[Genotyping FAQ](https://plasmidsaurus.com/faq/genotyping-analysis)

A related 2026-10-12 side discussion found that the genotyping pipeline reports
PCR recombinant chimeras as ordinary alleles rather than flagging them as artifacts.
If this separate service is later supported, reported alleles alone should not be
treated as proof of pre-PCR sample components. This is a preserved research finding,
not a newly verified service contract.
[PCR-recombination technical note](https://plasmidsaurus.com/technical-note/pcr-mediated-recombination)

## Vendor counts and disclosed methods

The user prefers the per-base TSV over AB1 as the source of vendor numerical evidence
and generally trusts Plasmidsaurus's bioinformatics. Treat it as usable evidence with
provenance; do not require recalculation as a prerequisite to accepting vendor data.

**User clarification, 2026-10-12:** the pipeline must also retain its own per-base
calculation capability, including for samples without a vendor TSV. Vendor TSV inclusion
and our own calculations should be independently controlled options. Either can be
enabled alone, and both can be output side by side with their sources distinguished.
Using vendor data therefore does not imply disabling or omitting our calculations.
Exact parameter names, defaults and presentation remain to be designed.

The plasmid AB1 represents aligned-base observations, not an independent measurement.
The checked documentation describes the core workflow as proprietary, names
pLannotate, and does not establish exact alignment, circular counting or denominator
rules. Those details become relevant if a consequential discrepancy arises, especially
around indels or circular boundaries. Undisclosed rules establish neither correctness
nor incorrectness. The TSV is preferable to extracting numbers from trace heights.
[Plasmid documentation](https://plasmidsaurus.com/technical-documentation/plasmid)

Genome documentation names much of its software stack. The checked plasmid and
amplicon descriptions do not identify their core assembly/polishing packages.
Do not assume the disclosed genome methods also power plasmid or amplicon products.
[Genome documentation](https://plasmidsaurus.com/technical-documentation/genome),
[plasmid documentation](https://plasmidsaurus.com/technical-documentation/plasmid),
[amplicon FAQ](https://plasmidsaurus.com/faq/amplicon)

## Implications for our pipeline discussion

These are design inferences, not vendor guarantees:

- Assembly-only analysis compares the reported sequence; it does not establish
  absence of minority sequences or independent read support.
- Reanalysis of consensus-selected reads cannot recover excluded sequences. Record
  the supplied read population rather than treating all FASTQ inputs as equivalent.
- Vendor per-base data are in the vendor consensus frame. Preserve that frame when
  comparing with an intended reference; any coordinate conversion needs its own contract.
- Vendor evidence and our calculations can both be useful. Their independence and
  ability to appear side by side are established user directions; file schemas and
  the treatment of differences between the two remain open design questions.

The initial research agent suggested separating vendor import/review from independent
verification. The user's later clarification fixes the operational boundary more
specifically: **automated Plasmidsaurus discovery/import and Benchling interaction live
in SLS or an automation repo above SLS and this Nextflow pipeline.** This pipeline
receives explicitly declared files. It does not acquire an automated vendor importer.
See the [scope record](../discussions/sequence-analysis-scope.md).

## General evidence categories — design discussion, 2026-10-12

The user subsequently clarified that **Plasmidsaurus must not be built into SCHAV's
core**. Its deliverables should inform general evidence categories. Vendor-specific
imports should probably live elsewhere or in a changeable example configuration;
the precise adapter location and file schemas remain open. This narrows the earlier
possibility of service-specific parsing inside the core without changing the
independence of supplied vendor evidence and SCHAV's own calculations.

The following mapping is a proposal by GPT-6 Astra (`gpt-6-astra`), derived from
the dated inventory above, not a new vendor check or an approved support list:

| Supplied material | General category proposed for SCHAV | Meaning to preserve |
| --- | --- | --- |
| Consensus/assembly FASTA; sequence and features in GenBank/GFF | Observed sequences and sequence-owned annotations | Which exact sequence owns the features; topology where known. |
| FASTQ | Read sets | Technology, sample association and known selection/preparation history; unknown filtering remains unknown. |
| Per-base TSV | Externally supplied positional numerical evidence | Owning consensus, counts/fractions/indel definitions and denominators where supplied; retain original data and unknowns. |
| Reference-comparison TSV or other difference outputs | Externally supplied comparison evidence | Both compared sequences, direction, coordinates and method where known. |
| Summary tables, QC metrics, plots and HTML reports | Supporting metrics and attachments | Source and scope; availability does not imply an obligation to parse every report into the core. |

An adapter could map an external format to a supported generic representation;
example configuration might suffice where column mapping is simple. Neither
approach authorizes guessing missing count semantics or projecting coordinates
without a defined correspondence. Externally supplied numerical evidence remains
usable alone, alongside calculated evidence, or omitted independently. Actual
schemas require representative files before specification.

### Later user priorities for the worksheet

These are user directions and user-reported observations, not a fresh vendor survey:

- Treat ASAT FASTA/GFF as replacements for the corresponding vendor files in the
  current workflow; no current need for side-by-side versions of those assemblies.
- Make plasmid/amplicon per-base TSV evidence into tracks. Inspect real tables before
  selecting fields or deciding whether their depth supplies a coverage track.
- For genomes, concentrate on FASTA/GFF; BUSCO and similar summaries have no current
  use. This narrows the earlier candidate metrics/attachments category above.
- The user reports topology in a delivery YAML. Its availability in GFF is still
  an open question. Always permit explicit per-contig topology overrides.
- Illumina-polished genome deliveries appear to contain a polisher per-base TSV.
  Its producer/schema are unverified; support is outside v1, with a possible future
  issue rather than an implementation or issue-creation request now.

## Delivery details for the upstream automation discussion

Larger eukaryotic runs can deliver reads before assemblies. Failed genome runs can
still supply raw reads and a report, with other products varying. Therefore a future
automation layer may need to handle partial deliveries and later additions.
[Genome service](https://plasmidsaurus.com/genome),
[genome FAQ](https://plasmidsaurus.com/faq/genome)

The general policy recommends downloading within 45 days. Raw data can move to archival
storage, and older ZIP retrieval can require support; processed results remain accessible.
Generic mentions of BAM/POD5 retention do not establish those formats as deliverables
for all five services.
[General FAQ](https://plasmidsaurus.com/faq/general)

## Unresolved file contracts

Representative results and separate raw downloads would help establish:

- Hybrid R1/R2 contents, naming and filtering.
- Premium's complete versus consensus-selected read population, including no-consensus
  cases and the meaning of "raw reads with annotations."
- Exported bacterial reference-analysis BAM/VCF availability.
- Fungal identification output and topology metadata.
- Exact TSV columns, coordinate conventions and presence after failure or reruns.

Example packages can settle packaging and schemas; they cannot by themselves establish
a general biological sensitivity guarantee or every internal counting rule.

Paseo research agent: `2910eab3-aa8c-4717-833b-7b7fcf926206`.
Related 2026-10-12 side discussions: `79495927-27cf-4ed4-b3a0-b269e41a5428`
(software disclosure) and `2567f992-fcc2-4d00-bcf2-e0043660e3e1` (TSV/counts).
Their substantive findings are preserved above so these session IDs are not required
to understand the record.
