#!/usr/bin/env python3
"""Safe interim build.

The current hand-designed index.html is intentionally preserved. This first
build stage validates structured data and copies the existing page into _site.
A later template migration can render data into HTML after visual parity tests.
"""
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
validator = ROOT / "scripts" / "validate.py"
result = subprocess.run([sys.executable, str(validator)], cwd=ROOT)
if result.returncode:
    raise SystemExit(result.returncode)
source = ROOT / "index.html"
content = source.read_text(encoding="utf-8")
for marker in ("<html", "</html>", "tripmap"):
    if marker not in content:
        raise SystemExit(f"ERROR: index.html missing expected marker: {marker}")
site = ROOT / "_site"
if site.exists():
    shutil.rmtree(site)
site.mkdir()
shutil.copy2(source, site / "index.html")
print("OK: existing index.html copied to _site; original design retained.")
