# ScopeCheck — Why Sudan’s 107% Annual Food Security & Livelihoods Reach (17.6M) Does Not Mean Monthly Food for All in Severe Need

**ScopeCheck** is an offline, bilingual data-journalism verification package examining a pressing humanitarian question in **Sudan** alongside a revised two-country (**Sudan** and **Afghanistan**) 2025–2027 planning-scope audit:

> **If Sudan’s 2025 full-year Food Security and Livelihoods (FSL) sector cumulative reach rate exceeds 100% (`17.6 million` reached / `107%` of the `16.5 million` target), can that prove that people in severe need receive food every month?**

## 1. Core Verified Findings

- **No — Annual >100% Cluster Reach Does Not Measure Monthly Food Continuity**:
  - **OCHA / IASC Definition (`EXT-GLB-01`, `humanitarianaction.info/glossary`)**: OCHA’s official Glossary states verbatim that *“People Reached”* counts those who have received *“some form of assistance. Without any additional information, this figure says little about how long and how well this assistance covers the needs of the affected population.”*
  - **Combined Food + Seeds/Veterinary Numerator & Peak Formula (`EXT-SDN-01`, `EXT-SDN-04`)**: Sudan’s 2025 FSL Cluster plan (`16,459,354` targeted out of `25.1M` PiN) bundled **`~8.4 million`** people planned for emergency food assistance (`100%`, `70%`, or `50%` rations, hot meals, FFA) with **`~15.1 million`** planned for emergency agricultural livelihood support (seeds, livestock, fisheries, veterinary services). On the official Sudan FSL Cluster dashboard (`https://fscluster.org/sudan`), cumulative reach is calculated as:
    - *Food Assistance*: `Max number of people Reached per organization per locality` (counting an agency’s highest single-month reach in a locality equally whether beneficiaries received food in 1 month or 12 months).
    - *Agriculture and Livelihoods*: `Sum of people reached per locality` (seasonal agricultural and veterinary campaigns merged into the cluster total).
  - **Separate Official Monthly-Cadence Records (`EXT-GLB-02`, `EXT-SDN-02`, `EXT-SDN-05`)**:
    - OCHA’s *Global Humanitarian Overview 2026* reports (published `8 December 2025`, covering `Jan–Nov 2025` operational inputs) state separately: *“Only 3.5 million people severely and extreme food insecure, out of 10 million, are receiving regular monthly food assistance across Sudan”* (where the `10 million` denominator aligns with Sudan FSL Cluster Severity Levels 4 & 5 = `10,199,290` people on `fscluster.org/sudan`).
    - Independently, WFP’s *Sudan Annual Country Report 2025* (`Operation ID: SD02`, `01/01/2025–31/12/2025`) records **`12,064,333` (`12.1M`)** annual unique beneficiaries across all WFP activities (**`9.9M`** in Strategic Outcome 1 emergency food assistance) alongside an **average monthly reach of `4 million` people every month** in 2025.

## 2. What Public Data Genuinely Cannot Answer

1. **Continuous 12-Month Receipt by the Same Individuals**: Public OCHA and FSL Cluster `5W` dashboards report aggregate cross-sectional partner outputs per locality, not a longitudinal household panel tracking the exact same individuals month after month. Monthly totals (`4.0M` WFP monthly average or `3.5M` receiving regular monthly food) cannot be treated as an unchanged cohort across all 12 months.
2. **Underlying Partner Micro-Formula for “Regular Monthly”**: While OCHA’s GHO 2026 texts verify the verbatim English statement (`3.5M out of 10M`), the public summary does not attach a downloadable partner worksheet specifying how many consecutive monthly rounds qualify as *“regular monthly”*.
3. **Subnational 2025-June vs. 2027-Preliminary Comparable-Area Shifts**: Neither `2025_6.xlsx` nor `2027_0.xlsx` contains subnational rows. On `humanitarianaction.info` (`Plan 1716` & `Plan 1703`), the 2027 country plan headers read `Unpublished` (with preliminary figures as of late Nov 2026), and direct fetches to `data.humdata.org` and `reliefweb.int` were restricted in this environment. Subnational target tables were **not obtained in this investigation** (never interpolated by population shares, and never equated to global non-publication).

