# ScopeCheck Official Source Directory & Indicator Definitions / 官方来源目录与指标原文定义

All local OCHA workbooks were verified via SHA-256 checksums and parsed directly from XML without running formulas or macros. Every external official citation below was verified directly from full official webpages/reports (zero search-snippet-only claims).

## 1. Sudan Core Reach & Continuity Indicator Definitions (13-Attribute Primary Audit)

### SDN-IND-01 — 17.6 million reached / 107% of cluster target (2025 FSL cumulative reach)
- **中文指标名称**: 累计触达 1,760 万人 / 达集群目标 107%（2025 年苏丹 FSL 全年累计触达）
- **Agency / 机构**: UN OCHA (Humanitarian Action) & Sudan Food Security and Livelihoods (FSL) Cluster
- **Exact Title / 标题**: Population | Sudan Humanitarian Response Plan 2025; Food Security and Livelihoods | Sudan HRP 2025; Glossary | Humanitarian Action
- **Direct URL / 直接网址**: https://humanitarianaction.info/plan/1220/population
- **Additional Official URLs / 关联官方网址**: https://humanitarianaction.info/plan/1220/ge/7779 ; https://humanitarianaction.info/glossary ; https://fscluster.org/sudan
- **Section or Cell / 章节或单元格**: `Table 'Population data by cluster' -> Row 'Food Security and Livelihoods' (12-Dec-2026); ge/7779 KPI header (06-Nov-2026); Glossary 'People Reached'; fscluster.org/sudan 'Reach Calculation Methodology'`
- **Publication Date / 发布日期**: `2024-12-31 (plan launch); cluster reach table updated 2026-11-06 & 2026-12-12`
- **Observation Window / 观测起止日**: `2025-01-01` to `2025-12-31`
- **Geographic Scope / 地理范围**: Sudan nationwide across all 18 states (excludes hosted refugees, tracked under Refugee Response)
- **Statistical Unit / 统计单位**: Individuals (cumulative annual cluster-level count)
- **Numerator / 分子**: 17.6 million cumulative People Reached reported by 98 FSL Cluster partners across Activities CA1-CA13 (in-kind & cash/voucher food at 100%, 70%, 50% rations, community-kitchen hot meals, Food for Assets, plus emergency agriculture, livestock, fisheries, veterinary, and livelihood support). / FSL 集群伙伴在 2025 全年跨 CA1-CA13 活动上报的 1,760 万累计触达人数（合并了 100%/70%/50% 实物与现金券口粮、社区厨房热餐、以工代赈，以及应急种子、畜牧、渔业、兽医和生计支持）。
- **Denominator / 分母**: 16.5 million (exact 16,459,354 in 2025_6.xlsx!'Hyper-prioritized by country'!C179) full-year 2025 FSL People Targeted, out of 25.1 million FSL People in Need (17.6M / 16.5M = 107% rounded). / 2025 年苏丹 FSL 全年计划目标人数 1,650 万（2025_6.xlsx!C179 精确值为 16,459,354，源自 2,510 万部门需求人口 PIN；1,760 万 / 1,650 万 = 107%）。
- **Assistance Type / 援助类型**: Combined emergency food distributions (in-kind, CVA, hot meals, FFA) AND seasonal emergency agricultural/livestock inputs & veterinary services. / 应急食物发放（实物口粮、现金/代金券、热餐、以工代赈）与季节性应急农业/畜牧生产资料及兽医服务的合并口径。
- **Includes Seeds & Agricultural Inputs / 是否含种子农资**: YES — Explicitly includes emergency agriculture, seeds, livestock, fisheries, and veterinary support (CA9-CA13). / 包含——明确纳入应急种子、农具、畜牧、渔业与兽医服务（CA9-CA13）。
- **Deduplication Method / 去重方式**: Reported via monthly partner 5W (ActivityInfo). Per fscluster.org/sudan verbatim methodology: 'Food Assistance: Max number of people Reached per organization per locality. Agriculture and Livelihoods: Sum of people reached per locality.' Does not track unique individuals longitudinally across months, organizations, or displacement localities. / 基于伙伴月度 5W（ActivityInfo）汇总。据 fscluster.org/sudan 原文公式：“食物援助取每个机构在每个地方（locality）触达人数的最大值；农业与生计取各地方触达人数之和。”不作跨机构、跨迁徙地或跨月同一自然人连续追踪。
- **Continuity Verbatim Definition / 持续性原文定义**: OCHA Glossary ('People Reached'): 'Based on the 2016 IASC guidance on Humanitarian Population Figures, “People Reached” include those who have received some form of assistance. Without any additional information, this figure says little about how long and how well this assistance covers the needs of the affected population.'
- **持续性释义 (ZH)**: OCHA 官方术语表原文界定：“‘触达人数’包含收到某种形式援助的人。在没有额外信息的情况下，该数字几乎不能说明援助持续了多久、以及在多大程度上满足了受影响人群的需求。”某机构在某地全年仅发放 1 个月半量口粮或 1 次种子，其峰值或地方加总即全额计入年度累计触达。
- **Allowed Use & Guardrail / 适用边界**: Valid measure of cumulative annual cluster reach relative to the 2025 annual plan target; CANNOT prove monthly food receipt and MUST NOT be subtracted against monthly reach figures. / 可用于衡量全年至少获得过一次粮农集群干预的累计规模与年度计划目标之比；不能证明受援者每月领到食物，亦不可与月度指标相减计算所谓“缺口”或“虚报”。

### SDN-IND-02 — 3.5 million out of 10 million receiving regular monthly food assistance (GHO 2026 report)
- **中文指标名称**: 1,000 万极重度粮食不安全人口中 350 万人获得经常性月度食物援助（GHO 2026 报告）
- **Agency / 机构**: UN OCHA (Humanitarian Action — Global Humanitarian Overview 2026)
- **Exact Title / 标题**: Sudan | Global Humanitarian Overview 2026; Under fire and under pressure: what happens when humanitarian action is hindered | GHO 2026
- **Direct URL / 直接网址**: https://humanitarianaction.info/plan/1514/article/sudan-4
- **Additional Official URLs / 关联官方网址**: https://humanitarianaction.info/document/global-humanitarian-overview-2026/article/under-fire-and-under-pressure-what-happens-when-humanitarian-action-hindered ; https://fscluster.org/sudan
- **Section or Cell / 章节或单元格**: `sudan-4 Section '2025 in review -> Consequences of funding cuts -> Food Security'; under-fire-and-under-pressure Section 'Cuts in food assistance and emergency agriculture are jeopardizing lives' & Reference 4`
- **Publication Date / 发布日期**: `2025-12-08`
- **Observation Window / 观测起止日**: `2025-01-01 (per Reference 4: 'Unless otherwise specified, data presented in this article covers the period January – November 2025')` to `2025-11-30 (late-2025 current status reported at GHO 2026 launch on 8 Dec 2025; exact single cut-off day not specified in text)`
- **Geographic Scope / 地理范围**: Across Sudan (nationwide synthesis provided by country operation/clusters)
- **Statistical Unit / 统计单位**: Individuals
- **Numerator / 分子**: 3.5 million severely and extremely food-insecure people 'are receiving regular monthly food assistance across Sudan' (present-progressive status of regular monthly food distributions; excludes agricultural seed/livestock packages). / 原文表述为全苏丹“正在获得经常性月度食物援助（are receiving regular monthly food assistance）”的 350 万严重及极端粮食不安全人口（仅指按月食物援助，不含农业种子/畜牧包）。
- **Denominator / 分母**: 10 million 'severely and extreme[ly] food insecure' people across Sudan—corresponding to Sudan FSL Cluster Severity Levels 4 & 5 (fscluster.org/sudan and May 2026 FSL Advocacy Note report 10,199,290 / 10.2M people in 'Severe & Extreme Levels (Levels 4 and 5)'). Note: distinct from the Sep 2025 IPC Phase 4+5 lean-season total of 6.72M. / 全苏丹 1,000 万“严重和极端粮食不安全”人口——对应苏丹 FSL 集群严重度 4 级与 5 级人口口径（fscluster.org/sudan 公布 4+5 级精确人数为 10,199,290 人，即 1,020 万取整；注：该分母不同于 2025 年 9 月 IPC 4+5 级的 672 万人）。
- **Assistance Type / 援助类型**: Regular monthly food assistance (food rations / food transfers; excludes one-off agricultural input distributions). / 经常性月度食物援助（按月口粮/食物转移；不含季节性农资发放）。
- **Includes Seeds & Agricultural Inputs / 是否含种子农资**: NO — Explicitly refers to 'regular monthly food assistance' only. / 不包含——原文明确限定为“经常性月度食物援助（regular monthly food assistance）”。
- **Deduplication Method / 去重方式**: Operational synthesis supplied by Sudan country operation/cluster to OCHA GHO 2026 (Ref. 4); the public GHO webpage does not publish the underlying partner micro-table or specify how many consecutive months define 'regular monthly'. / 由苏丹国别行动/集群直接向 OCHA GHO 2026 提供（见注释 4）；公开网页未附底层微观汇总表，亦未规定连续领取几个月才计入“regular monthly”。
- **Continuity Verbatim Definition / 持续性原文定义**: Verbatim English: 'Only 3.5 million people severely and extreme food insecure, out of 10 million, are receiving regular monthly food assistance across Sudan.' (Present progressive 'are receiving regular monthly', NOT annual cumulative at-least-once reach.)
- **持续性释义 (ZH)**: 英文原文使用现在进行时“are receiving regular monthly food assistance”（正在获得经常性月度食物援助），描述的是年末编纂时点上的月度经常性口粮覆盖状态，既非全年累计人次，也非 1,650 万全年混合计划目标的同分母子集。
- **Allowed Use & Guardrail / 适用边界**: Use strictly as a separate indicator showing late-2025 regular monthly food coverage within the 10M severe/extreme caseload; DO NOT subtract 3.5M from 17.6M or compute a 'coverage shrinkage rate'. / 仅作为衡量 1,000 万极重度需求群体中经常性月度口粮状态的独立指标作释义对照；严禁用 1,760 万减 350 万计算“断供人数”或“覆盖缩水率”。

