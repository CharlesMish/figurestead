import assert from "node:assert/strict";
import fs from "node:fs";
import { compileFigureModel, compileTerminalScene, resolveTerminalScene, resolvedSceneToSvg, exportFigureSvg, timeTicks, formatTimeTick } from "../src/index.js";
import { formatNumericTicks, formatTimeTicks, ticks } from "../src/scales.js";
import { drawAxes } from "../src/marks.js";
import { drawTemporalAxes } from "../src/extensions/temporal/shared.js";
import { NUMERIC_TICK_CASES, numericTickContract } from "../../ci/fixtures/numeric-ticks.js";
const theme = JSON.parse(fs.readFileSync("src/figurestead/themes/slipware.json")).themes.slipware;
let cases = 0;
for (const fixture of NUMERIC_TICK_CASES) for (const axis of ["x", "y"]) for (const [profile, width, height] of [["atlas", 320, 360], ["atlas", 960, 600], ["paper", 760, 520]]) {
  const contract = numericTickContract(theme, fixture, axis, profile), original = structuredClone(contract);
  const scene = compileTerminalScene(contract);
  const marks = structuredClone(scene.panels[0].marks);
  const resolved = resolveTerminalScene(scene, { width, height });
  const panel = resolved.panels[0], actual = panel.axes[`${axis}Ticks`];
  const values = (fixture.type === "time" ? timeTicks : ticks)(fixture.domain, 5);
  const shown = actual.map(t => t.value);
  if (fixture.type === "time" && width === 320) {
    assert.ok(shown.length >= 2 && shown.length <= values.length);
    const stride = (values.length - 1) / (shown.length - 1);
    assert.ok(Number.isInteger(stride));
    assert.deepEqual(shown, values.filter((v, i) => i % stride === 0));
  } else assert.deepEqual(shown, values, `${fixture.name}: tick coordinates`);
  if (fixture.both) {
    assert.ok(panel.axes.xTicks[0].numericDisplay.bounds.left >= panel.axes.plot.left);
    assert.ok(panel.axes.yTicks[0].numericDisplay.bounds.right < panel.axes.plot.left);
  }
  assert.deepEqual(panel.domain[axis], fixture.domain);
  assert.deepEqual(contract, original);
  assert.deepEqual(scene.panels[0].marks, marks);
  assert.equal(new Set(actual.map(t => t.label)).size, shown.length);
  for (const tick of actual) {
    const parsed = fixture.type === "time" ? Date.parse(tick.label) : Number(tick.label);
    assert.equal(parsed, tick.value, `${fixture.name}: numeric truth, not just uniqueness`);
    assert.equal(tick.numericDisplay.lines.map(l => l.text).join(""), tick.label);
    assert.doesNotMatch(tick.label, /…/);
    assert.ok(tick.numericDisplay.bounds.left >= 0 && tick.numericDisplay.bounds.right <= width);
  }
  const svg = resolvedSceneToSvg(resolved);
  for (const tick of actual) for (const line of tick.numericDisplay.lines) assert.ok(svg.includes(`>${line.text}</`));
  cases++;
}
// A long numeric x label must also fit below a single- or double-line UTC
// y label without being shifted into its neighbor on a compact plot.
for (const name of ["intraday", "great-falls"]) {
  const c = numericTickContract(theme, NUMERIC_TICK_CASES.find(f => f.name === "zero-crossing"));
  const p = c.panels[0], { domain } = NUMERIC_TICK_CASES.find(f => f.name === name);
  p.yScale = { type: "time", domain };
  p.data.series[0].y = [...domain];
  const { axes } = resolveTerminalScene(compileTerminalScene(c), { width: 320, height: 360 }).panels[0];
  assert.ok(axes.xTicks[0].numericDisplay.bounds.top > axes.yTicks[0].numericDisplay.bounds.bottom);
}
assert.deepEqual(formatNumericTicks([2000, 2010, 2020]), ["2000", "2010", "2020"]);
assert.deepEqual(formatNumericTicks([1040, 1060]), ["1040", "1060"]);
assert.deepEqual(formatNumericTicks([.01, .015, .02]), ["0.01", "0.015", "0.02"]);
assert.deepEqual(formatNumericTicks([0, 5, 10]), ["0", "5", "10"]);
assert.deepEqual(formatNumericTicks([-0.004, -0.002, 0, .002, .004]), ["-4.0e-3", "-2.0e-3", "0", "2.0e-3", "4.0e-3"]);
for (const values of [[1.00000000000001, 1.00000000000002], [Number.MIN_VALUE, Number.MIN_VALUE * 2], [-1e300, 1e300], [0, 0, 0]]) {
  assert.deepEqual(formatNumericTicks(values).map(Number), values);
}
for (const domain of [[Date.UTC(2024, 0, 1), Date.UTC(2025, 0, 1)], [0, 1000]]) {
  for (const v of domain) assert.equal(Date.parse(formatTimeTick(v, domain)), v);
}
const instant = Date.UTC(2024, 2, 1);
assert.equal(Date.parse(formatTimeTick(instant + 123)), instant + 123);
assert.deepEqual(formatTimeTicks([instant, instant]), ["2024-03", "2024-03"]);
// Epoch-sized coordinates must retain all milliseconds, including when
// none of the original values is a multiple of ten.
const limit = 8640000000000000;
for (const start of [instant, instant + 3, -instant - 7, -4, -2, -limit, limit - 4]) {
  const expected = Array.from({ length: 5 }, (_, i) => start + i);
  assert.deepEqual(timeTicks([start, start + 4], 5), expected);
  assert.deepEqual(timeTicks([start + 4, start], 5), [...expected].reverse());
  assert.deepEqual(formatTimeTicks(expected).map(Date.parse), expected);
}
assert.deepEqual(timeTicks([instant - .32, instant + 4.32], 5), [0, 1, 2, 3, 4].map(i => instant + i));
assert.deepEqual(timeTicks([0, 2], 5), [0, 1, 2]);
assert.deepEqual(timeTicks([instant, instant]), [instant]);
assert.deepEqual(timeTicks([instant, instant + 4], 1), [instant]);
for (const count of [0, NaN, Infinity, 1.5, 10001]) assert.throws(() => timeTicks([0, 1], count), RangeError);
for (const domain of [[0, limit + 1], [0, .5], [.1, .4], [0]]) assert.throws(() => timeTicks(domain), RangeError);
assert.throws(() => timeTicks(new Array(2)), TypeError);
for (const value of [.5, -.5, 1.5]) assert.throws(() => formatTimeTick(value), /fractional-millisecond formatting is unsupported/);
const subMillisecond = numericTickContract(theme, { type: "time", domain: [.1, .4] });
assert.throws(() => resolveTerminalScene(compileTerminalScene(subMillisecond)), /too few whole milliseconds/);
assert.throws(() => exportFigureSvg(subMillisecond), /too few whole milliseconds/);

