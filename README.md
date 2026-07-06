# 跨境电商选品 Agent Skills

这个仓库用于给 Claude 网页版审阅跨境电商选品 Agent 的 4 个核心 skill。

## 推荐审阅入口

优先看完整 Skill 包结构：

- `skills/intake-interview/SKILL.md`
- `skills/product-research/SKILL.md`
- `skills/recommendation-review/SKILL.md`
- `skills/profile-update/SKILL.md`

这 4 个目录是正式 Skill 结构。根目录下的 4 个同名 Markdown 文件只是为了 Claude 网页版快速阅读和对比，不是最终安装格式。

## 文件说明

- `intake-interview.md`：新卖家访谈建档，用来收集平台偏好、供应链、内容能力、禁做边界，并从已有在售产品反推画像。
- `product-research.md`：画像感知选品，用来按 Amazon、SHEIN、TikTok、DTC/SEO、Reddit、1688 等来源执行筛选、打分、归因和压力测试。
- `recommendation-review.md`：推荐反馈记录，用来把用户对候选品的接受、拒绝、观察反馈结构化记录。
- `profile-update.md`：画像自更新，用来从决策日志中聚合候选 learned 规则，等待用户确认后再参与推荐。

## 配套资料

- `references/`：平台策略、知识库规则、选品确认清单、访谈问题库、数据源说明、拒绝标签。
- `AGENTS.md`：项目级执行原则、强制流程、输出纪律和安全纪律。
- `config/mcp.md`：卖家精灵 MCP 接入说明和密钥环境变量约定。

## Scripts 状态

当前版本还没有可执行 `scripts/`。这是有意保留的空位，不是漏传：现在的 skill 主要是流程约束和知识库导航；后续要真正跑起来，需要再补结构化 schema、数据抓取/解析脚本、评分器、报告生成器和样例卖家数据。

## 给 Claude 的审阅重点

请重点检查：

1. 这 4 个 skill 是否能组成完整闭环：建档、选品、反馈、画像更新。
2. `product-research` 是否足够支持多平台策略差异。
3. `intake-interview` 是否问到了个性化选品所需的关键用户背景。
4. `recommendation-review` 和 `profile-update` 是否能把用户反馈转成可迭代记忆。
5. 当前版本还缺哪些 reference、script、schema 或自动化执行入口。

## 当前状态

这是第一版可审阅 skill 包。当前文件主要是行为约束和流程说明，还不是完整可执行系统；后续需要补充结构化 schema、数据源适配、脚本执行入口和样例卖家数据。