### SDN-IND-03 — WFP 2025: 12,064,333 annual unique beneficiaries (9.9M SO1 emergency food) vs. 4 million average monthly reach
- **中文指标名称**: 世粮署（WFP）2025 年报：全年去重受援 12,064,333 人（应急口粮 990 万）vs 月均触达 400 万人
- **Agency / 机构**: World Food Programme (WFP)
- **Exact Title / 标题**: Sudan Annual Country Report 2025 (Country Strategic Plan SD02, 2019–2026)
- **Direct URL / 直接网址**: https://www.wfp.org/operations/annual-country-report?operation_id=SD02&year=2025
- **Additional Official URLs / 关联官方网址**: https://www.wfp.org/stories/sudans-war-three-years-shattered-dreams-soaring-hunger-shrinking-aid
- **Section or Cell / 章节或单元格**: `Sections 'Overview' (paragraphs 3–4 & 7) and 'Data Notes' (unique annual beneficiary adjustment note)`
- **Publication Date / 发布日期**: `2026 (WFP 2025 Annual Country Report cycle; companion WFP operational story dated 2026-04-14)`
- **Observation Window / 观测起止日**: `2025-01-01` to `2025-12-31`
- **Geographic Scope / 地理范围**: Sudan nationwide (WFP direct & cooperating-partner operations across Sudan)
- **Statistical Unit / 统计单位**: Unique individuals (annual) vs. monthly average individuals assisted per month
- **Numerator / 分子**: Annual unique: 12,064,333 (12.1M) across all WFP CSP activities, including 9.9M under Strategic Outcome 1 life-saving emergency food assistance (>300,000 mt food + $147.8M CBT), plus nutrition, school feeding (769k), asset creation (306k), and smallholder support (225k). Monthly cadence: 'average monthly reach (from 2 million people every month in 2024 to 4 million in 2025)'. / 年度去重：全活动共 12,064,333 人（1,210 万），其中战略成果 1（救生应急食物援助）为 990 万人（逾 30 万吨实物口粮 + 1.478 亿美元现金券），另有营养、校餐（76.9 万）、资产创建（30.6 万）与小农支持（22.5 万）。月度规模：2025 年“月均触达（average monthly reach）”为每月 400 万人（2026 年 4 月 WFP 报道为每月触达 350 万人）。
- **Denominator / 分母**: Standalone operational reach count (contextualized against 30.4M national HNRP PIN and 21.2M Sep 2025 lean-season acute food-insecure total cited in report). / 机构实际执行人数指标（报告背景对照了全国 3,040 万 HNRP 需求人口与 2025 年 9 月青黄不接期 2,120 万急性粮食不安全人口）。
- **Assistance Type / 援助类型**: Disaggregated by Strategic Outcome: SO1 emergency food (in-kind, digital cash, hot meals via ERRs) reported separately from SO2 nutrition/school meals and SO3 resilience/smallholder inputs. / 按战略成果分列：SO1 应急食物（实物、数字现金、应急响应室热餐）与 SO2 营养/校餐、SO3 韧性/小农投入分开报告。
- **Includes Seeds & Agricultural Inputs / 是否含种子农资**: PARTIAL IN TOTAL (225k smallholder farmers in 12.1M total), EXCLUDED FROM SO1 (9.9M emergency food). / 总计 1,210 万中含 22.5 万小农支持，但单列的 SO1 应急食物（990 万）不含农业农资。
- **Deduplication Method / 去重方式**: Verbatim WFP Data Note: 'To produce estimates of the total number of unique beneficiaries WFP has assisted yearly, the data from all activities and transfer modalities must be adjusted to eliminate overlaps and add new beneficiaries.' / WFP 数据注释原文：“为估算 WFP 全年援助的唯一受援总人数，须对所有活动和转移方式的数据进行调整，以消除重叠并计入新增受援者。”
- **Continuity Verbatim Definition / 持续性原文定义**: Verbatim English: 'Across all activities, WFP assisted 12.1 million people... reflecting successful scale-up efforts during the year that doubled the average monthly reach (from 2 million people every month in 2024 to 4 million in 2025).'
- **持续性释义 (ZH)**: 同一机构在同一 2025 日历年内，全年去重受援人数（1,210 万；应急食物 990 万）是其月均触达人数（每月 400 万）的约 2.5 至 3 倍——直接证明在战乱迁徙、准入受阻与口粮削减下，不同月份触达的是部分轮换的人群，年度去重大数绝不等于每人连续 12 个月获援。
- **Allowed Use & Guardrail / 适用边界**: Strongest same-agency, same-year empirical proof distinguishing annual unique reach from average monthly reach. / 同一机构、同一完整年度内区分“年度去重总触达”与“月均实际触达”的最强实证依据。

