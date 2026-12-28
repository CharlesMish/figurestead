# Figurestead alpha version identities

## Current published versions · December 27, 2026 (America/Chicago)

Install `figurestead==0.9.0a9` and `@figurestead/web@0.9.0-alpha.9`.
[PyPI](https://pypi.org/project/figurestead/0.9.0a9/) and
[npm](https://www.npmjs.com/package/@figurestead/web/v/0.9.0-alpha.9) serve the files
from [PR #86](https://github.com/CharlesMish/figurestead/pull/86) at `79eda226ff32f003712aee2a9607cd3ef467499f`.
npm `alpha` points to `0.9.0-alpha.9`. The `latest` tag remains at `0.9.0-alpha.1`.

Python adds exact scatter membership, grouped focus rings, bounds checks
for titles and focus labels, and an opt-in diverging matrix scale. Positional
metadata must be ordered. Browser lines support per-series null observations
and calendar-aligned UTC ticks down to whole milliseconds. The schema stays
at 0.4, the renderer API at 1 and the dependency floors are unchanged.
The two package versions advance independently.

See [installation](docs/getting-started.md), [publication evidence](release/README.md)
and the [frozen preparation notes](release/notes/0.9.0a9-web-alpha.9.md).

## Historical Python a8 release (2026-12-01 America/Chicago)

- Python: `figurestead` **0.9.0a8**.
- Python-only GitHub prerelease: [`v0.9.0-python-alpha.8`](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-python-alpha.8).
- Release target: `8342cf4d23bbd8e38066b35274e030e02da19b4b` (PR #79).
- Registries: TestPyPI and PyPI. [TestPyPI run 46563281658](https://github.com/CharlesMish/figurestead/actions/runs/46563281658) and [PyPI run 46564042788](https://github.com/CharlesMish/figurestead/actions/runs/46564042788) completed November 30, 2026 (America/Chicago). The GitHub prerelease was published December 1, 2026 (America/Chicago).
- Browser package, unchanged by this release: `@figurestead/web` **0.9.0-alpha.8**.
- At that release npm `alpha` remained alpha.8 and `latest` remained alpha.1.
- [`v0.9.0-alpha.8`](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.8) remains at `6099ab719bab5ab8cdaea06777268cec18c38e84`.

Published 0.9.0a8 adds optional `series_slots`, `point_style`, `series_styles`, `draw_order`, and `legend_order` on `scatter` and `strip_summary`; histogram `shared_bins` and `stat="fraction"`; and `ecdf()`, the sixth ordinary Python plotter. Those controls are absent from published 0.9.0a7. There is no browser empirical CDF. Schema 0.4, renderer API 1 and consumer dependency floors are unchanged. The [preparation notes](release/notes/0.9.0a8.md) remain a preparation-time record. The retained a7 wheel, a7 sdist, and alpha.8 tarball stay bound to `6099ab719bab5ab8cdaea06777268cec18c38e84`. They are not a8 output.

## Historical browser alpha.8 release (2026-11-26 America/Chicago)

- Browser: `@figurestead/web` **0.9.0-alpha.8**.
- Coordinated GitHub prerelease: [`v0.9.0-alpha.8`](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.8).
- Release target: `6099ab719bab5ab8cdaea06777268cec18c38e84` (PR #71).
- Python package published with that browser release: `figurestead` **0.9.0a7**. It remains installable and is no longer the current Python release.
- At that release npm `alpha` pointed to alpha.8 and `latest` remained alpha.1.

The accepted exact a7 wheel, a7 sdist and alpha.8 npm tarball were published and verified without rebuilding. The [browser release record](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.8), [retained artifact index](release/README.md) and [current onboarding](docs/getting-started.md) are the living publication authorities for those bytes. Schema 0.4, renderer API 1, dependency floors and package counters are unchanged.

Changes shipped in that coordinated release, since a6/alpha.7, include PR #67's truthful browser ticks, PR #68's literal Python legend labels, PR #69's SVG point-series legend glyphs, and PR #70's heatmap profile-grid suppression. The original [preparation notes](release/notes/0.9.0a7-web-alpha.8.md) retain their historical status. Those retained bytes are not a8 output.

## Historical a6 / alpha.7 release

Python `0.9.0a6` and browser `0.9.0-alpha.7` were published October 23, 2026 (America/Chicago) at `7d5d959ad9c4387c445a6b34a8b67a18505ed477` (PR #65). The [alpha.7 release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.7) records the PR #60, #62 and #63 corrections. At publication, npm `alpha` pointed to alpha.7.

## Historical a5 / alpha.6 release

Python `0.9.0a5` and browser `0.9.0-alpha.6` were published October 14, 2026 (America/Chicago) at `56faf759a282d428602d0c02027112f6a508e471` (PR #59). The [alpha.6 release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.6) records measured footers, transactional single-path exports, browser mark bands and scientific-meaning repairs. Its exact retained bytes, source bindings, and version-specific descriptions are unchanged; at its publication, npm `alpha` pointed to alpha.6.

## Historical a4 / alpha.5 release

Python `0.9.0a4` and browser `0.9.0-alpha.5` were published 2026-10-04 at
`889b8d15f364b4edbc71a9eec4ce572f73d705b5`. The
[release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.5)
contains SVG typography/subtitle, dense-array validation, DirectLabels lifecycle,
authored matrix-domain and minimum-dependency compatibility repairs.
At publication, npm `alpha` pointed to alpha.5 and `latest` remained alpha.1.
The [preparation notes](release/notes/0.9.0a4-web-alpha.5.md), review record,
package-embedded READMEs and a4/alpha.5 gallery retain their original context.

## Historical a3 / alpha.4 release

Python `0.9.0a3` and browser `0.9.0-alpha.4` were published 2026-09-29 UTC at
`9260af190e60c621244072675c238db4822b8632`.
Their [release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.4)
and retained artifacts remain available. Their features carry forward into later releases.

## Historical a2 / alpha.3 foundation

Python `0.9.0a2` and browser `0.9.0-alpha.3` remain published historical versions. Their coordinated [prerelease](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.3) was published 2026-09-20 UTC. B2 S1–S3 identity, `series_slots`, baseline direct labels and the bounded reference-theme designation already shipped there. Python a1 and browser alpha.1/alpha.2 remain historical as well.

The public landing page retains version-bound a4/alpha.5 gallery examples and a2/alpha.3 specimens alongside an earlier-alpha archive. Their image bytes and manifests are historical authority, not a7/alpha.8 or Python 0.9.0a8 output. Website status updates and deployment are separate from package publication; use the current GitHub onboarding for install versions.

## Version and retention conventions

Python uses PEP 440; npm and Git prerelease tags use SemVer spelling. The package counters are independent. A coordinated tag may name both versions; it does not force their suffixes to match. The Python-only tag `v0.9.0-python-alpha.8` names published Python 0.9.0a8 and does not move `v0.9.0-alpha.8`. Private repository tooling stays at 0.0.0; schema and renderer API versions are unchanged.

Exact-version installs are reproducible; `@alpha` intentionally follows the prerelease channel. Retained artifacts and source-input ledgers are immutable. Verify them against their producing authority, not later repository prose. Any future preparation and publication requires separate review and authorization; it must not replace published bytes or move historical tags.
