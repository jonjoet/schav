Run `python3 tests/fixtures/make_fixtures.py --out <evidence-dir>/fixtures` in the
utils container. `random.Random(20261022)` draws bases in A/C/G/T order. Inputs
are at most 18,120 bases per assembly. C uses the reference's exact file path;
the circles share bytes/path while retaining distinct sample identities.

`expected.json` schema version 1 records seed, coordinate conventions, the known
SNP/120 bp insertion and both boundary assertions, donor intervals, circular
feature/order and expected job/group counts. The recipe rejects insertion seeds
with ambiguous boundary bases. `run.yaml` uses table-relative filenames.

M2 `make_read_fixtures.py` modes: `frames` generates arithmetic lengths
1/2/3/10/11/4096; `native` generates handcrafted SAM with predeclared source-derived
truth; `mapper` prepares seed-20261028 ONT/Illumina circles/linear inputs without
mapping. `ont_simple` boundary blocks have two reference reads and one with both
neighbor substitutions; `ont_long` separately contains 3500/4096/5000/9000-base reads.

`--kind capstone` combines those inputs with shared circular reference/own
targets, reference-only reads, two observed-only coordinate targets and M1
coexistence. Expected scheduling: 12 logical read jobs, 21 frame mappings and
5 logical target preparations. Shared reference/own keeps its default-on identical
M1 comparison; coexist retains the known M1 SNP. Only the authorized single phase 4
capstone evaluates mapping and passage/clipping behavior using retained frame
counts/BAMs. Native exact count truth remains independent through SAM.
