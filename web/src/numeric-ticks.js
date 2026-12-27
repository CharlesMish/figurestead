import { FiguresteadConfigError } from "./schema.js";

// UTC ISO text can wrap at its date/time boundary without dropping any
// component. Joining the painted lines reproduces the resolved label exactly.
export function numericTickLines(tick, type) {
  const split = type === "time" ? tick.label.indexOf("T") : -1;
  return split < 0 ? [tick.label] : [tick.label.slice(0, split + 1), tick.label.slice(split + 1)];
}

export function numericTickMetric(tick, type, measure) {
  const lines = numericTickLines(tick, type), metrics = lines.map(measure);
  const lineHeight = Math.max(...metrics.map(m => Math.max(m.height, (m.fontAscent ?? m.ascent) + (m.fontDescent ?? m.descent))));
  return { lines, metrics, width: Math.max(...metrics.map(m => m.width)),
    height: lines.length === 1 ? metrics[0].height : lineHeight * lines.length,
    ascent: metrics[0].ascent, lineHeight };
}

function capacity(panelId, axis) {
  throw new FiguresteadConfigError(`insufficient ${axis} numeric tick space; enlarge the figure to preserve complete tick labels`, `panels.${panelId}.layout`);
}

// Resolve after the final layout/header/direct-label allocation. Numeric text
// never enters either painter's categorical/legend abbreviation machinery.
export function resolveNumericTickDisplays(axes, layout, panelId, measure) {
  const { rect, scale } = layout, outer = Math.max(2, 4 * scale), gap = 2 * scale;
  const resolve = (axis, leftLimit = rect.left + outer) => {
    const type = axes[`${axis}Type`], ticks = axes[`${axis}Ticks`];
    if (type === "band") return ticks;
    const result = ticks.map(tick => {
      const m = numericTickMetric(tick, type, measure), anchor = axes[axis](tick.value);
      let align = axis === "x" ? "middle" : "end";
      const x = axis === "x" ? anchor : axes.plot.left - (layout.numericTickGap ?? 7) * scale;
      if (axis === "x") {
        if (x - m.width / 2 < leftLimit) align = "start";
        else if (x + m.width / 2 > rect.right - outer) align = "end";
      }
      const lines = m.lines.map((text, i) => {
        const metric = m.metrics[i], shift = align === "middle" ? metric.width / 2 : align === "end" ? metric.width : 0;
        const y = axis === "x" ? layout.text.xTickY + i * m.lineHeight : anchor + (i - (m.lines.length - 1) / 2) * m.lineHeight;
        return { text, x, y, svgY: axis === "x" ? layout.text.xTickBaselineY + i * m.lineHeight : y,
          bounds: { left: x - shift - (metric.left ?? 0), right: x - shift + (metric.right ?? metric.width),
            top: axis === "x" ? y : y - m.lineHeight / 2,
            bottom: axis === "x" ? y + m.lineHeight : y + m.lineHeight / 2 } };
      });
      const bounds = { left: Math.min(...lines.map(l => l.bounds.left)), right: Math.max(...lines.map(l => l.bounds.right)),
        top: Math.min(...lines.map(l => l.bounds.top)), bottom: Math.max(...lines.map(l => l.bounds.bottom)) };
      return { ...tick, numericDisplay: { lines, align, bounds } };
    });

    const fits = candidate => {
      const ordered = [...candidate].sort((a, b) => axes[axis](a.value) - axes[axis](b.value));
      return ordered.every(({ value, numericDisplay: { bounds } }, i) => {
        if (bounds.left < rect.left || bounds.right > rect.right) return false;
        if (type === "time" && !(axis === "x" && layout.gridOnlyX)
            && (bounds.top < rect.top || bounds.bottom > rect.bottom)) return false;
        if (!i) return true;
        const previous = ordered[i - 1];
        if (value === previous.value) return type !== "time";
        if (axis === "x") return previous.numericDisplay.bounds.right + gap <= bounds.left;
        return type !== "time" || previous.numericDisplay.bounds.bottom + gap <= bounds.top;
      });
    };
    if (fits(result)) return result;
    // A compact time axis can use a coarser regular subset. Preserve the
    // first and last selected instants, complete labels and scale positions.
    if (type === "time") {
      for (let stride = 2; stride < result.length; stride++) {
        if ((result.length - 1) % stride !== 0) continue;
        const subset = result.filter((_, index) => index % stride === 0);
        if (fits(subset)) return subset;
      }
    }
    return capacity(panelId, axis);
  };
  const yTicks = resolve("y");
  // Keep long UTC labels on opposite sides of the spine. In Firefox the
  // SVG line box can extend past the measured Canvas text at the corner.
  // Caller-supplied layouts may also lack clearance for a numeric x label.
  const corner = axes.yType === "time" && yTicks.some(({ numericDisplay: { bounds } }) =>
    (axes.xType === "time" && bounds.bottom > axes.plot.bottom) || bounds.bottom + gap > layout.text.xTickY);
  const xTicks = resolve("x", corner ? Math.max(rect.left + outer, axes.plot.left) : rect.left + outer);
  return { ...axes, xTicks, yTicks };
}


export function paintNumericTick(context, tick, axis) {
  const { lines, align } = tick.numericDisplay;
  context.textAlign = align === "start" ? "left" : align === "end" ? "right" : "center";
  context.textBaseline = axis === "x" ? "top" : "middle";
  for (const line of lines) context.fillText(line.text, line.x, line.y);
}