### SDN-IND-04 — 16.5M full 2025 FSL target = ~8.4M emergency food + ~15.1M emergency agricultural livelihoods (reprioritized to 14.2M in June 2025)
- **中文指标名称**: 2025 年苏丹 FSL 全年目标 1,650 万 = 约 840 万应急食物 + 约 1,510 万应急农业生计（6 月紧急优先调为 1,420 万）
- **Agency / 机构**: UN OCHA & Sudan Food Security and Livelihoods (FSL) Cluster
- **Exact Title / 标题**: 3.3. Food Security and Livelihoods (FSL) | Sudan HNRP 2025; FSL Logframe; Hyper_prioritized_GHO_2025_June_HDX.xlsx (2025_6.xlsx)
- **Direct URL / 直接网址**: https://humanitarianaction.info/plan/1220/document/sudan-humanitarian-needs-and-response-plan-2025/article/33-food-security-and-livelihoods-fsl
- **Additional Official URLs / 关联官方网址**: https://humanitarianaction.info/plan/1220/ge/7779/logframe ; https://humanitarianaction.info/plan/1220/document/sudan-humanitarian-needs-and-response-plan-2025/article/re-prioritized-humanitarian-needs-and-response-plan-hnrp-3
- **Section or Cell / 章节或单元格**: `Section 'Response Strategy' paragraph 1; Logframe CA1–CA13; 2025_6.xlsx!'Hyper-prioritized by country'!C179:G179`
- **Publication Date / 发布日期**: `2024-12-31 (2025 HNRP); 2025-04-15 (Reprioritized note); 2025-07-15 (2025_6.xlsx)`
- **Observation Window / 观测起止日**: `2025-01-01` to `2025-12-31`
- **Geographic Scope / 地理范围**: All 18 states of Sudan (initial HNRP prioritized 54 localities across all 3 groups + all IDPs outside them; Apr/June 2025 urgent subset focused on JIAF Severity 4 & 5)
- **Statistical Unit / 统计单位**: Planned targeted individuals (annual planning envelope)
- **Numerator / 分子**: 16,459,354 full-year targeted individuals ($1,536,551,646), decomposed in Section 3.3 as: 'Of these, around 8.4 million people will receive emergency food assistance, and around 15.1 million will benefit from emergency agricultural livelihood support' (with planned convergence); June 2025 urgent prioritized subset = 14,200,000 ($1,294,970,746). / 全年计划目标 16,459,354 人（15.37 亿美元），第 3.3 章原文拆解为：“其中约 840 万人将获得应急食物援助，约 1,510 万人将受益于应急农业生计支持”（两者存在重叠协同）；2025 年 6 月紧急优先子集为 14,200,000 人（12.95 亿美元）。
- **Denominator / 分母**: 25.1 million FSL Cluster People in Need (based on June 2024 IPC Phase 3+ excluding hosted refugees). / 2,510 万 FSL 部门需求人口 PIN（基于 2024 年 6 月 IPC 3+ 估算，剔除境内难民）。
- **Assistance Type / 援助类型**: Planned mix of 100%/70%/50% food rations (in-kind CA1-CA3: 329k/2.7M/4.0M; cash/vouchers CA4-CA6: 272k/1.0M/1.7M), hot meals, FFA, and seasonal agricultural/livestock/fisheries/vet inputs. / 计划层面混合了 100%/70%/50% 口粮（实物 CA1-CA3 分别为 32.9 万/270 万/400 万；现金券 CA4-CA6 分别为 27.2 万/100 万/170 万）、热餐、以工代赈及季节性农牧渔兽医投入。
- **Includes Seeds & Agricultural Inputs / 是否含种子农资**: YES — ~15.1M of the 16.5M envelope was planned for agricultural livelihood support (no public food-vs-agri split was published for the 14.2M June urgent subset). / 包含——1,650 万总目标中约 1,510 万为应急农业生计支持（6 月 1,420 万紧急优先子集未公开内部口粮与农资拆分）。
- **Deduplication Method / 去重方式**: Ex-ante cluster planning envelope allowing convergence between emergency food (~8.4M) and agricultural livelihoods (~15.1M) within the 16.5M ceiling. / 事前计划目标上限，允许应急食物（约 840 万）与应急农业生计（约 1,510 万）在 1,650 万总盘子内重叠覆盖同一脆弱农户。
- **Continuity Verbatim Definition / 持续性原文定义**: Verbatim English: 'Emergency food assistance will include general food distribution through various modalities: in-kind modality and cash/voucher modality (full ration /100 per cent/, reduced ration /70 per cent/, and half-ration /50 per cent)...' (Does not guarantee 12 full monthly rations to 16.5M people.)
- **持续性释义 (ZH)**: 计划目标本身是全年事前规划上限，且明文包含半量（50%）、七折（70%）口粮及季节性农资，既非实际获援人数，也不代表 1,650 万或 1,420 万人全年每月领取全额口粮。
- **Allowed Use & Guardrail / 适用边界**: Explains why 2025 FSL targets (16.46M / 14.20M) are not like-for-like with post-2026 Reset HNRP Food Security targets (11.4M in 2026; 10.99M preliminary in 2027) after livelihood activities were shifted to development frameworks. / 解释为何 2025 年含 1,510 万农业生计的混合目标（1,646 万 / 1,420 万）与 2026 年“人道重置”剥离生计支持后的粮食安全目标（2026 年 1,140 万；2027 初步 1,099 万）不能当作同口径削减直接相减。

### SDN-IND-05 — 21.24M IPC Phase 3+ in Sep 2025 (6.34M Phase 4 + 375k Phase 5) vs. 10.20M in FSL Cluster Severity Levels 4 & 5 (2026 HNRP)
- **中文指标名称**: 2025 年 9 月 IPC 3+ 急性饥饿 2,124 万（4+5 级 672 万）vs 2026 HNRP 粮食集群严重度 4+5 级 1,020 万
- **Agency / 机构**: IPC Global Platform (Sudan Technical Working Group / FRC) & Sudan FSL Cluster (fscluster.org)
- **Exact Title / 标题**: Sudan: Acute Food Insecurity Situation for September 2025 and Projections for Oct 2025–Jan 2026 and Feb–May 2026; Sudan | Food Security Cluster
- **Direct URL / 直接网址**: https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1159787/
- **Additional Official URLs / 关联官方网址**: https://fscluster.org/sudan ; https://fscluster.org/sudan/document/advocacy-note-emergency-agricultural
- **Section or Cell / 章节或单元格**: `IPC Analysis Totals table (Current: Aug–Sep 2025; Projected 1: Oct 2025–Jan 2026; Projected 2: Feb–May 2026); fscluster.org/sudan 'Food Security is Deteriorating in Sudan' bullets`
- **Publication Date / 发布日期**: `2025-11-03 (IPC release); 2026-05-05 & late-2026 update (fscluster.org/sudan)`
- **Observation Window / 观测起止日**: `2025-08-01 (IPC Current period) / 2026-01-01 (2026 HNRP baseline)` to `2026-05-31 (IPC projection window) / 2026-12-31 (2026 HNRP cycle)`
- **Geographic Scope / 地理范围**: IPC Sep 2025 analysed 47,490,883 population (46,649,479 in Feb–May 2026 due to unclassifiable conflict areas); 2026 FSL HNRP covers 28,872,672 PiN (61.7% of ~46.8M–48M population)
- **Statistical Unit / 统计单位**: Estimated food-insecure individuals by severity classification
- **Numerator / 分子**: IPC Sep 2025 peak lean season: 21,241,056 in IPC Phase 3+ (14,523,011 Phase 3 + 6,342,656 Phase 4 + 375,389 Phase 5; post-harvest Oct 2025–Jan 2026: 19,206,275). 2026 HNRP FSL Cluster JIAF-aligned needs: 28,872,672 overall FSL PiN, of whom 10,199,290 (21.8%) are in Severe & Extreme Levels 4 and 5 (including 817,270 in Level 5). / IPC 2025 年 9 月青黄不接峰值：IPC 3+ 共 21,241,056 人（3 级 14,523,011 + 4 级 6,342,656 + 5 级 375,389；收获后 2025 年 10 月–2026 年 1 月为 19,206,275 人）。2026 HNRP 粮食集群 JIAF 需求评估：总 PIN 为 28,872,672 人，其中严重与极端（4 级和 5 级）为 10,199,290 人（含 5 级 817,270 人）。
- **Denominator / 分母**: Analysed national population in each framework (47.49M in Sep 2025 IPC; ~46.8M–48M in 2026 HNRP FSL). / 各评估体系下的分析总人口（2025 年 9 月 IPC 分析人口为 4,749 万；2026 HNRP 粮食集群总人口基数约 4,680 万–4,800 万）。
- **Assistance Type / 援助类型**: Needs assessment classification (not an aid-delivery count; IPC notes significant humanitarian food assistance is accounted for in phase classification). / 灾情需求严重度评估指标（非援助发放统计；IPC 注明相分类已计入现有大规模人道粮食援助的缓解效应）。
- **Includes Seeds & Agricultural Inputs / 是否含种子农资**: N/A (Needs classification; 2026 FSL PiN covers populations requiring urgent food and/or livelihoods assistance). / 不适用（属需求评估；2026 FSL PIN 涵盖需要紧急食物和/或生计援助的人群）。
- **Deduplication Method / 去重方式**: Area-based population prevalence estimation under IPC Technical Manual 3.1 / JIAF sector severity rules. / 按 IPC 技术手册 3.1 版与 JIAF 部门严重度规则进行的区域人口比例估算。
- **Continuity Verbatim Definition / 持续性原文定义**: IPC explicitly warns: 'During the post-harvest and pre-lean season (February - May 2026)... This apparent reduction in numbers is primarily due to the inability to classify several high-concern areas.'
- **持续性释义 (ZH)**: 展示为何“严重需求人口”分母本身随季节窗口（9 月青黄不接峰值 vs 收获后）、无法进入评估的围困区（如迪灵 Dilling 因缺数据未能评级）以及评估体系（纯 IPC 相位 vs 集群 JIAF 4+5 级 1,020 万）而异，绝不可跨体系相减推算“被排除个体”。
- **Allowed Use & Guardrail / 适用边界**: Clarifies the 10M severe/extreme denominator (~10.20M FSL Levels 4–5) and seasonal IPC dynamics without subtracting population estimates. / 厘清“1,000 万极重度需求”分母的官方来源（FSL 4+5 级 1,020 万人）及季节性波动，严禁跨体系拿人口估算相减。

