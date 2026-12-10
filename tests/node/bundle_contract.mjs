import assert from 'node:assert/strict';
import { existsSync, lstatSync, mkdirSync, mkdtempSync, readFileSync, readlinkSync, readdirSync, realpathSync, symlinkSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import test from 'node:test';
import { assertNoSymlinks, assertPortableConfig, assertResolvedLinks, buildBundle, buildConfig, identity, linkFile, localizeUris, sha256File } from '../../bin/build_jbrowse_bundle.mjs';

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

function readInventory(observedOnly = false, rotated = false) {
  const inv = inventory(observedOnly ? 'observed_donor' : 'compare');
  inv.comparisons = []; inv.summary = null; inv.donors = [];
  inv.assemblies = inv.assemblies.filter(a => a.meta.owner_kind !== 'donor');
  inv.options.bundle_rotated_reads = rotated;
  inv.reads = [];
  for (const [index, sample] of inv.sample_order.entries()) for (const input of (index === 0 ? ['ont', 'paired'] : ['single'])) {
    const key = observedOnly ? ['observed', sample] : ['reference', inv.group];
    const original = inv.assemblies.find(a => JSON.stringify(a.meta.assembly_key) === JSON.stringify(key));
    inv.reads.push({ meta: { group: inv.group, sample, read_input: input, technology: input === 'ont' ? 'ont' : 'illumina',
      target: observedOnly ? 'observed' : 'reference', assembly_key: key, coordinate_assembly: JSON.stringify(key), contigs: original.meta.contigs },
      directory: `data/reads/${sample}/${input}/${observedOnly ? 'observed' : 'reference'}`, enabled_consumers: ['read_coverage', 'read_composition'],
      frames: ['original', 'rotated'], metrics: Object.fromEntries(['depth', 'A', 'C', 'G', 'T', 'ref', 'nonref'].map(metric => [metric, { status: 'available' }])),
      coverage_policy: { exclude_flags: 1796 }, composition_policy: { denominator: 'A+C+G+T' } });
  }
  if (rotated) {
    const owners = new Map(inv.reads.map(r => [JSON.stringify(r.meta.assembly_key), r]));
    for (const read of owners.values()) {
      const key = ['rotated', read.meta.assembly_key];
      inv.assemblies.push({ meta: { owner_kind: 'rotated', group: inv.group, sample: observedOnly ? read.meta.sample : '',
        target: read.meta.target, assembly_key: key, origin_frame: 'rotated', contigs: read.meta.contigs },
        directory: `data/assemblies/rotated/${observedOnly ? 'observed/' + read.meta.sample : 'reference'}`, has_annotation: false });
    }
  }
  return inv;
}

function makeFiles(inv, root) {
  const products = join(root, 'products'), prepared = join(root, 'prepared');
  const modes = inv.options.sequence_end_filter ? ['', 'filtered.'] : [''];
  const write = path => { mkdirSync(dirname(path), { recursive: true }); writeFileSync(path, 'metadata-only unit fixture; no genomic evidence\n'); };
  for (const assembly of inv.assemblies) for (const name of ['sequence.fasta', 'sequence.fasta.fai', ...(assembly.has_annotation ? ['annotation.source.gff3', 'annotation.gff3.gz', 'annotation.gff3.gz.tbi'] : [])])
    write(join(prepared, assembly.directory, name));
  for (const comp of inv.comparisons) {
    const directory = join(products, 'comparisons', comp.meta.sample);
    for (const frame of ['query', 'reference']) for (const filtered of modes) for (const type of ['full', 'structural'])
      for (const suffix of ['.vcf.gz', '.vcf.gz.tbi']) write(join(directory, `${frame}.${filtered}${type}${suffix}`));
    if (inv.options.review_regions) for (const filtered of modes)
      for (const name of ['review_regions.bed', 'review_regions.bed.gz', 'review_regions.bed.gz.tbi', 'review_summary.json'])
        write(join(directory, `query.${filtered}${name}`));
    write(join(directory, 'alignment.delta'));
  }
  if (inv.summary) for (const name of ['assemblies.bam', 'assemblies.bam.bai', 'assemblies.manifest.tsv']) write(join(products, 'comparisons', name));
  for (const donor of inv.donors) {
    const directory = join(products, 'donors', donor.meta.target === 'reference' ? 'reference' : `observed/${donor.meta.sample}`);
    for (const mode of ['full', 'focused']) for (const suffix of ['.bam', '.bam.bai', '.placements.gff3', '.placements.gff3.gz', '.placements.gff3.gz.tbi', '.placements.tsv']) write(join(directory, mode + suffix));
    for (const name of ['differences.tsv', 'placement_inventory.json', 'alignment_policy.json']) write(join(directory, name));
  }
  for (const read of inv.reads || []) {
    const directory = join(products, 'reads', read.meta.sample, read.meta.read_input, read.meta.target);
    for (const name of ['original.bam', 'original.bam.bai', 'frames.tsv', 'read_evidence.json', 'coverage.bw',
      'composition.counts.tsv.gz', 'composition.counts.tsv.gz.tbi', ...['depth', 'A', 'C', 'G', 'T', 'ref', 'nonref'].map(metric => `composition.${metric}.bw`),
      'rotated.bam', 'rotated.bam.bai', 'rotated.fasta', 'rotated.fasta.fai', 'unrequested.file']) write(join(directory, name));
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
      assert.equal(built.config.tracks.filter(t => t.type === 'VariantTrack').length, 12);
      const preset = built.presets.find(p => p.name === 'view.observed.A');
      assert(visible(preset.config).includes(`${identity(['observed', 'A'])}_review`));
      assert(visible(preset.config).includes(`${identity(['observed', 'A'])}_annotation`));
      assert(built.multisample);
      assert.equal(built.multisample.defaultSession.views[0].init.tracks.length,
        built.multisample.defaultSession.views[0].init.views.length - 1);
      assert(built.multisample.defaultSession.views[0].init.tracks.flat().every(id => built.config.tracks.find(t => t.trackId === id).adapter.type === 'DeltaAdapter'));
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
  assert.match(firstWithoutEvidence.config.defaultSession.views[0].displayName, /no selected evidence/);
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

function assertClosedVariants(config) {
  const tracks = new Map(config.tracks.map(track => [track.trackId, track]));
  for (const view of config.defaultSession.views) {
    const ids = view.init ? [...view.init.views.flatMap(row => row.tracks), ...view.init.tracks.flat()]
      : view.tracks.map(track => track.configuration);
    for (const id of ids) {
      assert(tracks.has(id), `unregistered session track ${id}`);
      assert.notEqual(tracks.get(id).type, 'VariantTrack', `open VCF track ${id}`);
    }
  }
}

const isReview = id => /_review(_filtered)?$/.test(id);

test('end companions, adapters and portable sessions follow the filter switch', () => {
  for (const enabled of [false, true]) {
    const root = mkdtempSync(join(process.env.TMPDIR, `end-filter-${enabled}-`));
    const inv = inventory('compare');
    inv.options.sequence_end_filter = enabled;
    const { products, prepared } = makeFiles(inv, root), bundle = join(root, 'compare.jbrowse');
    buildBundle(inv, products, prepared, bundle, 'pinned test versions', false);
    const manifest = JSON.parse(readFileSync(join(bundle, 'manifest.json')));
    const payloads = new Map(manifest.files.map(file => [file.path, file]));
    if (!enabled) assert(!manifest.files.some(file => file.path.includes('.filtered.')));

    const readConfig = name => JSON.parse(readFileSync(join(bundle, name)));
    for (const name of readdirSync(bundle).filter(name => /config\.json$|\.template\.jbrowse$/.test(name))) {
      const config = readConfig(name);
      const desktop = name.endsWith('.template.jbrowse');
      const pathKey = desktop ? 'localPath' : 'uri';
      const prefix = desktop ? '__SCHAV_BUNDLE_ROOT__/' : '';
      if (!desktop) assertPortableConfig(config, bundle);
      assertClosedVariants(config);
      assert.equal(config.tracks.filter(track => track.type === 'VariantTrack').length, enabled ? 24 : 12);
      assert.equal(config.tracks.filter(track => isReview(track.trackId)).length, enabled ? 6 : 3);
      const byId = new Map(config.tracks.map(track => [track.trackId, track]));
      function checkTrack(id, owner, adapterType, locationKey, path) {
        const track = byId.get(id);
        assert(track, `missing ${name} track ${id}`);
        assert.deepEqual(track.assemblyNames, [identity(owner)]);
        assert.equal(track.adapter.type, adapterType);
        assert.equal(track.adapter[locationKey][pathKey], prefix + path);
        assert.equal(track.adapter.index.location[pathKey], prefix + path + '.tbi');
        for (const filename of [path, path + '.tbi']) {
          const payload = payloads.get(filename);
          assert(payload, `missing manifest entry ${filename}`);
          assert.deepEqual(payload.coordinate_assemblies, [owner]);
          assert(existsSync(join(bundle, filename)));
        }
      }
      for (const sample of ['A', 'B', 'C']) {
        const directory = `data/comparisons/${sample}`;
        const query = ['observed', sample];
        if (!enabled) assert(!readdirSync(join(bundle, directory)).some(file => file.includes('.filtered.')));
        for (const filtered of (enabled ? [false, true] : [false])) {
          const tag = filtered ? 'filtered.' : '';
          for (const [frame, owner] of [['query', query], ['reference', ['reference', 'compare']]]) {
            for (const [partition, structural] of [['full', false], ['structural', true]]) {
              checkTrack(identity(['differences', 'compare', sample, frame, filtered, structural]), owner,
                'VcfTabixAdapter', 'vcfGzLocation', `${directory}/${frame}.${tag}${partition}.vcf.gz`);
            }
          }
          checkTrack(`${identity(query)}_review${filtered ? '_filtered' : ''}`, query,
            'BedTabixAdapter', 'bedGzLocation', `${directory}/query.${tag}review_regions.bed.gz`);
        }
      }
      const expectedReview = `${identity(['observed', 'A'])}_review${enabled ? '_filtered' : ''}`;
      if (name.startsWith('view.observed.A.')) assert.deepEqual(visible(config).filter(isReview), [expectedReview]);
      if (name.startsWith('view.synteny.A.')) {
        const rows = config.defaultSession.views[0].init.views;
        assert.equal(rows[1].assembly, identity(['observed', 'A']));
        assert.deepEqual(rows[1].tracks.filter(isReview), [expectedReview]);
        assert.deepEqual(rows[0].tracks.filter(isReview), []);
      }
    }

    inv.options.review_regions = false;
    const built = buildConfig(inv);
    assert(!built.config.tracks.some(track => isReview(track.trackId)));
    assert.equal(built.config.tracks.filter(track => track.type === 'VariantTrack').length, enabled ? 24 : 12);
    for (const config of [built.config, ...built.presets.map(preset => preset.config), built.multisample]) {
      assertClosedVariants(config);
      assert(!visible(config).some(isReview));
    }
  }
});

test('focused donors open alongside reads only without comparisons and assembly summary', () => {
  const inv = inventory('compare');
  inv.reads = readInventory().reads;
  inv.comparisons = []; inv.summary = null;
  const focused = `${identity(['donors', inv.group, 'reference', '', 'focused'])}_gff`;
  const built = buildConfig(inv), ids = visible(built.config);
  assert.equal(built.donorMain, true);
  assert(ids.includes(focused));
  assert(ids.includes(`${identity(['reference', inv.group])}_annotation`));
  assert(ids.includes(identity(['read_coverage', inv.group, ['reference', inv.group]])));
  assert(!ids.some(id => id.endsWith('_bam')));
  for (const overrides of [{ summary: 'data/comparisons' }, { comparisons: inventory('compare').comparisons }]) {
    const other = buildConfig({ ...inv, ...overrides });
    assert.equal(other.donorMain, false);
    assert(!visible(other.config).includes(focused));
  }
});

test('portable copies, checksums, Desktop templates and relocation without a browser', () => {
  const root = mkdtempSync(join(process.env.TMPDIR, 'bundle-contract-'));
  const inv = inventory('compare'), { products, prepared } = makeFiles(inv, root);
  const bundle = join(root, 'compare.jbrowse');
  buildBundle(inv, products, prepared, bundle, 'pinned test versions', false);
  const relocated = join(root, 'relocated " bundle.jbrowse');
  const copied = spawnSync('cp', ['-RL', bundle, relocated], { encoding: 'utf8' });
  assert.equal(copied.status, 0, copied.stderr);
  assertNoSymlinks(relocated);
  for (const name of ['config.json', 'view.observed.A.config.json', 'multisample-synteny.candidate.config.json'])
    assertPortableConfig(JSON.parse(readFileSync(join(relocated, name))), relocated);
  const manifest = JSON.parse(readFileSync(join(relocated, 'manifest.json')));
  assert.match(manifest.multisample_synteny, /native reference-aligned/);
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

test('read coverage ownership, opening defaults and composition order', () => {
  for (const observedOnly of [false, true]) {
    const inv = readInventory(observedOnly), built = buildConfig(inv), ids = visible(built.config);
    const overlays = built.config.tracks.filter(t => t.metadata?.evidence === 'read coverage');
    assert.equal(overlays.length, observedOnly ? 2 : 1);
    assert.equal(built.firstAssembly, identity(observedOnly ? ['observed', inv.sample_order[0]] : ['reference', inv.group]));
    assert.equal(built.config.defaultSession.views[0].type, 'LinearGenomeView');
    assert(ids.some(id => overlays.some(t => t.trackId === id)) && ids.some(id => id.endsWith('_annotation')));
    for (const overlay of overlays) {
      assert.equal(overlay.displays[0].defaultRendering, 'multiline');
      assert.equal(overlay.displays[0].scaleType, 'linear');
      const sources = overlay.adapter.subadapters;
      assert.equal(new Set(sources.map(s => s.color)).size, sources.length);
      if (observedOnly) {
        const sample = inv.assemblies.find(a => identity(a.meta.assembly_key) === overlay.assemblyNames[0]).meta.sample;
        assert(sources.every(s => s.name.startsWith(`${sample} / `)));
      } else assert.equal(sources.length, 4);
    }
    const detail = built.config.tracks.filter(t => t.metadata?.evidence === 'read composition' || t.metadata?.evidence === 'read alignments');
    assert(detail.every(t => !ids.includes(t.trackId)));
    assert(detail.filter(t => t.type === 'AlignmentsTrack').every(t => t.metadata.record_filter.includes('complete mapper')));
    for (const read of inv.reads) {
      const composition = detail.filter(t => t.metadata.evidence === 'read composition' && t.metadata.sample === read.meta.sample && t.metadata.read_input === read.meta.read_input);
      assert(composition[0].name.includes('ref/nonref'));
      assert(composition[1].name.includes('A/C/G/T'));
      assert(composition[2].name.includes('ACGT supporting depth'));
      assert(composition.every(t => t.metadata.missing_values.includes('gaps') && t.metadata.origin_frame === 'original'));
    }
    const undefinedRead = inv.reads[0];
    for (const metric of ['ref', 'nonref']) undefinedRead.metrics[metric].status = 'unavailable';
    assert(!buildConfig(inv).config.tracks.some(t => t.metadata?.read_input === undefinedRead.meta.read_input && t.metadata?.sample === undefinedRead.meta.sample && t.name.includes('ref/nonref')));
  }
});

test('rotated option links exact read assets with separate coordinates', () => {
  for (const rotated of [false, true]) {
    const root = mkdtempSync(join(process.env.TMPDIR, 'read-bundle-'));
    const inv = readInventory(true, rotated), paths = makeFiles(inv, root), bundle = join(root, 'reads.jbrowse');
    const built = buildBundle(inv, paths.products, paths.prepared, bundle, 'pinned test versions', false);
    const manifest = JSON.parse(readFileSync(join(bundle, 'manifest.json')));
    assertResolvedLinks(bundle); assertPortableConfig(built.config, bundle);
    assert.equal(manifest.bundle_rotated_reads, rotated);
    assert(!manifest.files.some(f => f.path.endsWith('unrequested.file')));
    assert(!manifest.files.some(f => f.path.endsWith('rotated.fasta')));
    assert.equal(manifest.files.some(f => f.path.endsWith('/rotated.bam')), rotated);
    const rotatedAssemblies = built.config.assemblies.filter(a => a.metadata.origin_frame === 'rotated');
    assert.equal(rotatedAssemblies.length, rotated ? 2 : 0);
    for (const assembly of rotatedAssemblies) {
      assert(!built.config.tracks.some(t => t.type === 'FeatureTrack' && t.assemblyNames.includes(assembly.name)));
      assert(built.config.tracks.filter(t => t.assemblyNames.includes(assembly.name)).every(t => t.metadata.origin_frame === 'rotated'));
    }
    for (const file of manifest.files) {
      assert.equal(sha256File(join(bundle, file.path)), file.sha256);
      if (file.path.endsWith('/rotated.bam')) assert.equal(file.coordinate_assemblies[0][0], 'rotated');
      if (file.path.endsWith('coverage.bw')) assert.notEqual(file.coordinate_assemblies[0][0], 'rotated');
    }
  }
});

test('payload links resolve staged symlinks and preserve bytes', () => {
  const root = mkdtempSync(join(process.env.TMPDIR, 'payload-link-'));
  const source = join(root, 'source'), staged = join(root, 'staged'), linked = join(root, 'linked');
  writeFileSync(source, 'finished read payload'); symlinkSync(source, staged);
  linkFile(staged, linked);
  assert(lstatSync(linked).isSymbolicLink());
  assert.equal(readlinkSync(linked), realpathSync(source));
  assert.deepEqual(readFileSync(linked), readFileSync(source));
});

test('payload links reject nonfiles', () => {
  const root = mkdtempSync(join(process.env.TMPDIR, 'invalid-payload-link-'));
  assert.throws(() => linkFile(root, join(root, 'linked')), /not a regular file/);
  assert.throws(() => linkFile(join(root, 'missing'), join(root, 'linked')), { code: 'ENOENT' });
});

test('bundle validation rejects dangling and directory links with their relative paths', () => {
  const root = mkdtempSync(join(process.env.TMPDIR, 'invalid-bundle-link-'));
  for (const [name, target] of [['dangling', join(root, 'missing')], ['directory', root]]) {
    const bundle = join(root, name);
    mkdirSync(join(bundle, 'data'), { recursive: true });
    symlinkSync(target, join(bundle, 'data', name));
    assert.throws(() => assertResolvedLinks(bundle), new RegExp(`data/${name}$`));
  }
});

test('a sample literally named rotated keeps its original coordinate identity', () => {
  const root = mkdtempSync(join(process.env.TMPDIR, 'read-identity-'));
  const inv = readInventory(), read = structuredClone(inv.reads[0]);
  read.meta.sample = 'rotated'; read.directory = 'data/reads/rotated/ont/reference';
  inv.reads.push(read); inv.sample_order.push('rotated');
  const paths = makeFiles(inv, root), bundle = join(root, 'reads.jbrowse');
  buildBundle(inv, paths.products, paths.prepared, bundle, 'pinned versions', false);
  const manifest = JSON.parse(readFileSync(join(bundle, 'manifest.json')));
  assert(manifest.files.filter(f => f.path.startsWith('data/reads/rotated/')).every(f => f.origin_frame === 'original'));
});
