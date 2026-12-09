/** One browser instance, pinned local Web 4.3.0, fixture bundles only. */
import assert from 'node:assert/strict';
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { serve } from './static_server.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [results, artifacts] = process.argv.slice(2);
mkdirSync(artifacts, { recursive: true });
const log = (name, text) => appendFileSync(join(artifacts, name), text + '\n');
const json = (name, value) => writeFileSync(join(artifacts, name), JSON.stringify(value, null, 2) + '\n');
const bundlePath = group => join(results, 'final_outputs', group, `${group}.jbrowse`);
const config = (group, name = 'config.json') => JSON.parse(readFileSync(join(bundlePath(group), name)));
const outcome = { checks: [], bounded: {}, errors: [] };
writeFileSync(join(artifacts, 'console.log'), '');
writeFileSync(join(artifacts, 'network.log'), '');
const server = await serve({ '/bundles/': join(results, 'final_outputs'), '/': '/opt/jbrowse' });
const browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });

async function capture(page, label) {
  await page.screenshot({ path: join(artifacts, `${label}.png`), fullPage: true });
  writeFileSync(join(artifacts, `${label}.txt`), await page.locator('body').innerText());
  json(`${label}.state.json`, await page.evaluate(() => {
    const displayState = d => ({ type: d.type, error: d.error ? String(d.error) : null,
      blocks: [...(d.blockState?.values() || [])].map(b => ({ filled: b.filled, error: b.error ? String(b.error) : null,
        featureCount: b.features?.size, layoutCount: b.layout?.indexData?.length })),
      children: [d.PileupDisplay, d.SNPCoverageDisplay].filter(Boolean).map(displayState) });
    const snapshot = view => ({ type: view.type, id: view.id, displayedRegions: view.displayedRegions?.map(r => ({
      refName: r.refName, assemblyName: r.assemblyName, start: r.start, end: r.end })),
      tracks: view.tracks?.map(t => ({ id: t.configuration.trackId, type: t.type,
        displays: t.displays.map(displayState) })),
      views: view.views?.map(snapshot) });
    return window.JBrowseSession?.views.map(snapshot);
  }));
}

