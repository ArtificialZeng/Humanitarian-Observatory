#!/usr/bin/env python3
"""Deterministically rebuild and verify AidAtlas eight-country tables and AidVolume.html.

Usage:
    python3 rebuild_aidatlas.py          # Verify CSVs and AidVolume.html parity
    python3 rebuild_aidatlas.py --write  # Rebuild country_decisions.csv and AidVolume.html
"""

from __future__ import annotations

import csv
import html as html_lib
import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

COUNTRY_ORDER = [
    "Afghanistan",
    "Syrian Arab Republic",
    "Ethiopia",
    "Yemen",
    "Somalia",
    "Democratic Republic of the Congo",
    "South Sudan",
    "Sudan",
]

EXPECTED_OPERATIONS = {
    "Afghanistan": "AF01",
    "Syrian Arab Republic": "SY03",
    "Ethiopia": "ET02",
    "Yemen": "YE02",
    "Somalia": "SO02",
    "Democratic Republic of the Congo": "CD02",
    "South Sudan": "SS02",
    "Sudan": "SD02",
}

STATUS_ZH = {
    "CONFIRMED": "已确认",
    "EXCLUDED": "可排除",
    "INSUFFICIENT_DATA": "资料不足",
}

STATUS_EN_LABEL = {
    "CONFIRMED": "Confirmed",
    "EXCLUDED": "Excluded",
    "INSUFFICIENT_DATA": "Insufficient Data",
}

ALLOWED_URL_PREFIXES = (
    "https://www.wfp.org/",
    "https://ja.wfp.org/",
    "https://zh.wfp.org/",
    "https://ko.wfp.org/",
    "https://api.spring.wfp.org/",
    "https://wfp.tind.io/",
)


def parse_opt_int(raw: str, value_type: str) -> int | None:
    txt = raw.strip()
    if txt == "":
        assert value_type == "not_extracted", (
            f"Blank value must have value_type='not_extracted', got {value_type!r}"
        )
        return None
    val = int(txt)
    assert val >= 0, f"Negative metric not permitted: {val}"
    if val == 0:
        assert value_type == "explicit_zero", (
            "Zero value is permitted ONLY when value_type='explicit_zero'"
        )
    else:
        assert value_type in ("exact", "narrative_approx"), (
            f"Unexpected value_type={value_type!r} for positive integer {val}"
        )
    return val


def compare_metric(
    v24: int | None,
    t24: str,
    v25: int | None,
    t25: str,
) -> tuple[str, str, str]:
    """Return (direction_code, delta_str, pct_str) under strict precision rules."""
    if v24 is None or v25 is None:
        return ("NOT_EXTRACTED", "", "")
    if t24 == "narrative_approx" or t25 == "narrative_approx":
        return ("APPROX_CLUE_ONLY", "", "")
    delta = v25 - v24
    if v24 == 0:
        if v25 > 0:
            return ("UP_FROM_EXPLICIT_ZERO", str(delta), "NA_FROM_EXPLICIT_ZERO")
        return ("FLAT_EXPLICIT_ZERO", "0", "0.00")
    pct = (delta / v24) * 100.0
    if delta > 0:
        return ("UP", str(delta), f"{pct:.2f}")
    if delta < 0:
        return ("DOWN", str(delta), f"{pct:.2f}")
    return ("FLAT", "0", "0.00")


def evaluate_q1(
    country: str,
    fb_dir: str,
    mt_dir: str,
    r24: dict[str, str],
    r25: dict[str, str],
) -> tuple[str, str, str]:
    """Evaluate Primary Question (Q1): In-kind food beneficiaries UP and distributed mt DOWN."""
    if mt_dir in ("UP", "FLAT"):
        pct = compare_metric(
            parse_opt_int(r24["actual_mt_distributed"], r24["mt_value_type"]),
            r24["mt_value_type"],
            parse_opt_int(r25["actual_mt_distributed"], r25["mt_value_type"]),
            r25["mt_value_type"],
        )[2]
        mt24, mt25 = int(r24["actual_mt_distributed"]), int(r25["actual_mt_distributed"])
        basis_en = (
            f"Excluded by primary food-transfer table: actual distributed food tonnage increased "
            f"from {mt24:,} mt (2024) to {mt25:,} mt (2025) (+{pct}%), ruling out a tonnage decrease."
        )
        basis_zh = (
            f"可由原表直接排除：实际发放粮食公吨数由 2024 年 {mt24:,} 公吨增至 2025 年 {mt25:,} 公吨"
            f"（+{pct}%），不满足“实际发粮吨数下降”。"
        )
        return ("EXCLUDED", basis_en, basis_zh)

    if fb_dir in ("DOWN", "FLAT"):
        fb24, fb25 = int(r24["actual_food_beneficiaries"]), int(r25["actual_food_beneficiaries"])
        mt24, mt25 = int(r24["actual_mt_distributed"]), int(r25["actual_mt_distributed"])
        fb_pct = ((fb25 - fb24) / fb24) * 100.0
        mt_pct = ((mt25 - mt24) / mt24) * 100.0
        basis_en = (
            f"Excluded by downloadable full ACR PDFs (p.6 & p.7): actual in-kind Food beneficiaries "
            f"decreased from {fb24:,} (2024) to {fb25:,} (2025) ({fb_pct:.2f}%) alongside distributed "
            f"tonnage ({mt24:,} -> {mt25:,} mt, {mt_pct:.2f}%)."
        )
        basis_zh = (
            f"可由完整版年报 PDF（第 6–7 页）直接排除：实际实物粮食受援人数由 2024 年 {fb24:,} 人降至 "
            f"2025 年 {fb25:,} 人（{fb_pct:.2f}%），与实际发粮吨数（{mt24:,} -> {mt25:,} 公吨，{mt_pct:.2f}%）同向双降。"
        )
        return ("EXCLUDED", basis_en, basis_zh)

    if fb_dir == "UP" and mt_dir == "DOWN":
        return (
            "CONFIRMED",
            "Confirmed by comparable two-year exact figures.",
            "由两年同口径精确数据确认。",
        )

    if country == "Sudan":
        reach24 = int(r24["all_modalities_reach"])
        mt25 = int(r25["actual_mt_distributed"])
        basis_en = (
            f"Insufficient data (unconfirmed != did not occur): 2025 narrative reports an approximate "
            f"'9 million' in-kind food recipients—higher than 2024 total deduplicated reach across all "
            f"modalities ({reach24:,}), offering an indicative clue of a possible headcount rise rather "
            f"than a deterministic proof without source-confirmed rounding rules—and 2024 distributed "
            f"food tonnage was not extracted (2025: {mt25:,} mt)."
        )
        basis_zh = (
            f"资料不足（无法确认不等于未发生）：2025 年报正文报道约 900 万实物受援者，高于 2024 年各类受援总人数"
            f"（{reach24:,} 人），在无明确舍入规则下仅可作可能上升的线索；且 2024 年实际发粮公吨数本次未提取到"
            f"（2025 年为 {mt25:,} 公吨）。"
        )
        return ("INSUFFICIENT_DATA", basis_en, basis_zh)

    mt24, mt25 = int(r24["actual_mt_distributed"]), int(r25["actual_mt_distributed"])
    mt_pct = ((mt25 - mt24) / mt24) * 100.0
    basis_en = (
        f"Insufficient data (unconfirmed != did not occur): actual distributed food tonnage decreased "
        f"from {mt24:,} mt to {mt25:,} mt ({mt_pct:.2f}%), while comparable modality-specific in-kind "
        f"Food beneficiary counts for 2024 and 2025 were not extracted."
    )
    basis_zh = (
        f"资料不足（无法确认不等于未发生）：实际发粮公吨数由 {mt24:,} 公吨降至 {mt25:,} 公吨（{mt_pct:.2f}%），"
        f"但本次未提取到 2024 与 2025 两年完整可比的分方式实物受援人数。"
    )
    return ("INSUFFICIENT_DATA", basis_en, basis_zh)


def evaluate_q2(
    country: str,
    reach_dir: str,
    mt_dir: str,
    cash_dir: str,
    voucher_dir: str,
    r24: dict[str, str],
    r25: dict[str, str],
) -> tuple[str, str, str]:
    """Evaluate Post-Batch-1 Secondary Question (Q2)."""
    failed_en: list[str] = []
    failed_zh: list[str] = []

    reach24, reach25 = int(r24["all_modalities_reach"]), int(r25["all_modalities_reach"])
    reach_pct = ((reach25 - reach24) / reach24) * 100.0

    if reach_dir in ("DOWN", "FLAT"):
        failed_en.append(f"all-modalities reach fell ({reach24:,} -> {reach25:,}, {reach_pct:.2f}%)")
        failed_zh.append(f"全方式去重总人数下降（{reach24:,} -> {reach25:,}，{reach_pct:.2f}%）")

    if mt_dir in ("UP", "FLAT"):
        mt24, mt25 = int(r24["actual_mt_distributed"]), int(r25["actual_mt_distributed"])
        mt_pct = ((mt25 - mt24) / mt24) * 100.0
        failed_en.append(f"distributed food tonnage rose ({mt24:,} -> {mt25:,} mt, +{mt_pct:.2f}%)")
        failed_zh.append(f"实际发粮公吨数上升（{mt24:,} -> {mt25:,} 公吨，+{mt_pct:.2f}%）")

    if cash_dir == "UP_FROM_EXPLICIT_ZERO":
        c25 = int(r25["actual_cash_usd"])
        failed_en.append(f"standalone Cash rose from explicit table 0 to USD {c25:,}")
        failed_zh.append(f"独立现金金额由原表显式 0 美元增至 {c25:,} 美元")
    elif cash_dir in ("UP", "FLAT"):
        c24, c25 = int(r24["actual_cash_usd"]), int(r25["actual_cash_usd"])
        c_pct = ((c25 - c24) / c24) * 100.0
        failed_en.append(f"standalone Cash rose (USD {c24:,} -> USD {c25:,}, +{c_pct:.2f}%)")
        failed_zh.append(f"独立现金金额上升（{c24:,} -> {c25:,} 美元，+{c_pct:.2f}%）")

    if voucher_dir in ("UP", "FLAT", "UP_FROM_EXPLICIT_ZERO"):
        v24, v25 = int(r24["actual_vouchers_usd"]), int(r25["actual_vouchers_usd"])
        v_pct = ((v25 - v24) / v24) * 100.0
        failed_en.append(f"standalone Vouchers rose (USD {v24:,} -> USD {v25:,}, +{v_pct:.2f}%)")
        failed_zh.append(f"独立券类金额上升（{v24:,} -> {v25:,} 美元，+{v_pct:.2f}%）")

    if failed_en:
        extra_en = ""
        extra_zh = ""
        if country == "Yemen":
            extra_en = " (2025 absent voucher rows kept unreported rather than filled as zero)."
            extra_zh = "（2025 年附表未列券类行按“缺报不可填零”保持未单列，不影响排除）。"
        elif country == "Syrian Arab Republic":
            extra_en = f" despite all-modalities reach rising +{reach_pct:.2f}%."
            extra_zh = f"（尽管全方式去重总人数增长 +{reach_pct:.2f}%）。"
        return (
            "EXCLUDED",
            "Excluded because confirmed condition(s) failed: " + "; ".join(failed_en) + extra_en,
            "可排除（任一条件不成立即排除）：" + "；".join(failed_zh) + extra_zh,
        )

    if (
        reach_dir == "UP"
        and mt_dir == "DOWN"
        and cash_dir == "DOWN"
        and voucher_dir == "DOWN"
    ):
        mt24, mt25 = int(r24["actual_mt_distributed"]), int(r25["actual_mt_distributed"])
        c24, c25 = int(r24["actual_cash_usd"]), int(r25["actual_cash_usd"])
        v24, v25 = int(r24["actual_vouchers_usd"]), int(r25["actual_vouchers_usd"])
        basis_en = (
            f"Confirmed on post-Batch-1 exploratory question: all-modalities deduplicated reach rose "
            f"+{reach_pct:.2f}% ({reach24:,} -> {reach25:,}), while distributed food tonnage "
            f"({((mt25 - mt24) / mt24) * 100.0:.2f}%), standalone Cash ({((c25 - c24) / c24) * 100.0:.2f}%), "
            f"and standalone Vouchers ({((v25 - v24) / v24) * 100.0:.2f}%) each decreased."
        )
        basis_zh = (
            f"已确认（第一批之后提出的次级观察问题）：全方式去重受援总人数增长 +{reach_pct:.2f}%（{reach24:,} -> {reach25:,}），"
            f"同时实际发粮公吨数（{((mt25 - mt24) / mt24) * 100.0:.2f}%）、独立现金金额"
            f"（{((c25 - c24) / c24) * 100.0:.2f}%）与独立券类金额（{((v25 - v24) / v24) * 100.0:.2f}%）各自下降。"
        )
        return ("CONFIRMED", basis_en, basis_zh)

    if country == "Democratic Republic of the Congo":
        mt24, mt25 = int(r24["actual_mt_distributed"]), int(r25["actual_mt_distributed"])
        c24, c25 = int(r24["actual_cash_usd"]), int(r25["actual_cash_usd"])
        v25 = int(r25["actual_vouchers_usd"])
        basis_en = (
            f"Insufficient data under 'missing != zero': all-modalities reach rose +{reach_pct:.2f}%, "
            f"distributed food tonnage fell {((mt25 - mt24) / mt24) * 100.0:.2f}%, and standalone Cash fell "
            f"{((c25 - c24) / c24) * 100.0:.2f}%, but 2024 Annex lists no voucher row (cannot be filled as 0) "
            f"against 2025 Value Vouchers of USD {v25:,} (newly introduced in North Kivu per 2025 Data Notes)."
        )
        basis_zh = (
            f"资料不足（严格执行“缺报不可填零”）：全方式去重总人数增长 +{reach_pct:.2f}%，发粮吨数下降 "
            f"{((mt25 - mt24) / mt24) * 100.0:.2f}%，独立现金下降 {((c25 - c24) / c24) * 100.0:.2f}%；但 2024 附表未列任何券类行"
            f"（不可填零）对比 2025 年价值券 {v25:,} 美元（2025 数据注释载明系北基伍省因银行停业新引入方式）。"
        )
        return ("INSUFFICIENT_DATA", basis_en, basis_zh)

    c25 = int(r25["actual_cash_usd"])
    v25 = int(r25["actual_vouchers_usd"])
    mt25 = int(r25["actual_mt_distributed"])
    basis_en = (
        f"Insufficient data: all-modalities reach rose +{reach_pct:.2f}% ({reach24:,} -> {reach25:,}), "
        f"but 2024 distributed food tonnage (2025: {mt25:,} mt) and separated 2024 Cash / Vouchers "
        f"(2025: USD {c25:,} / USD {v25:,}) were not extracted; 2024 narrative combined CBT (USD 53.8M) "
        f"cannot be treated as standalone Cash or Vouchers."
    )
    basis_zh = (
        f"资料不足：全方式去重总人数增长 +{reach_pct:.2f}%（{reach24:,} -> {reach25:,}），但本次未提取到 2024 年实际发粮公吨数"
        f"（2025 年 {mt25:,} 公吨）及 2024 年分拆后的现金与券额（2025 年分别为 {c25:,} 美元与 {v25:,} 美元）；"
        f"2024 正文未分拆的合并 CBT（5,380 万美元）不可作为现金或券类独立指标。"
    )
    return ("INSUFFICIENT_DATA", basis_en, basis_zh)


