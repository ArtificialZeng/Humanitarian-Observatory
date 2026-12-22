# Eight-Country WFP Annual Country Report Audit (2024–2025)

## 1. Lead Finding & Strict Editorial Boundaries
This self-contained evidence and visualization package synthesizes official public World Food Programme (**WFP**) Annual Country Reports (**ACRs**) and Summary Tables Annexes across eight major country operations for complete calendar years **2024** (`2024-01-01` to `2024-12-31`) and **2025** (`2025-01-01` to `2025-12-31`): **Afghanistan (`AF01`)**, **Syrian Arab Republic (`SY03`)**, **Ethiopia (`ET02`)**, **Yemen (`YE02`)**, **Somalia (`SO02`)**, **Democratic Republic of the Congo (`CD02`, strictly distinguished from Republic of the Congo `CG01`)**, **South Sudan (`SS02`)**, and **Sudan (`SD02`)**.

- **Lead Directly Supported Contrast**: In **Afghanistan (`AF01`)**, annual deduplicated beneficiaries across **all transfer modalities (`all_modalities_reach`)** increased by **`+5.01%`** (`11,807,531` to `12,399,327`), while actual distributed food tonnage decreased by **`-39.22%`** (`318,604` to `193,648 mt`), standalone nominal Cash decreased by **`-5.46%`** (`USD 115,290,053` to `USD 108,999,705`), and standalone nominal Vouchers decreased by **`-33.63%`** (`USD 33,792,153` to `USD 22,428,180`).
- **Critical Distinction**: Afghanistan's `+5.01%` headcount growth measures **deduplicated recipients across all modalities—not in-kind food recipients**. Even though recorded returnee beneficiaries rose (`113,339` in 2024 to `2,280,821` in 2025), their net contribution to deduplicated reach or displacement of other groups cannot be inferred.
- **Sharp Counterexamples**:
  - **Syrian Arab Republic (`SY03`)**: All-modalities deduplicated reach rose **`+59.00%`** (`3,641,182` to `5,789,441`), and **all three** transfer volumes expanded: distributed food tonnage rose **`+107.63%`** (`56,242` to `116,773 mt`), standalone Cash rose from an explicit printed table **`0` to `USD 5,055,500`**, and standalone Vouchers rose **`+287.30%`** (`USD 20,647,732` to `USD 79,968,062`).
  - **Ethiopia (`ET02`)**: Complete downloadable ACR PDF modality figures (p. 6–7) show unique in-kind `Food` beneficiaries fell **`-37.16%`** (`6,780,324` to `4,260,482`) alongside distributed food tonnage (**`-46.14%`**, `359,871` to `193,825 mt`), while Cash (**`+16.45%`**) and Value Vouchers (**`+220.05%`**) rose.
  - **Yemen (`YE02`) & Somalia (`SO02`)**: Actual distributed food tonnage increased by **`+67.05%`** (`135,685` to `226,663 mt`) and **`+2.72%`** (`39,657` to `40,734 mt`), respectively.
- **Non-Extrapolation & Unit Discipline**: Findings apply **solely** to WFP operations in these eight countries during 2024–2025. They do not measure global humanitarian aid, other organizations, individual daily caloric/gram rations, or local purchasing power. People, metric tons, and nominal US dollars are never added together.

## 2. Two Strictly Separated Questions (`country_decisions.csv`)

### Question 1 — Primary Question (Modality-Specific In-Kind Test)
*Within the same country operation across full calendar years 2024 and 2025, did actual in-kind food beneficiaries (`actual_food_beneficiaries`) increase while actual distributed food tonnage (`actual_mt_distributed`) decreased?*
- **Confirmed (`0` countries)**: None.
- **Excluded (`4` countries)**: **Ethiopia (`ET02`)** (in-kind beneficiaries `-37.16%` and tonnage `-46.14%`), **Syrian Arab Republic (`SY03`)** (tonnage `+107.63%`), **Yemen (`YE02`)** (tonnage `+67.05%`), **Somalia (`SO02`)** (tonnage `+2.72%`).
- **Insufficient Data (`4` countries)**: **Afghanistan (`AF01`)**, **Democratic Republic of the Congo (`CD02`)**, **South Sudan (`SS02`)**, and **Sudan (`SD02`)**. *Insufficient data is not proof of non-occurrence; one cannot state that zero of the eight countries experienced this pattern.*

