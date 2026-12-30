# Humanitarian assistance

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.md)

## Public data notes

**4 studies · 8 records** · [Research index](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.md#field-humanitarian-observatory)

| Study | One reported finding | Records |
|---|---|---|
| [Food assistance and school meals](studies/FoodDelivery/README.md) | From 2023 to 2025, WFP assistance days fell about 26% while the number of distinct beneficiaries fell about 20%. In-kind food accounted for about 85% of the net fall in assistance days. | [130](studies/FoodDelivery/README.md#r130) · [172](studies/FoodDelivery/README.md#r172) |
| [How one country affects displacement rankings](studies/Displacement/README.md) | Excluding the Democratic Republic of the Congo reversed the global ranking of the two main causes of internal displacement in 2025. Disasters then exceeded conflict by about 7.07 million movements. | [136](studies/Displacement/README.md#r136) |
| [Funding, targets and services delivered](studies/AidPlans/README.md) | The UN’s Financial Tracking Service recorded $23.44 billion in humanitarian funding through November 2026, up 12.48% from $20.84 billion at the same point in 2025. The US contribution rose by $4.35 billion, more than the $2.60 billion increase in the global total. | [163](studies/AidPlans/README.md#r163) · [164](studies/AidPlans/README.md#r164) · [188](studies/AidPlans/README.md#r188) |
| [Global displacement shifts and military spending reallocations](studies/DisplacementAndSecurity/README.md) | Real global military spending rose 2.9% in 2025 as real cuts in 7 countries led by the US (-7.5%, 39.3% share) were offset by Europe ($864B, Central/Western overtaking Eastern) and Asia-Pacific buildups, alongside four cross-edition shifts (UK 2024 rank, Vietnam, Ukraine, UAE). | [279](studies/DisplacementAndSecurity/README.md#r279) · [288](studies/DisplacementAndSecurity/README.md#r288) |

Gemini (Carbon, High) analysed public sources for these notes. The figures have not been independently recalculated for publication. Some records revisit the same data or report results from the cited authors.

## Food insecurity, aid targets and delivery

**6 studies in this section** · Compare the areas covered by Sudan’s food crisis projection, then explore WFP deliveries and aid targets.

| Study | Finding | Evidence |
| --- | --- | --- |
| [Sudan’s food crisis forecast had two denominators](studies/SudanForecast/README.md) | The June–September 2026 projection of 5,574,078 people in IPC Phase 3 or above appears as 67% of the population in the covered areas and 12% against a national population figure. | [CSV](studies/SudanForecast/data.csv) |
| [More people reached, less food distributed](studies/AidVolume/README.md) | In Afghanistan, WFP reported **5.01% more** people reached across all aid types in 2025 than in 2024, while food tonnage fell **39.22%**. | [CSV](studies/AidVolume/evidence/country_year_16rows.csv) · [Offline report](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/AidVolume/evidence/AidVolume.html) · [Evidence ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/AidVolume/AidVolume-evidence.zip) |
| [When the total target and the food target diverge](studies/AidFloor/README.md) | In **18 of 21** matched national plans, the full 2027 target exceeded the June 2025 urgent target. In Sudan the overall target rose 29.3% while the food security target fell 22.6%. | [CSV](studies/AidFloor/evidence/AidFloor/aidfloor_paired_hnrp.csv) · [Offline report](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/AidFloor/evidence/AidFloor/AidFloor.html) · [Evidence ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/AidFloor/AidFloor-evidence.zip) |
| [Could cash targets close the food target gap?](studies/FoodCash/README.md) | Even the most generous cash assumption leaves target gaps of **357,460** for Sudan and **2,120,154** for Afghanistan relative to June 2025 urgent food targets. | [CSV](studies/FoodCash/evidence/FoodCash/foodcash_country_bounds.csv) · [Offline report](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/FoodCash/evidence/FoodCash/FoodCash.html) · [Evidence ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/FoodCash/FoodCash-evidence.zip) |
| [What did Sudan’s 107% annual reach measure?](studies/ScopeCheck/README.md) | Sudan’s food security and livelihoods sector reported reaching **107%** of its 2025 target. The measure includes agricultural support alongside food assistance. | [CSV](studies/ScopeCheck/evidence/scopecheck_sudan_indicators.csv) · [Offline report](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/ScopeCheck/evidence/ScopeCheck.html) · [Evidence ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/ScopeCheck/ScopeCheck-evidence.zip) |

**Related check**　For education, prioritized targets as a share of need differed by 20.57 percentage points between the same groups of four and twelve plans. [Six sectors](studies/EducationGap/priority/priorities_sectors_summary.csv) · [Leave-one-out checks](studies/EducationGap/priority/priorities_education_loo.csv) · [Python](studies/EducationGap/priority/analyze_priorities.py)

## Similar overall targets, different education targets

Among 16 national humanitarian plans with comparable education figures, the four with the largest overall needs and the other twelve both targeted about 63% of people in need. The gap for education was **36.29 percentage points** before rounding.

| 2027 plans | Overall target / need | Education target / need |
| --- | ---: | ---: |
| Four largest | 63.53% | **19.53%** |
| Other twelve | 63.43% | **55.83%** |

Sudan, the Democratic Republic of the Congo, Yemen and Afghanistan form the first group. Each ratio divides the sum of targets by the sum of needs. Targets alone cannot establish funding, delivery or school attendance.

## Plans and comparisons

| Study | Finding | Evidence |
| --- | --- | --- |
| [Education targets](studies/EducationGap/README.md) | Across 16 plans for 2027, the four with the largest overall needs targeted **19.53%** of education needs. The other twelve targeted **55.83%**. | [Data](studies/EducationGap/education.csv) · [Offline report](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/EducationGap/EducationGap.html) |


## Check the results

Download the [repository ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/archive/refs/heads/main.zip) and open the HTML files locally. Run the checks below from the extracted root with Python 3.10 or later. The education study gives the data versions, definitions and optional rebuild steps.

~~~sh
(cd studies/EducationGap && python3 verify.py)
~~~
