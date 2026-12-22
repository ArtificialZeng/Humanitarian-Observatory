# Investigation Design: 2027 Full HNRP Targets vs. June 2025 Hyper-Prioritized Targets (`AidFloor`)

## 1. Core Question & Strict Interpretive Boundaries
For the **same country Humanitarian Needs and Response Plan (`HNRP`)**, is the **2027 full regular targeted population** (`People targeted` in GHO 2027) **smaller than even the June 2025 urgently hyper-prioritized target** (`People urgently prioritized` in the June 2025 GHO mid-year reprioritization)—especially in plans where `People in need` (`PIN`) rose or remained above that June 2025 urgent target?

- **Strict non-claims**:
  1. Planning targets (`People targeted`, `People urgently prioritized`) are **planning ceilings / operational scopes**, **not** people who actually received aid and **not** legally or officially guaranteed minimum floors.
  2. Never confuse **people counts**, **US$ financial requirements**, and **targeting ratios (`%`)**.
  3. Do **not** infer how many people "lost aid," funding adequacy, causal motives for reductions, or policy consequences.
  4. `2027` figures are **prospective 2027 plan targets** published in December 2026, **not** realized 2027 events; finite matched `HNRP` cohorts must **not** be extrapolated to global humanitarian totals.

## 2. Source Workbooks: Year Labels vs. Publication Dates, Sheets & Units
All four workbooks are read offline via Python 3 standard-library XML parsing (`zipfile` + `xml.etree.ElementTree`) reading stored cell values only—**never** executing macros, formulas, or external links:

1. **`2025_6.xlsx`** — Label: `Hyper_prioritized_GHO_2025_June_HDX.xlsx` (`OCHA HQ`, CC BY; workbook modified `2025-07-14`, HDX timestamp `2025-07-15`; statistical period: **June 2025 GHO mid-year hyper-prioritization**).
   - Primary sheet: `'Hyper-prioritized by country'` (`225` rows). Rows with `Col B (SECTOR / CLUSTER / PLAN) == "HNRP"` give plan-level totals (`Col C: People targeted`, `Col D: People urgently prioritized`, `Col F: Financial requiremetns (US$)`, `Col G: Urgently prioritized requiremetns (US$)`), while remaining rows give sector/cluster breakdowns. Units: **raw persons** and **raw US$**. (Note: regional sheets `'Regional breakdown (*)'` mislabel raw counts as `Million` / `billion $` in headers and are excluded from country analysis. `'Hyper-prioritized by country'` does **not** report `People in need`.)
2. **`2027_0.xlsx`** — Label: `GHO_December_2027` (`OCHA HQ`, CC BY; timestamp `2026-12-13`; statistical period: **GHO 2027 annual launch**).
   - Primary plan sheet: `'2027 plans'` (`30` rows; `Col A: Plan`, `Col B: Plan Type`, `Col C: People in need`, `Col D: People targeted`, `Col E: People prioritized`, `Col F: Requirements (US$)`, `Col G: Requirements prioritized (US$)`).
   - Sector sheet: `'2027 plans - sector or cluster '` (`982` rows; trailing space in sheet name).
   - Regional cross-check sheet: `'2027 plans - regional overview'` (maps each 2027 plan to OCHA region). Units across all three sheets: **raw persons** and **raw US$**.
3. **`2025_12.xlsx`** — Label: `GHO_2025_annual report data.xlsx` (`OCHA HQ`, CC BY; workbook modified `2024-12-02`, HDX timestamp `2024-12-03`; statistical period: **initial December 2024 launch of GHO 2025**, **not** December 2025).
   - Sheet `'2025 overview'` (`42` rows) provides initial Dec 2024 `People in need` and `People targeted` (raw persons; `'-'` = missing, never zero). Used strictly as an **asynchronous (Dec 2024) PIN reference**, explicitly time-stamped.