## 3. Two-Country Editorial Guardrails (Sudan & Afghanistan)

- **Indicator-Definition Contrast Only**: `17.6M (107%)`, `3.5M out of 10M`, and WFP’s `12.1M annual unique vs. 4.0M monthly average` must never be subtracted or divided to claim an “unassisted gap”, “shrinkage rate”, or “inflated/false reporting”.
- **In-Table Cross-Period Reference Only (`2025_6.xlsx` vs. `2027_0.xlsx`)**:
  - In **Sudan** (`2027` preliminary `10,990,764` Food + `2,851,776` MPCA = `13,842,540` vs. June 2025 urgent Food `14,200,000`, alongside `1,800,000` June 2025 urgent standalone MPC), the 2026 HNRP shifted early recovery and livelihood support to development frameworks and restricted locality inclusion (`11.4M` 2026 FSL target), while preliminary 2027 national HNRP targets rose to `23.27M` (`18.16M` prioritized in Severity 4–5 areas).
  - In **Afghanistan** (`2027` preliminary `7,967,189` Food + `412,657` MPCA = `8,379,846` vs. June 2025 urgent Food `10,500,000` across `145` of `401` districts), OCHA reports `19.2M` projected in `IPC Phase 3+` (incl. `5M` Emergency) while noting that lower preliminary 2027 HNRP PiN (`16.26M`) and Food Security PiN (`13.57M`) do not reflect improved conditions, but reflect changes in needs and a narrower shock-based scope focusing on `SO1`/`SO2` and limiting `SO3` (transitioning toward `UNSFA`).
- **Prohibited Subtractions & Comparisons**:
  - Never subtract seasonal `IPC Phase 3+` estimates minus HNRP `PiN` or `PiN` minus `People Targeted` to identify or count “excluded” individuals in Afghanistan or Sudan.
  - Never attribute the entire cross-year target difference solely to population-denominator or policy changes.
  - Never compare full-year 2025 cumulative reach (`12 months`) with partial-year Jan–Sep 2026 reach (`9 months`) to assert an annual decline.
  - Never label cross-page edition, scope, or metric differences (`Overall reached` vs. `Core reached`, or 4-country vs. 7-country Sudan RRP columns) as “official errors”.

## 4. Repository & Clean Evidence Package Contents

- `ScopeCheck.html`: Standalone offline bilingual interactive report (English default; toggle button or `#zh` / `?lang=zh` for Simplified Chinese).
- `README.md` & `README.zh-CN.md`: English and Simplified Chinese documentation.
- `SOURCE_DIRECTORY.md` & `scopecheck_source_catalog.csv`: 22 verified primary sources (7 SHA-256 checked CC-BY OCHA workbooks + 15 full-text-verified official UN records).
- `scopecheck_sudan_indicators.csv`: 13-attribute primary audit of Sudan’s annual cumulative, regular monthly, WFP, and severity indicators.
- `scopecheck_coverage_matrix.csv`: 14-row (2 countries × 7 dimensions) scope and source verification matrix.
- `scopecheck_country_comparison.csv`: Two-country in-table planning summary, same-year empirical counterexamples, and editorial guardrails.
- `scopecheck_conflicts.csv`: Neutral side-by-side documentation of 6 metric, geographic-scope, base-year, and cut-off vintage differences across official pages and workbooks.
- `scopecheck_data.json`: Structured JSON bundle generated by `analyze_scopecheck.py` and consumed by `build_scopecheck.py`.
- `analyze_scopecheck.py`, `build_scopecheck.py`, `test_scopecheck.py`, `package_evidence.py`: Pure Python 3 standard-library reproduction, testing, and clean packaging scripts.
- `ATTRIBUTION_AND_LICENSE.md` & `SHA256SUMS.txt`: CC BY 4.0 attribution and SHA-256 file manifest.
- `ScopeCheck-evidence.zip`: Clean redistributable archive (excluding prior draft artifacts, private paths, and scheduling files).

## 5. Offline Reproduction & Verification (Python 3 Standard Library Only)

```bash
python3 analyze_scopecheck.py
python3 build_scopecheck.py
python3 test_scopecheck.py
python3 package_evidence.py
```
