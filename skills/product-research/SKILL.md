---
name: product-research
description: 画像感知选品技能。按卖家画像和平台策略执行 Amazon、SHEIN、TikTok、DTC/SEO、Reddit 验证、1688 供应链反推等选品分析，输出过滤、打分、归因和压力测试报告。
---

# product-research

## 触发

- 用户要求选品、分析类目、评估产品、做压力测试。
- 用户指定平台、站点、关键词、ASIN、类目、产品链接或供应商产品。
- 用户给出强制策略，希望先忠实执行再压力测试。

## 运行前强制读取

1. `sellers/{seller_id}/profile.yaml`
2. `sellers/{seller_id}/sop.md`
3. `sellers/{seller_id}/decisions/` 最近 10 条
4. `references/knowledge-policy.md`
5. `references/checklists/product-selection.md`
6. `references/checklists/scoring-rubric.md`
7. `references/data-sources/platform-data-map.md`
8. 与任务匹配的 `references/platforms/*.md`

如果画像不存在，停止选品并转 `intake-interview`。

## 平台适配器

先判断任务属于哪类平台策略；不确定时优先从用户给定平台、站点、链接、关键词、产品来源推断，仍不确定则询问。

| 任务类型 | 读取策略文件 | 核心判断 |
|---|---|---|
| Amazon | `references/platforms/amazon.md` | 搜索需求、关键词/CPC、评论门槛、竞品、差异化、毛利 |
| SHEIN 全托管 | `references/platforms/shein.md` | 机会商品、稀缺爆款、同款供给、资质、轻小件、供货利润 |
| TikTok / 推荐电商 | `references/platforms/tiktok.md` | 素材可拍性、情绪价值、价格带、物流时效、年轻人群 |
| Shopify / DTC / SEO | `references/platforms/dtc-seo.md` | 搜索量、KD、趋势、内容能力、LTV、复购/搭卖 |
| Reddit / 社区验证 | `references/platforms/reddit.md` | 用户痛点、反对意见、竞品提及、需求假设 |
| 1688 / 供应链反推 | `references/platforms/1688-supply-chain.md` | 采购价、MOQ、交期、产业带、定制、跨境经验 |

## 模式 A：画像感知选品

流程固定为：

1. **数据收集**：按平台适配器列出必需数据和缺口；只使用只读 MCP、公开页面、用户材料或 references。
2. **过滤**：用 `constraints` 和 SOP 一票否决违规候选。
3. **打分**：按 `references/checklists/scoring-rubric.md` 的 0-5 分制和权重表评分；可用 `profile.preferences.scoring_weights` 覆盖默认权重，但必须解释。
4. **归因**：每个推荐必须包含"为什么适合你 / 为什么不适合你"，并引用画像字段。
5. **风险**：标注事实依据、经验依据和需人工核实项。

## 模式 B：强制策略压力测试

当用户指定类目、站点或自选品时：

1. 忠实执行用户策略，先给 Top N 或候选分析，不提前否定。
2. 压力测试补齐成本项：采购、平台费、头程/尾程、广告、退货、合规、认证、税费。
3. 成本项必须优先读取 `references/freight.md` 和 `references/platform-fees.md`；事实数字只能来自 `references/` 或公式，缺失写"需人工核实"。
4. 用用户画像红线审判结果，如毛利红线、资金上限、禁做项。
5. 报告末尾附"若将上述成本纳入初筛，排序变为..."。

## 报告模板

报告写入 `reports/{seller_id}/YYYY-MM-DD_主题.md`，包含：

- 任务背景和平台适配器
- 数据来源和缺口
- 候选清单表：品名/类目/平台/核心数据/分项分/总分
- 为什么适合你
- 为什么不适合你
- 主要风险
- 被过滤掉的品与原因
- 需人工核实项
- 下一步建议

## 边界

- 禁止在无画像状态下推荐。
- 禁止调用平台写操作。
- 生财、Reddit、用户经验只能作为经验依据，不得作为事实数字。
- 未确认的 `learned.confirmed: false` 不参与打分。
- 评分必须可复现：报告中写明分值、权重、缺失数据和需人工核实项。
- 运费、合规、认证、税费等事实性数字只能来自 `references/` 或公式计算。
