#!/usr/bin/env python3
"""Fail if paired skills/ and grokbot/skills/ copies drift in section or tool coverage.

The pairs are audience-adapted, not byte-identical: this checks that both copies
carry the same numbered sections and, for desk-shared-memory, the same desk_*
tool names. Run: python3 grokbot/skills/check_skill_sync.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAIRS = [
    ("skills/desk-shared-memory/SKILL.md", "grokbot/skills/desk-shared-memory/SKILL.md", True),
    ("skills/desk-substrate/SKILL.md", "grokbot/skills/desk-substrate/SKILL.md", False),
]


def sections(text):
    return set(re.findall(r"§(\d+)", text))


def tools(text):
    return set(re.findall(r"desk_[a-z_]+", text))


def main():
    failed = False
    for desk_path, grok_path, check_tools in PAIRS:
        desk = (ROOT / desk_path).read_text(encoding="utf-8")
        grok = (ROOT / grok_path).read_text(encoding="utf-8")
        if sections(desk) != sections(grok):
            print(f"FAIL sections differ: {desk_path} {sorted(sections(desk))} != {grok_path} {sorted(sections(grok))}")
            failed = True
        if check_tools and tools(desk) != tools(grok):
            print(f"FAIL desk_* tools differ: {desk_path} {sorted(tools(desk))} != {grok_path} {sorted(tools(grok))}")
            failed = True
    if failed:
        return 1
    print("ok: paired skill copies carry the same sections (and desk_* tools for desk-shared-memory)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
