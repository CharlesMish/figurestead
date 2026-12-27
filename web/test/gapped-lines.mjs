import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {
  canonicalTerminalEvidence, compileFigureModel, compileTerminalScene, exportFigureArtifacts,
  resolveSceneFrame, resolveTerminalScene,
} from '../src/index.js';
import { cloneValue } from '../src/schema.js';
import { lineIdentityContract } from '../../ci/fixtures/line-identity.js';

const themeFile = new URL('../../src/figurestead/themes/lavender_fog_notebook.json', import.meta.url);
const theme = JSON.parse(readFileSync(themeFile)).themes.lavender_fog_notebook;
const size = { width: 1280, height: 720 };

function lines(x, values, stride = 1, scale = 'linear') {
  const input = lineIdentityContract(theme);
  input.style.markerStride = stride;
  const series = Object.entries(values).map(([key, y]) => ({ key, label: key, y }));
  input.panels[0].data = { x, series, revealOrder: 'x' };
  input.panels[0].xScale.type = scale;
  return input;
}

// Derive the oracle from original row positions. Compacting a series before
// computing adjacency would create the very bridge this test should catch.
function expectedMarks({ x, series }) {
  const points = [], edges = [], missing = [];
  for (const { key, y } of series) {
    for (let i = 0; i < x.length; i++) {
      if (y[i] === null) {
        missing.push({ series: key, index: i, x: x[i] });
        continue;
      }
      points.push([`line/point/${key}/${i}`, key, x[i], y[i]]);
      if (i > 0 && y[i - 1] !== null) {
        edges.push([`line/segment/${key}/${i - 1}/${i}`, key, x[i - 1], y[i - 1], x[i], y[i]]);
      }
    }
  }
  return { points: points.sort(), edges: edges.sort(), missing };
}

const pointsOf = panel => panel.marks.filter(m => m.kind === 'point')
  .map(m => [m.id, m.series, m.x, m.y]).sort();
const edgesOf = panel => panel.marks.filter(m => m.kind === 'segment')
  .map(m => [m.id, m.series, m.from.x, m.from.y, m.to.x, m.to.y]).sort();

function check(input) {
  const expected = expectedMarks(input.panels[0].data);
  const { scene, resolved, manifest, svg } = exportFigureArtifacts(input, size);
  const terminal = scene.panels[0], visible = resolved.panels[0];
  assert.deepEqual(terminal.missingObservations ?? [], expected.missing);
  assert.deepEqual(pointsOf(terminal), expected.points);
  assert.deepEqual(edgesOf(terminal), expected.edges);
  assert.deepEqual(edgesOf(visible), expected.edges);
  if (input.style.markerStride === 1) assert.deepEqual(pointsOf(visible), expected.points);
  assert.ok(manifest.evidenceCoverage.clean && manifest.evidenceCoverage.complete);
  const svgIds = Array.from(svg.matchAll(/data-mark-id="(line\/(?:point|segment)\/[^"]+)"/g), m => m[1]);
  assert.deepEqual(svgIds.sort(), visible.marks.map(m => m.id).sort());
  assert.doesNotMatch(svg, /NaN|Infinity/);
  // Check actual stroke endpoints as well as their IDs.
  const paths = new Map(Array.from(svg.matchAll(/<path data-mark-id="(line\/segment\/[^"]+)" d="([^"]+)"/g),
    m => [m[1], m[2].split(/\s+/)]));
  for (const [id, , x1, y1, x2, y2] of expected.edges) {
    const path = paths.get(id);
    const { x, y } = visible.axes;
    assert.deepEqual([path[1], path[2], ...path.slice(-2)].map(Number), [x(x1), y(y1), x(x2), y(y2)], id);
  }
  return { terminal, visible, svg };
}

// Synthetic daily series retaining the Great Falls study's Nov 3–5 window.
const dates = Array.from({ length: 97 }, (_, i) => Date.UTC(2026, 8, 1 + i));
const gust = dates.map((_, i) => 10 + i % 7);
const median = dates.map((_, i) => 13 + (i % 5) / 4);
gust.splice(63, 3, 12.5, null, 16.5);
median.splice(63, 3, 13.2, 14.3, 14.35);
const daily = check(lines(dates, { gust, median }, 1, 'time'));
assert.deepEqual(daily.visible.axes.xTicks.map(tick => tick.label), ['2026-09', '2026-10', '2026-11', '2026-12']);
for (const [key, pointCount, edgeCount] of [['gust', 96, 94], ['median', 97, 96]]) {
  assert.equal(pointsOf(daily.terminal).filter(p => p[1] === key).length, pointCount);
  assert.equal(edgesOf(daily.terminal).filter(e => e[1] === key).length, edgeCount);
}

// Preserve raw coordinates in the public table data and actual dates in prose.
const source = lines(dates, { gust, median }, 1, 'time');
source.view = { ...source.view, motion: 'semantic', strategy: 'points_then_connect' };
const { scene, preparedPanels } = compileFigureModel(source);
const facts = preparedPanels[0].description;
assert.deepEqual(facts.rows[64], [dates[64], 'Missing', 14.3]);
assert.match(facts.summary, /193 observed, 1 missing/);
assert.match(facts.summary, /gust: 96 observed, 1 missing at 2026-11-04/);
assert.match(facts.summary, /median: 97 observed, 0 missing/);
assert.match(daily.svg, /<desc[^>]*>[^<]*2026-11-04/);
const resolved = resolveTerminalScene(scene, size);
for (const progress of [0, .25, .75, 1]) {
  assert.deepEqual(edgesOf(resolveSceneFrame(resolved, progress).panels[0]), edgesOf(daily.terminal));
}
assert.deepEqual(canonicalTerminalEvidence(scene).panels[0].missingObservations,
  [{ series: 'gust', index: 64, x: dates[64] }]);

