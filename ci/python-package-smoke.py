"""Smoke the installed Figurestead wheel, never the source tree."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
from pathlib import Path
import tempfile

from figurestead import ecdf, line, render


parser = argparse.ArgumentParser()
parser.add_argument("--expected-version", required=True)
args = parser.parse_args()
checks = []
checks.append(importlib.metadata.version("figurestead") == args.expected_version)
checks.append(callable(line))
checks.append(callable(ecdf))
with tempfile.TemporaryDirectory(prefix="figurestead-packed-smoke-") as temporary:
    output = Path(temporary) / "packed-smoke.png"
    figure, _ = line([0, 1, 2], [[0, 1, 0]])
    figure.savefig(output, dpi=100)
    payload = output.read_bytes()
    checks.append(payload.startswith(b"\x89PNG\r\n\x1a\n") and len(payload) > 1000)
    digest = hashlib.sha256(payload).hexdigest()
    ecdf_output = Path(temporary) / "packed-ecdf.png"
    ecdf_figure, _ = render("ecdf", values=[[1, 1, 3, 6], [4, 4, 4]])
    ecdf_figure.savefig(ecdf_output, dpi=100)
    ecdf_payload = ecdf_output.read_bytes()
    checks.append(ecdf_payload.startswith(b"\x89PNG\r\n\x1a\n") and len(ecdf_payload) > 1000)
    ecdf_digest = hashlib.sha256(ecdf_payload).hexdigest()

if len(checks) != 5:
    raise SystemExit(f"expected exactly 5 packed Python checks, executed {len(checks)}")
if not all(checks):
    raise SystemExit(f"packed Python smoke failed: {checks}")
print({"suite": "python-packed-smoke", "expectedCaseCount": 5, "executedCaseCount": len(checks), "pngSha256": digest, "ecdfPngSha256": ecdf_digest, "result": "PASS"})
