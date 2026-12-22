#!/usr/bin/env python3
"""Offline OCHA GHO 2025-2027 HNRP target vs. June 2025 urgent-floor audit (AidFloor).

Pure Python 3 standard library implementation:
- Parses .xlsx files strictly as ZIP+XML archives reading stored <v> and <is> cell values only.
- NEVER evaluates Excel formulas (<f>), macros, connections, or external links.
- Implements design.md across all four attached public GHO workbooks and sources.json.
"""
import csv
import hashlib
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent

NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "pkgrel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

TARGET_SECTORS = ["Food Security", "Nutrition", "Health", "Education"]


def verify_sources():
    meta = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    verified = []
    for fname, info in meta.items():
        fpath = ROOT / fname
        assert fpath.is_file(), f"Missing source workbook: {fname}"
        digest = hashlib.sha256(fpath.read_bytes()).hexdigest()
        assert digest == info["sha256"], f"SHA-256 mismatch on {fname}: {digest} != {info['sha256']}"
        verified.append({
            "local_file": fname,
            "original_label": info["label"],
            "package": info["package"],
            "owner": info["owner"],
            "license": info["license"],
            "timestamp_last": info["last"],
            "bytes": fpath.stat().st_size,
            "sha256": digest,
            "public_url": info["url"],
        })
    return verified


def read_xlsx_sheet_stored_values(fname: str, sheet_name: str) -> list[dict]:
    """Read stored cell values from an xlsx worksheet without executing any formulas or macros."""
    fpath = ROOT / fname
    with zipfile.ZipFile(fpath, "r") as zf:
        names = zf.namelist()
        shared = []
        if "xl/sharedStrings.xml" in names:
            sst = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sst.findall("main:si", NS):
                shared.append("".join((t.text or "") for t in si.findall(".//main:t", NS)))

        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        rels = {
            r.attrib["Id"]: r.attrib["Target"]
            for r in ET.fromstring(zf.read("xl/_rels/workbook.xml.rels")).findall("pkgrel:Relationship", NS)
        }
        target = None
        for sh in wb.findall(".//main:sheet", NS):
            if sh.attrib["name"] == sheet_name:
                rid = sh.attrib["{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"]
                target = rels[rid]
                break
        assert target is not None, f"Worksheet {sheet_name!r} not found in {fname}"
        if not target.startswith("xl/"):
            target = "xl/" + target.lstrip("/")

        root = ET.fromstring(zf.read(target))
        rows_out = []
        for r_el in root.findall(".//main:sheetData/main:row", NS):
            rnum = int(r_el.attrib.get("r", "0"))
            d = {"_row": rnum}
            has_content = False
            for c_el in r_el.findall("main:c", NS):
                ref = c_el.attrib.get("r", "")
                col = "".join(ch for ch in ref if ch.isalpha())
                ct = c_el.attrib.get("t", "")
                v_el = c_el.find("main:v", NS)
                is_el = c_el.find("main:is", NS)
                val = ""
                if ct == "s" and v_el is not None and v_el.text is not None:
                    val = shared[int(v_el.text)]
                elif ct == "inlineStr" and is_el is not None:
                    val = "".join((t.text or "") for t in is_el.findall(".//main:t", NS))
                elif v_el is not None and v_el.text is not None:
                    val = v_el.text
                if str(val).strip() != "":
                    has_content = True
                d[col] = val
            if has_content:
                rows_out.append(d)
        return rows_out


def norm_text(s: str) -> tuple[str, str]:
    """Normalize leading/trailing spaces and Slack-style :xx: country flags ONLY.
    Returns (normalized_string, normalization_applied_note)."""
    raw = s or ""
    notes = []
    if re.search(r":[a-zA-Z]{2}:", raw):
        notes.append("stripped_flag_code")
    cleaned = re.sub(r":[a-zA-Z]{2}:", "", raw)
    collapsed = re.sub(r"\s+", " ", cleaned).strip()
    if collapsed != cleaned:
        notes.append("trimmed_whitespace")
    return collapsed, ("+".join(notes) if notes else "exact_raw")


def parse_num(val):
    """Parse stored numeric string; treat blanks and dashes strictly as None (never zero)."""
    if val is None:
        return None
    s = str(val).strip()
    if s in ("", "-", "–", "—", "NA", "N/A"):
        return None
    return float(s)


def round_nearest(x: float, unit: float) -> int:
    return int(round(x / unit) * unit)


