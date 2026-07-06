# 跨境电商选品 Agent

这是一个以文件记忆为核心的个性化选品 Agent 原型。当前目标是让客户可以体验一个最小闭环:

1. `intake-interview`: 建立卖家画像和 SOP。
2. `product-research`: 按画像和平台策略做候选品过滤、评分和归因。
3. `recommendation-review`: 记录用户对候选品的接受、拒绝或观察反馈。
4. `profile-update`: 从反馈中生成候选 learned 规则, 由用户确认后参与后续推荐。

## 正式 Skill 入口

- `skills/intake-interview/SKILL.md`
- `skills/product-research/SKILL.md`
- `skills/recommendation-review/SKILL.md`
- `skills/profile-update/SKILL.md`

## 明天 demo 推荐流程

完整话术见 `references/demo-script.md`。

使用虚构卖家 `_example`:

```bash
python3 scripts/validate_repo.py
python3 scripts/run_demo.py --label before
```

写入并确认 learned 规则后, 可运行:

```bash
python3 scripts/propose_learned.py _example
python3 scripts/confirm_learned.py _example --index 0
python3 scripts/run_demo.py --label after
```

如需对化名客户目录运行:

```bash
python3 scripts/run_demo.py --seller-id client-a --label before
```

演示脚本会:

1. 读取 `sellers/_example/profile.yaml` 和 `sellers/_example/sop.md`。
2. 使用 `references/demo-data/tiktok-candidates.md` 作为合成候选数据。
3. 使用 `references/checklists/scoring-rubric.md` 进行 0-5 分制评分。
4. 生成 `reports/_example/YYYY-MM-DD_demo-run.md`。
5. 聚合 `sellers/_example/decisions/` 下的重复拒绝模式, 输出 learned 候选规则。

也可以直接查看已有样例:

- `reports/_example/2026-07-06_tiktok-pet-products.md`
- `sellers/_example/decisions/`

## 数据安全

当前 GitHub 仓库可以公开展示代码、skill、references 和 `_example` 虚构数据。真实客户数据不得提交到公开仓库:

- `.gitignore` 已忽略真实 `sellers/*` 和 `reports/*`。
- 只允许提交 `sellers/_example/**` 和 `reports/_example/**`。
- 真实运费、平台费率、供应商、资金上限和决策日志应保存在私有仓库或本地环境。

## 当前限制

- 卖家精灵 MCP 尚未接入, demo 使用合成数据集。
- `references/freight.md` 和 `references/platform-fees.md` 仅有演示公式, 真实报告必须人工核实。
- `scripts/run_demo.py` 是演示脚本, 不是生产评分器。真实运行仍应由 Agent 按 MCP/人工核实数据生成报告。
