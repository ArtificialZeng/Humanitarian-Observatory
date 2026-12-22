#!/usr/bin/env python3
"""
rebuild_aidfloor.py — End-to-end offline reproducibility & privacy-scrubbed evidence packager.
Uses Python 3 standard library only:
1. Runs analyze_aidfloor.py (verifies SHA-256 & extracts XML values into 5 CSV ledgers).
2. Runs build_aidfloor.py (builds standalone bilingual offline AidFloor.html).
3. Runs test_aidfloor.py (verifies counts, arithmetic, offline HTML purity, and zero private paths).
4. Packages AidFloor-evidence.zip with normalized timestamps and SHA256SUMS manifest.
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

EVIDENCE_FILES = [
    "README.md",
    "README.zh-CN.md",
    "design.md",
    "AidFloor.html",
    "sources.json",
    "2025_6.xlsx",
    "2025_12.xlsx",
    "2026_1.xlsx",
    "2027_0.xlsx",
    "aidfloor_sources_verified.csv",
    "aidfloor_paired_hnrp.csv",
    "aidfloor_exclusions.csv",
    "aidfloor_sectors_4core.csv",
    "aidfloor_summary_checks.csv",
    "analyze_aidfloor.py",
    "build_aidfloor.py",
    "test_aidfloor.py",
    "rebuild_aidfloor.py",
]

FIXED_ZIP_DT = (2026, 12, 21, 0, 0, 0)


def run_step(script_name: str) -> None:
    cmd = [sys.executable, "-B", str(BASE_DIR / script_name)]
    print(f"==> Running {script_name} ...")
    res = subprocess.run(cmd, cwd=str(BASE_DIR), check=False)
    if res.returncode != 0:
        raise SystemExit(f"Step failed: {script_name} (exit {res.returncode})")


def build_evidence_zip() -> Path:
    zip_path = BASE_DIR / "AidFloor-evidence.zip"
    manifest_lines = []

    for rel in EVIDENCE_FILES:
        fpath = BASE_DIR / rel
        if not fpath.exists():
            raise FileNotFoundError(f"Missing required deliverable: {rel}")
        digest = hashlib.sha256(fpath.read_bytes()).hexdigest()
        manifest_lines.append(f"{digest}  {rel}")

    sha_text = "\n".join(manifest_lines) + "\n"
    (BASE_DIR / "SHA256SUMS").write_text(sha_text, encoding="utf-8")

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in EVIDENCE_FILES + ["SHA256SUMS"]:
            fpath = BASE_DIR / rel
            arcname = f"AidFloor/{rel}"
            zi = zipfile.ZipInfo(filename=arcname, date_time=FIXED_ZIP_DT)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = (0o755 if rel.endswith(".py") else 0o644) << 16
            zf.writestr(zi, fpath.read_bytes())

    print(f"==> Packaged AidFloor-evidence.zip ({zip_path.stat().st_size:,} bytes, {len(EVIDENCE_FILES) + 1} files)")
    return zip_path


def main() -> None:
    run_step("analyze_aidfloor.py")
    run_step("build_aidfloor.py")
    run_step("test_aidfloor.py")
    if "--skip-zip" not in sys.argv:
        build_evidence_zip()
    print("==> AidFloor offline rebuild & verification completed.")


if __name__ == "__main__":
    main()