def build_decisions_from_master(master_rows: list[dict[str, str]]) -> list[dict[str, str]]:
    assert len(master_rows) == 16, f"Expected 16 rows in country_year_16rows.csv, got {len(master_rows)}"
    by_cy = {(r["country_en"], r["year"]): r for r in master_rows}

    decisions: list[dict[str, str]] = []
    for country in COUNTRY_ORDER:
        r24 = by_cy[(country, "2024")]
        r25 = by_cy[(country, "2025")]
        op = EXPECTED_OPERATIONS[country]
        assert r24["operation"] == op and r25["operation"] == op, f"Operation mismatch for {country}"
        assert r24["country_zh"] == r25["country_zh"], f"Chinese country name mismatch for {country}"

        reach24 = parse_opt_int(r24["all_modalities_reach"], r24["reach_value_type"])
        reach25 = parse_opt_int(r25["all_modalities_reach"], r25["reach_value_type"])
        fb24 = parse_opt_int(r24["actual_food_beneficiaries"], r24["food_beneficiaries_value_type"])
        fb25 = parse_opt_int(r25["actual_food_beneficiaries"], r25["food_beneficiaries_value_type"])
        mt24 = parse_opt_int(r24["actual_mt_distributed"], r24["mt_value_type"])
        mt25 = parse_opt_int(r25["actual_mt_distributed"], r25["mt_value_type"])
        c24 = parse_opt_int(r24["actual_cash_usd"], r24["cash_value_type"])
        c25 = parse_opt_int(r25["actual_cash_usd"], r25["cash_value_type"])
        v24 = parse_opt_int(r24["actual_vouchers_usd"], r24["vouchers_value_type"])
        v25 = parse_opt_int(r25["actual_vouchers_usd"], r25["vouchers_value_type"])

        if fb24 is not None and r24["food_beneficiaries_value_type"] == "exact":
            assert reach24 is not None and fb24 <= reach24
        if fb25 is not None and r25["food_beneficiaries_value_type"] == "exact":
            assert reach25 is not None and fb25 <= reach25

        reach_dir, reach_delta, reach_pct = compare_metric(
            reach24, r24["reach_value_type"], reach25, r25["reach_value_type"]
        )
        fb_dir, fb_delta, fb_pct = compare_metric(
            fb24, r24["food_beneficiaries_value_type"], fb25, r25["food_beneficiaries_value_type"]
        )
        mt_dir, mt_delta, mt_pct = compare_metric(
            mt24, r24["mt_value_type"], mt25, r25["mt_value_type"]
        )
        cash_dir, cash_delta, cash_pct = compare_metric(
            c24, r24["cash_value_type"], c25, r25["cash_value_type"]
        )
        voucher_dir, voucher_delta, voucher_pct = compare_metric(
            v24, r24["vouchers_value_type"], v25, r25["vouchers_value_type"]
        )

        q1_code, q1_basis_en, q1_basis_zh = evaluate_q1(country, fb_dir, mt_dir, r24, r25)
        q2_code, q2_basis_en, q2_basis_zh = evaluate_q2(
            country, reach_dir, mt_dir, cash_dir, voucher_dir, r24, r25
        )

        decisions.append(
            {
                "country_en": country,
                "country_zh": r25["country_zh"],
                "operation": op,
                "reach_2024": r24["all_modalities_reach"],
                "reach_2025": r25["all_modalities_reach"],
                "reach_direction": reach_dir,
                "reach_delta": reach_delta,
                "reach_pct": reach_pct,
                "food_beneficiaries_2024": r24["actual_food_beneficiaries"],
                "food_beneficiaries_2025": r25["actual_food_beneficiaries"],
                "food_beneficiaries_2025_type": r25["food_beneficiaries_value_type"],
                "food_beneficiaries_direction": fb_dir,
                "food_beneficiaries_delta": fb_delta,
                "food_beneficiaries_pct": fb_pct,
                "mt_2024": r24["actual_mt_distributed"],
                "mt_2025": r25["actual_mt_distributed"],
                "mt_direction": mt_dir,
                "mt_delta": mt_delta,
                "mt_pct": mt_pct,
                "cash_usd_2024": r24["actual_cash_usd"],
                "cash_usd_2024_type": r24["cash_value_type"],
                "cash_usd_2025": r25["actual_cash_usd"],
                "cash_direction": cash_dir,
                "cash_delta": cash_delta,
                "cash_pct": cash_pct,
                "vouchers_usd_2024": r24["actual_vouchers_usd"],
                "vouchers_usd_2025": r25["actual_vouchers_usd"],
                "vouchers_direction": voucher_dir,
                "vouchers_delta": voucher_delta,
                "vouchers_pct": voucher_pct,
                "q1_status_code": q1_code,
                "q1_status_en": STATUS_EN_LABEL[q1_code],
                "q1_status_zh": STATUS_ZH[q1_code],
                "q1_basis_en": q1_basis_en,
                "q1_basis_zh": q1_basis_zh,
                "q2_status_code": q2_code,
                "q2_status_en": STATUS_EN_LABEL[q2_code],
                "q2_status_zh": STATUS_ZH[q2_code],
                "q2_basis_en": q2_basis_en,
                "q2_basis_zh": q2_basis_zh,
            }
        )
    return decisions


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    assert rows, "Cannot write empty rows"
    fieldnames = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def verify_sources(master_rows: list[dict[str, str]], source_rows: list[dict[str, str]]) -> None:
    assert len(source_rows) >= 60, f"Expected >=60 provenance rows, got {len(source_rows)}"
    seen_countries = set()
    for s in source_rows:
        c = s["country_en"]
        assert c in EXPECTED_OPERATIONS, f"Unknown country in sources_clean.csv: {c}"
        assert s["operation"] == EXPECTED_OPERATIONS[c], f"Operation mismatch in sources_clean.csv: {s}"
        assert s["year"] in ("2024", "2025"), f"Unexpected year in sources_clean.csv: {s['year']}"
        url = s["direct_url"].strip()
        assert any(url.startswith(p) for p in ALLOWED_URL_PREFIXES), f"Unexpected URL domain: {url}"
        seen_countries.add(c)
    assert seen_countries == set(COUNTRY_ORDER), "Not all 8 countries present in sources_clean.csv"

    src_lookup = {
        (s["country_en"], s["year"], s["metric_field"]): s["value"].strip()
        for s in source_rows
    }
    for r in master_rows:
        for col in (
            "all_modalities_reach",
            "actual_food_beneficiaries",
            "actual_mt_distributed",
            "actual_cash_usd",
            "actual_vouchers_usd",
        ):
            val = r[col].strip()
            key = (r["country_en"], r["year"], col)
            assert key in src_lookup, f"Missing provenance row in sources_clean.csv for {key}"
            assert src_lookup[key] == val, (
                f"Value mismatch between master and sources_clean for {key}: {val!r} != {src_lookup[key]!r}"
            )