### SDN-IND-06 — 5.7M cumulative Q1 (Jan–Mar 2025) FSL reach & 12.7M cumulative Jan–Sep 2026 FSL reach (115% of 11.4M 2026 target)
- **中文指标名称**: 2025 年一季度（1–3 月）累计粮农触达 570 万；2026 年 1–9 月累计粮农触达 1,270 万（2026 目标 1,140 万，看板覆盖率达 115%）
- **Agency / 机构**: UN OCHA Sudan & Sudan Food Security and Livelihoods Cluster
- **Exact Title / 标题**: Sudan: Humanitarian Response Dashboard (March 2025); Sudan | Food Security Cluster (2026 HNRP Response Dashboard)
- **Direct URL / 直接网址**: https://www.unocha.org/publications/report/sudan/sudan-humanitarian-response-dashboard-march-2025
- **Additional Official URLs / 关联官方网址**: https://fscluster.org/sudan ; https://humanitarianaction.info/plan/1220/progress
- **Section or Cell / 章节或单元格**: `March 2025 Dashboard 'OVERVIEW' paragraph 1; fscluster.org/sudan top KPI banner (Jan–Sep 2026) & Power BI text layer (Up to Nov 2026: 13M / 115%, 8M Food + 6M Agriculture/LH)`
- **Publication Date / 发布日期**: `2025-04-23 (Q1 2025 Dashboard); late-2026 live page (fscluster.org/sudan)`
- **Observation Window / 观测起止日**: `2025-01-01 (Q1 report) / 2026-01-01 (2026 dashboard)` to `2025-03-31 (Q1 report) / 2026-09-30 & 2026-11-30 (2026 dashboard)`
- **Geographic Scope / 地理范围**: Sudan nationwide
- **Statistical Unit / 统计单位**: Cumulative year-to-date individuals reached
- **Numerator / 分子**: Jan–Mar 2025: '5.7 million people across Sudan who received food and livelihood assistance' (part of 8.6M inter-cluster reach). Jan–Sep 2026 banner: 12.7M People Reached against 11.4M People Targeted (Power BI text layer up to Nov 2026 shows ~13M / 115% Target Coverage, split as ~8M [55%] Food Assistance and ~6M [45%] Agriculture/Livelihoods). / 2025 年 1–3 月：570 万人获得食物与生计援助。2026 年 1–9 月横幅：累计触达 1,270 万人（对应 2026 年目标 1,140 万；截至 11 月看板层显示约 1,300 万 / 目标覆盖率 115%，其中食物援助约 800 万［55%］、农业生计约 600 万［45%］）。
- **Denominator / 分母**: 2025 HNRP target (20.9M overall / 16.5M FSL); 2026 HNRP FSL target (11.4M out of 28.9M FSL PiN). / 2025 年 HNRP 目标（总目标 2,090 万 / FSL 1,650 万）；2026 年 FSL 目标（1,140 万，对应 2,890 万 PIN）。
- **Assistance Type / 援助类型**: Combined food assistance (cash 5.8M, in-kind 1.9M, ready-to-eat 0.1M in 2026 dashboard) and agriculture/livelihoods (in-kind seeds 3.1M, veterinary 2.8M, cash seeds 0.3M, animal survival 0.1M). / 同样合并食物援助（2026 看板含现金 580 万、实物 190 万、即食口粮 10 万）与农业生计（实物种子 310 万、兽医 280 万、现金种子 30 万、牲畜保命 10 万）。
- **Includes Seeds & Agricultural Inputs / 是否含种子农资**: YES — Both 2025 and 2026 FSL Cluster reach dashboards combine food distributions with multi-million-person seed and veterinary campaigns. / 包含——2026 年看板直观揭示超 100% 累计覆盖率（115%）中有 45%（约 600 万人）来自种子分发与兽医等农业生计干预！
- **Deduplication Method / 去重方式**: Food: Max reached per organization per locality; Agriculture/LH: Sum reached per locality. Year-to-date cumulative curves grow as seasonal planting/vet campaigns occur and new localities are accessed. / 食物按“机构×地方”取单月峰值，农业生计按地方求和。随播种季农资投放与新进入地区累加，年内累计触达可超过经过资金压缩的目标分母（1,140 万），但仅占 2,890 万总需求（PiN）的 46%。
- **Continuity Verbatim Definition / 持续性原文定义**: fscluster.org/sudan (Up to Nov 2026): 'PiN Coverage 46% | Target Coverage 115% ... Reach Calculation Methodology: Food Assistance: Max number of people Reached per organization per locality. Agriculture and Livelihoods: Sum of people reached per locality.'
- **持续性释义 (ZH)**: 这一跨期连续证据彻底解开了“累计触达率 >100%”的机制：（1）分母是受资金约束压缩后的计划目标（仅为总需求 PiN 的一部分，如 2026 年目标覆盖率 115% 对应总需求覆盖率仅 46%）；（2）分子合并了数百万季节性种子/兽医受援者；（3）食物端按单月峰值封顶，不代表受援者跨月连续获援。
- **Allowed Use & Guardrail / 适用边界**: Explains mechanically why >100% cluster target coverage recurs in Sudan without implying continuous monthly rations or data falsification. / 从统计机制上完整解释为何苏丹粮农集群目标覆盖率会超过 100%（既非全员按月吃饱，亦非数据造假）。

## 2. Local Verified CC-BY 4.0 OCHA Workbooks (`sources.json`)

| File | Official Label | Last Modified | License | SHA-256 | Verified |
| --- | --- | --- | --- | --- | --- |
| `2025_0.xlsx` | GHO_2025_December_HDX.xlsx | `2026-01-08T10:50:45.366410` | Creative Commons Attribution International (CC BY) | `74e2c22760ad7031...` | `True` |
| `2025_12.xlsx` | GHO_2025_annual report data.xlsx | `2024-12-03T11:08:05.750888` | Creative Commons Attribution International (CC BY) | `4f721d39cbd66c78...` | `True` |
| `2025_6.xlsx` | Hyper_prioritized_GHO_2025_June_HDX.xlsx | `2025-07-15T08:25:59.921301` | Creative Commons Attribution International (CC BY) | `685a6d19b837f1f8...` | `True` |
| `2025_7.xlsx` | GHO_2025_May_June_HDX.xlsx | `2025-07-03T12:26:15.204120` | Creative Commons Attribution International (CC BY) | `e52b63ba202efba6...` | `True` |
| `2026_0.xlsx` | GHO_June_2026 | `2026-06-11T11:25:21.940489` | Creative Commons Attribution International (CC BY) | `f461afa9ab05ea98...` | `True` |
| `2026_1.xlsx` | GHO_December_2026 | `2025-12-04T15:57:29.041181` | Creative Commons Attribution International (CC BY) | `8df78e247aee5a95...` | `True` |
| `2027_0.xlsx` | GHO_December_2027 | `2026-12-13T08:44:10.280459` | Creative Commons Attribution International (CC BY) | `b407779fe6d045f8...` | `True` |

## 3. Complete Verified Source Catalog (22 Records)

### LOC-01 — Hyper_prioritized_GHO_2025_June_HDX.xlsx (2025_6.xlsx)
- **Scope**: Global / Sudan / Afghanistan (Official OCHA Data Workbook (Local CC BY 4.0))
- **Issuing Agency**: UN OCHA HQ
- **Publication Date**: `2025-07-15` | **Validity Period**: `2025-01-01 to 2025-12-31 (Mid-year June 2025 hyper-prioritized table)`
- **Public URL**: https://data.humdata.org/dataset/b34f5621-359b-4d64-8398-aed4b095f882/resource/949c1e44-8058-404e-a124-5954bc63c9bb/download/hyper_prioritized_gho_2025_june_hdx.xlsx
- **Locator**: `Sheet 'Hyper-prioritized by country' R2:R10 (AFG), R175:R188 (SDN); 'Refugee & migrant plans' R2, R7`
- **Redistribution Status**: CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip
- **Summary (EN)**: Provides 2025 full targets and June 2025 urgently prioritized subsets: Sudan HNRP 20,934,770 -> 18,000,000, Food Security 16,459,354 -> 14,200,000, Mulitpurpose Cash 1,803,235 -> 1,800,000; Afghanistan HNRP 16,790,412 -> 12,500,000, Food Security 14,199,016 -> 10,500,000 (no standalone MPC row).
- **摘要 (ZH)**: 记录 2025 全年目标与 2025 年 6 月紧急优先子集：苏丹 HNRP 为 20,934,770→18,000,000，粮食安全为 16,459,354→14,200,000，单列多用途现金为 1,803,235→1,800,000；阿富汗 HNRP 为 16,790,412→12,500,000，粮食安全为 14,199,016→10,500,000（无单列 MPC 行）。

