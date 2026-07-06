#!/usr/bin/env python3
"""Run the _example product-selection loop with only the Python standard library."""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SELLER_ID = "_example"
USD_CNY = 7.2


def parse_scalar(value: str):
    value = value.strip()
    if value in {"null", ""}:
        return None
    if value in {"true", "false"}:
        return value == "true"
    if value.startswith("[") and value.endswith("]"):
        raw = value[1:-1].strip()
        if not raw:
            return []
        return [item.strip().strip('"').strip("'") for item in raw.split(",")]
    if (value.startswith('"') and value.endswith('"')) or (
        value.startswith("'") and value.endswith("'")
    ):
        return value[1:-1]
    try:
        return int(value)
    except ValueError:
        pass
    try:
        return float(value)
    except ValueError:
        return value


def load_profile(path: Path) -> dict:
    data: dict[str, dict] = {}
    section = None
    subsection = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        indent = len(line) - len(line.lstrip(" "))
        stripped = line.strip()
        if indent == 0 and stripped.endswith(":"):
            section = stripped[:-1]
            data[section] = {}
            subsection = None
            continue
        if indent == 0 and ":" in stripped:
            key, value = stripped.split(":", 1)
            data[key] = parse_scalar(value)
            section = key
            subsection = None
            continue
        if section and indent == 2 and ":" in stripped:
            key, value = stripped.split(":", 1)
            if value.strip():
                data[section][key] = parse_scalar(value)
                subsection = None
            else:
                data[section][key] = {}
                subsection = key
            continue
        if section and subsection and indent == 4 and ":" in stripped:
            key, value = stripped.split(":", 1)
            data[section][subsection][key] = parse_scalar(value)
    return data


def load_candidates(path: Path) -> list[dict]:
    rows = []
    table_lines = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip().startswith("|")
    ]
    header = [cell.strip() for cell in table_lines[0].strip("|").split("|")]
    for line in table_lines[2:]:
        values = [cell.strip() for cell in line.strip("|").split("|")]
        if len(values) != len(header):
            continue
        rows.append(dict(zip(header, values)))
    return rows


def parse_volume(text: str) -> tuple[float, float, float]:
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", text)]
    if len(nums) != 3:
        return (0.0, 0.0, 0.0)
    return tuple(nums)  # type: ignore[return-value]


def contains_forbidden(candidate: dict, profile: dict) -> tuple[bool, str]:
    forbidden = profile["constraints"].get("forbidden_attributes", [])
    risk_text = " ".join(
        [candidate.get("category", ""), candidate.get("risk_flags", ""), candidate.get("product", "")]
    )
    for attr in forbidden:
        if not attr:
            continue
        if attr in risk_text:
            return True, f"命中禁做属性: {attr}"
        if "易碎" in attr and "易碎" in risk_text:
            return True, "命中禁做属性: 易碎"
    return False, ""


def competition_score(text: str) -> int:
    if "极多" in text or "过多" in text:
        return 1
    if "高" in text:
        return 2
    if "中等" in text:
        return 3
    return 4


def demand_score(text: str) -> int:
    if any(word in text for word in ["强", "明确", "高互动"]):
        return 4
    if any(word in text for word in ["稳定", "直观"]):
        return 3
    return 2


def margin_score(candidate: dict) -> tuple[int, float]:
    sale_usd = float(candidate["target_price_usd"])
    supply_cny = float(candidate["supply_price_cny"])
    weight_kg = float(candidate["weight_g"]) / 1000
    length, width, height = parse_volume(candidate["volume_cm"])
    volume_kg = length * width * height / 6000
    billable_kg = max(weight_kg, volume_kg)
    freight_cny = billable_kg * 58 + 8
    platform_fee_cny = (sale_usd * 0.09 + 0.30) * USD_CNY
    revenue_cny = sale_usd * USD_CNY
    margin_pct = (revenue_cny - supply_cny - freight_cny - platform_fee_cny) / revenue_cny * 100
    if margin_pct >= 50:
        return 5, margin_pct
    if margin_pct >= 40:
        return 4, margin_pct
    if margin_pct >= 30:
        return 3, margin_pct
    if margin_pct >= 20:
        return 2, margin_pct
    return 1, margin_pct


def capability_score(candidate: dict, profile: dict) -> int:
    content_skill = profile["capabilities"].get("content_skill") or 3
    hook = candidate.get("content_hook", "")
    if content_skill >= 4 and any(word in hook for word in ["前后", "对比", "一秒", "痛点"]):
        return 4
    return 3


def risk_score(candidate: dict, filtered: bool) -> int:
    if filtered:
        return 0
    flags = candidate.get("risk_flags", "")
    if "待核实" in flags:
        return 3
    if any(word in flags for word in ["低客单", "兼容", "适配"]):
        return 3
    return 4


