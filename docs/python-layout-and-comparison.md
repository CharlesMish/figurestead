# Python layout and comparison recipes

The sizing, calendar-tick and shared-bin recipes below work with published
Python `0.9.0a4` and later. The layout and safe-export additions below begin
with Python `0.9.0a5`; installing registry `0.9.0a4` does not include them.

## Figure size

Plotters return the Matplotlib figure and axes. Resize the returned figure, or
create your own axes and pass `ax=`:

```python
import matplotlib.pyplot as plt
from figurestead import PlotSpec, line

fig, ax = plt.subplots(figsize=(10, 6), dpi=120)
fig.subplots_adjust(bottom=0.20)  # caller owns layout when supplying ax=
line([0, 1, 2], [[1, 2, 3], [3, 2, 1]], labels=["A", "B"],
     spec=PlotSpec("Response over time", xlabel="Time", ylabel="Response"), ax=ax)
fig.set_size_inches(11, 6)
fig.savefig("response.png", dpi=150)
```

There is no plotter `figsize=` argument. Figure size is measured in inches;
export DPI controls raster resolution. Direct labels support ordinary figure
resizing but retain their [bounded layout contract](direct-series-labels.md).

## Title and focus bounds

**Published in Python 0.9.0a9.** The published 0.9.0a8 wheel predates this check.
At draw time the renderer measures the visible Figurestead title and focus
labels against the output page, including on axes you supply. A label can
extend beyond the axes if it fits on the page. If it crosses an edge,
`ValueError` identifies the field and edge. The check preserves the wording,
placement and data limits.

For a long title, shorten the claim or widen the figure. For a top edge
failure, increase the height or reserve more space above the axes. For a
callout at the right endpoint, a negative horizontal offset puts the text
to its left. Offsets are in points.

```python
from figurestead import FocusAnnotation, PlotSpec, line, save_figure

fig, ax = line([0, 1, 2], [[42, 53, 78]],
               spec=PlotSpec("Output rose across three trials"),
               focus=FocusAnnotation(2, 78, "78 units", offset=(-42, -22)))
save_figure(fig, "trials.png", dpi=150)
save_figure(fig, "trials.svg")
```

