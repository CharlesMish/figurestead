# Figurestead retained release artifacts

Python artifacts and npm candidates use separate retained-byte
lifecycles. See [`npm/README.md`](npm/README.md) for the npm
candidate process; no original npm `0.9.0-alpha.1` candidate is present here.

## Published Python 0.9.0a9 and browser 0.9.0-alpha.9

December 27, 2026 (America/Chicago) · [TestPyPI](https://github.com/CharlesMish/figurestead/actions/runs/52207198961) · [PyPI](https://github.com/CharlesMish/figurestead/actions/runs/52207999199) · [npm](https://github.com/CharlesMish/figurestead/actions/runs/52212696121)

[PyPI](https://pypi.org/project/figurestead/0.9.0a9/) and
[npm](https://www.npmjs.com/package/@figurestead/web/v/0.9.0-alpha.9) serve the files
from [PR #86](https://github.com/CharlesMish/figurestead/pull/86) at `79eda226ff32f003712aee2a9607cd3ef467499f`.
npm `alpha` points to `0.9.0-alpha.9`. The `latest` tag remains at `0.9.0-alpha.1`.

The Python packages on TestPyPI and PyPI and the npm tarball matched the
[three retained checksums](reviews/0.9.0a9-web-alpha.9.SHA256SUMS.txt).
The [first npm run](https://github.com/CharlesMish/figurestead/actions/runs/52212696121/attempts/1)
published once and timed out waiting for visibility. Only the
[read-only check](https://github.com/CharlesMish/figurestead/actions/runs/52212696121/job/161476206624)
ran again. It verified the expected package, tag and 113,183 bytes.
The provenance statement refers to the original publishing attempt.

The [artifact record](reviews/0.9.0a9-web-alpha.9.json) binds Python producer
`6d4890be3a1410b4322dfc5993c762638b487a64` and browser producer
`5225df876d304dc3e2dc4f52dcbab802537c1442`. The accepted retaining revision
is `488af9ce9315d194feb0ebe8ddca6bf79529b87c`. The earlier unapproved
Python files at `1438eb3f` were superseded before publication.

The [preparation notes](notes/0.9.0a9-web-alpha.9.md), package-embedded
READMEs and ledgers describe their state at preparation time. Keep them
unchanged. See [current installation instructions](../docs/getting-started.md).

For read-only checks run `python release/python/verify_candidate.py --version 0.9.0a9`
and `node release/npm/verify-all-candidates.mjs`. Reserve `--check-source`
for the producing inputs. Do not rebuild or republish these versions.
Pages deployment is separate.

## Published Python 0.9.0a8 — exact reviewed bytes preserved

The accepted producing commit is `2b6c138b2a1d0806d16984645cf300272bdc4d71`; retaining commit `3d2067fb61bf0607227c8de45e300bb6b08e9c2b` preserves the exact wheel and sdist, checksums and [source-input ledger](reviews/0.9.0a8.json). Published tag `v0.9.0-python-alpha.8` points at merge `8342cf4d23bbd8e38066b35274e030e02da19b4b`. The [preparation notes](notes/0.9.0a8.md) remain a preparation-time record, not a retroactive postpublication description. No npm tarball was produced. The retained a7 wheel, a7 sdist, and alpha.8 browser tarball were not rebuilt and are not 0.9.0a8 output.

The exact reviewed bytes were published without rebuilding:

- [TestPyPI workflow](https://github.com/CharlesMish/figurestead/actions/runs/46563281658)
- [PyPI workflow](https://github.com/CharlesMish/figurestead/actions/runs/46564042788)

The wheel is 121564 bytes, sha256 `64a7677815598e1e637dfc5fa353dcf1471493678e71a17f1362da40cc38fb77`. The sdist is 504599 bytes, sha256 `d3b2d4a3f6976c9a00b2fccbcd13ec190cf5b8f944c5d6e76959604ee2314451`. Verify `python release/python/verify_candidate.py --version 0.9.0a8`. Also keep `verify_candidate.py --version 0.9.0a7`. Use `--check-source` only with the producing inputs or authenticated disposable source fixtures. Ordinary CI verifies frozen authority, not equality with arbitrary future main. The a8 ledger binds the Python plotting reference and the a8 notes without redefining previous inventories.

There is no browser empirical CDF. `v0.9.0-alpha.8` stays at `6099ab719bab5ab8cdaea06777268cec18c38e84`. Do not dispatch another publication for 0.9.0a8, and do not deploy Pages from this record.

## Published a7 / alpha.8 — exact reviewed candidate preserved

The accepted producing commit is `9afd3a08badf7bd3850008f1542829f03384b87a`; retaining merge `6099ab719bab5ab8cdaea06777268cec18c38e84` preserves the exact wheel, sdist and npm archive, checksums and [source-input ledger](reviews/0.9.0a7-web-alpha.8.json). The [preparation notes](notes/0.9.0a7-web-alpha.8.md) and package-embedded READMEs remain immutable preparation-time records, not retroactive postpublication descriptions. Those bytes were not produced by Python 0.9.0a8.

The exact reviewed bytes were published without rebuilding:

- [TestPyPI workflow](https://github.com/CharlesMish/figurestead/actions/runs/45926983382)
- [PyPI workflow](https://github.com/CharlesMish/figurestead/actions/runs/45928610179)
- [npm workflow](https://github.com/CharlesMish/figurestead/actions/runs/45928919912)

npm `alpha` points to alpha.8; `latest` remains alpha.1. The retained browser tarball stays `figurestead-web-0.9.0-alpha.8.tgz`, 108701 bytes, sha256 `1236ad8cfead12db6d979b8505cdd70fb80d6554faf974a2ae224248c5eb6113`. The retained Python wheel is 107255 bytes, sha256 `469691b5fd6ea617c9ad99fcb1824de24200ec2adc3f6868304bbae8ea548229`. The retained sdist is 483814 bytes, sha256 `07c46905e271d5feae39a151c773437c6d9d8aacef633320994b66193866e1d5`.

## Published a6 / alpha.7 — exact reviewed candidate preserved

The accepted producing commit is `26b169b38ad2c3d7afce6e3642cfebd569740b66`; retaining head `17e625b47d54fe8438043a989d2f890d6e2afbf9` preserves the exact wheel, sdist and npm archive, checksums and [source-input ledger](reviews/0.9.0a6-web-alpha.7.json). The [preparation notes](notes/0.9.0a6-web-alpha.7.md) and package-embedded READMEs remain immutable preparation-time records, not retroactive postpublication descriptions.

The exact reviewed bytes were published without rebuilding; each stage verified public downloads and clean consumers:

- [TestPyPI workflow](https://github.com/CharlesMish/figurestead/actions/runs/39905437501)
- [PyPI workflow](https://github.com/CharlesMish/figurestead/actions/runs/39905659408)
- [npm workflow](https://github.com/CharlesMish/figurestead/actions/runs/39905884506)

At that publication, npm `alpha` pointed to alpha.7; `latest` remained alpha.1. npm public readback converged on the final bounded attempt, after a single successful publish command. Recheck registry state before any future publication; these versioned bytes must never be republished or replaced. Retained artifact verifiers may be run read-only against their original source/ledger authority. Website publication is separate.

## Published a5 / alpha.6 — corrected candidate preserved

The exact reviewed corrected archives under `python/0.9.0a5` and
`npm/0.9.0-alpha.6` were published without rebuilding. The
[original candidate notes](notes/0.9.0a5-web-alpha.6.md) and review/source ledgers
remain preparation-time records, not current publication status. Frozen PR #57 at
`a823a13393d1a0fbae5e7cb8a50fbb5a0df80722` retains the earlier candidate unchanged;
its checksums and acceptance do not apply to this release. The Python description
comes from `docs/package-python.md`, bound in the a5 ledger; historical versions
retain their original root-README metadata binding.

Read-only checks: `python release/python/verify_candidate.py --version 0.9.0a5`
and `python release/python/test_publish_workflow.py`. Use `--check-source` only
against the producing inputs, never arbitrary later main. The protected-main,
confirmation and named-environment publishers consume retained bytes, not a fresh
build. Their completed runs are recorded below; do not repeat publication.

Completed exact-byte publisher runs at the release target:
[TestPyPI 38661556420](https://github.com/CharlesMish/figurestead/actions/runs/38661556420),
[PyPI 38661752851](https://github.com/CharlesMish/figurestead/actions/runs/38661752851),
and [npm 38662248318](https://github.com/CharlesMish/figurestead/actions/runs/38662248318)
all succeeded. At that earlier release, npm `alpha` pointed to alpha.6; `latest` remained alpha.1.

PR #60 source at `2df0023cb81a7b04c231ad889306f1dc4c4f0a20` contains later
interpolation, factual-description/auxiliary-boundary and category-tick repairs.
Those changes shipped subsequently in a6/alpha.7; they do not redefine the earlier a5/alpha.6 archives. Future publication still requires separate acceptance and authorization.

## Python registry workflow

This directory binds the accepted `figurestead` Python alpha artifacts to a manually dispatched, OIDC-only TestPyPI/PyPI workflow. It never builds or repacks them.

## Published a2 / alpha.3

Python `0.9.0a2` and npm `0.9.0-alpha.3` are public. The coordinated [GitHub prerelease](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.3) was published 2026-09-20 UTC. Their retained artifacts and a2 source ledger remain unchanged; `python/verify_candidate.py --version 0.9.0a2` verifies that historical binding without comparing it to later main. The [original preparation notes](notes/0.9.0a2-web-alpha.3.md) remain historical.

## Published and verified a3 / alpha.4

Published 2026-09-29 through the reviewed exact-artifact workflows: Python `0.9.0a3` on TestPyPI and PyPI; npm `0.9.0-alpha.4` under `alpha`, with `latest` unchanged at alpha.1. The [coordinated prerelease](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.4) targets `9260af190e60c621244072675c238db4822b8632` and attaches the same verified bytes. See [release notes](notes/0.9.0a3-web-alpha.4.md). Python distributions live in `python/0.9.0a3/dist`, with strict `SHA256SUMS.txt` and `SOURCE_INPUTS.json` bindings. Run `python release/python/verify_candidate.py --version 0.9.0a3 --check-source` from the producing checkout to verify exact bytes, metadata, README, wheel/sdist source and the expanded a3 docs inventory. Historical verification omits `--check-source`; later main never redefines retained artifacts.

The ledger binds package-input contents without a circular commit hash. The coordinated record in `release/reviews/0.9.0a3-web-alpha.4.json` records the producing authority, tool versions, archive/source hashes and consumer checks; its retaining commit binds artifacts and ledger. These exact bytes were published without rebuilding or repacking. The coordinated record remains an immutable preparation-time record; its authorization/status fields are historical, not current publication status. Independent acceptance and separate publication authorization remain required for future releases.

## Published and verified a4 / alpha.5

Published 2026-10-04 at accepted merge
`889b8d15f364b4edbc71a9eec4ce572f73d705b5`: Python `0.9.0a4` and browser
`0.9.0-alpha.5`. The candidate was prepared from merged source
`2cc3b28e9c7a3c6543848549a2b7de7b3ab484c5`. See
[changes and limits](notes/0.9.0a4-web-alpha.5.md) and the
[exact-artifact preparation record](reviews/0.9.0a4-web-alpha.5.json).
The retained Python files are under `python/0.9.0a4`; the npm tarball is under
`npm/0.9.0-alpha.5`. These exact reviewed bytes were published without rebuilding.
The notes, preparation record and package-embedded READMEs intentionally retain
their preparation-time status; the
[GitHub release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.5)
and publisher runs record completed publication. At that release, npm `alpha` pointed to alpha.5;
`latest` remained alpha.1.

Read-only verification:

```sh
python release/python/verify_candidate.py --version 0.9.0a4
python release/python/test_candidate.py
python release/python/test_publish_workflow.py
```

Add `--check-source` only when checking the producing candidate source. Later
main must not redefine a retained artifact. Existing a2/a3 verification remains
bound to its original ledger and bytes. The a4 source inventory additionally
binds matrix-domain and SVG typography scope documents and the new release note.

### Completed a4 dispatch record (do not repeat)

- `publish figurestead 0.9.0a4 to testpypi`
- `publish figurestead 0.9.0a4 to pypi`

Both dispatches used `expected_commit=889b8d15f364b4edbc71a9eec4ce572f73d705b5`.
[TestPyPI run 37226888103](https://github.com/CharlesMish/figurestead/actions/runs/37226888103),
[PyPI run 37227419795](https://github.com/CharlesMish/figurestead/actions/runs/37227419795)
and [npm run 37227522331](https://github.com/CharlesMish/figurestead/actions/runs/37227522331)
succeeded. The release records matching public download hashes and fresh
installed-package consumers. TestPyPI verification preceded PyPI publication.

## Completed a3 dispatch record (do not repeat)

- TestPyPI: `publish figurestead 0.9.0a3 to testpypi`
- PyPI: `publish figurestead 0.9.0a3 to pypi`

Both dispatches used `expected_commit=9260af190e60c621244072675c238db4822b8632`. [TestPyPI run 36508031816](https://github.com/CharlesMish/figurestead/actions/runs/36508031816) and [PyPI run 36508341819](https://github.com/CharlesMish/figurestead/actions/runs/36508341819) succeeded; public filenames, registry digests and downloaded bytes matched the retained wheel/sdist. PyPI clean installs passed on Python 3.10, 3.12 and 3.14. The production path reauthenticated identical TestPyPI bytes before publishing.

## Historical accepted a1 files (unchanged)

| File | SHA-256 |
|---|---|
| `figurestead-0.9.0a1-py3-none-any.whl` | `29bdfb3f38d0933a237248fc9cdf5e6b92ebf1dff47a734fc363f07061e4ddb5` |
| `figurestead-0.9.0a1.tar.gz` | `935d3344ceb1e6e43fbe96215115079dda9783320c7c53d16e03a08dc75570bb` |

## Integrity rule

The configured Python workflow consumed only the two versioned retained a6 distributions and their exact embedded hashes, after protected-main/commit/confirmation and source-input gates. PyPI requires the same bytes verified on TestPyPI first. Never replace historical a1/a2/a3 bytes or retag their records as a4. Candidate bytes and their bindings require independent acceptance before any authorized publication.
