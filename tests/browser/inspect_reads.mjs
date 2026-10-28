/** One phase-4 browser pass; never imported by fast checks. */
import assert from 'node:assert/strict';
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { serve } from './static_server.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const [results, artifacts] = process.argv.slice(2);
mkdirSync(artifacts, { recursive: true });
const log = (file, message) => appendFileSync(join(artifacts, file), message + '\n');
const json = (file, data) => writeFileSync(join(artifacts, file), JSON.stringify(data, null, 2) + '\n');
const config = (group, name = 'config.json') => JSON.parse(readFileSync(join(results, 'final_outputs', group, `${group}.jbrowse`, name)));
const outcome = { checks: [], errors: [], networkFailures: [] };
for (const name of ['console.log', 'network.log']) writeFileSync(join(artifacts, name), '');
const server = await serve({ '/bundles/': join(results, 'final_outputs'), '/': '/opt/jbrowse' });
let browser;

async function paint(page) {
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
}

async function capture(page, label) {
  await paint(page);
  await page.screenshot({ path: join(artifacts, `${label}.png`), fullPage: true });
  writeFileSync(join(artifacts, `${label}.txt`), await page.locator('body').innerText());
  json(`${label}.state.json`, await page.evaluate(() => window.JBrowseSession.views.map(root => ({ type: root.type,
    views: (root.views || [root]).map(view => ({ displayedRegions: view.displayedRegions?.map(r => ({ assembly: r.assemblyName, refName: r.refName })),
      tracks: view.tracks.map(t => ({ track: t.configuration.trackId, displays: t.displays.map(d => ({ type: d.type, scale: d.scaleType,
        error: d.error ? String(d.error) : null, sources: d.sources?.map(s => ({ name: s.name, color: s.color })),
        blocks: [...(d.blockState?.values() || [])].map(b => ({ filled: b.filled, error: b.error ? String(b.error) : null })) })) })) })) }))));
}

async function waitTrack(page, id) {
  await page.waitForFunction(id => window.JBrowseSession.views.flatMap(v => v.views || [v]).flatMap(v => v.tracks)
    .find(t => t.configuration.trackId === id)?.displays.every(d => {
      const blocks = [...(d.blockState?.values() || [])];
      return !d.error && blocks.length > 0 && blocks.every(b => b.filled && !b.error);
    }), id, { timeout: 45000 });
}

async function waitOpenTracks(page) {
  await paint(page);
  const ids = await page.evaluate(() => window.JBrowseSession.views.flatMap(v => v.views || [v]).flatMap(v => v.tracks).map(t => t.configuration.trackId));
  for (const id of ids) await waitTrack(page, id);
  await page.waitForFunction(() => !/(?:^|\n)(?:Loading|Downloading index)(?:\.{3}|…)?(?:\n|$)/.test(document.body.innerText));
}

async function step(page, name) {
  page.inspectionStep = name;
  await page.evaluate(name => { window.__schavStep = name; }, name);
}

