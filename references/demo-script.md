# 明天客户 MVP 演示脚本

适用场景：2026-07-07 给客户演示个性化选品 Agent 的最小闭环。

## 演示边界

开场必须先说明：

> 今天体验的流程是真的：卖家画像、禁做项、反馈记录、系统学到的规则都会真实写入文件。今天的市场数字是演示的：候选品、运费、平台费率来自合成数据集。换上贵方真实运费、平台费率和市场数据后，毛利与排序会重新计算。

## 10 分钟流程

| 时间 | 你讲什么 / 让客户做什么 | 系统产出 |
|---|---|---|
| 0-1 分钟 | 定位：这不是普通选品工具，而是会记住客户判断习惯的文件记忆系统。展示目录：`sellers/`、`reports/`、`skills/`、`references/`。 | 无 |
| 1-3 分钟 | 现场访谈 4 个必填项：主做平台、单 SKU 资金上限、毛利红线、禁做类目/属性。引导客户明确一个禁做属性，如易碎或强磁。 | `sellers/{seller_id}/profile.yaml`、`sellers/{seller_id}/sop.md` |
| 3-5 分钟 | 跑首轮选品。重点讲 Top 候选、被过滤候选、每个推荐为什么适合/不适合客户。 | `reports/{seller_id}/YYYY-MM-DD_demo-run-before.md` |
| 5-6 分钟 | 让客户随手问一个品为什么排这里，用五维分和权重表解释。 | 无 |
| 6-8 分钟 | 让客户连续拒绝 3 个同模式候选，如同款太多、差异化不足，并保留原话。 | `sellers/{seller_id}/decisions/YYYY-MM-DD_{slug}.md` |
| 8-9 分钟 | 触发画像复盘，展示 learned 候选规则。请客户确认是否以后纳入偏好。 | `profile.yaml` 新增 `learned.confirmed: false` 候选规则 |
| 9-10 分钟 | 客户确认后，翻转为 `confirmed: true` 并重跑。展示被学习规则影响的候选和排序变化。 | `reports/{seller_id}/YYYY-MM-DD_demo-run-after.md` 中出现“已应用画像规则” |

## CLI 彩排命令

```bash
python3 scripts/validate_repo.py
python3 scripts/run_demo.py --label before
```

如需彩排“确认 learned 规则后重跑”的效果：

```bash
python3 scripts/propose_learned.py _example
python3 scripts/confirm_learned.py _example --index 0
python3 scripts/run_demo.py --label after
```

报告应出现“已应用画像规则”小节。

如需对化名客户目录运行：

```bash
python3 scripts/run_demo.py --seller-id client-a --label before
```

## 兜底话术

如果客户追问“这是不是已经能直接上架决策”：

> 现在可以体验完整决策闭环，但还不能作为真实上架依据。真实上架前必须接入或导入真实市场数据、真实运费、真实平台费率和合规要求。今天的重点是验证：系统能不能记住你的标准，并在下一轮推荐中真实影响排序。
