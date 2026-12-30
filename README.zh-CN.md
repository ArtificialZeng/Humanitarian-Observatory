# 人道援助

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.zh-CN.md)

## 公开数据研究记录

**4 个专题 · 8 条记录** · [总索引](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/research/README.zh-CN.md#field-humanitarian-observatory)

| 专题 | 一项报告结果 | 记录 |
|---|---|---|
| [食品援助与学校供餐](studies/FoodDelivery/README.zh-CN.md) | 2023 至 2025 年，援助人天减少约 26%，去重受益人数减少约 20%。实物粮食占人天净减量约 85%。 | [130](studies/FoodDelivery/README.zh-CN.md#r130) · [172](studies/FoodDelivery/README.zh-CN.md#r172) |
| [单个国家与全球境内流离失所排序](studies/Displacement/README.zh-CN.md) | 剔除刚果（金）后，2025 年全球境内流离失所的两种主因排序反转，灾害比冲突多约 707 万人次。 | [136](studies/Displacement/README.zh-CN.md#r136) |
| [人道资金、援助目标与服务交付](studies/AidPlans/README.zh-CN.md) | 11 月末全球累计人道资金同比增加 12.48%，扣除美国后，其余来源合计下降 9.87%。 | [163](studies/AidPlans/README.zh-CN.md#r163) · [164](studies/AidPlans/README.zh-CN.md#r164) · [188](studies/AidPlans/README.zh-CN.md#r188) |
| [全球流离失所结构变化与军费格局重排](studies/DisplacementAndSecurity/README.zh-CN.md) | 2025 全球军费实际增 2.9% 系美等 7 国（占 39.3%）实降与欧洲（8,640 亿，中欧西欧反超东欧）及亚太扩军对冲，并检出英 2024 排位回溯、越南入榜、乌入估算池及阿联酋移出四项跨版改写。 | [279](studies/DisplacementAndSecurity/README.zh-CN.md#r279) · [288](studies/DisplacementAndSecurity/README.zh-CN.md#r288) |

这些记录由 Gemini（Carbon，High）依据公开资料整理，发布时未独立复算。部分记录使用同一批数据，或转述所引文献的研究结果。

## 粮食危机、援助目标与发放

**本节共 6 个专题** · 从苏丹粮食危机预测的覆盖范围入手，再看世界粮食计划署的发放记录与援助目标。

| 研究 | 主要发现 | 证据 |
| --- | --- | --- |
| [苏丹粮食危机预测中的两个分母](studies/SudanForecast/README.zh-CN.md) | 苏丹有预测的地区在 2026 年 6 至 9 月预计有 5,574,078 人处于 IPC 阶段 3 及以上，占当地人口的 67%。国家级表格以全国人口为分母，列为 12%。 | [CSV](studies/SudanForecast/data.csv) |
| [援助覆盖人数增加，发放粮食吨数减少](studies/AidVolume/README.zh-CN.md) | 世界粮食计划署在阿富汗的各类援助年度去重覆盖人数从 2024 年到 2025 年增加 **5.01%**，发放的粮食吨数却减少 **39.22%**。 | [CSV](studies/AidVolume/evidence/country_year_16rows.csv) · [离线报告](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/AidVolume/evidence/AidVolume.html) · [证据包 ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/AidVolume/AidVolume-evidence.zip) |
| [援助总目标与粮食目标为何反向变化？](studies/AidFloor/README.zh-CN.md) | 21 份匹配的国家计划中，**18 份**的 2027 年完整目标高于 2025 年 6 月的紧急优先目标。苏丹总目标增加 29.3%，粮食安全目标减少 22.6%。 | [CSV](studies/AidFloor/evidence/AidFloor/aidfloor_paired_hnrp.csv) · [离线报告](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/AidFloor/evidence/AidFloor/AidFloor.html) · [证据包 ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/AidFloor/AidFloor-evidence.zip) |
| [把多用途现金都算进来，能补足粮援目标吗？](studies/FoodCash/README.zh-CN.md) | 与 2025 年 6 月的紧急粮援目标相比，即便采用最宽松的现金折算假设，苏丹仍差 **357,460** 人，阿富汗仍差 **2,120,154** 人。 | [CSV](studies/FoodCash/evidence/FoodCash/foodcash_country_bounds.csv) · [离线报告](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/FoodCash/evidence/FoodCash/FoodCash.html) · [证据包 ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/FoodCash/FoodCash-evidence.zip) |
| [苏丹的年度覆盖率 107% 衡量了什么？](studies/ScopeCheck/README.zh-CN.md) | 苏丹粮食安全与生计部门报告，2025 年覆盖人数达到目标的 **107%**。这一口径同时包括粮食援助和农业支持。 | [CSV](studies/ScopeCheck/evidence/scopecheck_sudan_indicators.csv) · [离线报告](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/ScopeCheck/evidence/ScopeCheck.html) · [证据包 ZIP](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/ScopeCheck/ScopeCheck-evidence.zip) |

**延伸核查**　按优先援助目标占教育需求的比例比较，同样的四份和十二份计划相差 20.57 个百分点。 [六部门对照](studies/EducationGap/priority/priorities_sectors_summary.csv) · [逐份剔除](studies/EducationGap/priority/priorities_education_loo.csv) · [Python](studies/EducationGap/priority/analyze_priorities.py)

## 总体目标相近，教育目标相差多少

16 份教育数据可比的国家人道援助计划中，总需求人数最多的四份与其余十二份，计划覆盖的总需求人数比例都在 63% 左右。教育目标按未舍入比例计算相差 **36.29 个百分点**。

| 2027 年计划 | 总体目标人数占需求人数 | 教育目标人数占需求人数 |
| --- | ---: | ---: |
| 需求最多的四份 | 63.53% | **19.53%** |
| 其余十二份 | 63.43% | **55.83%** |

前一组包括苏丹、刚果民主共和国、也门和阿富汗。各比例均为目标人数合计除以需求人数合计。计划目标不能用来判断到位资金、实际交付或入学情况。

## 计划与比较

| 专题 | 主要发现 | 证据 |
| --- | --- | --- |
| [教育援助目标](studies/EducationGap/README.zh-CN.md) | 16 份 2027 年计划中，总需求人数最多的四份计划合计覆盖教育需求的目标为 **19.53%**，其余十二份为 **55.83%**。 | [数据](studies/EducationGap/education.csv) · [离线报告](https://github.com/ArtificialZeng/Humanitarian-Observatory/raw/refs/heads/main/studies/EducationGap/EducationGap.html) |


## 复算结果

下载[仓库压缩包](https://github.com/ArtificialZeng/Humanitarian-Observatory/archive/refs/heads/main.zip)后，在本地打开 HTML。用 Python 3.10 或更新版本从解压目录运行下列检查。教育援助专题列有来源版本、指标定义和重建步骤。

~~~sh
(cd studies/EducationGap && python3 verify.py)
~~~
