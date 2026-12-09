import assert from 'node:assert/strict';
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import test from 'node:test';
import { assertNoSymlinks, assertPortableConfig, buildBundle, buildConfig, identity, localizeUris, sha256File } from '../../bin/build_jbrowse_bundle.mjs';

function inventory(kind) {
  const group = kind, assemblies = [];
  const assembly = (owner, sample = '') => {
    const key = [owner, owner === 'observed' ? sample : group];
    const directory = `data/assemblies/${owner === 'observed' ? `observed/${sample}` : owner === 'donor' ? 'donors' : 'reference'}`;
    const entry = { meta: { owner_kind: owner, sample, group, assembly_key: key, origin_frame: 'original',
      contigs: [{ seqid: 'shared_contig', length: 10000, topology: kind === 'observed_donor' ? 'circular' : 'linear' }] }, directory, has_annotation: true };
    assemblies.push(entry); return entry;
  };
  const reference = kind !== 'observed_donor' ? assembly('reference') : null;
  const samples = kind === 'compare' ? ['A', 'B', 'C'] : kind === 'observed_donor' ? ['circle_first', 'circle_second'] : [];
  // Completion order differs from assignment order on purpose.
  for (const sample of [...samples].reverse()) assembly('observed', sample);
  assembly('donor');
  const comparisons = kind === 'compare' ? samples.map(sample => ({ meta: { group, sample, query_key: ['observed', sample], reference_key: ['reference', group] }, directory: `data/comparisons/${sample}` })) : [];
  const targets = [...(reference ? [{ target: 'reference', sample: '', assembly_key: ['reference', group] }] : []),
    ...samples.map(sample => ({ target: 'observed', sample, assembly_key: ['observed', sample] }))];
  return { schema_version: 1, group, sample_order: samples, assemblies, comparisons,
    summary: kind === 'compare' ? 'data/comparisons' : null,
    options: { review_regions: true, sequence_end_filter: false },
    donors: targets.map(meta => ({ meta: { group, ...meta }, directory: `data/donors/${meta.target === 'reference' ? 'reference' : `observed/${meta.sample}`}` })) };
}

function visible(config) {
  const view = config.defaultSession.views[0];
  return view.init ? view.init.views.flatMap(v => v.tracks) : view.tracks.map(t => t.configuration);
}

function makeFiles(inv, root) {
  const products = join(root, 'products'), prepared = join(root, 'prepared');
  const write = path => { mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, 'metadata-only unit fixture; no genomic evidence\n'); };
  for (const assembly of inv.assemblies) for (const name of ['sequence.fasta', 'sequence.fasta.fai', 'annotation.source.gff3', 'annotation.gff3.gz', 'annotation.gff3.gz.tbi'])
    write(join(prepared, assembly.directory, name));
  for (const comp of inv.comparisons) {
    const directory = join(products, 'comparisons', comp.meta.sample);
    for (const frame of ['query', 'reference']) for (const filtered of ['', 'filtered.']) for (const type of ['full', 'structural'])
      for (const suffix of ['.vcf.gz', '.vcf.gz.tbi']) write(join(directory, `${frame}.${filtered}${type}${suffix}`));
    for (const filtered of ['', 'filtered.']) for (const suffix of ['.bed.gz', '.bed.gz.tbi']) write(join(directory, `query.${filtered}review_regions${suffix}`));
    write(join(directory, 'alignment.delta'));
  }
  if (inv.summary) for (const name of ['assemblies.bam', 'assemblies.bam.bai', 'assemblies.manifest.tsv']) write(join(products, 'comparisons', name));
  for (const donor of inv.donors) {
    const directory = join(products, 'donors', donor.meta.target === 'reference' ? 'reference' : `observed/${donor.meta.sample}`);
    for (const mode of ['full', 'focused']) for (const suffix of ['.bam', '.bam.bai', '.placements.gff3', '.placements.gff3.gz', '.placements.gff3.gz.tbi', '.placements.tsv']) write(join(directory, mode + suffix));
    for (const name of ['differences.tsv', 'placement_inventory.json', 'alignment_policy.json']) write(join(directory, name));
  }
  return { products, prepared };
}