For a shared scatter ring label, move `label_position` in data coordinates.
Use [safe path exports](#safe-path-exports-090a5) to keep an existing file
intact on failure. Direct `fig.savefig()` can leave a partial file. An
automatic tight crop may enlarge the page. The final crop still has to fit
the measured text. Check each intended format after resizing.

The check covers Matplotlib's reported text or annotation box, including
a callout's leader. It does not detect collisions inside the page, measure
decorative strokes, validate arbitrary caller annotations or recover
annotations Matplotlib suppresses when their anchors are out of view.

## Calendar labels on numeric x

`line()` accepts real numeric x, so convert dates before calling it. This recipe
uses Matplotlib date numbers (elapsed days) and formats them back as calendar
ticks. Irregular elapsed intervals remain irregular on the x axis.

```python
from datetime import date
import matplotlib.dates as mdates
from figurestead import PlotSpec, line

dates = [date(2025, 6, 1), date(2025, 6, 3), date(2025, 6, 8)]
x = mdates.date2num(dates)
fig, ax = line(x, [20, 24, 22],
               spec=PlotSpec("Temperature by date", xlabel="Date", ylabel="Temperature (°C)"))
ax.set_xticks(x)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
fig.savefig("calendar-ticks.png")
```

Date objects and NumPy `datetime64` arrays are not accepted directly. This
conversion does not fill missing dates or observations. Use explicit NaN y
values for [line breaks](line-series-semantics.md#python-explicit-missing-y-published-in-090a3)
when the scientific meaning calls for a gap.

## Comparable histogram intervals

Use [explicit common bin edges](histogram-medians.md#comparing-distributions-with-common-bins)
when comparing counts across datasets. Integer bin counts are resolved per
dataset. Record the edges, sample sizes and any excluded observations alongside
the figure.

## Note and sample-count placement (0.9.0a5)

Python `0.9.0a5` repairs two layout defects found in a consumer
field test. Ordinary PNG and SVG exports place `PlotSpec.note` below the actual
x-axis decorations and wrap it to the plot width. Figures created by a plotter
reserve footer space when a note is present. Notes are remeasured after resizing
and at export DPI; they do not require `bbox_inches="tight"`.
Math expressions enclosed in paired dollar signs stay together during wrapping;
an expression wider than the available footer raises the same sizing error.

Remeasuring a note does not automatically move or shrink the axes. For a figure
created by a plotter, the footer margin is allocated when the figure is created
and remains the same fraction of figure height after `fig.set_size_inches()`.
A shorter figure therefore leaves less physical space for the note; reducing
width can also add wrapped lines. Increase the subplot margin after resizing
when necessary, including when you did not supply `ax=`:

```python
from figurestead import PlotSpec, line, save_figure

fig, ax = line([0, 1, 2], [20, 24, 22],
               spec=PlotSpec("Daily observations", xlabel="Sampling day",
                             ylabel="Temperature (°C)",
                             note="Source: station observations; no imputation."))
fig.set_size_inches(6.5, 4.0)
fig.subplots_adjust(bottom=0.25)  # fraction of the new figure height
save_figure(fig, "resized-observations.png")
save_figure(fig, "resized-observations.svg")
```

The margin above is a starting point, not a guaranteed fit for every note,
font or figure size. More wrapped lines, tick labels or a strip count row may
need a larger margin or a taller figure. For axes positioned manually with
`ax.set_position()`, adjust that position to leave more space below the axes.

`strip_summary()` places its `n=` readouts below the data rectangle, above the
category labels. Counts include every admitted observation in the category;
an explicitly ordered empty category displays `n=0`. Moving this text does not
change observations, jitter, medians or y-axis limits.

When supplying `ax=`, you own its position and margins. Leave enough room below
the x-axis labels for the note; `fig.subplots_adjust(bottom=0.20)` before
plotting is a useful starting point for a single default-sized panel. A very
small figure, long labels or a long note can still exhaust the available
space. An insufficient note footer raises a `ValueError` with sizing/margin
guidance rather than exporting clipped source text. Increase the height or
bottom margin, or shorten the note, and draw again. Tight cropping still starts
with a normal draw, so it cannot rescue an initially insufficient footer.

Ordinary direct labels remain supported within their existing capacity rules.
Tight bounding-box export and tight/constrained layout continue to use the
ordinary legend under the [direct-label contract](direct-series-labels.md).
These changes do not expand the supported direct-label profile.

## Safe path exports (0.9.0a5)

Use `save_figure` from Python `0.9.0a5` when saving a file you want
to retain. It writes to a temporary file beside the destination, closes the
completed output, then replaces the destination. Rendering, writing or
replacement errors propagate; an existing export stays unchanged and failed
temporary output is removed. In particular, an insufficient note footer still
raises its sizing error, without leaving a truncated SVG at the destination.
Adjust the margin as above, then save the same figure again.

```python
from figurestead import save_figure

path = save_figure(fig, "observations.svg", metadata={"Date": None})
```

The helper returns the actual `Path`. Format inference follows Matplotlib:
`"observations.svg"` selects SVG; a path without an extension gains the default
format's extension (normally `.png`); an explicit `format="svg"` uses the exact
path you supply, even if it has a different extension. Save options such as
`dpi`, `transparent`, `metadata` and `bbox_inches` pass through unchanged,
including the existing direct-label fallback for tight bounding boxes.

SVG and compressed SVG (`.svgz`) exports require Matplotlib's default
`svg.image_inline=True`. External-image mode (`False`) can create separate PNGs
named after the staging file, including when drawing later fails. The helper
rejects that mode before opening files or drawing, even for a vector-only figure:
rasterized artists can also create images. It does not change your settings.
Enable embedded images explicitly when needed:

```python
import matplotlib as mpl

with mpl.rc_context({"svg.image_inline": True}):
    save_figure(fig, "observations.svg")
```

This check follows the resolved output format, including `format=` overrides and
extensionless paths. PNG and other formats are unaffected by this SVG setting.
If separate image files are intentional, use `fig.savefig()` and manage the SVG
and its companion files together; that direct save is not transactional.

The destination directory must already exist. This helper accepts paths, not
streams. It replaces the file itself, including a destination symlink, and does
not retain old file metadata. It protects the single output file from failed
saves; it does not promise durability through a system crash or manage multi-file
output from other backends.

`fig.savefig()` remains the ordinary Matplotlib API. A late drawing error can
leave partial output when saving directly, and file existence does not prove
that an export succeeded. Use it directly for streams or when you deliberately
want Matplotlib's path behavior. `save_figure` does not pre-draw with a different
backend, change the figure's margins, or suppress rendering errors.

## Optional signature placement (0.9.0a5)

`PlotSpec.signature` now uses measured spare space below the x-axis decorations,
sample counts and source note. It is remeasured for each draw, resize and export
backend. It stays outside the data rectangle and direct-label association area;
caller annotations, legends and neighboring panels take precedence.

The signature does not reserve space or move axes. If it is too wide, would fall
outside the canvas, or meets other content, it is omitted for that draw. It can
reappear when more room becomes available. Tight cropping and layout engines can
leave too little spare footer space, so branding is not guaranteed in those
exports. Required source notes still raise their existing sizing error when they
cannot fit; signature omission does not hide that error.

Use `PlotSpec(..., signature="")` to disable branding explicitly. This is Python
layout behavior; it does not change browser signature placement or the bounded
direct-label contract. Caller annotations in the association area still trigger
the ordinary legend fallback.
