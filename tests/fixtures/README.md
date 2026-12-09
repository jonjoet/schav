Run `python3 tests/fixtures/make_fixtures.py --out <evidence-dir>/fixtures` in the
utils container. `random.Random(20261022)` draws bases in A/C/G/T order. Inputs
are at most 18,120 bases per assembly. C uses the reference's exact file path;
the circles share bytes/path while retaining distinct sample identities.

`expected.json` schema version 1 records seed, coordinate conventions, the known
SNP/120 bp insertion and both boundary assertions, donor intervals, circular
feature/order and expected job/group counts. The recipe rejects insertion seeds
with ambiguous boundary bases. `run.yaml` uses table-relative filenames.
