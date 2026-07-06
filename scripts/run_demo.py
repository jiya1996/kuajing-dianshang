#!/usr/bin/env python3
"""Run the _example product-selection loop with only the Python standard library."""

from __future__ import annotations

import argparse
import datetime as dt
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SELLER_ID = "_example"
USD_CNY = 7.2


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the demo product-selection loop.")
    parser.add_argument(
        "--seller-id",
        default=DEFAULT_SELLER_ID,
        help="Seller directory under sellers/. Defaults to _example.",
    )
    parser.add_argument(
        "--top-n",
        type=int,
        default=8,
        help="Number of ranked candidates to show in the report.",
    )
    parser.add_argument(
        "--label",
        default="",
        help="Optional report filename label, e.g. before or after.",
    )
    return parser.parse_args()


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


def load_confirmed_rules(path: Path) -> list[str]:
    rules = []
    current_rule = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        stripped = raw.strip()
        if stripped.startswith("- rule:"):
            current_rule = stripped.split(":", 1)[1].strip().strip('"')
            continue
        if current_rule and stripped == "confirmed: true":
            rules.append(current_rule)
            current_rule = None
    return rules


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


def freight_cost(candidate: dict, billable_kg: float) -> tuple[str, float]:
    flags = candidate.get("risk_flags", "")
    if "带电" in flags:
        return "CN -> US 带电专线(合成)", billable_kg * 75 + 12
    return "CN -> US 小包普货(合成)", billable_kg * 58 + 8


def margin_score(candidate: dict) -> tuple[int, float, str]:
    sale_usd = float(candidate["target_price_usd"])
    supply_cny = float(candidate["supply_price_cny"])
    weight_kg = float(candidate["weight_g"]) / 1000
    length, width, height = parse_volume(candidate["volume_cm"])
    volume_kg = length * width * height / 6000
    billable_kg = max(weight_kg, volume_kg)
    freight_route, freight_cny = freight_cost(candidate, billable_kg)
    platform_fee_cny = (sale_usd * 0.09 + 0.30) * USD_CNY
    revenue_cny = sale_usd * USD_CNY
    margin_pct = (revenue_cny - supply_cny - freight_cny - platform_fee_cny) / revenue_cny * 100
    if margin_pct >= 60:
        return 5, margin_pct, freight_route
    if margin_pct >= 45:
        return 4, margin_pct, freight_route
    if margin_pct >= 35:
        return 3, margin_pct, freight_route
    if margin_pct >= 25:
        return 2, margin_pct, freight_route
    return 1, margin_pct, freight_route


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


def apply_confirmed_rules(candidate: dict, scores: dict, confirmed_rules: list[str]) -> list[str]:
    applied = []
    competition_text = candidate.get("competition_signal", "")
    risk_text = candidate.get("risk_flags", "")
    for rule in confirmed_rules:
        if (
            ("同款" in rule or "差异化" in rule)
            and "同款" in competition_text
            and any(word in competition_text for word in ["过多", "高", "极多", "中高"])
        ):
            scores["competition"] = max(0, scores["competition"] - 1)
            applied.append("同款/差异化降权")
        if "素材" in rule and any(word in risk_text for word in ["差异化弱", "记忆点弱"]):
            scores["capability_fit"] = max(0, scores["capability_fit"] - 1)
            applied.append("素材记忆点降权")
    return applied


def score_candidates(
    profile: dict, candidates: list[dict], confirmed_rules: list[str]
) -> tuple[list[dict], list[dict]]:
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
        m_score, margin_pct, freight_route = margin_score(candidate)
        scores = {
            "demand": demand_score(candidate.get("demand_signal", "")),
            "competition": competition_score(candidate.get("competition_signal", "")),
            "margin": m_score,
            "capability_fit": capability_score(candidate, profile),
            "risk": risk_score(candidate, is_forbidden),
        }
        applied_rules = [] if is_forbidden else apply_confirmed_rules(candidate, scores, confirmed_rules)
        total = sum(scores[key] * float(weights.get(key, 0)) for key in scores)
        row = {
            **candidate,
            **scores,
            "margin_pct": margin_pct,
            "total": total,
            "freight_route": freight_route,
            "applied_profile_rules": ", ".join(applied_rules) if applied_rules else "-",
            "filter_reason": reason,
        }
        if is_forbidden:
            filtered.append(row)
        else:
            scored.append(row)
    scored.sort(key=lambda item: (item["total"], item["margin_pct"]), reverse=True)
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


