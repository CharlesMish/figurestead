# Browser numeric and UTC axis ticks

## UTC selection in browser 0.9.0-alpha.9

With five requested ticks, a daily series from September 1 through December 6,
2026 now gets September, October, November and December 1 at 00:00 UTC.
The same four boundaries appear with the default domain padding. Tick positions
follow elapsed time, including the different lengths of the months. A calendar
tick doesn't imply an observation at that instant.

```js
import { timeTicks } from "@figurestead/web";

const t = Date.UTC(2026, 10, 4);
timeTicks([t, t + 4], 5).map(value => value - t); // [0, 1, 2, 3, 4]
timeTicks([t + 3, t + 7], 5).map(value => value - t); // [3, 4, 5, 6, 7]
timeTicks([0, 2], 5); // [0, 1, 2]
```

`timeTicks([start, end], count = 6)` returns distinct integer epoch milliseconds
inside the closed domain, in domain order. The count is an upper bound between
1 and 10,000 inclusive. Use epoch milliseconds, Date objects, ISO dates or
timestamps with an explicit time zone for reproducible input.

- The selector tries increasingly coarse UTC intervals, from milliseconds
  through days, Monday-based weeks, calendar months, quarters and years.
  If no aligned interval gives at least two ticks within the budget, it uses
  the first and last whole milliseconds inside the domain.
- Fractional padding only limits which instants qualify. The original scale,
  observations, gaps and domain are preserved. A count of one returns the first
  representable instant. A single whole-millisecond instant returns one tick.
- Invalid counts, endpoints outside the JavaScript Date range, and nonzero
  spans containing too few whole milliseconds for a pair of requested ticks
  raise `RangeError`. The formatter also rejects explicit fractional milliseconds.

## Layout and text

Precision increases until every label reads back to its tick. For example,
1040 and 1060 must retain those exact values. UTC labels use only the necessary
date and time components. Times include `Z`. A label may wrap after `T`, and
joining the lines reproduces the complete label.

Canvas and SVG share the measured tick plan. If a time axis is crowded, the
layout tries a regular subset that retains the first and last selected ticks.
For example, a narrow plot can show 0, 2 and 4 ms while all five observations
remain visible. Gridlines follow the displayed ticks. If the complete labels
still cannot fit, resolution raises `FiguresteadConfigError` with an
`insufficient ... numeric tick space` message. Increase the figure size in
that case. Ordinary numeric and category tick selection is unchanged.

## Published behavior

Browser 0.9.0-alpha.8 introduced exact label formatting. Its earlier selector
rounds to twelve significant digits, so a modern four-millisecond span can
collapse to one repeated timestamp. It also generates fractional ticks for
`[0, 2]` that fail during formatting. Browser 0.9.0-alpha.9 includes the selection fixes above.
