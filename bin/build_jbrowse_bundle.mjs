#!/usr/bin/env node
/** Group-local JBrowse 4.3.0 bundle. Track/resolver/hash patterns adapted from gcev (MIT). */
import { createHash } from 'node:crypto';
import { chmodSync, closeSync, existsSync, lstatSync, mkdirSync, openSync, readFileSync,
  readdirSync, readSync, realpathSync, statSync, symlinkSync, writeFileSync } from 'node:fs';
import { basename, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const TOKEN = '__SCHAV_BUNDLE_ROOT__';
export const identity = key => `schav_${Buffer.from(JSON.stringify(key)).toString('base64url')}`;
const location = uri => ({ uri, locationType: 'UriLocation' });
const index = uri => ({ location: location(uri) });
const json = (path, value) => writeFileSync(path, `${JSON.stringify(value, null, 2)}\n`);

function copyTree(source, destination, skip = () => false) {
  mkdirSync(destination, { recursive: true });
  for (const name of readdirSync(source).sort()) {
    if (skip(name)) continue;
    const input = join(source, name), output = join(destination, name);
    if (statSync(input).isDirectory()) copyTree(input, output, skip);
    else linkFile(input, output);
  }
}

export function linkFile(source, destination) {
  const resolved = realpathSync(source);
  if (!statSync(resolved).isFile()) throw new Error(`payload is not a regular file: ${source}`);
  symlinkSync(resolved, destination);
}

export function assertNoSymlinks(root, directory = root) {
  for (const name of readdirSync(directory)) {
    const path = join(directory, name), entry = lstatSync(path);
    if (entry.isSymbolicLink()) throw new Error(`bundle symlink: ${relative(root, path)}`);
    if (entry.isDirectory()) assertNoSymlinks(root, path);
  }
}

export function assertResolvedLinks(root, directory = root) {
  for (const name of readdirSync(directory)) {
    const path = join(directory, name), entry = lstatSync(path);
    if (entry.isSymbolicLink() && !statSync(path, { throwIfNoEntry: false })?.isFile())
      throw new Error(`bundle symlink must resolve to a regular file: ${relative(root, path)}`);
    if (entry.isDirectory()) assertResolvedLinks(root, path);
  }
}

export function sha256File(path) {
  const hash = createHash('sha256'), buffer = Buffer.allocUnsafe(8 * 1024 * 1024);
  const descriptor = openSync(path, 'r');
  try {
    while (true) {
      const count = readSync(descriptor, buffer, 0, buffer.length, null);
      if (!count) break;
      hash.update(buffer.subarray(0, count));
    }
  } finally { closeSync(descriptor); }
  return hash.digest('hex');
}

export function localizeUris(node) {
  if (Array.isArray(node)) return node.map(localizeUris);
  if (!node || typeof node !== 'object') return node;
  const out = Object.fromEntries(Object.entries(node).map(([key, value]) => [key, localizeUris(value)]));
  if (typeof out.uri === 'string') {
    if (out.uri.startsWith('/') || /^[a-z][a-z0-9+.-]*:/i.test(out.uri) || out.uri.split('/').includes('..'))
      throw new Error(`nonportable data URI: ${out.uri}`);
    out.localPath = `${TOKEN}/${out.uri}`;
    out.locationType = 'LocalPathLocation';
    delete out.uri;
  }
  return out;
}

function feature(trackId, name, assembly, uri, bed = false) {
  return { type: 'FeatureTrack', trackId, name, assemblyNames: [assembly],
    displays: [{ type: 'LinearBasicDisplay', displayId: `${trackId}-LinearBasicDisplay` }],
    adapter: bed ? { type: 'BedTabixAdapter', bedGzLocation: location(uri), index: index(`${uri}.tbi`) }
      : { type: 'Gff3TabixAdapter', gffGzLocation: location(uri), index: index(`${uri}.tbi`) } };
}

function bam(trackId, name, assembly, uri, summary = false, metadata = { evidence: 'donor placement' }) {
  const types = summary ? ['LinearSNPCoverageDisplay', 'LinearAlignmentsDisplay', 'LinearPileupDisplay']
    : ['LinearPileupDisplay', 'LinearAlignmentsDisplay'];
  return { type: 'AlignmentsTrack', trackId, name, assemblyNames: [assembly],
    displays: types.map(type => ({ type, displayId: `${trackId}-${type}` })),
    metadata: summary ? { coverage: 'assembly-alignment coverage; not read depth or copy number', mapper: 'minimap2 -ax asm5', record_filter: 'none' } : metadata,
    adapter: { type: 'BamAdapter', bamLocation: location(uri), index: { indexType: 'BAI', location: location(`${uri}.bai`) } } };
}

function multiWiggle(trackId, name, assembly, sources, metadata, category) {
  return { type: 'MultiQuantitativeTrack', trackId, name, assemblyNames: [assembly], category, metadata,
    adapter: { type: 'MultiWiggleAdapter', subadapters: sources.map(({ name, uri, color }) => ({
      type: 'BigWigAdapter', name, source: name, color, bigWigLocation: location(uri) })) },
    displays: [{ type: 'MultiLinearWiggleDisplay', displayId: `${trackId}-MultiLinearWiggleDisplay`, defaultRendering: 'multiline', scaleType: 'linear' }] };
}

export function buildConfig(inventory) {
  const tracks = [], presets = [], pairs = [];
  const byKey = new Map();
  const assemblies = inventory.assemblies.map(entry => {
    const { meta, directory } = entry, id = identity(meta.assembly_key);
    byKey.set(JSON.stringify(meta.assembly_key), { ...entry, id });
    const label = meta.owner_kind === 'rotated' ? `${meta.sample || inventory.group + ': reference'} (rotated)` : meta.owner_kind === 'reference' ? `${inventory.group}: reference`
      : meta.owner_kind === 'donor' ? `${inventory.group}: donor sources` : meta.sample;
    if (entry.has_annotation) tracks.push(feature(`${id}_annotation`, `${label} annotation`, id, `${directory}/annotation.gff3.gz`));
    return { name: id, displayName: label, metadata: { group: inventory.group, sample: meta.sample,
      assembly_key: meta.assembly_key, origin_frame: meta.origin_frame || 'original', contigs: meta.contigs },
      sequence: { type: 'ReferenceSequenceTrack', trackId: `${id}_sequence`, adapter: {
        type: 'IndexedFastaAdapter', fastaLocation: location(`${directory}/sequence.fasta`), faiLocation: location(`${directory}/sequence.fasta.fai`) } } };
  });
  const get = key => {
    const entry = byKey.get(JSON.stringify(key));
    if (!entry) throw new Error(`missing coordinate assembly ${JSON.stringify(key)}`);
    return entry;
  };
  const reference = byKey.get(JSON.stringify(['reference', inventory.group]));
  const filterModes = inventory.options.sequence_end_filter ? [false, true] : [false];
  for (const comparison of inventory.comparisons) {
    const { meta, directory } = comparison;
    const query = get(meta.query_key), ref = get(meta.reference_key);
    for (const [frame, owner] of [['query', query], ['reference', ref]]) {
      for (const filtered of filterModes) for (const structural of [false, true]) {
        const base = `${frame}.${filtered ? 'filtered.' : ''}${structural ? 'structural' : 'full'}`;
        const trackId = identity(['differences', inventory.group, meta.sample, frame, filtered, structural]);
        tracks.push({ type: 'VariantTrack', trackId, name: `${meta.sample}: ${frame} ${filtered ? 'filtered' : 'complete'} ${structural ? 'structural/indel' : 'full'} assembly differences`,
          assemblyNames: [owner.id], category: ['Assembly differences', meta.sample, frame],
          metadata: { group: inventory.group, sample: meta.sample, coordinate_assembly: owner.meta.assembly_key, frame, origin_frame: 'original' },
          displays: [{ type: 'LinearVariantDisplay', displayId: `${trackId}-LinearVariantDisplay` }],
          adapter: { type: 'VcfTabixAdapter', vcfGzLocation: location(`${directory}/${base}.vcf.gz`), index: index(`${directory}/${base}.vcf.gz.tbi`) } });
      }
    }
    if (inventory.options.review_regions) for (const filtered of filterModes) {
      const id = `${query.id}_review${filtered ? '_filtered' : ''}`;
      tracks.push(feature(id, `${meta.sample}: ${filtered ? 'filtered' : 'complete'} query review regions`, query.id,
        `${directory}/query.${filtered ? 'filtered.' : ''}review_regions.bed.gz`, true));
    }
    const id = identity(['synteny', inventory.group, meta.sample]);
    tracks.push({ type: 'SyntenyTrack', trackId: id, name: `${meta.sample} ↔ reference`, category: ['Synteny'],
      assemblyNames: [query.id, ref.id], metadata: { query_assembly: query.meta.assembly_key, reference_assembly: ref.meta.assembly_key, origin_frame: 'original' },
      adapter: { type: 'DeltaAdapter', deltaLocation: location(`${directory}/alignment.delta`), assemblyNames: [query.id, ref.id] } });
    pairs.push({ id, meta, query, reference: ref });
  }
  if (inventory.summary) {
    if (!reference) throw new Error('combined assembly summary lacks reference');
    tracks.push(bam(`${reference.id}_assemblies`, 'Assemblies: SNP and alignment coverage summary', reference.id,
      `${inventory.summary}/assemblies.bam`, true));
  }
  for (const donor of inventory.donors) {
    const { meta, directory } = donor, owner = get(meta.assembly_key);
    for (const mode of ['full', 'focused']) {
      const prefix = identity(['donors', inventory.group, meta.target, meta.sample, mode]);
      tracks.push(bam(`${prefix}_bam`, `${meta.sample || 'Reference'}: ${mode} donor BAM`, owner.id, `${directory}/${mode}.bam`));
      tracks.push(feature(`${prefix}_gff`, `${meta.sample || 'Reference'}: ${mode} donor placements`, owner.id, `${directory}/${mode}.placements.gff3.gz`));
    }
  }
  const readEntries = inventory.reads || [];
  const colors = new Map();
  for (const entry of readEntries) {
    const key = JSON.stringify([entry.meta.sample, entry.meta.read_input]);
    if (!colors.has(key)) colors.set(key, `hsl(${(colors.size * 137.508) % 360}, 70%, 40%)`);
  }
  for (const owner of byKey.values()) {
    const reads = readEntries.filter(r => JSON.stringify(r.meta.assembly_key) === JSON.stringify(owner.meta.assembly_key));
    const coverage = reads.filter(r => r.enabled_consumers.includes('read_coverage'));
    if (coverage.length) tracks.push(multiWiggle(identity(['read_coverage', inventory.group, owner.meta.assembly_key]),
      'Read coverage: absolute depth', owner.id, coverage.map(r => ({ name: `${r.meta.sample} / ${r.meta.read_input}`,
        uri: `${r.directory}/coverage.bw`, color: colors.get(JSON.stringify([r.meta.sample, r.meta.read_input])) })),
      { evidence: 'read coverage', group: inventory.group, coordinate_assembly: owner.meta.assembly_key, origin_frame: 'original',
        policy: coverage[0].coverage_policy, units: 'absolute depth; each line is one sample/read input', frame_policy: 'selected owning-frame values; no sums across inputs or frames' }, ['Read coverage']));
  }
  for (const read of readEntries) {
    const { meta, directory } = read, owner = get(meta.assembly_key), label = `${meta.sample} / ${meta.read_input}`;
    const metadata = { evidence: 'read alignments', ...meta, coordinate_assembly: meta.assembly_key, origin_frame: 'original',
      record_filter: 'none; complete mapper output', coordinate_note: 'BAMs retain native frame coordinates; selected coverage/composition may differ at an origin' };
    tracks.push(bam(identity(['reads', inventory.group, meta.sample, meta.read_input, meta.target, 'original']),
      `${label}: original full read BAM`, owner.id, `${directory}/original.bam`, false, metadata));
    if (inventory.options.bundle_rotated_reads && read.frames.includes('rotated')) {
      const rotated = get(['rotated', meta.assembly_key]);
      tracks.push(bam(identity(['reads', inventory.group, meta.sample, meta.read_input, meta.target, 'rotated']),
        `${label}: rotated full read BAM`, rotated.id, `${directory}/rotated.bam`, false,
        { ...metadata, origin_frame: 'rotated', coordinate_assembly: ['rotated', meta.assembly_key] }));
    }
    if (read.enabled_consumers.includes('read_composition')) {
      const info = { evidence: 'read composition', ...meta, coordinate_assembly: meta.assembly_key, origin_frame: 'original', denominator: 'A+C+G+T summed across strands',
        missing_values: 'undefined fractions are gaps, defined zero is zero', policy: read.composition_policy };
      const palette = { ref: '#238b45', nonref: '#88419d', A: '#33a02c', C: '#1f78b4', G: '#ff7f00', T: '#e31a1c' };
      for (const [view, metrics] of [['ref/nonref', ['ref', 'nonref']], ['A/C/G/T', ['A', 'C', 'G', 'T']]]) {
        const defined = metrics.filter(metric => read.metrics[metric]?.status === 'available');
        if (defined.length) tracks.push(multiWiggle(identity(['composition', inventory.group, meta.sample, meta.read_input, meta.target, view]),
          `${label}: ${view} fractions (A+C+G+T denominator)`, owner.id,
          defined.map(metric => ({ name: metric, uri: `${directory}/composition.${metric}.bw`, color: palette[metric] })), info,
          ['Read composition', label]));
      }
      const id = identity(['composition', inventory.group, meta.sample, meta.read_input, meta.target, 'depth']);
      tracks.push({ type: 'QuantitativeTrack', trackId: id, name: `${label}: ACGT supporting depth`, assemblyNames: [owner.id], category: ['Read composition', label],
        metadata: info, adapter: { type: 'BigWigAdapter', bigWigLocation: location(`${directory}/composition.depth.bw`) },
        displays: [{ type: 'LinearWiggleDisplay', displayId: `${id}-LinearWiggleDisplay`, defaultRendering: 'line', scaleType: 'linear' }] });
    }
  }
  const donorMain = inventory.donors.length > 0 && !inventory.comparisons.length && !inventory.summary;
  const visibleFor = entry => {
    const visible = [];
    const add = id => { if (tracks.some(t => t.trackId === id)) visible.push(id); };
    add(`${entry.id}_assemblies`);
    add(identity(['read_coverage', inventory.group, entry.meta.assembly_key]));
    add(`${entry.id}_review${inventory.options.sequence_end_filter ? '_filtered' : ''}`);
    if (donorMain) for (const donor of inventory.donors.filter(d => JSON.stringify(d.meta.assembly_key) === JSON.stringify(entry.meta.assembly_key)))
      add(`${identity(['donors', inventory.group, donor.meta.target, donor.meta.sample, 'focused'])}_gff`);
    if (visible.length || entry.meta.owner_kind === 'observed' || pairs.some(p => p.reference.id === entry.id || p.query.id === entry.id)) add(`${entry.id}_annotation`);
    return visible;
  };
  const linearView = entry => {
    const first = entry.meta.contigs[0], ids = visibleFor(entry);
    const noEvidence = entry.meta.owner_kind === 'observed' && !ids.some(id => !id.endsWith('_annotation'));
    return { id: `${entry.id}_view`, type: 'LinearGenomeView', displayName: entry.meta.owner_kind === 'observed' ? entry.meta.sample + (noEvidence ? ' (no selected evidence)' : '') : `${inventory.group}: ${entry.meta.owner_kind}`,
      displayedRegions: [{ refName: first.seqid, start: 0, end: Math.min(first.length, 100000), assemblyName: entry.id }],
      bpPerPx: Math.max(0.1, Math.min(first.length, 100000) / 1000), offsetPx: 0,
      tracks: ids.map(id => {
        const track = tracks.find(t => t.trackId === id), display = track.displays[0];
        return { id: `${id}_state`, type: track.type, configuration: id,
          displays: [{ id: `${id}_display_state`, type: display.type, configuration: display.displayId }] };
      }) };
  };
  const syntenyView = pair => ({ id: `${pair.id}_view`, type: 'LinearSyntenyView', displayName: `${pair.meta.sample} ↔ reference`, height: 700,
    init: { views: [{ assembly: pair.reference.id, tracks: visibleFor(pair.reference) },
      { assembly: pair.query.id, tracks: visibleFor(pair.query) }], tracks: [[pair.id]] } });
  let first;
  const hasReads = entry => readEntries.some(r => JSON.stringify(r.meta.assembly_key) === JSON.stringify(entry.meta.assembly_key));
  if (reference && (inventory.summary || inventory.comparisons.length || inventory.donors.some(d => d.meta.target === 'reference') || hasReads(reference))) first = reference;
  else {
    const candidates = inventory.sample_order.map(sample => byKey.get(JSON.stringify(['observed', sample])));
    first = reference ? candidates.find(entry => entry && (hasReads(entry) || inventory.donors.some(d => JSON.stringify(d.meta.assembly_key) === JSON.stringify(entry.meta.assembly_key)))) : candidates.find(Boolean);
    if (!first) throw new Error('first assigned observed coordinates unavailable');
  }
  const config = { assemblies, tracks, configuration: { disableAnalytics: true }, internetAccounts: [],
    defaultSession: { id: identity(['session', inventory.group]), name: inventory.group,
      views: pairs.length && (pairs.length === 1 || !inventory.summary) ? [syntenyView(pairs[0])] : [linearView(first)] } };
  for (const entry of byKey.values()) {
    const name = entry.meta.owner_kind === 'rotated' ? `view.rotated.${entry.meta.target}${entry.meta.sample ? '.' + entry.meta.sample : ''}`
      : entry.meta.owner_kind === 'observed' ? `view.observed.${entry.meta.sample}` : `view.${entry.meta.owner_kind}`;
    presets.push({ name, label: entry.meta.sample || entry.meta.owner_kind, config: { ...config,
      defaultSession: { id: identity(['preset', inventory.group, entry.meta.assembly_key]), name: `${inventory.group}: ${entry.meta.sample || entry.meta.owner_kind}`, views: [linearView(entry)] } } });
  }
  for (const pair of pairs) presets.push({ name: `view.synteny.${pair.meta.sample}`, label: `${pair.meta.sample} ↔ reference`, config: { ...config,
    defaultSession: { id: `${pair.id}_session`, name: `${pair.meta.sample} ↔ reference`, views: [syntenyView(pair)] } } });
  let multisample = null;
  if (pairs.length > 1) {
    // shortcut: native adjacent-row view repeats the shared reference; retain
    // combined-BAM/per-pair alternatives for datasets the native view cannot render.
    const rows = [pairs[0].query, pairs[0].reference], levels = [[pairs[0].id]];
    for (const [i, pair] of pairs.slice(1).entries()) {
      rows.push(pair.query); levels.push([pair.id]);
      if (i < pairs.length - 2) { rows.push(pair.reference); levels.push([pair.id]); }
    }
    multisample = { ...config, defaultSession: { id: identity(['multisynteny', inventory.group]), name: 'Native reference-aligned multisample synteny candidate',
      views: [{ id: 'native_multisynteny', type: 'LinearSyntenyView', height: 900,
        init: { views: rows.map(entry => ({ assembly: entry.id, tracks: visibleFor(entry) })), tracks: levels } }] } };
  }
  if (new Set(tracks.map(t => t.trackId)).size !== tracks.length) throw new Error('duplicate track identity');
  return { config, presets, multisample, donorMain, firstAssembly: first.id };
}

function writeResolvers(group, outdir) {
  let shell = String.raw`#!/usr/bin/env bash
set -euo pipefail
shopt -u patsub_replacement 2>/dev/null || true
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
selected=__OPEN__1:-local__CLOSE__
[[ "$selected" =~ ^[A-Za-z0-9_.-]+$ ]] || exit 2
bundle_name=__OPEN__root##*/__CLOSE__
name="$selected"
if [[ "$selected" == local ]]; then name=__OPEN__bundle_name%.jbrowse__CLOSE__; fi
out="$root/$name.local.jbrowse"
escaped=$root
escaped=__OPEN__escaped//\\/\\\\__CLOSE__
escaped=__OPEN__escaped//\"/\\\"__CLOSE__
escaped=__OPEN__escaped//$'\t'/\\t__CLOSE__
escaped=__OPEN__escaped//$'\r'/\\r__CLOSE__
escaped=__OPEN__escaped//$'\n'/\\n__CLOSE__
while IFS= read -r line || [[ -n "$line" ]]; do
  printf '%s\n' "__OPEN__line//__SCHAV_BUNDLE_ROOT__/$escaped__CLOSE__"
done < "$root/$selected.template.jbrowse" > "$out"
printf 'Open %s in JBrowse Desktop 4.3.0.\n' "$out"
`;
  shell = shell.replaceAll('__OPEN__', '${').replaceAll('__CLOSE__', '}');
  writeFileSync(join(outdir, 'resolve-local.sh'), shell); chmodSync(join(outdir, 'resolve-local.sh'), 0o755);
  const powershell = String.raw`param([string]$View = 'local')
$ErrorActionPreference = 'Stop'
if ($View -notmatch '^[A-Za-z0-9_.-]+$') { throw 'Invalid view name' }
$root = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$name = $View
if ($View -eq 'local') { $name = (Split-Path -Leaf $root) -replace '\.jbrowse$', '' }
$escaped = ConvertTo-Json -Compress $root
$escaped = $escaped.Substring(1, $escaped.Length - 2)
$content = [IO.File]::ReadAllText((Join-Path $root ($View + '.template.jbrowse'))).Replace('${TOKEN}', $escaped)
[IO.File]::WriteAllText((Join-Path $root ($name + '.local.jbrowse')), $content, [Text.UTF8Encoding]::new($false))
`;
  writeFileSync(join(outdir, 'resolve-local.ps1'), powershell);
  writeFileSync(join(outdir, 'resolve-local.cmd'), '@echo off\r\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0resolve-local.ps1" %*\r\n');
}

function allFiles(root, directory = root) {
  return readdirSync(directory).sort().flatMap(name => {
    const path = join(directory, name);
    return statSync(path).isDirectory() ? allFiles(root, path) : [path];
  });
}

export function assertPortableConfig(config, root) {
  const visit = value => {
    if (Array.isArray(value)) return value.forEach(visit);
    if (!value || typeof value !== 'object') return;
    if (value.uri !== undefined) {
      if (typeof value.uri !== 'string' || value.uri.startsWith('/')) throw new Error(`missing or nonportable data URI: ${value.uri}`);
      const path = resolve(root, value.uri);
      if (typeof value.uri !== 'string' || path === resolve(root) || !path.startsWith(resolve(root) + sep) || /^[a-z][a-z0-9+.-]*:/i.test(value.uri) || !existsSync(path))
        throw new Error(`missing or nonportable data URI: ${value.uri}`);
    }
    Object.values(value).forEach(visit);
  };
  visit(config);
}

function textIndex(outdir, tracks) {
  const ids = tracks.filter(t => t.adapter.type === 'Gff3TabixAdapter').map(t => t.trackId);
  if (!ids.length) return;
  const result = spawnSync('jbrowse', ['text-index', '--target', join(outdir, 'config.json'), '--tracks', ids.join(','),
    '--attributes', 'Name,ID,gene,gene_name,locus_tag,Alias', '--force', '--quiet'], { encoding: 'utf8' });
  if (result.status !== 0) throw new Error(`jbrowse text-index failed: ${result.stderr || result.stdout}`);
  const trix = join(outdir, 'trix');
  if (!existsSync(trix)) throw new Error('text-index produced no trix directory');
  for (const name of readdirSync(trix).filter(n => n.endsWith('_meta.json'))) {
    const path = join(trix, name), meta = JSON.parse(readFileSync(path, 'utf8'));
    if (meta.dateCreated) meta.dateCreated = '1970-01-01T00:00:00.000Z';
    json(path, meta);
  }
}

export function buildBundle(inventory, products, prepared, outdir, versions, indexFeatures = true) {
  mkdirSync(outdir, { recursive: true });
  // Payload paths are under data/. Generated files and the text index start in this empty directory.
  if (!lstatSync(outdir).isDirectory() || readdirSync(outdir).length)
    throw new Error(`bundle output must be an empty directory: ${outdir}`);
  copyTree(join(prepared, 'data'), join(outdir, 'data'));
  for (const comp of inventory.comparisons) copyTree(join(products, 'comparisons', comp.meta.sample), join(outdir, comp.directory), name => name.startsWith('query.annotation.'));
  if (inventory.summary) {
    const destination = join(outdir, inventory.summary); mkdirSync(destination, { recursive: true });
    for (const name of ['assemblies.bam', 'assemblies.bam.bai', 'assemblies.manifest.tsv'])
      linkFile(join(products, 'comparisons', name), join(destination, name));
  }
  for (const donor of inventory.donors) {
    const subdir = donor.meta.target === 'reference' ? 'reference' : `observed/${donor.meta.sample}`;
    copyTree(join(products, 'donors', subdir), join(outdir, donor.directory));
  }
  for (const read of inventory.reads || []) {
    const source = join(products, 'reads', read.meta.sample, read.meta.read_input, read.meta.target);
    const destination = join(outdir, read.directory);
    mkdirSync(destination, { recursive: true });
    const names = ['original.bam', 'original.bam.bai', 'frames.tsv', 'read_evidence.json'];
    if (read.enabled_consumers.includes('read_coverage')) names.push('coverage.bw');
    if (read.enabled_consumers.includes('read_composition')) {
      names.push('composition.counts.tsv.gz', 'composition.counts.tsv.gz.tbi', 'composition.depth.bw');
      for (const metric of ['A', 'C', 'G', 'T', 'ref', 'nonref'])
        if (read.metrics[metric]?.status === 'available') names.push(`composition.${metric}.bw`);
    }
    if (inventory.options.bundle_rotated_reads && read.frames.includes('rotated')) names.push('rotated.bam', 'rotated.bam.bai');
    for (const name of names) linkFile(join(source, name), join(destination, name));
  }
  const built = buildConfig(inventory);
  json(join(outdir, 'config.json'), built.config);
  if (indexFeatures) textIndex(outdir, built.config.tracks);
  built.config = JSON.parse(readFileSync(join(outdir, 'config.json'), 'utf8'));
  assertPortableConfig(built.config, outdir);
  json(join(outdir, 'local.template.jbrowse'), localizeUris(built.config));
  for (const preset of built.presets) {
    preset.config = { ...built.config, defaultSession: preset.config.defaultSession };
    json(join(outdir, `${preset.name}.config.json`), preset.config);
    json(join(outdir, `${preset.name}.template.jbrowse`), localizeUris(preset.config));
  }
  if (built.multisample) {
    built.multisample = { ...built.config, defaultSession: built.multisample.defaultSession };
    json(join(outdir, 'multisample-synteny.candidate.config.json'), built.multisample);
    json(join(outdir, 'view.multisample.template.jbrowse'), localizeUris(built.multisample));
  }
  writeResolvers(inventory.group, outdir);
  writeFileSync(join(outdir, 'README.txt'), `${inventory.group} — JBrowse Desktop/Web 4.3.0\n\nKeep this folder together; all data are local. Run ./resolve-local.sh and open ${inventory.group}.local.jbrowse in Desktop 4.3.0. On Windows run resolve-local.cmd. Web uses config.json with a locally served pinned Web 4.3.0 runtime.\n\nCoordinate presets (./resolve-local.sh <name>, or Web <name>.config.json):\n${built.presets.map(p => `${p.name}: ${p.label}`).join('\n')}\n\nVCFs, read BAMs and composition start closed. Query presets restore review regions and annotations. Read coverage opens as absolute-depth lines per sample/input, initially linear; use the native Score > Scale type menu for Log scale. Assembly-alignment coverage is separately labelled and is not read depth or copy number. Composition ref/nonref fractions come first on demand, with A/C/G/T and supporting ACGT depth; undefined fractions are gaps, defined zero is zero. Donor-main-evidence groups open focused placement GFFs and supplied annotations. Donor sources remain separate coordinates.\n\nCircular selected tracks use original coordinates and complete owning-frame rows. Full BAMs retain native original/rotated coordinates and can disagree with selected tracks near an origin. Two-frame ownership guarantees one row per coordinate, not one contribution per biological molecule; long/multi-lap reads can lose/duplicate contributions across placements. No trimming, lap normalization or correction is applied. Rotated BAM/FASTA inclusion is ${inventory.options.bundle_rotated_reads ? 'enabled' : 'disabled'}; external circular products retain both frames.\n\n${built.multisample ? 'The native multisample synteny candidate repeats reference rows so every ribbon uses an existing independent reference alignment. Combined BAM and per-sample synteny remain available.\n' : ''}Circular origin-crossing GFF features retain supplied coordinates and display only the segment up to the sequence end; the wrapped portion is not shown. Review BED upper padding remains unbounded; display navigation may clamp to sequence length.\n`);
  assertResolvedLinks(outdir);
  const ownership = path => {
    for (const assembly of inventory.assemblies) if (path.startsWith(`${assembly.directory}/`)) return [assembly.meta.assembly_key];
    for (const donor of inventory.donors) if (path.startsWith(`${donor.directory}/`)) return [donor.meta.assembly_key];
    for (const read of inventory.reads || []) if (path.startsWith(`${read.directory}/`))
      return [/^rotated\.bam(?:\.bai)?$/.test(basename(path)) ? ['rotated', read.meta.assembly_key] : read.meta.assembly_key];
    for (const comp of inventory.comparisons) if (path.startsWith(`${comp.directory}/`)) {
      const name = basename(path);
      return name.startsWith('query.') ? [comp.meta.query_key] : name.startsWith('reference.') ? [comp.meta.reference_key] : [comp.meta.reference_key, comp.meta.query_key];
    }
    return path.startsWith('data/comparisons/assemblies.') ? [['reference', inventory.group]] : [];
  };
  const files = allFiles(outdir).map(path => {
    const name = relative(outdir, path).split(sep).join('/');
    const assembly = inventory.assemblies.find(a => name.startsWith(`${a.directory}/`));
    const read = (inventory.reads || []).find(r => name.startsWith(`${r.directory}/`));
    const frame = assembly?.meta.origin_frame || (read && /^rotated\.bam(?:\.bai)?$/.test(basename(name)) ? 'rotated' : 'original');
    return { path: name, bytes: statSync(path).size, sha256: sha256File(path), coordinate_assemblies: ownership(name),
      origin_frame: frame,
      role: name.startsWith('data/assemblies/') ? 'coordinate_assets' : name.startsWith('data/reads/') ? 'read_evidence' : name.startsWith('data/donors/') ? 'donor_evidence' : name.startsWith('data/comparisons/') ? 'assembly_evidence' : 'presentation' };
  });
  json(join(outdir, 'manifest.json'), { schema_version: 1, group: inventory.group, jbrowse_version: '4.3.0', origin_frame: 'original',
    assemblies: inventory.assemblies.map(a => ({ assembly_key: a.meta.assembly_key, contigs: a.meta.contigs, directory: a.directory })),
    donor_main_evidence: built.donorMain, initial_assembly: built.firstAssembly, sample_order: inventory.sample_order,
    reads: (inventory.reads || []).map(r => ({ meta: r.meta, directory: r.directory, enabled_consumers: r.enabled_consumers, metrics: r.metrics })),
    bundle_rotated_reads: !!inventory.options.bundle_rotated_reads,
    multisample_synteny: built.multisample ? 'native reference-aligned view; combined BAM and per-pair views retained' : null,
    circular_gff_rendering: 'supplied coordinates retained; segment up to sequence end displayed; wrapped portion not shown',
    software_versions: versions, files });
  return built;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = Object.fromEntries(process.argv.slice(2).reduce((pairs, value, i, values) => i % 2 ? pairs : [...pairs, [value, values[i + 1]]], []));
  const inventory = JSON.parse(readFileSync(args['--manifest'], 'utf8'));
  const versions = readFileSync(args['--versions'], 'utf8');
  buildBundle(inventory, 'input/0001/products', 'input/0002/bundle_assets', args['--out'], versions);
}