4. **`2026_1.xlsx`** — Label: `GHO_December_2026` (`OCHA HQ`, CC BY; timestamp `2025-12-04`; statistical period: **December 2025 launch of GHO 2026**).
   - Sheet `'2026 plans'` (`30` rows) provides 2026 `People in need`, `People targeted`, and `People prioritized` (raw persons; `' -   '` = missing) to test whether short-term `2026 -> 2027` target changes mask two-year `2025 -> 2027` contractions on common plans.
   - Sheet `'2025 plans'` (`46` rows) provides OCHA's Dec 2025 retrospective 2025 plan table (`People in need`, `People targeted`, `People prioritized`) to cross-verify `2025_6.xlsx` `'Hyper-prioritized by country'` `HNRP` rows and provide an end-2025 asynchronous `PIN` cross-check.

## 3. Cohort Eligibility, Normalization & Exclusion Accounting
- **Permitted text normalization**: Strip leading/trailing whitespace, collapse repeated spaces, and strip Slack-style flag shortcodes `:[a-z]{2}:` (e.g., ` :af: Afghanistan ` -> `Afghanistan`).
- **Primary matched cohort**: Every plan that (a) has `SECTOR / CLUSTER / PLAN == "HNRP"` in `2025_6.xlsx` `'Hyper-prioritized by country'`, (b) matches by **exact normalized country name** to a row with `Plan Type == "HNRP"` in `2027_0.xlsx` `'2027 plans'`, and (c) has non-null numeric `People urgently prioritized` (2025_6) and `People targeted` (2027_0).
- **Complete exclusion & discrepancy ledger**: Every non-HNRP plan (`REG`, `FA`, `Other`, `RRP`, `3RP`, `RMRP`, `JRP`, `MRP`), regional/multi-country appeal, plan-type change between 2025 and 2027 (e.g., `HNRP` -> `FA` or discontinued), country name discrepancy, or missing value is logged row-by-row with exact file, sheet, and row number. Sector figures are **never** summed to estimate plan totals.

## 4. Metrics, Magnitude Thresholds, Robustness & 4-Sector Check
- **Primary plan-level metrics (reporting full cohort denominators)**:
  - `Diff_persons = Targeted_2027_Full - Prioritized_2025_June`
  - `Ratio = Targeted_2027_Full / Prioritized_2025_June` and `Rel_Change_Pct = 100 * (Ratio - 1)`
  - Magnitude tiers: **Flat (`== 0`)**, **Minor (`0 < |Rel_Change_Pct| <= 10%`)**, and **Substantial (`|Rel_Change_Pct| > 10%`)** (separating `< -10%` substantial below-floor contraction vs. `> +10%` expansion).
  - Demand context: check (i) `PIN_2027 >= Prioritized_2025_June`, (ii) `PIN_2027` vs. asynchronous `PIN_2025_Dec2024` (`2025_12.xlsx`) and `PIN_2025_Dec2025` (`2026_1.xlsx` `'2025 plans'`), and (iii) `2026 -> 2027` full-target change vs. `2025 -> 2027` change on common plans.
- **Robustness checks**:
  1. **Rounding-precision check**: Round `2027_0` counts to the reporting granularity of `2025_6` (`100,000` / `10,000` persons) to verify whether fine-vs-coarse rounding alters signs or `10%` tiers.
  2. **Leave-largest-case-out**: Re-evaluate cohort counts and shares after excluding the single largest contracting country plan.
  3. **Geographic / scope-shift audit**: Flag plans with large `PIN` swings where sub-national geographic coverage or caseload definitions may have changed; state `"unknown from summary tables"` whenever scope continuity cannot be verified from these workbooks.
- **Independent 4-sector pairing (`Food Security`, `Nutrition`, `Health`, `Education`)**:
  - Within primary matched `HNRP` countries, match exact sector names (`Food Security`, `Nutrition`, `Health`, `Education`) between `2025_6.xlsx` `'Hyper-prioritized by country'` and `2027_0.xlsx` `'2027 plans - sector or cluster '`. Report each `(country, sector)` pair independently (`Targeted_2027_Sector` vs. `Prioritized_2025_June_Sector`), log missing/renamed sectors as unmatched, and **never** add headcounts across sectors.