// Check calendar boundaries independently of the selector.
for (const [domain, expected] of [
  [["2024-02-27", new Date("2024-03-02")], ["2024-02-27", "2024-02-28", "2024-02-29", "2024-03-01", "2024-03-02"]],
  [["2024-03-09", "2024-03-13"], ["2024-03-09", "2024-03-10", "2024-03-11", "2024-03-12", "2024-03-13"]],
  [["1969-12-01", "1970-01-01"], ["1969-12-01", "1969-12-08", "1969-12-15", "1969-12-22", "1969-12-29"]],
  [["2024-01-01", "2024-05-01"], ["2024-01", "2024-02", "2024-03", "2024-04", "2024-05"]],
  [["2023-12-31", "2024-12-31"], ["2024-01", "2024-04", "2024-07", "2024-10"]],
  [["0098-01-01", "0102-01-01"], ["0098", "0099", "0100", "0101", "0102"]],
  [["-000001-12-01", "0000-03-01"], ["-000001-12", "0000-01", "0000-02", "0000-03"]],
]) {
  const selected = timeTicks(domain, 5);
  assert.deepEqual(selected, expected.map(Date.parse));
  assert.deepEqual(formatTimeTicks(selected), expected);
}
const contract = numericTickContract(theme, NUMERIC_TICK_CASES.find(f => f.name === "years"));
assert.throws(() => resolveTerminalScene(compileTerminalScene(contract), { width: 320, height: 360,
  measureText: text => ({ width: text.length * 100, actualBoundingBoxAscent: 10, actualBoundingBoxDescent: 2 }) }),
  /insufficient [xy] numeric tick space; enlarge the figure/);
// Small paper figures retain their existing outside legend. Full numeric text
// must either fit in the remaining space or reject, never become an ellipsis.
for (const name of ["ordinary", "negative", "years", "counts", "fractional", "intraday", "multiple-years", "four-ms"]) {
  const c = numericTickContract(theme, NUMERIC_TICK_CASES.find(f => f.name === name), "x", "paper");
  const r = resolveTerminalScene(compileTerminalScene(c), { width: 336, height: 260 });
  assert.ok(r.panels[0].axes.xTicks.length >= 2);
  assert.ok(r.panels[0].axes.xTicks.every(t => t.numericDisplay.lines.map(l => l.text).join("") === t.label));
}
const tightPaper = numericTickContract(theme, NUMERIC_TICK_CASES.find(f => f.name === "multiple-years"), "x", "paper");
assert.throws(() => resolveTerminalScene(compileTerminalScene(tightPaper), { width: 336, height: 260,
  measureText: text => ({ width: text.includes("-") ? 600 : 12, actualBoundingBoxAscent: 10, actualBoundingBoxDescent: 2 }) }),
  /insufficient x numeric tick space/);

