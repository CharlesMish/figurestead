# Figurestead alpha version identities

## Unpublished preparation candidate: Python 0.9.0a8

The candidate identity is Python `0.9.0a8`, prepared from protected main
`41ba0793d8d8c07ecb00dee9fa1c075cff596a55` after accepted PRs #73, #74, #75,
#76, #77 and #78. PyPI and TestPyPI were checked read-only before preparation
and did not have 0.9.0a8. The browser package stays `@figurestead/web@0.9.0-alpha.8`.
There is no new npm release. The proposed tag is `v0.9.0-python-alpha.8`.
It was absent and has not been created. It does not replace `v0.9.0-alpha.8`.
Availability must be rechecked immediately before any separately authorized publication.

See [candidate notes](release/notes/0.9.0a8.md). Schema 0.4,
renderer API 1 and consumer dependency floors remain unchanged. A producing commit binds
package inputs, and a later retaining commit binds the exact Python archives and ledger.
Neither source version strings nor a successful local build establish publication.

## Current published release (2026-11-26 America/Chicago)

- Python: `figurestead` **0.9.0a7**.
- Browser: `@figurestead/web` **0.9.0-alpha.8**.
- Coordinated GitHub prerelease: [`v0.9.0-alpha.8`](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.8).
- Release target: `6099ab719bab5ab8cdaea06777268cec18c38e84` (PR #71).
- npm `alpha` points to alpha.8; `latest` intentionally remains alpha.1.

The accepted exact wheel, sdist and npm tarball were published and verified on TestPyPI, PyPI, npm and GitHub without rebuilding. The [release record](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.8), [retained artifact index](release/README.md) and [current onboarding](docs/getting-started.md) are the living publication authorities. Schema 0.4, renderer API 1, dependency floors and package counters are unchanged.

Changes newly shipped since a6/alpha.7 include PR #67's truthful browser ticks, PR #68's literal Python legend labels, PR #69's SVG point-series legend glyphs, and PR #70's heatmap profile-grid suppression. The original [preparation notes](release/notes/0.9.0a7-web-alpha.8.md) retain their historical status. The retained a7 wheel, a7 sdist, and alpha.8 tarball stay bound to that release commit. They are not a8 output.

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

The public landing page retains version-bound a4/alpha.5 gallery examples and a2/alpha.3 specimens alongside an earlier-alpha archive. Their image bytes and manifests are historical authority, not a7/alpha.8 or unpublished a8 output. Website status updates and deployment are separate from package publication; use the current GitHub onboarding for install versions.

## Version and retention conventions

Python uses PEP 440; npm and Git prerelease tags use SemVer spelling. The package counters are independent. A coordinated tag may name both versions; it does not force their suffixes to match. The proposed Python-only tag `v0.9.0-python-alpha.8` names this candidate and does not move `v0.9.0-alpha.8`. Private repository tooling stays at 0.0.0; schema and renderer API versions are unchanged.

Exact-version installs are reproducible; `@alpha` intentionally follows the prerelease channel. Retained artifacts and source-input ledgers are immutable. Verify them against their producing authority, not later repository prose. Any future preparation and publication requires separate review and authorization; it must not replace published bytes or move historical tags.
