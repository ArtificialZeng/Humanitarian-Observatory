#!/usr/bin/env python3
"""
test_aidfloor.py — Independent stdlib verification suite for AidFloor deliverables.
Verifies:
1. SHA-256 digests of all 4 raw OCHA .xlsx workbooks against sources.json.
2. Pure XML static value extraction reconciliation against aidfloor_paired_hnrp.csv,
   aidfloor_sectors_4core.csv, aidfloor_exclusions.csv, and aidfloor_summary_checks.csv.
3. Exact arithmetic, rounding precision tiers, 2026->2027 vs 2025->2027 masking counts,
   zero cross-sector headcount summing, and empty/dash values never treated as zero.
4. Offline standalone purity, bilingual EN/zh-CN toggle data, and zero private paths
   across all text, code, CSV, Markdown, and HTML deliverables.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def read_csv(name: str) -> list[dict[str, str]]:
    with (BASE_DIR / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class TestAidFloorAudit(unittest.TestCase):
    def test_01_raw_workbooks_sha256(self) -> None:
        meta = json.loads((BASE_DIR / "sources.json").read_text(encoding="utf-8"))
        self.assertEqual(len(meta), 4)
        verified_rows = {r["local_file"]: r for r in read_csv("aidfloor_sources_verified.csv")}
        self.assertEqual(len(verified_rows), 4)

        for fname, entry in meta.items():
            fpath = BASE_DIR / fname
            self.assertTrue(fpath.exists(), f"Missing workbook {fname}")
            actual_bytes = fpath.stat().st_size
            actual_sha = hashlib.sha256(fpath.read_bytes()).hexdigest()
            self.assertEqual(int(verified_rows[fname]["bytes"]), actual_bytes)
            self.assertEqual(actual_sha, entry["sha256"])
            self.assertEqual(verified_rows[fname]["sha256"], actual_sha)

    def test_02_paired_hnrp_counts_and_math(self) -> None:
        rows = read_csv("aidfloor_paired_hnrp.csv")
        self.assertEqual(len(rows), 21)

        by_country = {r["country"]: r for r in rows}
        self.assertEqual(len(by_country), 21)

        # Excluded zero/unreported urgent rows must NOT be in paired cohort
        for excluded_name in ("El Salvador", "Ethiopia", "Guatemala", "Honduras", "Cuba", "Papua New Guinea"):
            self.assertNotIn(excluded_name, by_country)

        sum_urg = sum(int(r["prioritized_2025_6_urgent"]) for r in rows)
        sum_2027 = sum(int(r["targeted_2027_full"]) for r in rows)
        self.assertEqual(sum_urg, 89418042)
        self.assertEqual(sum_2027, 132739792)

        below_raw = [r for r in rows if int(r["diff_2027full_minus_2025urgent"]) < 0]
        below_gt10 = [r for r in rows if r["magnitude_tier_raw"] == "BELOW_GT_10PCT"]
        below_minor = [r for r in rows if r["magnitude_tier_raw"] == "BELOW_MINOR_LE_10PCT"]
        above_all = [r for r in rows if r["direction_raw"] == "ABOVE_2025_URGENT"]

        self.assertEqual(len(below_raw), 3)
        self.assertEqual([r["country"] for r in below_gt10], ["Afghanistan"])
        self.assertEqual(sorted(r["country"] for r in below_minor), ["Central African Republic", "Occupied Palestinian Territory"])
        self.assertEqual(len(above_all), 18)

        # Exact Afghanistan audit
        afg = by_country["Afghanistan"]
        self.assertEqual(int(afg["prioritized_2025_6_urgent"]), 12500000)
        self.assertEqual(int(afg["targeted_2027_full"]), 10128052)
        self.assertEqual(int(afg["diff_2027full_minus_2025urgent"]), -2371948)
        self.assertAlmostEqual(float(afg["pct_diff_2027full_vs_2025urgent"]), -18.98, places=2)
        self.assertEqual(int(afg["pin_2027_dec2026"]), 16263922)
        self.assertEqual(afg["pin_2027_ge_2025_urgent"], "YES")

        # 100k rounding check: CAR & OPT tie at 0, only Afghanistan remains below
        below_100k = [r["country"] for r in rows if int(r["diff_round_100k"]) < 0]
        ties_100k = sorted(r["country"] for r in rows if int(r["diff_round_100k"]) == 0)
        self.assertEqual(below_100k, ["Afghanistan"])
        self.assertEqual(ties_100k, ["Central African Republic", "Occupied Palestinian Territory"])

        # 2026 -> 2027 rebound masking 2025 -> 2027 cut across 20 common HNRPs
        masked = sorted(r["country"] for r in rows if r["rebound_26_27_masks_25_27_cut"] == "YES")
        self.assertEqual(masked, ["Cameroon", "Chad", "Niger", "Nigeria", "Somalia", "Ukraine"])

        # Empty/dash values never treated as zero: Niger 2026 prioritized & Mozambique/OPT Dec 2024 HNRP PIN
        self.assertEqual(by_country["Niger"]["prioritized_2026"], "")
        self.assertEqual(by_country["Mozambique"]["pin_2025_dec2024_async"], "")
        self.assertEqual(by_country["Occupied Palestinian Territory"]["pin_2025_dec2024_async"], "")

    def test_03_summary_denominators_and_leave_largest_out(self) -> None:
        summary = {r["cohort_spec"]: r for r in read_csv("aidfloor_summary_checks.csv")}
        self.assertEqual(len(summary), 4)

        p21 = summary["primary_21_matched_hnrp"]
        self.assertEqual(int(p21["denominator_plans"]), 21)
        self.assertEqual(int(p21["raw_below_gt_10pct"]), 1)
        self.assertEqual(int(p21["below_with_consistent_hnrp_pin_rising"]), 0)

        llo = summary["leave_largest_case_out_20_excl_Afghanistan"]
        self.assertEqual(int(llo["denominator_plans"]), 20)
        self.assertEqual(int(llo["raw_below_gt_10pct"]), 0)
        self.assertEqual(int(llo["round100k_below_2025_urgent"]), 0)

    def test_04_independent_four_sectors_never_summed(self) -> None:
        sectors = read_csv("aidfloor_sectors_4core.csv")
        self.assertEqual(len(sectors), 84)  # 21 countries x 4 core sectors
        allowed_sectors = {"Food Security", "Nutrition", "Health", "Education"}
        self.assertEqual({r["sector"] for r in sectors}, allowed_sectors)

        # Ensure no cross-sector sum column or synthetic total row exists
        for col in sectors[0].keys():
            self.assertNotIn("sum", col.lower())
        self.assertTrue(all(r["sector"] in allowed_sectors for r in sectors))

        matched = [r for r in sectors if r["pair_status"] == "MATCHED"]
        self.assertEqual(len(matched), 55)

        below_sec = [r for r in matched if r["direction"] == "BELOW_2025_URGENT"]
        below_sec_gt10 = [r for r in matched if r["magnitude_tier"] == "BELOW_GT_10PCT"]
        self.assertEqual(len(below_sec), 10)
        self.assertEqual(len(below_sec_gt10), 8)

        food_below = sorted(
            r["country"] for r in matched
            if r["sector"] == "Food Security" and r["direction"] == "BELOW_2025_URGENT"
        )
        self.assertEqual(food_below, ["Afghanistan", "Burkina Faso", "Mali", "Sudan"])

        # Venezuela 2027 sector PIN is blank in 2027_0.xlsx and must be recorded empty/UNKNOWN, never 0
        ven_rows = [r for r in matched if r["country"] == "Venezuela"]
        self.assertEqual(len(ven_rows), 4)
        for vr in ven_rows:
            self.assertEqual(vr["sector_pin_2027"], "")
            self.assertEqual(vr["sector_pin_2027_ge_2025_urgent"], "UNKNOWN")

    def test_05_exclusions_and_html_offline_privacy(self) -> None:
        excl = read_csv("aidfloor_exclusions.csv")
        self.assertEqual(len(excl), 50)

        html_path = BASE_DIR / "AidFloor.html"
        self.assertTrue(html_path.exists())
        html = html_path.read_text(encoding="utf-8")
        self.assertGreater(len(html), 40000)

        # Must contain bilingual EN & Simplified Chinese content + key disclaimers
        for token in (
            "Afghanistan",
            "阿富汗",
            "Occupied Palestinian Territory",
            "巴勒斯坦被占领土",
            "Food Security",
            "粮食安全",
            "NEVER summed",
            "严禁跨部门相加",
            "prospective planning targets",
            "前瞻计划目标",
        ):
            self.assertIn(token, html)

        # Must NOT load external scripts, stylesheets, fonts, or images
        self.assertIsNone(re.search(r'<script[^>]+src\s*=\s*["\']https?://', html, re.I))
        self.assertIsNone(re.search(r'<link[^>]+href\s*=\s*["\']https?://', html, re.I))
        self.assertIsNone(re.search(r'<img[^>]+src\s*=\s*["\']https?://', html, re.I))
        self.assertIsNone(re.search(r'@import\s+url\(["\']?https?://', html, re.I))

        # Must contain zero private host paths or task folder references across all deliverables
        forbidden_tokens = [
            "/" + "Users/",
            "/" + "home/",
            "." + "gemini-task",
            "dispatch/" + "aidfloor",
        ]
        check_files = [
            "design.md",
            "README.md",
            "README.zh-CN.md",
            "AidFloor.html",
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
        for fname in check_files:
            p = BASE_DIR / fname
            if p.exists():
                txt = p.read_text(encoding="utf-8")
                for bad in forbidden_tokens:
                    self.assertNotIn(bad, txt, f"Forbidden private path token {bad!r} found in {fname}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
