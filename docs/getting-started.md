# Getting started with the published packages

Use Python for static figures and reports. Use the browser package for Canvas
and standalone SVG in web applications. These versions shipped on December 27, 2026 (America/Chicago).

| Surface | Exact package | Consumer runtime |
| --- | --- | --- |
| Python | `figurestead==0.9.0a9` | Python >=3.10 |
| Browser | `@figurestead/web@0.9.0-alpha.9` | Node >=22.22.0 |

[PyPI](https://pypi.org/project/figurestead/0.9.0a9/) and
[npm](https://www.npmjs.com/package/@figurestead/web/v/0.9.0-alpha.9) serve the files
from [PR #86](https://github.com/CharlesMish/figurestead/pull/86) at `79eda226ff32f003712aee2a9607cd3ef467499f`.
npm `alpha` points to `0.9.0-alpha.9`. The `latest` tag remains at `0.9.0-alpha.1`.

Keep the dependency lockfile or environment record. Python 0.9.0a9 adds
[scatter membership](scatter-membership.md), [diverging matrices](diverging-matrix.md)
and [export bounds checks](python-layout-and-comparison.md#title-and-focus-bounds).
Use ordered lists or tuples for positional metadata. Browser alpha.9 adds
[per-series gaps](line-series-semantics.md#browser-line-gaps) and [UTC tick selection](browser-axis-ticks.md).

## First Python figure

Create a new directory outside a Figurestead source checkout. On macOS/Linux:

```sh
mkdir figurestead-first-figure
cd figurestead-first-figure
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
mkdir figurestead-first-figure
cd figurestead-first-figure
py -3 -m venv .venv
```

Use `.venv\Scripts\python.exe` in place of `python` below; activation is optional.

```sh
python -m pip install figurestead==0.9.0a9
python -c "from importlib.metadata import version; print(version('figurestead'))"
```

The version check should print `0.9.0a9`. Save this as `first_figure.py`:

```python
from figurestead import line

figure, axes = line([0, 1, 2], [[0, 1, 0]])
figure.savefig("figurestead-first-success.png", dpi=150)
```

Run `python first_figure.py` and open `figurestead-first-success.png`. It should
show a three-point line rising from 0 to 1 and returning to 0. These are synthetic
example values, not measurements. `figure.savefig("figurestead-first-success.svg")`
and `.pdf` filenames use Matplotlib's corresponding export formats.

For a reproducible record of this environment:

```sh
python --version
python -m pip freeze > requirements-resolved.txt
```

## A labeled Python example

Keep the three-point example above as a quick installation check. For named
series and axis units, copy [python-labeled-line.py](../examples/python-labeled-line.py)
into the same consumer directory and run `python python-labeled-line.py`. It uses
only the published a5 API and writes both PNG and SVG. See [theme selection](theme-selection.md)
and the [plotting reference](python-plotting.md) for the next step. Empirical
CDF (`ecdf`) and the newer point-series and histogram controls are published
in Python 0.9.0a8. They are absent from published 0.9.0a7. There is no browser empirical CDF.

## First browser figure

In a fresh project, follow the [complete installed-package example](../web/README.md#first-figure).
It supplies both files and the Vite start command and needs no repository clone.
Check `node --version` before installation. After installation, confirm:

```sh
npm ls @figurestead/web
node --input-type=module -e 'import { FIGURESTEAD_PACKAGE_VERSION } from "@figurestead/web"; console.log(FIGURESTEAD_PACKAGE_VERSION)'
```

Both checks should identify `0.9.0-alpha.9`. Retain `package-lock.json`.
The browser API consumes a complete normalized contract; the Python convenience
plotter's short argument list is not a browser API.

## What to expect across surfaces

- Published Python plotters are line, scatter, histogram, strip summary,
  heatmap, and empirical CDF (`ecdf`). Optional `series_slots`, `point_style`,
  `series_styles`, `draw_order`, and `legend_order` apply to `scatter` and
  `strip_summary`. Histogram `shared_bins` and `stat="fraction"` are published
  since 0.9.0a8 and absent from published 0.9.0a7. There is no browser empirical CDF.
  The browser core supports line, scatter and
  strip summary, with a separate temporal extension. A Python renderer's
  existence does not imply a matching browser renderer.
- Ordinary static Python lines accept explicit NaN y breaks under the
  [line-data rules](line-series-semantics.md). For browser lines, retain every shared x and
  use JSON `null` at the missing y index. Each series needs a finite observation.
  Browser arrays must be dense. Holes, `undefined`, NaN and infinities are invalid.
  The portable Python adapter still requires finite values.
- Optional [direct labels](direct-series-labels.md) have a bounded 2–3-series
  ordinary-line profile and may fall back to an ordinary legend.
- Shared contract/theme semantics do not promise identical pixels. Inspect the
  exported artifact at the intended size, including labels, units and series
  identity.

## Published release versus source work

Use the [registry publication record](../release/README.md) to identify the
published files. A later checkout can include documentation or code changes.
The [source at publication](https://github.com/CharlesMish/figurestead/tree/79eda226ff32f003712aee2a9607cd3ef467499f) and the
older a4/alpha.5 gallery retain their original version context.

For Python text, read the [MathText and literal-dollar note](python-plotting.md#literal-dollars-and-intentional-mathtext) before using monetary values, especially in wrapped subtitles.

## Documentation and agent version context

Start with this page and the live root/browser READMEs for current installation
status. The released packages contain immutable preparation-time READMEs that
may describe their own release as unpublished. Historical release notes, review records,
specimen images and older website pages also retain their own version context.
Use the registry publication record for the status of those archived files.

For an agent consumer task, record the exact package version, runtime, dependency
record and documentation URLs read. Treat an operator skill pinned to an older
release as historical guidance, and check APIs against this release's public
documentation and installed signatures. Keep this dated release context separate
from reusable workflow instructions. A public-docs-only trial and a trial using
a maintained operator skill are different testing conditions; record which one
you used.