async function load(group, name, label, check) {
  const page = await browser.newPage({ viewport: { width: 1600, height: 1100 } });
  page.inspectionStep = 'initial load';
  const pendingFailures = [];
  await page.addInitScript(() => {
    window.__schavBlobs = [];
    const record = (action, url, blob) => window.__schavBlobs.push({ action, url, type: blob?.type, size: blob?.size,
      step: window.__schavStep || 'initial load', stack: new Error().stack,
      displays: window.JBrowseSession?.views.flatMap(v => v.views || [v]).flatMap(v => v.tracks).flatMap(t => t.displays.map(d => ({
        track: t.configuration.trackId, display: d.type, statsToken: d.statsFetchInProgress,
        blocks: [...(d.blockState?.values() || [])].map(b => ({ filled: b.filled, error: b.error ? String(b.error) : null })) }))) });
    const create = URL.createObjectURL.bind(URL), revoke = URL.revokeObjectURL.bind(URL);
    URL.createObjectURL = blob => { const url = create(blob); record('create', url, blob); return url; };
    URL.revokeObjectURL = url => { record('revoke', url); return revoke(url); };
  });
  page.on('console', message => log('console.log', `${label} ${message.type()}: ${message.text()}`));
  page.on('pageerror', error => { log('console.log', `${label} pageerror: ${error.message}`); outcome.errors.push({ label, message: error.message }); });
  page.on('response', response => log('network.log', `${label} ${response.status()} ${response.url()}`));
  page.on('requestfailed', request => {
    const failure = { label, step: page.inspectionStep, url: request.url(), resource: request.resourceType(), error: request.failure()?.errorText };
    outcome.networkFailures.push(failure);
    log('network.log', `${label} FAILED ${JSON.stringify(failure)}`);
    pendingFailures.push(page.evaluate(url => window.__schavBlobs.filter(event => event.url === url), request.url())
      .then(lifecycle => log('failed-request-context.jsonl', JSON.stringify({ ...failure, lifecycle })))
      .catch(error => log('failed-request-context.jsonl', JSON.stringify({ ...failure, contextError: error.message }))));
  });
  await page.route('**/*', route => route.request().url().startsWith(server.url) ? route.continue() : route.abort());
  try {
    await page.goto(`${server.url}/?config=/bundles/${group}/${group}.jbrowse/${name}`, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForFunction(() => window.JBrowseSession?.views.length, null, { timeout: 60000 });
    await page.waitForSelector('[data-testid^="view-container-"]', { timeout: 60000 });
    await check(page);
    await waitOpenTracks(page);
    const errors = await page.evaluate(() => window.JBrowseSession.views.flatMap(v => v.views || [v]).flatMap(v => v.tracks)
      .flatMap(t => t.displays).flatMap(d => [d.error, ...[...(d.blockState?.values() || [])].map(b => b.error)]).filter(Boolean).map(String));
    assert.deepEqual(errors, []);
    outcome.checks.push({ label, passed: true });
  } catch (error) {
    outcome.checks.push({ label, passed: false });
    outcome.errors.push({ label, message: error.stack || String(error) });
  } finally {
    await capture(page, label).catch(error => log('console.log', `${label} capture: ${error.message}`));
    json(`${label}.blobs.json`, await page.evaluate(() => window.__schavBlobs));
    await Promise.allSettled(pendingFailures);
    await page.close();
  }
}

async function scaleMenu(page, label) {
  await page.getByTestId('track_menu_icon').first().click();
  await page.getByText('Score', { exact: true }).hover();
  await page.getByText('Scale type', { exact: true }).hover();
  await page.getByText(label, { exact: true }).click();
}

async function navigate(page, locus) {
  const inputs = page.locator('input');
  for (let i = 0; i < await inputs.count(); i++) {
    if (/(circle4096|circle4099|linear6000)/.test(await inputs.nth(i).inputValue())) {
      const before = await page.evaluate(() => JSON.stringify(window.JBrowseSession.views.flatMap(v => v.views || [v]).map(v => [v.bpPerPx, v.offsetPx])));
      await inputs.nth(i).fill(locus); await inputs.nth(i).press('Enter');
      await page.waitForFunction(before => JSON.stringify(window.JBrowseSession.views.flatMap(v => v.views || [v]).map(v => [v.bpPerPx, v.offsetPx])) !== before, before);
      return;
    }
  }
  throw new Error('location input unavailable');
}

try {
  browser = await chromium.launch({ headless: true, args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  await load('reference_only', 'config.json', 'reference-read-default', async page => {
    const cfg = config('reference_only'), coverage = cfg.tracks.find(t => t.metadata?.evidence === 'read coverage');
    await waitTrack(page, coverage.trackId);
    const closed = cfg.tracks.filter(t => ['read alignments', 'read composition'].includes(t.metadata?.evidence)).map(t => t.trackId);
    assert(await page.evaluate(ids => window.JBrowseSession.views[0].tracks.every(t => !ids.includes(t.configuration.trackId)), closed));
    assert.equal(await page.evaluate(id => window.JBrowseSession.views[0].tracks.find(t => t.configuration.trackId === id).displays[0].scaleType, coverage.trackId), 'linear');
    await waitOpenTracks(page);
    await capture(page, 'coverage-linear');
    await step(page, 'native log scale');
    await scaleMenu(page, 'Log scale');
    await page.waitForFunction(id => window.JBrowseSession.views[0].tracks.find(t => t.configuration.trackId === id).displays[0].scaleType === 'log', coverage.trackId);
    await waitTrack(page, coverage.trackId); await capture(page, 'coverage-native-log');
    await step(page, 'native linear scale');
    await scaleMenu(page, 'Linear scale');
    for (const track of cfg.tracks.filter(t => t.metadata?.evidence === 'read composition')) {
      await step(page, `open ${track.name}`);
      await page.evaluate(id => window.JBrowseSession.views[0].showTrack(id), track.trackId);
      await waitTrack(page, track.trackId);
    }
    await step(page, 'navigate circle4096:950..1150');
    await navigate(page, 'circle4096:950..1150');
    await waitOpenTracks(page); await capture(page, 'composition-on-demand');
  });
  await load('shared_circle', 'config.json', 'shared-reference-and-own', async page => {
    const cfg = config('shared_circle'), coverage = cfg.tracks.filter(t => t.metadata?.evidence === 'read coverage');
    for (const track of coverage) await waitTrack(page, track.trackId);
    const ref = coverage.find(t => t.metadata.coordinate_assembly[0] === 'reference');
    assert.equal(ref.adapter.subadapters.length, 4);
    const own = coverage.find(t => t.metadata.coordinate_assembly[0] === 'observed');
    assert(own.adapter.subadapters.every(s => s.name.startsWith('circle_sample / ')));
  });
  await load('own_only', 'config.json', 'own-first-linear', async page => {
    const cfg = config('own_only'), first = cfg.assemblies.find(a => a.displayName === 'own_linear');
    assert.equal(await page.evaluate(() => window.JBrowseSession.views[0].displayedRegions[0].assemblyName), first.name);
    const coverage = cfg.tracks.find(t => t.metadata?.evidence === 'read coverage' && t.assemblyNames.includes(first.name));
    assert(coverage.adapter.subadapters.every(s => s.name.startsWith('own_linear / ')));
    await waitTrack(page, coverage.trackId);
    await navigate(page, 'linear6000:1400..2300');
    await waitTrack(page, coverage.trackId);
  });
  await load('own_only', 'view.observed.own_circle.config.json', 'own-second-circle', async page => {
    const coverage = config('own_only').tracks.find(t => t.metadata?.evidence === 'read coverage' && t.metadata.coordinate_assembly[1] === 'own_circle');
    assert(coverage.adapter.subadapters.every(s => s.name.startsWith('own_circle / ')));
    await waitTrack(page, coverage.trackId);
    await navigate(page, 'circle4099:1..600');
    await waitTrack(page, coverage.trackId);
  });
  await load('coexist', 'config.json', 'M1-coexistence', async page => {
    assert(await page.evaluate(() => window.JBrowseSession.views[0].type === 'LinearSyntenyView'));
    await page.waitForSelector('[data-testid="synteny_canvas"]', { timeout: 45000 });
    const expected = config('coexist').defaultSession.views[0].init.views.flatMap(v => v.tracks);
    const actual = await page.evaluate(() => window.JBrowseSession.views[0].views.flatMap(v => v.tracks).map(t => t.configuration.trackId));
    assert.deepEqual(actual.sort(), expected.sort());
  });
} finally {
  await browser?.close(); await server.close();
  json('inspection.json', outcome);
  writeFileSync(join(artifacts, 'inspection.md'), `# M2 browser inspection\n\n${outcome.checks.map(c => `- ${c.passed ? 'PASS' : 'FAIL'}: ${c.label}`).join('\n')}\n\n${outcome.errors.length ? 'Errors retained in inspection.json.' : 'Programmatic checks passed.'} Screenshots still require agent visual inspection; add observations here before acceptance.\n`);
}
console.log(JSON.stringify(outcome, null, 2));
if (outcome.errors.length) process.exitCode = 1;
