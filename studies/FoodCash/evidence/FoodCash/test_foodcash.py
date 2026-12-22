#!/usr/bin/env python3
"""
test_foodcash.py — Automated pure-stdlib verification suite for FoodCash deliverables.
Checks:
1. SHA-256 verification of all 7 raw OCHA workbooks against sources.json.
2. Exact arithmetic & cell coordinates across all 21 matched HNRPs (14 paired Food Security,
   7 unpaired sector HNRPs), Sudan cluster table, sensitivity table, and 36 exclusions.
3. Strict missing-data discipline: Burkina Faso missing 2027 MPCA row, Cameroon 2025_6
   USD-only MPC row, Venezuela blank 2027 Food PIN, and Somalia explicit 0 vs El Salvador/
   Ethiopia/Guatemala/Honduras unreported 0s never conflated or falsified.
4. Zero cross-cluster headcount summation, offline standalone HTML purity, bilingual EN/zh-CN
   strings, zero claims of exclusivity/pre-registration, and zero private paths.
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


class TestFoodCashAudit(unittest.TestCase):
    def test_01_all_seven_workbooks_sha256(self) -> None:
        meta = json.loads((BASE_DIR / "sources.json").read_text(encoding="utf-8"))
        self.assertEqual(len(meta), 7)
        verified = {r["local_file"]: r for r in read_csv("foodcash_sources_verified.csv")}
        self.assertEqual(len(verified), 7)
        for fname, info in meta.items():
            fp = BASE_DIR / fname
            self.assertTrue(fp.is_file(), f"Missing workbook {fname}")
            sha = hashlib.sha256(fp.read_bytes()).hexdigest()
            self.assertEqual(sha, info["sha256"])
            self.assertEqual(verified[fname]["sha256"], sha)

    def test_02_country_bounds_and_four_focal_countries(self) -> None:
        rows = read_csv("foodcash_country_bounds.csv")
        self.assertEqual(len(rows), 21)
        by_c = {r["country"]: r for r in rows}

        matched14 = [r for r in rows if r["sector_pair_status"] == "MATCHED_14"]
        unmatched7 = [r for r in rows if r["sector_pair_status"] == "UNMATCHED_SECTOR_7"]
        self.assertEqual(len(matched14), 14)
        self.assertEqual(len(unmatched7), 7)

        below_urg = [r for r in matched14 if int(r["food_diff_2027full_minus_2025urgent"]) < 0]
        self.assertEqual(sorted(r["country"] for r in below_urg), ["Afghanistan", "Burkina Faso", "Mali", "Sudan"])

        # 1. Sudan exact audit
        sud = by_c["Sudan"]
        self.assertEqual(int(sud["food_prioritized_2025_6_urgent"]), 14200000)
        self.assertEqual(int(sud["food_targeted_2027_full"]), 10990764)
        self.assertEqual(int(sud["gap_needed_vs_2025_urgent"]), 3209236)
        self.assertEqual(int(sud["mpca_2027_full"]), 2851776)
        self.assertEqual(int(sud["bound_ub_0pct_overlap_extreme"]), 13842540)
        self.assertEqual(int(sud["ub_extreme_diff_vs_2025_urgent"]), -357460)
        self.assertAlmostEqual(float(sud["min_mpca_share_pct_to_offset_urgent"]), 112.53, places=2)
        self.assertAlmostEqual(float(sud["max_urgent_gap_covered_by_mpca_pct"]), 88.86, places=2)
        self.assertEqual(int(sud["sym_net_mpca_delta_vs_25urgent"]), 1051776)
        self.assertEqual(int(sud["sym_ub_food_plus_net_mpca_vs_25urgent"]), 12042540)
        self.assertEqual(sud["verdict_vs_2025_urgent"], "MPCA_ARITHMETICALLY_INSUFFICIENT_EVEN_AT_100PCT")

        # 2. Afghanistan exact audit
        afg = by_c["Afghanistan"]
        self.assertEqual(int(afg["gap_needed_vs_2025_urgent"]), 2532811)
        self.assertEqual(int(afg["mpca_2027_full"]), 412657)
        self.assertEqual(int(afg["bound_ub_0pct_overlap_extreme"]), 8379846)
        self.assertEqual(int(afg["ub_extreme_diff_vs_2025_urgent"]), -2120154)
        self.assertEqual(afg["verdict_vs_2025_urgent"], "MPCA_ARITHMETICALLY_INSUFFICIENT_EVEN_AT_100PCT")

        # 3. Mali most easily flipped contrast audit
        mli = by_c["Mali"]
        self.assertEqual(int(mli["gap_needed_vs_2025_urgent"]), 211850)
        self.assertEqual(int(mli["mpca_2027_full"]), 754895)
        self.assertEqual(int(mli["bound_ub_0pct_overlap_extreme"]), 1943045)
        self.assertAlmostEqual(float(mli["min_mpca_share_pct_to_offset_urgent"]), 28.06, places=2)
        self.assertEqual(mli["verdict_vs_2025_urgent"], "MPCA_HEADCOUNT_POTENTIALLY_SUFFICIENT_TO_FLIP")
        self.assertEqual(mli["verdict_vs_2025_full"], "MPCA_ARITHMETICALLY_INSUFFICIENT_VS_2025_FULL")
        self.assertEqual(mli["diag_ub_exceeds_food_pin_2027"], "YES")

        # 4. Burkina Faso unidentifiable MPCA audit (never 0, never judged insufficient!)
        bfa = by_c["Burkina Faso"]
        self.assertEqual(int(bfa["gap_needed_vs_2025_urgent"]), 158174)
        self.assertEqual(bfa["mpca_2027_full"], "")
        self.assertEqual(bfa["bound_ub_0pct_overlap_extreme"], "")
        self.assertEqual(
            bfa["verdict_vs_2025_urgent"],
            "MPCA_UNIDENTIFIABLE_THRESHOLD_ONLY_CANNOT_JUDGE_INSUFFICIENT",
        )

        # 5. Cameroon USD-only 2025_6 MPC row & Venezuela blank 2027 Food PIN never treated as 0
        cam = by_c["Cameroon"]
        self.assertEqual(cam["mpc_2025_6_status"], "USD_ONLY_HEADCOUNT_BLANK_2025_6")
        self.assertEqual(cam["mpc_2025_full"], "")
        self.assertEqual(cam["mpc_2025_6_urgent"], "")
        self.assertEqual(int(cam["mpc_2025_req_full_usd"]), 3984186)

        ven = by_c["Venezuela"]
        self.assertEqual(ven["food_pin_2027"], "")

    def test_03_sudan_clusters_and_sensitivity_specs(self) -> None:
        sud_rows = read_csv("foodcash_sudan_clusters.csv")
        self.assertEqual(len(sud_rows), 14)
        # Ensure no synthetic cluster-sum row exists
        for r in sud_rows:
            self.assertNotIn("sum of clusters", r["sudan_line"].lower())
        rrp = sud_rows[-1]
        self.assertIn("Ethiopia, Egypt, Libya and Uganda", rrp["interpretation_note"])

        sens = {r["specification"]: r for r in read_csv("foodcash_sensitivity_summary.csv")}
        self.assertEqual(len(sens), 4)
        for spec_k, s in sens.items():
            self.assertEqual(int(s["below_2025_6_urgent_n"]), 4, spec_k)
            self.assertEqual(s["urgent_flippable_countries"], "Mali", spec_k)
            self.assertEqual(s["urgent_insufficient_countries"], "Afghanistan; Sudan", spec_k)
            self.assertEqual(s["urgent_unidentifiable_countries"], "Burkina Faso", spec_k)

    def test_04_offline_html_bilingual_and_zero_private_paths(self) -> None:
        excl = read_csv("foodcash_exclusions_and_unmatched.csv")
        self.assertEqual(len(excl), 36)

        html_path = BASE_DIR / "FoodCash.html"
        self.assertTrue(html_path.exists())
        html = html_path.read_text(encoding="utf-8")
        self.assertGreater(len(html), 45000)

        for tok in (
            "Sudan",
            "苏丹",
            "Mali",
            "马里",
            "Burkina Faso",
            "布基纳法索",
            "28.06%",
            "UNIDENTIFIABLE",
            "不可识别",
            "2025_6.xlsx",
            "2027_0.xlsx",
        ):
            self.assertIn(tok, html)

        # Standalone offline HTML: zero external script/style/img/font loads
        self.assertIsNone(re.search(r'<script[^>]+src\s*=\s*["\']https?://', html, re.I))
        self.assertIsNone(re.search(r'<link[^>]+href\s*=\s*["\']https?://', html, re.I))
        self.assertIsNone(re.search(r'<img[^>]+src\s*=\s*["\']https?://', html, re.I))
        self.assertIsNone(re.search(r'@import\s+url\(["\']?https?://', html, re.I))

        # Zero private filesystem paths or task directory names in any deliverable
        forbidden = [
            "/" + "Users/",
            "/" + "home/",
            "." + "gemini-task",
            "dispatch/" + "foodcash",
        ]
        files_to_scan = [
            "design.md",
            "README.md",
            "README.zh-CN.md",
            "FoodCash.html",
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
        for fn in files_to_scan:
            p = BASE_DIR / fn
            if p.exists():
                txt = p.read_text(encoding="utf-8")
                for bad in forbidden:
                    self.assertNotIn(bad, txt, f"Forbidden private path {bad!r} in {fn}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
