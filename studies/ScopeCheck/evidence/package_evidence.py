#!/usr/bin/env python3
"""
package_evidence.py
Builds a clean ScopeCheck-evidence.zip containing ONLY final verified deliverables
and legally redistributable CC BY 4.0 raw OCHA workbooks (excluding prior-stage
draft CSVs, private filesystem paths, and task-scheduling directories), then
executes an isolated unpack-and-rebuild verification before cleaning up.
"""

from __future__ import annotations

import hashlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

FINAL_REDISTRIBUTABLE_FILES = [
    # Final documentation & interactive report
    "README.md",
    "README.zh-CN.md",
    "ATTRIBUTION_AND_LICENSE.md",
    "SOURCE_DIRECTORY.md",
    "ScopeCheck.html",
    # Final audited CSVs & structured JSON
    "scopecheck_sudan_indicators.csv",
    "scopecheck_source_catalog.csv",
    "scopecheck_coverage_matrix.csv",
    "scopecheck_country_comparison.csv",
    "scopecheck_conflicts.csv",
    "scopecheck_data.json",
    # Reproducible pure-stdlib scripts
    "analyze_scopecheck.py",
    "build_scopecheck.py",
    "test_scopecheck.py",
    "package_evidence.py",
    # Verified CC BY 4.0 OCHA raw datasets & checksum index
    "sources.json",
    "2025_0.xlsx",
    "2025_6.xlsx",
    "2025_7.xlsx",
    "2025_12.xlsx",
    "2026_0.xlsx",
    "2026_1.xlsx",
    "2027_0.xlsx",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def build_manifest_and_zip() -> Path:
    forbidden_a = "/" + "Users" + "/"
    forbidden_b = ".gemini" + "-task"
    manifest_lines = []

    for rel in FINAL_REDISTRIBUTABLE_FILES:
        fpath = BASE_DIR / rel
        if not fpath.exists():
            raise FileNotFoundError(f"Missing required final file: {rel}")
        if fpath.suffix in {".md", ".html", ".csv", ".json", ".py"}:
            txt = fpath.read_text(encoding="utf-8")
            if forbidden_a in txt or forbidden_b in txt:
                raise ValueError(f"Private/harness path check failed in {rel}")
        manifest_lines.append(f"{sha256_file(fpath)}  {rel}")

    sha_path = BASE_DIR / "SHA256SUMS.txt"
    sha_path.write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")

    zip_path = BASE_DIR / "ScopeCheck-evidence.zip"
    all_members = FINAL_REDISTRIBUTABLE_FILES + ["SHA256SUMS.txt"]
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in all_members:
            fpath = BASE_DIR / rel
            zinfo = zipfile.ZipInfo(filename=rel, date_time=(2026, 12, 22, 0, 0, 0))
            zinfo.compress_type = zipfile.ZIP_DEFLATED
            zinfo.external_attr = 0o644 << 16
            zf.writestr(zinfo, fpath.read_bytes())

    return zip_path


def verify_unpack_and_rebuild(zip_path: Path) -> None:
    tmp_dir = BASE_DIR / "_verify_unpack_tmp"
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir)
    tmp_dir.mkdir()
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(tmp_dir)

        expected = {}
        for line in (tmp_dir / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            if line.strip():
                digest, fname = line.split("  ", 1)
                expected[fname] = digest
                actual = sha256_file(tmp_dir / fname)
                if actual != digest:
                    raise ValueError(f"Unpacked SHA-256 mismatch for {fname}")

        generated = [
            "ScopeCheck.html",
            "SOURCE_DIRECTORY.md",
            "scopecheck_sudan_indicators.csv",
            "scopecheck_source_catalog.csv",
            "scopecheck_coverage_matrix.csv",
            "scopecheck_country_comparison.csv",
            "scopecheck_conflicts.csv",
            "scopecheck_data.json",
        ]
        for g in generated:
            (tmp_dir / g).unlink()

        subprocess.run([sys.executable, "analyze_scopecheck.py"], cwd=tmp_dir, check=True)
        subprocess.run([sys.executable, "build_scopecheck.py"], cwd=tmp_dir, check=True)
        subprocess.run([sys.executable, "test_scopecheck.py"], cwd=tmp_dir, check=True)

        for g in generated:
            rebuilt_sha = sha256_file(tmp_dir / g)
            if rebuilt_sha != expected[g]:
                raise ValueError(f"Rebuild SHA mismatch for {g}: expected {expected[g]}, got {rebuilt_sha}")

        print("OK: Clean unpack + offline rebuild + bilingual/guardrail tests + SHA-256 match succeeded.")
    finally:
        if tmp_dir.exists():
            shutil.rmtree(tmp_dir)


def main() -> None:
    zip_path = build_manifest_and_zip()
    verify_unpack_and_rebuild(zip_path)
    print(f"OK: Packaged clean {zip_path.name} ({zip_path.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
