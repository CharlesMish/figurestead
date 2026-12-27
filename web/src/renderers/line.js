import { arrival, numericScales } from "./shared.js";
import { clamp01, drawAxes, drawScopePoint, drawText, pointMotionState, smooth } from "../marks.js";
import { styleForSeries } from "../series-style.js";
import { linePathLength } from "../line-path.js";
import { extent } from "../scales.js";

export function prepareLine(contract) {
  const stride = contract.style?.markerStride ?? 1;
  const points = [], missingObservations = [], missingRows = new Set();
  const legend = contract.data.series.map((series, colorIndex) => {
    let previous, connected = false;
    contract.data.x.forEach((x, index) => {
      const y = series.y[index];
      if (y === null) {
        missingObservations.push({ series: series.key, index, x });
        missingRows.add(index);
        return;
      }
      const breakBefore = previous !== undefined && index !== previous + 1;
      if (previous !== undefined && !breakBefore) connected = true;
      points.push({ x, y, colorIndex, series: series.key, index, ...(breakBefore ? { breakBefore } : {}) });
      previous = index;
    });
    return { label: series.label, colorIndex, ...(!connected && series.y.includes(null) ? { lineSample: false } : {}) };
  });
  // Preserve the source cadence, plus both sides of a break and observed
  // peers on rows where another series is missing.
  if (stride > 1) for (const point of points) {
    const { index, colorIndex } = point;
    const { y } = contract.data.series[colorIndex];
    if (index % stride !== 0 && index !== y.length - 1 && y[index - 1] !== null
        && y[index + 1] !== null && !missingRows.has(index)) point.markerVisible = false;
  }
  return {
    points: arrival(points, contract, contract.data.revealOrder), legend,
    ...(missingObservations.length ? { missingObservations } : {}),
  };
}

export function lineSegmentState(left, right, progress, scales, compileDuration = 0.055) {
  const availableAt = Math.max(left.delay + left.duration, right.delay + right.duration);
  const compile = right.breakBefore ? 0 : smooth(clamp01((progress - availableAt) / compileDuration));
  const x1 = scales.x(left.x), y1 = scales.y(left.y);
  const finalX2 = scales.x(right.x), finalY2 = scales.y(right.y);
  return {
    visible: compile > 0,
    compile,
    x1,
    y1,
    x2: x1 + (finalX2 - x1) * compile,
    y2: y1 + (finalY2 - y1) * compile,
    finalX2,
    finalY2,
    availableAt,
  };
}

// A single traversal defines the segments in preparation order, including
// which observations may influence each monotone derivative and dash phase.
export function* lineSegments(points, interpolation) {
  let start = 0;
  for (let end = 1; end <= points.length; end += 1) {
    if (end < points.length && !points[end].breakBefore) continue;
    const controls = interpolation === "monotone" ? monotoneSegmentControls(points.slice(start, end)) : null;
    for (let i = start + 1; i < end; i += 1) {
      yield {
        left: points[i - 1], right: points[i], control: controls?.[i - start - 1],
        first: i === start + 1, tolerance: 0.001 / (end - start - 1),
      };
    }
    start = end;
  }
}

export function segmentGeometry(from, to, control, axes) {
  return {
    x1: axes.x(from.x), y1: axes.y(from.y), x2: axes.x(to.x), y2: axes.y(to.y),
    ...(control ? { c1x: axes.x(control.c1.x), c1y: axes.y(control.c1.y), c2x: axes.x(control.c2.x), c2y: axes.y(control.c2.y) } : {}),
  };
}

export function monotoneSegmentControls(points) {
  if (points.length < 2) return [];
  const delta = [];
  for (let index = 0; index < points.length - 1; index += 1) {
    const width = points[index + 1].x - points[index].x;
    if (!(width > 0)) return null;
    delta.push((points[index + 1].y - points[index].y) / width);
  }
  const tangent = points.map((_, index) => {
    if (index === 0) return delta[0];
    if (index === points.length - 1) return delta[delta.length - 1];
    // A shared derivative at a reversal must suit both adjacent intervals.
    // Magnitude limiting alone cannot repair an opposite-sign derivative.
    if ((delta[index - 1] < 0 && delta[index] > 0) || (delta[index - 1] > 0 && delta[index] < 0)) return 0;
    return (delta[index - 1] + delta[index]) / 2;
  });
  delta.forEach((slope, index) => {
    if (slope === 0) {
      tangent[index] = 0;
      tangent[index + 1] = 0;
      return;
    }
    const left = tangent[index] / slope, right = tangent[index + 1] / slope;
    const length = left * left + right * right;
    if (length > 9) {
      const scale = 3 / Math.sqrt(length);
      tangent[index] = scale * left * slope;
      tangent[index + 1] = scale * right * slope;
    }
  });
  return delta.map((_, index) => {
    const left = points[index], right = points[index + 1], width = right.x - left.x;
    return {
      c1: { x: left.x + width / 3, y: left.y + tangent[index] * width / 3 },
      c2: { x: right.x - width / 3, y: right.y - tangent[index + 1] * width / 3 },
    };
  });
}

