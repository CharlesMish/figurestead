# Figurestead

Figurestead is an experimental scientific figure system with Python and framework-free browser surfaces. It shares figure-contract and theme semantics across runtimes while keeping scientific output deterministic and inspectable.

Published Python `figurestead==0.9.0a8` and browser `@figurestead/web@0.9.0-alpha.8`. Python reached [TestPyPI](https://github.com/CharlesMish/figurestead/actions/runs/46563281658) and [PyPI](https://github.com/CharlesMish/figurestead/actions/runs/46564042788) on November 30, 2026 (America/Chicago). The [Python prerelease](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-python-alpha.8) was published December 1, 2026 (America/Chicago) at protected-main commit `8342cf4d23bbd8e38066b35274e030e02da19b4b`. The browser package remains the November 26, 2026 publication ([alpha.8 release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.8) at `6099ab719bab5ab8cdaea06777268cec18c38e84`). The package counters are independent. npm `alpha` points to alpha.8; `latest` intentionally remains alpha.1. The retained browser tarball and the Python 0.9.0a7 archives were not produced by this Python release. The [retained release records](release/README.md) keep those bytes separate.

## Current published Python: 0.9.0a8

This release adds the accepted point-series, histogram, and empirical-CDF controls from PRs #73 through #78. `scatter` and `strip_summary` accept optional `series_slots`, `point_style`, `series_styles`, `draw_order`, and `legend_order`. `histogram` accepts optional `shared_bins` and `stat="fraction"`. `ecdf()` is the sixth ordinary Python plotter. Omitting each new optional argument keeps the published 0.9.0a7 presentation of that plotter. There is no browser empirical CDF. Read the [Python prerelease](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-python-alpha.8) and the [plotting reference](docs/python-plotting.md). The original [preparation notes](release/notes/0.9.0a8.md) remain a preparation-time record.

## Browser package remains 0.9.0-alpha.8

The browser package ships PR #67's truthful numeric and UTC tick labels and PR #69's SVG point-series legend glyphs. Published Python 0.9.0a7, the Python package coordinated with that browser release, ships PR #68's literal legend labels and PR #70's heatmap profile-grid suppression. These preserve source observations and the existing schema/API. Read the [browser prerelease](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.8) and [current-source documentation](docs/README.md). The original [preparation notes](release/notes/0.9.0a7-web-alpha.8.md) remain a preparation-time record. The retained browser tarball stays bound to `6099ab719bab5ab8cdaea06777268cec18c38e84` and is not Python 0.9.0a8 output.

PR #66 reconciled living publication documentation after a6/alpha.7. It did not add a package capability. Historical a6/alpha.7 artifacts, gallery generations and original preparation records remain version-bound. No new universal contrast, accessibility, print or high-series identity qualification is claimed.

## Start here

Install from the public registries; a repository checkout is not required.
Browse the [documentation index](docs/README.md), [theme selection](docs/theme-selection.md), and [Python plotting reference](docs/python-plotting.md).
See [getting started](docs/getting-started.md) for a fresh environment, version
checks, and the Python/browser capability boundary.

### Python

```bash
python -m pip install figurestead==0.9.0a8
python -c "from importlib.metadata import version; print(version('figurestead'))"
```

```python
from figurestead import line

figure, axes = line([0, 1, 2], [[0, 1, 0]])
figure.savefig("figurestead-first-success.png", dpi=150)
```

Requires Python >=3.10. Save the code as `first_figure.py` and run
`python first_figure.py`; it writes a deterministic synthetic three-point line
to `figurestead-first-success.png`. [Open the exact Python example](examples/python-first-success.py).

For a complete labeled example with units, three named series and PNG/SVG output,
run [the Lavender line example](examples/python-labeled-line.py).

Published Python a5 includes `from figurestead import save_figure` for safe path
exports: `save_figure(figure, "figure.svg")` replaces the destination only after
rendering and closing succeed. A failed save preserves an existing file and
removes the temporary output. Ordinary `figure.savefig()` remains Matplotlib's
direct-write API. See [safe exports and footer recovery](docs/python-layout-and-comparison.md#safe-path-exports-090a5).

### Browser

```bash
npm install --save-exact @figurestead/web@0.9.0-alpha.8
npm ls @figurestead/web
```

Requires Node >=22.22.0. Follow the [installed-package first figure](https://github.com/CharlesMish/figurestead/blob/v0.9.0-alpha.8/web/README.md#first-figure)
for the complete `index.html`, `main.js`, and Vite command. The package exports
`createFigurestead`; rendering requires a complete normalized figure contract.
The [repository example](examples/browser-first-success/) is a separate source-development route.

Python and browser surfaces share normalized figure-contract vocabulary and selected theme definitions. Each surface renders through its own implementation; shared semantics do not imply pixel-identical output.

## Series identity and optional direct labels

Default line series combine color with persistent open **circle (S1), square (S2), and upright triangle (S3)** markers and matching line-and-marker legends. Line rhythm remains an independent semantic channel. Python callers can carry `series_slots=[1, 2]` when rebuilding filtered S2/S3 rows; browser `setData` retains established keyed identity through supported filtering/reordering and partial style overrides. `setConfig` replaces the contract.

Lavender Fog Notebook is the reference light theme; Ultraviolet Laboratory is the reference dark theme for the [bounded three-series line profile](https://github.com/CharlesMish/figurestead/blob/v0.9.0-alpha.8/docs/reference-themes.md), not universal accessibility, CVD or print qualification. Default theme selections are unchanged.

Opt in with Python `line(..., direct_labels=True)` or browser `style: { directLabels: true }`. Direct labels reuse the actual body marker identity beside the traces. V1 covers ordinary one-panel, 2–3-series line figures with single-line printable ASCII labels. Unsupported or insufficient layouts fall back atomically to the ordinary legend. This treatment does not support Unicode, multiline or math interpretation; printable ASCII math punctuation is literal. Active browser transitions use ordinary treatment until settled, and exports without trustworthy measurement retain the ordinary legend.

See the [ordinary/direct-label example](https://github.com/CharlesMish/figurestead/tree/v0.9.0-alpha.8/examples/direct-series-labels) and [detailed direct-label contract](https://github.com/CharlesMish/figurestead/blob/v0.9.0-alpha.8/docs/direct-series-labels.md). The [explicit rendered-series contrast audit](https://github.com/CharlesMish/figurestead/blob/v0.9.0-alpha.8/docs/rendered-series-contrast.md) measures caller-specified rendering facts separately from the static palette audit.

## Features carried forward from a3 / alpha.4

[Release notes](release/notes/0.9.0a3-web-alpha.4.md) distinguish these additions from the B2 identities, `series_slots`, baseline direct labels and bounded reference themes already shipped in a2/alpha.3:

- Python `series_keys` + keyed `line_styles` author rhythm independently of marker/color slots. Non-solid direct-label treatments in both runtimes add truthful line samples, subject to whole-legend fallback.
- Opt-in Python `marker_stride` / browser `style.markerStride` reduce marker density by authored index, preserving every line observation and segment. Default cadence is unchanged.
- Ordinary static Python lines accept NaN y as explicit breaks, preserving finite-run endpoints and isolated observations; they never reconnect or impute. Shared x stays finite, and gapped direct labels fall back.
- Python gains measured subtitle containment, [sequential heatmap colors](docs/sequential-heatmaps.md) and [dataset-owned histogram medians](docs/histogram-medians.md). Browser rhythm continuity, newcomer registration and scene integrity are corrected.

See [line semantics and limits](docs/line-series-semantics.md). These features are available in the published versions above. No new reference-theme or accessibility qualification is implied.

## Retained a4 / alpha.5 gallery

[Browse six a4/alpha.5 examples](https://charlesmish.github.io/figurestead/#published-gallery) or [run their exact source](examples/published-gallery/README.md). These version-bound examples remain a4/alpha.5 output, not fresh renders of a7/alpha.8 or Python 0.9.0a8.

## Figurestead at a glance

[![Eight deterministic synthetic Figurestead specimens spanning line, scatter, distribution, and temporal figure families](docs/assets/readme/figurestead-at-a-glance.png)](docs/assets/readme/figurestead-at-a-glance.png)

This retained montage records earlier rendering, including prior dash-backed overflow. It is historical imagery, not a demonstration of current implicit rhythm. The montage spans temporal response, periodic series, calibration and nonlinear relationships, distributions, grouped distributions, exact temporal coverage, and sparse observations. These are deterministic synthetic design and renderer-evaluation fixtures—not scientific measurements or findings.

## Beyond the montage

[![Populated categorical response matrix with habitat columns, response-band rows, sequential fills, percentages, and exact counts](docs/assets/readme/populated-categorical-response-matrix.png)](docs/assets/readme/populated-categorical-response-matrix.png)

The populated categorical response matrix preserves ten habitat columns and six response-band rows. Fill encodes bounded within-habitat share while each cell retains its percentage and exact count. The fixture is deterministic and synthetic; its project-defined bands are not ecological or regulatory thresholds. [Inspect the source scene, raw observations, and derived matrices](specimen-study/matrix-study.html).

## Python and browser

Figurestead's two surfaces share a normalized contract vocabulary, selected theme definitions, and evidence-oriented conventions. They do not promise identical pixels or identical renderer coverage.

- Python provides the compact plotting API used by the first-success example and the existing categorical-matrix extension shown above.
- The framework-free browser package provides its accepted core renderer registry plus the temporal extension at `@figurestead/web/extensions/temporal`.
- The populated categorical matrix is currently Python-rendered; this README does not imply a browser categorical-matrix renderer exists.

## Evidence and documentation

- [Public overview](https://charlesmish.github.io/figurestead/)
- [Historical Evidence Atlas](https://charlesmish.github.io/figurestead/evidence/)
- [Getting started with the current published packages](docs/getting-started.md)
- [Python first-success example](examples/python-first-success.py)
- [Literal dollars and intentional MathText](docs/python-plotting.md#literal-dollars-and-intentional-mathtext) — inspect wrapped subtitles at the target width
- [Python sizing, calendar ticks and comparison recipes](docs/python-layout-and-comparison.md) — includes published a5 note/count layout repairs
- [Browser first-success example](examples/browser-first-success/)
- [Python sequential heatmap ramp](docs/sequential-heatmaps.md) — published color mapping; numeric normalization unchanged
- [Static palette versus rendered-series contrast](docs/rendered-series-contrast.md)
- [Browser scene marks and coverage policy](docs/browser-scene-marks.md) — published alpha.6 band-rendering and mark-contract repair
- [Reference light/dark themes for the bounded three-series line profile](docs/reference-themes.md) — bounded exemplars, not universal qualification
- [Deterministic specimen corpus and local visual lab](specimen-study/README.md)
- [Technical-showcase reviewer packet](technical-showcase/reviewer-packet/README.md) — repository-local and undeployed

## Status and limits

Figurestead is an experimental public alpha, not a mature universal plotting library.

- The bounded persistent-identity reference profile covers the first three ordinary line series. Additional series use deterministic color/marker fallback but are not claimed to be independently distinguishable. Unconfigured lines remain solid at every series count; non-solid rhythm is authored semantics. This is [published alpha.4 behavior](docs/line-series-semantics.md), not a retroactive change to alpha.3.
- Digital paper evidence records a 6.372 pt minimum label against Figurestead's internal 6 pt project floor; it is not physical-printer certification or an external typographic standard.
- Color-vision-deficiency plates are simulations with documented model limits, not medical or universal-accessibility certification.
- Renderer coverage differs between Python and browser runtimes, and all specimens shown here are deterministic synthetic evaluation fixtures.

Figurestead is MIT licensed. See [versioning](VERSIONING.md), [third-party notices](THIRD_PARTY_NOTICES.md), and [trademarks](TRADEMARKS.md).
