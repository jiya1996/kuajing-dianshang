#!/usr/bin/env python3
"""Validate the demo-ready skill repository structure."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


REQUIRED_FILES = [
    "AGENTS.md",
    "README.md",
    ".gitignore",
    "references/schemas/profile-template.yaml",
    "references/schemas/sop-template.md",
    "references/checklists/scoring-rubric.md",
    "references/demo-data/tiktok-candidates.md",
    "references/freight.md",
    "references/platform-fees.md",
    "references/demo-script.md",
    "sellers/_example/profile.yaml",
    "sellers/_example/sop.md",
    "reports/_example/2026-07-06_tiktok-pet-products.md",
    "scripts/run_demo.py",
    "scripts/propose_learned.py",
    "scripts/confirm_learned.py",
]


REQUIRED_SKILL_REFERENCES = {
    "skills/intake-interview/SKILL.md": [
        "references/schemas/profile-template.yaml",
        "references/schemas/sop-template.md",
    ],
    "skills/product-research/SKILL.md": [
        "references/checklists/scoring-rubric.md",
        "references/freight.md",
        "references/platform-fees.md",
    ],
    "skills/recommendation-review/SKILL.md": ["YYYY-MM-DD_product-slug.md"],
    "skills/profile-update/SKILL.md": ["confirmed_at: YYYY-MM-DD"],
}


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def count_demo_candidates() -> int:
    path = ROOT / "references/demo-data/tiktok-candidates.md"
    return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("| tt-"))


def shared_rejection_count(tag: str) -> int:
    count = 0
    for path in (ROOT / "sellers/_example/decisions").glob("*.md"):
        text = path.read_text(encoding="utf-8")
        if "用户决定: rejected" in text and tag in text:
            count += 1
    return count


def decision_tags(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("- 归类标签:"):
            raw = line.split(":", 1)[1].strip()
            if raw.startswith("[") and raw.endswith("]"):
                return [tag.strip() for tag in raw[1:-1].split(",")]
    return []


def example_learned_rules() -> list[dict]:
    rules = []
    current = None
    text = (ROOT / "sellers/_example/profile.yaml").read_text(encoding="utf-8")
    for raw in text.splitlines():
        stripped = raw.strip()
        if stripped.startswith("- rule:"):
            if current:
                rules.append(current)
            current = {"rule": stripped.split(":", 1)[1].strip().strip('"'), "evidence": []}
            continue
        if current and stripped.startswith("- decisions/"):
            current["evidence"].append(stripped[2:])
    if current:
        rules.append(current)
    return rules


def keywords_for_rule(rule: str) -> list[str]:
    candidates = ["同款过多", "差异化不足", "素材记忆点弱", "易损", "包装风险", "物流属性待核实"]
    return [keyword for keyword in candidates if keyword in rule]


def validate_learned_evidence() -> None:
    decision_root = ROOT / "sellers/_example"
    for learned in example_learned_rules():
        if not learned["evidence"]:
            fail(f"learned rule has no evidence: {learned['rule']}")
        keywords = keywords_for_rule(learned["rule"])
        for rel in learned["evidence"]:
            path = decision_root / rel
            if not path.is_file():
                fail(f"learned evidence missing: sellers/_example/{rel}")
            tags = decision_tags(path)
            if keywords and not any(keyword in tags for keyword in keywords):
                fail(f"learned evidence tags do not match rule: sellers/_example/{rel}")


def main() -> None:
    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            fail(f"missing {rel}")

    for duplicate in [
        "intake-interview.md",
        "product-research.md",
        "recommendation-review.md",
        "profile-update.md",
    ]:
        if (ROOT / duplicate).exists():
            fail(f"root duplicate should be removed: {duplicate}")

    gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for needle in ["sellers/*", "!sellers/_example/**", "reports/*", "!reports/_example/**"]:
        if needle not in gitignore:
            fail(f".gitignore missing {needle}")

    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    for needle in [
        "references/schemas/profile-template.yaml",
        "references/checklists/scoring-rubric.md",
        "真实 `sellers/` 和 `reports/` 数据不得提交",
    ]:
        if needle not in agents:
            fail(f"AGENTS.md missing {needle}")

    for rel, needles in REQUIRED_SKILL_REFERENCES.items():
        text = (ROOT / rel).read_text(encoding="utf-8")
        for needle in needles:
            if needle not in text:
                fail(f"{rel} missing {needle}")

    if count_demo_candidates() < 15:
        fail("demo data should contain at least 15 candidates")
    if shared_rejection_count("同款过多") < 3:
        fail("demo decisions should contain >=3 repeated rejection evidence")
    validate_learned_evidence()

    run_demo = (ROOT / "scripts/run_demo.py").read_text(encoding="utf-8")
    for needle in ["--seller-id", "--label", "已应用画像规则", "CN -> US 带电专线", "排序键"]:
        if needle not in run_demo:
            fail(f"scripts/run_demo.py missing {needle}")

    propose_script = (ROOT / "scripts/propose_learned.py").read_text(encoding="utf-8")
    for needle in ["No learned candidate found", "同款过多", "差异化不足", "confirmed: false"]:
        if needle not in propose_script:
            fail(f"scripts/propose_learned.py missing {needle}")

    confirm_script = (ROOT / "scripts/confirm_learned.py").read_text(encoding="utf-8")
    for needle in ["confirmed_at", "Missing evidence file", "updated"]:
        if needle not in confirm_script:
            fail(f"scripts/confirm_learned.py missing {needle}")

    print("OK: repository structure is demo-ready")


if __name__ == "__main__":
    main()
