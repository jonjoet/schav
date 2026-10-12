# Original Plasmidsaurus deliverables research response

Research date: 2026-10-11. Author: GPT-6.1 Sol (`gpt-6.1-sol`, Fast/priority).
Archived from Paseo agent `2910eab3-aa8c-4717-833b-7b7fcf926206` on 2026-10-12
by GPT-6 Astra (`gpt-6-astra`).

This is the complete final research response retrieved during the handoff-context
audit. The text below is preserved unchanged. It records dated vendor-documentation
research, not a new check of current services or a validated file-format contract.

**Historical recommendations are not current instructions.** In particular, the
later user decision puts automated discovery/import and Benchling integration outside
SCHAV, in SLS or an upstream layer. SCHAV remains an explicit-file Nextflow pipeline.
Use the [maintained synthesis](../2026-10-11-plasmidsaurus-deliverables.md) and
[scope record](../../discussions/sequence-analysis-scope.md) for current decisions.

## Original response

Current official documentation supports three different integration patterns: **genome assemblies plus broadly available reads; plasmid/standard amplicon consensuses plus selected read evidence; and Premium PCR full-length reads for downstream mixture analysis.** Premium PCR does **not** promise a catalogue of haplotypes or minority consensus sequences.

Checked October 11, 2026. This is vendor-documentation research; no local code, files, or downloaded ZIPs were examined. Below, “documented” means an advertised deliverable, **not an unconditional success guarantee**. “Not documented” does not establish that a file is unavailable.