function splitCubic(p0, c1, c2, p1, progress) {
  const mix = (left, right) => ({ x: left.x + (right.x - left.x) * progress, y: left.y + (right.y - left.y) * progress });
  const a = mix(p0, c1), b = mix(c1, c2), c = mix(c2, p1);
  const d = mix(a, b), e = mix(b, c);
  return { c1: a, c2: d, end: mix(d, e) };
}

function segmentPath(context, segment, controls, scales) {
  context.beginPath();
  context.moveTo(segment.x1, segment.y1);
  if (!controls) {
    context.lineTo(segment.x2, segment.y2);
    return;
  }
  const p0 = { x: segment.x1, y: segment.y1 };
  const c1 = { x: scales.x(controls.c1.x), y: scales.y(controls.c1.y) };
  const c2 = { x: scales.x(controls.c2.x), y: scales.y(controls.c2.y) };
  const p1 = { x: segment.finalX2, y: segment.finalY2 };
  const partial = segment.compile < 1 ? splitCubic(p0, c1, c2, p1, segment.compile) : { c1, c2, end: p1 };
  context.bezierCurveTo(partial.c1.x, partial.c1.y, partial.c2.x, partial.c2.y, partial.end.x, partial.end.y);
}

export function drawLine(context, env) {
  const { contract, prepared, layout, settled } = env;
  // Legacy arrival windows can end after 1. Complete every retained run and
  // marker on the terminal frame, preserving legacy timing for dense lines.
  const progress = prepared.missingObservations && env.progress >= 1 ? Infinity : env.progress;
  const presentation = contract.presentation ?? {};
  const domains = prepared.missingObservations && !env.domains?.x
    ? { ...env.domains, x: contract.xScale?.domain ?? contract.data.xDomain ?? extent(contract.data.x) } : env.domains;
  const scales = numericScales(prepared.points, contract.data, layout, { domains });
  drawAxes(context, { config: contract, layout, scales, xTicks: scales.xTicks, yTicks: scales.yTicks });
  contract.data.series.forEach((series, colorIndex) => {
    const points = prepared.points.filter((p) => p.colorIndex === colorIndex);
    const style = styleForSeries(env, series.key, colorIndex), color = style.color, edge = style.edge;
    let distance = 0;
    for (const { left, right, control, first, tolerance } of lineSegments(points, contract.encoding?.interpolation)) {
      const segment = lineSegmentState(left, right, progress, scales);
      const pathDistance = first ? 0 : distance;
      if (prepared.missingObservations) distance = pathDistance + linePathLength(segmentGeometry(left, right, control, scales), tolerance);
      if (!segment.visible) continue;
      context.save();
      if (segment.compile < 1) {
        context.strokeStyle = contract.theme.summaryCore;
        context.lineWidth = Math.max(2.2, ((presentation.lineWidth ?? 1) + 3.2) * layout.scale);
        context.globalAlpha = 0.13 * Math.sin(Math.PI * segment.compile);
        segmentPath(context, segment, control, scales); context.stroke();
      }
      if (edge) {
        context.strokeStyle = edge;
        context.lineWidth = Math.max(2, ((presentation.lineWidth ?? 1.35) + 1.45) * layout.scale);
        context.globalAlpha = 0.62 * Math.min(1, segment.compile * 1.6);
        segmentPath(context, segment, control, scales); context.stroke();
      }
      context.strokeStyle = color;
      context.lineWidth = Math.max(1, (style.lineWidth ?? presentation.lineWidth ?? 1.35) * layout.scale);
      context.setLineDash?.(style.lineStyle === "dash" ? [7, 4] : style.lineStyle === "dot" ? [2, 4] : style.lineStyle === "dash-dot" ? [8, 3, 2, 3] : []);
      if (prepared.missingObservations) context.lineDashOffset = pathDistance;
      context.globalAlpha = 0.72 * Math.min(1, segment.compile * 1.6);
      segmentPath(context, segment, control, scales); context.stroke();
      context.restore();
    }
  });
  prepared.points.filter(point => point.markerVisible !== false).forEach((point) => {
    const style = styleForSeries(env, point.series, point.colorIndex), state = pointMotionState(point, progress, scales, layout.plot);
    if (contract.view?.motion === "semantic") { state.y = state.finalY; state.x = state.finalX; }
    drawScopePoint(context, state, {
    color: style.color,
    edge: style.edge,
    radius: Math.max(3.4, Math.sqrt(contract.profile.markerSize) * 0.62 * layout.scale) * (presentation.markerScale ?? 1),
    trailAlpha: contract.motion.trailAlpha,
    settled: settled || contract.view?.motion === "semantic",
    shape: style.glyph,
  }); });
  const legend = prepared.legend.map((item, index) => ({ ...item, style: styleForSeries(env, contract.data.series[index].key, index) }));
  drawText(context, { config: contract, layout, legend, legendPosition: presentation.legend ?? "top-right", legendStyle: "line", seriesMarkers: presentation.seriesMarkers ?? [] });
  return scales;
}
