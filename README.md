# Humanitarian assistance

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.md)

## Food insecurity, aid targets and delivery

**6 studies in this collection** · Compare the areas covered by Sudan’s food crisis projection, then explore WFP deliveries and aid targets.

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
