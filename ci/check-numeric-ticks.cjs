const assert = require("node:assert/strict");
const fs = require("node:fs"), path = require("node:path");
const { chromium, firefox } = require("playwright");
const baseUrl = process.env.FIGURESTEAD_BASE_URL || "http://127.0.0.1:4179/";
const apiPath = process.env.FIGURESTEAD_TICK_API || "/web/src/index.js";
const output = process.env.FIGURESTEAD_TICK_OUTPUT;
(async () => {
  const results = []; let assertions = 0;
  const rawMetrics = [];
  const check = (condition, message) => { assertions++; assert.ok(condition, message); };
  const equal = (actual, expected, message) => { assertions++; assert.deepEqual(actual, expected, message); };
  for (const [engine, type] of Object.entries({ chromium, firefox })) {
    const browser = await type.launch({ headless: true });
    try {
      const page = await browser.newPage({ viewport: { width: 1200, height: 1000 }, deviceScaleFactor: 1, timezoneId: "America/Chicago", reducedMotion: "reduce" });
      await page.goto(baseUrl);
      const cases = await page.evaluate(async () => (await import("/ci/fixtures/numeric-ticks.js")).NUMERIC_TICK_CASES);
      for (const fixture of cases) for (const axis of ["x", "y"]) for (const [profile, width, height] of [["atlas", 320, 360], ["atlas", 960, 600], ["paper", 760, 520]]) {
        const result = await page.evaluate(async ({ fixture, axis, profile, width, height, apiPath }) => {
          document.body.replaceChildren(); document.body.style.margin = "0";
          const api = await import(apiPath), { numericTickContract } = await import("/ci/fixtures/numeric-ticks.js");
          const theme = (await (await fetch("/src/figurestead/themes/slipware.json")).json()).themes.slipware;
          const contract = numericTickContract(theme, fixture, axis, profile), original = JSON.stringify(contract);
          const canvas = document.createElement("canvas"); canvas.style.cssText = `width:${width}px;height:${height}px;display:block`; document.body.append(canvas);
          const ctx = canvas.getContext("2d"), paint = ctx.fillText.bind(ctx), calls = [];
          ctx.fillText = (text, x, y, ...rest) => {
            const m = ctx.measureText(text), t = ctx.getTransform();
            calls.push({ text: String(text), x, y, maxWidth: rest[0] ?? null,
              left: t.a * (x - m.actualBoundingBoxLeft) + t.e, right: t.a * (x + m.actualBoundingBoxRight) + t.e,
              top: t.d * (y - m.actualBoundingBoxAscent) + t.f, bottom: t.d * (y + m.actualBoundingBoxDescent) + t.f });
            return paint(text, x, y, ...rest);
          };
          let controller;
          try { controller = api.createFigurestead(canvas, contract, { autoplay: false, reducedMotion: true, dprCap: 1 }); }
          catch(error) { return { error: error.message, name: error.name }; }
          const panel = controller.getComposedScene().panels[0];
          const svgString = api.resolvedSceneToSvg(controller.getComposedScene());
          const div = document.createElement("div"); div.innerHTML = svgString; document.body.append(div);
          const svg = div.querySelector("svg"), box = svg.getBoundingClientRect();
          const plans = [...panel.axes.xTicks, ...panel.axes.yTicks];
          const axisNodes = doc => {
            const nodes = []; let node = doc.querySelector('[data-layer="axes"] > path').nextElementSibling;
            for (let i = 0; i < plans.length; i++, node = node.nextElementSibling) {
              if (node?.localName !== "text") throw Error("unexpected SVG tick structure");
              nodes.push(node);
            }
            return nodes;
          };
          const svgAnchor = node => {
            const lines = node.children.length ? [...node.children] : [node];
            return lines.reduce((sum, line) => sum + Number(line.getAttribute(axis)), 0) / lines.length;
          };
          const svgTicks = axisNodes(svg).map(node => {
            const b = node.getBoundingClientRect();
            return { text: node.textContent, anchor: svgAnchor(node), left: b.left - box.left, right: b.right - box.left, top: b.top - box.top, bottom: b.bottom - box.top };
          });
          const tickCalls = plans.map(tick => tick.numericDisplay.lines.map(line => calls.findLast(c => c.text === line.text && Math.abs(c.x - line.x) < .001 && Math.abs(c.y - line.y) < .001)));
          const standalone = api.exportFigureSvg(contract, { width, height });
          const xml = new DOMParser().parseFromString(standalone, "image/svg+xml");
          const standaloneNodes = axisNodes(xml);
          const standaloneLabels = standaloneNodes.map(t=>t.textContent);
          // The standalone export uses fallback text metrics, so its margins
          // may differ even with the same tick values and labels.
          const standalonePlot = fixture.type === "time"
            ? api.resolveTerminalScene(api.compileTerminalScene(contract), { width, height }).panels[0].axes.plot : null;
          const out = { plans: plans.map(t=>({ value:t.value,label:t.label,display:t.numericDisplay })), tickCalls, svgTicks,
            plot: panel.axes.plot, xCount: panel.axes.xTicks.length, standalonePlot, standaloneAnchors: standaloneNodes.map(svgAnchor),
            domains: panel.domain, dataUnchanged: original === JSON.stringify(contract), standaloneLabels,
            table: canvas.nextElementSibling.querySelector('table')?.textContent, description: svg.querySelector('desc')?.textContent };
          controller.destroy(); return out;
        }, { fixture, axis, profile, width, height, apiPath });
        const key = `${engine}/${fixture.name}/${axis}/${profile}/${width}`;
        check(!result.error, `${key}: unexpected rejection ${result.error}`);
        check(result.dataUnchanged && JSON.stringify(result.domains[axis]) === JSON.stringify(fixture.domain), `${key}: data/domain unchanged`);
        check(result.svgTicks.length === result.plans.length, `${key}: all SVG ticks present`);
        for (const [index, tick] of result.plans.entries()) {
          const parsed = tick.label.includes("T") || /^\d{4}-/.test(tick.label) ? Date.parse(tick.label) : Number(tick.label);
          // Values on the target time axis can legitimately be year-only strings.
          check(parsed === tick.value || fixture.type === "time" && Date.parse(tick.label) === tick.value, `${key}: truthful ${tick.label} / ${tick.value}`);
          check(result.svgTicks[index].text === tick.label && result.standaloneLabels[index] === tick.label, `${key}: resolved/Canvas/SVG agreement ${JSON.stringify({ tick:tick.label, live:result.svgTicks[index].text, standalone:result.standaloneLabels[index], labels:result.standaloneLabels })}`);
          check(result.tickCalls[index].every(Boolean) && result.tickCalls[index].map(c=>c.text).join("") === tick.label, `${key}: actual fillText, no later abbreviation`);
          for (const ink of [...result.tickCalls[index], result.svgTicks[index]]) {
            check(ink.left >= -.5 && ink.right <= width + .5 && ink.top >= -.5 && ink.bottom <= height + .5, `${key}: contained actual ink ${JSON.stringify(ink)}`);
            check(!ink.text.includes("…") && ink.maxWidth == null, `${key}: no ellipsis or paint compression`);
          }
        }
        if (fixture.type === "time") {
          const cornerInk = i => [result.svgTicks[i], ...result.tickCalls[i]];
          for (const x of cornerInk(0)) for (const y of cornerInk(result.xCount)) {
            check(x.left >= y.right || x.top >= y.bottom, `${key}: lower-left tick overlap, x gap ${x.left - y.right}, y gap ${x.top - y.bottom}`);
          }
          const first = axis === "x" ? 0 : result.xCount;
          const ticks = result.plans.slice(first, axis === "x" ? result.xCount : undefined);
          const [lo, hi] = fixture.domain;
          const position = ({ left, right, top, bottom }, value) => {
            const [from, to] = axis === "x" ? [left, right] : [bottom, top];
            return from + (value - lo) / (hi - lo) * (to - from);
          };
          const ink = i => [result.svgTicks[first + i], ...result.tickCalls[first + i]];
          check(ticks.length >= 2, `${key}: retain at least two UTC ticks`);
          for (const [i, { value, label }] of ticks.entries()) {
            check(Number.isSafeInteger(value) && value >= lo && value <= hi && (!i || ticks[i - 1].value < value)
              && Date.parse(label) === value, `${key}: ordered, exact UTC instant ${label}`);
            // A two-line timestamp is centered on its y instant. Compare both
            // painters with the original domain, independently of the scale.
            const expected = position(result.plot, value);
            const lines = result.tickCalls[first + i];
            const canvas = lines.reduce((sum, line) => sum + line[axis], 0) / lines.length;
            check(Math.abs(canvas - expected) < .001 && Math.abs(result.svgTicks[first + i].anchor - expected) < .001,
              `${key}: Canvas and SVG place ${label} at ${expected}`);
            check(Math.abs(result.standaloneAnchors[first + i] - position(result.standalonePlot, value)) < .001,
              `${key}: standalone SVG position for ${label}`);
            if (i) {
              const gap = axis === "x"
                ? Math.min(...ink(i).map(t => t.left)) - Math.max(...ink(i - 1).map(t => t.right))
                : Math.min(...ink(i - 1).map(t => t.top)) - Math.max(...ink(i).map(t => t.bottom));
              check(gap >= 0, `${key}: no overlap at ${label}, gap ${gap}`);
            }
          }
          if (width > 320 && fixture.name === "four-ms") {
            const instants = [0, 1, 2, 3, 4].map(ms => lo + ms);
            equal(ticks.map(t => t.value), instants, `${key}: every millisecond survives`);
            equal(ticks.map(t => t.label), instants.map(v => new Date(v).toISOString()), `${key}: exact ISO milliseconds`);
          }
          if (width > 320 && fixture.name === "great-falls") {
            equal(ticks.map(t => t.value), [8, 9, 10, 11].map(m => Date.UTC(2026, m, 1)), `${key}: UTC month starts`);
            equal(ticks.map(t => t.label), ["2026-09", "2026-10", "2026-11", "2026-12"], `${key}: calendar labels`);
          }
        }
        check(result.table && result.description, `${key}: evidence companion retained`);
        results.push({ key, ...result });
        if (output && axis === "x" && profile === "atlas" && width === 320 && ["years","counts","intraday","four-ms","great-falls"].includes(fixture.name)) {
          fs.mkdirSync(output,{recursive:true}); await page.locator("canvas").screenshot({ path:path.join(output,`${engine}-${fixture.name}.png`) });
        }
      }
      const raw = await page.evaluate(async ({ apiPath }) => {
        const root = apiPath.slice(0, apiPath.lastIndexOf("/") + 1);
        const { drawAxes } = await import(root + "marks.js"), { drawTemporalAxes } = await import(root + "extensions/temporal/shared.js");
        const theme = (await (await fetch("/src/figurestead/themes/slipware.json")).json()).themes.slipware;
        const canvas = document.createElement("canvas"); canvas.width = 1000; canvas.height = 600;
        const ctx = canvas.getContext("2d"), rows = [], t = Date.UTC(2024, 2, 1);
        const config = { theme, profile: { gridX: false, gridY: false }, spec: {} };
        const layout = { width: 1000, height: 600, scale: 1, font: { axis: 12 }, plot: { left: 50, right: 900, top: 80, bottom: 500 } };
        for (const route of ["ordinary", "temporal"]) for (const align of ["left", "right", "center"]) for (const baseline of ["alphabetic", "bottom"]) {
          ctx.clearRect(0, 0, 1000, 600); ctx.font = "10px sans-serif"; ctx.textAlign = align; ctx.textBaseline = baseline;
          const scales = { x: v => route === "ordinary" ? 100 + (v - 2000) * 40 : 100 + (v - t) / 27000,
            y: v => 500 - (v - 1040) * 10, xDomain: [t, t + 21600000], xTicks: [t, t + 10800000, t + 21600000], yTicks: [1040, 1060] };
          const draw = geometry => route === "ordinary"
            ? drawAxes(ctx, { config, layout: geometry, scales, xTicks: [2000, 2010, 2020], yTicks: scales.yTicks })
            : drawTemporalAxes(ctx, { contract: config, layout: geometry, scales });
          draw(layout);
          const restored = ctx.textAlign === align && ctx.textBaseline === baseline && ctx.font === "10px sans-serif";
          const png = canvas.toDataURL(); let rejected = false;
          try { draw({ ...layout, plot: { ...layout.plot, left: 5 } }); } catch(e) { rejected = /insufficient y numeric tick space/.test(e.message); }
          rows.push({ route, align, baseline, png, restored, rejected,
            rejectedStateRestored: ctx.textAlign === align && ctx.textBaseline === baseline && ctx.font === "10px sans-serif" });
        }
        const api = await import(apiPath);
        let fractionalError;
        try { api.formatTimeTick(.5); }
        catch(e) { fractionalError = e.message; }
        return { rows, fractionalError, shortTicks: api.timeTicks([0, 2], 5) };
      }, { apiPath });
      equal(raw.shortTicks, [0, 1, 2], `${engine}: short domains use only representable milliseconds`);
      check(/fractional-millisecond formatting is unsupported/.test(raw.fractionalError), `${engine}: reject distinct sub-millisecond ticks rather than truncate`);
      for (const row of raw.rows) {
        check(row.restored && row.rejected && row.rejectedStateRestored, `${engine}/${row.route}/${row.align}/${row.baseline}: inherited Canvas text state restored`);
        check(row.png === raw.rows.find(r => r.route === row.route).png, `${engine}/${row.route}: caller alignment must not change capacity or output`);
        const { png, ...record } = row; rawMetrics.push({ engine, ...record });
      }
    } finally { await browser.close(); }
  }
  if(output){fs.mkdirSync(output,{recursive:true});fs.writeFileSync(path.join(output,'numeric-ticks.json'),JSON.stringify({assertions,results,rawMetrics},null,2));}
  console.log(JSON.stringify({suite:"native-numeric-ticks",cases:results.length,rawMetricCases:rawMetrics.length,assertions,result:"PASS"}));
})().catch(error=>{console.error(error);process.exitCode=1;});