// Renderer-definition draw paths also use whole-axis precision and paint full
// strings, even when bypassing the controller's resolved-scene path.
const calls = [], context = new Proxy({ font: "original", measureText: text => ({ width: text.length * 6,
  actualBoundingBoxAscent: 8, actualBoundingBoxDescent: 2 }), fillText: (...args) => calls.push(args) },
  { get: (target, key) => key in target ? target[key] : () => {} });
const layout = { width: 1000, height: 600, scale: 1, font: { axis: 12 }, plot: { left: 100, right: 900, top: 80, bottom: 500 } };
const config = { theme, profile: { gridX: true, gridY: true, gridAlpha: .4 }, spec: {} };
drawAxes(context, { config, layout, scales: { x: v => 100 + (v - 2000) * 40, y: v => 500 - (v - 1040) * 10 }, xTicks: [2000, 2010, 2020], yTicks: [1040, 1060] });
assert.deepEqual(calls.map(c => c[0]), ["1040", "1060", "2000", "2010", "2020"]);
assert.ok(calls.every(c => c.length === 3), "no Canvas maxWidth compression");
calls.length = 0;
drawTemporalAxes(context, { contract: config, layout, scales: { x: v => 100 + (v - instant) / 27000, y: v => 500 - v * 100,
  xDomain: [instant, instant + 21600000], xTicks: [instant, instant + 10800000, instant + 21600000], yTicks: [0, 1, 2] } });
assert.deepEqual(calls.slice(0, 6).map(c => c[0]), ["2024-03-01T", "00:00Z", "2024-03-01T", "03:00Z", "2024-03-01T", "06:00Z"]);
assert.ok(calls.every(c => c.length === 3));

// Calling a core renderer directly must preserve UTC coordinates and labels too.
for (const [renderer, axis] of [["line", "x"], ["scatter", "x"], ["strip_summary", "y"]]) {
  const expected = Array.from({ length: 5 }, (_, i) => instant + i);
  const domain = [instant, instant + 4], input = numericTickContract(theme, { type: "time", domain }, axis);
  const panel = input.panels[0];
  panel.renderer = renderer;
  panel[`${axis}Scale`].domain = domain.map(v => new Date(v).toISOString());
  if (renderer === "scatter") panel.data = { x: domain, y: [0, 1], summary: "linear_fit" };
  if (renderer === "strip_summary") panel.data = { groups: ["A", "B"], group: ["A", "B"], values: domain };
  input.profile.gridY = false;
  const { definition, contract, prepared } = compileFigureModel(input).preparedPanels[0];
  const env = { contract, prepared, layout, progress: 1, settled: true };
  calls.length = 0;
  const scales = definition.draw(context, env);
  assert.deepEqual(scales[`${axis}Domain`], domain);
  assert.deepEqual(scales[`${axis}Ticks`], expected);
  assert.ok(calls.map(([s]) => s).join("").includes(expected.map(v => new Date(v).toISOString()).join("")));
  if (renderer === "line") {
    const grid = [];
    context.lineTo = x => { if (context.strokeStyle === theme.grid) grid.push(x); };
    calls.length = 0;
    definition.draw(context, { ...env, layout: { ...layout, plot: { ...layout.plot, right: 340 } } });
    const positions = calls.filter(([s]) => s === "2024-03-01T").map(([, x]) => x);
    assert.ok(positions.length >= 2 && positions.length < expected.length);
    assert.deepEqual(grid, positions);
    delete context.lineTo;
  }
}

// A hidden shared axis uses the same horizontal tick budget for its grid.
// It doesn't need vertical clearance for unpainted labels.
for (const showX of [true, false]) {
  const grid = [];
  context.lineTo = x => { if (context.strokeStyle === theme.grid) grid.push(x); };
  calls.length = 0;
  drawTemporalAxes(context, { contract: { ...config, profile: { ...config.profile, gridY: false } },
    showX, layout: { ...layout, height: showX ? 600 : 500, plot: { ...layout.plot, right: 340 } },
    scales: { x: v => 100 + (v - instant) * 60, y: v => 500 - v * 100,
      xDomain: [instant, instant + 4], xTicks: [0, 1, 2, 3, 4].map(i => instant + i), yTicks: [0, 1, 2] } });
  assert.deepEqual(grid, [100, 220, 340]);
  assert.equal(calls.filter(([s]) => s === "2024-03-01T").length, showX ? 3 : 0);
  delete context.lineTo;
}
console.log(`numeric ticks: ${cases} resolved cases plus precision, compatibility, compact-paper, direct-paint and capacity controls PASS`);