// A missing row is part of the shared domain even if no series marked it.
const cropped = lines([1, 2, 3], { a: [null, 0, 1] });
cropped.panels[0].data.xDomain = [2, 3];
assert.throws(() => compileTerminalScene(cropped), /missingObservations.*clipping may not hide evidence/);
const repeated = lines([0, 1, 1, 2], { a: [0, null, 2, 3] });
assert.match(check(repeated).terminal.factualSummary, /1 \(row 2\)/);
const t = dates[64];
const short = lines([t, t + 2, t + 4], { a: [0, null, 2] }, 1, 'time');
const milliseconds = check(short);
assert.deepEqual(milliseconds.visible.axes.xTicks.map(tick => tick.value), [t, t + 1, t + 2, t + 3, t + 4]);
assert.match(milliseconds.terminal.factualSummary, /00:00:00\.002Z/);

// Negative control: deleting Nov 4 globally gains one gust edge and loses
// one median edge. Both charts have 190 edges, only one preserves adjacency.
const omit = a => a.filter((_, i) => i !== 64);
const dropped = lines(omit(dates), { gust: omit(gust), median: omit(median) }, 1, 'time');
const wrongEdges = edgesOf(compileTerminalScene(dropped).panels[0]);
assert.equal(wrongEdges.length, edgesOf(daily.terminal).length);
assert.notDeepEqual(wrongEdges, edgesOf(daily.terminal));
assert.ok(wrongEdges.some(([, key, x1, , x2]) => key === 'gust' && x1 === dates[63] && x2 === dates[65]));

const sparse = check(lines(dates, { gust, median }, 10, 'time'));
const shown = pointsOf(sparse.visible);
assert.deepEqual(shown.find(([id]) => id === 'line/point/median/64'),
  ['line/point/median/64', 'median', Date.UTC(2026, 10, 4), 14.3]);
for (const i of [63, 65, 70]) assert.ok(shown.some(([id]) => id === `line/point/gust/${i}`));
assert.ok(!shown.some(([id]) => id === 'line/point/gust/71'));

// Missing at both ends, consecutive gaps, and a single isolated observation.
// The control has the same authored x span and observed y extrema.
const x = [0, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 25];
const y = [null, 9, 11, 14, null, null, 12, null, 17, 20, 23, null];
const broken = check(lines(x, { a: y }, 99));
const complete = check(lines(x, { a: y.map(v => v ?? 12) }));
assert.deepEqual(broken.terminal.domain, complete.terminal.domain);
assert.deepEqual(pointsOf(broken.visible).map(p => p[2]).sort((a, b) => a - b), [5, 7, 10, 12, 14]);
assert.equal(edgesOf(complete.visible).length, x.length - 1, 'irregular spacing alone must not break a line');

const isolated = check(lines([0, 1, 2], { a: [null, 0, null] }, 10));
assert.deepEqual(pointsOf(isolated.visible), [['line/point/a/1', 'a', 1, 0]]);
assert.equal(isolated.terminal.legend[0].lineSample, false);
assert.doesNotMatch(isolated.svg, /<path data-mark-id="line-legend-0"/);

// Two rising runs separated by a reversal. Borrowing a slope across the gap
// would flatten the controls on its two sides instead of following each run.
const curved = lines([0, 1, 2, 3, 4, 5, 6], { a: [2, 4, 8, null, 3, 6, 9] });
curved.panels[0].encoding.interpolation = 'monotone';
curved.style.series.a = { lineStyle: 'dash' };
const { visible, svg } = check(curved);
const segments = visible.marks.filter(m => m.kind === 'segment');
for (const [i, m] of segments.entries()) {
  const path = svg.match(new RegExp(`<path data-mark-id="${m.id}"[^>]+>`))[0];
  assert.match(path, / C /);
  assert.match(path, /stroke-dasharray=/);
  if (i % 2 === 0) {
    assert.equal(m.pathDistance, 0);
    assert.doesNotMatch(path, /stroke-dashoffset=/);
  } else {
    assert.ok(m.pathDistance > 0);
    assert.ok(path.includes(`stroke-dashoffset="${m.pathDistance}"`));
  }
}
const before = segments[1].geometry, after = segments[2].geometry;
assert.ok(Math.abs(before.c2y - (before.y1 + 2 * before.y2) / 3) < 1e-8);
assert.ok(Math.abs(after.c1y - (2 * after.y1 + after.y2) / 3) < 1e-8);

// The fallback used by controller updates must preserve invalid slots for
// validation. A lossy JSON clone would silently turn them into accepted gaps.
const structured = globalThis.structuredClone;
try {
  globalThis.structuredClone = undefined;
  for (const values of [[1, , 3], [1, NaN, 3], [1, Infinity, 3], [1, undefined, 3]]) {
    const copy = cloneValue(lines([0, 1, 2], { a: values }));
    assert.throws(() => compileTerminalScene(copy), error =>
      error.name === 'FiguresteadConfigError' && error.path === 'config.panels[0].data.series[0].y[1]');
  }
  assert.equal(compileTerminalScene(cloneValue(source)).panels[0].missingObservations.length, 1);
} finally {
  globalThis.structuredClone = structured;
}

console.log(JSON.stringify({ suite: 'gapped-lines', result: 'PASS',
  observations: pointsOf(daily.terminal).length, edges: edgesOf(daily.terminal).length }));
