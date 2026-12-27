# Orthogonal line-series semantics

Availability: this contract is published in Python `0.9.0a3` / browser `0.9.0-alpha.4`. Keyed Python rhythm, cadence, Python NaN gaps and the integrity corrections below begin with those versions. B2 identities, `series_slots`, baseline direct labels and the reference pair already shipped in Python a2 / browser alpha.3; browser per-key rhythm was already supported.

Python slots carry marker/color identity; Python keys address authored line rhythm. Labels are display text. None of these imply a scientific meaning: authors explain their own convention, for example “solid = observed; dashed = predicted.” A triangle does not mean predicted.

```python
fig, ax = line(
    x, ys, labels=["Control", "Treatment", "Model"],
    series_slots=[0, 1, 2],
    series_keys=["control", "treatment", "model"],
    line_styles={"model": "dash"},
)
```

`series_keys` is an optional row-aligned sequence of unique, nonblank strings. `line_styles` requires those keys and accepts only `solid`, `dash`, `dot`, and `dash-dot`. A missing active key means solid; mapping entries for temporarily inactive keys are allowed and validated. Carry keys and slots with their rows when filtering/reordering. Repeated slots remain legal for ordinary lines: two traces can share marker/color identity while distinct keys select different rhythms. Display labels can be duplicated or changed without changing either channel.

Published Python 0.9.0a7 includes a deliberate legend compatibility correction.
Published 0.9.0a6 does not: Figurestead-authored series
labels such as `_control`, `_reference`, and literal `_nolegend_` remain eligible
for attribution. Leading underscores no longer silently remove those entries
from ordinary legends or direct-label export fallbacks. This also applies to
authored scatter/strip categories and extension legend handles; it does not add
persistent slots to those families. Histogram's paired median legend retains
its existing literal labels. Published Python 0.9.0a8 later adds optional
`series_slots`, `point_style`, `series_styles`, `draw_order`, and
`legend_order` on `scatter` and `strip_summary`. See the
[plotting reference](python-plotting.md). That addition is not part of the a7
correction. There is no browser empirical CDF.

Genuinely anonymous scatter/strip series remain excluded. Fresh single-series
calls retain their existing no-legend behavior, while appended line calls count
all eligible attached handles. Figurestead-owned line samples retain their
paired identity handler when mixed with point layers. Removed or cleared artists
do not remain registered. Caller-owned Matplotlib artists keep native eligibility;
Figurestead does not change their labels or patch `Axes.legend`. Calling native
`ax.legend()` directly still uses Matplotlib's own underscore conventions.

Omitting both arguments preserves the previous behavior. Keys do not allocate marker/color slots or create a registry. Explicit poses are rejected when `line_styles` is supplied because they replace the supported default line grammar. Ordinary legends inherit the actual resolved body line, so a public authored rhythm requires no later artist mutation or legend reconstruction.

## Browser replacement boundary

Browser per-key `style.series` records may contain both marker/color identity and rhythm. Use `setData` for supported data-only updates; established keyed identity and partial overrides are retained. `setConfig` replaces the complete contract and resets registration. It is not a style patch.

```js
// Application-owned state carries the complete intended next style record.
const next = {
  ...contract,
  style: {
    ...contract.style,
    series: {
      ...contract.style.series,
      model: { ...applicationStyles.model, color: nextColor, lineStyle: "dash" },
    },
  },
};
figure.setConfig(next); // retains explicitly supplied dash

figure.setConfig({
  ...next,
  style: { ...next.style, series: { ...next.style.series, model: { color: nextColor } } },
}); // lineStyle was omitted: the ordinary positional default is resolved anew
```

Unconfigured ordinary lines are solid at **every** series count. The bounded
persistent-identity reference profile remains S1 circle/ring, S2 square and S3
upright triangle. Additional series are valid but use unqualified deterministic
fallback: circle/ring → square → upright triangle → diamond → repeat, with
colors cycling through the resolved theme sequence. Repetition and S4 diamond
are not additional distinguishability or qualification claims.

Missing browser `style.lineStyles` normalizes to `["solid"]`. An explicitly
supplied array remains authored configuration, including saved
`["solid", "dash", "dot", "dash-dot"]` arrays: the existing allocation advances
one array entry per complete glyph block. `style.series[key].lineStyle` takes
precedence. A color-only override inherits the explicit array's rhythm, or solid
when no rhythm was authored. The exported `LINE_STYLE_CYCLE` remains available
for explicit use; it is no longer an implicit default. Authors supply meaning.
The auxiliary Python `compile_terminal_scene()` likewise uses solid when
unconfigured and honors explicit contract rhythm arrays/keyed rhythm. Ordinary
Python `line()` already used solid overflow and is unchanged.

## Direct labels

[Direct labels](direct-series-labels.md) keep their existing compact marker → text treatment when all resolved lines are solid. If any participating line is non-solid, **every** row displays resolved line sample → actual body marker → text. Leaders remain neutral and solid; they do not communicate rhythm.

