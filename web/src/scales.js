export function linearScale(domain, range) {
  const [d0, d1] = domain;
  const [r0, r1] = range;
  const span = d1 - d0 || 1;
  return (value) => r0 + ((value - d0) / span) * (r1 - r0);
}

export function parseTime(value, path = "time value") {
  const milliseconds = value instanceof Date ? value.getTime() : typeof value === "number" ? value : Date.parse(value);
  if (!Number.isFinite(milliseconds)) throw new TypeError(`${path} must be an ISO date, Date, or finite epoch milliseconds`);
  return milliseconds;
}

export function timeScale(domain, range) {
  return linearScale(domain.map((value, index) => parseTime(value, `time domain[${index}]`)), range);
}

export function bandScale(domain, range, { padding = 0.12 } = {}) {
  const keys = domain.map(String), [r0, r1] = range, count = Math.max(1, keys.length);
  const step = (r1 - r0) / count, bandwidth = step * (1 - padding);
  const offset = (step - bandwidth) / 2, lookup = new Map(keys.map((key, index) => [key, r0 + index * step + offset]));
  const scale = (value) => lookup.get(String(value));
  scale.bandwidth = () => bandwidth; scale.step = () => step; scale.domain = () => [...keys];
  return scale;
}

const SECOND = 1000, MINUTE = 60 * SECOND, HOUR = 60 * MINUTE, DAY = 24 * HOUR;
const CLOCK_STEPS = [1, 2, 5, 10, 15, 20, 30];
const UTC_STEPS = [
  1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500,
  ...CLOCK_STEPS.map(n => n * SECOND), ...CLOCK_STEPS.map(n => n * MINUTE),
  ...[1, 2, 3, 4, 6, 12].map(n => n * HOUR),
  ...[1, 2, 3, 7, 14].map(n => n * DAY),
];

// Work in integer milliseconds or integer month numbers. Align by remainder
// so that neither epoch-sized rounding nor negative dates shift the grid.
function alignedTicks(low, high, step, count, offset = 0) {
  if (high - low >= (count + 1) * step) return null;
  const first = low + ((offset - low % step + step) % step);
  const values = [];
  for (let value = first; value <= high; value += step) {
    if (values.length === count) return null;
    values.push(value);
  }
  return values.length >= 2 ? values : null;
}

function utcTicks(low, high, count) {
  for (const step of UTC_STEPS) {
    // 1970-01-05 was a Monday.
    const values = alignedTicks(low, high, step, count, step >= 7 * DAY ? 4 * DAY : 0);
    if (values) return values;
  }

  const start = new Date(low), end = new Date(high);
  const first = start.getUTCFullYear() * 12 + start.getUTCMonth()
    + Number(start.getUTCDate() !== 1 || low % DAY !== 0);
  const last = end.getUTCFullYear() * 12 + end.getUTCMonth();
  const steps = [1, 2, 3, 6];
  for (let years = 1; years <= 100000; years *= 10) steps.push(12 * years, 24 * years, 60 * years);
  for (const step of steps) {
    const months = alignedTicks(first, last, step, count);
    // setUTCFullYear preserves years 0–99 and normalizes negative months.
    if (months) return months.map(month => new Date(0).setUTCFullYear(0, month, 1));
  }
  return [low, high];
}

export function timeTicks(domain, count = 6) {
  if (domain.length !== 2) throw new RangeError("time ticks require two domain endpoints");
  if (!Number.isInteger(count) || count < 1 || count > 10000) throw new RangeError("time tick count must be an integer from 1 to 10000");
  const a = parseTime(domain[0], "time domain[0]"), b = parseTime(domain[1], "time domain[1]");
  if (Math.max(Math.abs(a), Math.abs(b)) > 8640000000000000) throw new RangeError("time domain exceeds JavaScript Date range");
  // Automatic domain padding can be fractional. Only the tick search moves
  // inward to representable instants. The scale and observations stay intact.
  const low = Math.ceil(Math.min(a, b)) || 0, high = Math.floor(Math.max(a, b)) || 0;
  if (low > high || (low === high && a !== b && count > 1)) {
    throw new RangeError("time domain has too few whole milliseconds for distinct UTC ticks");
  }
  if (low === high || count === 1) return [a > b ? high : low];
  const values = utcTicks(low, high, count);
  return a > b ? values.reverse() : values;
}