def build_noscript_rows(decisions: list[dict[str, str]]) -> str:
    lines: list[str] = []
    for d in decisions:
        lines.append(
            "<tr>"
            f"<td><strong>{html_lib.escape(d['country_en'])}</strong> "
            f"(<code>{html_lib.escape(d['operation'])}</code>)</td>"
            f"<td>{int(d['reach_2024']):,} &rarr; {int(d['reach_2025']):,} ({d['reach_pct']}%)</td>"
            f"<td>{html_lib.escape(d['food_beneficiaries_2024'] or 'Not extracted')} &rarr; "
            f"{html_lib.escape(d['food_beneficiaries_2025'] or 'Not extracted')}</td>"
            f"<td>{html_lib.escape(d['mt_2024'] or 'Not extracted')} &rarr; "
            f"{html_lib.escape(d['mt_2025'] or 'Not extracted')}</td>"
            f"<td>{html_lib.escape(d['q1_status_en'])} / {html_lib.escape(d['q1_status_zh'])}</td>"
            f"<td>{html_lib.escape(d['q2_status_en'])} / {html_lib.escape(d['q2_status_zh'])}</td>"
            "</tr>"
        )
    return "\n".join(lines)


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>In Afghanistan, WFP's Total Reach Rose 5% While Food Tonnage Fell 39% — Eight-Country Audit (2024–2025)</title>
  <style>
    :root {
      --bg: #faf8f4;
      --surface: #ffffff;
      --surface-alt: #f3efe8;
      --ink: #17191c;
      --ink-secondary: #4e5663;
      --ink-muted: #6c7584;
      --border: #dfd9ce;
      --border-strong: #c5bdb0;
      --up: #1d4ed8;
      --up-bg: #eff6ff;
      --up-border: #bfdbfe;
      --down: #b45309;
      --down-bg: #fffbeb;
      --down-border: #fde68a;
      --zero: #6d28d9;
      --zero-bg: #f5f3ff;
      --zero-border: #ddd6fe;
      --approx: #0369a1;
      --approx-bg: #f0f9ff;
      --approx-border: #bae6fd;
      --missing: #64748b;
      --missing-bg: #f8fafc;
      --missing-border: #cbd5e1;
      --confirmed: #0f766e;
      --confirmed-bg: #f0fdfa;
      --confirmed-border: #99f6e4;
      --excluded: #334155;
      --excluded-bg: #f1f5f9;
      --excluded-border: #cbd5e1;
      --insufficient: #9a3412;
      --insufficient-bg: #fff7ed;
      --insufficient-border: #fed7aa;
      --accent: #991b1b;
      --radius: 10px;
      --shadow: 0 1px 3px rgba(23, 25, 28, 0.06);
    }

    * { box-sizing: border-box; }

    html { scroll-behavior: smooth; }

    body {
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Sans CJK SC", sans-serif;
      line-height: 1.58;
      -webkit-font-smoothing: antialiased;
    }

    .topbar {
      position: sticky;
      top: 0;
      z-index: 50;
      background: rgba(250, 248, 244, 0.96);
      backdrop-filter: blur(8px);
      border-bottom: 1px solid var(--border);
    }

    .topbar-inner {
      max-width: 1220px;
      margin: 0 auto;
      padding: 10px 18px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
    }

    .kicker-bar {
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.05em;
      text-transform: uppercase;
      color: var(--accent);
    }

    .topbar-controls {
      display: flex;
      align-items: center;
      gap: 10px;
      flex-wrap: wrap;
    }

    .nav-links {
      display: flex;
      gap: 12px;
      font-size: 0.84rem;
    }

    .nav-links a {
      color: var(--ink-secondary);
      text-decoration: none;
      font-weight: 600;
    }

    .nav-links a:hover { color: var(--ink); text-decoration: underline; }

    .lang-switch {
      display: inline-flex;
      border: 1px solid var(--border-strong);
      border-radius: 999px;
      background: var(--surface);
      padding: 2px;
      box-shadow: var(--shadow);
    }

    .lang-btn {
      border: none;
      background: transparent;
      color: var(--ink-secondary);
      font-size: 0.82rem;
      font-weight: 700;
      padding: 5px 12px;
      border-radius: 999px;
      cursor: pointer;
      transition: background 0.15s, color 0.15s;
    }

    .lang-btn[aria-pressed="true"] {
      background: var(--ink);
      color: #ffffff;
    }

    main {
      max-width: 1220px;
      margin: 0 auto;
      padding: 24px 18px 60px;
    }

    .hero {
      border-bottom: 1px solid var(--border);
      padding-bottom: 24px;
      margin-bottom: 26px;
    }

    .eyebrow {
      display: inline-block;
      font-size: 0.78rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--accent);
      background: #fee2e2;
      border: 1px solid #fecaca;
      padding: 3px 9px;
      border-radius: 4px;
      margin-bottom: 12px;
    }

    h1 {
      font-family: Georgia, "Noto Serif SC", "Source Han Serif SC", serif;
      font-size: clamp(1.62rem, 3.2vw, 2.48rem);
      line-height: 1.22;
      margin: 0 0 14px;
      letter-spacing: -0.015em;
      color: var(--ink);
    }

    .standfirst {
      font-size: clamp(1rem, 1.45vw, 1.13rem);
      color: var(--ink-secondary);
      max-width: 960px;
      margin: 0 0 18px;
    }

    .standfirst strong { color: var(--ink); }

    .scope-banner {
      background: var(--surface-alt);
      border-left: 4px solid var(--accent);
      padding: 11px 14px;
      border-radius: 0 var(--radius) var(--radius) 0;
      font-size: 0.9rem;
      color: var(--ink-secondary);
      margin-bottom: 20px;
    }

    .scope-banner strong { color: var(--ink); }

    .hero-grid {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 16px;
    }

    .card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
      box-shadow: var(--shadow);
    }

    .card-kicker {
      font-size: 0.75rem;
      font-weight: 800;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--ink-muted);
      margin-bottom: 6px;
    }

    .card h2, .card h3 {
      margin: 0 0 10px;
      font-size: 1.04rem;
      line-height: 1.32;
    }

    .card p, .card ul {
      margin: 0;
      font-size: 0.9rem;
      color: var(--ink-secondary);
    }

    .card ul {
      padding-left: 18px;
    }

    .card li + li { margin-top: 7px; }

    .tally-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin: 8px 0 10px;
    }

    .badge {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      font-size: 0.78rem;
      font-weight: 700;
      padding: 3px 9px;
      border-radius: 999px;
      border: 1px solid transparent;
      white-space: nowrap;
    }

    .badge-CONFIRMED {
      color: var(--confirmed);
      background: var(--confirmed-bg);
      border-color: var(--confirmed-border);
    }

    .badge-EXCLUDED {
      color: var(--excluded);
      background: var(--excluded-bg);
      border-color: var(--excluded-border);
    }

    .badge-INSUFFICIENT_DATA {
      color: var(--insufficient);
      background: var(--insufficient-bg);
      border-color: var(--insufficient-border);
    }

    .section-block {
      margin-top: 32px;
    }

    .section-head {
      display: flex;
      align-items: flex-end;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
      margin-bottom: 14px;
    }

    .section-head h2 {
      font-family: Georgia, "Noto Serif SC", serif;
      font-size: clamp(1.28rem, 2.1vw, 1.64rem);
      margin: 0 0 4px;
    }

    .section-sub {
      margin: 0;
      font-size: 0.92rem;
      color: var(--ink-secondary);
      max-width: 860px;
    }

    .legend-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 10px 14px;
      margin-bottom: 14px;
      font-size: 0.82rem;
    }

    .legend-item {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 2px 8px;
      border-radius: 6px;
      font-weight: 600;
    }

    .chip-up { color: var(--up); background: var(--up-bg); border: 1px solid var(--up-border); }
    .chip-down { color: var(--down); background: var(--down-bg); border: 1px solid var(--down-border); }
    .chip-zero { color: var(--zero); background: var(--zero-bg); border: 1px solid var(--zero-border); }
    .chip-approx { color: var(--approx); background: var(--approx-bg); border: 1px solid var(--approx-border); }
    .chip-missing { color: var(--missing); background: var(--missing-bg); border: 1px dashed var(--missing-border); }

    .filter-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 7px;
      margin-bottom: 14px;
    }

    .filter-btn {
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink-secondary);
      padding: 6px 12px;
      border-radius: 999px;
      font-size: 0.82rem;
      font-weight: 700;
      cursor: pointer;
    }

    .filter-btn[aria-pressed="true"] {
      background: var(--ink);
      color: #ffffff;
      border-color: var(--ink);
    }

    .matrix-wrap {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      overflow-x: auto;
    }

    table.matrix-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.85rem;
      min-width: 960px;
    }

    .matrix-table th, .matrix-table td {
      padding: 11px 10px;
      border-bottom: 1px solid var(--border);
      vertical-align: top;
      text-align: left;
    }

    .matrix-table thead th {
      background: var(--surface-alt);
      font-size: 0.77rem;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--ink-secondary);
      font-weight: 800;
    }

    .matrix-table tbody tr {
      cursor: pointer;
      transition: background 0.12s;
    }

    .matrix-table tbody tr:hover {
      background: #f7f4ee;
    }

    .matrix-table tbody tr.active-row {
      background: #eef2ff;
    }

    .country-cell-title {
      font-weight: 800;
      font-size: 0.92rem;
      color: var(--ink);
    }

    .op-pill {
      display: inline-block;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.75rem;
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 4px;
      background: var(--surface-alt);
      border: 1px solid var(--border-strong);
      color: var(--ink-secondary);
      margin-top: 3px;
    }

    .metric-pill {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 0.79rem;
      font-weight: 700;
      padding: 2px 7px;
      border-radius: 5px;
      margin-bottom: 4px;
    }

    .raw-pair {
      display: block;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.75rem;
      color: var(--ink-muted);
      line-height: 1.38;
    }

    .mobile-matrix-cards {
      display: none;
      gap: 12px;
    }

    .m-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 14px;
      box-shadow: var(--shadow);
    }

    .m-card-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 8px;
      margin-bottom: 10px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 8px;
    }

    .m-card-grid {
      display: grid;
      grid-template-columns: 1fr;
      gap: 8px;
    }

    .m-metric-row {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 10px;
      font-size: 0.82rem;
      padding: 6px 8px;
      background: var(--bg);
      border-radius: 6px;
    }

    .bars-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
      margin-top: 16px;
    }

    .bar-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 14px 16px;
      box-shadow: var(--shadow);
    }

    .bar-card-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 10px;
    }

    .bar-row {
      display: grid;
      grid-template-columns: 150px 1fr 122px;
      align-items: center;
      gap: 10px;
      padding: 5px 0;
      font-size: 0.8rem;
    }

    .bar-label {
      color: var(--ink-secondary);
      font-weight: 600;
    }

    .bar-track {
      position: relative;
      height: 18px;
      background: var(--surface-alt);
      border-radius: 4px;
      overflow: hidden;
      border: 1px solid var(--border);
    }

    .bar-zero-axis {
      position: absolute;
      left: 34%;
      top: 0;
      bottom: 0;
      width: 1.5px;
      background: var(--ink-secondary);
      z-index: 2;
    }

    .bar-fill-up {
      position: absolute;
      top: 2px;
      bottom: 2px;
      left: 34%;
      background: var(--up);
      border-radius: 0 3px 3px 0;
    }

    .bar-fill-down {
      position: absolute;
      top: 2px;
      bottom: 2px;
      background: var(--down);
      border-radius: 3px 0 0 3px;
    }

    .bar-special {
      display: flex;
      align-items: center;
      justify-content: center;
      height: 100%;
      font-size: 0.72rem;
      font-weight: 700;
      padding: 0 6px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .bar-val {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 0.77rem;
      font-weight: 700;
      text-align: right;
    }

    .selector-bar {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
      align-items: center;
    }

    .country-tab {
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--ink);
      padding: 7px 13px;
      border-radius: 8px;
      font-size: 0.84rem;
      font-weight: 700;
      cursor: pointer;
    }

    .country-tab[aria-pressed="true"] {
      background: var(--ink);
      color: #ffffff;
      border-color: var(--ink);
    }

    .detail-card {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 20px;
      box-shadow: var(--shadow);
      margin-bottom: 18px;
    }

    .detail-head {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      flex-wrap: wrap;
      border-bottom: 1px solid var(--border);
      padding-bottom: 14px;
      margin-bottom: 16px;
    }

    .detail-head h3 {
      font-family: Georgia, "Noto Serif SC", serif;
      font-size: 1.35rem;
      margin: 0 0 4px;
    }

    .meta-line {
      font-size: 0.84rem;
      color: var(--ink-secondary);
    }

    .raw-table-wrap {
      overflow-x: auto;
      margin-bottom: 16px;
    }

    table.raw-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.83rem;
      min-width: 720px;
    }

    .raw-table th, .raw-table td {
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
      vertical-align: top;
    }

    .raw-table thead th {
      background: var(--surface-alt);
      font-size: 0.76rem;
      text-transform: uppercase;
      color: var(--ink-secondary);
    }

    .mono {
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    }

    .type-tag {
      display: inline-block;
      font-size: 0.71rem;
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 4px;
      margin-left: 4px;
    }

    .notes-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
      margin-bottom: 16px;
    }

    .note-box {
      background: var(--bg);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 13px 15px;
      font-size: 0.86rem;
    }

    .note-box h4 {
      margin: 0 0 7px;
      font-size: 0.88rem;
      color: var(--ink);
    }

    .note-box p {
      margin: 0 0 8px;
      color: var(--ink-secondary);
    }

    .note-box p:last-child { margin-bottom: 0; }

    details.prov-details {
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--surface-alt);
      padding: 10px 14px;
    }

    details.prov-details summary {
      cursor: pointer;
      font-weight: 700;
      font-size: 0.87rem;
      color: var(--ink);
    }

    .method-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
    }

    a.src-link {
      color: var(--up);
      text-decoration: none;
      word-break: break-all;
    }

    a.src-link:hover { text-decoration: underline; }

    footer {
      margin-top: 40px;
      padding-top: 18px;
      border-top: 1px solid var(--border);
      font-size: 0.82rem;
      color: var(--ink-muted);
    }

    @media (max-width: 920px) {
      .hero-grid, .bars-grid, .notes-grid, .method-grid {
        grid-template-columns: 1fr;
      }
      .matrix-wrap { display: none; }
      .mobile-matrix-cards { display: grid; }
    }

    @media (max-width: 540px) {
      .bar-row {
        grid-template-columns: 118px 1fr 98px;
        gap: 6px;
      }
      .detail-card { padding: 14px; }
    }
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="kicker-bar" id="ui-topbar-kicker">WFP Eight-Country Annual Report Audit (2024–2025)</div>
      <div class="topbar-controls">
        <nav class="nav-links" aria-label="Section navigation">
          <a href="#matrix-section" id="nav-matrix">8-Country Matrix</a>
          <a href="#bars-section" id="nav-bars">Side-by-Side Shifts</a>
          <a href="#explorer-section" id="nav-explorer">Country Raw Data</a>
          <a href="#methodology-section" id="nav-method">Methodology &amp; Limits</a>
        </nav>
        <div class="lang-switch" role="group" aria-label="Language switch">
          <button type="button" class="lang-btn" id="btn-lang-en" aria-pressed="true">English</button>
          <button type="button" class="lang-btn" id="btn-lang-zh" aria-pressed="false">简体中文</button>
        </div>
      </div>
    </div>
  </header>

  <main>
    <section class="hero">
      <div class="eyebrow" id="ui-eyebrow">International Data Journalism Report · Traceable to Primary WFP Tables</div>
      <h1 id="ui-headline">In Afghanistan, WFP’s Deduplicated Total Reach Rose 5% While Food Tonnage Fell 39%—Yet Across Eight Major Operations, Modality Trends Diverge</h1>
      <p class="standfirst" id="ui-standfirst">
        Across complete calendar years 2024 and 2025 in Afghanistan (<code>AF01</code>), the World Food Programme’s annual deduplicated beneficiaries across <strong>all transfer modalities</strong> increased by <strong>+5.01%</strong> (<code>11,807,531 &rarr; 12,399,327</code>), while actual distributed food tonnage dropped <strong>-39.22%</strong> (<code>318,604 &rarr; 193,648 mt</code>), standalone nominal cash fell <strong>-5.46%</strong>, and standalone vouchers fell <strong>-33.63%</strong>. That total headcount measures <strong>all-modalities reach—not in-kind food recipients</strong>—and stands alongside sharp counterexamples such as Syria (<code>SY03</code>, total reach <strong>+59.00%</strong> with food tonnage <strong>+107.63%</strong> and vouchers <strong>+287.30%</strong>) and Ethiopia (<code>ET02</code>, where in-kind food recipients <strong>-37.16%</strong> and food tonnage <strong>-46.14%</strong> contracted together).
      </p>
      <div class="scope-banner" id="ui-scope-banner">
        <strong>Strict Scope Boundary:</strong> Findings represent <strong>only WFP operations in these eight selected countries across calendar years 2024 and 2025</strong>. They do not measure global humanitarian volume, other UN/NGO agencies, individual daily caloric or gram rations, or local purchasing power; people, metric tons, and nominal US dollars are never summed together.
      </div>

      <div class="hero-grid">
        <article class="card" id="hero-card-1"></article>
        <article class="card" id="hero-card-2"></article>
        <article class="card" id="hero-card-3"></article>
      </div>
    </section>

    <noscript>
      <div class="card" style="margin-bottom:20px;">
        <h2>Static Fallback Summary (Enable JavaScript for Interactive Bilingual Toggle &amp; Provenance Explorer)</h2>
        <div class="raw-table-wrap">
          <table class="raw-table">
            <thead>
              <tr>
                <th>Country (Op)</th>
                <th>All-Modalities Reach (2024 &rarr; 2025)</th>
                <th>In-Kind Food Beneficiaries</th>
                <th>Distributed Food (mt)</th>
                <th>Q1 Verdict</th>
                <th>Q2 Verdict</th>
              </tr>
            </thead>
            <tbody>
              __NOSCRIPT_ROWS__
            </tbody>
          </table>
        </div>
      </div>
    </noscript>

    <section class="section-block" id="matrix-section">
      <div class="section-head">
        <div>
          <h2 id="ui-matrix-title">Eight-Country Metric &amp; Verdict Matrix (2024 &rarr; 2025)</h2>
          <p class="section-sub" id="ui-matrix-sub"></p>
        </div>
      </div>

      <div class="legend-bar" id="ui-legend"></div>
      <div class="filter-bar" id="ui-filters"></div>

      <div class="matrix-wrap">
        <table class="matrix-table" aria-label="Eight-country comparison matrix">
          <thead id="matrix-thead"></thead>
          <tbody id="matrix-tbody"></tbody>
        </table>
      </div>
      <div class="mobile-matrix-cards" id="mobile-matrix-cards"></div>
    </section>

    <section class="section-block" id="bars-section">
      <div class="section-head">
        <div>
          <h2 id="ui-bars-title">Side-by-Side Metric Shifts by Country</h2>
          <p class="section-sub" id="ui-bars-sub"></p>
        </div>
      </div>
      <div class="bars-grid" id="bars-grid"></div>
    </section>

    <section class="section-block" id="explorer-section">
      <div class="section-head">
        <div>
          <h2 id="ui-explorer-title">Country-by-Country Raw Numbers, Scope &amp; Source Locator</h2>
          <p class="section-sub" id="ui-explorer-sub"></p>
        </div>
      </div>
      <div class="selector-bar" id="country-selector-bar"></div>
      <div id="country-detail-container"></div>
    </section>

    <section class="section-block" id="methodology-section">
      <div class="section-head">
        <div>
          <h2 id="ui-method-title">Two-Question Protocol, Accounting Rules &amp; Editorial Revisions</h2>
          <p class="section-sub" id="ui-method-sub"></p>
        </div>
      </div>
      <div class="method-grid" id="method-grid"></div>
    </section>

    <footer id="ui-footer"></footer>
  </main>

  <script id="aidvolume-data" type="application/json">