test('available tracks, owners and opening rules for all three produced groups', () => {
  for (const kind of ['compare', 'reference_donor', 'observed_donor']) {
    const inv = inventory(kind), built = buildConfig(inv), ids = visible(built.config);
    assert.equal(new Set(built.config.assemblies.map(a => a.name)).size, inv.assemblies.length);
    assert.equal(new Set(built.config.tracks.map(t => t.trackId)).size, built.config.tracks.length);
    assert.equal(built.config.configuration.disableAnalytics, true);
    assert(!ids.some(id => built.config.tracks.find(t => t.trackId === id).type === 'VariantTrack'));
    assert(!ids.some(id => id.endsWith('_bam')));
    if (kind === 'compare') {
      assert.equal(built.donorMain, false);
      assert(ids.includes(`${identity(['reference', kind])}_assemblies`));
      assert.equal(built.config.tracks.filter(t => t.type === 'VariantTrack').length, 24);
      const preset = built.presets.find(p => p.name === 'view.observed.A');
      assert(visible(preset.config).includes(`${identity(['observed', 'A'])}_review`));
      assert(visible(preset.config).includes(`${identity(['observed', 'A'])}_annotation`));
      assert(built.multisample);
      assert.equal(built.multisample.defaultSession.views[0].init.tracks.length,
        built.multisample.defaultSession.views[0].init.views.length - 1);
      assert(built.multisample.defaultSession.views[0].init.tracks.flat().every(id => built.config.tracks.find(t => t.trackId === id).adapter.type === 'DeltaAdapter'));
      const filtered = buildConfig({ ...inv, options: { ...inv.options, sequence_end_filter: true } });
      assert(visible(filtered.presets.find(p => p.name === 'view.observed.A').config).includes(`${identity(['observed', 'A'])}_review_filtered`));
    } else {
      assert.equal(built.donorMain, true);
      assert(ids.some(id => id.endsWith('_gff')));
      assert.equal(built.config.tracks.filter(t => t.type === 'SyntenyTrack').length, 0);
      if (kind === 'observed_donor') assert.equal(built.firstAssembly, identity(['observed', 'circle_first']));
    }
    for (const track of built.config.tracks) assert(track.assemblyNames.every(id => built.config.assemblies.some(a => a.name === id)));
  }
  const refGroup = inventory('compare');
  refGroup.sample_order.unshift('read_only_first');
  refGroup.summary = null; refGroup.comparisons = [];
  refGroup.donors = refGroup.donors.filter(d => d.meta.target === 'observed');
  assert.equal(buildConfig(refGroup).firstAssembly, identity(['observed', 'A']));
  const observed = inventory('observed_donor');
  observed.donors = observed.donors.filter(d => d.meta.sample === 'circle_second');
  const firstWithoutEvidence = buildConfig(observed);
  assert.equal(firstWithoutEvidence.firstAssembly, identity(['observed', 'circle_first']));
  assert.match(firstWithoutEvidence.config.defaultSession.views[0].displayName, /no milestone 1 evidence/);
  const singlePair = inventory('compare'); singlePair.comparisons = singlePair.comparisons.slice(0, 1);
  const paired = buildConfig(singlePair);
  assert.equal(paired.config.defaultSession.views[0].type, 'LinearSyntenyView');
  assert(visible(paired.config).includes(`${identity(['reference', 'compare'])}_annotation`));
  const summaryOnly = inventory('compare'); summaryOnly.comparisons = [];
  assert(!buildConfig(summaryOnly).config.tracks.some(t => t.type === 'SyntenyTrack' || t.trackId.includes('_review')));
  const comparisonsOnly = inventory('compare'); comparisonsOnly.summary = null;
  const withoutSummary = buildConfig(comparisonsOnly);
  assert.equal(withoutSummary.config.defaultSession.views[0].type, 'LinearSyntenyView');
  assert.match(withoutSummary.config.defaultSession.views[0].displayName, /^A /);
});

test('portable copies, checksums, Desktop templates and relocation without a browser', () => {
  const root = mkdtempSync(join(process.env.TMPDIR, 'bundle-contract-'));
  const inv = inventory('compare'), { products, prepared } = makeFiles(inv, root);
  const bundle = join(root, 'compare.jbrowse');
  buildBundle(inv, products, prepared, bundle, 'pinned test versions', false);
  const relocated = join(root, 'relocated " bundle.jbrowse');
  cpSync(bundle, relocated, { recursive: true });
  assertNoSymlinks(relocated);
  for (const name of ['config.json', 'view.observed.A.config.json', 'multisample-synteny.candidate.config.json'])
    assertPortableConfig(JSON.parse(readFileSync(join(relocated, name))), relocated);
  const manifest = JSON.parse(readFileSync(join(relocated, 'manifest.json')));
  assert.match(manifest.multisample_synteny, /renders/);
  assert.match(manifest.circular_gff_rendering, /wrapped portion not shown/);
  assert(!readFileSync(join(relocated, 'README.txt'), 'utf8').includes('pending'));
  for (const file of manifest.files) assert.equal(sha256File(join(relocated, file.path)), file.sha256);
  assert(manifest.files.find(f => f.path.endsWith('query.full.vcf.gz')).coordinate_assemblies.some(k => k[0] === 'observed'));
  const result = spawnSync('/bin/bash', [join(relocated, 'resolve-local.sh')], { encoding: 'utf8' });
  assert.equal(result.status, 0, result.stderr);
  const local = JSON.parse(readFileSync(join(relocated, 'relocated " bundle.local.jbrowse')));
  assert(!JSON.stringify(local).includes('__SCHAV_BUNDLE_ROOT__'));
  assert(JSON.stringify(local).includes(relocated.replaceAll('"', '\\"')));
  assert.throws(() => localizeUris({ uri: '/private/source.fasta' }), /nonportable/);
  assert.throws(() => assertPortableConfig({ uri: 'missing.bam' }, relocated), /missing or nonportable/);
});
