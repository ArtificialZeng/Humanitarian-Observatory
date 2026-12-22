# 人道援助

[English](README.md) · [简体中文](README.zh-CN.md) · [AI4Science](https://github.com/ArtificialZeng/ArtificialZeng/blob/main/README.zh-CN.md)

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

下载[仓库压缩包](https://github.com/ArtificialZeng/Humanitarian-Observatory/archive/refs/heads/main.zip)后，在本地打开 HTML。用 Python 3.10 或更新版本从解压目录运行下列检查。各专题列有来源版本、指标定义和完整重建步骤。

~~~sh
(cd studies/EducationGap && python3 verify.py)
~~~