def score_candidates(profile: dict, candidates: list[dict]) -> tuple[list[dict], list[dict]]:
    weights = profile.get("preferences", {}).get("scoring_weights") or {
        "demand": 0.25,
        "competition": 0.20,
        "margin": 0.20,
        "capability_fit": 0.20,
        "risk": 0.15,
    }
    scored = []
    filtered = []
    for candidate in candidates:
        is_forbidden, reason = contains_forbidden(candidate, profile)
        m_score, margin_pct = margin_score(candidate)
        scores = {
            "demand": demand_score(candidate.get("demand_signal", "")),
            "competition": competition_score(candidate.get("competition_signal", "")),
            "margin": m_score,
            "capability_fit": capability_score(candidate, profile),
            "risk": risk_score(candidate, is_forbidden),
        }
        total = sum(scores[key] * float(weights.get(key, 0)) for key in scores)
        row = {
            **candidate,
            **scores,
            "margin_pct": margin_pct,
            "total": total,
            "filter_reason": reason,
        }
        if is_forbidden:
            filtered.append(row)
        else:
            scored.append(row)
    scored.sort(key=lambda item: item["total"], reverse=True)
    return scored, filtered


def decision_tags(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"归类标签:\s*\[(.*?)\]", text)
    if not match:
        return []
    return [tag.strip() for tag in match.group(1).split(",")]


def learned_candidates(decision_dir: Path) -> list[str]:
    tag_to_files: dict[str, list[str]] = {}
    for path in sorted(decision_dir.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        if "用户决定: rejected" not in text:
            continue
        for tag in decision_tags(path):
            tag_to_files.setdefault(tag, []).append(path.name)
    rules = []
    if len(tag_to_files.get("同款过多", [])) >= 3 and len(tag_to_files.get("差异化不足", [])) >= 3:
        evidence = tag_to_files["同款过多"][:3]
        rules.append(
            "用户连续拒绝同款过多且差异化不足的 TikTok 品, 后续推荐中应降低同款密度高且内容记忆点弱的候选权重。"
            + "\n  evidence: "
            + ", ".join(evidence)
        )
    return rules


def write_report(profile: dict, scored: list[dict], filtered: list[dict]) -> Path:
    today = dt.date.today().isoformat()
    out_dir = ROOT / "reports" / SELLER_ID
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{today}_demo-run.md"
    lines = [
        "# TikTok 合成数据 demo 运行报告",
        "",
        "> 本报告由 `scripts/run_demo.py` 基于合成演示数据生成, 不得作为真实采购或上架建议。",
        "",
        "## 输入",
        "",
        "- seller_id: `_example`",
        "- profile: `sellers/_example/profile.yaml`",
        "- sop: `sellers/_example/sop.md`",
        "- candidates: `references/demo-data/tiktok-candidates.md`",
        "- scoring: `references/checklists/scoring-rubric.md`",
        "",
        "## Top 候选",
        "",
        "| product | demand | competition | margin | capability_fit | risk | margin_pct | total |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in scored[:8]:
        lines.append(
            f"| {row['product']} | {row['demand']} | {row['competition']} | {row['margin']} | "
            f"{row['capability_fit']} | {row['risk']} | {row['margin_pct']:.1f}% | {row['total']:.1f} |"
        )
    lines.extend(["", "## 被过滤品", "", "| product | reason |", "|---|---|"])
    for row in filtered:
        lines.append(f"| {row['product']} | {row['filter_reason']} |")
    rules = learned_candidates(ROOT / "sellers" / SELLER_ID / "decisions")
    lines.extend(["", "## profile-update 候选规则", ""])
    if rules:
        for rule in rules:
            lines.append(f"- {rule}")
    else:
        lines.append("- 暂无满足 >=3 条证据的候选规则。")
    lines.extend(
        [
            "",
            "## 需人工核实",
            "",
            "- 本 demo 中的价格、费用、重量、体积均为合成演示数据。",
            "- 真实客户运行前必须替换为 MCP/API/人工核实数据。",
        ]
    )
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def main() -> None:
    profile = load_profile(ROOT / "sellers" / SELLER_ID / "profile.yaml")
    candidates = load_candidates(ROOT / "references" / "demo-data" / "tiktok-candidates.md")
    scored, filtered = score_candidates(profile, candidates)
    report = write_report(profile, scored, filtered)
    print(f"Generated {report.relative_to(ROOT)}")
    print("Top 3:")
    for row in scored[:3]:
        print(f"- {row['product']}: {row['total']:.1f}")
    if filtered:
        print("Filtered:")
        for row in filtered:
            print(f"- {row['product']}: {row['filter_reason']}")


if __name__ == "__main__":
    main()
