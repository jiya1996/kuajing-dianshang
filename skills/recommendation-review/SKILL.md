---
name: recommendation-review
description: 推荐反馈记录技能。把用户对候选品的接受、拒绝或观察反馈结构化写入 decisions/，并按平台、能力、风险和画像字段归类。
---

# recommendation-review

## 触发

- 用户对报告或候选品说"这个可以"、"这个不行"、"先观察"。
- 用户给出拒绝理由，如太吃广告、同款太多、素材不好拍、供应链够不着。

## 必读知识

- `references/rejection-tags.md`
- 对应报告文件
- `sellers/{seller_id}/profile.yaml`
- `sellers/{seller_id}/sop.md`

## 行为

1. 识别被评价的候选品、来源报告和用户决定。
2. 保存用户原话，不要改写成模型语言。
3. 从 `references/rejection-tags.md` 选择标签；没有合适标签时新增，但保留原话证据。
4. 标注涉及画像字段，如资金、毛利、广告能力、内容能力、供应链、禁做项。
5. 一个被评价的品写一个决策文件。

## 决策文件格式

文件路径必须为 `sellers/{seller_id}/decisions/YYYY-MM-DD_product-slug.md`。`product-slug` 用英文小写、数字和连字符；没有英文名时用平台或类目加序号。

```markdown
# YYYY-MM-DD | product-slug
- 来源报告: reports/{seller_id}/YYYY-MM-DD_主题.md
- 平台/来源: Amazon / SHEIN / TikTok / DTC / Reddit / 1688 / unknown
- 用户决定: accepted / rejected / watchlist
- 用户原话: "..."
- 归类标签: [...]
- 涉及画像字段: ...
- 备注: ...
```

## 边界

- 决策日志只写入对应卖家的 `sellers/{seller_id}/decisions/`。
- 公开仓库中不得提交真实卖家的决策日志；只允许提交 `_example` 虚构样例。
- 反馈记录不得跨卖家复用。
- 不直接修改画像 A/B/C 区块。
- 不把一次拒绝直接升级为长期规则，必须交给 `profile-update` 聚合。