### LOC-02 — GHO_December_2027 (2027_0.xlsx)
- **Scope**: Global / Sudan / Afghanistan (Official OCHA Data Workbook (Local CC BY 4.0))
- **Issuing Agency**: UN OCHA HQ
- **Publication Date**: `2026-12-13` | **Validity Period**: `2027-01-01 to 2027-12-31 (Preliminary GHO 2027 launch figures)`
- **Public URL**: https://docs.google.com/spreadsheets/d/e/2PACX-1vTM10zi1SaMz_4SLZutad9Na_pjYny3Gkeqbtel7YB5U18gddAM4KPz9qnK35osLwoiMkTSjKNOE09p/pub?output=xlsx
- **Locator**: `Sheet '2027 plans' R2 (AFG), R21 (SDN), R28 (SDN RRP); '2027 plans - sector or cluster ' R2:R13 (AFG), R122:R130 (SDN)`
- **Redistribution Status**: CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip
- **Summary (EN)**: Preliminary 2027 GHO table: Sudan HNRP PIN 34,252,469, targeted 23,274,744, prioritized 18,160,927; Food Security PIN 24,802,261, targeted 10,990,764, prioritized 10,194,368 ($734.67M); MPCA targeted 2,851,776 ($261.29M). Afghanistan HNRP PIN 16,263,922, targeted 10,128,052, prioritized 7,302,431; Food Security PIN 13,568,706, targeted 7,967,189, prioritized 5,765,412 ($672.96M); MPCA targeted 412,657 ($24.17M).
- **摘要 (ZH)**: 2027 初步汇总表：苏丹 HNRP 需求 34,252,469、目标 23,274,744、优先 18,160,927，粮食安全需求 24,802,261、目标 10,990,764、优先 10,194,368（7.35 亿美元），单列 MPCA 目标 2,851,776；阿富汗 HNRP 需求 16,263,922、目标 10,128,052、优先 7,302,431，粮食安全需求 13,568,706、目标 7,967,189、优先 5,765,412（6.73 亿美元），单列 MPCA 目标 412,657。

### LOC-03 — GHO_2025_December_HDX.xlsx (2025_0.xlsx)
- **Scope**: Global / Sudan / Afghanistan (Official OCHA Data Workbook (Local CC BY 4.0))
- **Issuing Agency**: UN OCHA HQ
- **Publication Date**: `2026-01-08` | **Validity Period**: `2025-01-01 to 2025-12-31`
- **Public URL**: https://data.humdata.org/dataset/b34f5621-359b-4d64-8398-aed4b095f882/resource/673a4202-c0cf-4dc2-b782-befd1ecb51a7/download/gho_2025_december_hdx.xlsx
- **Locator**: `Sheet '2025 December data' R2 (AFG), R21 (SDN), R38 (SDN RRP) + XML cell comments E2, E21, C38`
- **Redistribution Status**: CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip
- **Summary (EN)**: Reports plan-level Estimated Reach from start of plan to 31/12/2025: Sudan 20,900,000 (99.8% of 20,934,770; funding $1,512.55M); Afghanistan 18,100,000 (107.8% of 16,790,412; funding $920.58M). Cell C38 comment notes Sudan RRP (2,437,813) includes Ethiopia, Egypt, Libya, Uganda and excludes CAR, Chad, South Sudan to avoid double counting with country HRPs.
- **摘要 (ZH)**: 记录截至 2025-12-31 的全计划估计触达（苏丹 2,090 万，占目标 99.8%；阿富汗 1,810 万，占目标 107.8%），C38 单元格批注说明苏丹 RRP（2,437,813）仅含埃塞、埃及、利比亚、乌干达，剔除中非、乍得与南苏丹以免与驻在国 HRP 重复计算。

### LOC-04 — GHO_2025_May_June_HDX.xlsx (2025_7.xlsx)
- **Scope**: Global / Sudan / Afghanistan (Official OCHA Data Workbook (Local CC BY 4.0))
- **Issuing Agency**: UN OCHA HQ
- **Publication Date**: `2025-07-03` | **Validity Period**: `2025-01-01 to 2025-12-31`
- **Public URL**: https://data.humdata.org/dataset/b34f5621-359b-4d64-8398-aed4b095f882/resource/64375437-bfd5-46b3-bc75-a4c706c62d73/download/gho_2025_may_june_hdx.xlsx
- **Locator**: `Sheets '2025 May data', '2025 June data', '2025 June Hyper-prioritized' R2 (AFG), R21 (SDN)`
- **Redistribution Status**: CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip
- **Summary (EN)**: Monthly May/June 2025 GHO tables showing rounded urgent requirement totals ($1.62B AFG, $3.01B SDN) alongside exact 2025 PIN (22,887,726 AFG; 30,440,770 SDN) and urgent plan targets (12.5M AFG; 18.0M SDN).
- **摘要 (ZH)**: 2025 年 5–6 月月度汇总表，提供全国 PIN（阿富汗 22,887,726；苏丹 30,440,770）、紧急优先总目标（1,250 万；1,800 万）及取整版紧急资金需求（16.2 亿美元；30.1 亿美元）。

### LOC-05 — GHO_2025_annual report data.xlsx (2025_12.xlsx)
- **Scope**: Global / Sudan / Afghanistan (Official OCHA Data Workbook (Local CC BY 4.0))
- **Issuing Agency**: UN OCHA HQ
- **Publication Date**: `2024-12-03` | **Validity Period**: `2025-01-01 to 2025-12-31`
- **Public URL**: https://data.humdata.org/dataset/b34f5621-359b-4d64-8398-aed4b095f882/resource/e291add5-76d0-48ed-b12c-313a6809bff4/download/gho_2025_data_hdx.xlsx
- **Locator**: `Sheet '2025 overview' R2 (AFG), R21 (SDN); 'By plan - historical data'`
- **Redistribution Status**: CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip
- **Summary (EN)**: Initial December 2024 rounded GHO 2025 launch figures (Sudan PIN 30.4M, targeted 20.9M, $4.16B; Afghanistan PIN 22.9M, targeted 16.8M, $2.42B) and 2018–2024 series.
- **摘要 (ZH)**: 2024 年 12 月发布的 GHO 2025 首发取整版全国概览及 2018–2024 历史序列。

### LOC-06 — GHO_December_2026 / gho_2026_annual_report_data.xlsx (2026_1.xlsx)
- **Scope**: Global / Sudan / Afghanistan (Official OCHA Data Workbook (Local CC BY 4.0))
- **Issuing Agency**: UN OCHA HQ
- **Publication Date**: `2025-12-04` | **Validity Period**: `2026-01-01 to 2026-12-31`
- **Public URL**: https://data.humdata.org/dataset/5beb619b-7934-419d-8a7b-3e6458590e8e/resource/866b5875-a5bd-4001-a12b-ef3edc2ceb5d/download/gho_2026_annual_report_data.xlsx
- **Locator**: `Sheet '2026 plans' R2 (AFG), R17 (SDN); '2025 plans' R2 (AFG), R20 (SDN), R43 (SDN RRP)`
- **Redistribution Status**: CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip
- **Summary (EN)**: GHO 2026 launch figures (Sudan PIN 33.7M, targeted 20,419,163, prioritized 13,965,846; Afghanistan PIN 22.0M, targeted 17.6M, prioritized 3.9M). In '2025 plans'!R43, places 4-country non-HRP-overlap Sudan RRP target (2,437,813) beside 7-country reprioritized Sudan RRP figure (4,147,262).
- **摘要 (ZH)**: GHO 2026 首发全国表；其 '2025 plans' 第 43 行在同一行并置了苏丹 RRP 的 4 国剔除重叠版目标（2,437,813）与 7 国完整版优先人数（4,147,262）。

