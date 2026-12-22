#!/usr/bin/env python3
"""
rebuild_foodcash.py — End-to-end offline reproducibility & privacy-scrubbed evidence packager.
Uses Python 3 standard library only:
1. Runs analyze_foodcash.py (verifies all 7 workbooks' SHA-256 & generates 5 CSV ledgers).
2. Runs build_foodcash.py (generates standalone bilingual offline FoodCash.html).
3. Runs test_foodcash.py (verifies math, missing-data rules, offline purity & zero private paths).
4. Packages deterministic FoodCash-evidence.zip with SHA256SUMS under FoodCash/.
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
    "FoodCash.html",
    "sources.json",
    "2025_0.xlsx",
    "2025_6.xlsx",
    "2025_7.xlsx",
    "2025_12.xlsx",
    "2026_0.xlsx",
    "2026_1.xlsx",
    "2027_0.xlsx",
    "foodcash_sources_verified.csv",
    "foodcash_country_bounds.csv",
    "foodcash_sudan_clusters.csv",
    "foodcash_exclusions_and_unmatched.csv",
    "foodcash_sensitivity_summary.csv",
    "analyze_foodcash.py",
    "build_foodcash.py",
    "test_foodcash.py",
    "rebuild_foodcash.py",
]

FIXED_ZIP_DT = (2026, 12, 22, 0, 0, 0)


def run_step(script: str) -> None:
    print(f"==> Running {script} ...")
    res = subprocess.run([sys.executable, "-B", str(BASE_DIR / script)], cwd=str(BASE_DIR), check=False)
    if res.returncode != 0:
        raise SystemExit(f"{script} failed with exit code {res.returncode}")


def package_zip() -> Path:
    zip_path = BASE_DIR / "FoodCash-evidence.zip"
    sha_lines = []
    for rel in EVIDENCE_FILES:
        fp = BASE_DIR / rel
        if not fp.is_file():
            raise FileNotFoundError(f"Missing deliverable: {rel}")
        sha_lines.append(f"{hashlib.sha256(fp.read_bytes()).hexdigest()}  {rel}")

    (BASE_DIR / "SHA256SUMS").write_text("\n".join(sha_lines) + "\n", encoding="utf-8")

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in EVIDENCE_FILES + ["SHA256SUMS"]:
            fp = BASE_DIR / rel
            zi = zipfile.ZipInfo(filename=f"FoodCash/{rel}", date_time=FIXED_ZIP_DT)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = (0o755 if rel.endswith(".py") else 0o644) << 16
            zf.writestr(zi, fp.read_bytes())

    print(f"==> Packaged FoodCash-evidence.zip ({zip_path.stat().st_size:,} bytes, {len(EVIDENCE_FILES) + 1} files)")
    return zip_path


def main() -> None:
    run_step("analyze_foodcash.py")
    run_step("build_foodcash.py")
    run_step("test_foodcash.py")
    if "--skip-zip" not in sys.argv:
        package_zip()
    print("==> FoodCash offline rebuild & verification completed.")


if __name__ == "__main__":
    main()