def report_filename(today: str, label: str) -> str:
    if not label:
        return f"{today}_demo-run.md"
    safe_label = re.sub(r"[^a-zA-Z0-9_-]+", "-", label.strip()).strip("-").lower()
    if not safe_label:
        return f"{today}_demo-run.md"
    return f"{today}_demo-run-{safe_label}.md"


def write_report(seller_id: str, top_n: int, label: str, scored: list[dict], filtered: list[dict]) -> Path:
    today = dt.date.today().isoformat()
    out_dir = ROOT / "reports" / seller_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / report_filename(today, label)
    lines = [
        "# TikTok 合成数据 demo 运行报告",
        "",
        "> 本报告基于合成演示数据生成：候选品的价格、销量信号、运费费率与平台费用均来自演示数据集（`references/demo-data`、`freight.md` 与 `platform-fees.md` 中标注“演示”的条目），不构成真实采购、定价或上架建议。接入贵方真实费率与市场数据后，毛利与排序将全部重新计算。",
        "",
        "## 输入",
        "",
        f"- seller_id: `{seller_id}`",
        f"- profile: `sellers/{seller_id}/profile.yaml`",
        f"- sop: `sellers/{seller_id}/sop.md`",
        "- candidates: `references/demo-data/tiktok-candidates.md`",
        "- scoring: `references/checklists/scoring-rubric.md`",
        "",
        "## Top 候选",
        "",
        "| product | demand | competition | margin | capability_fit | risk | freight_route | margin_pct* | total | 已应用画像规则 |",
        "|---|---:|---:|---:|---:|---:|---|---:|---:|---|",
    ]
    for row in scored[:top_n]:
        lines.append(
            f"| {row['product']} | {row['demand']} | {row['competition']} | {row['margin']} | "
            f"{row['capability_fit']} | {row['risk']} | {row['freight_route']} | "
            f"{row['margin_pct']:.1f}% | {row['total']:.1f} | {row['applied_profile_rules']} |"
        )
    lines.extend(
        [
            "",
            "*margin_pct 由演示费率公式推算，仅用于展示计算逻辑，非真实毛利。",
            "",
            "排序键：先按 `total` 降序，再按 `margin_pct` 降序打破同分。",
        ]
    )
    adjusted = [row for row in scored if row["applied_profile_rules"] != "-"]
    if adjusted:
        lines.extend(
            [
                "",
                "## 已应用画像规则的候选",
                "",
                "| product | 已应用画像规则 | 调整后 competition | total |",
                "|---|---|---:|---:|",
            ]
        )
        for row in adjusted:
            lines.append(
                f"| {row['product']} | {row['applied_profile_rules']} | "
                f"{row['competition']} | {row['total']:.1f} |"
            )
    lines.extend(["", "## 被过滤品", "", "| product | reason |", "|---|---|"])
    for row in filtered:
        lines.append(f"| {row['product']} | {row['filter_reason']} |")
    rules = learned_candidates(ROOT / "sellers" / seller_id / "decisions")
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
    args = parse_args()
    seller_id = args.seller_id
    profile_path = ROOT / "sellers" / seller_id / "profile.yaml"
    if not profile_path.is_file():
        raise SystemExit(f"Missing profile: {profile_path.relative_to(ROOT)}")
    profile = load_profile(profile_path)
    confirmed_rules = load_confirmed_rules(profile_path)
    candidates = load_candidates(ROOT / "references" / "demo-data" / "tiktok-candidates.md")
    scored, filtered = score_candidates(profile, candidates, confirmed_rules)
    report = write_report(seller_id, args.top_n, args.label, scored, filtered)
    print(f"Generated {report.relative_to(ROOT)}")
    print("Top 3:")
    for row in scored[:3]:
        print(f"- {row['product']}: {row['total']:.1f} ({row['margin_pct']:.1f}%)")
    if filtered:
        print("Filtered:")
        for row in filtered:
            print(f"- {row['product']}: {row['filter_reason']}")


if __name__ == "__main__":
    main()