The sample copies the body's actual rhythm, color, weight, opacity and edge treatment in its renderer. Python reserves at least two complete resolved dash cycles (and at least 24 logical pixels); the browser reserves 32 CSS pixels, two cycles of its longest named pattern. Dash lengths need not match across runtimes. Sample stroke/edge extent and spacing count toward row boxes and the existing gutter cap. Samples are checked against the actual gutter substrate at the existing ink floor.

Adding a rhythm can therefore turn a placed treatment into `horizontal-capacity` fallback. The internal result includes `lineSamplesRequired` and `sampleWidth` for that case. All rows then return to the ordinary legend with their marker and authored rhythm intact; samples are never selectively omitted or compressed to force a fit. Repeated Python slots still use ordinary legends under the existing direct-label tie-break restriction. The two-or-three-series scope, endpoint rules and reference-theme designation are unchanged.

## Opt-in marker cadence

Ordinary lines accept Python `line(..., marker_stride=4)` and browser
`style: { ...style, markerStride: 4 }`. Omission (or 1) preserves a marker at
**every finite observation**. For wholly finite input, a positive integer N marks authored indices 0, N, 2N, ...
and always the final observation, without duplication. For 29 observations,
stride 4 selects `[0, 4, 8, 12, 16, 20, 24, 28]`; for 10 it selects
`[0, 4, 8, 9]`. Selection uses authored order, **not x-distance**.

This is explicit presentation density, not sampling or data reduction. Every
observation and line segment retains its coordinates; unmarked observations
remain in the continuous line but lose their explicit sampling-location glyph.
Only displayed markers clip their owning line. Other traces and grid content
are not erased. Cadence has no scientific meaning by itself and does not select
slots, keys, colors, shapes or rhythms. Stride 4 is an example, not a new default.

Python accepts positive Python/NumPy integers and rejects floats, booleans,
strings, zero and negatives; sparse cadence with an explicit pose is unsupported.
Browser accepts positive safe integer numbers and rejects booleans, strings,
null, fractional values, zero and negatives. JavaScript represents `4` and `4.0`
as the same number. The setting affects line markers, not other plot families.

For connected traces, ordinary legends still show a full line sample, actual marker and display label;
they teach identity, not marker frequency. Supported direct labels consume the
actual terminal marker, which is always retained for the supported finite profile. Non-solid rhythms still add
line samples to all direct-label rows, with the same measured-capacity rules and
atomic ordinary-legend fallback. The 2–3-series direct-label scope, default
marker grammar and existing higher-series overflow behavior are unchanged.

<a id="python-explicit-missing-y-current-source"></a>

## Python explicit missing y (published in 0.9.0a3)

Ordinary static Python `line()` accepts IEEE NaN in y as an **explicit break**.
Shared x remains entirely finite and each y row keeps its original width/order.
There is no interpolation, imputation, sorting or reconnection across missing
records. Each row must contain at least one finite observation; an all-missing
row rejects the complete call before adding artists or changing caller axes.
Infinities, `None`, object/string sentinels and masked arrays (even zero-mask
arrays) remain unsupported. Gaps with explicit presentation poses/curves are
also unsupported in this first slice. Other plot families retain finite-only
numeric admission.

