# Humanitarian assistance

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.md)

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

Download the [repository ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/archive/refs/heads/main.zip) and open the HTML files locally. Run the checks below from the extracted root with Python 3.10 or later. Each linked study gives the data versions, definitions and optional rebuild steps.

~~~sh
(cd studies/EducationGap && python3 verify.py)
~~~