### Question 2 — Secondary Exploratory Question (Formulated After Batch 1, Not Pre-Registered)
*When annual deduplicated all-modalities reach (`all_modalities_reach`) increased, did actual distributed food tonnage (`mt`), standalone Cash (`USD`), and standalone Vouchers (`USD`) each decrease?*
- **Confirmed (`1` country)**: **Afghanistan (`AF01`)** (`+5.01%` reach; `-39.22%` `mt`; `-5.46%` Cash; `-33.63%` Vouchers).
- **Excluded (`5` countries)**: **Syrian Arab Republic (`SY03`)**, **Yemen (`YE02`)**, **South Sudan (`SS02`)**, **Somalia (`SO02`)**, and **Ethiopia (`ET02`)** (each fails at least one confirmed condition).
- **Insufficient Data (`2` countries)**: **Democratic Republic of the Congo (`CD02`)** (reach `+1.77%`, `mt` `-29.10%`, Cash `-51.72%`, while 2024 Annex prints no voucher row—cannot be filled as zero—against 2025 Value Vouchers of `USD 1,361,115` newly introduced in North Kivu) and **Sudan (`SD02`)** (reach `+52.49%`, while 2024 `mt` and separated Cash/Vouchers were not extracted; 2024 unsplit `USD 53.8M` CBT cannot be treated as standalone Cash).

## 3. Accounting Rules & Editorial Corrections Applied
1. **Explicit Table Zero vs. Unreported Rows**: `0` is recorded only where an itemized row is printed in the official table with `Actual: 0` (`Syria 2024` Cash). Absent voucher rows (`DRC 2024` and `Yemen 2025`, harmonized from an earlier batch coding) are left blank (`""`), never filled as zero.
2. **Precision Downgrade on Narrative Approximations**: Sudan's 2025 narrative figure (`"9 million people received in-kind food assistance"`) is tagged `narrative_approx`. Without an explicit source-confirmed rounding rule, no deterministic headcount lower-bound increase is claimed; it is noted solely as an indicative clue above 2024 all-modality reach (`7,911,328`).
3. **Neutral Extraction Boundaries & Administrative Registry Consolidation**: Values not extracted in this static automated workflow are reported neutrally as unextracted comparable cells; automated tool boundaries do not prevent human readers from viewing the public WFP reports and interactive charts. Administrative record deduplication (`COMET` annual deduplication and Somalia's `RTBI` deactivation of `>3.9M` duplicate registration entries across overlapping lists) is documented strictly as administrative registry consolidation across multi-activity enrollment records.

## 4. Package Contents & Reproduction
- `AidVolume.html`: Self-contained, offline, mobile-responsive bilingual report (English default with instant Simplified Chinese toggle). Open directly in any browser.
- `country_year_16rows.csv`: Cleaned 16-row country-year master table (8 countries × 2024 & 2025).
- `country_decisions.csv`: 8-country directional comparison and two-question judgment table.
- `sources_clean.csv`: Line-by-line provenance and excluded-context ledger with direct official WFP URLs and page/table locators.
- `rebuild_aidatlas.py`: Pure Python 3 standard-library script. Run `python3 rebuild_aidatlas.py` to verify all verdicts and 1-to-1 HTML/CSV parity, or `python3 rebuild_aidatlas.py --write` to deterministically regenerate `country_decisions.csv` and `AidVolume.html`.
- `README.md` & `README.zh-CN.md`: Bilingual documentation.
