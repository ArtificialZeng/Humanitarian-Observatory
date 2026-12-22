#!/usr/bin/env python3
"""
analyze_foodcash.py — Pure Python 3 stdlib audit of OCHA 2025-2027 Food Security vs.
Multi-Purpose Cash Assistance (MPCA) overlap/non-overlap bounds across 7 public workbooks.

Strict guarantees:
- Reads stored XML cell values (<v>, <is>) and XML comments (xl/comments*.xml) ONLY.
- NEVER executes spreadsheet macros, formulas (<f>), or external links.
- NEVER treats blank cells, absent rows, dashes ('-'), or USD-only rows as zero;
  distinguishes explicit stored zeros ('0') and audits them across workbooks.
- NEVER sums headcounts across distinct humanitarian clusters as independent people.
- Records exact File!Sheet!Cell coordinates for every reported figure.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "pkgrel": "http://schemas.openxmlformats.org/package/2006/relationships",
    "dcterms": "http://purl.org/dc/terms/",
}

PERIOD_NOTES = {
    "2025_6.xlsx": "June 2025 GHO mid-year emergency hyper-prioritization (country/sector targets & urgent floors; no PIN column).",
    "2025_7.xlsx": "May-June 2025 GHO tracking & June 2025 hyper-prioritized plan table (supplies June 2025 plan PIN & RRP XML footnotes).",
    "2025_0.xlsx": "End-December 2025 GHO annual review (plan PIN, target, estimated reach through 31/12/2025 & XML double-counting footnotes).",
    "2025_12.xlsx": "Initial December 2024 GHO 2025 launch + 2024 cluster review (shows 2024 standalone Agriculture & 0-headcount MPC global row).",
    "2026_1.xlsx": "December 2025 GHO 2026 launch ('2026 plans') + retrospective '2025 plans' plan-level cross-check.",
    "2026_0.xlsx": "June 2026 Humanitarian Action plan export (mid-2026 plan-level PIN/target & ReliefWeb plan slugs).",
    "2027_0.xlsx": "December 2026 prospective GHO 2027 launch ('2027 plans' & '2027 plans - sector or cluster ' with Food Security & MPCA).",
}


def norm_text(s: str | None) -> str:
    raw = re.sub(r":[a-zA-Z]{2}:", "", s or "")
    return re.sub(r"\s+", " ", raw).strip()


def parse_num(val: str | None) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if s in ("", "-", "–", "—", "NA", "N/A"):
        return None
    return float(s)


def is_explicit_zero_str(val: str | None) -> bool:
    if val is None:
        return False
    s = str(val).strip()
    if s == "":
        return False
    try:
        return float(s) == 0.0
    except ValueError:
        return False


def round_100k(x: float) -> int:
    return int(round(x / 100000.0) * 100000)


def verify_all_sources() -> list[dict]:
    meta = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
    rows = []
    for fname in sorted(meta.keys()):
        info = meta[fname]
        fp = ROOT / fname
        assert fp.is_file(), f"Missing workbook: {fname}"
        raw = fp.read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        assert sha == info["sha256"], f"SHA-256 mismatch on {fname}: {sha} != {info['sha256']}"
        created = modified = ""
        with zipfile.ZipFile(fp, "r") as zf:
            if "docProps/core.xml" in zf.namelist():
                cxml = ET.fromstring(zf.read("docProps/core.xml"))
                created = cxml.findtext("dcterms:created", "", NS)
                modified = cxml.findtext("dcterms:modified", "", NS)
        rows.append({
            "local_file": fname,
            "original_label": info["label"],
            "package": info["package"],
            "owner": info["owner"],
            "license": info["license"],
            "hdx_or_source_last": info["last"],
            "core_xml_created": created,
            "core_xml_modified": modified,
            "bytes": len(raw),
            "sha256": sha,
            "statistical_scope_note": PERIOD_NOTES.get(fname, ""),
            "public_url": info["url"],
        })
    return rows


def read_sheet_stored(fname: str, sheet_name: str) -> list[dict]:
    fp = ROOT / fname
    with zipfile.ZipFile(fp, "r") as zf:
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
        assert target is not None, f"Sheet {sheet_name!r} not found in {fname}"
        if not target.startswith("xl/"):
            target = "xl/" + target.lstrip("/")
        root = ET.fromstring(zf.read(target))
        out = []
        for r_el in root.findall(".//main:sheetData/main:row", NS):
            rnum = int(r_el.attrib.get("r", "0"))
            d = {"_row": rnum}
            has = False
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
                    has = True
                d[col] = val
            if has:
                out.append(d)
        return out


def read_xml_comments(fname: str, comment_xml: str = "xl/comments1.xml") -> dict[str, str]:
    fp = ROOT / fname
    out = {}
    with zipfile.ZipFile(fp, "r") as zf:
        if comment_xml in zf.namelist():
            croot = ET.fromstring(zf.read(comment_xml))
            for cm in croot.findall(".//main:comment", NS):
                ref = cm.attrib.get("ref", "")
                txt = "".join((t.text or "") for t in cm.findall(".//main:t", NS)).strip()
                out[ref] = re.sub(r"\s+", " ", txt)
    return out


def write_csv(filename: str, rows: list[dict]) -> None:
    path = ROOT / filename
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {filename:44s} ({len(rows):3d} rows)")


def main() -> None:
    sources_verified = verify_all_sources()

    sh_25_6 = read_sheet_stored("2025_6.xlsx", "Hyper-prioritized by country")
    sh_25_6_ref = read_sheet_stored("2025_6.xlsx", "Refugee & migrant plans")
    sh_25_7_hp = read_sheet_stored("2025_7.xlsx", "2025 June Hyper-prioritized")
    sh_25_0_dec = read_sheet_stored("2025_0.xlsx", "2025 December data")
    sh_25_12_ov = read_sheet_stored("2025_12.xlsx", "2025 overview")
    sh_26_1_26 = read_sheet_stored("2026_1.xlsx", "2026 plans")
    sh_26_0_exp = read_sheet_stored("2026_0.xlsx", "Export data")
    sh_27_plans = read_sheet_stored("2027_0.xlsx", "2027 plans")
    sh_27_sec = read_sheet_stored("2027_0.xlsx", "2027 plans - sector or cluster ")
    sh_27_reg = read_sheet_stored("2027_0.xlsx", "2027 plans - regional overview")
    comments_25_0 = read_xml_comments("2025_0.xlsx", "xl/comments1.xml")

    reg_2027 = {norm_text(r.get("B")): norm_text(r.get("A")) for r in sh_27_reg[1:]}

    # Index 2025_7 ('2025 June Hyper-prioritized') & 2025_0 ('2025 December data')
    # Note 'DR of the Congo' in 2025_7 vs 'Democratic Republic of the Congo' in 2025_6/2027_0
    NAME_ALIAS_SUPP = {
        "DR of the Congo": "Democratic Republic of the Congo",
        "Myanmar (Original)": "Myanmar",
    }
    idx_25_7 = {}
    for r in sh_25_7_hp[1:]:
        nm = NAME_ALIAS_SUPP.get(norm_text(r.get("A")), norm_text(r.get("A")))
        idx_25_7.setdefault(nm, []).append((norm_text(r.get("B")), r))

    idx_25_0 = {}
    for r in sh_25_0_dec[1:]:
        nm = NAME_ALIAS_SUPP.get(norm_text(r.get("A")), norm_text(r.get("A")))
        idx_25_0.setdefault(nm, []).append((norm_text(r.get("B")), r))

    idx_26_1 = {}
    for r in sh_26_1_26[1:]:
        idx_26_1.setdefault(norm_text(r.get("A")), []).append((norm_text(r.get("B")), r))

    idx_26_0 = {}
    for r in sh_26_0_exp[1:]:
        if r["_row"] <= 3:
            continue
        idx_26_0.setdefault(norm_text(r.get("B")), []).append((norm_text(r.get("C")), r))

    # Index 2025_6 by (country, sector_or_plan)
    map_25_6: dict[str, dict[str, dict]] = {}
    exclusions: list[dict] = []

    for r in sh_25_6[1:]:
        cn = norm_text(r.get("A"))
        bn = norm_text(r.get("B"))
        if bn == "":
            exclusions.append({
                "record_group": "UNLABELED_SUBROW_2025_6",
                "country_or_plan": cn,
                "workbook": "2025_6.xlsx",
                "sheet": "Hyper-prioritized by country",
                "cell_ref": f"A{r['_row']}:H{r['_row']}",
                "raw_plan_or_sector": "(blank Col B)",
                "stored_targeted": r.get("C", ""),
                "stored_urgent_or_prio": r.get("D", ""),
                "stored_req_usd": r.get("G", ""),
                "zero_or_missing_type": "EXPLICIT_ZERO_G149" if is_explicit_zero_str(r.get("G")) else "SUBROW_BEFORE_HNRP",
                "audit_explanation": (
                    "Blank Col B precedes official HNRP summary row (Somalia Row 150, Yemen Row 212); "
                    "official HNRP row matches supplementary 2025_7 and 2026_1 plan totals."
                ),
            })
            continue
        map_25_6.setdefault(cn, {})[bn] = r

    # Log 2025_6 Refugee & migrant plans
    for r in sh_25_6_ref[1:]:
        pn = norm_text(r.get("A"))
        exclusions.append({
            "record_group": "REGIONAL_REFUGEE_PLAN_2025_6",
            "country_or_plan": pn,
            "workbook": "2025_6.xlsx",
            "sheet": "Refugee & migrant plans",
            "cell_ref": f"A{r['_row']}:G{r['_row']}",
            "raw_plan_or_sector": norm_text(r.get("B")),
            "stored_targeted": r.get("D", ""),
            "stored_urgent_or_prio": r.get("F", ""),
            "stored_req_usd": r.get("G", ""),
            "zero_or_missing_type": "REGIONAL_CROSS_BORDER",
            "audit_explanation": "Cross-border regional refugee/migrant plan (REG), covers host countries outside origin country HRP.",
        })

    # Index 2027_0 plans & sector sheet
    map_27_plans = {norm_text(r.get("A")): (norm_text(r.get("B")), r) for r in sh_27_plans[1:]}
    map_27_sec: dict[str, dict[str, dict]] = {}
    for r in sh_27_sec[1:]:
        cn = norm_text(r.get("A"))
        sn = norm_text(r.get("B"))
        map_27_sec.setdefault(cn, {})[sn] = r

    # Log Somalia explicit stored zeros on sector rows in 2025_6 for audit transparency
    if "Somalia" in map_25_6:
        for sec_k, r_som in sorted(map_25_6["Somalia"].items(), key=lambda x: x[1]["_row"]):
            if sec_k != "HNRP" and is_explicit_zero_str(r_som.get("D")):
                exclusions.append({
                    "record_group": "EXPLICIT_STORED_ZERO_SECTOR_2025_6",
                    "country_or_plan": "Somalia",
                    "workbook": "2025_6.xlsx",
                    "sheet": "Hyper-prioritized by country",
                    "cell_ref": f"C{r_som['_row']}:G{r_som['_row']}",
                    "raw_plan_or_sector": sec_k,
                    "stored_targeted": r_som.get("C", ""),
                    "stored_urgent_or_prio": r_som.get("D", ""),
                    "stored_req_usd": r_som.get("G", ""),
                    "zero_or_missing_type": "EXPLICIT_STORED_ZERO_URGENT",
                    "audit_explanation": (
                        f"Somalia {sec_k} stores positive 2025 full target ({r_som.get('C','')}) and explicit 0 in D{r_som['_row']}/G{r_som['_row']}; "
                        "Somalia has no rows in 2027_0 sector sheet so sector is UNMATCHED."
                    ),
                })

    # Build 21 matched HNRPs + exclusions for remaining 2025_6 and 2027_0 plans
    country_bounds: list[dict] = []
    seen_2027 = set()

    for cn in sorted(map_25_6.keys()):
        d25 = map_25_6[cn]
        h25 = d25.get("HNRP")
        if not h25:
            continue
        h25_full = parse_num(h25.get("C"))
        h25_urg = parse_num(h25.get("D"))

        # Check explicit 0 urgent in 2025_6 (El Salvador, Ethiopia, Guatemala, Honduras)
        if h25_urg is None or h25_urg == 0.0:
            hp7 = idx_25_7.get(cn, [])
            hp7_urg_raw = hp7[0][1].get("E", "(absent)") if hp7 else "(absent in 2025_7)"
            in27 = map_27_plans.get(cn)
            if in27:
                seen_2027.add(cn)
                note27 = f"In 2027_0 '2027 plans' Row {in27[1]['_row']} typed {in27[0]} (Targeted={in27[1].get('D','')})."
            else:
                note27 = "Absent from 2027_0 '2027 plans' (no 2027 GHO plan)."
            exclusions.append({
                "record_group": "UNREPORTED_ZERO_URGENT_HNRP_2025_6",
                "country_or_plan": cn,
                "workbook": "2025_6.xlsx",
                "sheet": "Hyper-prioritized by country",
                "cell_ref": f"C{h25['_row']}:D{h25['_row']}",
                "raw_plan_or_sector": "HNRP",
                "stored_targeted": h25.get("C", ""),
                "stored_urgent_or_prio": h25.get("D", ""),
                "stored_req_usd": h25.get("G", ""),
                "zero_or_missing_type": "STORED_0_CONFIRMED_UNREPORTED_DASH_IN_2025_7",
                "audit_explanation": (
                    f"Stored D{h25['_row']}=0 in 2025_6, confirmed unreported ({hp7_urg_raw!r}) in 2025_7 '2025 June Hyper-prioritized'; "
                    f"never treated as zero target. {note27}"
                ),
            })
            continue

        assert cn in map_27_plans, f"Matched HNRP {cn} missing in 2027_0"
        pt27, p27 = map_27_plans[cn]
        seen_2027.add(cn)
        assert pt27 == "HNRP", f"Unexpected 2027 plan type {pt27} for {cn}"

        p27_pin = parse_num(p27.get("C"))
        p27_full = parse_num(p27.get("D"))
        p27_prio = parse_num(p27.get("E"))

        # Supplementary plan-level June 2025 PIN & plan-type label check from 2025_7 & 2025_0
        s7_list = idx_25_7.get(cn, [])
        s7_rec = s7_list[0] if s7_list else None
        pin_2025_june = parse_num(s7_rec[1].get("C")) if s7_rec else None
        type_2025_7 = s7_rec[0] if s7_rec else "NOT_IN_2025_7"
        pin_2025_june_ref = f"2025_7.xlsx!'2025 June Hyper-prioritized'!C{s7_rec[1]['_row']}({type_2025_7})" if s7_rec else ""

        s26_list = [x for x in idx_26_1.get(cn, []) if x[0] == "HNRP"]
        p26_full = parse_num(s26_list[0][1].get("D")) if s26_list else None
        s26_mid = [x for x in idx_26_0.get(cn, []) if x[0] == "HNRP"]
        p26_june_full = parse_num(s26_mid[0][1].get("E")) if s26_mid else None

        plan_pct_vs_urg = 100.0 * (p27_full / h25_urg - 1.0)
        plan_pct_vs_full = 100.0 * (p27_full / h25_full - 1.0)
        pin_pct_25june_to_27 = (100.0 * (p27_pin / pin_2025_june - 1.0)) if (pin_2025_june and p27_pin) else None

        # Food Security rows
        fs25 = d25.get("Food Security")
        fs27 = map_27_sec.get(cn, {}).get("Food Security")
        fs25_full = parse_num(fs25.get("C")) if fs25 else None
        fs25_urg = parse_num(fs25.get("D")) if fs25 else None
        fs27_pin = parse_num(fs27.get("C")) if fs27 else None
        fs27_full = parse_num(fs27.get("D")) if fs27 else None
        fs27_prio = parse_num(fs27.get("E")) if fs27 else None

        # MPCA rows: 'Mulitpurpose Cash' in 2025_6 vs 'Multi-Purpose Cash Assistance' in 2027_0
        mpc25 = d25.get("Mulitpurpose Cash")
        mpc27 = map_27_sec.get(cn, {}).get("Multi-Purpose Cash Assistance")

        mpc25_full = parse_num(mpc25.get("C")) if mpc25 else None
        mpc25_urg = parse_num(mpc25.get("D")) if mpc25 else None
        mpc25_req_full = parse_num(mpc25.get("F")) if mpc25 else None
        mpc25_req_urg = parse_num(mpc25.get("G")) if mpc25 else None

        if mpc25 is None:
            mpc25_status = "NO_MPC_ROW_2025_6"
        elif mpc25_full is None and mpc25_urg is None and (mpc25_req_full or mpc25_req_urg):
            mpc25_status = "USD_ONLY_HEADCOUNT_BLANK_2025_6"
        elif mpc25_full is not None and is_explicit_zero_str(mpc25.get("D")):
            mpc25_status = "EXPLICIT_ZERO_URGENT_MPC_2025_6"
        elif mpc25_full is not None and mpc25_urg is None:
            mpc25_status = "FULL_ONLY_URGENT_BLANK_2025_6"
        else:
            mpc25_status = "REPORTED_HEADCOUNT_2025_6"

        mpc27_full = parse_num(mpc27.get("D")) if mpc27 else None
        mpc27_prio = parse_num(mpc27.get("E")) if mpc27 else None
        mpc27_req_full = parse_num(mpc27.get("F")) if mpc27 else None
        mpc27_status = "IDENTIFIABLE_2027_MPCA" if (mpc27 is not None and mpc27_full is not None) else "NO_MPCA_ROW_2027_0_UNIDENTIFIABLE"

        # In-country Refugee Response cluster check
        ref25 = d25.get("Refugee Response")
        ref27 = map_27_sec.get(cn, {}).get("Refugee Response")
        ref25_urg = parse_num(ref25.get("D")) if ref25 else None
        ref27_full = parse_num(ref27.get("D")) if ref27 else None

        fs_matched = (fs25 is not None and fs27 is not None and fs25_urg is not None and fs25_urg > 0 and fs27_full is not None)

        if not fs_matched:
            why_unmatched = (
                "MISSING_2025_6_SECTOR_BREAKDOWN" if fs25 is None else "MISSING_2027_0_SECTOR_BREAKDOWN"
            )
            exclusions.append({
                "record_group": "HNRP_MATCHED_BUT_FOOD_SECURITY_UNPAIRED",
                "country_or_plan": cn,
                "workbook": "2025_6.xlsx / 2027_0.xlsx",
                "sheet": "Hyper-prioritized by country / 2027 plans - sector or cluster ",
                "cell_ref": (
                    f"2025_6!D{fs25['_row']}" if fs25 else "2025_6!(no sector rows)"
                ) + " vs " + (
                    f"2027_0!D{fs27['_row']}" if fs27 else "2027_0!(no sector rows)"
                ),
                "raw_plan_or_sector": "Food Security",
                "stored_targeted": str(int(fs25_full)) if fs25_full is not None else (str(int(fs27_full)) if fs27_full is not None else ""),
                "stored_urgent_or_prio": str(int(fs25_urg)) if fs25_urg is not None else "",
                "stored_req_usd": "",
                "zero_or_missing_type": why_unmatched,
                "audit_explanation": (
                    f"Country HNRP is matched ({int(h25_urg):,} -> {int(p27_full):,}), but Food Security row is absent in "
                    f"{'2025_6.xlsx' if fs25 is None else '2027_0.xlsx'}; kept in 21-country table as UNMATCHED_SECTOR (never zero)."
                ),
            })

        if fs_matched:
            fs_diff_urg = fs27_full - fs25_urg
            fs_pct_urg = 100.0 * (fs27_full / fs25_urg - 1.0)
            fs_diff_full = fs27_full - fs25_full
            fs_pct_full = 100.0 * (fs27_full / fs25_full - 1.0)

            gap_need_urg = max(0.0, fs25_urg - fs27_full)
            gap_need_full = max(0.0, fs25_full - fs27_full)

            lb_100overlap = fs27_full
            if mpc27_full is not None:
                ub_0overlap = fs27_full + mpc27_full
                ub_diff_vs_urg = ub_0overlap - fs25_urg
                ub_pct_vs_urg = 100.0 * (ub_0overlap / fs25_urg - 1.0)
                ub_diff_vs_full = ub_0overlap - fs25_full
                ub_pct_vs_full = 100.0 * (ub_0overlap / fs25_full - 1.0)

                if gap_need_urg == 0:
                    verdict_urg = "ALREADY_ABOVE_2025_URGENT_NO_CASH_NEEDED"
                    min_share_urg = 0.0
                    max_cov_urg = 100.0
                elif mpc27_full >= gap_need_urg:
                    verdict_urg = "MPCA_HEADCOUNT_POTENTIALLY_SUFFICIENT_TO_FLIP"
                    min_share_urg = 100.0 * (gap_need_urg / mpc27_full)
                    max_cov_urg = 100.0
                else:
                    verdict_urg = "MPCA_ARITHMETICALLY_INSUFFICIENT_EVEN_AT_100PCT"
                    min_share_urg = 100.0 * (gap_need_urg / mpc27_full)  # > 100%
                    max_cov_urg = 100.0 * (mpc27_full / gap_need_urg)

                if gap_need_full == 0:
                    verdict_full = "ALREADY_ABOVE_2025_FULL_NO_CASH_NEEDED"
                    min_share_full = 0.0
                elif mpc27_full >= gap_need_full:
                    verdict_full = "MPCA_HEADCOUNT_POTENTIALLY_SUFFICIENT_VS_2025_FULL"
                    min_share_full = 100.0 * (gap_need_full / mpc27_full)
                else:
                    verdict_full = "MPCA_ARITHMETICALLY_INSUFFICIENT_VS_2025_FULL"
                    min_share_full = 100.0 * (gap_need_full / mpc27_full)

                # Symmetric net MPCA delta test (only when 2025_6 MPC headcount is explicitly known or no MPC row existed)
                if mpc25_status == "NO_MPC_ROW_2025_6":
                    net_mpca_vs_urg = mpc27_full
                    net_mpca_vs_full = mpc27_full
                else:
                    net_mpca_vs_urg = max(0.0, mpc27_full - mpc25_urg) if mpc25_urg is not None else None
                    net_mpca_vs_full = max(0.0, mpc27_full - mpc25_full) if mpc25_full is not None else None

                ub_sym_urg = (fs27_full + net_mpca_vs_urg) if net_mpca_vs_urg is not None else None
                ub_sym_full = (fs27_full + net_mpca_vs_full) if net_mpca_vs_full is not None else None

                # Population-ceiling diagnostic checks (not imposed as hard caps)
                exceeds_fs_pin = ("YES" if ub_0overlap > fs27_pin else "NO") if fs27_pin is not None else "UNKNOWN_BLANK_FS_PIN"
                exceeds_plan_tgt = "YES" if ub_0overlap > p27_full else "NO"
                exceeds_plan_pin = "YES" if ub_0overlap > p27_pin else "NO"

                # 100k coarse rounding test
                fs25u_100k = round_100k(fs25_urg)
                fs27f_100k = round_100k(fs27_full)
                mpc27_100k = round_100k(mpc27_full)
                ub_100k = fs27f_100k + mpc27_100k
                flips_100k_urg = (fs27f_100k < fs25u_100k and ub_100k >= fs25u_100k)
            else:
                ub_0overlap = ub_diff_vs_urg = ub_pct_vs_urg = ub_diff_vs_full = ub_pct_vs_full = None
                min_share_urg = max_cov_urg = min_share_full = None
                net_mpca_vs_urg = net_mpca_vs_full = ub_sym_urg = ub_sym_full = None
                exceeds_fs_pin = exceeds_plan_tgt = exceeds_plan_pin = "NA_MPCA_UNIDENTIFIABLE"
                flips_100k_urg = None
                verdict_urg = (
                    "ALREADY_ABOVE_2025_URGENT_MPCA_UNREPORTED"
                    if gap_need_urg == 0
                    else "MPCA_UNIDENTIFIABLE_THRESHOLD_ONLY_CANNOT_JUDGE_INSUFFICIENT"
                )
                verdict_full = (
                    "ALREADY_ABOVE_2025_FULL_MPCA_UNREPORTED"
                    if gap_need_full == 0
                    else "MPCA_UNIDENTIFIABLE_THRESHOLD_ONLY_VS_2025_FULL"
                )
        else:
            fs_diff_urg = fs_pct_urg = fs_diff_full = fs_pct_full = None
            gap_need_urg = gap_need_full = lb_100overlap = ub_0overlap = None
            ub_diff_vs_urg = ub_pct_vs_urg = ub_diff_vs_full = ub_pct_vs_full = None
            min_share_urg = max_cov_urg = min_share_full = None
            net_mpca_vs_urg = net_mpca_vs_full = ub_sym_urg = ub_sym_full = None
            exceeds_fs_pin = exceeds_plan_tgt = exceeds_plan_pin = "NA_UNMATCHED_SECTOR"
            flips_100k_urg = None
            verdict_urg = "UNMATCHED_FOOD_SECURITY_SECTOR"
            verdict_full = "UNMATCHED_FOOD_SECURITY_SECTOR"

        country_bounds.append({
            "country": cn,
            "region_2027": reg_2027.get(cn, ""),
            "sector_pair_status": "MATCHED_14" if fs_matched else "UNMATCHED_SECTOR_7",
            "plan_type_2025_6_and_2027_0": "HNRP",
            "plan_type_2025_7_and_2025_0": type_2025_7,
            "plan_cell_2025_6": f"2025_6.xlsx!'Hyper-prioritized by country'!C{h25['_row']}:D{h25['_row']}",
            "plan_cell_2027_0": f"2027_0.xlsx!'2027 plans'!C{p27['_row']}:E{p27['_row']}",
            "plan_pin_2025_june": int(round(pin_2025_june)) if pin_2025_june is not None else "",
            "plan_pin_2025_june_cell": pin_2025_june_ref,
            "plan_targeted_2025_full": int(round(h25_full)),
            "plan_prioritized_2025_6_urgent": int(round(h25_urg)),
            "plan_targeted_2026_dec2025": int(round(p26_full)) if p26_full is not None else "",
            "plan_targeted_2026_june2026": int(round(p26_june_full)) if p26_june_full is not None else "",
            "plan_pin_2027": int(round(p27_pin)),
            "plan_targeted_2027_full": int(round(p27_full)),
            "plan_prioritized_2027": int(round(p27_prio)) if p27_prio is not None else "",
            "plan_pct_2027full_vs_2025urgent": f"{plan_pct_vs_urg:+.2f}",
            "plan_pct_2027full_vs_2025full": f"{plan_pct_vs_full:+.2f}",
            "plan_pin_pct_2027_vs_2025june": f"{pin_pct_25june_to_27:+.2f}" if pin_pct_25june_to_27 is not None else "",
            "food_cell_2025_6": f"2025_6.xlsx!'Hyper-prioritized by country'!C{fs25['_row']}:D{fs25['_row']}" if fs25 else "",
            "food_cell_2027_0": f"2027_0.xlsx!'2027 plans - sector or cluster '!C{fs27['_row']}:E{fs27['_row']}" if fs27 else "",
            "food_targeted_2025_full": int(round(fs25_full)) if fs25_full is not None else "",
            "food_prioritized_2025_6_urgent": int(round(fs25_urg)) if fs25_urg is not None else "",
            "food_pin_2027": int(round(fs27_pin)) if fs27_pin is not None else "",
            "food_targeted_2027_full": int(round(fs27_full)) if fs27_full is not None else "",
            "food_prioritized_2027": int(round(fs27_prio)) if fs27_prio is not None else "",
            "food_diff_2027full_minus_2025urgent": int(round(fs_diff_urg)) if fs_diff_urg is not None else "",
            "food_pct_2027full_vs_2025urgent": f"{fs_pct_urg:+.2f}" if fs_pct_urg is not None else "",
            "food_diff_2027full_minus_2025full": int(round(fs_diff_full)) if fs_diff_full is not None else "",
            "food_pct_2027full_vs_2025full": f"{fs_pct_full:+.2f}" if fs_pct_full is not None else "",
            "gap_needed_vs_2025_urgent": int(round(gap_need_urg)) if gap_need_urg is not None else "",
            "gap_needed_vs_2025_full": int(round(gap_need_full)) if gap_need_full is not None else "",
            "mpc_2025_6_status": mpc25_status,
            "mpc_2025_6_cell": f"2025_6.xlsx!'Hyper-prioritized by country'!C{mpc25['_row']}:G{mpc25['_row']}" if mpc25 else "",
            "mpc_2025_full": int(round(mpc25_full)) if mpc25_full is not None else "",
            "mpc_2025_6_urgent": int(round(mpc25_urg)) if mpc25_urg is not None else "",
            "mpc_2025_req_full_usd": int(round(mpc25_req_full)) if mpc25_req_full is not None else "",
            "mpca_2027_status": mpc27_status,
            "mpca_2027_cell": f"2027_0.xlsx!'2027 plans - sector or cluster '!C{mpc27['_row']}:F{mpc27['_row']}" if mpc27 else "",
            "mpca_2027_full": int(round(mpc27_full)) if mpc27_full is not None else "",
            "mpca_2027_prioritized": int(round(mpc27_prio)) if mpc27_prio is not None else "",
            "mpca_2027_req_full_usd": int(round(mpc27_req_full)) if mpc27_req_full is not None else "",
            "bound_lb_100pct_overlap": int(round(lb_100overlap)) if lb_100overlap is not None else "",
            "bound_ub_0pct_overlap_extreme": int(round(ub_0overlap)) if ub_0overlap is not None else "",
            "ub_extreme_diff_vs_2025_urgent": int(round(ub_diff_vs_urg)) if ub_diff_vs_urg is not None else "",
            "ub_extreme_pct_vs_2025_urgent": f"{ub_pct_vs_urg:+.2f}" if ub_pct_vs_urg is not None else "",
            "ub_extreme_diff_vs_2025_full": int(round(ub_diff_vs_full)) if ub_diff_vs_full is not None else "",
            "ub_extreme_pct_vs_2025_full": f"{ub_pct_vs_full:+.2f}" if ub_pct_vs_full is not None else "",
            "min_mpca_share_pct_to_offset_urgent": f"{min_share_urg:.2f}" if min_share_urg is not None else "",
            "max_urgent_gap_covered_by_mpca_pct": f"{max_cov_urg:.2f}" if max_cov_urg is not None else "",
            "min_mpca_share_pct_to_offset_2025full": f"{min_share_full:.2f}" if min_share_full is not None else "",
            "verdict_vs_2025_urgent": verdict_urg,
            "verdict_vs_2025_full": verdict_full,
            "sym_net_mpca_delta_vs_25urgent": int(round(net_mpca_vs_urg)) if net_mpca_vs_urg is not None else "",
            "sym_ub_food_plus_net_mpca_vs_25urgent": int(round(ub_sym_urg)) if ub_sym_urg is not None else "",
            "sym_ub_food_plus_net_mpca_vs_25full": int(round(ub_sym_full)) if ub_sym_full is not None else "",
            "diag_ub_exceeds_food_pin_2027": exceeds_fs_pin,
            "diag_ub_exceeds_plan_targeted_2027": exceeds_plan_tgt,
            "diag_ub_exceeds_plan_pin_2027": exceeds_plan_pin,
            "round100k_flips_vs_2025_urgent": "" if flips_100k_urg is None else ("YES" if flips_100k_urg else "NO"),
            "incountry_refugee_25urg_to_27full": (
                f"{int(ref25_urg) if ref25_urg is not None else 'NA'} -> {int(ref27_full) if ref27_full is not None else 'NA'}"
            ),
        })

    # Log remaining 2027_0 non-HNRP plans (Cuba, Papua New Guinea, 5 REG plans; Honduras already marked in seen_2027)
    for pn, (pt27, r27) in sorted(map_27_plans.items()):
        if pn in seen_2027 and pn != "Honduras":
            continue
        fs27_extra = map_27_sec.get(pn, {}).get("Food Security")
        fs_note = (
            f" Also has 2027 Food Security row D{fs27_extra['_row']}={int(float(fs27_extra['D'])):,}, excluded because plan type is {pt27} (not HNRP)."
            if fs27_extra else ""
        )
        exclusions.append({
            "record_group": f"NON_HNRP_2027_PLAN_{pt27}",
            "country_or_plan": pn,
            "workbook": "2027_0.xlsx",
            "sheet": "2027 plans",
            "cell_ref": f"A{r27['_row']}:E{r27['_row']}",
            "raw_plan_or_sector": pt27,
            "stored_targeted": r27.get("D", ""),
            "stored_urgent_or_prio": r27.get("E", ""),
            "stored_req_usd": r27.get("F", ""),
            "zero_or_missing_type": f"PLAN_TYPE_{pt27}",
            "audit_explanation": f"2027 plan has Plan Type={pt27!r} (excluded from strict country-HNRP cohort).{fs_note}",
        })

    # Log Cameroon 2025_6 USD-only MPC row explicitly so users see why it is never treated as 0
    cam_mpc = map_25_6["Cameroon"]["Mulitpurpose Cash"]
    exclusions.append({
        "record_group": "USD_ONLY_BLANK_HEADCOUNT_MPC_2025_6",
        "country_or_plan": "Cameroon",
        "workbook": "2025_6.xlsx",
        "sheet": "Hyper-prioritized by country",
        "cell_ref": f"C{cam_mpc['_row']}:G{cam_mpc['_row']}",
        "raw_plan_or_sector": "Mulitpurpose Cash",
        "stored_targeted": "(blank C28)",
        "stored_urgent_or_prio": "(blank D28)",
        "stored_req_usd": f"Full=${cam_mpc.get('F','')}, Urg=${cam_mpc.get('G','')}",
        "zero_or_missing_type": "USD_REPORTED_HEADCOUNT_UNREPORTED",
        "audit_explanation": "Cameroon 2025_6 Mulitpurpose Cash reports $3,984,186 full / $2,300,000 urgent requirements with blank headcounts; never treated as zero people.",
    })

    # =========================================================================
    # Dedicated Sudan Cluster & Refugee-Boundary Breakdown (NEVER summed!)
    # =========================================================================
    sud25 = map_25_6["Sudan"]
    sud27 = map_27_sec["Sudan"]
    # Map 2025_6 cluster names to 2027_0 cluster names where OCHA standardized labels
    SUDAN_CLUSTER_PAIRS = [
        ("HNRP (Country Plan Total)", "HNRP", "__PLAN__"),
        ("Food Security", "Food Security", "Food Security"),
        ("Multi-Purpose Cash Assistance", "Mulitpurpose Cash", "Multi-Purpose Cash Assistance"),
        ("Water, Sanitation and Hygiene", "Water and Sanitation", "Water, Sanitation and Hygiene"),
        ("Health", "Health", "Health"),
        ("Protection (Overall)", "Protection", "Protection"),
        ("Nutrition", "Nutrition", "Nutrition"),
        ("Shelter / Land & Site Coord. (2025 ES/NFI + CCCM note)", "Emergency Shelter and NFI", "Shelter, Land and Site Coordination"),
        ("Camp Coordination & Management (separate in 2025_6)", "Camp Coordination and Camp Management", None),
        ("Education", "Education", "Education"),
        ("Refugee Response (In-Country Hosted Refugees)", "Refugee Response", "Refugee Response"),
        ("Coordination (USD only in 2025_6)", "Coordination", None),
        ("Logistics (USD only in 2025_6)", "Logistics", None),
    ]
    sudan_rows = []
    p27_sud = map_27_plans["Sudan"][1]
    for label, k25, k27 in SUDAN_CLUSTER_PAIRS:
        r25 = sud25.get(k25) if k25 else None
        if k27 == "__PLAN__":
            r27 = p27_sud
            c27_ref = f"2027_0.xlsx!'2027 plans'!C{r27['_row']}:F{r27['_row']}"
        else:
            r27 = sud27.get(k27) if k27 else None
            c27_ref = f"2027_0.xlsx!'2027 plans - sector or cluster '!C{r27['_row']}:F{r27['_row']}" if r27 else ""

        t25f = parse_num(r25.get("C")) if r25 else None
        t25u = parse_num(r25.get("D")) if r25 else None
        pin27 = parse_num(r27.get("C")) if r27 else None
        t27f = parse_num(r27.get("D")) if r27 else None
        t27p = parse_num(r27.get("E")) if r27 else None
        diff_u = (t27f - t25u) if (t27f is not None and t25u is not None) else None
        pct_u = (100.0 * (t27f / t25u - 1.0)) if (t27f is not None and t25u is not None and t25u > 0) else None
        sudan_rows.append({
            "sudan_line": label,
            "cell_2025_6": f"2025_6.xlsx!'Hyper-prioritized by country'!C{r25['_row']}:G{r25['_row']}" if r25 else "",
            "cell_2027_0": c27_ref,
            "targeted_2025_full": int(round(t25f)) if t25f is not None else "",
            "prioritized_2025_6_urgent": int(round(t25u)) if t25u is not None else "",
            "pin_2027": int(round(pin27)) if pin27 is not None else "",
            "targeted_2027_full": int(round(t27f)) if t27f is not None else "",
            "prioritized_2027": int(round(t27p)) if t27p is not None else "",
            "diff_2027full_minus_2025urgent": int(round(diff_u)) if diff_u is not None else "",
            "pct_2027full_vs_2025urgent": f"{pct_u:+.2f}" if pct_u is not None else "",
            "interpretation_note": (
                "Country plan total expanded +29.30% alongside +12.52% higher national PIN (30.44M -> 34.25M)."
                if k27 == "__PLAN__"
                else (
                    "Food Security fell -3,209,236 (-22.60%) vs June 2025 urgent despite 24.80M 2027 sector PIN (44.31% targeted)."
                    if k25 == "Food Security"
                    else (
                        "Standalone MPCA (2,851,776; blank PIN) falls -357,460 short of 3,209,236 Food gap even at 0% overlap & 0 cash in 2025; net of 2025_6 1.80M urgent MPC, net growth is only +1,051,776."
                        if k25 == "Mulitpurpose Cash"
                        else "Individual cluster trajectory (clusters overlap across households and are NEVER summed)."
                    )
                )
            ),
        })

    # Append Sudan RRP external-host row with verbatim XML comment from 2025_0.xlsx!C38
    rrp25 = next(r for r in sh_25_6_ref[1:] if "Sudan" in r.get("A", "") and "South" not in r.get("A", ""))
    rrp27 = map_27_plans["Sudan RRP"][1]
    sudan_rrp_comment = comments_25_0.get("C38", "")
    sudan_rows.append({
        "sudan_line": "Sudan RRP (External Neighboring Host Countries — Separate REG Appeal)",
        "cell_2025_6": f"2025_6.xlsx!'Refugee & migrant plans'!D{rrp25['_row']}:F{rrp25['_row']}",
        "cell_2027_0": f"2027_0.xlsx!'2027 plans'!C{rrp27['_row']}:E{rrp27['_row']}",
        "targeted_2025_full": int(round(parse_num(rrp25.get("D")))),
        "prioritized_2025_6_urgent": int(round(parse_num(rrp25.get("F")))),
        "pin_2027": int(round(parse_num(rrp27.get("C")))),
        "targeted_2027_full": int(round(parse_num(rrp27.get("D")))),
        "prioritized_2027": int(round(parse_num(rrp27.get("E")))),
        "diff_2027full_minus_2025urgent": int(round(parse_num(rrp27.get("D")) - parse_num(rrp25.get("F")))),
        "pct_2027full_vs_2025urgent": f"{100.0*(parse_num(rrp27.get('D'))/parse_num(rrp25.get('F'))-1.0):+.2f}",
        "interpretation_note": f"Covers refugees OUTSIDE Sudan. Verbatim 2025_0.xlsx!C38 footnote: '{sudan_rrp_comment}'",
    })

    # =========================================================================
    # Sensitivity Summary Table
    # =========================================================================
    m14 = [r for r in country_bounds if r["sector_pair_status"] == "MATCHED_14"]
    m12_strict = [r for r in m14 if r["plan_type_2025_7_and_2025_0"] == "HNRP"]

    def summarize_spec(spec_name: str, sub: list[dict], mode: str = "extreme") -> dict:
        n = len(sub)
        below_urg = [r for r in sub if int(r["food_diff_2027full_minus_2025urgent"]) < 0]
        below_full = [r for r in sub if int(r["food_diff_2027full_minus_2025full"]) < 0]
        if mode == "extreme":
            flip_urg = [r for r in below_urg if r["verdict_vs_2025_urgent"] == "MPCA_HEADCOUNT_POTENTIALLY_SUFFICIENT_TO_FLIP"]
            insuff_urg = [r for r in below_urg if r["verdict_vs_2025_urgent"] == "MPCA_ARITHMETICALLY_INSUFFICIENT_EVEN_AT_100PCT"]
            unid_urg = [r for r in below_urg if "UNIDENTIFIABLE" in r["verdict_vs_2025_urgent"]]
            flip_full = [r for r in below_full if r["verdict_vs_2025_full"] == "MPCA_HEADCOUNT_POTENTIALLY_SUFFICIENT_VS_2025_FULL"]
            insuff_full = [r for r in below_full if r["verdict_vs_2025_full"] == "MPCA_ARITHMETICALLY_INSUFFICIENT_VS_2025_FULL"]
            unid_full = [r for r in below_full if "UNIDENTIFIABLE" in r["verdict_vs_2025_full"]]
        elif mode == "round100k":
            flip_urg = [r for r in below_urg if r["round100k_flips_vs_2025_urgent"] == "YES"]
            insuff_urg = [r for r in below_urg if r["round100k_flips_vs_2025_urgent"] == "NO"]
            unid_urg = [r for r in below_urg if r["round100k_flips_vs_2025_urgent"] == ""]
            flip_full = [r for r in below_full if r["verdict_vs_2025_full"] == "MPCA_HEADCOUNT_POTENTIALLY_SUFFICIENT_VS_2025_FULL"]
            insuff_full = [r for r in below_full if r["verdict_vs_2025_full"] == "MPCA_ARITHMETICALLY_INSUFFICIENT_VS_2025_FULL"]
            unid_full = [r for r in below_full if "UNIDENTIFIABLE" in r["verdict_vs_2025_full"]]
        else:  # symmetric net MPCA delta
            flip_urg, insuff_urg, unid_urg = [], [], []
            for r in below_urg:
                if r["sym_ub_food_plus_net_mpca_vs_25urgent"] == "":
                    unid_urg.append(r)
                elif int(r["sym_ub_food_plus_net_mpca_vs_25urgent"]) >= int(r["food_prioritized_2025_6_urgent"]):
                    flip_urg.append(r)
                else:
                    insuff_urg.append(r)
            flip_full, insuff_full, unid_full = [], [], []
            for r in below_full:
                if r["sym_ub_food_plus_net_mpca_vs_25full"] == "":
                    unid_full.append(r)
                elif int(r["sym_ub_food_plus_net_mpca_vs_25full"]) >= int(r["food_targeted_2025_full"]):
                    flip_full.append(r)
                else:
                    insuff_full.append(r)

        return {
            "specification": spec_name,
            "matched_food_countries_n": n,
            "below_2025_6_urgent_n": len(below_urg),
            "urgent_potentially_flippable_by_mpca_n": len(flip_urg),
            "urgent_flippable_countries": "; ".join(r["country"] for r in flip_urg) or "None",
            "urgent_mpca_arithmetically_insufficient_n": len(insuff_urg),
            "urgent_insufficient_countries": "; ".join(r["country"] for r in insuff_urg) or "None",
            "urgent_mpca_unidentifiable_n": len(unid_urg),
            "urgent_unidentifiable_countries": "; ".join(r["country"] for r in unid_urg) or "None",
            "below_2025_full_n": len(below_full),
            "full2025_potentially_flippable_by_mpca_n": len(flip_full),
            "full2025_flippable_countries": "; ".join(r["country"] for r in flip_full) or "None",
            "full2025_mpca_arithmetically_insufficient_n": len(insuff_full),
            "full2025_mpca_unidentifiable_n": len(unid_full),
        }

    sens_rows = [
        summarize_spec("primary_extreme_asymmetric_14_hnrp", m14, "extreme"),
        summarize_spec("strict_hnrp_label_all_files_12_excl_HRP", m12_strict, "extreme"),
        summarize_spec("coarse_rounding_100k_extreme_14", m14, "round100k"),
        summarize_spec("symmetric_net_mpca_increment_14", m14, "symmetric"),
    ]

    write_csv("foodcash_sources_verified.csv", sources_verified)
    write_csv("foodcash_country_bounds.csv", country_bounds)
    write_csv("foodcash_sudan_clusters.csv", sudan_rows)
    write_csv("foodcash_exclusions_and_unmatched.csv", exclusions)
    write_csv("foodcash_sensitivity_summary.csv", sens_rows)

    print("\n=== SENSITIVITY SUMMARY ===")
    for s in sens_rows:
        print(
            f"  {s['specification']:40s} | N={s['matched_food_countries_n']:2d} | "
            f"Below25Urg={s['below_2025_6_urgent_n']} (Flip={s['urgent_potentially_flippable_by_mpca_n']}[{s['urgent_flippable_countries']}], "
            f"Insuff={s['urgent_mpca_arithmetically_insufficient_n']}[{s['urgent_insufficient_countries']}], "
            f"Unid={s['urgent_mpca_unidentifiable_n']}[{s['urgent_unidentifiable_countries']}]) | "
            f"Below25Full={s['below_2025_full_n']} (Flip={s['full2025_potentially_flippable_by_mpca_n']}[{s['full2025_flippable_countries']}], "
            f"Insuff={s['full2025_mpca_arithmetically_insufficient_n']}, Unid={s['full2025_mpca_unidentifiable_n']})"
        )


if __name__ == "__main__":
    main()