### LOC-07 — GHO_June_2026 / plan_table_humanitarian_action_2026 (2026_0.xlsx)
- **Scope**: Global / Sudan / Afghanistan (Official OCHA Data Workbook (Local CC BY 4.0))
- **Issuing Agency**: UN OCHA Humanitarian Action
- **Publication Date**: `2026-06-11` | **Validity Period**: `2026-01-01 to 2026-12-31`
- **Public URL**: https://data.humdata.org/dataset/5beb619b-7934-419d-8a7b-3e6458590e8e/resource/0e00f31f-f7cf-4664-a91e-c4d368b5a9fa/download/plan_table_humanitarian_action_2026_cdd056d1-698b-4ce6-817a-c651b21cb155_as_on_2026-06-11.xlsx
- **Locator**: `Sheet 'Export data' R4 (Plan 1502 Afghanistan), R19 (Plan 1514 Sudan)`
- **Redistribution Status**: CC BY 4.0 — Redistributed in ScopeCheck-evidence.zip
- **Summary (EN)**: Confirmed mid-2026 national plan figures: Sudan (Plan 1514) PIN 33,699,770, targeted 20,419,163 ($2.866B); Afghanistan (Plan 1502) PIN 21,889,283, targeted 17,479,657 ($1.714B).
- **摘要 (ZH)**: 2026 年 6 月确认版全国计划汇总表（苏丹 Plan 1514 目标 20,419,163；阿富汗 Plan 1502 目标 17,479,657）。

### EXT-GLB-01 — Glossary | Humanitarian Action (2016 IASC Humanitarian Population Figures Definitions)
- **Scope**: Global (Official OCHA / IASC Definitions Glossary)
- **Issuing Agency**: UN OCHA (Humanitarian Action)
- **Publication Date**: `Live official glossary (accessed 2026-12-22)` | **Validity Period**: `Standing IASC / OCHA HPC methodology`
- **Public URL**: https://humanitarianaction.info/glossary
- **Locator**: `Entries 'People in Need (PiN)', 'People Targeted', 'People Reached', 'IPC AFI', 'JIAF'`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + locator + paraphrase)
- **Summary (EN)**: Defines 'People Reached' as 'those who have received some form of assistance. Without any additional information, this figure says little about how long and how well this assistance covers the needs of the affected population.' Also defines 'People Targeted' as a subset of PiN shaped by resource constraints, non-plan actors, and access.
- **摘要 (ZH)**: 官方定义“触达人数（People Reached）”仅表示“收到过某种形式援助的人，在无额外信息时几乎不能说明援助持续了多久或满足需求的程度”；同时阐明“目标人数”因资源、其他行动方与准入限制通常小于“需求人数（PiN）”。

### EXT-GLB-02 — A hyper-prioritized GHO 2025: the cruel math of aid cuts (10 Jun 2025) & Under fire and under pressure (8 Dec 2025)
- **Scope**: Global / Sudan (Official OCHA GHO 2026 Global Report Chapter)
- **Issuing Agency**: UN OCHA (Humanitarian Action)
- **Publication Date**: `2025-06-10 & 2025-12-08` | **Validity Period**: `2025-01 to 2025-12 (Ref. 4 covers Jan–Nov 2025)`
- **Public URL**: https://humanitarianaction.info/document/global-humanitarian-overview-2026/article/under-fire-and-under-pressure-what-happens-when-humanitarian-action-hindered
- **Locator**: `Section 'Cuts in food assistance and emergency agriculture are jeopardizing lives' & Reference 4; plus June 2025 methodology page`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + section + paraphrase)
- **Summary (EN)**: Documents the June 2025 hyper-prioritization criteria (JIAF Severity 4 & 5 starting point + life-saving activities) and reports for Jan–Nov 2025 (Ref. 4, data from country operations/clusters/UN agencies): 'Across Sudan—one of the worst food crises with confirmed famine in El Fasher and Kadugli—only 3.5 million out of 10 million severely and extremely food insecure people are receiving regular monthly food assistance.'
- **摘要 (ZH)**: 记录 2025 年 6 月全球重排准则（以跨部门严重度 4、5 级为起点聚焦救生），并在 GHO 2026 全球综述（注释 4 注明涵盖 2025 年 1–11 月国别集群上报数据）中记载苏丹 1,000 万严重和极端粮食不安全人口中仅 350 万人正在获得经常性月度食物援助。

### EXT-SDN-01 — Sudan | Food Security Cluster (HNRP 2026 Dashboard & Methodology) & Advocacy Note on Emergency Agricultural Support in Sudan (2026–2028)
- **Scope**: Sudan (Official Food Security Cluster Portal & Advocacy Note)
- **Issuing Agency**: Global / Sudan Food Security and Livelihoods Cluster (WFP & FAO co-led)
- **Publication Date**: `2026-05-05 (Advocacy Note) & 2026-09 / 2026-11 dashboard update` | **Validity Period**: `2025–2026 HNRP monitoring cycles`
- **Public URL**: https://fscluster.org/sudan
- **Locator**: `Top KPI header (Jan–Sep 2026), bullets 'Food Security is Deteriorating in Sudan', Power BI text layer 'Reach Calculation Methodology', and /sudan/document/advocacy-note-emergency-agricultural`
- **Redistribution Status**: Public UN Cluster record — External citation (URL + section + paraphrase)
- **Summary (EN)**: Verifies three essential facts: (1) Verbatim cluster Reach Calculation Methodology: 'Food Assistance: Max number of people Reached per organization per locality. Agriculture and Livelihoods: Sum of people reached per locality'; (2) 2026 FSL HNRP totals: 28,872,672 (28.9M) PiN, 11.4M People Targeted, $644.9M requested, and 10,199,290 (10.2M, 21.8%) in Severe & Extreme Levels 4 and 5; (3) Up to Sep/Nov 2026 cumulative FSL reach again exceeded 100% of target (12.7M–13M = 115% Target Coverage, but 46% PiN Coverage) by combining ~8M (55%) Food Assistance with ~6M (45%) seeds and veterinary support.
- **摘要 (ZH)**: 直接证实三项核心事实：（1）苏丹粮农集群官方触达去重公式原文为“食物援助取每个机构在每个地方的最大值；农业与生计取各地方之和”；（2）2026 年苏丹 FSL 总需求 28,872,672 人（2,890 万）、目标 1,140 万、资金需求 6.449 亿美元，其中严重和极端（4 级与 5 级）为 10,199,290 人（1,020 万）；（3）2026 年截至 9/11 月累计触达同样达目标的 115%（1,270 万–1,300 万，仅占总需求 PiN 的 46%），其中 45%（约 600 万）为种子与兽医服务。

### EXT-SDN-02 — Sudan Annual Country Report 2025 (Operation ID: SD02) & Sudan's war three years on (14 Apr 2026)
- **Scope**: Sudan (Official WFP Annual Country Report & Operational Story)
- **Issuing Agency**: World Food Programme (WFP)
- **Publication Date**: `2026 (ACR 2025) & 2026-04-14 (Operational report)` | **Validity Period**: `2025-01-01 to 2025-12-31 (ACR 2025) & April 2026 monthly rate`
- **Public URL**: https://www.wfp.org/operations/annual-country-report?operation_id=SD02&year=2025
- **Locator**: `ACR 2025 'Overview' paragraphs 3–4 & 'Data Notes'; plus wfp.org/stories/sudans-war-three-years... (14 Apr 2026)`
- **Redistribution Status**: WFP public report — External citation (URL + section + paraphrase)
- **Summary (EN)**: Shows that within calendar year 2025 WFP assisted 12,064,333 (12.1M) unique beneficiaries across all activities—including 9.9M with life-saving emergency food assistance under Strategic Outcome 1—while WFP's average monthly reach in 2025 was 4 million people every month (doubled from 2M/month in 2024; in April 2026 WFP reported reaching 3.5M people monthly with food, cash, and nutrition).
- **摘要 (ZH)**: 证实 2025 全年世粮署（WFP）在苏丹跨活动去重后共援助 12,064,333 人（1,210 万，其中 SO1 救生应急食物援助 990 万人），而同年 WFP“月均触达”为每月 400 万人（2026 年 4 月报道每月触达 350 万人），直观区分了年度去重累计人数与月度持续覆盖人数。