The x vector remains numeric. For calendar ticks, convert dates explicitly as
shown in [Python layout and comparison recipes](python-layout-and-comparison.md#calendar-labels-on-numeric-x).

```python
fig, ax = line(
    [0, 1, 2, 3, 4, 5],
    [[1, 2, float("nan"), 3, 4, 5],
     [2, float("nan"), 3, float("nan"), 4, 5]],
    labels=["Control", "Model"], series_keys=["control", "model"],
    line_styles={"model": "dash"}, marker_stride=4,
)
```

Each series retains its slots, keys, colors, markers and authored rhythm. Within
each maximal finite run, rhythm continues across segment subdivisions and
own-marker holes. At a true missing-data gap the next run restarts at phase zero:
there is no imagined connection whose length could advance the phase.

With stride N, mark finite **original authored indices** divisible by N, plus
both endpoints of every finite run, once each. Singleton runs always show their
actual identity marker without a connecting segment. Missing records receive no
marker. A missing tail does not create a new endpoint: the last finite run's end
is marked at its own authored position. These endpoint safeguards expose existing
evidence boundaries, not new observations. Sparse markers still do not show
every sampling location and have no scientific meaning by themselves.

Automatic limits use all finite (x, y) pairs, including singletons and unmarked
finite observations. A missing y contributes neither y nor its paired x extent;
a finite peer can contribute that x normally. Explicit limits and normal clipping
remain intact; a clipped finite observation does not become missing.

A gapped series with connecting geometry retains its line + marker legend.
A NaN-bearing series consisting entirely of isolated points has a marker-only
legend entry, so it does not suggest connections absent from the body. Wholly
finite single-point series likewise have marker-only legends, since they contain
no connecting segment. Any valid NaN in a
Python direct-label request gives atomic ordinary-legend fallback with internal
reason `missing-observations`, before gutter allocation. Invalid ordinary input
still raises. No-gap direct labels and marker selection are unchanged.

## Browser line gaps

**Source after `@figurestead/web@0.9.0-alpha.8`.** The published alpha.8
package requires finite y values. In the updated source, keep every row of
the shared x array. Put an explicit JSON `null` at the missing y position
in just the affected series. For example, use this data on a line panel
with a time x scale.

```js
const data = {
  x: [3, 4, 5].map(day => Date.UTC(2026, 10, day)),
  series: [
    { key: "gust", label: "2026 gust", y: [12.5, null, 16.5] },
    { key: "median", label: "Historical median", y: [13.2, 14.3, 14.35] },
  ],
};
```

The two gusts above are separate markers. The median has three markers and
two segments. If the image will travel alone, make the qualification visible
in the title or subtitle, for example “Nov 4 has no gust reading. Its
historical median was 14.3 m/s.” The generated SVG description and companion
table also identify missing values. A source note alone may be invisible
on the painted chart.

- Only finite, adjacent y pairs in the same series form segments. Neither
  irregular spacing nor equal x values imply a gap. Zero is an observation.
  Row indices stay stable across gaps, including in mark IDs and anchors.
- Keep at least one finite y in each series. Each y array must own one entry
  per x. Holes, undefined, strings, NaN and infinities are invalid. Check your
  numbers before JSON serialization, which can turn invalid values into null.
- All shared x positions contribute to the x domain, even when every series
  misses a row. Only observations contribute to the y domain. Monotone
  interpolation and dash phase restart on each run.
- Sparse markers keep their original cadence plus run endpoints, isolated
  observations and observed peers on rows with a gap. Isolated-only series
  use a marker-only legend sample. Direct labels fall back to the ordinary
  legend for the entire panel.
- A gapped scene panel includes `missingObservations`, one entry per missing
  slot with series key, zero-based index and x. These slots create no
  evidence marks. The table keeps every row, with “Missing” in the affected
  cells. Gapped time tables and summaries identify UTC dates and instants.

The portable Python adapter remains finite-only. A Python caller must map
intentional missing y values explicitly before constructing a web contract.

## Published alpha.4 release summary

Unconfigured browser line series now remain solid at every series count.
Explicit rhythm styling and existing marker/color fallback allocation are preserved.
This behavior shipped in alpha.4, not as a revision to alpha.3's
retained specimens. Ordinary Python line rendering, gaps and marker cadence are
unchanged; the auxiliary Python terminal-scene compiler shares the solid default.

### Browser newcomer registration

Within a line figure, `setData` preserves first-encounter identity registration,
including absent keys. A new key receives the next never-assigned rank; filtering
does not recycle ranks. Thus A,B → B,C → A,B,C preserves A=S1, B=S2, C=S3.
Explicit keyed styles still win and may intentionally repeat identities.
`setConfig` starts a new contract and resets registration.

### Point-only legends

A line series with finite evidence but no adjacent finite pair has a marker-only
legend sample. This includes a single finite observation in either runtime and
Python observations isolated by NaN gaps. A real segment retains the actual
line rhythm plus marker. No segment is invented for the legend.

### Opt-in monotone interpolation

Ordinary lines remain linear. Python `line(pose="scientific")` and
`monotone_curve()`, or browser `encoding.interpolation: "monotone"`, opt into
an interpolated presentation. For finite, strictly increasing x, each cubic
interval preserves its endpoints' y range and direction; a local reversal has
a zero shared tangent. Measured observations and their markers are unchanged.
This is an interpolation choice, not a scientific model or missing-data policy.
Python poses still reject gaps, authored rhythm and sparse marker cadence.

Current-source repair: the monotone path now zeros opposite-sign interior
tangents before its existing limiter, preventing unexpected extrema. This
changes affected opt-in curve shapes; it is not a change to the published
alpha.6 artifacts or historical images. Browser evidence coverage remains an
observation/domain audit, not a certificate for all rendered ink or model
extrapolation. Curve range and derivative invariants are tested separately.

### Auxiliary scenes and other point families

`compile_terminal_scene()` is an auxiliary **basic line/scatter subset** with
finite coordinates and no statistical summaries. Unsupported renderer or
non-null `data.summary` requests now reject instead of silently returning an
empty or incomplete scene. Thus a valid `export_contract()` for `strip_summary`
or scatter `linear_fit` is not necessarily input this helper can compile; use
the browser compiler for those portable contracts. It is not a browser-renderer
parity API, a Python renderer, or a transport for ordinary Python NaN gaps.
The portable adapter still requires finite observations. Its explicit glyph list
determines the authored rhythm block size, and supported per-key style fields
override that allocation. Existing basic finite line/scatter records are
unchanged.

Python scatter/strip series colors and legend order follow first appearance
within each fresh call, matching browser initial category ownership. This does
not establish B2 marker identity, carried slots, or persistent identity across
separately rebuilt/filtered scatter or strip figures. Their marker grammar is
unchanged.