__JSON_PAYLOAD__
  </script>

  <script>
  (function () {
    "use strict";
    var payloadEl = document.getElementById("aidvolume-data");
    if (!payloadEl) return;
    var DATA = JSON.parse(payloadEl.textContent);

    var state = {
      lang: "en",
      filter: "ALL",
      selectedCountry: "Afghanistan",
      showAllCountries: false
    };

    var I18N = {
      en: {
        docTitle: "In Afghanistan, WFP's Total Reach Rose 5% While Food Tonnage Fell 39% — Eight-Country Audit (2024–2025)",
        topbarKicker: "WFP Eight-Country Annual Report Audit (2024–2025)",
        navMatrix: "8-Country Matrix",
        navBars: "Side-by-Side Shifts",
        navExplorer: "Country Raw Data",
        navMethod: "Methodology & Limits",
        eyebrow: "International Data Journalism Report · Traceable to Primary WFP Tables",
        headline: "In Afghanistan, WFP’s Deduplicated Total Reach Rose 5% While Food Tonnage Fell 39%—Yet Across Eight Major Operations, Modality Trends Diverge",
        standfirst: "Across complete calendar years 2024 and 2025 in Afghanistan (<code>AF01</code>), the World Food Programme’s annual deduplicated beneficiaries across <strong>all transfer modalities</strong> increased by <strong>+5.01%</strong> (<code>11,807,531 &rarr; 12,399,327</code>), while actual distributed food tonnage dropped <strong>-39.22%</strong> (<code>318,604 &rarr; 193,648 mt</code>), standalone nominal cash fell <strong>-5.46%</strong>, and standalone vouchers fell <strong>-33.63%</strong>. That headcount measures <strong>all-modalities reach—never in-kind food recipients</strong>—and stands alongside sharp counterexamples such as Syria (<code>SY03</code>, total reach <strong>+59.00%</strong> with food tonnage <strong>+107.63%</strong> and vouchers <strong>+287.30%</strong>) and Ethiopia (<code>ET02</code>, where in-kind food recipients <strong>-37.16%</strong> and food tonnage <strong>-46.14%</strong> contracted together).",
        scopeBanner: "<strong>Strict Scope Boundary:</strong> Findings represent <strong>only WFP operations in these eight selected countries across complete calendar years 2024 and 2025</strong>. They cannot be extrapolated to global aid, other humanitarian organizations, individual daily rations, or local purchasing power; people, metric tons, and nominal US dollars are never added together.",
        card1Kicker: "Two Strictly Separated Questions",
        card1Title: "Primary In-Kind Test vs. Post-Batch-1 Exploratory Check",
        card1Body: "<div class='tally-row'><span class='badge badge-CONFIRMED'>Q1 Confirmed: 0</span><span class='badge badge-EXCLUDED'>Q1 Excluded: 4</span><span class='badge badge-INSUFFICIENT_DATA'>Q1 Insufficient Data: 4</span></div><p style='margin-bottom:8px;'><strong>Q1 (Primary):</strong> Did actual <em>in-kind food recipients</em> rise while <em>distributed food tonnage</em> fell? <strong>4 Excluded</strong> (Ethiopia, Syria, Yemen, Somalia) and <strong>4 Insufficient Data</strong> (Afghanistan, DRC, South Sudan, Sudan). <em>Insufficient data does not mean non-occurrence—we cannot conclude that all eight countries lacked this pattern.</em></p><div class='tally-row'><span class='badge badge-CONFIRMED'>Q2 Confirmed: 1</span><span class='badge badge-EXCLUDED'>Q2 Excluded: 5</span><span class='badge badge-INSUFFICIENT_DATA'>Q2 Insufficient Data: 2</span></div><p><strong>Q2 (Formulated after Batch 1, not pre-registered):</strong> When <em>all-modalities reach</em> rose, did food <code>mt</code>, standalone Cash <code>USD</code>, and standalone Vouchers <code>USD</code> each fall? <strong>Confirmed in Afghanistan (<code>AF01</code>)</strong>; <strong>Excluded in 5</strong>; <strong>Insufficient Data in 2</strong> (DRC, Sudan).</p>",
        card2Kicker: "Verified Counterexamples",
        card2Title: "Where Tonnage or Cash/Vouchers Expanded Sharply",
        card2Body: "<ul><li><strong>Syria (<code>SY03</code>):</strong> All-modalities reach rose <strong>+59.00%</strong>, and all three transfer channels rose: distributed food <strong>+107.63%</strong> (<code>56,242 &rarr; 116,773 mt</code>), Cash from printed <strong><code>0 &rarr; $5.06M</code></strong>, and Vouchers <strong>+287.30%</strong> (<code>$20.65M &rarr; $79.97M</code>).</li><li><strong>Ethiopia (<code>ET02</code>):</strong> Complete full-PDF modality counts show in-kind <code>Food</code> beneficiaries fell <strong>-37.16%</strong> (<code>6.78M &rarr; 4.26M</code>) alongside food tonnage <strong>-46.14%</strong>, while Cash (<strong>+16.45%</strong>) and Value Vouchers (<strong>+220.05%</strong>) grew.</li><li><strong>Yemen (<code>YE02</code>) &amp; Somalia (<code>SO02</code>):</strong> Distributed food tonnage increased <strong>+67.05%</strong> and <strong>+2.72%</strong>, excluding any tonnage drop.</li></ul>",
        card3Kicker: "Accounting & Editorial Guardrails",
        card3Title: "Missing != Zero, Unsplit CBT Excluded & Neutral Limits",
        card3Body: "<ul><li><strong>Explicit 0 vs. Unreported:</strong> Printed <code>0</code> cells (Syria 2024 Cash) are distinguished from absent modality rows (DRC 2024 &amp; Yemen 2025 Vouchers), which are never filled as zero. Unsplit CBT (Sudan 2024: <code>$53.8M</code>) is never used as standalone Cash.</li><li><strong>Documented Shifts != Proven Cause:</strong> Reported cycle cuts, regional handovers, returnee counts (Afghanistan <code>113k &rarr; 2.28M</code>), and administrative registry consolidation across overlapping lists (Somalia RTBI) are separated from unproven causal claims.</li><li><strong>Precision Discipline:</strong> Sudan’s 2025 narrative <code>'9 million'</code> in-kind figure is an approximate clue above 2024 all-modality reach (<code>7.91M</code>), not a deterministic proof. Static tool non-extraction does not mean human readers cannot view public reports.</li></ul>",
        matrixTitle: "Eight-Country Metric & Verdict Matrix (2024 → 2025)",
        matrixSub: "Every cell displays both an explicit symbol and text label distinguishing increases (▲), increases from an explicit printed zero (▲◎), decreases (▼), narrative approximations without confirmed rounding rules (≈◌), and values not extracted in this workflow (◌). Click any country to inspect raw tables and source locators.",
        legend: [
          ["chip-up", "▲ Up (verified YoY increase)"],
          ["chip-zero", "▲◎ Up from explicit printed 0 (Syria 2024 Cash = 0 USD)"],
          ["chip-down", "▼ Down (verified YoY decrease)"],
          ["chip-approx", "≈◌ Narrative approx. clue (no deterministic % change)"],
          ["chip-missing", "◌ Not extracted / row absent (never filled as 0)"]
        ],
        filters: [
          ["ALL", "All 8 Countries (8)"],
          ["Q1_EXCLUDED", "Q1: Excluded (4)"],
          ["Q1_INSUFFICIENT", "Q1: Insufficient Data (4)"],
          ["Q2_CONFIRMED", "Q2: Confirmed (1)"],
          ["Q2_EXCLUDED", "Q2: Excluded (5)"],
          ["Q2_INSUFFICIENT", "Q2: Insufficient Data (2)"]
        ],
        thCountry: "Country & Op ID",
        thReach: "All-Modalities Reach (persons)",
        thFoodBen: "In-Kind Food Recipients (persons)",
        thMt: "Distributed Food (mt)",
        thCash: "Standalone Cash (USD)",
        thVouchers: "Standalone Vouchers (USD)",
        thQ1: "Q1: In-Kind ↑ & Tonnage ↓",
        thQ2: "Q2: Total Reach ↑ & All 3 Transfers ↓",
        barsTitle: "Side-by-Side Metric Shifts by Country (2024 → 2025)",
        barsSub: "Diverging bars plot verified percentage shifts around the 0% axis (vertical line). Cells involving an explicit printed 0 baseline, narrative approximation, or unextracted baseline are labeled in words rather than plotted as zero.",
        explorerTitle: "Country-by-Country Raw Numbers, Scope & Source Locator",
        explorerSub: "Select a country—or expand all eight—to audit exact 2024 and 2025 primary figures, operation continuity, separate Q1/Q2 bases, documented operational adjustments, conflict/precision annotations, and direct WFP report URLs.",
        showAllBtnOff: "Expand All 8 Countries",
        showAllBtnOn: "Show Single Selected Country",
        inspectBtn: "Inspect raw data ↓",
        periodLabel: "Reporting Periods: 2024-01-01 to 2024-12-31 & 2025-01-01 to 2025-12-31 · Single Continuous Operation ID:",
        rawThMetric: "Metric & Unit",
        rawTh2024: "2024 Raw Value & Type",
        rawTh2025: "2025 Raw Value & Type",
        rawThChange: "2024 → 2025 Change",
        rawThSource: "Primary Official URL & Page/Table Locator",
        metricNames: {
          all_modalities_reach: "All-Modalities Deduplicated Reach (persons)",
          actual_food_beneficiaries: "In-Kind Food Beneficiaries (persons)",
          actual_mt_distributed: "Actual Distributed Food Tonnage (mt)",
          actual_cash_usd: "Standalone Cash Transfers (nominal USD)",
          actual_vouchers_usd: "Standalone Commodity + Value Vouchers (nominal USD)"
        },
        shortMetrics: {
          all_modalities_reach: "All-Modalities Reach",
          actual_food_beneficiaries: "In-Kind Food Headcount",
          actual_mt_distributed: "Distributed Food (mt)",
          actual_cash_usd: "Standalone Cash (USD)",
          actual_vouchers_usd: "Standalone Vouchers (USD)"
        },
        vtypes: {
          exact: "Exact integer",
          explicit_zero: "◎ Explicit table 0",
          narrative_approx: "≈ Narrative approx.",
          not_extracted: "◌ Not extracted",
          context_or_excluded: "Excluded context"
        },
        dirWords: {
          UP: "▲ Up",
          DOWN: "▼ Down",
          UP_FROM_EXPLICIT_ZERO: "▲◎ Up from explicit 0",
          APPROX_CLUE_ONLY: "≈◌ Approx. clue (no %)",
          NOT_EXTRACTED: "◌ Not extracted"
        },
        boxVerdicts: "Question 1 & Post-Batch-1 Question 2 Basis",
        boxOps: "Documented Operational Adjustments vs. Unproven Causality",
        boxAccounting: "Accounting Rules, Excluded Figures & Precision Notes",
        provSummary: "View Line-by-Line Source & Excluded-Context Ledger",
        provCols: ["Year", "Field", "Value & Unit", "Precision Type", "Original Table & Column", "Official Source & Locator", "Scope / Exclusion Note"],
        methodTitle: "Two-Question Protocol, Accounting Rules & Editorial Revisions",
        methodSub: "How primary and exploratory questions are separated, why missing cells are never coded as zero, and which draft claims were downgraded for methodological rigor.",
        methodCards: [
          [
            "1. Separation of Q1 (Primary) and Q2 (Post-Batch-1 Exploratory)",
            "<p><strong>Primary Question (Q1):</strong> Tests whether actual unique <em>in-kind food beneficiaries</em> rose while <em>actual distributed food tonnage (mt)</em> fell within the same country operation from 2024 to 2025. Any country where tonnage rose (Syria, Yemen, Somalia) or in-kind headcount fell (Ethiopia) is <strong>Excluded</strong>. The remaining four countries have <strong>Insufficient Data</strong>—which does <em>not</em> mean non-occurrence.</p><p><strong>Secondary Question (Q2):</strong> Formulated <em>after Batch 1</em> (exploratory, not pre-registered). Tests whether <em>all-modalities deduplicated reach</em> rose while distributed food <code>mt</code>, standalone Cash <code>USD</code>, and standalone Vouchers <code>USD</code> each decreased. Confirmed in <strong>Afghanistan (<code>AF01</code>)</strong>, excluded in 5 countries where at least one condition failed, and insufficient data in DRC and Sudan.</p>"
          ],
          [
            "2. Explicit Table Zero vs. Unreported Rows & Unsplit CBT",
            "<p><strong>Explicit Zero (<code>◎ 0</code>):</strong> Coded <code>0</code> only when the official table prints the modality row with <code>Actual: 0</code> (Syria 2024 Cash: SO1 Planned <code>8,580,000</code> / Actual <code>0</code>; SO2 Planned <code>4,081,200</code> / Actual <code>0</code>).</p><p><strong>Missing / Absent Row (<code>◌</code>):</strong> Where an annex CBT table prints Cash rows only without voucher rows (DRC 2024; Yemen 2025, harmonized from Batch 2), the cell is kept blank rather than imputed as zero. Where narrative text reports combined CBT across cash and vouchers (Sudan 2024: <code>USD 53.8 million</code>), it is excluded from standalone Cash and Vouchers.</p>"
          ],
          [
            "3. Precision Downgrades & Neutral Extraction Boundaries",
            "<p><strong>Sudan 2025 Narrative Approximation:</strong> ACR 2025 Overview paragraph 3 states that <code>'9 million people received in-kind food assistance'</code>. Without an explicit source-confirmed rounding rule, no deterministic lower-bound headcount increase is calculated; we note only that <code>~9 million</code> sits above 2024 total deduplicated reach across all modalities (<code>7,911,328</code>) as an indicative upward clue while 2024 food tonnage remains unextracted.</p><p><strong>Automated Extraction Limits:</strong> Unextracted cells reflect static automated workflow boundaries (such as client-side interactive charts or library viewer wrappers); automated tool limits do not prevent human readers from viewing the public WFP reports and charts.</p>"
          ],
          [
            "4. Administrative Registry Consolidation & Non-Causal Reporting",
            "<p><strong>Administrative Record Deduplication:</strong> COMET annual deduplication across activities and Somalia’s RTBI biometric registry consolidation (<code>&gt;3.9M</code> duplicate registration entries deactivated across overlapping lists) represent administrative deduplication of multi-programme enrollment records rather than changes in individual eligibility.</p><p><strong>Operational Records vs. Causality:</strong> Primary ACRs document cycle counts, 6-to-3-month duration cuts, ration percentages (<code>40%–70%</code>), regional handovers/suspensions, and demographic breakdowns (such as Afghanistan’s recorded returnees), without proving net causal shares or individual daily intake changes.</p>"
          ]
        ],
        footer: "AidAtlas Eight-Country WFP Evidence Report (Calendar Years 2024–2025) · Self-contained offline single-file edition · Every figure cross-checked by rebuild_aidatlas.py against country_year_16rows.csv, country_decisions.csv, and sources_clean.csv."
      },
      zh: {
        docTitle: "阿富汗 WFP 全方式去重受援总人数增约 5%、实际发粮吨数降约 39% —— 八国年报数据核查（2024–2025）",
        topbarKicker: "世界粮食计划署八国年报数据核查（2024–2025）",
        navMatrix: "八国对比矩阵",
        navBars: "并排增降图",
        navExplorer: "分国两年原数",
        navMethod: "方法与限制",
        eyebrow: "国际数据新闻调查 · 逐数可追溯至 WFP 官方原表",
        headline: "阿富汗 WFP 全方式去重受援总人数增约 5%、实际发粮吨数降约 39%；但八大行动国分方式走势显著分化",
        standfirst: "在 2024 至 2025 两个完整自然年中，世界粮食计划署（WFP）在阿富汗（<code>AF01</code>）的<strong>所有援助方式全年去重受援总人数</strong>增长 <strong>+5.01%</strong>（<code>11,807,531 &rarr; 12,399,327</code>），而实际发放粮食公吨数减少 <strong>-39.22%</strong>（<code>318,604 &rarr; 193,648 公吨</code>），独立现金与独立券类名义金额亦分别下降 <strong>-5.46%</strong> 与 <strong>-33.63%</strong>。必须明晰：该人数为<strong>各类方式去重受援总人数，绝非实物领粮人数变多</strong>；且八国中并存叙利亚（<code>SY03</code>，总人数 <strong>+59.00%</strong>，发粮吨数 <strong>+107.63%</strong>、券额 <strong>+287.30%</strong>）与埃塞俄比亚（<code>ET02</code>，实物领粮人数 <strong>-37.16%</strong> 与发粮吨数 <strong>-46.14%</strong> 同向双降）等有力反例。",
        scopeBanner: "<strong>严格适用边界：</strong>本文全部数据与结论<strong>仅代表所选八国的 WFP 业务（2024 与 2025 完整自然年）</strong>，不可外推至全球人道援助、其他机构、个人每日口粮摄入或当地实际购买力；绝不把人数、公吨数与名义美元相加。",
        card1Kicker: "严格分开两道问题",
        card1Title: "原问题（实物口径）与第一批后次级问题",
        card1Body: "<div class='tally-row'><span class='badge badge-CONFIRMED'>原问题 已确认：0</span><span class='badge badge-EXCLUDED'>原问题 可排除：4</span><span class='badge badge-INSUFFICIENT_DATA'>原问题 资料不足：4</span></div><p style='margin-bottom:8px;'><strong>原问题（Q1）：</strong>同国实际<em>实物粮食受援人数</em>增加且<em>实际发放公吨数</em>下降？<strong>4 国可排除</strong>（埃塞俄比亚、叙利亚、也门、索马里），<strong>4 国资料不足</strong>（阿富汗、刚果民主共和国、南苏丹、苏丹）。<em>无法确认不等于未发生，不可将四国的资料不足解读为八国均未出现该情况。</em></p><div class='tally-row'><span class='badge badge-CONFIRMED'>次级问题 已确认：1</span><span class='badge badge-EXCLUDED'>次级问题 可排除：5</span><span class='badge badge-INSUFFICIENT_DATA'>次级问题 资料不足：2</span></div><p><strong>次级问题（Q2，第一批之后才提出，非预注册）：</strong>全年<em>全方式去重总人数</em>增加时，发粮公吨数、独立现金美元与独立券类美元是否各自下降？<strong>阿富汗（<code>AF01</code>）1 国已确认</strong>；<strong>5 国可排除</strong>；<strong>2 国资料不足</strong>（刚果民主共和国、苏丹）。</p>",
        card2Kicker: "已证实有力反例",
        card2Title: "发粮吨数或现金/券额大幅扩张的国家",
        card2Body: "<ul><li><strong>叙利亚（<code>SY03</code>）：</strong>全方式去重总人数增长 <strong>+59.00%</strong>，三项发放指标全部大幅上升：实际发粮 <strong>+107.63%</strong>（<code>56,242 &rarr; 116,773 公吨</code>）、独立现金由原表显式 <strong><code>0 &rarr; 505.55 万美元</code></strong>、独立券额 <strong>+287.30%</strong>（<code>2,064.77 万 &rarr; 7,996.81 万美元</code>）。</li><li><strong>埃塞俄比亚（<code>ET02</code>）：</strong>完整版 PDF 分方式精确人数证实实物受援人数下降 <strong>-37.16%</strong>（<code>678.03 万 &rarr; 426.05 万</code>），与发粮吨数（<strong>-46.14%</strong>）同向双降，而现金（<strong>+16.45%</strong>）与价值券（<strong>+220.05%</strong>）逆势增长。</li><li><strong>也门（<code>YE02</code>）与索马里（<code>SO02</code>）：</strong>实际发粮吨数分别上升 <strong>+67.05%</strong> 与 <strong>+2.72%</strong>，直接排除“发粮吨数下降”。</li></ul>",
        card3Kicker: "统计口径与编辑修正红线",
        card3Title: "缺报不填零、未分拆 CBT 不充现金、严守推论边界",
        card3Body: "<ul><li><strong>显式零值 vs. 未单列：</strong>严格区分原表打印的 <code>0</code>（叙利亚 2024 现金）与附表未列券类行（刚果民主共和国 2024、也门 2025），缺报绝不填零；苏丹 2024 未分拆的合并 CBT（<code>5,380 万美元</code>）绝不充当独立现金。</li><li><strong>报告记载 != 因果证明：</strong>区分原报告记载的轮次、周期减半、地区移交/暂停、返乡者人数（阿富汗 <code>11.3 万 &rarr; 228.1 万</code>，不推断其净贡献或挤出他人）及索马里 RTBI 跨名册重复登记记录行政整合与无法证明的因果。</li><li><strong>精度降级与中性表述：</strong>苏丹 2025 正文“约 900 万”实物人数仅作高于上年各类总人数（<code>791.13 万</code>）的可能上升线索，无舍入规则证实不做下限证明；本次静态自动化工具未提取完整可比值并不妨碍人类读者查阅公开报告。</li></ul>",
        matrixTitle: "八国五项指标与双问题判定总矩阵（2024 → 2025）",
        matrixSub: "每个单元格均同时以独立符号与明文区分：上升（▲）、由原表显式零值上升（▲◎）、下降（▼）、无明确舍入规则的正文约数线索（≈◌）及本次未提取/表未单列（◌）。点击任意国家即可展开两年原数与来源定位。",
        legend: [
          ["chip-up", "▲ 上升（两年同口径精确值上升）"],
          ["chip-zero", "▲◎ 由表列显式 0 上升（叙利亚 2024 现金 = 0 美元）"],
          ["chip-down", "▼ 下降（两年同口径精确值下降）"],
          ["chip-approx", "≈◌ 正文约数线索（不计算确定增幅百分比）"],
          ["chip-missing", "◌ 本次未提取 / 表未单列（缺报绝不填零）"]
        ],
        filters: [
          ["ALL", "全部八国 (8)"],
          ["Q1_EXCLUDED", "原问题：可排除 (4)"],
          ["Q1_INSUFFICIENT", "原问题：资料不足 (4)"],
          ["Q2_CONFIRMED", "次级问题：已确认 (1)"],
          ["Q2_EXCLUDED", "次级问题：可排除 (5)"],
          ["Q2_INSUFFICIENT", "次级问题：资料不足 (2)"]
        ],
        thCountry: "国家与项目编号",
        thReach: "全方式去重总人数 (人)",
        thFoodBen: "实际实物受援人数 (人)",
        thMt: "实际发放粮食 (公吨)",
        thCash: "独立实际现金 (美元)",
        thVouchers: "独立实际券额 (美元)",
        thQ1: "原问题：实物人数↑且吨数↓",
        thQ2: "次级问题：总人数↑且三项发放各自↓",
        barsTitle: "八国各指标同比增降并排对照图（2024 → 2025）",
        barsSub: "双向条形图围绕 0% 基准线（竖线）展示已确证同比增降幅度；基期为显式 0、正文约数或本次未提取可比值的指标均以明文标识，绝不按零绘制。",
        explorerTitle: "分国两年原数、适用范围与直接报告定位核查器",
        explorerSub: "点击任一国家按钮（或一键展开全部八国），逐项查看 2024 与 2025 两年原数、年度项目编号、连续计划范围、双问题原表依据、业务调整记载、冲突/精度注释及官方报告直链与页码。",
        showAllBtnOff: "展开全部八国详情",
        showAllBtnOn: "仅显示当前所选国家",
        inspectBtn: "查看原数与定位 ↓",
        periodLabel: "统计期间：2024-01-01 至 2024-12-31 及 2025-01-01 至 2025-12-31 · 连续年度项目编号：",
        rawThMetric: "指标与单位",
        rawTh2024: "2024 原数与数值类型",
        rawTh2025: "2025 原数与数值类型",
        rawThChange: "2024 → 2025 变化",
        rawThSource: "官方报告直链与页码/表位定位",
        metricNames: {
          all_modalities_reach: "全年全方式去重受援总人数 (人)",
          actual_food_beneficiaries: "全年实际实物粮食受援人数 (人)",
          actual_mt_distributed: "全年实际发放粮食吨数 (公吨)",
          actual_cash_usd: "全年独立实际现金发放额 (名义美元)",
          actual_vouchers_usd: "全年独立商品券+价值券发放额 (名义美元)"
        },
        shortMetrics: {
          all_modalities_reach: "全方式去重总人数",
          actual_food_beneficiaries: "实际实物受援人数",
          actual_mt_distributed: "实际发放粮食 (公吨)",
          actual_cash_usd: "独立实际现金 (美元)",
          actual_vouchers_usd: "独立实际券额 (美元)"
        },
        vtypes: {
          exact: "精确整数",
          explicit_zero: "◎ 原表显式 0",
          narrative_approx: "≈ 正文文字约数",
          not_extracted: "◌ 未提取/未单列",
          context_or_excluded: "已剔除背景值"
        },
        dirWords: {
          UP: "▲ 上升",
          DOWN: "▼ 下降",
          UP_FROM_EXPLICIT_ZERO: "▲◎ 由显式 0 上升",
          APPROX_CLUE_ONLY: "≈◌ 约数线索 (无确定%)",
          NOT_EXTRACTED: "◌ 未提取可比值"
        },
        boxVerdicts: "原问题与第一批后次级问题原表判定依据",
        boxOps: "原报告对轮次、项目与地区调整的记载 vs. 无法证明的因果",
        boxAccounting: "统计口径、跨批冲突标注与精度降级说明",
        provSummary: "展开该国逐项原表定位与已剔除口径明细表",
        provCols: ["年份", "指标字段", "数值与单位", "精度类型", "原表名称与列名", "官方来源与页码定位", "适用范围与剔除说明"],
        methodTitle: "双问题判定规则、统计红线与编辑修正记录",
        methodSub: "明晰原问题与第一批后探索性次级问题的边界、显式零值与缺测的区分，以及对旧补证草稿过强断言的降级修正。",
        methodCards: [
          [
            "1. 原问题（Q1）与次级问题（Q2）严格分离",
            "<p><strong>原问题（Q1）：</strong>核查同一国家连续计划在 2024 至 2025 完整自然年中，是否出现<em>实际实物受援人数增加</em>且<em>实际发放公吨数下降</em>。凡发粮吨数上升（叙利亚、也门、索马里）或实物人数下降（埃塞俄比亚）即可<strong>排除（4 国）</strong>；其余 4 国为<strong>资料不足</strong>——<em>无法确认不等于未发生，不可将四国的资料不足解读为八国均未出现该组合。</em></p><p><strong>次级问题（Q2）：</strong><em>在第一批完成之后才提出，不是预注册。</em>观察全年全方式去重总人数增加时，发粮公吨数、独立现金美元与独立券类美元是否各自下降。<strong>阿富汗（<code>AF01</code>）1 国已确认</strong>；任一条件不成立的 <strong>5 国可排除</strong>；刚果民主共和国与苏丹 <strong>2 国资料不足</strong>。</p>"
          ],
          [
            "2. 表列显式零值 vs. 缺报不填零与未分拆 CBT",
            "<p><strong>表列显式零值（<code>◎ 0</code>）：</strong>仅当官方原表明确打印该方式行且实际值为 <code>0</code> 时记为零（叙利亚 2024 附表第 4 页现金行：SO1 计划 <code>8,580,000</code> / 实际 <code>0</code>；SO2 计划 <code>4,081,200</code> / 实际 <code>0</code>）。</p><p><strong>缺报不填零（<code>◌</code>）：</strong>若附表 CBT 表仅列现金行而未打印券类行（刚果民主共和国 2024；以及也门 2025——已对第二批草稿填零冲突做降级修正），一律保持空值而不填零。苏丹 2024 正文合并报道的 <code>5,380 万美元</code> CBT 混含现金与各类券，绝不作为独立现金或独立券额。</p>"
          ],
          [
            "3. 苏丹约数精度降级与提取范围的中性表述",
            "<p><strong>苏丹 2025 正文约数修正：</strong>2025 年报概览第 3 段“900 万人获实物粮食援助”为文字约数。因原报告未明确证实舍入规则，不据此计算任何确定的增幅下限，仅指出该报道约数高于 2024 年各类方式去重总人数（<code>7,911,328</code>）作为可能上升的线索；2024 吨数未取到，组合仍为资料不足。</p><p><strong>静态提取范围说明：</strong>部分分方式交互图表或馆藏阅读器内容在本次静态自动化流程中未提取到完整可比值；前端自动化工具无法读取并不代表人类读者不能查阅公开报告。</p>"
          ],
          [
            "4. 登记记录行政整合与非因果纪律",
            "<p><strong>登记记录行政去重：</strong>COMET 跨项目年度去重及索马里 RTBI 生物识别名册整理（停用逾 390 万条跨名册重复登记记录），均属多活动重复登记记录的行政整合与名册去重核算。</p><p><strong>记载调整 vs. 因果推断：</strong>严格区分年报对发粮轮次、6 个月减为 3 个月周期、40%–70% 口粮比例、地区移交/暂停及返乡者人数（如阿富汗返乡者记录数上升）的客观记载与无法证明的因果归因。</p>"
          ]
        ],
        footer: "AidAtlas 世界粮食计划署八国年报核查报道（2024–2025 完整自然年）· 单文件离线中英双语版 · 全部数值与判定均由 rebuild_aidatlas.py 与 country_year_16rows.csv、country_decisions.csv、sources_clean.csv 自动校验一致。"
      }
    };

    var byCountryYear = {};
    DATA.master_rows.forEach(function (r) {
      byCountryYear[r.country_en + "|" + r.year] = r;
    });

    var sourcesByCountry = {};
    DATA.sources.forEach(function (s) {
      if (!sourcesByCountry[s.country_en]) sourcesByCountry[s.country_en] = [];
      sourcesByCountry[s.country_en].push(s);
    });

    function esc(str) {
      if (str === null || str === undefined) return "";
      return String(str)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }

    function fmtNum(raw, unit, lang) {
      if (raw === "" || raw === null || raw === undefined) {
        return lang === "zh" ? "◌ 未提取" : "◌ Not extracted";
      }
      var n = Number(raw);
      var s = n.toLocaleString("en-US");
      if (unit === "USD") return "$" + s;
      if (unit === "mt") return s + (lang === "zh" ? " 公吨" : " mt");
      return s;
    }

    function fmtCompact(raw, unit, vtype, lang) {
      if (raw === "" || raw === null || raw === undefined) {
        return lang === "zh" ? "◌ 未提取" : "◌ Not extracted";
      }
      var n = Number(raw);
      var prefix = vtype === "narrative_approx" ? "≈" : (vtype === "explicit_zero" ? "◎" : "");
      if (n === 0) {
        return prefix + (unit === "USD" ? "$0" : "0");
      }
      var abs = Math.abs(n);
      var out;
      if (abs >= 1e6) {
        out = (n / 1e6).toFixed(2) + "M";
      } else if (abs >= 1e3) {
        out = (n / 1e3).toFixed(1) + "k";
      } else {
        out = String(n);
      }
      if (unit === "USD") return prefix + "$" + out;
      if (unit === "mt") return prefix + n.toLocaleString("en-US") + (lang === "zh" ? "吨" : " mt");
      return prefix + out;
    }

    function metricPillHTML(dir, pct, raw24, t24, raw25, t25, unit, lang) {
      var t = I18N[lang];
      var cls = "chip-missing";
      var label = "";
      if (dir === "UP") {
        cls = "chip-up";
        label = (lang === "zh" ? "▲ 上升 +" : "▲ Up +") + pct + "%";
      } else if (dir === "DOWN") {
        cls = "chip-down";
        label = (lang === "zh" ? "▼ 下降 " : "▼ Down ") + pct + "%";
      } else if (dir === "UP_FROM_EXPLICIT_ZERO") {
        cls = "chip-zero";
        label = lang === "zh"
          ? "▲◎ 由显式 0 升至 " + fmtCompact(raw25, unit, t25, lang)
          : "▲◎ Explicit 0 → " + fmtCompact(raw25, unit, t25, lang);
      } else if (dir === "APPROX_CLUE_ONLY") {
        cls = "chip-approx";
        label = lang === "zh" ? "≈◌ 正文约数线索" : "≈◌ Approx. clue";
      } else {
        cls = "chip-missing";
        if (raw25 && t25 === "narrative_approx") {
          label = lang === "zh" ? "≈◌ 2025约数 / 2024未提取" : "≈◌ 2025 approx. / 2024 unextracted";
        } else if (raw24 === "" && raw25 === "") {
          label = lang === "zh" ? "◌ 两年均未提取" : "◌ Both yrs unextracted";
        } else if (raw24 === "") {
          label = lang === "zh" ? "◌ 2024 未提取/未单列" : "◌ 2024 unextracted";
        } else {
          label = lang === "zh" ? "◌ 2025 未单列" : "◌ 2025 unreported";
        }
      }
      var pairStr = fmtCompact(raw24, unit, t24, lang) + " → " + fmtCompact(raw25, unit, t25, lang);
      return "<span class='metric-pill " + cls + "'>" + esc(label) + "</span>" +
             "<span class='raw-pair'>" + esc(pairStr) + "</span>";
    }

    function matchesFilter(d, f) {
      if (f === "ALL") return true;
      if (f === "Q1_EXCLUDED") return d.q1_status_code === "EXCLUDED";
      if (f === "Q1_INSUFFICIENT") return d.q1_status_code === "INSUFFICIENT_DATA";
      if (f === "Q2_CONFIRMED") return d.q2_status_code === "CONFIRMED";
      if (f === "Q2_EXCLUDED") return d.q2_status_code === "EXCLUDED";
      if (f === "Q2_INSUFFICIENT") return d.q2_status_code === "INSUFFICIENT_DATA";
      return true;
    }

    function renderStaticText() {
      var t = I18N[state.lang];
      document.documentElement.lang = state.lang === "zh" ? "zh-CN" : "en";
      document.title = t.docTitle;
      document.getElementById("btn-lang-en").setAttribute("aria-pressed", state.lang === "en" ? "true" : "false");
      document.getElementById("btn-lang-zh").setAttribute("aria-pressed", state.lang === "zh" ? "true" : "false");

      document.getElementById("ui-topbar-kicker").textContent = t.topbarKicker;
      document.getElementById("nav-matrix").textContent = t.navMatrix;
      document.getElementById("nav-bars").textContent = t.navBars;
      document.getElementById("nav-explorer").textContent = t.navExplorer;
      document.getElementById("nav-method").textContent = t.navMethod;
      document.getElementById("ui-eyebrow").textContent = t.eyebrow;
      document.getElementById("ui-headline").textContent = t.headline;
      document.getElementById("ui-standfirst").innerHTML = t.standfirst;
      document.getElementById("ui-scope-banner").innerHTML = t.scopeBanner;

      document.getElementById("hero-card-1").innerHTML =
        "<div class='card-kicker'>" + esc(t.card1Kicker) + "</div>" +
        "<h2>" + esc(t.card1Title) + "</h2>" + t.card1Body;
      document.getElementById("hero-card-2").innerHTML =
        "<div class='card-kicker'>" + esc(t.card2Kicker) + "</div>" +
        "<h2>" + esc(t.card2Title) + "</h2>" + t.card2Body;
      document.getElementById("hero-card-3").innerHTML =
        "<div class='card-kicker'>" + esc(t.card3Kicker) + "</div>" +
        "<h2>" + esc(t.card3Title) + "</h2>" + t.card3Body;

      document.getElementById("ui-matrix-title").textContent = t.matrixTitle;
      document.getElementById("ui-matrix-sub").textContent = t.matrixSub;
      document.getElementById("ui-bars-title").textContent = t.barsTitle;
      document.getElementById("ui-bars-sub").textContent = t.barsSub;
      document.getElementById("ui-explorer-title").textContent = t.explorerTitle;
      document.getElementById("ui-explorer-sub").textContent = t.explorerSub;
      document.getElementById("ui-method-title").textContent = t.methodTitle;
      document.getElementById("ui-method-sub").textContent = t.methodSub;
      document.getElementById("ui-footer").textContent = t.footer;

      var legHTML = t.legend.map(function (item) {
        return "<span class='legend-item " + item[0] + "'>" + esc(item[1]) + "</span>";
      }).join("");
      document.getElementById("ui-legend").innerHTML = legHTML;

      var filtHTML = t.filters.map(function (f) {
        var pressed = state.filter === f[0] ? "true" : "false";
        return "<button type='button' class='filter-btn' data-filter='" + f[0] + "' aria-pressed='" + pressed + "'>" + esc(f[1]) + "</button>";
      }).join("");
      var filtEl = document.getElementById("ui-filters");
      filtEl.innerHTML = filtHTML;
      Array.prototype.forEach.call(filtEl.querySelectorAll(".filter-btn"), function (btn) {
        btn.addEventListener("click", function () {
          state.filter = btn.getAttribute("data-filter");
          renderAll();
        });
      });

      var mHTML = t.methodCards.map(function (mc) {
        return "<article class='card'><h3>" + esc(mc[0]) + "</h3>" + mc[1] + "</article>";
      }).join("");
      document.getElementById("method-grid").innerHTML = mHTML;
    }

    function selectCountryAndScroll(countryEn) {
      state.selectedCountry = countryEn;
      state.showAllCountries = false;
      renderAll();
      var target = document.getElementById("explorer-section");
      if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function renderMatrix() {
      var lang = state.lang;
      var t = I18N[lang];
      document.getElementById("matrix-thead").innerHTML =
        "<tr>" +
        "<th>" + esc(t.thCountry) + "</th>" +
        "<th>" + esc(t.thReach) + "</th>" +
        "<th>" + esc(t.thFoodBen) + "</th>" +
        "<th>" + esc(t.thMt) + "</th>" +
        "<th>" + esc(t.thCash) + "</th>" +
        "<th>" + esc(t.thVouchers) + "</th>" +
        "<th>" + esc(t.thQ1) + "</th>" +
        "<th>" + esc(t.thQ2) + "</th>" +
        "</tr>";

      var rowsHTML = [];
      var mobileHTML = [];

      DATA.decisions.forEach(function (d) {
        if (!matchesFilter(d, state.filter)) return;
        var r24 = byCountryYear[d.country_en + "|2024"];
        var r25 = byCountryYear[d.country_en + "|2025"];
        var cname = lang === "zh" ? d.country_zh : d.country_en;
        var q1Label = lang === "zh" ? d.q1_status_zh : d.q1_status_en;
        var q2Label = lang === "zh" ? d.q2_status_zh : d.q2_status_en;
        var activeCls = (!state.showAllCountries && state.selectedCountry === d.country_en) ? "active-row" : "";

        var cReach = metricPillHTML(d.reach_direction, d.reach_pct, r24.all_modalities_reach, r24.reach_value_type, r25.all_modalities_reach, r25.reach_value_type, "persons", lang);
        var cFood = metricPillHTML(d.food_beneficiaries_direction, d.food_beneficiaries_pct, r24.actual_food_beneficiaries, r24.food_beneficiaries_value_type, r25.actual_food_beneficiaries, r25.food_beneficiaries_value_type, "persons", lang);
        var cMt = metricPillHTML(d.mt_direction, d.mt_pct, r24.actual_mt_distributed, r24.mt_value_type, r25.actual_mt_distributed, r25.mt_value_type, "mt", lang);
        var cCash = metricPillHTML(d.cash_direction, d.cash_pct, r24.actual_cash_usd, r24.cash_value_type, r25.actual_cash_usd, r25.cash_value_type, "USD", lang);
        var cVouch = metricPillHTML(d.vouchers_direction, d.vouchers_pct, r24.actual_vouchers_usd, r24.vouchers_value_type, r25.actual_vouchers_usd, r25.vouchers_value_type, "USD", lang);

        rowsHTML.push(
          "<tr class='" + activeCls + "' data-country='" + esc(d.country_en) + "'>" +
          "<td><div class='country-cell-title'>" + esc(cname) + "</div><span class='op-pill'>" + esc(d.operation) + "</span></td>" +
          "<td>" + cReach + "</td>" +
          "<td>" + cFood + "</td>" +
          "<td>" + cMt + "</td>" +
          "<td>" + cCash + "</td>" +
          "<td>" + cVouch + "</td>" +
          "<td><span class='badge badge-" + d.q1_status_code + "'>" + esc(q1Label) + "</span></td>" +
          "<td><span class='badge badge-" + d.q2_status_code + "'>" + esc(q2Label) + "</span></td>" +
          "</tr>"
        );

        mobileHTML.push(
          "<div class='m-card' data-country='" + esc(d.country_en) + "'>" +
          "<div class='m-card-head'>" +
          "<div><div class='country-cell-title'>" + esc(cname) + " <span class='op-pill'>" + esc(d.operation) + "</span></div></div>" +
          "<div style='display:flex;flex-direction:column;gap:4px;align-items:flex-end;'>" +
          "<span class='badge badge-" + d.q1_status_code + "'>Q1: " + esc(q1Label) + "</span>" +
          "<span class='badge badge-" + d.q2_status_code + "'>Q2: " + esc(q2Label) + "</span>" +
          "</div></div>" +
          "<div class='m-card-grid'>" +
          "<div class='m-metric-row'><strong>" + esc(t.shortMetrics.all_modalities_reach) + "</strong><div style='text-align:right'>" + cReach + "</div></div>" +
          "<div class='m-metric-row'><strong>" + esc(t.shortMetrics.actual_food_beneficiaries) + "</strong><div style='text-align:right'>" + cFood + "</div></div>" +
          "<div class='m-metric-row'><strong>" + esc(t.shortMetrics.actual_mt_distributed) + "</strong><div style='text-align:right'>" + cMt + "</div></div>" +
          "<div class='m-metric-row'><strong>" + esc(t.shortMetrics.actual_cash_usd) + "</strong><div style='text-align:right'>" + cCash + "</div></div>" +
          "<div class='m-metric-row'><strong>" + esc(t.shortMetrics.actual_vouchers_usd) + "</strong><div style='text-align:right'>" + cVouch + "</div></div>" +
          "</div>" +
          "<button type='button' class='filter-btn m-inspect-btn' data-country='" + esc(d.country_en) + "' style='margin-top:10px;width:100%;'>" + esc(t.inspectBtn) + "</button>" +
          "</div>"
        );
      });

      var tbody = document.getElementById("matrix-tbody");
      tbody.innerHTML = rowsHTML.join("");
      Array.prototype.forEach.call(tbody.querySelectorAll("tr[data-country]"), function (tr) {
        tr.addEventListener("click", function () {
          selectCountryAndScroll(tr.getAttribute("data-country"));
        });
      });

      var mWrap = document.getElementById("mobile-matrix-cards");
      mWrap.innerHTML = mobileHTML.join("");
      Array.prototype.forEach.call(mWrap.querySelectorAll(".m-inspect-btn"), function (btn) {
        btn.addEventListener("click", function () {
          selectCountryAndScroll(btn.getAttribute("data-country"));
        });
      });
    }

    function buildBarRow(label, dir, pctStr, raw24, t24, raw25, t25, unit, lang) {
      var trackInner = "";
      var valText = "";
      var valColor = "var(--ink-muted)";
      // Zero axis sits at 34% from left (down max -100% -> 34% width; up max +300% -> 66% width)
      if (dir === "UP" || dir === "DOWN") {
        var pct = parseFloat(pctStr);
        if (pct >= 0) {
          var wUp = Math.min(65, (pct / 300) * 65);
          trackInner = "<span class='bar-zero-axis'></span><span class='bar-fill-up' style='width:" + Math.max(1.5, wUp).toFixed(2) + "%;'></span>";
          valText = "▲ +" + pctStr + "%";
          valColor = "var(--up)";
        } else {
          var wDown = Math.min(33, (Math.abs(pct) / 100) * 33);
          var leftPos = 34 - Math.max(1.5, wDown);
          trackInner = "<span class='bar-zero-axis'></span><span class='bar-fill-down' style='left:" + leftPos.toFixed(2) + "%;width:" + Math.max(1.5, wDown).toFixed(2) + "%;'></span>";
          valText = "▼ " + pctStr + "%";
          valColor = "var(--down)";
        }
      } else if (dir === "UP_FROM_EXPLICIT_ZERO") {
        trackInner = "<div class='bar-special chip-zero'>" + (lang === "zh" ? "◎ 显式 0 → " : "◎ Explicit 0 → ") + esc(fmtCompact(raw25, unit, t25, lang)) + "</div>";
        valText = lang === "zh" ? "▲◎ 由 0 上升" : "▲◎ From 0";
        valColor = "var(--zero)";
      } else if (raw25 && t25 === "narrative_approx") {
        trackInner = "<div class='bar-special chip-approx'>" + (lang === "zh" ? "≈ 2025 约 900 万 (2024未提取)" : "≈ 2025 ~9M (2024 unextracted)") + "</div>";
        valText = lang === "zh" ? "≈◌ 约数线索" : "≈◌ Clue only";
        valColor = "var(--approx)";
      } else {
        trackInner = "<div class='bar-special chip-missing'>" + (lang === "zh" ? "◌ 未提取完整可比值" : "◌ Comparable pair not extracted") + "</div>";
        valText = lang === "zh" ? "◌ 未提取" : "◌ Unextracted";
      }

      return "<div class='bar-row'>" +
        "<div class='bar-label'>" + esc(label) + "</div>" +
        "<div class='bar-track'>" + trackInner + "</div>" +
        "<div class='bar-val' style='color:" + valColor + "'>" + esc(valText) + "</div>" +
        "</div>";
    }

    function renderBars() {
      var lang = state.lang;
      var t = I18N[lang];
      var cards = [];
      DATA.decisions.forEach(function (d) {
        if (!matchesFilter(d, state.filter)) return;
        var r24 = byCountryYear[d.country_en + "|2024"];
        var r25 = byCountryYear[d.country_en + "|2025"];
        var cname = lang === "zh" ? d.country_zh : d.country_en;
        var q1Label = lang === "zh" ? d.q1_status_zh : d.q1_status_en;
        var q2Label = lang === "zh" ? d.q2_status_zh : d.q2_status_en;

        cards.push(
          "<div class='bar-card'>" +
          "<div class='bar-card-head'>" +
          "<div><strong>" + esc(cname) + "</strong> <span class='op-pill'>" + esc(d.operation) + "</span></div>" +
          "<div style='display:flex;gap:5px;flex-wrap:wrap;'>" +
          "<span class='badge badge-" + d.q1_status_code + "'>Q1: " + esc(q1Label) + "</span>" +
          "<span class='badge badge-" + d.q2_status_code + "'>Q2: " + esc(q2Label) + "</span>" +
          "</div></div>" +
          buildBarRow(t.shortMetrics.all_modalities_reach, d.reach_direction, d.reach_pct, r24.all_modalities_reach, r24.reach_value_type, r25.all_modalities_reach, r25.reach_value_type, "persons", lang) +
          buildBarRow(t.shortMetrics.actual_food_beneficiaries, d.food_beneficiaries_direction, d.food_beneficiaries_pct, r24.actual_food_beneficiaries, r24.food_beneficiaries_value_type, r25.actual_food_beneficiaries, r25.food_beneficiaries_value_type, "persons", lang) +
          buildBarRow(t.shortMetrics.actual_mt_distributed, d.mt_direction, d.mt_pct, r24.actual_mt_distributed, r24.mt_value_type, r25.actual_mt_distributed, r25.mt_value_type, "mt", lang) +
          buildBarRow(t.shortMetrics.actual_cash_usd, d.cash_direction, d.cash_pct, r24.actual_cash_usd, r24.cash_value_type, r25.actual_cash_usd, r25.cash_value_type, "USD", lang) +
          buildBarRow(t.shortMetrics.actual_vouchers_usd, d.vouchers_direction, d.vouchers_pct, r24.actual_vouchers_usd, r24.vouchers_value_type, r25.actual_vouchers_usd, r25.vouchers_value_type, "USD", lang) +
          "</div>"
        );
      });
      document.getElementById("bars-grid").innerHTML = cards.join("");
    }

    function typeTagHTML(vtype, lang) {
      var label = I18N[lang].vtypes[vtype] || vtype;
      var cls = "chip-missing";
      if (vtype === "exact") cls = "badge-EXCLUDED";
      else if (vtype === "explicit_zero") cls = "chip-zero";
      else if (vtype === "narrative_approx") cls = "chip-approx";
      return "<span class='type-tag " + cls + "'>" + esc(label) + "</span>";
    }

    function formatChangeDetail(dir, delta, pct, unit, raw25, t25, lang) {
      if (dir === "UP" || dir === "DOWN") {
        var sign = Number(delta) > 0 ? "+" : "";
        var sym = dir === "UP" ? "▲ " : "▼ ";
        var dFmt = sign + Number(delta).toLocaleString("en-US");
        if (unit === "USD") dFmt = (Number(delta) > 0 ? "+$" : "-$") + Math.abs(Number(delta)).toLocaleString("en-US");
        if (unit === "mt") dFmt += (lang === "zh" ? " 公吨" : " mt");
        return "<strong>" + sym + sign + pct + "%</strong><br><span class='mono' style='font-size:0.76rem;color:var(--ink-muted)'>" + esc(dFmt) + "</span>";
      }
      if (dir === "UP_FROM_EXPLICIT_ZERO") {
        return "<strong style='color:var(--zero)'>" +
          (lang === "zh" ? "▲◎ 由显式 0 升至 $" : "▲◎ Explicit 0 → $") +
          Number(raw25).toLocaleString("en-US") + "</strong>";
      }
      if (raw25 && t25 === "narrative_approx") {
        return "<span style='color:var(--approx);font-weight:700'>" +
          (lang === "zh" ? "≈◌ 仅作约数线索（无确定增幅）" : "≈◌ Approx. clue only (no deterministic %)") +
          "</span>";
      }
      return "<span style='color:var(--missing)'>" + (lang === "zh" ? "◌ 未提取完整可比值" : "◌ Comparable pair not extracted") + "</span>";
    }

    function buildCountryDetailHTML(d, lang) {
      var t = I18N[lang];
      var r24 = byCountryYear[d.country_en + "|2024"];
      var r25 = byCountryYear[d.country_en + "|2025"];
      var cname = lang === "zh" ? d.country_zh + " (" + d.country_en + ")" : d.country_en + " (" + d.country_zh + ")";
      var q1Label = lang === "zh" ? d.q1_status_zh : d.q1_status_en;
      var q2Label = lang === "zh" ? d.q2_status_zh : d.q2_status_en;

      var cSrcs = sourcesByCountry[d.country_en] || [];
      var srcMap = {};
      cSrcs.forEach(function (s) {
        srcMap[s.year + "|" + s.metric_field] = s;
      });

      var metricSpecs = [
        ["all_modalities_reach", "persons", "reach_value_type", d.reach_direction, d.reach_delta, d.reach_pct],
        ["actual_food_beneficiaries", "persons", "food_beneficiaries_value_type", d.food_beneficiaries_direction, d.food_beneficiaries_delta, d.food_beneficiaries_pct],
        ["actual_mt_distributed", "mt", "mt_value_type", d.mt_direction, d.mt_delta, d.mt_pct],
        ["actual_cash_usd", "USD", "cash_value_type", d.cash_direction, d.cash_delta, d.cash_pct],
        ["actual_vouchers_usd", "USD", "vouchers_value_type", d.vouchers_direction, d.vouchers_delta, d.vouchers_pct]
      ];

      var mRows = metricSpecs.map(function (sp) {
        var col = sp[0], unit = sp[1], vtCol = sp[2], dir = sp[3], delta = sp[4], pct = sp[5];
        var s24 = srcMap["2024|" + col];
        var s25 = srcMap["2025|" + col];
        var loc24 = s24 ? ("<div><strong>2024:</strong> <a class='src-link' href='" + esc(s24.direct_url) + "' target='_blank' rel='noopener'>" + esc(s24.source_title) + "</a> — <span>" + esc(s24.page_or_section) + "</span></div>") : "";
        var loc25 = s25 ? ("<div style='margin-top:4px;'><strong>2025:</strong> <a class='src-link' href='" + esc(s25.direct_url) + "' target='_blank' rel='noopener'>" + esc(s25.source_title) + "</a> — <span>" + esc(s25.page_or_section) + "</span></div>") : "";
        return "<tr>" +
          "<td><strong>" + esc(t.metricNames[col]) + "</strong></td>" +
          "<td class='mono'>" + esc(fmtNum(r24[col], unit, lang)) + " " + typeTagHTML(r24[vtCol], lang) + "</td>" +
          "<td class='mono'>" + esc(fmtNum(r25[col], unit, lang)) + " " + typeTagHTML(r25[vtCol], lang) + "</td>" +
          "<td>" + formatChangeDetail(dir, delta, pct, unit, r25[col], r25[vtCol], lang) + "</td>" +
          "<td style='font-size:0.78rem;'>" + loc24 + loc25 + "</td>" +
          "</tr>";
      }).join("");

      var provRows = cSrcs.map(function (s) {
        return "<tr>" +
          "<td class='mono'>" + esc(s.year) + "</td>" +
          "<td class='mono'>" + esc(s.metric_field) + "</td>" +
          "<td class='mono'>" + esc(s.value === "" ? "—" : s.value) + " " + esc(s.unit) + "</td>" +
          "<td>" + typeTagHTML(s.value_type, lang) + "</td>" +
          "<td>" + esc(s.original_table_and_column) + "</td>" +
          "<td><a class='src-link' href='" + esc(s.direct_url) + "' target='_blank' rel='noopener'>" + esc(s.source_title) + "</a><br><span style='color:var(--ink-muted)'>" + esc(s.page_or_section) + "</span></td>" +
          "<td>" + esc(s.scope_notes) + "</td>" +
          "</tr>";
      }).join("");

      var q1Basis = lang === "zh" ? d.q1_basis_zh : d.q1_basis_en;
      var q2Basis = lang === "zh" ? d.q2_basis_zh : d.q2_basis_en;
      var ops25 = lang === "zh" ? r25.documented_operational_notes_zh : r25.documented_operational_notes_en;
      var ops24 = lang === "zh" ? r24.documented_operational_notes_zh : r24.documented_operational_notes_en;
      var acc25 = lang === "zh" ? r25.accounting_and_conflict_notes_zh : r25.accounting_and_conflict_notes_en;
      var acc24 = lang === "zh" ? r24.accounting_and_conflict_notes_zh : r24.accounting_and_conflict_notes_en;

      return "<article class='detail-card'>" +
        "<div class='detail-head'>" +
        "<div><h3>" + esc(cname) + "</h3>" +
        "<div class='meta-line'>" + esc(t.periodLabel) + " <code>" + esc(d.operation) + "</code></div></div>" +
        "<div style='display:flex;gap:8px;flex-wrap:wrap;'>" +
        "<span class='badge badge-" + d.q1_status_code + "'>Q1: " + esc(q1Label) + "</span>" +
        "<span class='badge badge-" + d.q2_status_code + "'>Q2: " + esc(q2Label) + "</span>" +
        "</div></div>" +

        "<div class='raw-table-wrap'><table class='raw-table'>" +
        "<thead><tr>" +
        "<th>" + esc(t.rawThMetric) + "</th>" +
        "<th>" + esc(t.rawTh2024) + "</th>" +
        "<th>" + esc(t.rawTh2025) + "</th>" +
        "<th>" + esc(t.rawThChange) + "</th>" +
        "<th>" + esc(t.rawThSource) + "</th>" +
        "</tr></thead><tbody>" + mRows + "</tbody></table></div>" +

        "<div class='note-box' style='margin-bottom:14px;'>" +
        "<h4>" + esc(t.boxVerdicts) + "</h4>" +
        "<p><strong>Q1 (" + esc(q1Label) + "):</strong> " + esc(q1Basis) + "</p>" +
        "<p><strong>Q2 (" + esc(q2Label) + "):</strong> " + esc(q2Basis) + "</p>" +
        "</div>" +

        "<div class='notes-grid'>" +
        "<div class='note-box'><h4>" + esc(t.boxOps) + "</h4>" +
        "<p><strong>2025:</strong> " + esc(ops25) + "</p>" +
        "<p><strong>2024:</strong> " + esc(ops24) + "</p></div>" +
        "<div class='note-box'><h4>" + esc(t.boxAccounting) + "</h4>" +
        "<p><strong>2025:</strong> " + esc(acc25) + "</p>" +
        "<p><strong>2024:</strong> " + esc(acc24) + "</p></div>" +
        "</div>" +

        "<details class='prov-details'><summary>" + esc(t.provSummary) + " (" + cSrcs.length + ")</summary>" +
        "<div class='raw-table-wrap' style='margin-top:10px;margin-bottom:0;'><table class='raw-table'>" +
        "<thead><tr>" + t.provCols.map(function (c) { return "<th>" + esc(c) + "</th>"; }).join("") + "</tr></thead>" +
        "<tbody>" + provRows + "</tbody></table></div></details>" +
        "</article>";
    }

    function renderExplorer() {
      var lang = state.lang;
      var t = I18N[lang];
      var btns = DATA.decisions.map(function (d) {
        var label = (lang === "zh" ? d.country_zh : d.country_en) + " (" + d.operation + ")";
        var pressed = (!state.showAllCountries && state.selectedCountry === d.country_en) ? "true" : "false";
        return "<button type='button' class='country-tab' data-country='" + esc(d.country_en) + "' aria-pressed='" + pressed + "'>" + esc(label) + "</button>";
      });
      btns.push(
        "<button type='button' class='filter-btn' id='btn-toggle-all' aria-pressed='" + (state.showAllCountries ? "true" : "false") + "'>" +
        esc(state.showAllCountries ? t.showAllBtnOn : t.showAllBtnOff) + "</button>"
      );
      var bar = document.getElementById("country-selector-bar");
      bar.innerHTML = btns.join("");

      Array.prototype.forEach.call(bar.querySelectorAll(".country-tab"), function (b) {
        b.addEventListener("click", function () {
          state.selectedCountry = b.getAttribute("data-country");
          state.showAllCountries = false;
          renderAll();
        });
      });

      var toggleAll = document.getElementById("btn-toggle-all");
      if (toggleAll) {
        toggleAll.addEventListener("click", function () {
          state.showAllCountries = !state.showAllCountries;
          renderAll();
        });
      }

      var toShow = state.showAllCountries
        ? DATA.decisions
        : DATA.decisions.filter(function (d) { return d.country_en === state.selectedCountry; });
      document.getElementById("country-detail-container").innerHTML = toShow.map(function (d) {
        return buildCountryDetailHTML(d, lang);
      }).join("");
    }

    function renderAll() {
      renderStaticText();
      renderMatrix();
      renderBars();
      renderExplorer();
    }

    document.getElementById("btn-lang-en").addEventListener("click", function () {
      state.lang = "en";
      renderAll();
    });
    document.getElementById("btn-lang-zh").addEventListener("click", function () {
      state.lang = "zh";
      renderAll();
    });

    renderAll();
  })();
  </script>
</body>
</html>
"""


def build_html_report(
    master_rows: list[dict[str, str]],
    decisions: list[dict[str, str]],
    source_rows: list[dict[str, str]],
) -> str:
    payload = {
        "master_rows": master_rows,
        "decisions": decisions,
        "sources": source_rows,
    }
    json_str = json.dumps(payload, ensure_ascii=False, indent=2)
    # Prevent accidental </script> termination inside JSON string
    json_str = json_str.replace("</", "<\\/")
    noscript_rows = build_noscript_rows(decisions)
    return (
        HTML_TEMPLATE
        .replace("__JSON_PAYLOAD__", json_str)
        .replace("__NOSCRIPT_ROWS__", noscript_rows)
    )


def verify_html_report(
    html_path: Path,
    master_rows: list[dict[str, str]],
    decisions: list[dict[str, str]],
    source_rows: list[dict[str, str]],
) -> None:
    assert html_path.is_file(), "AidVolume.html is missing"
    html = html_path.read_text(encoding="utf-8")

    assert not re.search(r'<(?:script|img|iframe)\b[^>]*\bsrc=["\']https?://', html, re.I), (
        "External script/img/iframe src detected in AidVolume.html"
    )
    assert not re.search(r'<link\b[^>]*\bhref=["\']https?://', html, re.I), (
        "External link href detected in AidVolume.html"
    )
    assert "@import" not in html.lower(), "External CSS @import detected in AidVolume.html"
    assert 'name="viewport"' in html, "Mobile viewport meta tag missing in AidVolume.html"
    assert 'id="btn-lang-en"' in html and 'id="btn-lang-zh"' in html, (
        "Bilingual toggle buttons missing in AidVolume.html"
    )

    m = re.search(
        r'<script id="aidvolume-data" type="application/json">\s*(\{.*?\})\s*</script>',
        html,
        re.S,
    )
    assert m is not None, "Missing <script id='aidvolume-data' type='application/json'> block in AidVolume.html"
    raw_json = m.group(1).replace("<\\/", "</")
    payload = json.loads(raw_json)

    assert len(payload["master_rows"]) == 16, "HTML payload master_rows length != 16"
    assert len(payload["decisions"]) == 8, "HTML payload decisions length != 8"
    assert payload["master_rows"] == master_rows, "HTML embedded master_rows differ from country_year_16rows.csv"
    assert payload["decisions"] == decisions, "HTML embedded decisions differ from country_decisions.csv"
    assert payload["sources"] == source_rows, "HTML embedded sources differ from sources_clean.csv"


def main() -> None:
    write_mode = "--write" in sys.argv[1:]

    master_path = BASE_DIR / "country_year_16rows.csv"
    sources_path = BASE_DIR / "sources_clean.csv"
    decisions_path = BASE_DIR / "country_decisions.csv"
    html_path = BASE_DIR / "AidVolume.html"

    master_rows = load_csv(master_path)
    source_rows = load_csv(sources_path)
    verify_sources(master_rows, source_rows)

    rebuilt_decisions = build_decisions_from_master(master_rows)

    q1_counts = {"CONFIRMED": 0, "EXCLUDED": 0, "INSUFFICIENT_DATA": 0}
    q2_counts = {"CONFIRMED": 0, "EXCLUDED": 0, "INSUFFICIENT_DATA": 0}
    for d in rebuilt_decisions:
        q1_counts[d["q1_status_code"]] += 1
        q2_counts[d["q2_status_code"]] += 1

    assert q1_counts == {"CONFIRMED": 0, "EXCLUDED": 4, "INSUFFICIENT_DATA": 4}, (
        f"Unexpected Q1 tally: {q1_counts}"
    )
    assert q2_counts == {"CONFIRMED": 1, "EXCLUDED": 5, "INSUFFICIENT_DATA": 2}, (
        f"Unexpected Q2 tally: {q2_counts}"
    )

    rebuilt_html = build_html_report(master_rows, rebuilt_decisions, source_rows)

    if write_mode:
        write_csv(decisions_path, rebuilt_decisions)
        html_path.write_text(rebuilt_html, encoding="utf-8")
        print(f"Wrote {decisions_path.name} ({len(rebuilt_decisions)} countries).")
        print(f"Wrote {html_path.name} ({len(rebuilt_html.encode('utf-8')):,} bytes).")
    else:
        existing_decisions = load_csv(decisions_path)
        assert existing_decisions == rebuilt_decisions, (
            "country_decisions.csv does not match rebuilt decisions from country_year_16rows.csv"
        )
        assert html_path.is_file(), "AidVolume.html is missing (run with --write to generate)"
        assert html_path.read_text(encoding="utf-8") == rebuilt_html, (
            "AidVolume.html differs from deterministic rebuild output"
        )

    verify_html_report(html_path, master_rows, rebuilt_decisions, source_rows)
    print(f"Verified {sources_path.name} ({len(source_rows)} provenance rows).")
    print(f"Verified {html_path.name} (offline single-file & 100% CSV parity).")

    print("\n=== AIDATLAS EIGHT-COUNTRY SUMMARY ===")
    print(f"Q1 (In-kind headcount UP & distributed mt DOWN) : {q1_counts}")
    print(f"Q2 (Post-Batch-1: Total reach UP & all 3 DOWN)  : {q2_counts}")
    for d in rebuilt_decisions:
        print(
            f"  - {d['country_en']} ({d['operation']}): "
            f"Q1={d['q1_status_en']}/{d['q1_status_zh']} | "
            f"Q2={d['q2_status_en']}/{d['q2_status_zh']}"
        )
    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