### EXT-SDN-03 — Sudan: Acute Food Insecurity Situation for September 2025 and Projections for Oct 2025–Jan 2026 and Feb–May 2026
- **Scope**: Sudan (Official IPC Acute Food Insecurity Analysis)
- **Issuing Agency**: Integrated Food Security Phase Classification (IPC)
- **Publication Date**: `2025-11-03` | **Validity Period**: `2025-09-01 to 2026-05-31`
- **Public URL**: https://www.ipcinfo.org/ipc-country-analysis/details-map/en/c/1159787/
- **Locator**: `Analysis Totals table & Key Results narrative`
- **Redistribution Status**: IPC public report — External citation (URL + table + paraphrase)
- **Summary (EN)**: At the September 2025 lean-season peak (47.49M analysed), 21,241,056 people (45%) faced IPC Phase 3+, including 6,342,656 in Phase 4 and 375,389 in Phase 5 (Famine confirmed in El Fasher and Kadugli); post-harvest Oct 2025–Jan 2026 projected 19,206,275 in Phase 3+, and Feb–May 2026 projected 19,099,100 (noting apparent reduction reflects unclassifiable conflict areas such as Dilling).
- **摘要 (ZH)**: 2025 年 9 月青黄不接峰值全苏丹 IPC 3+ 达 21,241,056 人（含 4 级 6,342,656 人、5 级灾难 375,389 人，法希尔与卡杜格利确认为饥荒）；2025 年 10 月–2026 年 1 月收获后预计为 1,921 万人，2026 年 2–5 月预计 1,910 万人（明文指出人数表面下降主因是部分重灾围困区缺数据无法评级）。

### EXT-SDN-04 — Sudan HNRP 2025: Re-prioritized HNRP; 2.2 Boundary-Setting; 2.9 MPCA & CVA; 2.10 Monitoring; 3.3 FSL; Logframe & Population
- **Scope**: Sudan (Official OCHA 2025 HNRP Chapters & Population/Logframe Pages)
- **Issuing Agency**: UN OCHA Sudan / FSL Cluster / CWG (Plan 1220)
- **Publication Date**: `2024-12-31 & 2025-04-15 (Population updated 2026-12-12; Q1 Dashboard 2025-04-23)` | **Validity Period**: `2025-01-01 to 2025-12-31`
- **Public URL**: https://humanitarianaction.info/plan/1220/document/sudan-humanitarian-needs-and-response-plan-2025/article/33-food-security-and-livelihoods-fsl
- **Locator**: `Plan 1220 articles /re-prioritized...-hnrp-3, /22-response-boundary-setting..., /29-multipurpose-cash..., /210-monitoring, /33-food-security..., /ge/7779/logframe, /population, and UNOCHA March 2025 Dashboard`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + section + paraphrase)
- **Summary (EN)**: Documents that Sudan's 2025 FSL target (16.5M across 18 states) bundled ~8.4M emergency food recipients with ~15.1M emergency agricultural livelihood recipients; initial prioritization covered 54 localities + IDPs outside; standalone MPCA (1.8M) targeted Severity 4 & 5 localities where FSL would not cover; monthly monitoring used partner 5Ws on ActivityInfo (Q1 Jan–Mar 2025 reached 5.7M food & livelihood; full-year table reports 17.6M / 107% FSL reach and 1.0M / 56% MPCA reach, while Plan 1220 Population displays 20.9M overall reach in top KPI vs 17.1M in its bottom Evolution table).
- **摘要 (ZH)**: 完整记录 2025 年苏丹 FSL 1,650 万目标由约 840 万应急食物与约 1,510 万应急农业生计组成；年初优先 54 个地方及区外 IDP；单列 MPCA（180 万）按防重叠指引投向 FSL 未覆盖的 4–5 级地区；响应监测依托月度 ActivityInfo 5W（1–3 月累计粮农触达 570 万，全年表报告 FSL 触达 1,760 万/107%、MPCA 触达 100 万/56%，同页顶部总触达 2,090 万与底部演进表 1,710 万存在统计口径差异）。

### EXT-SDN-05 — Sudan HNRP 2026: GHO Sudan (sudan-4); 2.2 Implementing Humanitarian Reset; 2.3 Cost; 2.4 CVA & MPCA; 2.5 Response Monitoring
- **Scope**: Sudan (Official OCHA 2026 HNRP Boundary Reset & CVA/Monitoring Chapters)
- **Issuing Agency**: UN OCHA Sudan / HCT / CWG (Plan 1514)
- **Publication Date**: `2025-12-08 & 2026-02-26` | **Validity Period**: `2026-01-01 to 2026-12-31`
- **Public URL**: https://humanitarianaction.info/plan/1514/article/sudan-4
- **Locator**: `Plan 1514: /article/sudan-4, /22-implementing-humanitarian-reset-sudan, /23-cost-response, /24-cash-voucher-assistance..., /25-response-monitoring`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + section + paraphrase)
- **Summary (EN)**: Documents the Sep 2025 focus on 17 localities and the strict 2026 HNRP boundary limiting inclusion to inter-sectoral Severity 4 & 5 localities plus high-sectoral-severity pockets in Severity 3 (explicitly stating in text that this left 'at least 14.2 million people' / 'more than 13 million people in need' outside the 2026 plan scope) and shifting early recovery, service rehabilitation, and livelihood support to development frameworks (Interim Cooperation Framework). Also states 'Only 3.5 million people severely and extreme food insecure, out of 10 million, are receiving regular monthly food assistance across Sudan.'
- **摘要 (ZH)**: 记录 2025 年 9 月聚焦 17 个地方及 2026 年 HNRP 严格划界（仅纳入严重度 4、5 级地方及 3 级高部门严重度点位，并在正文明文写明有“至少 1,420 万”/“逾 1,300 万需求人口”处于 2026 计划范围外），同时明文将早期恢复、服务修复与生计支持转入发展框架；并记载 1,000 万严重和极端粮食不安全人口中仅 350 万人正在获得经常性月度食物援助。

### EXT-SDN-06 — Sudan Humanitarian Needs and Response Plan 2027 (Plan 1716) & GHO 2027: Sudan
- **Scope**: Sudan (Official OCHA 2027 Plan Page & GHO 2027 Sudan Chapter)
- **Issuing Agency**: UN OCHA (Humanitarian Action)
- **Publication Date**: `2026-12-07 & 2026-12-20` | **Validity Period**: `2027-01-01 to 2027-12-31`
- **Public URL**: https://humanitarianaction.info/plan/1716/article/gho-2027-sudan
- **Locator**: `https://humanitarianaction.info/plan/1716 header & Evolution table (20-Dec-2026); /article/gho-2027-sudan full text`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + section + paraphrase)
- **Summary (EN)**: Plan 1716 header displays status 'Unpublished' alongside national totals (PIN 34.3M [8.6M IDPs, 22.7M non-displaced, 3.2M returnees], targeted 23.3M, prioritized 18.2M in Severity 4 & 5 areas vs 14.1M in 2026, requirements $3.30B). Notes recovery, durable solutions, and livelihoods for untargeted returnees and non-displaced communities require complementary development support, and reports 2026 reach of 14.7M (>=1 form of aid, 72%), 2.4M multi-sectoral aid (12% as of Oct 2026), and 959,000 MPCA.
- **摘要 (ZH)**: Plan 1716 页面顶部标注状态为“Unpublished”，给出 2027 全国初步指标（需求 3,430 万、目标 2,330 万、严重度 4–5 级优先 1,820 万［高于上年的 1,410 万］、资金需求 33 亿美元），指出未纳入目标的归国者与非流离失所社区需发展援助支持生计与恢复，并报告 2026 年至少获一种援助 1,470 万（72%）、截至 10 月获多部门援助 240 万（12%）。

