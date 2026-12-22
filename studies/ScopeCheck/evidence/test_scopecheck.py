#!/usr/bin/env python3
"""
test_scopecheck.py
Automated verification suite for ScopeRevision (ScopeCheck final edition).
Checks SHA-256 workbook integrity, 13-attribute Sudan indicator completeness,
editorial guardrail compliance (zero banned draft claims/subtractions),
bilingual EN/ZH parity, offline HTML isolation, and clean evidence zip hygiene.
"""

from __future__ import annotations

import csv
import json
import re
import unittest
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


class ScopeRevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.data = json.loads((BASE_DIR / "scopecheck_data.json").read_text(encoding="utf-8"))
        cls.html = (BASE_DIR / "ScopeCheck.html").read_text(encoding="utf-8")

    def test_01_workbooks_sha256_verified(self) -> None:
        audits = self.data["extracted"]["checksum_audit"]
        self.assertEqual(len(audits), 7)
        for item in audits:
            self.assertTrue(item["verified"])

    def test_02_sudan_indicators_have_all_13_required_attributes(self) -> None:
        with (BASE_DIR / "scopecheck_sudan_indicators.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 6)
        required_cols = [
            "indicator_id",
            "figure_label_en",
            "figure_label_zh",
            "agency",
            "exact_title",
            "direct_url",
            "section_or_cell",
            "publication_date",
            "observation_start",
            "observation_end",
            "geographic_scope",
            "statistical_unit",
            "numerator_definition_en",
            "numerator_definition_zh",
            "denominator_definition_en",
            "denominator_definition_zh",
            "assistance_types_en",
            "assistance_types_zh",
            "includes_seeds_agri",
            "includes_seeds_agri_zh",
            "deduplication_method_en",
            "deduplication_method_zh",
            "continuity_verbatim_en",
            "continuity_explanation_zh",
            "allowed_use_en",
            "allowed_use_zh",
        ]
        for r in rows:
            for col in required_cols:
                self.assertTrue(r.get(col, "").strip(), f"Empty {col} in {r.get('indicator_id')}")
            self.assertTrue(r["direct_url"].startswith("https://"))

    def test_03_bilingual_parity_across_json_and_ui(self) -> None:
        self.assertTrue(self.data["headline_en"].strip())
        self.assertTrue(self.data["headline_zh"].strip())
        for q in self.data["unanswered_questions"]:
            self.assertTrue(q["title_en"].strip() and q["title_zh"].strip())
            self.assertTrue(q["detail_en"].strip() and q["detail_zh"].strip())
        for c in self.data["country_comparison"]:
            self.assertTrue(c["core_finding_en"].strip() and c["core_finding_zh"].strip())
            self.assertTrue(c["strongest_counterexample_en"].strip() and c["strongest_counterexample_zh"].strip())
            self.assertTrue(c["guardrails_en"].strip() and c["guardrails_zh"].strip())
        for m in self.data["coverage_matrix"]:
            self.assertTrue(m["dimension_en"].strip() and m["dimension_zh"].strip())
            self.assertTrue(m["baseline_2025_en"].strip() and m["baseline_2025_zh"].strip())
            self.assertTrue(m["comparison_2026_2027_en"].strip() and m["comparison_2026_2027_zh"].strip())
        for s in self.data["source_catalog"]:
            self.assertTrue(s["paraphrase_en"].strip() and s["paraphrase_zh"].strip())

    def test_04_strict_editorial_guardrails_and_deleted_draft_claims(self) -> None:
        checked_files = [
            "ScopeCheck.html",
            "README.md",
            "README.zh-CN.md",
            "SOURCE_DIRECTORY.md",
            "ATTRIBUTION_AND_LICENSE.md",
            "scopecheck_sudan_indicators.csv",
            "scopecheck_source_catalog.csv",
            "scopecheck_coverage_matrix.csv",
            "scopecheck_country_comparison.csv",
            "scopecheck_conflicts.csv",
            "scopecheck_data.json",
            "analyze_scopecheck.py",
            "build_scopecheck.py",
        ]
        # Build forbidden tokens dynamically so this test file itself stays clean
        forbidden_tokens = [
            "5.63" + "M",
            "5,631" + ",294",
            "563" + "万",
            "563 " + "万",
            "11.23" + "M",
            "11,23" + "2,811",
            "10.98" + "M",
            "1,098" + "万",
            "1,098 " + "万",
            "相差 5 " + "倍",
            "相差5" + "倍",
            "5x " + "gap",
            "腰" + "斩",
            "暴" + "跌",
            "笔" + "误",
            "自相" + "矛盾",
            "457 " + "Admin",
            "457" + "个二级",
            "735.7" + "M",
            "1,555,571" + ",000",
            "/" + "Users" + "/",
            ".gemini" + "-task",
        ]
        for fname in checked_files:
            txt = (BASE_DIR / fname).read_text(encoding="utf-8")
            for tok in forbidden_tokens:
                self.assertNotIn(tok, txt, f"Forbidden draft token {tok!r} found in {fname}")

    def test_05_offline_html_and_clean_zip(self) -> None:
        self.assertIn('<meta name="viewport" content="width=device-width, initial-scale=1">', self.html)
        self.assertIn("lang-toggle", self.html)
        ext = re.findall(r'<(?:script|link|img|iframe)\b[^>]*\b(?:src|href)=["\']https?://', self.html, re.I)
        self.assertEqual(ext, [], f"External runtime assets found: {ext}")

        zpath = BASE_DIR / "ScopeCheck-evidence.zip"
        if zpath.exists():
            with zipfile.ZipFile(zpath, "r") as z:
                names = set(z.namelist())
                self.assertIn("ScopeCheck.html", names)
                self.assertIn("scopecheck_sudan_indicators.csv", names)
                self.assertIn("SHA256SUMS.txt", names)
                # Ensure old H09/prior draft files are excluded from clean zip
                self.assertNotIn("foodcash_country_bounds.csv", names)
                self.assertNotIn("foodcash_sudan_clusters.csv", names)
                for n in names:
                    self.assertFalse(n.startswith("/") or ".." in n)
                    self.assertNotIn(".gemini" + "-task", n)
                    self.assertNotIn("Users" + "/", n)


if __name__ == "__main__":
    unittest.main(verbosity=2)
