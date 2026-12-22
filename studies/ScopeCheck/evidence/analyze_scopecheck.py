#!/usr/bin/env python3
"""
analyze_scopecheck.py
Pure Python 3 standard-library audit & data pipeline for ScopeRevision (ScopeCheck).

Centers on the primary Sudan investigation:
  "If Sudan's 2025 full-year Food Security and Livelihoods (FSL) cumulative reach
   rate exceeds 100% (17.6M / 107%), can that prove people in severe need receive
   food every month?"
and delivers the revised two-country (Sudan & Afghanistan) 2025-2027 scope audit
adhering strictly to all editorial guardrails:
  - 100% of external citations verified from full official pages/reports (zero
    search-snippet-only claims).
  - Indicator-definition comparison only (no subtracting 17.6M - 3.5M, no IPC - PIN
    subtraction, no PIN - Target "excluded individuals" subtraction, no full-year
    vs partial-year reach decline claims, no "official error" labels, and no
    equating portal 'Unpublished' status or unobtained files with global non-publication).
"""

from __future__ import annotations

import csv
import hashlib
import json
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Tuple

BASE_DIR = Path(__file__).resolve().parent
NS = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_xlsx(path: Path) -> Tuple[Dict[str, Dict[int, Dict[str, str]]], List[Tuple[str, str, str]]]:
    """Read cached cell values and XML comments without evaluating Excel formulas or macros."""
    sheets: Dict[str, Dict[int, Dict[str, str]]] = {}
    comments_out: List[Tuple[str, str, str]] = []

    with zipfile.ZipFile(path, "r") as z:
        for name in sorted(z.namelist()):
            if "comment" in name.lower() and name.endswith(".xml"):
                croot = ET.fromstring(z.read(name))
                for cm in croot.findall(".//a:comment", NS):
                    ref = cm.attrib.get("ref", "")
                    txt = "".join(t.text or "" for t in cm.findall(".//a:t", NS)).strip()
                    comments_out.append((name, ref, txt))

        shared: List[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            sroot = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in sroot.findall("a:si", NS):
                shared.append("".join(t.text or "" for t in si.findall(".//a:t", NS)))

        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
        rel_map = {r.attrib["Id"]: r.attrib["Target"] for r in rels}

        for s in wb.findall(".//a:sheet", NS):
            sname = s.attrib["name"]
            rid = s.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
            target = rel_map[rid]
            if not target.startswith("xl/"):
                target = "xl/" + target.lstrip("/")
            root = ET.fromstring(z.read(target))
            row_map: Dict[int, Dict[str, str]] = {}
            for row in root.findall(".//a:sheetData/a:row", NS):
                rnum = int(row.attrib.get("r", "0"))
                cells: Dict[str, str] = {}
                for c in row.findall("a:c", NS):
                    ref = c.attrib.get("r", "")
                    col = "".join(ch for ch in ref if ch.isalpha())
                    ctype = c.attrib.get("t", "")
                    v = c.find("a:v", NS)
                    is_elem = c.find("a:is", NS)
                    val = ""
                    if ctype == "s" and v is not None and v.text is not None:
                        val = shared[int(v.text)]
                    elif ctype == "inlineStr" and is_elem is not None:
                        val = "".join(t.text or "" for t in is_elem.findall(".//a:t", NS))
                    elif v is not None and v.text is not None:
                        val = v.text
                    if val != "":
                        cells[col] = val
                if cells:
                    row_map[rnum] = cells
            sheets[sname] = row_map

    return sheets, comments_out


def as_int(val: str) -> int:
    return int(round(float(val)))


def verify_and_extract_workbooks() -> Dict[str, Any]:
    sources_meta = json.loads((BASE_DIR / "sources.json").read_text(encoding="utf-8"))
    checksum_audit = []
    parsed: Dict[str, Dict[str, Dict[int, Dict[str, str]]]] = {}
    comments: Dict[str, List[Tuple[str, str, str]]] = {}

    for fname, meta in sorted(sources_meta.items()):
        fpath = BASE_DIR / fname
        actual_sha = sha256_file(fpath)
        expected_sha = meta["sha256"]
        if actual_sha != expected_sha:
            raise ValueError(f"SHA-256 mismatch for {fname}: expected {expected_sha}, got {actual_sha}")
        checksum_audit.append({
            "local_file": fname,
            "official_label": meta["label"],
            "owner": meta["owner"],
            "last_modified": meta["last"],
            "license": meta["license"],
            "url": meta["url"],
            "sha256": actual_sha,
            "verified": True,
        })
        sh, cm = parse_xlsx(fpath)
        parsed[fname] = sh
        comments[fname] = cm

    s25_0 = parsed["2025_0.xlsx"]["2025 December data"]
    s25_6 = parsed["2025_6.xlsx"]["Hyper-prioritized by country"]
    s25_6_rrp = parsed["2025_6.xlsx"]["Refugee & migrant plans"]
    s25_7_hp = parsed["2025_7.xlsx"]["2025 June Hyper-prioritized"]
    s26_0 = parsed["2026_0.xlsx"]["Export data"]
    s26_1_p26 = parsed["2026_1.xlsx"]["2026 plans"]
    s26_1_p25 = parsed["2026_1.xlsx"]["2025 plans"]
    s27_p = parsed["2027_0.xlsx"]["2027 plans"]
    s27_c = parsed["2027_0.xlsx"]["2027 plans - sector or cluster "]

    sdn = {
        "plan_2025_pin": as_int(s25_0[21]["C"]),
        "plan_2025_targeted": as_int(s25_6[175]["C"]),
        "plan_2025_urgent": as_int(s25_6[175]["D"]),
        "plan_2025_req_usd": as_int(s25_6[175]["F"]),
        "plan_2025_urgent_req_usd_25_6": as_int(s25_6[175]["G"]),
        "plan_2025_est_reach_25_0": as_int(s25_0[21]["E"]),
        "plan_2025_funding_25_0": as_int(s25_0[21]["H"]),
        "food_2025_targeted": as_int(s25_6[179]["C"]),
        "food_2025_urgent": as_int(s25_6[179]["D"]),
        "food_2025_req_usd": as_int(s25_6[179]["F"]),
        "food_2025_urgent_req_usd": as_int(s25_6[179]["G"]),
        "mpc_2025_targeted": as_int(s25_6[182]["C"]),
        "mpc_2025_urgent": as_int(s25_6[182]["D"]),
        "mpc_2025_req_usd": as_int(s25_6[182]["F"]),
        "mpc_2025_urgent_req_usd": as_int(s25_6[182]["G"]),
        "refugee_incountry_2025_targeted": as_int(s25_6[185]["C"]),
        "refugee_incountry_2025_urgent": as_int(s25_6[185]["D"]),
        "rrp_2025_4country_targeted_25_0": as_int(s25_0[38]["D"]),
        "rrp_2025_7country_targeted_25_6": as_int(s25_6_rrp[7]["D"]),
        "rrp_2025_7country_urgent_25_6": as_int(s25_6_rrp[7]["F"]),
        "rrp_2025_col_d_26_1": as_int(s26_1_p25[43]["D"]),
        "rrp_2025_col_e_26_1": as_int(s26_1_p25[43]["E"]),
        "plan_2026_pin_jun26": as_int(s26_0[19]["D"]),
        "plan_2026_targeted_jun26": as_int(s26_0[19]["E"]),
        "plan_2026_prioritized_dec25": as_int(s26_1_p26[17]["E"]),
        "plan_2026_req_jun26": as_int(s26_0[19]["F"]),
        "plan_2027_pin": as_int(s27_p[21]["C"]),
        "plan_2027_targeted": as_int(s27_p[21]["D"]),
        "plan_2027_prioritized": as_int(s27_p[21]["E"]),
        "plan_2027_req_usd": as_int(s27_p[21]["F"]),
        "plan_2027_prio_req_usd": as_int(s27_p[21]["G"]),
        "food_2027_pin": as_int(s27_c[123]["C"]),
        "food_2027_targeted": as_int(s27_c[123]["D"]),
        "food_2027_prioritized": as_int(s27_c[123]["E"]),
        "food_2027_req_usd": as_int(s27_c[123]["F"]),
        "food_2027_prio_req_usd": as_int(s27_c[123]["G"]),
        "mpca_2027_targeted": as_int(s27_c[125]["D"]),
        "mpca_2027_prioritized": as_int(s27_c[125]["E"]),
        "mpca_2027_req_usd": as_int(s27_c[125]["F"]),
        "refugee_incountry_2027_targeted": as_int(s27_c[130]["D"]),
        "rrp_2027_targeted": as_int(s27_p[28]["D"]),
    }
    sdn["food_plus_100pct_mpca_2027"] = sdn["food_2027_targeted"] + sdn["mpca_2027_targeted"]
    sdn["in_table_diff_food_only_vs_2025_urgent"] = sdn["food_2027_targeted"] - sdn["food_2025_urgent"]
    sdn["in_table_diff_food_plus_mpca_vs_2025_urgent"] = sdn["food_plus_100pct_mpca_2027"] - sdn["food_2025_urgent"]

    afg = {
        "plan_2025_pin": as_int(s25_0[2]["C"]),
        "plan_2025_targeted": as_int(s25_6[2]["C"]),
        "plan_2025_urgent": as_int(s25_6[2]["D"]),
        "plan_2025_req_usd": as_int(s25_6[2]["F"]),
        "plan_2025_urgent_req_usd_25_6": as_int(s25_6[2]["G"]),
        "plan_2025_urgent_req_usd_25_7": as_int(s25_7_hp[2]["G"]),
        "plan_2025_est_reach_25_0": as_int(s25_0[2]["E"]),
        "food_2025_targeted": as_int(s25_6[4]["C"]),
        "food_2025_urgent": as_int(s25_6[4]["D"]),
        "food_2025_req_usd": as_int(s25_6[4]["F"]),
        "food_2025_urgent_req_usd": as_int(s25_6[4]["G"]),
        "plan_2026_pin_jun26": as_int(s26_0[4]["D"]),
        "plan_2026_targeted_jun26": as_int(s26_0[4]["E"]),
        "plan_2026_targeted_dec25": as_int(s26_1_p26[2]["D"]),
        "plan_2026_prioritized_dec25": as_int(s26_1_p26[2]["E"]),
        "plan_2027_pin": as_int(s27_p[2]["C"]),
        "plan_2027_targeted": as_int(s27_p[2]["D"]),
        "plan_2027_prioritized": as_int(s27_p[2]["E"]),
        "plan_2027_req_usd": as_int(s27_p[2]["F"]),
        "food_2027_pin": as_int(s27_c[3]["C"]),
        "food_2027_targeted": as_int(s27_c[3]["D"]),
        "food_2027_prioritized": as_int(s27_c[3]["E"]),
        "food_2027_req_usd": as_int(s27_c[3]["F"]),
        "mpca_2027_targeted": as_int(s27_c[5]["D"]),
        "mpca_2027_req_usd": as_int(s27_c[5]["F"]),
        "nutrition_2027_req_usd": as_int(s27_c[6]["F"]),
    }
    afg["food_plus_100pct_mpca_2027"] = afg["food_2027_targeted"] + afg["mpca_2027_targeted"]
    afg["in_table_diff_food_only_vs_2025_urgent"] = afg["food_2027_targeted"] - afg["food_2025_urgent"]
    afg["in_table_diff_food_plus_mpca_vs_2025_urgent"] = afg["food_plus_100pct_mpca_2027"] - afg["food_2025_urgent"]

    cm_25_0 = {ref: txt for _, ref, txt in comments["2025_0.xlsx"]}

    return {
        "checksum_audit": checksum_audit,
        "sudan": sdn,
        "afghanistan": afg,
        "comments_2025_0": {
            "E2": cm_25_0.get("E2", ""),
            "E21": cm_25_0.get("E21", ""),
            "C38": cm_25_0.get("C38", ""),
        },
    }


def build_sudan_indicators() -> List[Dict[str, str]]:
    """
    Every Sudan food/reach figure audited across all 13 mandatory primary-source attributes:
    agency, exact_title, direct_url, section_or_cell, publication_date, observation_start,
    observation_end, geographic_scope, statistical_unit, numerator_definition,
    denominator_definition, assistance_types, includes_seeds_agri, deduplication_method,
    continuity_verbatim_en, continuity_explanation_zh, allowed_use_en, allowed_use_zh.
    """
    return [
        {
            "indicator_id": "SDN-IND-01",
            "figure_label_en": "17.6 million reached / 107% of cluster target (2025 FSL cumulative reach)",
            "figure_label_zh": "累计触达 1,760 万人 / 达集群目标 107%（2025 年苏丹 FSL 全年累计触达）",
            "agency": "UN OCHA (Humanitarian Action) & Sudan Food Security and Livelihoods (FSL) Cluster",
            "exact_title": "Population | Sudan Humanitarian Response Plan 2025; Food Security and Livelihoods | Sudan HRP 2025; Glossary | Humanitarian Action",
            "direct_url": "https://humanitarianaction.info/plan/1220/population",
            "secondary_urls": "https://humanitarianaction.info/plan/1220/ge/7779 ; https://humanitarianaction.info/glossary ; https://fscluster.org/sudan",
            "section_or_cell": "Table 'Population data by cluster' -> Row 'Food Security and Livelihoods' (12-Dec-2026); ge/7779 KPI header (06-Nov-2026); Glossary 'People Reached'; fscluster.org/sudan 'Reach Calculation Methodology'",
            "publication_date": "2024-12-31 (plan launch); cluster reach table updated 2026-11-06 & 2026-12-12",
            "observation_start": "2025-01-01",
            "observation_end": "2025-12-31",
            "geographic_scope": "Sudan nationwide across all 18 states (excludes hosted refugees, tracked under Refugee Response)",
            "statistical_unit": "Individuals (cumulative annual cluster-level count)",
            "numerator_definition_en": "17.6 million cumulative People Reached reported by 98 FSL Cluster partners across Activities CA1-CA13 (in-kind & cash/voucher food at 100%, 70%, 50% rations, community-kitchen hot meals, Food for Assets, plus emergency agriculture, livestock, fisheries, veterinary, and livelihood support).",
            "numerator_definition_zh": "FSL 集群伙伴在 2025 全年跨 CA1-CA13 活动上报的 1,760 万累计触达人数（合并了 100%/70%/50% 实物与现金券口粮、社区厨房热餐、以工代赈，以及应急种子、畜牧、渔业、兽医和生计支持）。",
            "denominator_definition_en": "16.5 million (exact 16,459,354 in 2025_6.xlsx!'Hyper-prioritized by country'!C179) full-year 2025 FSL People Targeted, out of 25.1 million FSL People in Need (17.6M / 16.5M = 107% rounded).",
            "denominator_definition_zh": "2025 年苏丹 FSL 全年计划目标人数 1,650 万（2025_6.xlsx!C179 精确值为 16,459,354，源自 2,510 万部门需求人口 PIN；1,760 万 / 1,650 万 = 107%）。",
            "assistance_types_en": "Combined emergency food distributions (in-kind, CVA, hot meals, FFA) AND seasonal emergency agricultural/livestock inputs & veterinary services.",
            "assistance_types_zh": "应急食物发放（实物口粮、现金/代金券、热餐、以工代赈）与季节性应急农业/畜牧生产资料及兽医服务的合并口径。",
            "includes_seeds_agri": "YES — Explicitly includes emergency agriculture, seeds, livestock, fisheries, and veterinary support (CA9-CA13).",
            "includes_seeds_agri_zh": "包含——明确纳入应急种子、农具、畜牧、渔业与兽医服务（CA9-CA13）。",
            "deduplication_method_en": "Reported via monthly partner 5W (ActivityInfo). Per fscluster.org/sudan verbatim methodology: 'Food Assistance: Max number of people Reached per organization per locality. Agriculture and Livelihoods: Sum of people reached per locality.' Does not track unique individuals longitudinally across months, organizations, or displacement localities.",
            "deduplication_method_zh": "基于伙伴月度 5W（ActivityInfo）汇总。据 fscluster.org/sudan 原文公式：“食物援助取每个机构在每个地方（locality）触达人数的最大值；农业与生计取各地方触达人数之和。”不作跨机构、跨迁徙地或跨月同一自然人连续追踪。",
            "continuity_verbatim_en": "OCHA Glossary ('People Reached'): 'Based on the 2016 IASC guidance on Humanitarian Population Figures, “People Reached” include those who have received some form of assistance. Without any additional information, this figure says little about how long and how well this assistance covers the needs of the affected population.'",
            "continuity_explanation_zh": "OCHA 官方术语表原文界定：“‘触达人数’包含收到某种形式援助的人。在没有额外信息的情况下，该数字几乎不能说明援助持续了多久、以及在多大程度上满足了受影响人群的需求。”某机构在某地全年仅发放 1 个月半量口粮或 1 次种子，其峰值或地方加总即全额计入年度累计触达。",
            "allowed_use_en": "Valid measure of cumulative annual cluster reach relative to the 2025 annual plan target; CANNOT prove monthly food receipt and MUST NOT be subtracted against monthly reach figures.",
            "allowed_use_zh": "可用于衡量全年至少获得过一次粮农集群干预的累计规模与年度计划目标之比；不能证明受援者每月领到食物，亦不可与月度指标相减计算所谓“缺口”或“虚报”。",
        },
        {
            "indicator_id": "SDN-IND-02",
            "figure_label_en": "3.5 million out of 10 million receiving regular monthly food assistance (GHO 2026 report)",
            "figure_label_zh": "1,000 万极重度粮食不安全人口中 350 万人获得经常性月度食物援助（GHO 2026 报告）",
            "agency": "UN OCHA (Humanitarian Action — Global Humanitarian Overview 2026)",
            "exact_title": "Sudan | Global Humanitarian Overview 2026; Under fire and under pressure: what happens when humanitarian action is hindered | GHO 2026",
            "direct_url": "https://humanitarianaction.info/plan/1514/article/sudan-4",
            "secondary_urls": "https://humanitarianaction.info/document/global-humanitarian-overview-2026/article/under-fire-and-under-pressure-what-happens-when-humanitarian-action-hindered ; https://fscluster.org/sudan",
            "section_or_cell": "sudan-4 Section '2025 in review -> Consequences of funding cuts -> Food Security'; under-fire-and-under-pressure Section 'Cuts in food assistance and emergency agriculture are jeopardizing lives' & Reference 4",
            "publication_date": "2025-12-08",
            "observation_start": "2025-01-01 (per Reference 4: 'Unless otherwise specified, data presented in this article covers the period January – November 2025')",
            "observation_end": "2025-11-30 (late-2025 current status reported at GHO 2026 launch on 8 Dec 2025; exact single cut-off day not specified in text)",
            "geographic_scope": "Across Sudan (nationwide synthesis provided by country operation/clusters)",
            "statistical_unit": "Individuals",
            "numerator_definition_en": "3.5 million severely and extremely food-insecure people 'are receiving regular monthly food assistance across Sudan' (present-progressive status of regular monthly food distributions; excludes agricultural seed/livestock packages).",
            "numerator_definition_zh": "原文表述为全苏丹“正在获得经常性月度食物援助（are receiving regular monthly food assistance）”的 350 万严重及极端粮食不安全人口（仅指按月食物援助，不含农业种子/畜牧包）。",
            "denominator_definition_en": "10 million 'severely and extreme[ly] food insecure' people across Sudan—corresponding to Sudan FSL Cluster Severity Levels 4 & 5 (fscluster.org/sudan and May 2026 FSL Advocacy Note report 10,199,290 / 10.2M people in 'Severe & Extreme Levels (Levels 4 and 5)'). Note: distinct from the Sep 2025 IPC Phase 4+5 lean-season total of 6.72M.",
            "denominator_definition_zh": "全苏丹 1,000 万“严重和极端粮食不安全”人口——对应苏丹 FSL 集群严重度 4 级与 5 级人口口径（fscluster.org/sudan 公布 4+5 级精确人数为 10,199,290 人，即 1,020 万取整；注：该分母不同于 2025 年 9 月 IPC 4+5 级的 672 万人）。",
            "assistance_types_en": "Regular monthly food assistance (food rations / food transfers; excludes one-off agricultural input distributions).",
            "assistance_types_zh": "经常性月度食物援助（按月口粮/食物转移；不含季节性农资发放）。",
            "includes_seeds_agri": "NO — Explicitly refers to 'regular monthly food assistance' only.",
            "includes_seeds_agri_zh": "不包含——原文明确限定为“经常性月度食物援助（regular monthly food assistance）”。",
            "deduplication_method_en": "Operational synthesis supplied by Sudan country operation/cluster to OCHA GHO 2026 (Ref. 4); the public GHO webpage does not publish the underlying partner micro-table or specify how many consecutive months define 'regular monthly'.",
            "deduplication_method_zh": "由苏丹国别行动/集群直接向 OCHA GHO 2026 提供（见注释 4）；公开网页未附底层微观汇总表，亦未规定连续领取几个月才计入“regular monthly”。",
            "continuity_verbatim_en": "Verbatim English: 'Only 3.5 million people severely and extreme food insecure, out of 10 million, are receiving regular monthly food assistance across Sudan.' (Present progressive 'are receiving regular monthly', NOT annual cumulative at-least-once reach.)",
            "continuity_explanation_zh": "英文原文使用现在进行时“are receiving regular monthly food assistance”（正在获得经常性月度食物援助），描述的是年末编纂时点上的月度经常性口粮覆盖状态，既非全年累计人次，也非 1,650 万全年混合计划目标的同分母子集。",
            "allowed_use_en": "Use strictly as a separate indicator showing late-2025 regular monthly food coverage within the 10M severe/extreme caseload; DO NOT subtract 3.5M from 17.6M or compute a 'coverage shrinkage rate'.",
            "allowed_use_zh": "仅作为衡量 1,000 万极重度需求群体中经常性月度口粮状态的独立指标作释义对照；严禁用 1,760 万减 350 万计算“断供人数”或“覆盖缩水率”。",
        },
        {
            "indicator_id": "SDN-IND-03",
            "figure_label_en": "WFP 2025: 12,064,333 annual unique beneficiaries (9.9M SO1 emergency food) vs. 4 million average monthly reach",
            "figure_label_zh": "世粮署（WFP）2025 年报：全年去重受援 12,064,333 人（应急口粮 990 万）vs 月均触达 400 万人",
            "agency": "World Food Programme (WFP)",
            "exact_title": "Sudan Annual Country Report 2025 (Country Strategic Plan SD02, 2019–2026)",
            "direct_url": "https://www.wfp.org/operations/annual-country-report?operation_id=SD02&year=2025",
            "secondary_urls": "https://www.wfp.org/stories/sudans-war-three-years-shattered-dreams-soaring-hunger-shrinking-aid",
            "section_or_cell": "Sections 'Overview' (paragraphs 3–4 & 7) and 'Data Notes' (unique annual beneficiary adjustment note)",
            "publication_date": "2026 (WFP 2025 Annual Country Report cycle; companion WFP operational story dated 2026-04-14)",
            "observation_start": "2025-01-01",
            "observation_end": "2025-12-31",
            "geographic_scope": "Sudan nationwide (WFP direct & cooperating-partner operations across Sudan)",
            "statistical_unit": "Unique individuals (annual) vs. monthly average individuals assisted per month",
            "numerator_definition_en": "Annual unique: 12,064,333 (12.1M) across all WFP CSP activities, including 9.9M under Strategic Outcome 1 life-saving emergency food assistance (>300,000 mt food + $147.8M CBT), plus nutrition, school feeding (769k), asset creation (306k), and smallholder support (225k). Monthly cadence: 'average monthly reach (from 2 million people every month in 2024 to 4 million in 2025)'.",
            "numerator_definition_zh": "年度去重：全活动共 12,064,333 人（1,210 万），其中战略成果 1（救生应急食物援助）为 990 万人（逾 30 万吨实物口粮 + 1.478 亿美元现金券），另有营养、校餐（76.9 万）、资产创建（30.6 万）与小农支持（22.5 万）。月度规模：2025 年“月均触达（average monthly reach）”为每月 400 万人（2026 年 4 月 WFP 报道为每月触达 350 万人）。",
            "denominator_definition_en": "Standalone operational reach count (contextualized against 30.4M national HNRP PIN and 21.2M Sep 2025 lean-season acute food-insecure total cited in report).",
            "denominator_definition_zh": "机构实际执行人数指标（报告背景对照了全国 3,040 万 HNRP 需求人口与 2025 年 9 月青黄不接期 2,120 万急性粮食不安全人口）。",
            "assistance_types_en": "Disaggregated by Strategic Outcome: SO1 emergency food (in-kind, digital cash, hot meals via ERRs) reported separately from SO2 nutrition/school meals and SO3 resilience/smallholder inputs.",
            "assistance_types_zh": "按战略成果分列：SO1 应急食物（实物、数字现金、应急响应室热餐）与 SO2 营养/校餐、SO3 韧性/小农投入分开报告。",
            "includes_seeds_agri": "PARTIAL IN TOTAL (225k smallholder farmers in 12.1M total), EXCLUDED FROM SO1 (9.9M emergency food).",
            "includes_seeds_agri_zh": "总计 1,210 万中含 22.5 万小农支持，但单列的 SO1 应急食物（990 万）不含农业农资。",
            "deduplication_method_en": "Verbatim WFP Data Note: 'To produce estimates of the total number of unique beneficiaries WFP has assisted yearly, the data from all activities and transfer modalities must be adjusted to eliminate overlaps and add new beneficiaries.'",
            "deduplication_method_zh": "WFP 数据注释原文：“为估算 WFP 全年援助的唯一受援总人数，须对所有活动和转移方式的数据进行调整，以消除重叠并计入新增受援者。”",
            "continuity_verbatim_en": "Verbatim English: 'Across all activities, WFP assisted 12.1 million people... reflecting successful scale-up efforts during the year that doubled the average monthly reach (from 2 million people every month in 2024 to 4 million in 2025).'",
            "continuity_explanation_zh": "同一机构在同一 2025 日历年内，全年去重受援人数（1,210 万；应急食物 990 万）是其月均触达人数（每月 400 万）的约 2.5 至 3 倍——直接证明在战乱迁徙、准入受阻与口粮削减下，不同月份触达的是部分轮换的人群，年度去重大数绝不等于每人连续 12 个月获援。",
            "allowed_use_en": "Strongest same-agency, same-year empirical proof distinguishing annual unique reach from average monthly reach.",
            "allowed_use_zh": "同一机构、同一完整年度内区分“年度去重总触达”与“月均实际触达”的最强实证依据。",
        },
        {
            "indicator_id": "SDN-IND-04",
            "figure_label_en": "16.5M full 2025 FSL target = ~8.4M emergency food + ~15.1M emergency agricultural livelihoods (reprioritized to 14.2M in June 2025)",
            "figure_label_zh": "2025 年苏丹 FSL 全年目标 1,650 万 = 约 840 万应急食物 + 约 1,510 万应急农业生计（6 月紧急优先调为 1,420 万）",
            "agency": "UN OCHA & Sudan Food Security and Livelihoods (FSL) Cluster",
            "exact_title": "3.3. Food Security and Livelihoods (FSL) | Sudan HNRP 2025; FSL Logframe; Hyper_prioritized_GHO_2025_June_HDX.xlsx (2025_6.xlsx)",
            "direct_url": "https://humanitarianaction.info/plan/1220/document/sudan-humanitarian-needs-and-response-plan-2025/article/33-food-security-and-livelihoods-fsl",
            "secondary_urls": "https://humanitarianaction.info/plan/1220/ge/7779/logframe ; https://humanitarianaction.info/plan/1220/document/sudan-humanitarian-needs-and-response-plan-2025/article/re-prioritized-humanitarian-needs-and-response-plan-hnrp-3",
            "section_or_cell": "Section 'Response Strategy' paragraph 1; Logframe CA1–CA13; 2025_6.xlsx!'Hyper-prioritized by country'!C179:G179",
            "publication_date": "2024-12-31 (2025 HNRP); 2025-04-15 (Reprioritized note); 2025-07-15 (2025_6.xlsx)",
            "observation_start": "2025-01-01",
            "observation_end": "2025-12-31",
            "geographic_scope": "All 18 states of Sudan (initial HNRP prioritized 54 localities across all 3 groups + all IDPs outside them; Apr/June 2025 urgent subset focused on JIAF Severity 4 & 5)",
            "statistical_unit": "Planned targeted individuals (annual planning envelope)",
            "numerator_definition_en": "16,459,354 full-year targeted individuals ($1,536,551,646), decomposed in Section 3.3 as: 'Of these, around 8.4 million people will receive emergency food assistance, and around 15.1 million will benefit from emergency agricultural livelihood support' (with planned convergence); June 2025 urgent prioritized subset = 14,200,000 ($1,294,970,746).",
            "numerator_definition_zh": "全年计划目标 16,459,354 人（15.37 亿美元），第 3.3 章原文拆解为：“其中约 840 万人将获得应急食物援助，约 1,510 万人将受益于应急农业生计支持”（两者存在重叠协同）；2025 年 6 月紧急优先子集为 14,200,000 人（12.95 亿美元）。",
            "denominator_definition_en": "25.1 million FSL Cluster People in Need (based on June 2024 IPC Phase 3+ excluding hosted refugees).",
            "denominator_definition_zh": "2,510 万 FSL 部门需求人口 PIN（基于 2024 年 6 月 IPC 3+ 估算，剔除境内难民）。",
            "assistance_types_en": "Planned mix of 100%/70%/50% food rations (in-kind CA1-CA3: 329k/2.7M/4.0M; cash/vouchers CA4-CA6: 272k/1.0M/1.7M), hot meals, FFA, and seasonal agricultural/livestock/fisheries/vet inputs.",
            "assistance_types_zh": "计划层面混合了 100%/70%/50% 口粮（实物 CA1-CA3 分别为 32.9 万/270 万/400 万；现金券 CA4-CA6 分别为 27.2 万/100 万/170 万）、热餐、以工代赈及季节性农牧渔兽医投入。",
            "includes_seeds_agri": "YES — ~15.1M of the 16.5M envelope was planned for agricultural livelihood support (no public food-vs-agri split was published for the 14.2M June urgent subset).",
            "includes_seeds_agri_zh": "包含——1,650 万总目标中约 1,510 万为应急农业生计支持（6 月 1,420 万紧急优先子集未公开内部口粮与农资拆分）。",
            "deduplication_method_en": "Ex-ante cluster planning envelope allowing convergence between emergency food (~8.4M) and agricultural livelihoods (~15.1M) within the 16.5M ceiling.",
            "deduplication_method_zh": "事前计划目标上限，允许应急食物（约 840 万）与应急农业生计（约 1,510 万）在 1,650 万总盘子内重叠覆盖同一脆弱农户。",
            "continuity_verbatim_en": "Verbatim English: 'Emergency food assistance will include general food distribution through various modalities: in-kind modality and cash/voucher modality (full ration /100 per cent/, reduced ration /70 per cent/, and half-ration /50 per cent)...' (Does not guarantee 12 full monthly rations to 16.5M people.)",
            "continuity_explanation_zh": "计划目标本身是全年事前规划上限，且明文包含半量（50%）、七折（70%）口粮及季节性农资，既非实际获援人数，也不代表 1,650 万或 1,420 万人全年每月领取全额口粮。",
            "allowed_use_en": "Explains why 2025 FSL targets (16.46M / 14.20M) are not like-for-like with post-2026 Reset HNRP Food Security targets (11.4M in 2026; 10.99M preliminary in 2027) after livelihood activities were shifted to development frameworks.",
            "allowed_use_zh": "解释为何 2025 年含 1,510 万农业生计的混合目标（1,646 万 / 1,420 万）与 2026 年“人道重置”剥离生计支持后的粮食安全目标（2026 年 1,140 万；2027 初步 1,099 万）不能当作同口径削减直接相减。",
        },
        {
            "indicator_id": "SDN-IND-05",
            "figure_label_en": "21.24M IPC Phase 3+ in Sep 2025 (6.34M Phase 4 + 375k Phase 5) vs. 10.20M in FSL Cluster Severity Levels 4 & 5 (2026 HNRP)",
            "figure_label_zh": "2025 年 9 月 IPC 3+ 急性饥饿 2,124 万（4+5 级 672 万）vs 2026 HNRP 粮食集群严重度 4+5 级 1,020 万",
            "agency": "IPC Global Platform (Sudan Technical Working Group / FRC) & Sudan FSL Cluster (fscluster.org)",
            "exact_title": "Sudan: Acute Food Insecurity Situation for September 2025 and Projections for Oct 2025–Jan 2026 and Feb–May 2026; Sudan | Food Security Cluster",
            "direct_url": "https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1159787/",
            "secondary_urls": "https://fscluster.org/sudan ; https://fscluster.org/sudan/document/advocacy-note-emergency-agricultural",
            "section_or_cell": "IPC Analysis Totals table (Current: Aug–Sep 2025; Projected 1: Oct 2025–Jan 2026; Projected 2: Feb–May 2026); fscluster.org/sudan 'Food Security is Deteriorating in Sudan' bullets",
            "publication_date": "2025-11-03 (IPC release); 2026-05-05 & late-2026 update (fscluster.org/sudan)",
            "observation_start": "2025-08-01 (IPC Current period) / 2026-01-01 (2026 HNRP baseline)",
            "observation_end": "2026-05-31 (IPC projection window) / 2026-12-31 (2026 HNRP cycle)",
            "geographic_scope": "IPC Sep 2025 analysed 47,490,883 population (46,649,479 in Feb–May 2026 due to unclassifiable conflict areas); 2026 FSL HNRP covers 28,872,672 PiN (61.7% of ~46.8M–48M population)",
            "statistical_unit": "Estimated food-insecure individuals by severity classification",
            "numerator_definition_en": "IPC Sep 2025 peak lean season: 21,241,056 in IPC Phase 3+ (14,523,011 Phase 3 + 6,342,656 Phase 4 + 375,389 Phase 5; post-harvest Oct 2025–Jan 2026: 19,206,275). 2026 HNRP FSL Cluster JIAF-aligned needs: 28,872,672 overall FSL PiN, of whom 10,199,290 (21.8%) are in Severe & Extreme Levels 4 and 5 (including 817,270 in Level 5).",
            "numerator_definition_zh": "IPC 2025 年 9 月青黄不接峰值：IPC 3+ 共 21,241,056 人（3 级 14,523,011 + 4 级 6,342,656 + 5 级 375,389；收获后 2025 年 10 月–2026 年 1 月为 19,206,275 人）。2026 HNRP 粮食集群 JIAF 需求评估：总 PIN 为 28,872,672 人，其中严重与极端（4 级和 5 级）为 10,199,290 人（含 5 级 817,270 人）。",
            "denominator_definition_en": "Analysed national population in each framework (47.49M in Sep 2025 IPC; ~46.8M–48M in 2026 HNRP FSL).",
            "denominator_definition_zh": "各评估体系下的分析总人口（2025 年 9 月 IPC 分析人口为 4,749 万；2026 HNRP 粮食集群总人口基数约 4,680 万–4,800 万）。",
            "assistance_types_en": "Needs assessment classification (not an aid-delivery count; IPC notes significant humanitarian food assistance is accounted for in phase classification).",
            "assistance_types_zh": "灾情需求严重度评估指标（非援助发放统计；IPC 注明相分类已计入现有大规模人道粮食援助的缓解效应）。",
            "includes_seeds_agri": "N/A (Needs classification; 2026 FSL PiN covers populations requiring urgent food and/or livelihoods assistance).",
            "includes_seeds_agri_zh": "不适用（属需求评估；2026 FSL PIN 涵盖需要紧急食物和/或生计援助的人群）。",
            "deduplication_method_en": "Area-based population prevalence estimation under IPC Technical Manual 3.1 / JIAF sector severity rules.",
            "deduplication_method_zh": "按 IPC 技术手册 3.1 版与 JIAF 部门严重度规则进行的区域人口比例估算。",
            "continuity_verbatim_en": "IPC explicitly warns: 'During the post-harvest and pre-lean season (February - May 2026)... This apparent reduction in numbers is primarily due to the inability to classify several high-concern areas.'",
            "continuity_explanation_zh": "展示为何“严重需求人口”分母本身随季节窗口（9 月青黄不接峰值 vs 收获后）、无法进入评估的围困区（如迪灵 Dilling 因缺数据未能评级）以及评估体系（纯 IPC 相位 vs 集群 JIAF 4+5 级 1,020 万）而异，绝不可跨体系相减推算“被排除个体”。",
            "allowed_use_en": "Clarifies the 10M severe/extreme denominator (~10.20M FSL Levels 4–5) and seasonal IPC dynamics without subtracting population estimates.",
            "allowed_use_zh": "厘清“1,000 万极重度需求”分母的官方来源（FSL 4+5 级 1,020 万人）及季节性波动，严禁跨体系拿人口估算相减。",
        },
        {
            "indicator_id": "SDN-IND-06",
            "figure_label_en": "5.7M cumulative Q1 (Jan–Mar 2025) FSL reach & 12.7M cumulative Jan–Sep 2026 FSL reach (115% of 11.4M 2026 target)",
            "figure_label_zh": "2025 年一季度（1–3 月）累计粮农触达 570 万；2026 年 1–9 月累计粮农触达 1,270 万（2026 目标 1,140 万，看板覆盖率达 115%）",
            "agency": "UN OCHA Sudan & Sudan Food Security and Livelihoods Cluster",
            "exact_title": "Sudan: Humanitarian Response Dashboard (March 2025); Sudan | Food Security Cluster (2026 HNRP Response Dashboard)",
            "direct_url": "https://www.unocha.org/publications/report/sudan/sudan-humanitarian-response-dashboard-march-2025",
            "secondary_urls": "https://fscluster.org/sudan ; https://humanitarianaction.info/plan/1220/progress",
            "section_or_cell": "March 2025 Dashboard 'OVERVIEW' paragraph 1; fscluster.org/sudan top KPI banner (Jan–Sep 2026) & Power BI text layer (Up to Nov 2026: 13M / 115%, 8M Food + 6M Agriculture/LH)",
            "publication_date": "2025-04-23 (Q1 2025 Dashboard); late-2026 live page (fscluster.org/sudan)",
            "observation_start": "2025-01-01 (Q1 report) / 2026-01-01 (2026 dashboard)",
            "observation_end": "2025-03-31 (Q1 report) / 2026-09-30 & 2026-11-30 (2026 dashboard)",
            "geographic_scope": "Sudan nationwide",
            "statistical_unit": "Cumulative year-to-date individuals reached",
            "numerator_definition_en": "Jan–Mar 2025: '5.7 million people across Sudan who received food and livelihood assistance' (part of 8.6M inter-cluster reach). Jan–Sep 2026 banner: 12.7M People Reached against 11.4M People Targeted (Power BI text layer up to Nov 2026 shows ~13M / 115% Target Coverage, split as ~8M [55%] Food Assistance and ~6M [45%] Agriculture/Livelihoods).",
            "numerator_definition_zh": "2025 年 1–3 月：570 万人获得食物与生计援助。2026 年 1–9 月横幅：累计触达 1,270 万人（对应 2026 年目标 1,140 万；截至 11 月看板层显示约 1,300 万 / 目标覆盖率 115%，其中食物援助约 800 万［55%］、农业生计约 600 万［45%］）。",
            "denominator_definition_en": "2025 HNRP target (20.9M overall / 16.5M FSL); 2026 HNRP FSL target (11.4M out of 28.9M FSL PiN).",
            "denominator_definition_zh": "2025 年 HNRP 目标（总目标 2,090 万 / FSL 1,650 万）；2026 年 FSL 目标（1,140 万，对应 2,890 万 PIN）。",
            "assistance_types_en": "Combined food assistance (cash 5.8M, in-kind 1.9M, ready-to-eat 0.1M in 2026 dashboard) and agriculture/livelihoods (in-kind seeds 3.1M, veterinary 2.8M, cash seeds 0.3M, animal survival 0.1M).",
            "assistance_types_zh": "同样合并食物援助（2026 看板含现金 580 万、实物 190 万、即食口粮 10 万）与农业生计（实物种子 310 万、兽医 280 万、现金种子 30 万、牲畜保命 10 万）。",
            "includes_seeds_agri": "YES — Both 2025 and 2026 FSL Cluster reach dashboards combine food distributions with multi-million-person seed and veterinary campaigns.",
            "includes_seeds_agri_zh": "包含——2026 年看板直观揭示超 100% 累计覆盖率（115%）中有 45%（约 600 万人）来自种子分发与兽医等农业生计干预！",
            "deduplication_method_en": "Food: Max reached per organization per locality; Agriculture/LH: Sum reached per locality. Year-to-date cumulative curves grow as seasonal planting/vet campaigns occur and new localities are accessed.",
            "deduplication_method_zh": "食物按“机构×地方”取单月峰值，农业生计按地方求和。随播种季农资投放与新进入地区累加，年内累计触达可超过经过资金压缩的目标分母（1,140 万），但仅占 2,890 万总需求（PiN）的 46%。",
            "continuity_verbatim_en": "fscluster.org/sudan (Up to Nov 2026): 'PiN Coverage 46% | Target Coverage 115% ... Reach Calculation Methodology: Food Assistance: Max number of people Reached per organization per locality. Agriculture and Livelihoods: Sum of people reached per locality.'",
            "continuity_explanation_zh": "这一跨期连续证据彻底解开了“累计触达率 >100%”的机制：（1）分母是受资金约束压缩后的计划目标（仅为总需求 PiN 的一部分，如 2026 年目标覆盖率 115% 对应总需求覆盖率仅 46%）；（2）分子合并了数百万季节性种子/兽医受援者；（3）食物端按单月峰值封顶，不代表受援者跨月连续获援。",
            "allowed_use_en": "Explains mechanically why >100% cluster target coverage recurs in Sudan without implying continuous monthly rations or data falsification.",
            "allowed_use_zh": "从统计机制上完整解释为何苏丹粮农集群目标覆盖率会超过 100%（既非全员按月吃饱，亦非数据造假）。",
        },
    ]


def build_source_catalog() -> List[Dict[str, str]]:
    """All 22 sources verified directly via local SHA-256 XML parsing or full-page primary reads."""
    return [
        {
            "source_id": "LOC-01",
            "country_scope": "Global / Sudan / Afghanistan",
            "source_type": "Official OCHA Data Workbook (Local CC BY 4.0)",
            "exact_title": "Hyper_prioritized_GHO_2025_June_HDX.xlsx (2025_6.xlsx)",
            "issuing_agency": "UN OCHA HQ",
            "publication_date": "2025-07-15",
            "validity_period": "2025-01-01 to 2025-12-31 (Mid-year June 2025 hyper-prioritized table)",
            "public_url": "https://data.humdata.org/dataset/b34f5621-359b-4d64-8398-aed4b095f882/resource/949c1e44-8058-404e-a124-5954bc63c9bb/download/hyper_prioritized_gho_2025_june_hdx.xlsx",
            "locator_ref": "Sheet 'Hyper-prioritized by country' R2:R10 (AFG), R175:R188 (SDN); 'Refugee & migrant plans' R2, R7",
            "license_redistribution": "CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip",
            "paraphrase_en": "Provides 2025 full targets and June 2025 urgently prioritized subsets: Sudan HNRP 20,934,770 -> 18,000,000, Food Security 16,459,354 -> 14,200,000, Mulitpurpose Cash 1,803,235 -> 1,800,000; Afghanistan HNRP 16,790,412 -> 12,500,000, Food Security 14,199,016 -> 10,500,000 (no standalone MPC row).",
            "paraphrase_zh": "记录 2025 全年目标与 2025 年 6 月紧急优先子集：苏丹 HNRP 为 20,934,770→18,000,000，粮食安全为 16,459,354→14,200,000，单列多用途现金为 1,803,235→1,800,000；阿富汗 HNRP 为 16,790,412→12,500,000，粮食安全为 14,199,016→10,500,000（无单列 MPC 行）。",
        },
        {
            "source_id": "LOC-02",
            "country_scope": "Global / Sudan / Afghanistan",
            "source_type": "Official OCHA Data Workbook (Local CC BY 4.0)",
            "exact_title": "GHO_December_2027 (2027_0.xlsx)",
            "issuing_agency": "UN OCHA HQ",
            "publication_date": "2026-12-13",
            "validity_period": "2027-01-01 to 2027-12-31 (Preliminary GHO 2027 launch figures)",
            "public_url": "https://docs.google.com/spreadsheets/d/e/2PACX-1vTM10zi1SaMz_4SLZutad9Na_pjYny3Gkeqbtel7YB5U18gddAM4KPz9qnK35osLwoiMkTSjKNOE09p/pub?output=xlsx",
            "locator_ref": "Sheet '2027 plans' R2 (AFG), R21 (SDN), R28 (SDN RRP); '2027 plans - sector or cluster ' R2:R13 (AFG), R122:R130 (SDN)",
            "license_redistribution": "CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip",
            "paraphrase_en": "Preliminary 2027 GHO table: Sudan HNRP PIN 34,252,469, targeted 23,274,744, prioritized 18,160,927; Food Security PIN 24,802,261, targeted 10,990,764, prioritized 10,194,368 ($734.67M); MPCA targeted 2,851,776 ($261.29M). Afghanistan HNRP PIN 16,263,922, targeted 10,128,052, prioritized 7,302,431; Food Security PIN 13,568,706, targeted 7,967,189, prioritized 5,765,412 ($672.96M); MPCA targeted 412,657 ($24.17M).",
            "paraphrase_zh": "2027 初步汇总表：苏丹 HNRP 需求 34,252,469、目标 23,274,744、优先 18,160,927，粮食安全需求 24,802,261、目标 10,990,764、优先 10,194,368（7.35 亿美元），单列 MPCA 目标 2,851,776；阿富汗 HNRP 需求 16,263,922、目标 10,128,052、优先 7,302,431，粮食安全需求 13,568,706、目标 7,967,189、优先 5,765,412（6.73 亿美元），单列 MPCA 目标 412,657。",
        },
        {
            "source_id": "LOC-03",
            "country_scope": "Global / Sudan / Afghanistan",
            "source_type": "Official OCHA Data Workbook (Local CC BY 4.0)",
            "exact_title": "GHO_2025_December_HDX.xlsx (2025_0.xlsx)",
            "issuing_agency": "UN OCHA HQ",
            "publication_date": "2026-01-08",
            "validity_period": "2025-01-01 to 2025-12-31",
            "public_url": "https://data.humdata.org/dataset/b34f5621-359b-4d64-8398-aed4b095f882/resource/673a4202-c0cf-4dc2-b782-befd1ecb51a7/download/gho_2025_december_hdx.xlsx",
            "locator_ref": "Sheet '2025 December data' R2 (AFG), R21 (SDN), R38 (SDN RRP) + XML cell comments E2, E21, C38",
            "license_redistribution": "CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip",
            "paraphrase_en": "Reports plan-level Estimated Reach from start of plan to 31/12/2025: Sudan 20,900,000 (99.8% of 20,934,770; funding $1,512.55M); Afghanistan 18,100,000 (107.8% of 16,790,412; funding $920.58M). Cell C38 comment notes Sudan RRP (2,437,813) includes Ethiopia, Egypt, Libya, Uganda and excludes CAR, Chad, South Sudan to avoid double counting with country HRPs.",
            "paraphrase_zh": "记录截至 2025-12-31 的全计划估计触达（苏丹 2,090 万，占目标 99.8%；阿富汗 1,810 万，占目标 107.8%），C38 单元格批注说明苏丹 RRP（2,437,813）仅含埃塞、埃及、利比亚、乌干达，剔除中非、乍得与南苏丹以免与驻在国 HRP 重复计算。",
        },
        {
            "source_id": "LOC-04",
            "country_scope": "Global / Sudan / Afghanistan",
            "source_type": "Official OCHA Data Workbook (Local CC BY 4.0)",
            "exact_title": "GHO_2025_May_June_HDX.xlsx (2025_7.xlsx)",
            "issuing_agency": "UN OCHA HQ",
            "publication_date": "2025-07-03",
            "validity_period": "2025-01-01 to 2025-12-31",
            "public_url": "https://data.humdata.org/dataset/b34f5621-359b-4d64-8398-aed4b095f882/resource/64375437-bfd5-46b3-bc75-a4c706c62d73/download/gho_2025_may_june_hdx.xlsx",
            "locator_ref": "Sheets '2025 May data', '2025 June data', '2025 June Hyper-prioritized' R2 (AFG), R21 (SDN)",
            "license_redistribution": "CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip",
            "paraphrase_en": "Monthly May/June 2025 GHO tables showing rounded urgent requirement totals ($1.62B AFG, $3.01B SDN) alongside exact 2025 PIN (22,887,726 AFG; 30,440,770 SDN) and urgent plan targets (12.5M AFG; 18.0M SDN).",
            "paraphrase_zh": "2025 年 5–6 月月度汇总表，提供全国 PIN（阿富汗 22,887,726；苏丹 30,440,770）、紧急优先总目标（1,250 万；1,800 万）及取整版紧急资金需求（16.2 亿美元；30.1 亿美元）。",
        },
        {
            "source_id": "LOC-05",
            "country_scope": "Global / Sudan / Afghanistan",
            "source_type": "Official OCHA Data Workbook (Local CC BY 4.0)",
            "exact_title": "GHO_2025_annual report data.xlsx (2025_12.xlsx)",
            "issuing_agency": "UN OCHA HQ",
            "publication_date": "2024-12-03",
            "validity_period": "2025-01-01 to 2025-12-31",
            "public_url": "https://data.humdata.org/dataset/b34f5621-359b-4d64-8398-aed4b095f882/resource/e291add5-76d0-48ed-b12c-313a6809bff4/download/gho_2025_data_hdx.xlsx",
            "locator_ref": "Sheet '2025 overview' R2 (AFG), R21 (SDN); 'By plan - historical data'",
            "license_redistribution": "CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip",
            "paraphrase_en": "Initial December 2024 rounded GHO 2025 launch figures (Sudan PIN 30.4M, targeted 20.9M, $4.16B; Afghanistan PIN 22.9M, targeted 16.8M, $2.42B) and 2018–2024 series.",
            "paraphrase_zh": "2024 年 12 月发布的 GHO 2025 首发取整版全国概览及 2018–2024 历史序列。",
        },
        {
            "source_id": "LOC-06",
            "country_scope": "Global / Sudan / Afghanistan",
            "source_type": "Official OCHA Data Workbook (Local CC BY 4.0)",
            "exact_title": "GHO_December_2026 / gho_2026_annual_report_data.xlsx (2026_1.xlsx)",
            "issuing_agency": "UN OCHA HQ",
            "publication_date": "2025-12-04",
            "validity_period": "2026-01-01 to 2026-12-31",
            "public_url": "https://data.humdata.org/dataset/5beb619b-7934-419d-8a7b-3e6458590e8e/resource/866b5875-a5bd-4001-a12b-ef3edc2ceb5d/download/gho_2026_annual_report_data.xlsx",
            "locator_ref": "Sheet '2026 plans' R2 (AFG), R17 (SDN); '2025 plans' R2 (AFG), R20 (SDN), R43 (SDN RRP)",
            "license_redistribution": "CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip",
            "paraphrase_en": "GHO 2026 launch figures (Sudan PIN 33.7M, targeted 20,419,163, prioritized 13,965,846; Afghanistan PIN 22.0M, targeted 17.6M, prioritized 3.9M). In '2025 plans'!R43, places 4-country non-HRP-overlap Sudan RRP target (2,437,813) beside 7-country reprioritized Sudan RRP figure (4,147,262).",
            "paraphrase_zh": "GHO 2026 首发全国表；其 '2025 plans' 第 43 行在同一行并置了苏丹 RRP 的 4 国剔除重叠版目标（2,437,813）与 7 国完整版优先人数（4,147,262）。",
        },
        {
            "source_id": "LOC-07",
            "country_scope": "Global / Sudan / Afghanistan",
            "source_type": "Official OCHA Data Workbook (Local CC BY 4.0)",
            "exact_title": "GHO_June_2026 / plan_table_humanitarian_action_2026 (2026_0.xlsx)",
            "issuing_agency": "UN OCHA Humanitarian Action",
            "publication_date": "2026-06-11",
            "validity_period": "2026-01-01 to 2026-12-31",
            "public_url": "https://data.humdata.org/dataset/5beb619b-7934-419d-8a7b-3e6458590e8e/resource/0e00f31f-f7cf-4664-a91e-c4d368b5a9fa/download/plan_table_humanitarian_action_2026_cdd056d1-698b-4ce6-817a-c651b21cb155_as_on_2026-06-11.xlsx",
            "locator_ref": "Sheet 'Export data' R4 (Plan 1502 Afghanistan), R19 (Plan 1514 Sudan)",
            "license_redistribution": "CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip",
            "paraphrase_en": "Confirmed mid-2026 national plan figures: Sudan (Plan 1514) PIN 33,699,770, targeted 20,419,163 ($2.866B); Afghanistan (Plan 1502) PIN 21,889,283, targeted 17,479,657 ($1.714B).",
            "paraphrase_zh": "2026 年 6 月确认版全国计划汇总表（苏丹 Plan 1514 目标 20,419,163；阿富汗 Plan 1502 目标 17,479,657）。",
        },
        {
            "source_id": "EXT-GLB-01",
            "country_scope": "Global",
            "source_type": "Official OCHA / IASC Definitions Glossary",
            "exact_title": "Glossary | Humanitarian Action (2016 IASC Humanitarian Population Figures Definitions)",
            "issuing_agency": "UN OCHA (Humanitarian Action)",
            "publication_date": "Live official glossary (accessed 2026-12-22)",
            "validity_period": "Standing IASC / OCHA HPC methodology",
            "public_url": "https://humanitarianaction.info/glossary",
            "locator_ref": "Entries 'People in Need (PiN)', 'People Targeted', 'People Reached', 'IPC AFI', 'JIAF'",
            "license_redistribution": "CC BY 4.0 — External citation (URL + locator + paraphrase)",
            "paraphrase_en": "Defines 'People Reached' as 'those who have received some form of assistance. Without any additional information, this figure says little about how long and how well this assistance covers the needs of the affected population.' Also defines 'People Targeted' as a subset of PiN shaped by resource constraints, non-plan actors, and access.",
            "paraphrase_zh": "官方定义“触达人数（People Reached）”仅表示“收到过某种形式援助的人，在无额外信息时几乎不能说明援助持续了多久或满足需求的程度”；同时阐明“目标人数”因资源、其他行动方与准入限制通常小于“需求人数（PiN）”。",
        },
        {
            "source_id": "EXT-GLB-02",
            "country_scope": "Global / Sudan",
            "source_type": "Official OCHA GHO 2026 Global Report Chapter",
            "exact_title": "A hyper-prioritized GHO 2025: the cruel math of aid cuts (10 Jun 2025) & Under fire and under pressure (8 Dec 2025)",
            "issuing_agency": "UN OCHA (Humanitarian Action)",
            "publication_date": "2025-06-10 & 2025-12-08",
            "validity_period": "2025-01 to 2025-12 (Ref. 4 covers Jan–Nov 2025)",
            "public_url": "https://humanitarianaction.info/document/global-humanitarian-overview-2026/article/under-fire-and-under-pressure-what-happens-when-humanitarian-action-hindered",
            "locator_ref": "Section 'Cuts in food assistance and emergency agriculture are jeopardizing lives' & Reference 4; plus June 2025 methodology page",
            "license_redistribution": "CC BY 4.0 — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Documents the June 2025 hyper-prioritization criteria (JIAF Severity 4 & 5 starting point + life-saving activities) and reports for Jan–Nov 2025 (Ref. 4, data from country operations/clusters/UN agencies): 'Across Sudan—one of the worst food crises with confirmed famine in El Fasher and Kadugli—only 3.5 million out of 10 million severely and extremely food insecure people are receiving regular monthly food assistance.'",
            "paraphrase_zh": "记录 2025 年 6 月全球重排准则（以跨部门严重度 4、5 级为起点聚焦救生），并在 GHO 2026 全球综述（注释 4 注明涵盖 2025 年 1–11 月国别集群上报数据）中记载苏丹 1,000 万严重和极端粮食不安全人口中仅 350 万人正在获得经常性月度食物援助。",
        },
        {
            "source_id": "EXT-SDN-01",
            "country_scope": "Sudan",
            "source_type": "Official Food Security Cluster Portal & Advocacy Note",
            "exact_title": "Sudan | Food Security Cluster (HNRP 2026 Dashboard & Methodology) & Advocacy Note on Emergency Agricultural Support in Sudan (2026–2028)",
            "issuing_agency": "Global / Sudan Food Security and Livelihoods Cluster (WFP & FAO co-led)",
            "publication_date": "2026-05-05 (Advocacy Note) & 2026-09 / 2026-11 dashboard update",
            "validity_period": "2025–2026 HNRP monitoring cycles",
            "public_url": "https://fscluster.org/sudan",
            "locator_ref": "Top KPI header (Jan–Sep 2026), bullets 'Food Security is Deteriorating in Sudan', Power BI text layer 'Reach Calculation Methodology', and /sudan/document/advocacy-note-emergency-agricultural",
            "license_redistribution": "Public UN Cluster record — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Verifies three essential facts: (1) Verbatim cluster Reach Calculation Methodology: 'Food Assistance: Max number of people Reached per organization per locality. Agriculture and Livelihoods: Sum of people reached per locality'; (2) 2026 FSL HNRP totals: 28,872,672 (28.9M) PiN, 11.4M People Targeted, $644.9M requested, and 10,199,290 (10.2M, 21.8%) in Severe & Extreme Levels 4 and 5; (3) Up to Sep/Nov 2026 cumulative FSL reach again exceeded 100% of target (12.7M–13M = 115% Target Coverage, but 46% PiN Coverage) by combining ~8M (55%) Food Assistance with ~6M (45%) seeds and veterinary support.",
            "paraphrase_zh": "直接证实三项核心事实：（1）苏丹粮农集群官方触达去重公式原文为“食物援助取每个机构在每个地方的最大值；农业与生计取各地方之和”；（2）2026 年苏丹 FSL 总需求 28,872,672 人（2,890 万）、目标 1,140 万、资金需求 6.449 亿美元，其中严重和极端（4 级与 5 级）为 10,199,290 人（1,020 万）；（3）2026 年截至 9/11 月累计触达同样达目标的 115%（1,270 万–1,300 万，仅占总需求 PiN 的 46%），其中 45%（约 600 万）为种子与兽医服务。",
        },
        {
            "source_id": "EXT-SDN-02",
            "country_scope": "Sudan",
            "source_type": "Official WFP Annual Country Report & Operational Story",
            "exact_title": "Sudan Annual Country Report 2025 (Operation ID: SD02) & Sudan's war three years on (14 Apr 2026)",
            "issuing_agency": "World Food Programme (WFP)",
            "publication_date": "2026 (ACR 2025) & 2026-04-14 (Operational report)",
            "validity_period": "2025-01-01 to 2025-12-31 (ACR 2025) & April 2026 monthly rate",
            "public_url": "https://www.wfp.org/operations/annual-country-report?operation_id=SD02&year=2025",
            "locator_ref": "ACR 2025 'Overview' paragraphs 3–4 & 'Data Notes'; plus wfp.org/stories/sudans-war-three-years... (14 Apr 2026)",
            "license_redistribution": "WFP public report — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Shows that within calendar year 2025 WFP assisted 12,064,333 (12.1M) unique beneficiaries across all activities—including 9.9M with life-saving emergency food assistance under Strategic Outcome 1—while WFP's average monthly reach in 2025 was 4 million people every month (doubled from 2M/month in 2024; in April 2026 WFP reported reaching 3.5M people monthly with food, cash, and nutrition).",
            "paraphrase_zh": "证实 2025 全年世粮署（WFP）在苏丹跨活动去重后共援助 12,064,333 人（1,210 万，其中 SO1 救生应急食物援助 990 万人），而同年 WFP“月均触达”为每月 400 万人（2026 年 4 月报道每月触达 350 万人），直观区分了年度去重累计人数与月度持续覆盖人数。",
        },
        {
            "source_id": "EXT-SDN-03",
            "country_scope": "Sudan",
            "source_type": "Official IPC Acute Food Insecurity Analysis",
            "exact_title": "Sudan: Acute Food Insecurity Situation for September 2025 and Projections for Oct 2025–Jan 2026 and Feb–May 2026",
            "issuing_agency": "Integrated Food Security Phase Classification (IPC)",
            "publication_date": "2025-11-03",
            "validity_period": "2025-09-01 to 2026-05-31",
            "public_url": "https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1159787/",
            "locator_ref": "Analysis Totals table & Key Results narrative",
            "license_redistribution": "IPC public report — External citation (URL + table + paraphrase)",
            "paraphrase_en": "At the September 2025 lean-season peak (47.49M analysed), 21,241,056 people (45%) faced IPC Phase 3+, including 6,342,656 in Phase 4 and 375,389 in Phase 5 (Famine confirmed in El Fasher and Kadugli); post-harvest Oct 2025–Jan 2026 projected 19,206,275 in Phase 3+, and Feb–May 2026 projected 19,099,100 (noting apparent reduction reflects unclassifiable conflict areas such as Dilling).",
            "paraphrase_zh": "2025 年 9 月青黄不接峰值全苏丹 IPC 3+ 达 21,241,056 人（含 4 级 6,342,656 人、5 级灾难 375,389 人，法希尔与卡杜格利确认为饥荒）；2025 年 10 月–2026 年 1 月收获后预计为 1,921 万人，2026 年 2–5 月预计 1,910 万人（明文指出人数表面下降主因是部分重灾围困区缺数据无法评级）。",
        },
        {
            "source_id": "EXT-SDN-04",
            "country_scope": "Sudan",
            "source_type": "Official OCHA 2025 HNRP Chapters & Population/Logframe Pages",
            "exact_title": "Sudan HNRP 2025: Re-prioritized HNRP; 2.2 Boundary-Setting; 2.9 MPCA & CVA; 2.10 Monitoring; 3.3 FSL; Logframe & Population",
            "issuing_agency": "UN OCHA Sudan / FSL Cluster / CWG (Plan 1220)",
            "publication_date": "2024-12-31 & 2025-04-15 (Population updated 2026-12-12; Q1 Dashboard 2025-04-23)",
            "validity_period": "2025-01-01 to 2025-12-31",
            "public_url": "https://humanitarianaction.info/plan/1220/document/sudan-humanitarian-needs-and-response-plan-2025/article/33-food-security-and-livelihoods-fsl",
            "locator_ref": "Plan 1220 articles /re-prioritized...-hnrp-3, /22-response-boundary-setting..., /29-multipurpose-cash..., /210-monitoring, /33-food-security..., /ge/7779/logframe, /population, and UNOCHA March 2025 Dashboard",
            "license_redistribution": "CC BY 4.0 — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Documents that Sudan's 2025 FSL target (16.5M across 18 states) bundled ~8.4M emergency food recipients with ~15.1M emergency agricultural livelihood recipients; initial prioritization covered 54 localities + IDPs outside; standalone MPCA (1.8M) targeted Severity 4 & 5 localities where FSL would not cover; monthly monitoring used partner 5Ws on ActivityInfo (Q1 Jan–Mar 2025 reached 5.7M food & livelihood; full-year table reports 17.6M / 107% FSL reach and 1.0M / 56% MPCA reach, while Plan 1220 Population displays 20.9M overall reach in top KPI vs 17.1M in its bottom Evolution table).",
            "paraphrase_zh": "完整记录 2025 年苏丹 FSL 1,650 万目标由约 840 万应急食物与约 1,510 万应急农业生计组成；年初优先 54 个地方及区外 IDP；单列 MPCA（180 万）按防重叠指引投向 FSL 未覆盖的 4–5 级地区；响应监测依托月度 ActivityInfo 5W（1–3 月累计粮农触达 570 万，全年表报告 FSL 触达 1,760 万/107%、MPCA 触达 100 万/56%，同页顶部总触达 2,090 万与底部演进表 1,710 万存在统计口径差异）。",
        },
        {
            "source_id": "EXT-SDN-05",
            "country_scope": "Sudan",
            "source_type": "Official OCHA 2026 HNRP Boundary Reset & CVA/Monitoring Chapters",
            "exact_title": "Sudan HNRP 2026: GHO Sudan (sudan-4); 2.2 Implementing Humanitarian Reset; 2.3 Cost; 2.4 CVA & MPCA; 2.5 Response Monitoring",
            "issuing_agency": "UN OCHA Sudan / HCT / CWG (Plan 1514)",
            "publication_date": "2025-12-08 & 2026-02-26",
            "validity_period": "2026-01-01 to 2026-12-31",
            "public_url": "https://humanitarianaction.info/plan/1514/article/sudan-4",
            "locator_ref": "Plan 1514: /article/sudan-4, /22-implementing-humanitarian-reset-sudan, /23-cost-response, /24-cash-voucher-assistance..., /25-response-monitoring",
            "license_redistribution": "CC BY 4.0 — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Documents the Sep 2025 focus on 17 localities and the strict 2026 HNRP boundary limiting inclusion to inter-sectoral Severity 4 & 5 localities plus high-sectoral-severity pockets in Severity 3 (explicitly stating in text that this left 'at least 14.2 million people' / 'more than 13 million people in need' outside the 2026 plan scope) and shifting early recovery, service rehabilitation, and livelihood support to development frameworks (Interim Cooperation Framework). Also states 'Only 3.5 million people severely and extreme food insecure, out of 10 million, are receiving regular monthly food assistance across Sudan.'",
            "paraphrase_zh": "记录 2025 年 9 月聚焦 17 个地方及 2026 年 HNRP 严格划界（仅纳入严重度 4、5 级地方及 3 级高部门严重度点位，并在正文明文写明有“至少 1,420 万”/“逾 1,300 万需求人口”处于 2026 计划范围外），同时明文将早期恢复、服务修复与生计支持转入发展框架；并记载 1,000 万严重和极端粮食不安全人口中仅 350 万人正在获得经常性月度食物援助。",
        },
        {
            "source_id": "EXT-SDN-06",
            "country_scope": "Sudan",
            "source_type": "Official OCHA 2027 Plan Page & GHO 2027 Sudan Chapter",
            "exact_title": "Sudan Humanitarian Needs and Response Plan 2027 (Plan 1716) & GHO 2027: Sudan",
            "issuing_agency": "UN OCHA (Humanitarian Action)",
            "publication_date": "2026-12-07 & 2026-12-20",
            "validity_period": "2027-01-01 to 2027-12-31",
            "public_url": "https://humanitarianaction.info/plan/1716/article/gho-2027-sudan",
            "locator_ref": "https://humanitarianaction.info/plan/1716 header & Evolution table (20-Dec-2026); /article/gho-2027-sudan full text",
            "license_redistribution": "CC BY 4.0 — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Plan 1716 header displays status 'Unpublished' alongside national totals (PIN 34.3M [8.6M IDPs, 22.7M non-displaced, 3.2M returnees], targeted 23.3M, prioritized 18.2M in Severity 4 & 5 areas vs 14.1M in 2026, requirements $3.30B). Notes recovery, durable solutions, and livelihoods for untargeted returnees and non-displaced communities require complementary development support, and reports 2026 reach of 14.7M (>=1 form of aid, 72%), 2.4M multi-sectoral aid (12% as of Oct 2026), and 959,000 MPCA.",
            "paraphrase_zh": "Plan 1716 页面顶部标注状态为“Unpublished”，给出 2027 全国初步指标（需求 3,430 万、目标 2,330 万、严重度 4–5 级优先 1,820 万［高于上年的 1,410 万］、资金需求 33 亿美元），指出未纳入目标的归国者与非流离失所社区需发展援助支持生计与恢复，并报告 2026 年至少获一种援助 1,470 万（72%）、截至 10 月获多部门援助 240 万（12%）。",
        },
        {
            "source_id": "EXT-AFG-01",
            "country_scope": "Afghanistan",
            "source_type": "Official OCHA 2027 Plan Page & GHO 2027 Afghanistan Chapter",
            "exact_title": "Afghanistan Humanitarian Needs and Response Plan 2027 (Plan 1703) & GHO 2027: Afghanistan",
            "issuing_agency": "UN OCHA (Humanitarian Action)",
            "publication_date": "2026-12-07 & 2026-12-17",
            "validity_period": "2027-01-01 to 2027-12-31 (Preliminary figures as of 25/30 Nov 2026)",
            "public_url": "https://humanitarianaction.info/plan/1703/article/gho-2027-afghanistan",
            "locator_ref": "https://humanitarianaction.info/plan/1703 header (17-Dec-2026); /article/gho-2027-afghanistan text, cluster table & footnotes",
            "license_redistribution": "CC BY 4.0 — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Plan 1703 header reads 'Unpublished' and footnotes state '2027 figures are preliminary and subject to change' (as of 25/30 Nov 2026) and 'People figures should not be added up across clusters'. Reports projected acute food insecurity of 19.2M (IPC Phase 3+) alongside a 26% lower HNRP PIN (16.3M vs 21.9M in 2026; Food Security PIN 13.6M, targeted 8.0M, prioritized 5.8M), explaining this reflects both changes in needs and a 'narrower, shock-based humanitarian scope' focusing on SO1 and SO2 while limiting SO3 (essential services & resilience) for gradual transition to UNSFA development frameworks. Also reports that in Jan–Sep 2026 food assistance reached 5.1M people and two rounds in June–Oct 2026 for 1.6M people were suspended.",
            "paraphrase_zh": "Plan 1703 顶部标注“Unpublished”，表注声明 2027 数据为截至 2026 年 11 月底的初步数且跨集群人数不可相加。报告一方面指出预计 IPC 3+ 急性粮食不安全达 1,920 万，另一方面说明 2027 年 HNRP 总需求较 2026 年降 26% 至 1,630 万（粮食安全 PIN 1,360 万、目标 800 万），反映需求变化及聚焦 SO1/SO2、限制 SO3（基本服务与韧性建设）并向 UNSFA 发展框架过渡的更窄冲击导向范围；同时记录 2026 年截至 9 月底口粮触达 510 万、6–10 月有 160 万人两轮食物援助因缺资暂停。",
        },
        {
            "source_id": "EXT-AFG-02",
            "country_scope": "Afghanistan",
            "source_type": "Official UNOCHA 2027 Summary Report",
            "exact_title": "Afghanistan: Humanitarian Needs and Response Plan 2027 Summary",
            "issuing_agency": "UN OCHA Afghanistan",
            "publication_date": "2026-12-14",
            "validity_period": "2027-01-01 to 2027-12-31",
            "public_url": "https://www.unocha.org/publications/report/afghanistan/afghanistan-humanitarian-needs-and-response-plan-2027-summary",
            "locator_ref": "Paragraphs 1–5",
            "license_redistribution": "UN OCHA public report — External citation (URL + paragraph + paraphrase)",
            "paraphrase_en": "States verbatim: 'Although the overall number of people in need decreased compared to the previous year, this does not reflect an improvement in humanitarian conditions. Rather, it reflects a more focused identification of those in need of humanitarian assistance, while millions continue to face chronic hardship and unmet basic needs.' Notes 19.2M projected acute food insecurity (including 5M emergency hunger), 7.5M facing most severe needs (compared with 7.3M in the 7 Dec GHO article), and 10.1M targeted (7.3M prioritized).",
            "paraphrase_zh": "明文指出：“尽管需求总人数较上年减少，但这并不反映人道状况改善，而是反映对人道援助对象的更聚焦界定，数以百万计民众仍面临慢性困境与未获满足的基本需求。”同时列出预计 1,920 万人面临急性粮食不安全（含 500 万紧急饥饿），以及 750 万人面临最严重需求（与 12 月 7 日文章的 730 万存在不同发布版次差异）。",
        },
        {
            "source_id": "EXT-AFG-03",
            "country_scope": "Afghanistan",
            "source_type": "Official UNOCHA & Humanitarian Action 2025 Reprioritization Records",
            "exact_title": "Afghanistan: At a glance | Urgently Prioritized HNRP (23 Apr 2025) & Re-prioritized HNRP | Plan 1263",
            "issuing_agency": "UN OCHA Afghanistan (UNOCHA & Humanitarian Action Plan 1263)",
            "publication_date": "2025-04-23",
            "validity_period": "2025-04 to 2025-12-31",
            "public_url": "https://www.unocha.org/publications/report/afghanistan/afghanistan-glance-urgently-prioritized-hnrp",
            "locator_ref": "UNOCHA Overview paragraph & Plan 1263 /re-prioritized-humanitarian-needs-and-response-plan-hnrp-4",
            "license_redistribution": "CC BY 4.0 — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Verifies directly from full official text that Afghanistan's mid-2025 urgent prioritization designated 145 out of 401 districts as priority areas, reduced targets/costs for 78 of 96 budgeted activities (81%), and represented an urgent subset focused on JIAF Severity 4 & 5 that did not override the full 2025 HNRP.",
            "paraphrase_zh": "直接由官方全文核实：阿富汗 2025 年紧急重排在 401 个县中指定 145 个优先县，调减了 96 项带预算活动中的 78 项（81%），且声明重排数字仅为优先执行的紧急子集，不废止完整 2025 HNRP。",
        },
        {
            "source_id": "EXT-AFG-04",
            "country_scope": "Afghanistan",
            "source_type": "Official OCHA 2025 Cluster & Population Pages",
            "exact_title": "Food Security and Agriculture (FSAC) | Afghanistan HNRP 2025 (ge/7885) & Population | Plan 1263",
            "issuing_agency": "UN OCHA / FSAC Afghanistan (Plan 1263)",
            "publication_date": "2025-01-08 (updated 2026-11-30 & 2026-12-06)",
            "validity_period": "2025-01-01 to 2025-12-31",
            "public_url": "https://humanitarianaction.info/plan/1263/ge/7885",
            "locator_ref": "ge/7885 KPI header & CO1–CO5; /plan/1263/population KPI definitions & tables",
            "license_redistribution": "CC BY 4.0 — External citation (URL + table + paraphrase)",
            "paraphrase_en": "Shows completed full-year 2025 FSAC PIN 14.8M, full target 14.2M (covering shock-affected IDPs, returnees, refugees, natural-disaster victims, IPC 3 & 4 food responses, and CO5 emergency agriculture), and actual full-year unique reach of 10.5M (73.9% of full target) on $208.1M funding (19.1% of $1.09B). Defines 'Core reached' (unique people reached through high-impact sectoral core activities: 4.0M plan-wide) vs 'Overall reached' (unique people reached by >=1 activity: 17.1M plan-wide).",
            "paraphrase_zh": "显示 2025 全年阿富汗 FSAC 需求 1,480 万、全年目标 1,420 万（涵盖食物响应与 CO5 应急农业支持），在资金仅到位 19.1%（2.081 亿 / 10.9 亿美元）下全年去重触达 1,050 万人（73.9%）；并在同页明确定义了“核心触达 Core reached”（400 万）与“总触达 Overall reached”（1,710 万）两套不同口径。",
        },
        {
            "source_id": "EXT-AFG-05",
            "country_scope": "Afghanistan",
            "source_type": "Official OCHA 2026 HNRP Chapters",
            "exact_title": "Afghanistan HNRP 2026: People targeted & prioritized; Food Security and Agriculture; CVA Overview",
            "issuing_agency": "UN OCHA / FSAC / CWG Afghanistan (Plan 1502)",
            "publication_date": "2026-01-28 & 2026-01-29",
            "validity_period": "2026-01-01 to 2026-12-31",
            "public_url": "https://humanitarianaction.info/plan/1502/document/humanitarian-needs-and-response-plan-afghanistan-2026/article/food-security-and-agriculture",
            "locator_ref": "Plan 1502 articles /food-security-and-agriculture, /people-targeted-people-prioritized, /cash-and-voucher-assistance-overview",
            "license_redistribution": "CC BY 4.0 — External citation (URL + section + paraphrase)",
            "paraphrase_en": "Verifies 2026 FSAC projection of 17.4M in IPC Phase 3+ (Nov 2025–Mar 2026 lean season, incl. 4.7M IPC 4), targeting 11.9M for food assistance (6.2M winter lean season for 6 months + 3.1M summer hotspot for 3 months at 50% rations + 1–2 month 100% rations for returnees/shocks) and 6.7M for emergency agriculture ($651M ask) across 86 Severity-4 districts, ~300 Severity-3 districts, and Severity-2 shock pockets. Confirms ~50% of FSAC response is in-sector CVA (FSAC = 66% / $262M of Afghanistan's ~$400M planned CVA), while standalone MPC (688,300 people, $15M) is <4% and permits limited intentional overlaps in severe emergencies.",
            "paraphrase_zh": "核实 2026 年阿富汗冬春青黄不接期 IPC 3+ 预计 1,740 万（含 4 级 470 万），FSAC 设定 1,190 万口粮目标（冬季 6 个月 620 万 + 夏季热点 3 个月 310 万，均 50% 口粮，另加归国者/突发灾害 1–2 个月口粮）及 670 万应急农业目标（资金需求 6.51 亿美元），地理框架为 86 个 4 级县、约 300 个 3 级县及 2 级县受灾点；证实 FSAC 部门内现金占全阿富汗计划 CVA 的 66%（2.62 亿美元），单列 MPC 不足 4% 且重灾情境允许有限叠加。",
        },
    ]


def build_coverage_matrix() -> List[Dict[str, str]]:
    return [
        {
            "country": "Sudan",
            "dimension_id": "DIM-1",
            "dimension_en": "1. Annual >100% Cumulative Reach vs. Monthly Food Continuity",
            "dimension_zh": "1. 全年累计触达率超 100% 与按月持续获援的关系",
            "baseline_2025_en": "2025 FSL reported 17.6M People Reached = 107% of its 16.5M full target. Per OCHA Glossary, 'People Reached' counts people receiving 'some form of assistance' and 'says little about how long and how well'. Per fscluster.org/sudan, Food reach = max per organization per locality; Agriculture/LH = sum per locality.",
            "baseline_2025_zh": "2025 年苏丹 FSL 累计触达 1,760 万（达 1,650 万全年目标的 107%）。按 OCHA 术语表与苏丹集群公式，该指标统计全年收到过至少一次食物或农资/兽医服务的人群（食物端取机构×地方单月峰值，农业生计按地方累加），不衡量持续月数。",
            "comparison_2026_2027_en": "OCHA's GHO 2026 reports (8 Dec 2025) state separately that 3.5M out of 10M severely/extremely food-insecure people were receiving 'regular monthly food assistance', while WFP's 2025 ACR reports 12.1M annual unique beneficiaries (9.9M SO1 food) vs 4.0M average monthly reach. No public household panel tracks the same individuals across all 12 months.",
            "comparison_2026_2027_zh": "OCHA 2025 年 12 月报告另行披露 1,000 万严重和极端粮食不安全人口中 350 万人正在获得经常性月度食物援助；WFP 2025 年报显示全年去重 1,210 万（应急食物 990 万）对应月均触达 400 万。公开数据无同一人跨月连续追踪面板，各指标只能作定义对照，不可相减。",
            "audit_finding": "CANNOT_PROVE_MONTHLY_CONTINUITY_DEFINITION_CONTRAST_ONLY",
            "evidence_ids": "EXT-GLB-01; EXT-GLB-02; EXT-SDN-01; EXT-SDN-02; EXT-SDN-04; EXT-SDN-05",
        },
        {
            "country": "Sudan",
            "dimension_id": "DIM-2",
            "dimension_en": "2. Emergency Food Rations vs. Seeds & Agricultural Livelihoods",
            "dimension_zh": "2. 应急口粮发放与种子农资/畜牧生计边界",
            "baseline_2025_en": "Plan 1220 Section 3.3 explicitly states that out of the 16.5M 2025 FSL target (reprioritized to 14.2M in June 2025), ~8.4M were targeted for emergency food assistance (100%/70%/50% rations, hot meals, FFA) and ~15.1M for emergency agricultural livelihood support (seeds, livestock, fisheries, veterinary).",
            "baseline_2025_zh": "Plan 1220 第 3.3 章明文记载：2025 年 FSL 1,650 万目标（6 月紧急优先 1,420 万）中，约 840 万为应急食物援助，约 1,510 万为应急农业生计支持（种子、畜牧、渔业、兽医）。",
            "comparison_2026_2027_en": "In the 2026 HNRP boundary reset (Plan 1514), OCHA explicitly shifted early recovery, service rehabilitation, and livelihood support to development frameworks, setting the 2026 FSL target at 11.4M ($644.9M; 28.9M PiN). Preliminary 2027 Food Security targets 10.99M (10.19M prioritized; $734.67M). (Note: 2026 cluster reach dashboard still tracks partner seed/vet distributions alongside food.)",
            "comparison_2026_2027_zh": "2026 年 HNRP 明文将早期恢复与生计支持转交发展框架，2026 年 FSL 目标设为 1,140 万（6.449 亿美元；PIN 2,890 万），2027 年初步粮食安全目标为 1,099 万（优先 1,019 万；7.347 亿美元）。两期计划目标涵盖的活动包不同，仅能作表内对照。",
            "audit_finding": "INTERVENTION_SCOPE_CHANGED_IN_TABLE_REFERENCE_ONLY",
            "evidence_ids": "LOC-01; LOC-02; EXT-SDN-01; EXT-SDN-04; EXT-SDN-05; EXT-SDN-06",
        },
        {
            "country": "Sudan",
            "dimension_id": "DIM-3",
            "dimension_en": "3. Administrative Geography & Locality Inclusion Rules",
            "dimension_zh": "3. 行政区层级与地方（Locality）纳入规则",
            "baseline_2025_en": "2025 FSL operated across all 18 states; initial 2025 HNRP prioritized 54 localities across all 3 population groups plus IDPs outside them, and April/June 2025 reprioritization prioritized JIAF Severity 4 & 5 subsets without overriding full HNRP validity.",
            "baseline_2025_zh": "2025 年 FSL 覆盖全境 18 州；年初优先 54 个地方及区外 IDP，4–6 月重排将跨部门严重度 4–5 级作为优先执行子集，未废止全年计划。",
            "comparison_2026_2027_en": "After Sep 2025 prioritization of 17 localities, the 2026 HNRP included only Severity 4 & 5 localities plus high-sectoral-severity pockets in Severity 3. In preliminary 2027 (Plan 1716), 23.27M are targeted nationwide, with 18.16M prioritized in Severity 4 & 5 areas (up from 14.0M–14.1M in 2026).",
            "comparison_2026_2027_zh": "经 2025 年 9 月聚焦 17 个地方后，2026 年 HNRP 仅纳入严重度 4、5 级地方及 3 级高部门严重度点位；2027 年初步总目标升至 2,327 万，其中 4–5 级地区优先目标达 1,816 万（高于 2026 年的 1,400 万–1,410 万）。",
            "audit_finding": "GEOGRAPHIC_BOUNDARY_RULES_DIFFER_ACROSS_CYCLES",
            "evidence_ids": "LOC-01; LOC-02; EXT-SDN-04; EXT-SDN-05; EXT-SDN-06",
        },
        {
            "country": "Sudan",
            "dimension_id": "DIM-4",
            "dimension_en": "4. IPC Acute Hunger Estimates vs. Cluster Severity & PiN Definitions",
            "dimension_zh": "4. IPC 季节性饥饿评估与部门需求（PiN）/严重度口径",
            "baseline_2025_en": "2025 FSL PiN (25.1M, excluding refugees) drew on June 2024 IPC (25.6M Phase 3+: 755,975 Phase 5, 8.5M Phase 4, 16.3M Phase 3). By Sep 2025 lean season, IPC estimated 21.24M in Phase 3+ (6.34M Phase 4 + 375k Phase 5) and 19.21M for Oct 2025–Jan 2026.",
            "baseline_2025_zh": "2025 年 FSL PIN（2,510 万，不含难民）基于 2024 年 6 月 IPC（2,560 万 3+ 级）；2025 年 9 月 IPC 评估青黄不接峰值 3+ 级为 2,124 万（4 级 634 万、5 级 37.5 万），收获后为 1,921 万。",
            "comparison_2026_2027_en": "2026 FSL HNRP assessed 28.87M PiN, including 10.20M in Cluster Severity Levels 4 & 5; preliminary 2027 Food Security PiN is 24.80M. Because PiN and Targeted have distinct IASC definitions, PiN minus Targeted must not be reported as a headcount of 'excluded individuals'.",
            "comparison_2026_2027_zh": "2026 年 FSL PIN 为 2,887 万（其中集群严重度 4+5 级为 1,020 万），2027 初步粮食安全 PIN 为 2,480 万。各指标定义与覆盖范围不同，不可将 PIN 减目标人数直接写成“被排除的个人数量”。",
            "audit_finding": "DISTINCT_DEFINITIONS_NO_SUBTRACTION_OF_POPULATION_ESTIMATES",
            "evidence_ids": "LOC-02; EXT-GLB-01; EXT-SDN-01; EXT-SDN-03; EXT-SDN-04",
        },
        {
            "country": "Sudan",
            "dimension_id": "DIM-5",
            "dimension_en": "5. Standalone MPCA vs. In-Sector Food Cash/Vouchers (CVA)",
            "dimension_zh": "5. 单列多用途现金（MPCA）与部门内食物现金券（CVA）",
            "baseline_2025_en": "2025 Sudan HNRP (Section 2.9) directed standalone MPCA (1,803,235 full / 1,800,000 June urgent in 2025_6!R182, 3 monthly transfers covering 70% MEB) to Severity 4 & 5 localities where FSL would not cover, while FSL separately planned ~2.97M in-sector CVA food beneficiaries (CA4–CA6).",
            "baseline_2025_zh": "2025 年苏丹单列 MPCA（全年 180.3 万 / 6 月紧急 180 万，发 3 个月）按防重叠指引投向 FSL 未覆盖的 4–5 级地方，同时 FSL 内部另包含约 297 万人的口粮现金券（CA4–CA6）。",
            "comparison_2026_2027_en": "2026 HNRP maintained CWG–FSL geographic delineation (1.0M MPCA target; 959,000 reached in 2026 review) and preliminary 2027 targets 2,851,776 standalone MPCA ($261.29M). Comparing 2027 Food+MPCA (13.84M) to June 2025 Food alone (14.20M) omits June 2025's own 1.80M urgent MPCA.",
            "comparison_2026_2027_zh": "2026 年延续 CWG-FSL 分工（目标 100 万，实际触达 95.9 万），2027 初步单列 MPCA 目标为 285.2 万。若只把 2027 粮食加 MPCA（1,384 万）去比 2025 年 6 月纯粮食行（1,420 万），会漏计 2025 年 6 月同规则下已单列的 180 万紧急 MPC。",
            "audit_finding": "ASYMMETRIC_IF_2025_URGENT_MPC_OMITTED",
            "evidence_ids": "LOC-01; LOC-02; EXT-SDN-04; EXT-SDN-05; EXT-SDN-06",
        },
        {
            "country": "Sudan",
            "dimension_id": "DIM-6",
            "dimension_en": "6. IDPs, Returnees & In-Country vs. Regional Refugee Accounting",
            "dimension_zh": "6. IDP、归国者及境内/区域难民统计边界",
            "baseline_2025_en": "2025 FSL PiN/targets covered IDPs and residents inside Sudan while excluding hosted foreign refugees (tracked in Sudan HNRP 'Refugee Response': 900k full / 700k urgent) and Sudanese refugees in neighboring states (tracked in regional 'Sudan RRP': 4.82M across 7 countries, or 2.44M in 4 non-HRP countries).",
            "baseline_2025_zh": "2025 年 FSL 覆盖境内 IDP 与居民，不含苏丹境内接收的外国难民（单列于 Refugee Response：90 万/紧急 70 万）及逃往邻国的苏丹难民（单列于区域 Sudan RRP：7 国口径 482 万，4 国剔除 HRP 重叠口径 244 万）。",
            "comparison_2026_2027_en": "Preliminary 2027 HNRP PiN (34.25M) spans 8.6M IDPs, 22.7M non-displaced, and 3.2M returnees, keeping in-country 'Refugee Response' (721,370 targeted) and regional 'Sudan RRP' (5,343,865 targeted) in separate lines.",
            "comparison_2026_2027_zh": "2027 年苏丹 HNRP 需求（3,425 万）含 860 万 IDP、2,270 万非流离失所者与 320 万归国者，境内难民响应（目标 721,370）与区域 Sudan RRP（目标 5,343,865）继续保持分列。",
            "audit_finding": "REFUGEE_LINES_SEPARATE_CHECK_4_VS_7_COUNTRY_RRP_FOOTNOTE",
            "evidence_ids": "LOC-01; LOC-02; LOC-03; EXT-SDN-04; EXT-SDN-06",
        },
        {
            "country": "Sudan",
            "dimension_id": "DIM-7",
            "dimension_en": "7. Subnational Tables & Unobtained Primary Files Status",
            "dimension_zh": "7. 分州/分地方表与未取得原件的准确说明",
            "baseline_2025_en": "2025_6.xlsx contains national cluster totals only (no state/locality June 2025 urgent Food Security table); dynamic Power BI embeds on Plan 1220 and WFP Tableau embeds on fscluster.org do not expose static downloadable subnational CSVs in this read-only audit.",
            "baseline_2025_zh": "2025_6.xlsx 仅含全国集群汇总数，未附分州紧急优先粮食表；Plan 1220 与 fscluster.org 嵌入的动态看板在本次只读核查中未取得静态分地区底层下载表。",
            "comparison_2026_2027_en": "On humanitarianaction.info/plan/1716 (20-Dec-2026), the 2027 Sudan HNRP header reads 'Unpublished', and direct fetches to data.humdata.org and reliefweb.int were restricted in this environment. Accordingly, this investigation did not obtain 2027 state/locality target tables (portal status or access limits are not equated with global non-publication).",
            "comparison_2026_2027_zh": "humanitarianaction.info/plan/1716 页面顶部标注“Unpublished”，且当前环境对 HDX 与 ReliefWeb 直连受限；故仅如实说明“本次调查未取得 2027 年完整国别原件及分州/分地方目标表”（不将计划页未发布标签或环境受限等同于全球未公开）。",
            "audit_finding": "SUBNATIONAL_COMPARISON_NOT_OBTAINED_IN_THIS_AUDIT",
            "evidence_ids": "LOC-01; LOC-02; EXT-SDN-01; EXT-SDN-06",
        },
        {
            "country": "Afghanistan",
            "dimension_id": "DIM-1",
            "dimension_en": "1. Seasonal IPC Phase 3+ Projections vs. Annual HNRP Sector PiN & Targets",
            "dimension_zh": "1. IPC 3+ 季节性急性饥饿估计与全年部门 PIN / 目标的定义区分",
            "baseline_2025_en": "In 2025 HNRP (Plan 1263), FSAC PiN was 14.8M and full target was 14.2M (14,199,016), with 10.5M urgently prioritized in June 2025 (2025_6.xlsx!C4:D4). In 2026 HNRP (Plan 1502), Nov 2025–Mar 2026 lean-season IPC Phase 3+ was 17.4M (incl. 4.7M Phase 4), with 11.9M targeted for food and 6.7M for emergency agriculture.",
            "baseline_2025_zh": "2025 年阿富汗 FSAC 需求 PIN 为 1,480 万，全年目标 1,420 万，6 月紧急优先 1,050 万；2026 年冬春青黄不接期（2025 年 11 月–2026 年 3 月）IPC 3+ 预计 1,740 万（含 4 级 470 万），FSAC 设定 1,190 万口粮目标与 670 万应急农业目标。",
            "comparison_2026_2027_en": "GHO 2027 Afghanistan (7 Dec 2026) & UNOCHA 2027 Summary (14 Dec 2026) report 19.2M projected in IPC Phase 3+ (incl. 5M emergency hunger), alongside preliminary 2027 HNRP PIN of 16.26M and Food Security PIN of 13.57M (targeted 7.97M; prioritized 5.77M). Because seasonal IPC estimates and annual shock-based HNRP PiN/targets have distinct definitions, they CANNOT be subtracted to count 'excluded' people.",
            "comparison_2026_2027_zh": "2027 年 GHO 章节与 OCHA 摘要一方面报告预计 IPC 3+ 急性粮食不安全达 1,920 万（含 500 万紧急饥饿），另一方面给出初步人道总 PIN 1,626 万、粮食安全 PIN 1,357 万、目标 797 万（优先 577 万）。季节性 IPC 估计与全年冲击导向人道 PIN/目标各有独立统计定义，严禁将两者相减指认“被排除人群”。",
            "audit_finding": "DISTINCT_INDICATORS_NO_SUBTRACTION_BETWEEN_IPC_AND_PIN",
            "evidence_ids": "LOC-01; LOC-02; EXT-AFG-01; EXT-AFG-02; EXT-AFG-04; EXT-AFG-05",
        },
        {
            "country": "Afghanistan",
            "dimension_id": "DIM-2",
            "dimension_en": "2. Documented Strategic-Objective & Response-Boundary Scope",
            "dimension_zh": "2. 官方文件明确记载的战略目标与响应边界调整",
            "baseline_2025_en": "April/June 2025 reprioritization trimmed 78 of 96 budgeted activities across the 2025 HNRP as an urgent Severity 4 & 5 subset without overriding the comprehensive 2025 HNRP (which included CO5 emergency agriculture packages alongside lean-season and shock food rations).",
            "baseline_2025_zh": "2025 年 4–6 月紧急重排调减了 96 项预算活动中的 78 项作为优先执行子集，但保留完整 2025 HNRP 效力（FSAC 同时涵盖口粮响应与 CO5 应急农业支持）。",
            "comparison_2026_2027_en": "OCHA explicitly documents that 2027's lower PIN/targets do NOT reflect improved conditions, but reflect both changes in needs and a 'narrower, shock-based humanitarian scope' focusing on SO1 (life-saving) and SO2 (protection) while limiting SO3 (essential services & resilience) for transition toward UNSFA—without quantifying how much of the target change comes from each factor.",
            "comparison_2026_2027_zh": "OCHA 明文说明 2027 年数字下降“并不反映人道状况改善”，而是同时反映需求变化与“更窄的冲击导向人道范围”（聚焦 SO1 救生与 SO2 保护、限制 SO3 基本服务与韧性建设以向 UNSFA 过渡），但官方文件未量化各因素对差额的具体贡献比例，不可将单一政策或分母变化写成全部原因。",
            "audit_finding": "SCOPE_NARROWED_IN_OFFICIAL_TEXT_MULTI_FACTOR_CAUSATION",
            "evidence_ids": "EXT-AFG-01; EXT-AFG-02; EXT-AFG-03; EXT-AFG-04",
        },
        {
            "country": "Afghanistan",
            "dimension_id": "DIM-3",
            "dimension_en": "3. District Prioritization & Geographic Targeting Rules",
            "dimension_zh": "3. 县级优先划定与地理瞄准规则",
            "baseline_2025_en": "UNOCHA's 23 April 2025 Urgently Prioritized HNRP brief documents that clusters designated 145 out of Afghanistan's 401 districts as priority areas for the mid-2025 urgent prioritization.",
            "baseline_2025_zh": "UNOCHA 2025 年 4 月 23 日紧急优先简报明确记载：2025 年中紧急优先在阿富汗 401 个县中指定了 145 个优先县。",
            "comparison_2026_2027_en": "In 2026 (Plan 1502), targeting anchored on 86 Severity-4 districts, ~300 Severity-3 districts, and sudden-onset pockets in Severity-2 districts. For 2027 (Plan 1703), OCHA describes prioritizing Severity-4 districts and localized returnee/IDP pockets plus targeted aid in Severity-3 districts, without a district list obtained in this audit.",
            "comparison_2026_2027_zh": "2026 年地理框架为 86 个 4 级县、约 300 个 3 级县及 2 级县突发受灾点；2027 年 GHO 章节表述为优先严重度 4 级县及归国者/IDP 局部重灾点并在 3 级县保留定向援助，本次核查未取得 2027 具体分县清单。",
            "audit_finding": "DISTRICT_PRIORITIZATION_RULES_DIFFER_LIST_UNOBTAINED",
            "evidence_ids": "EXT-AFG-01; EXT-AFG-03; EXT-AFG-05",
        },
        {
            "country": "Afghanistan",
            "dimension_id": "DIM-4",
            "dimension_en": "4. Ration Duration, Seasonality & Returnee / Refugee Lines",
            "dimension_zh": "4. 口粮发放月数、季节窗口与归国者/难民单列行变化",
            "baseline_2025_en": "2025 FSAC covered Conflict IDPs (3 months), cross-border returnees (4 months), Pakistani refugees (6 months), disaster-affected (2 months), and IPC 3 & 4 winter lean-season food (6 months at 50% ration); 2025_6.xlsx also carried a standalone in-country 'Refugee Response' row (35,000 targeted / 35,000 urgent).",
            "baseline_2025_zh": "2025 年 FSAC 按人群设定 2 至 6 个月不等的季节/冲击口粮期（冬春青黄不接期为 6 个月）；2025_6.xlsx 另单列境内 Refugee Response 行（3.5 万人）。",
            "comparison_2026_2027_en": "In 2026 FSAC, winter lean-season households were planned for 6 months (50% ration), summer hotspots for 3 months (50% ration), and undocumented returnees for 1 month (100% ration) amid 6.7M–6.8M cumulative returns since Sep 2023. In 2027_0.xlsx, Afghanistan has no standalone in-country 'Refugee Response' row.",
            "comparison_2026_2027_zh": "2026 年 FSAC 将冬季口粮（6 个月半量）、夏季热点（3 个月半量）与无证归国者（1 个月全量）分层设计；2027_0.xlsx 中阿富汗不再单列境内 Refugee Response 行，2027 具体口粮月数细则未在 GHO 摘要页披露。",
            "audit_finding": "DURATION_TIERS_AND_CLUSTER_LINES_NOT_UNIFORM",
            "evidence_ids": "LOC-01; LOC-02; EXT-AFG-01; EXT-AFG-02; EXT-AFG-04; EXT-AFG-05",
        },
        {
            "country": "Afghanistan",
            "dimension_id": "DIM-5",
            "dimension_en": "5. Standalone MPCA vs. Sectoral Cash & Voucher Assistance (CVA)",
            "dimension_zh": "5. 单列多用途现金（MPCA）与部门内现金（CVA）",
            "baseline_2025_en": "2025_6.xlsx contains no standalone Multi-Purpose Cash row for Afghanistan, while FSAC delivered food/cash responses inside its own cluster target.",
            "baseline_2025_zh": "2025_6.xlsx 中阿富汗无单列多用途现金（MPC）行，食物现金响应包含在 FSAC 集群内部。",
            "comparison_2026_2027_en": "2026 HNRP CVA Overview documents that ~50% of FSAC assistance is delivered via CVA (accounting for 66% / $262M of Afghanistan's ~$400M total planned CVA), whereas standalone MPC is <4% ($15M for 688,300 people in 2026; $24.17M for 412,657 people in 2027_0.xlsx!R5) and permits limited intentional overlaps in high-severity emergencies.",
            "comparison_2026_2027_zh": "2026 年 HNRP 现金章节证实 FSAC 约 50% 通过现金券发放（占全阿富汗计划现金总额的 66% / 2.62 亿美元），而单列 MPC 不足 4%（2027_0.xlsx 单列 412,657 人 / 2,417 万美元）且在重灾区允许有限叠加。",
            "audit_finding": "SECTORAL_CVA_DOMINATES_STANDALONE_MPCA_ASYMMETRIC",
            "evidence_ids": "LOC-01; LOC-02; EXT-AFG-01; EXT-AFG-05",
        },
        {
            "country": "Afghanistan",
            "dimension_id": "DIM-6",
            "dimension_en": "6. Annual vs. Partial-Year Reach & Targets vs. Actual Delivery",
            "dimension_zh": "6. 全年累计与部分年度触达不可直接比较、目标不等于实际获援",
            "baseline_2025_en": "Completed full-year 2025 (Jan–Dec 2025): FSAC targeted 14.2M full / 10.5M June urgent and reached 10.5M unique individuals (73.9% of full target) while receiving $208.1M (19.1% of $1.09B requirements).",
            "baseline_2025_zh": "2025 完整年度（1–12 月）：FSAC 全年目标 1,420 万（6 月紧急 1,050 万），在资金到位仅 19.1%（2.081 亿美元）下全年去重触达 1,050 万人。",
            "comparison_2026_2027_en": "Partial-year 2026 (as of 30 Sep 2026, before the Nov–Dec winter lean-season peak): GHO 2027 reports 5.1M reached with food assistance and notes two rounds in June–Oct 2026 for 1.6M people were suspended due to 33% HNRP funding. Because Jan–Sep (9 months) and Jan–Dec (12 months) cover different windows, they must NOT be compared to assert a year-on-year reach decline.",
            "comparison_2026_2027_zh": "2026 部分年度（截至 9 月 30 日，尚未进入 11–12 月冬季发放高峰）：GHO 2027 记录前 9 个月口粮触达 510 万人，且 6–10 月有 160 万人的两轮口粮因缺资暂停。由于 9 个月阶段累计与 12 个月全年累计观测期不同，严禁将两者直接对比断言年度触达下滑。",
            "audit_finding": "DO_NOT_COMPARE_FULL_YEAR_WITH_PARTIAL_YEAR_REACH",
            "evidence_ids": "LOC-03; EXT-AFG-01; EXT-AFG-04",
        },
        {
            "country": "Afghanistan",
            "dimension_id": "DIM-7",
            "dimension_en": "7. Subnational Tables & Unobtained Primary Files Status",
            "dimension_zh": "7. 分省表与未取得原件的准确说明",
            "baseline_2025_en": "2025_6.xlsx reports national cluster totals only (no provincial June 2025 urgent Food Security breakdown).",
            "baseline_2025_zh": "2025_6.xlsx 仅报告全国集群总数，无分省 6 月紧急优先粮食目标表。",
            "comparison_2026_2027_en": "On humanitarianaction.info/plan/1703 (17-Dec-2026), the 2027 Afghanistan HNRP header reads 'Unpublished' (preliminary GHO figures as of 25/30 Nov 2026), and direct fetches to data.humdata.org and reliefweb.int were restricted in this environment. This investigation did not obtain 2027 provincial target tables (without equating portal labels or access limits to global non-publication).",
            "comparison_2026_2027_zh": "humanitarianaction.info/plan/1703 顶部显示“Unpublished”（数据为截至 2026 年 11 月底的初步数），且本环境对 HDX 与 ReliefWeb 直连受限；仅如实说明本次调查未取得 2027 分省目标表与正式国别全文，不等同于全球未公开。",
            "audit_finding": "SUBNATIONAL_COMPARISON_NOT_OBTAINED_IN_THIS_AUDIT",
            "evidence_ids": "LOC-01; LOC-02; EXT-AFG-01",
        },
    ]


def build_edition_differences(extracted: Dict[str, Any]) -> List[Dict[str, str]]:
    """
    Neutral side-by-side catalog of metric-definition, scope, and edition differences
    between official OCHA webpages and official GHO Excel workbooks (zero 'official error' claims).
    """
    afg = extracted["afghanistan"]
    sdn = extracted["sudan"]
    return [
        {
            "diff_id": "DIF-01",
            "country": "Sudan",
            "topic_en": "2025 Food Security Cumulative Cluster Reach (17.6M / 107%) vs. Regular Monthly Food Assistance (3.5M of 10M)",
            "topic_zh": "苏丹 2025 年粮农集群全年累计触达（1,760 万 / 107%）与经常性月度食物援助（1,000 万中 350 万）的指标口径差异",
            "workbook_or_table_a_ref": "https://humanitarianaction.info/plan/1220/population (12-Dec-2026) & 2025_6.xlsx!C179:D179",
            "workbook_or_table_a_val": "FSL Cluster Targeted = 16.5M (exact 16,459,354; June urgent 14,200,000) | Cumulative 2025 Reached = 17.6M (107%)",
            "webpage_or_table_b_ref": "https://humanitarianaction.info/plan/1514/article/sudan-4 & GHO 2026 'Under fire and under pressure' (08-Dec-2025, Ref. 4 Jan–Nov 2025)",
            "webpage_or_table_b_val": "'Only 3.5 million people severely and extreme food insecure, out of 10 million, are receiving regular monthly food assistance across Sudan.'",
            "neutral_explanation_en": "Different statistical objects, denominators, and modalities: 17.6M/107% is full-year cumulative reach across both food distributions (max per org per locality) and seasonal seeds/livestock/vet support against the 16.5M cluster target; 3.5M/10M refers specifically to regular monthly food assistance within the ~10M severe/extreme food-insecure population (FSL Levels 4–5 = 10.20M).",
            "neutral_explanation_zh": "统计对象、分母与援助类型均不同：1,760 万（107%）是全年合并口粮（机构×地方单月峰值）与种子/兽医服务的至少一次累计触达（分母为 1,650 万集群目标）；350 万/1,000 万专指严重和极端粮食不安全群体（FSL 4–5 级约 1,020 万）中正在获得经常性月度口粮的人数。",
        },
        {
            "diff_id": "DIF-02",
            "country": "Sudan",
            "topic_en": "2025 Plan-Level People Reached Across Two Tables on Plan 1220 Population Page & 2025_0.xlsx (20.9M vs. 17.1M)",
            "topic_zh": "苏丹 2025 全计划总触达人数在 2025_0.xlsx / 页面顶部 KPI（2,090 万）与同页底部历年演进表（1,710 万）的数值差异",
            "workbook_or_table_a_ref": "2025_0.xlsx!'2025 December data'!E21:F21 (08-Jan-2026, comment E21) & Plan 1220 /population Top KPI",
            "workbook_or_table_a_val": f"Estimated Reach / Top KPI People reached = {sdn['plan_2025_est_reach_25_0']:,} (99.8% of {sdn['plan_2025_targeted']:,})",
            "webpage_or_table_b_ref": "https://humanitarianaction.info/plan/1220/population (12-Dec-2026) bottom 'Evolution of the humanitarian response' table",
            "webpage_or_table_b_val": "2025 HNRP People reached = 17.1M (82% of 20.9M targeted)",
            "neutral_explanation_en": "Both figures appear on official OCHA outputs for 2025 Sudan HNRP without an inline footnote specifying the aggregation difference between the 20.9M headline estimate and the 17.1M Evolution-table series (e.g., inter-cluster deduplication or cut-off vintage); both are displayed side-by-side without inferring which supersedes the other.",
            "neutral_explanation_zh": "两组数字同时见于 OCHA 官方页面与年末工作簿，页面未附注释说明顶部总计（2,090 万）与底部历年序列（1,710 万）在跨部门去重或汇总时点上的具体差别，按规范并列展示、不作主观定性。",
        },
        {
            "diff_id": "DIF-03",
            "country": "Afghanistan",
            "topic_en": "2025 Plan-Level Reach Metrics: Estimated Reach (18.1M) vs. Overall Reached (17.1M) vs. Core Reached (4.0M)",
            "topic_zh": "阿富汗 2025 全计划触达指标：年末估计触达（1,810 万）、总触达（1,710 万）与核心触达（400 万）的口径区分",
            "workbook_or_table_a_ref": "2025_0.xlsx!'2025 December data'!E2:F2 (08-Jan-2026, comment E2: start of plan to 31/12/2025)",
            "workbook_or_table_a_val": f"Estimated Reach = {afg['plan_2025_est_reach_25_0']:,} (107.8% of {afg['plan_2025_targeted']:,})",
            "webpage_or_table_b_ref": "https://humanitarianaction.info/plan/1263/population (06-Dec-2026) Top KPI definitions & Evolution table",
            "webpage_or_table_b_val": "Top KPI: Overall reached = 17.1 million (102%), Core reached = 4 million | Evolution table column 'People reached': 4.0M (24%)",
            "neutral_explanation_en": "Plan 1263 explicitly defines two distinct reach metrics: 'Overall reached' (unique people reached by >=1 response activity: 17.1M, vs the earlier Jan 2026 Estimated Reach of 18.1M in 2025_0.xlsx) and 'Core reached' (unique people reached through high-impact sectoral core activities: 4.0M, which populates the 2024–2025 rows of the Evolution table).",
            "neutral_explanation_zh": "Plan 1263 页面明确定义了两套不同指标：“Overall reached 总触达”（至少获一项响应活动的唯一人数：1,710 万，对应 2026 年 1 月工作簿早期估计值 1,810 万）与“Core reached 核心触达”（通过高影响核心活动触达的唯一人数：400 万，用于该页底部演进表 2024–2025 行）。",
        },
        {
            "diff_id": "DIF-04",
            "country": "Sudan",
            "topic_en": "2025 Sudan Regional Refugee Response Plan (RRP): 4-Country Non-HRP-Overlap Scope (2.44M) vs. 7-Country Full RRP Scope (4.82M / 4.15M)",
            "topic_zh": "2025 苏丹区域难民响应计划（RRP）：4 国剔除重叠口径（244 万）与 7 国完整口径（482 万 / 优先 415 万）的并置差异",
            "workbook_or_table_a_ref": "2025_0.xlsx!C38:D38 (XML comment C38) & 2025_6.xlsx!'Refugee & migrant plans'!D7:F7",
            "workbook_or_table_a_val": "2025_0!D38 (4 countries: ETH, EGY, LBY, UGA; excludes CAR, TCD, SSD): 2,437,813 | 2025_6!'Refugee & migrant plans'!D7:F7 (full RRP): 4,821,320 targeted -> 4,147,262 reprioritized",
            "webpage_or_table_b_ref": "2026_1.xlsx!'2025 plans'!C43:E43 (04-Dec-2025)",
            "webpage_or_table_b_val": f"Row 43 'Sudan ^RRP^': People targeted = {sdn['rrp_2025_col_d_26_1']:,} | People prioritized = {sdn['rrp_2025_col_e_26_1']:,}",
            "neutral_explanation_en": "Cell C38's XML comment in 2025_0.xlsx explains that GHO global summary tables exclude CAR, Chad, and South Sudan from Sudan RRP (leaving 2,437,813) to avoid double counting with those countries' own HRPs, whereas standalone RRP reprioritization tables include all host countries (4,147,262 prioritized out of 4,821,320). In 2026_1.xlsx!'2025 plans'!R43, those two different geographic scopes appear side-by-side in columns D and E.",
            "neutral_explanation_zh": "2025_0.xlsx 的 C38 批注阐明：GHO 全球汇总表为避免与中非、乍得、南苏丹本国 HRP 重复计算，仅纳入其余 4 国（2,437,813）；而独立区域难民表涵盖全部邻国（4,821,320 目标 → 4,147,262 紧急优先）。2026_1.xlsx 第 43 行在相邻两列分别引用了上述两种不同地理范围的数字。",
        },
        {
            "diff_id": "DIF-05",
            "country": "Afghanistan",
            "topic_en": "2027 Preliminary 'Extreme / Most Severe Needs' & Returnee Counts Across Dec 7, Dec 13 & Dec 14 Releases",
            "topic_zh": "阿富汗 2027 初步发布版次间（12 月 7 日、13 日与 14 日）极重度需求人数与归国人数微差",
            "workbook_or_table_a_ref": "2027_0.xlsx!'2027 plans'!C2:E2 (13-Dec-2026) & gho-2027-afghanistan (07-Dec-2026, data cutoff 25/30 Nov 2026)",
            "workbook_or_table_a_val": f"PIN = {afg['plan_2027_pin']:,} | Targeted = {afg['plan_2027_targeted']:,} | Prioritized = {afg['plan_2027_prioritized']:,} (text: 7.3M in extreme/severe need; 6.7M returnees since Sep 2023, 1.4M in 2026)",
            "webpage_or_table_b_ref": "https://www.unocha.org/publications/report/afghanistan/afghanistan-humanitarian-needs-and-response-plan-2027-summary (14-Dec-2026)",
            "webpage_or_table_b_val": "Text: 16.3M PiN, 10.1M targeted, 7.3M prioritized, '7.5 million people are facing the most severe and life-threatening needs', 6.8M returnees since Sep 2023 (1.5M in 2026)",
            "neutral_explanation_en": "Reflects different cut-off dates between the late-November 2026 preliminary GHO snapshot (published 7 Dec 2026) and OCHA Afghanistan's 14 Dec 2026 summary brief.",
            "neutral_explanation_zh": "反映 2026 年 11 月底初步快照（12 月 7 日发布）与 12 月 14 日 OCHA 阿富汗摘要简报之间不同的统计截至时点。",
        },
        {
            "diff_id": "DIF-06",
            "country": "Afghanistan",
            "topic_en": "2027 Food Security + Nutrition Financial Requirements: Reference Base Year 2026 (+3.4%) vs. Reference Base Year 2025 (-15.2% / -38.2%)",
            "topic_zh": "阿富汗 2027 粮食与营养资金需求：以 2026 年为基期（+3.4%）与以 2025 年为基期（-15.2% / -38.2%）的基准差异",
            "workbook_or_table_a_ref": "2025_6.xlsx!F4:G4 & F6:G6 vs. 2027_0.xlsx!'2027 plans - sector or cluster '!F3 & F6",
            "workbook_or_table_a_val": f"Food Security requirements: 2025 full ${afg['food_2025_req_usd']:,} | June 2025 urgent ${afg['food_2025_urgent_req_usd']:,} | 2027 preliminary ${afg['food_2027_req_usd']:,} (Nutrition 2027: ${afg['nutrition_2027_req_usd']:,})",
            "webpage_or_table_b_ref": "https://humanitarianaction.info/plan/1703/article/gho-2027-afghanistan (07-Dec-2026) & Plan 1502 (28-Jan-2026)",
            "webpage_or_table_b_val": "'Food Security and Agriculture and Nutrition requirements increased by approximately 3 per cent, despite lower targets, reflecting higher assistance and delivery costs' (2026 FSAC $651M + Nutrition $298M = $949M -> 2027 $672.96M + $308.30M = $981.26M, +3.40%)",
            "neutral_explanation_en": "The GHO 2027 narrative compares 2027 requirements against 2026 HNRP requirements (+3.4% combined due to higher delivery/procurement costs), whereas comparing 2027 directly against 2025 full or June 2025 urgent tables uses a pre-2026 base year.",
            "neutral_explanation_zh": "GHO 2027 网页叙述系对比相邻的 2026 年 HNRP 预算（合计 +3.40%，反映通胀、边境关闭与物流成本上升），而直接对比 2025 年全年表或 6 月紧急表则跨越了 2026 年基期调整。",
        },
    ]


def build_country_comparison(extracted: Dict[str, Any]) -> List[Dict[str, Any]]:
    sdn = extracted["sudan"]
    afg = extracted["afghanistan"]
    return [
        {
            "country": "Sudan",
            "country_zh": "苏丹",
            "primary_question_verdict": "NO_107PCT_ANNUAL_REACH_DOES_NOT_PROVE_MONTHLY_FOOD",
            "in_table_2025_vs_2027_status": "IN_TABLE_REFERENCE_ONLY_NOT_LIKE_FOR_LIKE_CUT",
            "badge_en": "107% Annual Reach ≠ Monthly Food; 2025 vs. 2027 Is In-Table Reference Only",
            "badge_zh": "107% 年度累计触达 ≠ 每月获粮；2025 与 2027 仅作表内对照、非同口径削减",
            "subnational_status_en": "Not obtained in this investigation (Plan 1716 header reads 'Unpublished'; HDX/ReliefWeb direct fetches restricted in environment; not equated to global non-publication).",
            "subnational_status_zh": "本次调查未取得分州/分地方同口径目标表与 2027 完整原件（Plan 1716 页面状态为 Unpublished，环境对 HDX/ReliefWeb 直连受限；不将此等同于全球未公开）。",
            "food_2025_full": sdn["food_2025_targeted"],
            "food_2025_june_urgent": sdn["food_2025_urgent"],
            "food_2025_annual_cum_reach": 17600000,
            "food_2026_targeted": 11400000,
            "food_2027_pin": sdn["food_2027_pin"],
            "food_2027_targeted": sdn["food_2027_targeted"],
            "food_2027_prioritized": sdn["food_2027_prioritized"],
            "mpca_2025_june_urgent": sdn["mpc_2025_urgent"],
            "mpca_2027_targeted": sdn["mpca_2027_targeted"],
            "food_plus_100pct_mpca_2027": sdn["food_plus_100pct_mpca_2027"],
            "in_table_diff_food_only": sdn["in_table_diff_food_only_vs_2025_urgent"],
            "in_table_diff_food_plus_mpca": sdn["in_table_diff_food_plus_mpca_vs_2025_urgent"],
            "core_finding_en": "Sudan's 2025 FSL cumulative reach of 17.6M (107% of its 16.5M target) counts anyone reached at least once across emergency food (max per org per locality) and seasonal seeds/livestock/vet support; per OCHA's Glossary, it 'says little about how long and how well' needs are covered. Separately, OCHA's GHO 2026 reports state 3.5M of 10M severely/extremely food-insecure people were receiving regular monthly food assistance, and WFP's 2025 ACR reports 12.1M annual unique beneficiaries (9.9M SO1 emergency food) alongside a 4.0M average monthly reach. Meanwhile, June 2025 urgent FSL (14.20M, from a 2025 plan bundling ~15.1M agricultural livelihoods and ~8.4M emergency food, alongside 1.80M urgent MPC) and preliminary 2027 Food Security (10.99M + 2.85M MPCA = 13.84M, after 2026 shifted livelihoods to development frameworks while overall HNRP targets rose to 23.27M and Severity 4–5 prioritized targets reached 18.16M) are in-table references across different scopes, not a like-for-like cut.",
            "core_finding_zh": "苏丹 2025 年 FSL 累计触达 1,760 万人（达 1,650 万目标的 107%）统计的是全年跨食物发放（取机构×地方单月峰值）与季节性种子/畜牧/兽医服务收到过至少一次援助的人群；按 OCHA 官方术语表，该指标不能说明援助持续时长。OCHA 2025 年 12 月报告另行记录 1,000 万严重及极端粮食不安全人口中有 350 万人正在获得经常性月度食物援助；WFP 2025 年报亦显示全年去重受援 1,210 万（应急食物 990 万）对应月均触达 400 万。同时，2025 年 6 月紧急优先粮食目标（1,420 万，源自含约 1,510 万农业生计与约 840 万应急食物的 2025 计划，且当年另有 180 万紧急单列 MPC）与 2027 初步数字（粮食 1,099 万 + MPCA 285 万 = 1,384 万，处于 2026 起将生计支持转入发展框架后的新边界下，且全国 HNRP 总目标为 2,327 万、4–5 级优先 1,816 万）仅能作跨期表内对照，非同口径削减。",
            "strongest_counterexample_en": "Within WFP Sudan's own audited 2025 operations (01 Jan–31 Dec 2025, ACR SD02), assisting 12,064,333 unique deduplicated individuals during the year (including 9.9M with life-saving SO1 emergency food) corresponded to an average monthly reach of 4 million people per month—demonstrating within a single agency and complete year why high annual unique reach does not mean continuous monthly rations for every beneficiary.",
            "strongest_counterexample_zh": "在世粮署（WFP）苏丹 2025 年完整年度报告（SD02，2025-01-01 至 2025-12-31）同一机构与同一时段内，全年去重援助总人数达 12,064,333 人（其中 SO1 救生应急食物援助 990 万人），而同年“月均触达”为每月 400 万人——无需跨表推算即可直接证明：年度去重累计高触达不等于受援者每月都能领到口粮。",
            "guardrails_en": "Present 17.6M (107%), 3.5M/10M, and WFP 12.1M annual vs 4.0M/month strictly as indicator-definition contrasts—never subtract them to claim an 'unassisted gap', 'shrinkage rate', or 'false reporting'; never subtract PiN minus Targeted as 'excluded individuals'; never report 2025-June vs 2027 target differences as a like-for-like cut or reduction in people actually assisted.",
            "guardrails_zh": "1,760 万（107%）、1,000 万中 350 万与 WFP 年去重 1,210 万/月均 400 万仅作指标释义对照，严禁相减计算“未获援落差”“覆盖缩水率”或控诉虚报；严禁将 PIN 减目标人数写成“被排除的个人数量”；严禁将 2025 年 6 月与 2027 初步目标差额报道为同口径削减或实际获援人数减少。",
        },
        {
            "country": "Afghanistan",
            "country_zh": "阿富汗",
            "primary_question_verdict": "IN_TABLE_REFERENCE_ONLY_DISTINCT_SCOPE_AND_PRELIMINARY_2027",
            "in_table_2025_vs_2027_status": "IN_TABLE_REFERENCE_ONLY_NOT_LIKE_FOR_LIKE_CUT",
            "badge_en": "2025 Urgent vs. 2027 Preliminary Is In-Table Reference Only (Not Like-for-Like)",
            "badge_zh": "2025 期中紧急目标与 2027 初步目标仅作表内对照（非同口径削减）",
            "subnational_status_en": "Not obtained in this investigation (Plan 1703 header reads 'Unpublished' with preliminary figures as of 25/30 Nov 2026; HDX/ReliefWeb direct fetches restricted; not equated to global non-publication).",
            "subnational_status_zh": "本次调查未取得分省同口径目标表与 2027 完整原件（Plan 1703 页面状态为 Unpublished，数据截至 2026 年 11 月底；不将此等同于全球未公开）。",
            "food_2025_full": afg["food_2025_targeted"],
            "food_2025_june_urgent": afg["food_2025_urgent"],
            "food_2025_annual_cum_reach": 10500000,
            "food_2026_targeted": 11900000,
            "food_2027_pin": afg["food_2027_pin"],
            "food_2027_targeted": afg["food_2027_targeted"],
            "food_2027_prioritized": afg["food_2027_prioritized"],
            "mpca_2025_june_urgent": "",
            "mpca_2027_targeted": afg["mpca_2027_targeted"],
            "food_plus_100pct_mpca_2027": afg["food_plus_100pct_mpca_2027"],
            "in_table_diff_food_only": afg["in_table_diff_food_only_vs_2025_urgent"],
            "in_table_diff_food_plus_mpca": afg["in_table_diff_food_plus_mpca_vs_2025_urgent"],
            "core_finding_en": "In OCHA's preliminary 2027 GHO records (as of 25/30 Nov 2026), Afghanistan's projected acute food insecurity stands at 19.2M in IPC Phase 3+ (incl. 5M in Emergency), while annual HNRP PiN is 16.26M and Food Security PiN is 13.57M (targeting 7.97M, plus 0.41M standalone MPCA = 8.38M, compared in-table with 10.50M June 2025 urgent Food Security across 145 of 401 districts). OCHA explicitly notes that lower 2027 PiN/targets do not reflect improved conditions, but reflect both changes in needs and a narrower, shock-based scope focusing on SO1 and SO2 while limiting SO3 (essential services & resilience) for gradual transition to UNSFA. Seasonal IPC estimates, annual sector PiN, targets, and reach have distinct definitions and cannot be subtracted to identify excluded populations or assign single-cause explanations.",
            "core_finding_zh": "在截至 2026 年 11 月底的 2027 初步 GHO 记录中，阿富汗预计面临 IPC 3+ 急性粮食不安全的人口为 1,920 万（含 500 万紧急饥饿），而年度 HNRP 总需求 PIN 为 1,626 万、粮食安全 PIN 为 1,357 万、目标 797 万（另单列 41.3 万 MPCA，表内相加 838 万，表内对照 2025 年 6 月 145/401 优先县下的 1,050 万紧急粮食目标）。OCHA 明文说明 2027 需求与目标下降并不反映人道状况改善，而是同时反映需求变化与聚焦 SO1/SO2、限制 SO3（基本服务与韧性建设）以向 UNSFA 过渡的更窄冲击导向范围。IPC 季节性估计、年度部门 PIN、目标与实际触达各有独立定义，不可相减指认“被排除人群”，亦不可将单一因素写成全部差额原因。",
            "strongest_counterexample_en": "In completed full-year 2025 (Plan 1263 ge/7885), Afghanistan FSAC targeted 14.20M people ($1.09B ask), prioritized 10.50M urgently in June 2025, and reached 10.50M unique people over the year while receiving only $208.1M (19.1% of required funding)—showing that planned target ceilings, funded rations (capped at 50% lean-season rations for up to 6 months), and actual annual reach measure distinct dimensions.",
            "strongest_counterexample_zh": "在 2025 完整年度内（Plan 1263 ge/7885），阿富汗 FSAC 全年目标 1,420 万（资金需求 10.9 亿美元）、6 月紧急优先 1,050 万，最终在资金仅到位 19.1%（2.081 亿美元）的情况下全年去重触达 1,050 万人（按冬春最多 6 个月、50% 半量口粮等分层执行）——证明事前计划目标上限、资金到位深度与事后去重触达分属不同维度。",
            "guardrails_en": "Do NOT subtract IPC Phase 3+ (19.2M) minus Food Security PiN (13.57M) or Targeted (7.97M) to claim people were 'excluded or shifted to development'; do NOT attribute the entire difference solely to policy or population denominator changes; do NOT compare full-year 2025 reach (10.5M) with 9-month Jan–Sep 2026 reach (5.1M) to assert an annual decline; do NOT report 2025-June vs 2027 preliminary figures as a like-for-like cut or fewer people actually assisted.",
            "guardrails_zh": "严禁将 IPC 3+（1,920 万）减去粮食安全 PIN（1,357 万）或目标（797 万）来声称多少人“被排除或转入发展框架”；严禁把政策或人口分母变化写成造成全部差额的唯一原因；严禁拿 2025 全年累计触达（1,050 万）对比 2026 年前 9 个月阶段触达（510 万）断言下滑；严禁将 2025 年 6 月与 2027 初步数字报道为同口径削减或实际获援人数减少。",
        },
    ]


def write_csv(path: Path, rows: List[Dict[str, Any]]) -> None:
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow(r)


def write_source_directory_md(
    path: Path,
    catalog: List[Dict[str, str]],
    sudan_indicators: List[Dict[str, str]],
    checksums: List[Dict[str, Any]],
) -> None:
    lines = [
        "# ScopeCheck Official Source Directory & Indicator Definitions / 官方来源目录与指标原文定义",
        "",
        "All local OCHA workbooks were verified via SHA-256 checksums and parsed directly from XML without running formulas or macros. Every external official citation below was verified directly from full official webpages/reports (zero search-snippet-only claims).",
        "",
        "## 1. Sudan Core Reach & Continuity Indicator Definitions (13-Attribute Primary Audit)",
        "",
    ]
    for ind in sudan_indicators:
        lines.extend([
            f"### {ind['indicator_id']} — {ind['figure_label_en']}",
            f"- **中文指标名称**: {ind['figure_label_zh']}",
            f"- **Agency / 机构**: {ind['agency']}",
            f"- **Exact Title / 标题**: {ind['exact_title']}",
            f"- **Direct URL / 直接网址**: {ind['direct_url']}",
            f"- **Additional Official URLs / 关联官方网址**: {ind['secondary_urls']}",
            f"- **Section or Cell / 章节或单元格**: `{ind['section_or_cell']}`",
            f"- **Publication Date / 发布日期**: `{ind['publication_date']}`",
            f"- **Observation Window / 观测起止日**: `{ind['observation_start']}` to `{ind['observation_end']}`",
            f"- **Geographic Scope / 地理范围**: {ind['geographic_scope']}",
            f"- **Statistical Unit / 统计单位**: {ind['statistical_unit']}",
            f"- **Numerator / 分子**: {ind['numerator_definition_en']} / {ind['numerator_definition_zh']}",
            f"- **Denominator / 分母**: {ind['denominator_definition_en']} / {ind['denominator_definition_zh']}",
            f"- **Assistance Type / 援助类型**: {ind['assistance_types_en']} / {ind['assistance_types_zh']}",
            f"- **Includes Seeds & Agricultural Inputs / 是否含种子农资**: {ind['includes_seeds_agri']} / {ind['includes_seeds_agri_zh']}",
            f"- **Deduplication Method / 去重方式**: {ind['deduplication_method_en']} / {ind['deduplication_method_zh']}",
            f"- **Continuity Verbatim Definition / 持续性原文定义**: {ind['continuity_verbatim_en']}",
            f"- **持续性释义 (ZH)**: {ind['continuity_explanation_zh']}",
            f"- **Allowed Use & Guardrail / 适用边界**: {ind['allowed_use_en']} / {ind['allowed_use_zh']}",
            "",
        ])

    lines.extend([
        "## 2. Local Verified CC-BY 4.0 OCHA Workbooks (`sources.json`)",
        "",
        "| File | Official Label | Last Modified | License | SHA-256 | Verified |",
        "| --- | --- | --- | --- | --- | --- |",
    ])
    for item in checksums:
        lines.append(
            f"| `{item['local_file']}` | {item['official_label']} | `{item['last_modified']}` | {item['license']} | `{item['sha256'][:16]}...` | `{item['verified']}` |"
        )

    lines.extend([
        "",
        "## 3. Complete Verified Source Catalog (22 Records)",
        "",
    ])
    for s in catalog:
        lines.extend([
            f"### {s['source_id']} — {s['exact_title']}",
            f"- **Scope**: {s['country_scope']} ({s['source_type']})",
            f"- **Issuing Agency**: {s['issuing_agency']}",
            f"- **Publication Date**: `{s['publication_date']}` | **Validity Period**: `{s['validity_period']}`",
            f"- **Public URL**: {s['public_url']}",
            f"- **Locator**: `{s['locator_ref']}`",
            f"- **Redistribution Status**: {s['license_redistribution']}",
            f"- **Summary (EN)**: {s['paraphrase_en']}",
            f"- **摘要 (ZH)**: {s['paraphrase_zh']}",
            "",
        ])

    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    extracted = verify_and_extract_workbooks()
    sudan_indicators = build_sudan_indicators()
    catalog = build_source_catalog()
    matrix = build_coverage_matrix()
    differences = build_edition_differences(extracted)
    comparison = build_country_comparison(extracted)

    write_csv(BASE_DIR / "scopecheck_sudan_indicators.csv", sudan_indicators)
    write_csv(BASE_DIR / "scopecheck_source_catalog.csv", catalog)
    write_csv(BASE_DIR / "scopecheck_coverage_matrix.csv", matrix)
    write_csv(BASE_DIR / "scopecheck_conflicts.csv", differences)
    write_csv(BASE_DIR / "scopecheck_country_comparison.csv", comparison)
    write_source_directory_md(
        BASE_DIR / "SOURCE_DIRECTORY.md",
        catalog,
        sudan_indicators,
        extracted["checksum_audit"],
    )

    unanswered_questions = [
        {
            "id": "UNANS-01",
            "title_en": "How many individuals in Sudan received uninterrupted food rations every month across 2025?",
            "title_zh": "2025 年苏丹究竟有多少名重度饥饿个体连续 12 个月（或跨月不间断）领到了口粮？",
            "detail_en": "Unanswerable from public data. Public OCHA and FSL Cluster 5W dashboards track cross-sectional monthly partner outputs per locality (taking the single-month maximum per organization per locality for food), not a longitudinal household panel tracking the exact same individuals month after month. Monthly totals (such as WFP's 4.0M monthly average or OCHA's 3.5M receiving regular monthly food assistance) cannot be treated as a single unchanged cohort across all 12 months, nor subtracted from 17.6M.",
            "detail_zh": "现有公开数据无法回答。OCHA 与苏丹粮农集群的公开 5W 监测按“机构×地方”汇总各月截面产出（食物端取单月峰值封顶），不存在追踪同一自然人跨月连续领粮的公开纵向面板；无论是 WFP 的月均 400 万人还是 OCHA 报告的 350 万经常性月度获援人数，都不能直接等同于全年固定不变的同一批人，更不能与 1,760 万相减。",
        },
        {
            "id": "UNANS-02",
            "title_en": "What is the exact partner-level micro-formula behind '3.5 million out of 10 million receiving regular monthly food assistance'?",
            "title_zh": "“1,000 万中 350 万人正在获得经常性月度食物援助”背后的具体连续月数门槛与底层微观表是什么？",
            "detail_en": "OCHA's GHO 2026 articles (published 8 Dec 2025, covering Jan–Nov 2025 operational submissions) verify the verbatim English statement and denominator alignment (~10.20M in FSL Severity Levels 4 & 5), but do not publish a downloadable partner-by-locality worksheet defining how many consecutive monthly distributions qualify as 'regular monthly'.",
            "detail_zh": "OCHA GHO 2026 两篇正式报告（2025-12-08 发布，注释注明涵盖 2025 年 1–11 月国别集群上报数据）核实了该英文原文及分母对应关系（FSL 严重度 4+5 级约 1,020 万人），但未附定义“连续几个月算 regular monthly”的底层可下载分机构明细表。",
        },
        {
            "id": "UNANS-03",
            "title_en": "How much of the 2025-June vs. 2027-Preliminary target difference persists within identical subnational areas in Sudan or Afghanistan?",
            "title_zh": "苏丹和阿富汗 2025 年 6 月紧急优先目标与 2027 年初步目标在相同省/州/县内的可比差额是多少？",
            "detail_en": "Not obtained in this investigation. Neither 2025_6.xlsx nor 2027_0.xlsx contains subnational rows; on humanitarianaction.info (Plan 1716 & Plan 1703), the 2027 country plan headers currently read 'Unpublished', and direct fetches to data.humdata.org and reliefweb.int were restricted in this environment. Per editorial rules, subnational figures are never interpolated by population shares, and unobtained files are not equated to global non-publication.",
            "detail_zh": "本次调查未取得所需分地区同口径表。2025_6.xlsx 与 2027_0.xlsx 均为全国汇总表；humanitarianaction.info 上两国 2027 计划页顶部当前显示 Unpublished，且本环境对 HDX 与 ReliefWeb 直连受限。按编辑规范不作人口比例推算，亦不将“本次调查未取得”或计划页状态等同于全球未公开。",
        },
    ]

    payload = {
        "generated_by": "analyze_scopecheck.py",
        "audit_date": "2026-12-22",
        "headline_en": "Why Sudan’s 107% Annual Food Security & Livelihoods Reach (17.6M) Does Not Mean Monthly Food for All in Severe Need: An Official Indicator Audit",
        "headline_zh": "苏丹粮食安全与生计部门年度累计触达率达 107%（1,760 万人），为何不能证明重度饥饿人群每月都能领到食物：联合国官方指标口径核查",
        "extracted": extracted,
        "sudan_indicators": sudan_indicators,
        "unanswered_questions": unanswered_questions,
        "source_catalog": catalog,
        "coverage_matrix": matrix,
        "edition_differences": differences,
        "country_comparison": comparison,
    }
    (BASE_DIR / "scopecheck_data.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("OK: Generated revised scopecheck CSVs, SOURCE_DIRECTORY.md, and scopecheck_data.json")


if __name__ == "__main__":
    main()
