# Education in the 2027 humanitarian plans

[简体中文](README.zh-CN.md) · [Interactive report](EducationGap.html) · [Source rows](education.csv) · [Sensitivity](sensitivity.csv)

In 16 national Humanitarian Needs and Response Plans with comparable education data, the four largest by overall people in need and the remaining twelve have almost the same overall target share. Education targets tell a different story.

| People, grouped by overall need | Top four | Other twelve |
| --- | ---: | ---: |
| Overall need | 94,488,417 | 83,750,076 |
| Overall target | 60,024,990 | 53,124,769 |
| Overall target / need | 63.53% | 63.43% |
| Education need | 29,955,593 | 23,434,290 |
| Education target | 5,850,870 | 13,082,544 |
| Education target / need | **19.53%** | **55.83%** |

Sudan, the Democratic Republic of the Congo, Yemen and Afghanistan are the top four. The education gap of 36.29 percentage points is calculated before rounding. The ratio combines target counts and divides by the corresponding need counts. Giving each plan equal weight gives 18.58% and 56.50%. Each of the [15 ways to split the ranking](groups.csv) shows a lower share in the higher-need group under both weights. These splits overlap. They are descriptive comparisons, with no claim of statistical independence.

## What changes the result?

- The cutoff was chosen after viewing the data. Leave one plan out of its original group and the difference ranges from 32.0 to 40.6 points. Restrict to plans shared with 2026 and rank by the previous launch's overall need, and the difference narrows to 9.6 points.
- The four plans' education need minus target totals 24,104,723. All 18 reported education targets sum to 20,385,142. Only 7 of the [1,820 possible quartets](four_plan_sets.csv) among the 16 exceed that benchmark. This is an enumeration, not a probability calculation. Ranking by 2027 requested dollars gives 10,648,464, and ranking by 2026 overall need gives 20,331,211.
- Protection and shelter also have lower shares in the larger group under all 15 splits. [Seven sectors](sectors.csv) use separate denominators. No one is counted across sectors to estimate a total. The education comparison excludes four HNRPs without education rows and Venezuela without an education need value. The 18 targets include Venezuela and Papua New Guinea's flash appeal.
- The values are plans. They cannot quantify actual aid, children missing school, or a causal effect. Sector populations and operational constraints differ. See [OCHA's launch overview](https://humanitarianaction.info/article/gho-2027-at-a-glance).

## The broader appeal

The 20 HNRPs shared between 2026 and 2027 added 17,544,674 to combined overall targets, while estimated need grew by 1,438,495. [Myanmar's plan](https://humanitarianaction.info/plan/1711/document/myanmar-humanitarian-needs-and-response-plan-2027/article/22-people-targeted-and-people-prioritized-0) documents a change to its targeting method. A new HNRP classification for the Occupied Palestinian Territory adds 3.03 million to the HNRP category, after a 3 million flash appeal in the previous launch. The [matched changes](matched.csv) and [launch row sums](launch.csv) are separate from the official global totals. National and regional rows can overlap. A 2025 mixed plan label is excluded by strict type matching.

## Reproduction

Open the HTML offline. Run the following in this folder. The first check uses Python 3.10+ with the standard library. The full rebuild also uses openpyxl. All three original workbooks are included.

```sh
python3 verify.py
python3 measure.py
python3 verify.py
python3 render.py
```

The independent checker reads XML in the original files, compares the two 2027 plan listings and reconstructs the main comparisons. Worksheet 2 columns C, D and E hold education need, target and priority. See rows 122, 22, 178 and 2, respectively for the four countries in rank order. See [inputs](inputs.json) for original links, file hashes and source metadata. A current online file can change.

Data © OCHA HQ, Global Humanitarian Overview [2025](https://data.humdata.org/dataset/global-humanitarian-overview-2025), [2026](https://data.humdata.org/dataset/global-humanitarian-overview-2026) and [2027](https://data.humdata.org/dataset/global-humanitarian-overview-2027), [CC BY](https://creativecommons.org/licenses/by/4.0/). Retrieved 21 December 2026 UTC. Calculations, grouping, translations and graphics are independent work. OCHA has not reviewed or endorsed this analysis.