// Internal axis helpers keep public time APIs unchanged. Precision is selected
// for the tick interval, then checked against the actual instant/value: merely
// producing distinct strings is not enough to identify scientific coordinates.
function tickSpacing(values) {
  const ordered = [...new Set(values)].sort((a, b) => a - b);
  return ordered.slice(1).reduce((step, value, i) => Math.min(step, value - ordered[i]), Infinity);
}

export function formatTimeTicks(values, domain = null) {
  const numeric = values.map(value => parseTime(value));
  numeric.forEach((value, index) => {
    if (!Number.isInteger(value)) throw new RangeError(`time tick[${index}]: UTC tick labels require integer-millisecond coordinates; fractional-millisecond formatting is unsupported`);
  });
  const spacing = tickSpacing(numeric);
  const interval = Number.isFinite(spacing) ? spacing
    : domain ? Math.abs(parseTime(domain[1]) - parseTime(domain[0])) : Infinity;
  const day = 86400000;
  const first = interval >= 365 * day ? 0 : interval >= 28 * day ? 1 : interval >= day ? 2
    : interval >= 60000 ? 3 : interval >= 1000 ? 4 : 5;
  const iso = numeric.map(value => new Date(value).toISOString());
  const candidates = [
    text => text.split("T")[0].slice(0, -6),
    text => text.split("T")[0].slice(0, -3),
    text => text.split("T")[0],
    text => text.replace(/:\d{2}\.\d{3}Z$/, "Z"),
    text => text.replace(/\.\d{3}Z$/, "Z"),
    text => text,
  ];
  for (let precision = first; precision < candidates.length; precision++) {
    const labels = iso.map(candidates[precision]);
    if (labels.every((label, i) => Date.parse(label) === numeric[i])) return labels;
  }
  return iso;
}

export function formatTimeTick(value, domain = null) {
  return formatTimeTicks([value], domain)[0];
}

export function extent(values, padding = 0.08, floor = null) {
  const minimum = Math.min(...values);
  const maximum = Math.max(...values);
  const span = maximum - minimum || Math.max(Math.abs(maximum), 1);
  let low = minimum - span * padding;
  const high = maximum + span * padding;
  if (floor !== null) low = Math.min(floor, low);
  return [low, high];
}

export function ticks(domain, count = 6) {
  const [start, end] = domain;
  if (count < 2) return [start];
  const raw = (end - start) / (count - 1);
  const power = 10 ** Math.floor(Math.log10(Math.abs(raw) || 1));
  const normalized = raw / power;
  const step = (normalized <= 1 ? 1 : normalized <= 2 ? 2 : normalized <= 5 ? 5 : 10) * power;
  const first = Math.ceil(start / step) * step;
  const result = [];
  for (let value = first; value <= end + step * 1e-9; value += step) result.push(Number(value.toPrecision(12)));
  return result.length >= 2 ? result : [start, end];
}

function legacyTick(value) {
  if (Math.abs(value) >= 1000 || (Math.abs(value) > 0 && Math.abs(value) < 0.01)) return value.toExponential(1);
  if (Number.isInteger(value)) return String(value);
  return Number(value.toFixed(2)).toString();
}

export function formatNumericTicks(values) {
  const previous = values.map(legacyTick);
  if (previous.every((label, i) => Number(label) === values[i])) return previous;
  const spacing = tickSpacing(values), magnitude = Math.max(...values.map(Math.abs));
  const first = Number.isFinite(spacing) && spacing > 0 && magnitude > 0
    ? Math.max(1, Math.min(17, Math.floor(Math.log10(magnitude)) - Math.floor(Math.log10(spacing)) + 1)) : 1;
  for (let precision = first; precision <= 17; precision++) {
    const labels = values.map(value => {
      const rounded = Number(value.toPrecision(precision));
      const plain = String(rounded), exponential = rounded.toExponential();
      return plain.length <= exponential.length ? plain : exponential;
    });
    if (labels.every((label, i) => Number(label) === values[i])) return labels;
  }
  return values.map(String);
}

export function formatTick(value) {
  return formatNumericTicks([value])[0];
}
