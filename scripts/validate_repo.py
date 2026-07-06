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
    "sellers/_example/profile.yaml",
    "sellers/_example/sop.md",
    "reports/_example/2026-07-06_tiktok-pet-products.md",
    "scripts/run_demo.py",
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

    print("OK: repository structure is demo-ready")


if __name__ == "__main__":
    main()