| Service | Technology / preparation | Raw reads and delivery | Assembly / consensus / annotation | Alignment / heterogeneity evidence | QC and human-/machine-readable reports |
|---|---|---|---|---|---|
| **Bacterial WGS** | ONT; optional Illumina hybrid, PE150 | All ONT reads, `.fastq.gz`, dashboard. Exact hybrid short-read inventory unclear | Polished contigs `.fna`; `.gbff/.gbk/.embl`, Bakta `.gff`, protein `.faa`, gene `.ffn`; hybrid adds polished `.fasta` | Reference comparison and variant analysis documented; downloadable BAM/VCF inventory not specified | HTML/PNG assembly report; Sourmash identification TXT; CheckM completeness/contamination. [Technical documentation](https://plasmidsaurus.com/technical-documentation/genome) |
| **Fungal WGS** | Current offerings split into **yeast** and broader **eukaryotic WGS**. ONT; yeast has hybrid option, broader eukaryotic service does not | All ONT reads `.fastq.gz`, dashboard; exact hybrid short-read packaging unclear | Polished `.fasta`, potentially multiple contigs; `.gff`. GenBank not listed | Contig topology graph; BAM, variant/heterogeneity files not documented | HTML, `reads.png`, `stats.tsv`, `busco-short-summary.txt`, `contigs.png`, `contigs.txt`. [Technical documentation](https://plasmidsaurus.com/technical-documentation/genome) |
| **Plasmid** | ONT PromethION P24, R10.4.1/v14; amplification-free | Separate FASTQ ZIP, `.fastq.gz`; **only reads aligning to consensus**, nonaligning reads excluded | Polished circular consensus FASTA; pLannotate GenBank `.gbk`; downloadable interactive HTML map. GFF not listed | Coverage PNG, AB1 nucleotide proportions, per-base TSV with depth/matches/mismatches/indels. BAM/VCF not listed | Results ZIP: virtual gel, histogram, summary TXT including molar/mass composition and estimated *E. coli* contamination; separate summary CSV. [Explicit inventory](https://plasmidsaurus.com/technical-documentation/plasmid) |
| **Standard amplicon — Linear/PCR** | ONT rapid barcoding; fragmentation and reassembly; no documented short-read component | Separate Download Raw FASTQ button, `.fastq.gz`; consensus-aligned reads | One polished linear consensus FASTA/GenBank, feature annotations and HTML map; GFF not listed | AB1, coverage PNG, per-base TSV, customer-reference `comparison-results.tsv`; BAM/VCF not documented | Histogram PNG, summary TXT including concatemer distribution/*E. coli* contamination; email notification and dashboard download. [FAQ inventory](https://plasmidsaurus.com/faq/amplicon) |
| **Premium amplicon — Premium PCR** | ONT native barcoding / end ligation, preserving full-length molecules; no documented short-read component | Separate FASTQ download. Product page describes sample reads; FAQ’s consensus-filter wording creates uncertainty | **One consensus when obtainable**, with FASTA/GenBank/map; complex mixtures can receive no consensus | Consensus-associated evidence as above when generated; no promised separate haplotype/minority assemblies or allele-frequency tables | Virtual gel/histogram; complex mixtures may receive only these plus “raw reads with annotations,” whose annotation format is unspecified. [Product page](https://plasmidsaurus.com/amplicon), [FAQ](https://plasmidsaurus.com/faq/amplicon) |

The inventory above is stronger evidence than example pictures: the vendor explicitly enumerates plasmid filenames and genome/amplicon formats. Product pages also show representative report images, but **I did not establish a publicly accessible complete example results ZIP**. Those illustrations cannot prove ZIP completeness or stable schemas.

**Standard versus Premium amplicon is principally a read-generation distinction.** Standard fragments molecules, so reads cannot reliably preserve linkage across the original full amplicon. Premium ligates adapters to molecule ends. Standard mixtures usually yield either a blended consensus for closely related sequences or the species contributing the most sequencing data; producing an unintended consensus still counts as success. Standard assembly can omit approximately 25 terminal bases. [Amplicon FAQ](https://plasmidsaurus.com/faq/amplicon)

Premium explicitly supports mixed samples, but that does not promise assembly of every component. Its advertised tiers are **up to 3,000/6,000/12,000 reads**, not guaranteed minimum counts or minority-detection limits. Standard Linear/PCR covers 500 bp–25 kb, with a Big purified option extending to 125 kb; Premium covers 100 bp–25 kb. Cleanup is optional, and greater Premium depth is available through Custom Sequencing. [Service specifications](https://plasmidsaurus.com/amplicon)

Crucially, **Genotyping Analysis is a separate service** returning allele counts, variant TSVs and allele sequences. Its FAQ explicitly distinguishes those outputs from Premium PCR’s consensus outputs. Therefore, neither multiple unrelated amplicon assemblies nor phased minority sequences should be assumed for Premium. [Genotyping Analysis FAQ](https://plasmidsaurus.com/faq/genotyping-analysis)

**Bacterial and fungal genome processing differ materially.** Bacterial documentation names Autocycler with Flye, Hifiasm and Plassembler, followed by Bakta. Yeast uses Flye with Augustus/BLAST annotation; broader eukaryotic WGS uses ploidy/genome-size profiling, Hifiasm and funannotate2. Hybrid polishing uses Polypolish. These are documented methods, not assembly-success guarantees. [Genome methods](https://plasmidsaurus.com/technical-documentation/genome)

Bacterial plasmid contigs are commonly recovered, but **plasmid assembly is explicitly not guaranteed**. The genome FAQ also says most fragments under 3 kb are omitted during processing; its wording does not completely agree with the current bacterial method’s shorter read-filter threshold. Small-plasmid recovery is consequently unsafe to assume. No equivalent fungal plasmid-recovery commitment was found. [Genome FAQ](https://plasmidsaurus.com/faq/genome)

“Fungal WGS” should therefore not be treated as one uniform vendor contract: budding/fission yeast up to 20 Mb has its own offering, while examples such as *Fusarium* and *Neurospora* appear under eukaryotic sequencing. The product page limits interactive genome comparison and assembled-contig identification to bacteria, despite the technical inventory mentioning general species identification in fungal reports. The exact fungal taxonomic deliverable remains uncertain. [Genome service page](https://plasmidsaurus.com/genome)

**Reference/intended sequences can be supplied**, with different documented capabilities:

- **Bacteria:** upload a reference for genome comparison. Documentation describes assembly-based large-variant analysis and read-based small variants, explicitly tuned for bacterial isolates rather than mixed-population allele fractions. Annotated references support consequence annotation. [Genome documentation](https://plasmidsaurus.com/technical-documentation/genome)
- **Plasmids:** reference comparisons highlight sequence differences online and report mismatches/protein consequences. [Plasmid service page](https://plasmidsaurus.com/plasmid)
- **Both amplicon services:** customer-supplied references support online comparison and downloadable `comparison-results.tsv`. [Amplicon service page](https://plasmidsaurus.com/amplicon)
- **Fungi:** an equivalent integrated customer-reference comparison workflow is not documented; current interactive genome comparison is bacteria-only. [Genome service page](https://plasmidsaurus.com/genome)

Plasmid sequencing remains a clonal-consensus service: close mixtures may appear as mixed AB1 peaks, distinct species usually produce one dominant consensus, and multimer forms normally yield the monomer consensus. Coverage is not guaranteed. This supports importing heterogeneity evidence, without expanding scope into reconstruction of mixed structural plasmid populations. [Plasmid FAQ](https://plasmidsaurus.com/faq/plasmid)

For integration, official retention policy says processed results remain instantly accessible; larger raw files move into archival storage and are retained indefinitely unless deletion is requested. Download within 45 days is recommended. Older-than-90-day raw ZIP retrieval can require support and roughly 8–16 hours; ordinary thawing typically takes hours. The general mention of BAM/POD5 retention **does not establish those as deliverables for these five services**. [Retention policy](https://plasmidsaurus.com/faq/general)

Genome extraction and bacterial/yeast hybrid sequencing are available options. Larger eukaryotic orders can deliver FASTQ before assemblies, which may take weeks. Failed genome samples still receive raw data and an assembly report, with other files varying. Consequently, importers must support partial deliveries and subsequent additions. [Genome service page](https://plasmidsaurus.com/genome), [Genome FAQ](https://plasmidsaurus.com/faq/genome)

**My product recommendation, based on these findings:** keep vendor-evidence import separate from independent verification, with shared file/provenance handling.

- **Assembly-only verification:** FASTA/GenBank plus intended reference is sufficient to compare the *reported sequence*. It cannot establish minority absence or independent read support.
- **Read-backed verification:** WGS FASTQ supports independent analysis; hybrid reads would add evidence once their inventory is confirmed. Plasmid/standard-PCR FASTQ supports consensus-backed checks but can omit other sample molecules. Premium is the plausible input for mixed amplicon analysis because it preserves linkage, subject to confirming read filtering.
- **Vendor-evidence import:** reports, per-base TSVs, comparison TSVs and annotations are useful without recomputing vendor analysis; preserve them as vendor conclusions.

A small construct-verification package could reasonably cover clonal plasmids and linear amplicons, with explicit topology/end handling. Genome verification and mixed-amplicon analysis have sufficiently different assumptions and evidence requirements to justify separate packages or entry points. Quickalign can retain its alignment-and-basic-tracks role.

The unresolved ZIP questions are concrete: hybrid R1/R2 naming and filtering; Premium’s complete versus consensus-selected read population; the meaning of “raw reads with annotations”; bacterial reference-analysis BAM/VCF exports; fungal taxonomic output; topology metadata; and file presence after failure/reruns. **Real results ZIPs plus their separate raw downloads would resolve packaging and schemas**, while minority-detection guarantees would still require explicit vendor documentation.