### EXT-AFG-01 — Afghanistan Humanitarian Needs and Response Plan 2027 (Plan 1703) & GHO 2027: Afghanistan
- **Scope**: Afghanistan (Official OCHA 2027 Plan Page & GHO 2027 Afghanistan Chapter)
- **Issuing Agency**: UN OCHA (Humanitarian Action)
- **Publication Date**: `2026-12-07 & 2026-12-17` | **Validity Period**: `2027-01-01 to 2027-12-31 (Preliminary figures as of 25/30 Nov 2026)`
- **Public URL**: https://humanitarianaction.info/plan/1703/article/gho-2027-afghanistan
- **Locator**: `https://humanitarianaction.info/plan/1703 header (17-Dec-2026); /article/gho-2027-afghanistan text, cluster table & footnotes`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + section + paraphrase)
- **Summary (EN)**: Plan 1703 header reads 'Unpublished' and footnotes state '2027 figures are preliminary and subject to change' (as of 25/30 Nov 2026) and 'People figures should not be added up across clusters'. Reports projected acute food insecurity of 19.2M (IPC Phase 3+) alongside a 26% lower HNRP PIN (16.3M vs 21.9M in 2026; Food Security PIN 13.6M, targeted 8.0M, prioritized 5.8M), explaining this reflects both changes in needs and a 'narrower, shock-based humanitarian scope' focusing on SO1 and SO2 while limiting SO3 (essential services & resilience) for gradual transition to UNSFA development frameworks. Also reports that in Jan–Sep 2026 food assistance reached 5.1M people and two rounds in June–Oct 2026 for 1.6M people were suspended.
- **摘要 (ZH)**: Plan 1703 顶部标注“Unpublished”，表注声明 2027 数据为截至 2026 年 11 月底的初步数且跨集群人数不可相加。报告一方面指出预计 IPC 3+ 急性粮食不安全达 1,920 万，另一方面说明 2027 年 HNRP 总需求较 2026 年降 26% 至 1,630 万（粮食安全 PIN 1,360 万、目标 800 万），反映需求变化及聚焦 SO1/SO2、限制 SO3（基本服务与韧性建设）并向 UNSFA 发展框架过渡的更窄冲击导向范围；同时记录 2026 年截至 9 月底口粮触达 510 万、6–10 月有 160 万人两轮食物援助因缺资暂停。

### EXT-AFG-02 — Afghanistan: Humanitarian Needs and Response Plan 2027 Summary
- **Scope**: Afghanistan (Official UNOCHA 2027 Summary Report)
- **Issuing Agency**: UN OCHA Afghanistan
- **Publication Date**: `2026-12-14` | **Validity Period**: `2027-01-01 to 2027-12-31`
- **Public URL**: https://www.unocha.org/publications/report/afghanistan/afghanistan-humanitarian-needs-and-response-plan-2027-summary
- **Locator**: `Paragraphs 1–5`
- **Redistribution Status**: UN OCHA public report — External citation (URL + paragraph + paraphrase)
- **Summary (EN)**: States verbatim: 'Although the overall number of people in need decreased compared to the previous year, this does not reflect an improvement in humanitarian conditions. Rather, it reflects a more focused identification of those in need of humanitarian assistance, while millions continue to face chronic hardship and unmet basic needs.' Notes 19.2M projected acute food insecurity (including 5M emergency hunger), 7.5M facing most severe needs (compared with 7.3M in the 7 Dec GHO article), and 10.1M targeted (7.3M prioritized).
- **摘要 (ZH)**: 明文指出：“尽管需求总人数较上年减少，但这并不反映人道状况改善，而是反映对人道援助对象的更聚焦界定，数以百万计民众仍面临慢性困境与未获满足的基本需求。”同时列出预计 1,920 万人面临急性粮食不安全（含 500 万紧急饥饿），以及 750 万人面临最严重需求（与 12 月 7 日文章的 730 万存在不同发布版次差异）。

### EXT-AFG-03 — Afghanistan: At a glance | Urgently Prioritized HNRP (23 Apr 2025) & Re-prioritized HNRP | Plan 1263
- **Scope**: Afghanistan (Official UNOCHA & Humanitarian Action 2025 Reprioritization Records)
- **Issuing Agency**: UN OCHA Afghanistan (UNOCHA & Humanitarian Action Plan 1263)
- **Publication Date**: `2025-04-23` | **Validity Period**: `2025-04 to 2025-12-31`
- **Public URL**: https://www.unocha.org/publications/report/afghanistan/afghanistan-glance-urgently-prioritized-hnrp
- **Locator**: `UNOCHA Overview paragraph & Plan 1263 /re-prioritized-humanitarian-needs-and-response-plan-hnrp-4`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + section + paraphrase)
- **Summary (EN)**: Verifies directly from full official text that Afghanistan's mid-2025 urgent prioritization designated 145 out of 401 districts as priority areas, reduced targets/costs for 78 of 96 budgeted activities (81%), and represented an urgent subset focused on JIAF Severity 4 & 5 that did not override the full 2025 HNRP.
- **摘要 (ZH)**: 直接由官方全文核实：阿富汗 2025 年紧急重排在 401 个县中指定 145 个优先县，调减了 96 项带预算活动中的 78 项（81%），且声明重排数字仅为优先执行的紧急子集，不废止完整 2025 HNRP。

### EXT-AFG-04 — Food Security and Agriculture (FSAC) | Afghanistan HNRP 2025 (ge/7885) & Population | Plan 1263
- **Scope**: Afghanistan (Official OCHA 2025 Cluster & Population Pages)
- **Issuing Agency**: UN OCHA / FSAC Afghanistan (Plan 1263)
- **Publication Date**: `2025-01-08 (updated 2026-11-30 & 2026-12-06)` | **Validity Period**: `2025-01-01 to 2025-12-31`
- **Public URL**: https://humanitarianaction.info/plan/1263/ge/7885
- **Locator**: `ge/7885 KPI header & CO1–CO5; /plan/1263/population KPI definitions & tables`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + table + paraphrase)
- **Summary (EN)**: Shows completed full-year 2025 FSAC PIN 14.8M, full target 14.2M (covering shock-affected IDPs, returnees, refugees, natural-disaster victims, IPC 3 & 4 food responses, and CO5 emergency agriculture), and actual full-year unique reach of 10.5M (73.9% of full target) on $208.1M funding (19.1% of $1.09B). Defines 'Core reached' (unique people reached through high-impact sectoral core activities: 4.0M plan-wide) vs 'Overall reached' (unique people reached by >=1 activity: 17.1M plan-wide).
- **摘要 (ZH)**: 显示 2025 全年阿富汗 FSAC 需求 1,480 万、全年目标 1,420 万（涵盖食物响应与 CO5 应急农业支持），在资金仅到位 19.1%（2.081 亿 / 10.9 亿美元）下全年去重触达 1,050 万人（73.9%）；并在同页明确定义了“核心触达 Core reached”（400 万）与“总触达 Overall reached”（1,710 万）两套不同口径。

### EXT-AFG-05 — Afghanistan HNRP 2026: People targeted & prioritized; Food Security and Agriculture; CVA Overview
- **Scope**: Afghanistan (Official OCHA 2026 HNRP Chapters)
- **Issuing Agency**: UN OCHA / FSAC / CWG Afghanistan (Plan 1502)
- **Publication Date**: `2026-01-28 & 2026-01-29` | **Validity Period**: `2026-01-01 to 2026-12-31`
- **Public URL**: https://humanitarianaction.info/plan/1502/document/humanitarian-needs-and-response-plan-afghanistan-2026/article/food-security-and-agriculture
- **Locator**: `Plan 1502 articles /food-security-and-agriculture, /people-targeted-people-prioritized, /cash-and-voucher-assistance-overview`
- **Redistribution Status**: CC BY 4.0 — External citation (URL + section + paraphrase)
- **Summary (EN)**: Verifies 2026 FSAC projection of 17.4M in IPC Phase 3+ (Nov 2025–Mar 2026 lean season, incl. 4.7M IPC 4), targeting 11.9M for food assistance (6.2M winter lean season for 6 months + 3.1M summer hotspot for 3 months at 50% rations + 1–2 month 100% rations for returnees/shocks) and 6.7M for emergency agriculture ($651M ask) across 86 Severity-4 districts, ~300 Severity-3 districts, and Severity-2 shock pockets. Confirms ~50% of FSAC response is in-sector CVA (FSAC = 66% / $262M of Afghanistan's ~$400M planned CVA), while standalone MPC (688,300 people, $15M) is <4% and permits limited intentional overlaps in severe emergencies.
- **摘要 (ZH)**: 核实 2026 年阿富汗冬春青黄不接期 IPC 3+ 预计 1,740 万（含 4 级 470 万），FSAC 设定 1,190 万口粮目标（冬季 6 个月 620 万 + 夏季热点 3 个月 310 万，均 50% 口粮，另加归国者/突发灾害 1–2 个月口粮）及 670 万应急农业目标（资金需求 6.51 亿美元），地理框架为 86 个 4 级县、约 300 个 3 级县及 2 级县受灾点；证实 FSAC 部门内现金占全阿富汗计划 CVA 的 66%（2.62 亿美元），单列 MPC 不足 4% 且重灾情境允许有限叠加。