async function load(group, name, label, check) {
  const page = await browser.newPage({ viewport: { width: 1600, height: 1100 } });
  page.on('console', m => log('console.log', `${label} ${m.type()}: ${m.text()}`));
  page.on('pageerror', e => { log('console.log', `${label} pageerror: ${e.message}`); });
  page.on('response', r => log('network.log', `${label} ${r.status()} ${r.url()}`));
  page.on('requestfailed', r => log('network.log', `${label} FAILED ${r.url()} ${r.failure()?.errorText}`));
  await page.route('**/*', route => route.request().url().startsWith(server.url) ? route.continue() : route.abort());
  try {
    await page.goto(`${server.url}/?config=/bundles/${group}/${group}.jbrowse/${name}`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForFunction(() => window.JBrowseSession?.views.length, null, { timeout: 60000 });
    await page.waitForSelector('[data-testid^="view-container-"]', { timeout: 60000 });
    await page.waitForTimeout(1500);
    await check(page);
    if (!['multisample-candidate', 'circle-first-default'].includes(label)) {
      const errors = await page.evaluate(() => window.JBrowseSession.views.flatMap(v => v.views || [v])
        .flatMap(v => v.tracks || []).flatMap(t => t.displays).flatMap(d => [d.error, ...[...(d.blockState?.values() || [])].map(b => b.error)])
        .filter(Boolean).map(String));
      assert.deepEqual(errors, [], 'rendered display errors');
    }
    outcome.checks.push({ label, passed: true });
  } catch (error) {
    outcome.errors.push({ label, message: error.stack || String(error) });
    outcome.checks.push({ label, passed: false });
  } finally {
    await capture(page, label).catch(error => log('console.log', `${label} capture: ${error.message}`));
    await page.close();
  }
}

async function openTrack(page, id) {
  await page.evaluate(trackId => window.JBrowseSession.views[0].showTrack(trackId), id);
  await page.waitForTimeout(1200);
}

async function waitForTrack(page, id, type) {
  await page.waitForFunction(({ id, type }) => {
    const display = window.JBrowseSession.views[0].tracks.find(t => t.configuration.trackId === id)?.displays[0];
    if (!display || display.type !== type) return false;
    const children = display.PileupDisplay ? [display.PileupDisplay, display.SNPCoverageDisplay] : [display];
    return children.every(d => {
      const blocks = [...(d?.blockState?.values() || [])];
      return d && !d.error && blocks.length > 0 && blocks.every(b => b.filled && !b.error);
    });
  }, { id, type }, { timeout: 30000 });
}

async function navigate(page, locus) {
  const inputs = page.locator('input');
  for (let i = 0; i < await inputs.count(); i++) {
    if (/(ref_chr|query_chr|circle_chr)/.test(await inputs.nth(i).inputValue())) {
      await inputs.nth(i).fill(locus); await inputs.nth(i).press('Enter');
      await page.waitForTimeout(1200); return;
    }
  }
  throw new Error('location input unavailable');
}

try {
  await load('compare', 'config.json', 'compare-default', async page => {
    assert.equal(await page.evaluate(() => window.JBrowseSession.views[0].type), 'LinearGenomeView');
    assert(await page.evaluate(() => window.JBrowseSession.views[0].tracks.some(t => t.displays[0].type === 'LinearSNPCoverageDisplay')));
    assert(!await page.evaluate(() => window.JBrowseSession.views[0].tracks.some(t => t.type === 'VariantTrack')));
    const donorTracks = config('compare').tracks.filter(t => t.trackId.endsWith('_gff') || t.trackId.endsWith('_bam'));
    assert(donorTracks.some(t => t.trackId.endsWith('_gff')) && donorTracks.some(t => t.trackId.endsWith('_bam')));
    assert(await page.evaluate(ids => window.JBrowseSession.views[0].tracks.every(t => !ids.includes(t.configuration.trackId)), donorTracks.map(t => t.trackId)));
    await navigate(page, 'ref_chr:5500..6500');
    await capture(page, 'compare-snp-coverage');
    const bamTrack = config('compare').tracks.find(t => t.metadata?.coverage);
    await page.evaluate(id => {
      const track = window.JBrowseSession.views[0].tracks.find(t => t.configuration.trackId === id);
      track.replaceDisplay(track.displays[0].configuration.displayId, `${id}-LinearAlignmentsDisplay`);
    }, bamTrack.trackId);
    await waitForTrack(page, bamTrack.trackId, 'LinearAlignmentsDisplay');
    await capture(page, 'compare-detailed-alignments');
    const donor = donorTracks.find(t => t.trackId.endsWith('_gff') && t.name.includes('focused') && t.assemblyNames[0] === bamTrack.assemblyNames[0]);
    await openTrack(page, donor.trackId);
    await navigate(page, 'ref_chr:1800..4200');
    await waitForTrack(page, donor.trackId, 'LinearBasicDisplay');
    const focusedBam = donorTracks.find(t => t.trackId.endsWith('_bam') && t.name.includes('focused') && t.assemblyNames[0] === bamTrack.assemblyNames[0]);
    await openTrack(page, focusedBam.trackId);
    await waitForTrack(page, focusedBam.trackId, focusedBam.displays[0].type);
    await capture(page, 'compare-focused-donor-bam');
  });
  for (const sample of ['A', 'B', 'C']) await load('compare', `view.observed.${sample}.config.json`, `observed-${sample}`, async page => {
    const ids = await page.evaluate(() => window.JBrowseSession.views[0].tracks.map(t => t.configuration.trackId));
    assert(ids.some(id => id.endsWith('_review')) && ids.some(id => id.endsWith('_annotation')));
    const variants = config('compare').tracks.filter(t => t.type === 'VariantTrack' && t.metadata.sample === sample && t.metadata.frame === 'query');
    assert.equal(variants.length, 4);
    assert(variants.every(t => !ids.includes(t.trackId)));
    await navigate(page, sample === 'B' ? 'query_chr:8000..10000' : `${sample === 'C' ? 'ref_chr' : 'query_chr'}:5500..6500`);
    if (sample === 'A') {
      await openTrack(page, variants.find(t => t.name.includes('complete full')).trackId);
      await capture(page, 'query-vcf-opened');
    }
  });
  await load('compare', 'view.reference.config.json', 'reference-vcf', async page => {
    const variant = config('compare').tracks.find(t => t.type === 'VariantTrack' && t.metadata.sample === 'A' && t.metadata.frame === 'reference');
    await openTrack(page, variant.trackId); await navigate(page, 'ref_chr:5500..6500');
  });
  await load('compare', 'view.synteny.B.config.json', 'synteny-B', async page => {
    await page.waitForSelector('[data-testid="synteny_canvas"]', { timeout: 30000 });
    assert.equal(await page.evaluate(() => window.JBrowseSession.views[0].views.length), 2);
  });
  await load('compare', 'multisample-synteny.candidate.config.json', 'multisample-candidate', async page => {
    await page.waitForSelector('[data-testid="synteny_canvas"]', { timeout: 30000 });
    outcome.bounded.multisample = { attempted: true, nativeViewRows: await page.evaluate(() => window.JBrowseSession.views[0].views.length),
      outcome: 'inspect screenshot for ribbons; combined BAM and per-pair fallback retained' };
  });
  await load('reference_donor', 'config.json', 'reference-donor-default', async page => {
    const tracks = await page.evaluate(() => window.JBrowseSession.views[0].tracks.map(t => ({ id: t.configuration.trackId, type: t.type })));
    assert(tracks.some(t => t.id.endsWith('_gff')) && !tracks.some(t => t.type === 'AlignmentsTrack'));
    await navigate(page, 'ref_chr:1800..4200');
  });
  await load('observed_donor', 'config.json', 'circle-first-default', async page => {
    const first = config('observed_donor').assemblies.find(a => a.displayName === 'circle_first').name;
    assert.equal(await page.evaluate(() => window.JBrowseSession.views[0].displayedRegions[0].assemblyName), first);
    await navigate(page, 'circle_chr:9000..10000'); await capture(page, 'circle-origin-right');
    await navigate(page, 'circle_chr:1..600'); await capture(page, 'circle-origin-left');
    await navigate(page, 'origin_crossing'); await capture(page, 'circle-origin-search');
    outcome.bounded.circularGff = { attempted: true, feature: '9500–10200 unchanged', outcome: 'inspect both-end screenshots and search state' };
  });
  await load('observed_donor', 'view.observed.circle_second.config.json', 'circle-second', async page => {
    assert((await page.locator('body').innerText()).includes('circle_second'));
    await navigate(page, 'circle_chr:1800..4200');
  });
} finally {
  await browser.close(); await server.close();
  json('inspection.json', outcome);
}
console.log(JSON.stringify(outcome, null, 2));
if (outcome.errors.length) process.exitCode = 1;
