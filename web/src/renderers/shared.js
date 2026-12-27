import { extent, linearScale, parseTime, ticks, timeScale, timeTicks } from "../scales.js";
import { deriveSeed, mulberry32 } from "../random.js";

export function numericScales(points, contract, layout, { categorical = false, domains = {} } = {}) {
  const { data, xScale, yScale } = contract;
  const xs = points.map((p) => p.x), ys = points.map((p) => p.y);
  const xTime = !categorical && xScale?.type === "time", yTime = yScale?.type === "time";
  const xd = domains.x ?? (categorical ? [-0.5, data.groups.length - 0.5]
    : (xTime ? xScale.domain : null) ?? data.xDomain ?? extent(xs));
  const yd = domains.y ?? (yTime ? yScale.domain : null) ?? data.yDomain ?? extent(ys);
  // Direct renderers also use the returned domains for mark arithmetic (e.g. a fit).
  const xDomain = xTime ? xd.map(value => parseTime(value)) : xd;
  const yDomain = yTime ? yd.map(value => parseTime(value)) : yd;
  return {
    x: (xTime ? timeScale : linearScale)(xDomain, [layout.plot.left, layout.plot.right]),
    y: (yTime ? timeScale : linearScale)(yDomain, [layout.plot.bottom, layout.plot.top]),
    xTicks: categorical ? xs : xTime ? timeTicks(xDomain, 5) : ticks(xDomain, 6),
    yTicks: yTime ? timeTicks(yDomain, 5) : ticks(yDomain, 6),
    xDomain, yDomain,
  };
}

export function arrival(points, contract, order = "random") {
  const random = mulberry32(deriveSeed(contract.motion.seed, `${contract.renderer}:marks`));
  const [start, end] = contract.timeline.marksEnter; const span = end - start;
  const ranks = points.map((_, i) => i);
  if (order === "x") ranks.sort((a, b) => points[a].x - points[b].x || points[a].colorIndex - points[b].colorIndex || a - b);
  else for (let i = ranks.length - 1; i > 0; i -= 1) { const j = Math.floor(random() * (i + 1)); [ranks[i], ranks[j]] = [ranks[j], ranks[i]]; }
  const rank = new Map(ranks.map((index, i) => [index, i]));
  return points.map((point, index) => ({ ...point, delay: start + (rank.get(index) / Math.max(1, points.length - 1)) * span * 0.62, duration: Math.max(0.08, span * 0.52), startOffset: 0.15 + random() * 0.85 }));
}

export const median = (values) => { const a = [...values].sort((x, y) => x - y); const m = Math.floor(a.length / 2); return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2; };
