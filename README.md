# 跨境电商选品 Agent Skills

这个仓库用于给 Claude 网页版审阅 4 个跨境电商选品 Agent skill。

## 文件说明

- `intake-interview.md`：新卖家访谈建档，用来收集平台偏好、供应链、内容能力、禁做边界，并从已有在售产品反推画像。
- `product-research.md`：画像感知选品，用来按 Amazon、SHEIN、TikTok、DTC/SEO、Reddit、1688 等来源执行筛选、打分、归因和压力测试。
- `recommendation-review.md`：推荐反馈记录，用来把用户对候选品的接受、拒绝、观察反馈结构化记录。
- `profile-update.md`：画像自更新，用来从决策日志中聚合候选 learned 规则，等待用户确认后再参与推荐。

## 给 Claude 的审阅重点

请重点检查：

1. 这 4 个 skill 是否能组成完整闭环：建档、选品、反馈、画像更新。
2. `product-research` 是否足够支持多平台策略差异。
3. `intake-interview` 是否问到了个性化选品所需的关键用户背景。
4. `recommendation-review` 和 `profile-update` 是否能把用户反馈转成可迭代记忆。
5. 当前版本还缺哪些 reference、script、schema 或自动化执行入口。

## 当前状态

这是第一版可审阅 skill 包。当前文件主要是行为约束和流程说明，还不是完整可执行系统；后续需要补充结构化 schema、数据源适配、脚本执行入口和样例卖家数据。