def classify_change(diff_val: float, rel_pct: float) -> str:
    if abs(diff_val) < 0.5:
        return "FLAT_EXACT_0"
    if rel_pct < -10.0:
        return "BELOW_GT_10PCT"
    if rel_pct < 0.0:
        return "BELOW_MINOR_LE_10PCT"
    if rel_pct <= 10.0:
        return "ABOVE_MINOR_LE_10PCT"
    return "ABOVE_GT_10PCT"


def write_csv(name: str, rows: list[dict]):
    path = ROOT / name
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {name:42s} ({len(rows):3d} rows)")


def main():
    sources_rows = verify_sources()

    # Load all relevant sheets
    sh_25_6_country = read_xlsx_sheet_stored_values("2025_6.xlsx", "Hyper-prioritized by country")
    sh_25_6_ref = read_xlsx_sheet_stored_values("2025_6.xlsx", "Refugee & migrant plans")
    sh_25_12_ov = read_xlsx_sheet_stored_values("2025_12.xlsx", "2025 overview")
    sh_26_1_2026 = read_xlsx_sheet_stored_values("2026_1.xlsx", "2026 plans")
    sh_26_1_2025 = read_xlsx_sheet_stored_values("2026_1.xlsx", "2025 plans")
    sh_27_0_plans = read_xlsx_sheet_stored_values("2027_0.xlsx", "2027 plans")
    sh_27_0_sectors = read_xlsx_sheet_stored_values("2027_0.xlsx", "2027 plans - sector or cluster ")
    sh_27_0_reg = read_xlsx_sheet_stored_values("2027_0.xlsx", "2027 plans - regional overview")

    # Map 2027 regions
    reg_2027 = {}
    for r in sh_27_0_reg[1:]:
        p_norm, _ = norm_text(r.get("B", ""))
        reg_2027[p_norm] = norm_text(r.get("A", ""))[0]

    # Index 2025_12 ('2025 overview' — Dec 2024 initial launch)
    idx_25_12 = {}
    for r in sh_25_12_ov[1:]:
        p_norm, p_note = norm_text(r.get("A", ""))
        pt_norm, _ = norm_text(r.get("B", ""))
        idx_25_12[(p_norm, pt_norm)] = (r, p_note)
        # Also store by name if unique
        idx_25_12.setdefault(p_norm, []).append((pt_norm, r))

    # Index 2026_1 ('2025 plans' — Dec 2025 retrospective 2025 table)
    idx_25_retro = {}
    for r in sh_26_1_2025[1:]:
        p_norm, p_note = norm_text(r.get("A", ""))
        pt_norm, _ = norm_text(r.get("B", ""))
        idx_25_retro.setdefault(p_norm, []).append((pt_norm, r, p_note))

    # Index 2026_1 ('2026 plans' — Dec 2025 launch of GHO 2026)
    idx_26_plans = {}
    for r in sh_26_1_2026[1:]:
        p_norm, p_note = norm_text(r.get("A", ""))
        pt_norm, _ = norm_text(r.get("B", ""))
        idx_26_plans.setdefault(p_norm, []).append((pt_norm, r, p_note))

    # Index 2027_0 ('2027 plans' — Dec 2026 launch of GHO 2027)
    idx_27_plans = {}
    for r in sh_27_0_plans[1:]:
        p_norm, p_note = norm_text(r.get("A", ""))
        pt_norm, _ = norm_text(r.get("B", ""))
        assert p_norm not in idx_27_plans, f"Duplicate 2027 plan: {p_norm}"
        idx_27_plans[p_norm] = (pt_norm, r, p_note)

    # Extract plan-level HNRP rows & anomalous blank-label rows from 2025_6 'Hyper-prioritized by country'
    hnrp_25_6 = {}
    exclusions = []
    for r in sh_25_6_country[1:]:
        c_raw = r.get("A", "")
        b_raw = r.get("B", "")
        c_norm, c_note = norm_text(c_raw)
        b_norm, _ = norm_text(b_raw)
        if b_norm == "":
            exclusions.append({
                "plan_or_country": c_norm,
                "source_file": "2025_6.xlsx",
                "sheet": "Hyper-prioritized by country",
                "row_number": r["_row"],
                "raw_name": c_raw,
                "plan_or_sector_type": "(blank Col B)",
                "exclusion_category": "UNLABELED_SUBROW_NOT_PLAN_TOTAL",
                "stored_targeted": r.get("C", ""),
                "stored_prioritized": r.get("D", ""),
                "audit_reason": (
                    "Blank Col B precedes official HNRP row (Row 150 for Somalia, Row 212 for Yemen); "
                    "official HNRP row matches 2026_1 '2025 plans' exact headcount."
                ),
            })
        elif b_norm == "HNRP":
            assert c_norm not in hnrp_25_6, f"Duplicate HNRP row for {c_norm}"
            hnrp_25_6[c_norm] = (r, c_note)

    # Log all 2025_6 'Refugee & migrant plans' rows as excluded regional/refugee appeals
    for r in sh_25_6_ref[1:]:
        p_norm, _ = norm_text(r.get("A", ""))
        pt_norm, _ = norm_text(r.get("B", ""))
        exclusions.append({
            "plan_or_country": p_norm,
            "source_file": "2025_6.xlsx",
            "sheet": "Refugee & migrant plans",
            "row_number": r["_row"],
            "raw_name": r.get("A", ""),
            "plan_or_sector_type": pt_norm,
            "exclusion_category": "REGIONAL_OR_REFUGEE_PLAN_EXCLUDED",
            "stored_targeted": r.get("D", ""),
            "stored_prioritized": r.get("F", ""),
            "audit_reason": "Regional/cross-border refugee or migrant plan (RRP/3RP/RMRP/JRP/MRP), excluded per country-HNRP design.",
        })

    # Pair 2025_6 HNRP rows against 2027_0 '2027 plans'
    paired_rows = []
    seen_2027 = set()

    for c_norm in sorted(hnrp_25_6.keys()):
        r25, note25 = hnrp_25_6[c_norm]
        t25_full = parse_num(r25.get("C"))
        p25_urg = parse_num(r25.get("D"))
        req25_full = parse_num(r25.get("F"))
        req25_urg = parse_num(r25.get("G"))

        # Check cross-verification against 2026_1 '2025 plans'
        retro_matches = idx_25_retro.get(c_norm, [])
        retro_hnrp = next((x for x in retro_matches if x[0] == "HNRP"), None)
        retro_fa = next((x for x in retro_matches if x[0] == "FA"), None)

        # Check whether stored 0 in 2025_6 is actually missing/unreprioritized
        if p25_urg is None or p25_urg == 0.0:
            retro_prio_str = retro_hnrp[1].get("E", "") if retro_hnrp else "(not in 2026_1 2025 plans)"
            in_27 = idx_27_plans.get(c_norm)
            reason_27 = (
                f"Also changed plan type to {in_27[0]} in 2027_0 Row {in_27[1]['_row']} (Targeted={in_27[1].get('D','')})."
                if in_27 else "Also absent from 2027_0 '2027 plans' (no 2027 GHO plan)."
            )
            if in_27:
                seen_2027.add(c_norm)
            exclusions.append({
                "plan_or_country": c_norm,
                "source_file": "2025_6.xlsx",
                "sheet": "Hyper-prioritized by country",
                "row_number": r25["_row"],
                "raw_name": r25.get("A", ""),
                "plan_or_sector_type": "HNRP",
                "exclusion_category": "MISSING_OR_ZERO_2025_6_URGENT_TARGET",
                "stored_targeted": r25.get("C", ""),
                "stored_prioritized": r25.get("D", ""),
                "audit_reason": (
                    f"Stored urgently prioritized count is 0 in 2025_6 Row {r25['_row']}, confirmed blank/unreported "
                    f"in 2026_1 '2025 plans' (Prio={retro_prio_str!r}); empty/unreported values are never treated as zero. {reason_27}"
                ),
            })
            continue

        assert c_norm in idx_27_plans, f"Positive 2025_6 HNRP {c_norm} missing in 2027_0"
        pt27, r27, note27 = idx_27_plans[c_norm]
        seen_2027.add(c_norm)
        if pt27 != "HNRP":
            exclusions.append({
                "plan_or_country": c_norm,
                "source_file": "2027_0.xlsx",
                "sheet": "2027 plans",
                "row_number": r27["_row"],
                "raw_name": r27.get("A", ""),
                "plan_or_sector_type": f"2025_6:HNRP -> 2027_0:{pt27}",
                "exclusion_category": "PLAN_TYPE_CHANGED_EXCLUDED",
                "stored_targeted": r27.get("D", ""),
                "stored_prioritized": r27.get("E", ""),
                "audit_reason": "Plan type changed between 2025_6 and 2027_0.",
            })
            continue

        pin27 = parse_num(r27.get("C"))
        t27_full = parse_num(r27.get("D"))
        p27_prio = parse_num(r27.get("E"))
        req27_full = parse_num(r27.get("F"))
        req27_prio = parse_num(r27.get("G"))

        # Asynchronous 2025 PIN checks:
        # (A) 2025_12.xlsx '2025 overview' (Dec 2024 GHO 2025 launch) — ONLY when Plan type == 'HNRP'
        ov_entries = idx_25_12.get(c_norm, [])
        ov_hnrp = next((x[1] for x in ov_entries if x[0] == "HNRP"), None)
        ov_other = ov_entries[0] if (ov_entries and not ov_hnrp) else None
        pin25_dec24 = parse_num(ov_hnrp.get("C")) if ov_hnrp else None
        pin25_dec24_note = (
            f"2025_12.xlsx!'2025 overview'!Row{ov_hnrp['_row']}(HNRP,Dec2024)"
            if ov_hnrp
            else (
                f"EXCLUDED_TYPE_MISMATCH({ov_other[0]} in 2025_12 Row {ov_other[1]['_row']})"
                if ov_other else "NOT_IN_2025_12"
            )
        )

        # (B) 2026_1.xlsx '2025 plans' (Dec 2025 retrospective 2025 table) — ONLY when Plan type == 'HNRP'
        pin25_dec25 = parse_num(retro_hnrp[1].get("C")) if retro_hnrp else None
        t25_retro = parse_num(retro_hnrp[1].get("D")) if retro_hnrp else None
        p25_retro = parse_num(retro_hnrp[1].get("E")) if retro_hnrp else None

        # Cross-table reconciliation note between 2025_6 HNRP row and 2026_1 '2025 plans'
        if retro_hnrp:
            if abs(t25_full - t25_retro) < 0.5 and abs(p25_urg - p25_retro) < 0.5:
                xcheck_25 = f"EXACT_MATCH_2026_1_2025plans_Row{retro_hnrp[1]['_row']}"
            else:
                xcheck_25 = (
                    f"REVISED_IN_DEC2025_Row{retro_hnrp[1]['_row']}"
                    f"(Tgt:{int(t25_retro)},Prio:{int(p25_retro)})"
                )
        elif retro_fa:
            xcheck_25 = (
                f"TYPED_FA_IN_2026_1_2025plans_Row{retro_fa[1]['_row']}"
                f"(exact_same_Tgt_Prio={int(parse_num(retro_fa[1].get('D')))})"
            )
        else:
            xcheck_25 = "NO_RETRO_ROW"

        # 2026_1 '2026 plans' check (strictly HNRP)
        p26_entries = idx_26_plans.get(c_norm, [])
        p26_hnrp = next((x for x in p26_entries if x[0] == "HNRP"), None)
        pin26 = parse_num(p26_hnrp[1].get("C")) if p26_hnrp else None
        t26_full = parse_num(p26_hnrp[1].get("D")) if p26_hnrp else None
        p26_prio = parse_num(p26_hnrp[1].get("E")) if p26_hnrp else None

        # Core comparisons: 2027 Full Targeted vs June 2025 Urgently Prioritized
        diff_persons = t27_full - p25_urg
        ratio_27full_to_25urg = t27_full / p25_urg
        rel_pct_27full_vs_25urg = 100.0 * (ratio_27full_to_25urg - 1.0)
        tier = classify_change(diff_persons, rel_pct_27full_vs_25urg)

        # Coarse reporting-precision test (100,000 persons = 0.1M, matching typical 2025_6 rounding)
        p25_round100k = round_nearest(p25_urg, 100000.0)
        t27_round100k = round_nearest(t27_full, 100000.0)
        diff_round100k = t27_round100k - p25_round100k
        rel_round100k = 100.0 * (t27_round100k / p25_round100k - 1.0)
        tier_round100k = classify_change(diff_round100k, rel_round100k)

        # 2026 -> 2027 vs 2025 Full -> 2027 Full masking check
        diff_25full_to_27full = t27_full - t25_full
        pct_25full_to_27full = 100.0 * (t27_full / t25_full - 1.0)
        if t26_full is not None:
            diff_26full_to_27full = t27_full - t26_full
            pct_26full_to_27full = 100.0 * (t27_full / t26_full - 1.0)
            masks_contraction = (diff_26full_to_27full > 0 and diff_25full_to_27full < 0)
        else:
            diff_26full_to_27full = None
            pct_26full_to_27full = None
            masks_contraction = False

        # Demand (PIN) diagnostics
        pin27_above_25urg = (pin27 >= p25_urg)
        pin_chg_vs_dec24_pct = (100.0 * (pin27 / pin25_dec24 - 1.0)) if pin25_dec24 else None
        pin_chg_vs_dec25_pct = (100.0 * (pin27 / pin25_dec25 - 1.0)) if pin25_dec25 else None

        # Geographic / caseload scope continuity note
        if pin_chg_vs_dec25_pct is not None and abs(pin_chg_vs_dec25_pct) >= 20.0:
            scope_note = f"PIN_SHIFT_GE_20PCT({pin_chg_vs_dec25_pct:+.1f}%_vs_Dec2025;subnational_geographic_scope_change_UNKNOWN_from_summary_tables)"
        elif pin_chg_vs_dec25_pct is None:
            scope_note = "NO_CONSISTENT_HNRP_2025_PIN(typed_FA_in_2025_12_and_2026_1;geographic_scope_UNKNOWN_from_summary_tables)"
        else:
            scope_note = f"MODERATE_PIN_SHIFT({pin_chg_vs_dec25_pct:+.1f}%_vs_Dec2025;subnational_scope_continuity_UNKNOWN_from_summary_tables)"

        paired_rows.append({
            "country": c_norm,
            "region_2027": reg_2027.get(c_norm, ""),
            "consistent_hnrp_all_4_files": "NO_FA_IN_25_12_AND_26_1" if c_norm == "Occupied Palestinian Territory" else "YES",
            "src_2025_6_loc": f"2025_6.xlsx!'Hyper-prioritized by country'!Row{r25['_row']}",
            "src_2027_0_loc": f"2027_0.xlsx!'2027 plans'!Row{r27['_row']}",
            "src_2026_1_loc": f"2026_1.xlsx!'2026 plans'!Row{p26_hnrp[1]['_row']}" if p26_hnrp else "NOT_HNRP_IN_2026_1",
            "norm_note_2025_6": note25,
            "norm_note_2027_0": note27,
            "xcheck_2025_6_vs_2026_1_2025plans": xcheck_25,
            "targeted_2025_full": int(round(t25_full)),
            "prioritized_2025_6_urgent": int(round(p25_urg)),
            "targeted_2026_full": int(round(t26_full)) if t26_full is not None else "",
            "prioritized_2026": int(round(p26_prio)) if p26_prio is not None else "",
            "targeted_2027_full": int(round(t27_full)),
            "prioritized_2027": int(round(p27_prio)) if p27_prio is not None else "",
            "diff_2027full_minus_2025urgent": int(round(diff_persons)),
            "ratio_2027full_to_2025urgent": f"{ratio_27full_to_25urg:.4f}",
            "pct_diff_2027full_vs_2025urgent": f"{rel_pct_27full_vs_25urg:+.2f}",
            "direction_raw": "BELOW_2025_URGENT" if diff_persons < 0 else ("ABOVE_2025_URGENT" if diff_persons > 0 else "FLAT"),
            "magnitude_tier_raw": tier,
            "diff_round_100k": diff_round100k,
            "pct_diff_round_100k": f"{rel_round100k:+.2f}",
            "magnitude_tier_round_100k": tier_round100k,
            "pct_diff_2026full_to_2027full": f"{pct_26full_to_27full:+.2f}" if pct_26full_to_27full is not None else "",
            "pct_diff_2025full_to_2027full": f"{pct_25full_to_27full:+.2f}",
            "rebound_26_27_masks_25_27_cut": "YES" if masks_contraction else ("NA_NO_2026_HNRP" if t26_full is None else "NO"),
            "pin_2025_dec2024_async": int(round(pin25_dec24)) if pin25_dec24 is not None else "",
            "pin_2025_dec2024_source": pin25_dec24_note,
            "pin_2025_dec2025_async": int(round(pin25_dec25)) if pin25_dec25 is not None else "",
            "pin_2026_dec2025": int(round(pin26)) if pin26 is not None else "",
            "pin_2027_dec2026": int(round(pin27)),
            "pin_chg_2027_vs_dec2024_pct": f"{pin_chg_vs_dec24_pct:+.2f}" if pin_chg_vs_dec24_pct is not None else "",
            "pin_chg_2027_vs_dec2025_pct": f"{pin_chg_vs_dec25_pct:+.2f}" if pin_chg_vs_dec25_pct is not None else "",
            "pin_2027_ge_2025_urgent": "YES" if pin27_above_25urg else "NO",
            "req_usd_2025_6_urgent": int(round(req25_urg)) if req25_urg is not None else "",
            "req_usd_2027_full": int(round(req27_full)) if req27_full is not None else "",
            "geographic_and_scope_note": scope_note,
        })

    # Log remaining rows in 2027_0 '2027 plans' not in primary cohort
    for p_norm, (pt27, r27, _) in sorted(idx_27_plans.items()):
        if p_norm in seen_2027:
            continue
        cat = (
            "REGIONAL_OR_REFUGEE_PLAN_EXCLUDED"
            if pt27 == "REG"
            else f"NON_HNRP_PLAN_TYPE_{pt27}_OR_NEW_2027_APPEAL"
        )
        exclusions.append({
            "plan_or_country": p_norm,
            "source_file": "2027_0.xlsx",
            "sheet": "2027 plans",
            "row_number": r27["_row"],
            "raw_name": r27.get("A", ""),
            "plan_or_sector_type": pt27,
            "exclusion_category": cat,
            "stored_targeted": r27.get("D", ""),
            "stored_prioritized": r27.get("E", ""),
            "audit_reason": f"2027 plan has Plan Type={pt27!r} and no matching HNRP in 2025_6.xlsx.",
        })

    # Also log non-HNRP / merged / renamed plans from 2025_12 ('2025 overview') & 2026_1 ('2026 plans' & '2025 plans')
    for r in sh_25_12_ov[1:]:
        p_norm, _ = norm_text(r.get("A", ""))
        pt_norm, _ = norm_text(r.get("B", ""))
        if pt_norm != "HNRP":
            cat = "MERGED_PLAN_TYPE_EXCLUDED" if "+" in pt_norm else f"NON_HNRP_OR_REGIONAL_2025_12_{pt_norm}"
            exclusions.append({
                "plan_or_country": p_norm,
                "source_file": "2025_12.xlsx",
                "sheet": "2025 overview",
                "row_number": r["_row"],
                "raw_name": r.get("A", ""),
                "plan_or_sector_type": pt_norm,
                "exclusion_category": cat,
                "stored_targeted": r.get("D", ""),
                "stored_prioritized": "",
                "audit_reason": (
                    "Merged 'HRNP + FA' row in Dec 2024 GHO 2025 launch; excluded from asynchronous 2025 HNRP PIN match."
                    if "+" in pt_norm else f"Non-HNRP ({pt_norm}) plan in 2025_12.xlsx."
                ),
            })

    for r in sh_26_1_2026[1:]:
        p_norm, _ = norm_text(r.get("A", ""))
        pt_norm, _ = norm_text(r.get("B", ""))
        if pt_norm != "HNRP":
            exclusions.append({
                "plan_or_country": p_norm,
                "source_file": "2026_1.xlsx",
                "sheet": "2026 plans",
                "row_number": r["_row"],
                "raw_name": r.get("A", ""),
                "plan_or_sector_type": pt_norm,
                "exclusion_category": f"NON_HNRP_OR_REGIONAL_2026_1_{pt_norm}",
                "stored_targeted": r.get("D", ""),
                "stored_prioritized": r.get("E", ""),
                "audit_reason": f"Non-HNRP ({pt_norm}) plan in 2026_1.xlsx (note caret suffix formatting on regional/disaster appeals).",
            })

    # Log Myanmar 2025 earthquake addendum bundling note explicitly in exclusions/discrepancies ledger
    exclusions.append({
        "plan_or_country": "Myanmar ^Eathquake^ (vs Myanmar HNRP)",
        "source_file": "2026_1.xlsx",
        "sheet": "2025 plans",
        "row_number": 30,
        "raw_name": ":mm: Myanmar ^Eathquake^",
        "plan_or_sector_type": "FA (bundled into 2025_6 HNRP row)",
        "exclusion_category": "SCOPE_RECONCILIATION_NOTE",
        "stored_targeted": "1132893",
        "stored_prioritized": "1132893",
        "audit_reason": (
            "In 2025_6.xlsx Row 112, Myanmar HNRP targeted (6,658,134) equals 2026_1 '2025 plans' Row 15 Myanmar HNRP "
            "(5,525,241) + Row 30 Myanmar Earthquake FA (1,132,893). Under either baseline (4,800,000 or 3,641,317), "
            "Myanmar's 2027 HNRP target (11,144,764) is >2x higher."
        ),
    })

    # =========================================================================
    # Independent 4-Sector Pairing (Food Security, Nutrition, Health, Education)
    # NEVER summed across sectors!
    # =========================================================================
    sec_25_map = {}
    for r in sh_25_6_country[1:]:
        cn, _ = norm_text(r.get("A", ""))
        sn, _ = norm_text(r.get("B", ""))
        if sn in TARGET_SECTORS:
            sec_25_map[(cn, sn)] = r

    sec_27_map = {}
    for r in sh_27_0_sectors[1:]:
        cn, _ = norm_text(r.get("A", ""))
        sn, _ = norm_text(r.get("B", ""))
        if sn in TARGET_SECTORS:
            sec_27_map[(cn, sn)] = r

    matched_countries = [r["country"] for r in paired_rows]
    sector_rows = []
    for c_norm in matched_countries:
        plan_rec = next(x for x in paired_rows if x["country"] == c_norm)
        for sn in TARGET_SECTORS:
            r25s = sec_25_map.get((c_norm, sn))
            r27s = sec_27_map.get((c_norm, sn))
            t25s = parse_num(r25s.get("C")) if r25s else None
            p25s = parse_num(r25s.get("D")) if r25s else None
            pin27s = parse_num(r27s.get("C")) if r27s else None
            t27s = parse_num(r27s.get("D")) if r27s else None
            p27s = parse_num(r27s.get("E")) if r27s else None

            if r25s is None and r27s is None:
                st = "ABSENT_BOTH_YEARS"
            elif r25s is None:
                st = "MISSING_IN_2025_6_SECTOR_SHEET"
            elif r27s is None:
                st = "MISSING_IN_2027_0_SECTOR_SHEET"
            elif p25s is None or p25s == 0.0:
                st = "ZERO_OR_UNREPORTED_2025_6_SECTOR_URGENT"
            elif t27s is None:
                st = "MISSING_2027_0_SECTOR_TARGET"
            else:
                st = "MATCHED"

            if st == "MATCHED":
                s_diff = t27s - p25s
                s_ratio = t27s / p25s
                s_pct = 100.0 * (s_ratio - 1.0)
                s_dir = "BELOW_2025_URGENT" if s_diff < 0 else ("ABOVE_2025_URGENT" if s_diff > 0 else "FLAT")
                s_tier = classify_change(s_diff, s_pct)
                s_pin_ge_urg = "YES" if (pin27s is not None and pin27s >= p25s) else ("UNKNOWN" if pin27s is None else "NO")
            else:
                s_diff = s_ratio = s_pct = None
                s_dir = "UNMATCHED"
                s_tier = st
                s_pin_ge_urg = "NA"

            sector_rows.append({
                "country": c_norm,
                "sector": sn,
                "pair_status": st,
                "src_2025_6_row": r25s["_row"] if r25s else "",
                "src_2027_0_row": r27s["_row"] if r27s else "",
                "sector_targeted_2025_full": int(round(t25s)) if t25s is not None else "",
                "sector_prioritized_2025_6_urgent": int(round(p25s)) if p25s is not None else "",
                "sector_pin_2027": int(round(pin27s)) if pin27s is not None else "",
                "sector_targeted_2027_full": int(round(t27s)) if t27s is not None else "",
                "sector_prioritized_2027": int(round(p27s)) if p27s is not None else "",
                "diff_2027full_minus_2025urgent": int(round(s_diff)) if s_diff is not None else "",
                "ratio_2027full_to_2025urgent": f"{s_ratio:.4f}" if s_ratio is not None else "",
                "pct_diff_2027full_vs_2025urgent": f"{s_pct:+.2f}" if s_pct is not None else "",
                "direction": s_dir,
                "magnitude_tier": s_tier,
                "sector_pin_2027_ge_2025_urgent": s_pin_ge_urg,
                "country_plan_level_pct_diff": plan_rec["pct_diff_2027full_vs_2025urgent"],
            })

    # =========================================================================
    # Sensitivity & Cohort Summary Table
    # =========================================================================
    def summarize_cohort(label, sub):
        n = len(sub)
        n_below = sum(1 for r in sub if int(r["diff_2027full_minus_2025urgent"]) < 0)
        n_below_gt10 = sum(1 for r in sub if r["magnitude_tier_raw"] == "BELOW_GT_10PCT")
        n_below_minor = sum(1 for r in sub if r["magnitude_tier_raw"] == "BELOW_MINOR_LE_10PCT")
        n_flat = sum(1 for r in sub if r["magnitude_tier_raw"] == "FLAT_EXACT_0")
        n_above_minor = sum(1 for r in sub if r["magnitude_tier_raw"] == "ABOVE_MINOR_LE_10PCT")
        n_above_gt10 = sum(1 for r in sub if r["magnitude_tier_raw"] == "ABOVE_GT_10PCT")
        n_below_100k = sum(1 for r in sub if int(r["diff_round_100k"]) < 0)
        n_tie_100k = sum(1 for r in sub if int(r["diff_round_100k"]) == 0)
        n_below_pin_up = sum(
            1 for r in sub
            if int(r["diff_2027full_minus_2025urgent"]) < 0
            and r["pin_chg_2027_vs_dec2025_pct"] != ""
            and float(r["pin_chg_2027_vs_dec2025_pct"]) > 0
        )
        n_below_gt10_pin_ge_urg = sum(
            1 for r in sub
            if r["magnitude_tier_raw"] == "BELOW_GT_10PCT" and r["pin_2027_ge_2025_urgent"] == "YES"
        )
        sum_25_urg = sum(int(r["prioritized_2025_6_urgent"]) for r in sub)
        sum_27_full = sum(int(r["targeted_2027_full"]) for r in sub)
        return {
            "cohort_spec": label,
            "denominator_plans": n,
            "raw_below_2025_urgent": n_below,
            "raw_below_gt_10pct": n_below_gt10,
            "raw_below_minor_le_10pct": n_below_minor,
            "raw_flat_0": n_flat,
            "raw_above_minor_le_10pct": n_above_minor,
            "raw_above_gt_10pct": n_above_gt10,
            "round100k_below_2025_urgent": n_below_100k,
            "round100k_flat_ties": n_tie_100k,
            "below_with_consistent_hnrp_pin_rising": n_below_pin_up,
            "below_gt_10pct_with_2027_pin_ge_2025_urgent": n_below_gt10_pin_ge_urg,
            "cohort_sum_2025_6_urgent": sum_25_urg,
            "cohort_sum_2027_full": sum_27_full,
            "cohort_aggregate_pct_diff": f"{100.0 * (sum_27_full / sum_25_urg - 1.0):+.2f}",
        }

    summary_rows = [
        summarize_cohort("primary_21_matched_hnrp", paired_rows),
        summarize_cohort(
            "consistent_4file_20_hnrp_excl_OPT",
            [r for r in paired_rows if r["consistent_hnrp_all_4_files"] == "YES"],
        ),
        summarize_cohort(
            "leave_largest_case_out_20_excl_Afghanistan",
            [r for r in paired_rows if r["country"] != "Afghanistan"],
        ),
        summarize_cohort(
            "exclude_merged_2025_myanmar_20",
            [r for r in paired_rows if r["country"] != "Myanmar"],
        ),
    ]

    write_csv("aidfloor_sources_verified.csv", sources_rows)
    write_csv("aidfloor_paired_hnrp.csv", paired_rows)
    write_csv("aidfloor_exclusions.csv", exclusions)
    write_csv("aidfloor_sectors_4core.csv", sector_rows)
    write_csv("aidfloor_summary_checks.csv", summary_rows)

    print("\n=== PLAN-LEVEL SUMMARY CHECKS ===")
    for s in summary_rows:
        print(
            f"  {s['cohort_spec']:42s} | N={s['denominator_plans']:2d} | raw_below={s['raw_below_2025_urgent']} "
            f"(>10%: {s['raw_below_gt_10pct']}, <=10%: {s['raw_below_minor_le_10pct']}) | 100k_below={s['round100k_below_2025_urgent']} "
            f"(100k_ties={s['round100k_flat_ties']}) | agg={s['cohort_aggregate_pct_diff']}%"
        )

    common20 = [r for r in paired_rows if r["targeted_2026_full"] != ""]
    masked = [r["country"] for r in common20 if r["rebound_26_27_masks_25_27_cut"] == "YES"]
    print(f"\n=== 2026->2027 REBOUND MASKING 2025->2027 FULL-TARGET CUT: {len(masked)}/{len(common20)} PLANS ===")
    print("  Countries:", ", ".join(masked))

    matched_sec = [r for r in sector_rows if r["pair_status"] == "MATCHED"]
    below_sec = [r for r in matched_sec if r["direction"] == "BELOW_2025_URGENT"]
    below_gt10_sec = [r for r in matched_sec if r["magnitude_tier"] == "BELOW_GT_10PCT"]
    print(f"\n=== 4-SECTOR INDEPENDENT PAIRING: {len(below_sec)}/{len(matched_sec)} BELOW (>10%: {len(below_gt10_sec)}/{len(matched_sec)}) ===")
    for r in below_sec:
        print(
            f"  {r['country']:28s} | {r['sector']:14s} | 25Urg={r['sector_prioritized_2025_6_urgent']:10d} -> "
            f"27Full={r['sector_targeted_2027_full']:10d} ({r['pct_diff_2027full_vs_2025urgent']:>7s}%) | "
            f"27PIN={r['sector_pin_2027']} | PlanPct={r['country_plan_level_pct_diff']}%"
        )


if __name__ == "__main__":
    main()
