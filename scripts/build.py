#!/usr/bin/env python3
"""Safe interim build.

The current hand-designed index.html is intentionally preserved. This first
build stage validates structured data and verifies the published entry point.
A later template migration can render data into HTML after visual parity tests.
"""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
validator = ROOT / "scripts" / "validate.py"
result = subprocess.run([sys.executable, str(validator)], cwd=ROOT)
if result.returncode:
    raise SystemExit(result.returncode)
html = ROOT / "index.html"
content = html.read_text(encoding="utf-8")
for marker in ("<html", "</html>", "tripmap"):
    if marker not in content:
        raise SystemExit(f"ERROR: index.html missing expected marker: {marker}")
print("OK: existing index.html retained; no visual rewrite performed.")
