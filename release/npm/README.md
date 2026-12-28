# Figurestead npm retained candidates

This directory defines the retained-candidate lifecycle for
`@figurestead/web`. It began after `0.9.0-alpha.1`; it does not claim that the
already-published first alpha used this repaired process.

## Published alpha.9 · December 27, 2026 (America/Chicago)

Install `npm install --save-exact @figurestead/web@0.9.0-alpha.9`.
The [publication run](https://github.com/CharlesMish/figurestead/actions/runs/52212696121)
used protected-main commit `79eda226ff32f003712aee2a9607cd3ef467499f`.
The first attempt published the archive and then timed out during registry
readback. The verification job alone was retried and passed. The public
archive matches the [retained checksum](0.9.0-alpha.9/SHA256SUMS.txt).
The `alpha` tag selects alpha.9 and `latest` remains alpha.1.
See the [coordinated release record](../README.md). Do not republish.

## Historical alpha.8 (2026-11-26 America/Chicago)

`@figurestead/web@0.9.0-alpha.8` is public from the exact retained archive under `0.9.0-alpha.8`, at protected-main commit `6099ab719bab5ab8cdaea06777268cec18c38e84` (PR #71). The tarball is 108701 bytes, sha256 `1236ad8cfead12db6d979b8505cdd70fb80d6554faf974a2ae224248c5eb6113`. It carries PR #67's tick-label correction and PR #69's SVG legend glyphs. The coordinated Python `0.9.0a7` release carries PR #68 and PR #70. npm `alpha` points at alpha.8 and `latest` remains alpha.1. The [preparation notes](../notes/0.9.0a7-web-alpha.8.md) remain a preparation-time record.

[Publication run 45928919912](https://github.com/CharlesMish/figurestead/actions/runs/45928919912) succeeded. The later Python 0.9.0a8 publication does not rebuild, replace, or represent this tarball. Do not dispatch another npm publication for alpha.8.

## Historical published alpha.7 (2026-10-23 America/Chicago)

`@figurestead/web@0.9.0-alpha.7` is public from the exact independently reviewed retained archive under `0.9.0-alpha.7`, at accepted protected-main commit `7d5d959ad9c4387c445a6b34a8b67a18505ed477` (PR #65). At publication, npm `alpha` pointed to alpha.7 and `latest` remained alpha.1. The [coordinated GitHub release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.7) records the reviewed download hash and source bindings.

[Publication run 39905884506](https://github.com/CharlesMish/figurestead/actions/runs/39905884506) succeeded. Its registry readback converged on the last bounded attempt, with only one publish command. Public bytes, integrity, provenance and consumers were verified. Historical candidate archives and package-embedded preparation README bytes remain unchanged.

Release tooling uses patched Node 24.22.1 / npm 11.19.1 and checks Node 22.23.4 / npm 10.9.9 against the existing public engine floor `>=22.22.0`. Vite 8.2.4 is development/test tooling, not a Figurestead runtime dependency. Future publication still requires exact retained bytes, protected main, accepted hash, OIDC and confirmation. Do not repeat a completed publication.

## Historical published alpha.6 (2026-10-14 America/Chicago)

`@figurestead/web@0.9.0-alpha.6` was published from the retained archive under `0.9.0-alpha.6` at PR #59 merge `56faf759a282d428602d0c02027112f6a508e471`. At publication, npm `alpha` pointed to alpha.6 and `latest` remained alpha.1. Its [coordinated release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.6), preparation notes and package-embedded READMEs remain historical. Frozen PR #57's earlier rejected candidate bytes are not this release.

## Historical published alpha.5 (2026-10-04)

`@figurestead/web@0.9.0-alpha.5` is published from the exact retained tarball under
its versioned directory. At publication, npm `alpha` pointed to alpha.5; `latest`
remained alpha.1. [Install the package](../../web/README.md#first-figure).

[Run 37227522331](https://github.com/CharlesMish/figurestead/actions/runs/37227522331)
completed publication and bounded public readback at accepted merge
`889b8d15f364b4edbc71a9eec4ce572f73d705b5`. The
[coordinated release](https://github.com/CharlesMish/figurestead/releases/tag/v0.9.0-alpha.5)
records matching public bytes and fresh installed-package consumers.
The [preparation notes](../notes/0.9.0a4-web-alpha.5.md),
[exact-artifact record](../reviews/0.9.0a4-web-alpha.5.json) and packed README
retain their historical pre-publication wording. The original tarball and
checksum remain unchanged; publication is complete.

## Historical published alpha.4 (verified 2026-09-29)

`0.9.0-alpha.4` is published from the exact retained tarball under its versioned directory. At that verification, `alpha` pointed to alpha.4 and `latest` remained alpha.1. The existing parameterized publication workflow and exact candidate verifier are unchanged. See [coordinated release notes](../notes/0.9.0a3-web-alpha.4.md).

[Run 36508701820](https://github.com/CharlesMish/figurestead/actions/runs/36508701820) passed retained-candidate verification and Trusted Publishing, but its public-readback job exhausted the 120-second visibility window. Independent read-only verification subsequently confirmed the exact retained SHA-256/SHA-512, registry signature, provenance bound to that run and commit `9260af190e60c621244072675c238db4822b8632`, and both dist-tags. Fresh exact-version/`@alpha`, ESM, TypeScript, Vite and Chromium/Firefox consumers passed. Publication succeeded after delayed visibility; no second publication was attempted. The workflow's original timeout conclusion remains part of the record.

Alpha.3 remains published and retained unchanged. At the historical 2026-09-27 verification, `alpha` pointed to alpha.3 and `latest` remained alpha.1. The [alpha.3 preparation notes](../notes/0.9.0a2-web-alpha.3.md) record that earlier preparation, not pending publication.

## Publication readback policy

The prior 120-second visibility timeout remains a known operational limitation.
A readback timeout after npm success is a hold for manual read-only verification,
not permission to repeat the publishing command or entire workflow. Rerun only
`verify-public-registry.mjs` with the same exact version, approved hash and tag
(or re-run only the readback job). Never automatically republish, recut or change
credentials. The publisher must independently verify public bytes, metadata and
requested tags before calling the release complete. Preparation does not prove
that current external OIDC/environment configuration will still authorize a
future publication; that can only be confirmed during an approved dispatch.

## Historical published alpha.2 state

`@figurestead/web@0.9.0-alpha.2` is published. Its accepted candidate is
retained at
`release/npm/0.9.0-alpha.2/dist/figurestead-web-0.9.0-alpha.2.tgz`, was packed
once from accepted source-only authority
`27bc7f88985353c598d9b8f67bcf39c20def33d2`, and was retained by commit
`750c8a3c58a14f9619dbd93af8dde6dfdaa7a092` after the complete protected
correctness floor passed. The retained artifact is 84,601 bytes with 62 archive
members and SHA-256
`ac737f3e243b6cb941c801c387a9725dd565132cab5fa1e4c74cb4ebd4eb7f78`.

GitHub Actions run `32093254496` passed its unprivileged candidate gate,
protected-commit/exact-byte reverification, and Trusted Publishing/OIDC
`npm publish` step; npm emitted `+ @figurestead/web@0.9.0-alpha.2`. The overall
workflow run then failed because its immediate `npm pack` registry readback saw
`ETARGET` before npm propagation completed. This was a failed workflow run
after successful publication, not a failed release, and no second publication
was attempted.

Independent read-only verification after propagation downloaded registry bytes
that were byte-for-byte identical to the retained candidate: the same SHA-256,
84,601-byte size, and 62 members. Registry provenance attestation is present;
at that historical alpha.2 readback, the `alpha` dist-tag pointed to `0.9.0-alpha.2`, while `latest` remained
`0.9.0-alpha.1`.

The earlier alpha.2 digest and its final rejected disposition remain preserved
in Git history and in [REJECTIONS.md](REJECTIONS.md); those bytes must not be
published or restored as the active candidate.

Do not label any current pack as the historical `0.9.0-alpha.1` candidate: the
original reviewed pre-publication bytes were not retained and cannot be
reconstructed with honest provenance.

The public registry artifact for `@figurestead/web@0.9.0-alpha.1` was downloaded
read-only on 2026-08-14 and had SHA-256
`7b3e756c5193d53205925060a5005340a8e57a62550a720253a67391787ebe6a`,
matching the previous observation. Registry metadata exposed an npm signature
and integrity value, but no `dist.attestations` field was observed. This is
historical registry evidence, not a retained candidate.

## Prospective structure

```text
release/npm/
  README.md
  <version>/
    SHA256SUMS.txt
    dist/
      figurestead-web-<version>.tgz
```

`SHA256SUMS.txt` must contain exactly one newline-terminated canonical record:

```text
<64 lowercase hex SHA-256>  figurestead-web-<version>.tgz
```

The manifest cannot select another path. The verifier derives the only trusted
path itself as
`release/npm/<version>/dist/figurestead-web-<version>.tgz`, hashes those exact
bytes directly, and requires the approved dispatch SHA-256 and manifest digest
to match them.

## Future candidate lifecycle

1. Intentionally prepare the next package version in `web/package.json` and its
   package-version export through a separately authorized release change.
2. From that reviewed source, run `npm pack ./web --pack-destination
   release/npm/<version>/dist` once to create the candidate.
3. Record the exact candidate SHA-256 in the strict manifest above.
4. Run the canonical preflight:

   ```sh
   node release/npm/verify-candidate.mjs \
     --version <version> \
     --expected-sha256 <approved-sha256> \
     --release-root release/npm
   ```

5. Review the tarball identity, exact digest, package name/version, metadata,
   root import, and temporal-extension import. Land the versioned directory and
   manifest through normal protected review.
6. Dispatch publication from that protected-main commit using the manifest
   digest as `expected_sha256` and the confirmation phrase:
   `publish @figurestead/web <version> with tag <tag> from accepted tarball`.
7. The unprivileged workflow job verifies the retained candidate first. Only
   then may the environment/OIDC publication job start; it repeats the same
   canonical preflight and publishes the exact derived tarball path.
8. After publication, run the bounded public-registry verifier. It waits only
   for narrowly identified propagation states and accepts only a registry
   download whose SHA-256 exactly equals the same approved digest.

`verify-all-candidates.mjs` verifies every versioned directory in PR CI. An
absence of versioned directories is an explicit safe passing state before a
candidate exists or while a rejected candidate is being recut. Every retained
candidate present must pass the complete verifier.

## Node authorities

The public `@figurestead/web` consumer package supports Node `>=22.22.0` with no
speculative upper ceiling. Git history shows that the former `>=24 <25` range
entered with the original public-package metadata rather than with a recorded
consumer-runtime incompatibility. Disposable packed candidates were exercised
on Node 22.22.0, 22.23.2, 24.19.0, and 25.9.0 through ordinary and engine-strict
installs, root and temporal imports, and six theme imports; the minimum, Node
24, and Node 25 cases also passed the packed TypeScript fixtures and Vite build.
Figurestead repository development, candidate verification, and trusted
publication remain separately pinned to Node 24 by the private root tooling
package and workflows. Widening the consumer range does not change the
release-tooling authority.

## Artifact-audit boundaries

The packed README first-success regression extracts its code from the README
inside a temporary or retained tarball and runs it against that installed
package. It also guards the specific rejected stale phrases. This proves the
tested packed documentation and package correspond operationally; it is not a
general semantic-staleness detector.

The candidate verifier intentionally does not compare a retained README with
arbitrary later `main`: an accepted candidate may remain publishable after the
source branch advances. Semantic truthfulness therefore remains an explicit
artifact-review responsibility rather than an ambiguous current-tree hash
check.

The alpha.2 packing OS/architecture was not recorded in committed
contemporaneous evidence and is therefore not inferred here. Reviewer x64
repacking did not reproduce the retained gzip stream byte-for-byte, while the
uncompressed tar payload and all 62 member contents/metadata matched source
authority. The release guarantee is exact-byte retention plus approved SHA-256
binding: independently regenerated npm packs may differ at gzip-stream level
across environments even when their tar payload and member contents are
identical. Publication consumes the retained bytes and does not depend on
repacking, so this does not weaken alpha.2 artifact provenance.

`verify-current-package.mjs` reports the SHA-256 of its disposable fresh pack
as machine-readable informational output. That digest verifies the temporary
pack it tests; it is deliberately not compared with a retained candidate as a
pass/fail invariant.

The packed package still records source-only `prepack` and `postpack` theme
staging hooks whose helper is not shipped. Ordinary installation and all public
imports are unaffected. Consumer repacking/vendoring is a non-blocking edge and
is held for a separately designed lifecycle change; the canonical repository
pack path remains authoritative.

## Trust boundary

The approved SHA-256 remains an explicit manual workflow-dispatch input. The
manifest records the reviewed digest but cannot redirect trust. Candidate
verification is local/read-only and requires no registry credentials or OIDC.
The publish job retains `contents: read` and `id-token: write` only after its
unprivileged candidate gate succeeds.

## Post-publication registry readback

`verify-public-registry.mjs` is a separate, read-only gate after a successful
publish command. It uses seven attempts with deterministic delays of 0, 5, 10,
15, 30, 30, and 30 seconds: at most 120 seconds of waiting. It retries only
when the exact version is not visible (HTTP 404), exact-version metadata is
visible while its tarball still returns 404, or the requested dist-tag has not
yet converged. There is no automatic republish path.

Malformed metadata, unexpected HTTP/authentication responses, wrong
package/version identity, unsafe tarball location, and local input errors fail
closed without being treated as propagation. Once tarball bytes are visible,
a SHA-256 mismatch is an immediate `POST_PUBLISH_INTEGRITY_FAILURE` with no
retry. Exhausting the bounded visibility window produces
`POST_PUBLISH_VISIBILITY_TIMEOUT` and explicitly instructs the operator not to
republish automatically. Success requires the registry tarball SHA-256 to equal
the approved retained-candidate SHA-256 and the requested dist-tag to point to
the exact version.
