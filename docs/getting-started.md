# Getting started with the published packages

Release snapshot: **Python 0.9.0a8, December 1, 2026 (America/Chicago)**; browser
**0.9.0-alpha.8, November 26, 2026 (America/Chicago)**. Figurestead is an experimental scientific
figure system. Start with Python for a static figure or report; use the browser
package for a Canvas page or browser integration.

| Surface | Exact package | Consumer runtime |
| --- | --- | --- |
| Python | `figurestead==0.9.0a8` | Python >=3.10 |
| Browser | `@figurestead/web@0.9.0-alpha.8` | Node >=22.22.0 |

The [Python prerelease](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-python-alpha.8)
records publication at `8342cf4d23bbd8e38066b35274e030e02da19b4b`.
[TestPyPI](https://github.com/CharlesMish/figurestead/actions/runs/46563281658) and
[PyPI](https://github.com/CharlesMish/figurestead/actions/runs/46564042788) completed
on November 30, 2026 (America/Chicago). The
[browser prerelease](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.8)
remains at `6099ab719bab5ab8cdaea06777268cec18c38e84`. The Python and browser alpha counters are independent.
npm `alpha` currently follows alpha.8; `latest` remains alpha.1. Exact versions
select these releases explicitly. Preserve your dependency lockfile or environment
record as well; the package pin alone does not fix every dependency version.

Published Python 0.9.0a8 includes optional `series_slots`, `point_style`,
`series_styles`, `draw_order`, and `legend_order` on `scatter` and
`strip_summary`; histogram `shared_bins` and `stat="fraction"`; and `ecdf()`.
Those controls are absent from published 0.9.0a7. There is no browser empirical CDF.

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
python -m pip install figurestead==0.9.0a8
python -c "from importlib.metadata import version; print(version('figurestead'))"
```

The version check should print `0.9.0a8`. Save this as `first_figure.py`:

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

In a fresh project, follow the [complete installed-package example](https://github.com/CharlesMish/figurestead/blob/v0.9.0-alpha.8/web/README.md#first-figure).
It supplies both files and the Vite start command and needs no repository clone.
Check `node --version` before installation. After installation, confirm:

```sh
npm ls @figurestead/web
node --input-type=module -e 'import { FIGURESTEAD_PACKAGE_VERSION } from "@figurestead/web"; console.log(FIGURESTEAD_PACKAGE_VERSION)'
```

Both checks should identify `0.9.0-alpha.8`. Retain `package-lock.json`.
The browser API consumes a complete normalized contract; the Python convenience
plotter's short argument list is not a browser API.

## What to expect across surfaces

- Published Python plotters are line, scatter, histogram, strip summary,
  heatmap, and empirical CDF (`ecdf`). Optional `series_slots`, `point_style`,
  `series_styles`, `draw_order`, and `legend_order` apply to `scatter` and
  `strip_summary`. Histogram `shared_bins` and `stat="fraction"` are published
  in 0.9.0a8 and absent from published 0.9.0a7. There is no browser empirical CDF.
  The browser core supports line, scatter and
  strip summary, with a separate temporal extension. A Python renderer's
  existence does not imply a matching browser renderer.
- Ordinary static Python lines accept explicit NaN y breaks under the
  [line-data rules](line-series-semantics.md). Browser numeric arrays must be
  dense and finite; browser missing observations are not implemented.
- Optional [direct labels](direct-series-labels.md) have a bounded 2–3-series
  ordinary-line profile and may fall back to an ordinary legend.
- Shared contract/theme semantics do not promise identical pixels. Inspect the
  exported artifact at the intended size, including labels, units and series
  identity.

## Published release versus source work

This guide targets **published Python 0.9.0a8** at `8342cf4d23bbd8e38066b35274e030e02da19b4b` and **published browser 0.9.0-alpha.8** at `6099ab719bab5ab8cdaea06777268cec18c38e84`. Python 0.9.0a8 carries forward 0.9.0a7 and adds PRs #73 through #78: point-series slots and styles, independent draw and legend order, shared and fraction histograms, and `ecdf()`. The browser package remains alpha.8, including PR #67's truthful numeric and UTC tick labels and PR #69's SVG point-series legend glyphs. The retained browser tarball and the Python 0.9.0a7 archives were not produced by 0.9.0a8. A checkout of later main is not the published package.

A historical release, earlier source checkout and a newly published package are distinct authorities. Record exact versions and import paths rather than assuming that matching version strings imply identical historical bytes. The a4/alpha.5 example gallery intentionally remains historical.

For Python text, read the [MathText and literal-dollar note](python-plotting.md#literal-dollars-and-intentional-mathtext) before using monetary values, especially in wrapped subtitles.

## Documentation and agent version context

Start with this page and the live root/browser READMEs for current installation
status. The released packages contain immutable preparation-time READMEs that
may describe their own release as unpublished. Historical release notes, review records,
specimen images and older website pages also retain their own version context.
The completed GitHub release records publication; a new build is not needed to
resolve that historical wording.

For an agent consumer task, record the exact package version, runtime, dependency
record and documentation URLs read. Treat an operator skill pinned to an older
release as historical guidance, and check APIs against this release's public
documentation and installed signatures. Keep this dated release context separate
from reusable workflow instructions. A public-docs-only trial and a trial using
a maintained operator skill are different testing conditions; record which one
you used.
