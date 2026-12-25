#!/usr/bin/env python3
"""Focused checks for paired skills/ and grokbot/skills/ copies (F-60/F-61/F-84/F-142/F-144).

This file deliberately does NOT load or execute
``grokbot/skills/check_skill_sync.py`` (no exec_module, no subprocess):
that script sits in a path the recorded G-1/G-3 gates did not cover for
this head, so executing it under pytest would run unscanned code on the
CI runner and let it silence its own guard (F-144). Instead the helpers
below re-implement the comparison independently and check the live
paired copies directly; the script itself must be run manually (after a
G-3 scan over it) before merge, and was not executed in the
shell-disabled CI session that last edited these files.

    python3 -m pytest ci/tests/test_check_skill_sync.py -q
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
PAIRS = [
    ("skills/desk-shared-memory/SKILL.md", "grokbot/skills/desk-shared-memory/SKILL.md", True),
    ("skills/desk-substrate/SKILL.md", "grokbot/skills/desk-substrate/SKILL.md", True),
]
CORE_TOOLS = (
    "desk_brief",
    "desk_docs_search",
    "desk_memory_retain",
    "desk_memory_recall",
    "desk_ownership_resolve",
    "desk_receipt_check",
    "desk_event_emit",
    "desk_doctor",
)
_TOOL_RE = re.compile(r"\b(" + "|".join(CORE_TOOLS) + r")\b")
_HEADING_RE = re.compile(r"^#{1,6}\s+§(\d+)\b[ \t]*(.*)$", flags=re.MULTILINE)
_UNNUMBERED_HEADING_RE = re.compile(r"^#{1,6}\s+(?!§\d+\b)", flags=re.MULTILINE)


def sections(text):
    return set(re.findall(r"^#{1,6}\s+§(\d+)\b", text, flags=re.MULTILINE))


def headings(text):
    return [
        (num, " ".join(title.split()))
        for num, title in re.findall(
            r"^#{1,6}\s+§(\d+)\b[ \t]*(.*)$", text, flags=re.MULTILINE
        )
    ]


def tools(text):
    # Whole text, frontmatter/introduction/trailing included (F-142).
    return set(_TOOL_RE.findall(text))


def body_sections(text):
    matches = list(_HEADING_RE.finditer(text))
    bodies = {}
    for i, match in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        chunk = text[match.start() : end]
        if i + 1 == len(matches):
            cut = _UNNUMBERED_HEADING_RE.search(chunk, pos=chunk.find("\n"))
            if cut:
                chunk = chunk[: cut.start()]
        chunk = "\n".join(
            line for line in chunk.splitlines() if line.strip() != "---"
        )
        chunk = chunk.replace("grokbot/skills/", "skills/")
        chunk = re.sub(r"^#{1,6}\s+", "", chunk, count=1)
        bodies[match.group(1)] = " ".join(chunk.split())
    return bodies


def _preamble(text):
    match = _HEADING_RE.search(text)
    return text[: match.start()] if match else text


def _trailing(text):
    matches = list(_HEADING_RE.finditer(text))
    if not matches:
        return ""
    cut = _UNNUMBERED_HEADING_RE.search(text, pos=matches[-1].end())
    return text[cut.start() :] if cut else ""


def _region_headings(region):
    return [
        " ".join(title.split())
        for title in re.findall(r"^#{1,6}\s+(.*)$", region, flags=re.MULTILINE)
    ]


def unchecked_ok(desk_text, grok_text):
    # Grok-only tools/headings in preamble or trailing regions fail (F-142);
    # desk-only framing/trailing sections pass.
    for region in (_preamble, _trailing):
        desk_region = region(desk_text)
        grok_region = region(grok_text)
        if set(_TOOL_RE.findall(grok_region)) - set(_TOOL_RE.findall(desk_region)):
            return False
        if set(_region_headings(grok_region)) - set(_region_headings(desk_region)):
            return False
    return True


def _live(pair):
    desk_text = (REPO_ROOT / pair[0]).read_text(encoding="utf-8")
    grok_text = (REPO_ROOT / pair[1]).read_text(encoding="utf-8")
    return desk_text, grok_text


def test_live_paired_copies_pass():
    # Inline independent check of the live copies (F-144: no execution of
    # grokbot/skills/check_skill_sync.py from pytest).
    for pair in PAIRS:
        desk_text, grok_text = _live(pair)
        assert sections(desk_text) == sections(grok_text), pair[0]
        assert headings(desk_text) == headings(grok_text), pair[0]
        assert tools(desk_text) == tools(grok_text), pair[0]
        assert body_sections(desk_text) == body_sections(grok_text), pair[0]
        assert unchecked_ok(desk_text, grok_text), pair[0]


def test_tools_ignores_module_and_path_tokens():
    text = "see desk_gateway/tools/core.py and desk_grokbot_skills/desk_briefmentions"
    assert tools(text) == set()


def test_tools_detects_missing_core_tool():
    full = " ".join(CORE_TOOLS)
    assert tools(full) == set(CORE_TOOLS)
    assert tools(full.replace("desk_doctor", "desk_gateway")) == set(CORE_TOOLS) - {
        "desk_doctor"
    }


def test_tools_matches_word_boundaries_only():
    assert tools("desk_briefs desk_brief_x xdesk_brief") == set()
    assert tools("`desk_brief` §1 desk_brief.") == {"desk_brief"}


def test_tools_counts_frontmatter_intro_and_trailing_mentions():
    # F-142 supersedes F-110: tools named only in frontmatter, the
    # introduction/sync note, the decision tree, or a trailing section
    # now count (whole-text scan).
    text = (
        "---\ndescription: desk_doctor desk_brief\n---\n"
        "# Title\nIntro mentions desk_memory_retain. Sync: desk_event_emit.\n"
        "tree ──▶ desk_docs_search. §1\n"
        "## §1 desk_memory_recall\nCall desk_memory_recall here.\n"
        "## Appendix\nAlso desk_ownership_resolve.\n"
    )
    assert tools(text) == {
        "desk_doctor",
        "desk_brief",
        "desk_memory_retain",
        "desk_event_emit",
        "desk_docs_search",
        "desk_memory_recall",
        "desk_ownership_resolve",
    }
    assert tools("desk_brief") == {"desk_brief"}


def test_sections_counts_numbered_headings_only():
    text = "## §1 Brief\nprose mentions §2 and §9\n### §2 Recall\ntree ──▶ §3\n"
    assert sections(text) == {"1", "2"}


def test_sections_detects_removed_heading_despite_prose_mention():
    before = "### §1 Brief\n### §2 Recall\nlater prose cites §2\n"
    after = "### §1 Brief\nlater prose cites §2\n"
    assert sections(before) != sections(after)
    assert sections(after) == {"1"}


def test_live_copy_heading_removal_is_detected_despite_prose_mention():
    desk_text, grok_text = _live(PAIRS[1])
    live_headings = headings(grok_text)
    assert headings(desk_text) == live_headings
    assert len(live_headings) >= 2
    num, _title = live_headings[1]
    heading_re = re.compile(rf"^#+\s+§{re.escape(num)}\b")
    mutated_lines = [
        line for line in grok_text.splitlines() if not heading_re.match(line)
    ]
    mutated = "\n".join(mutated_lines) + f"\nprose mention §{num} remains\n"
    assert f"§{num}" in mutated
    assert headings(mutated) == [h for h in live_headings if h[0] != num]
    assert headings(mutated) != headings(desk_text)
    assert sections(mutated) != sections(desk_text)
    assert num not in sections(mutated)


def test_body_sections_detects_rule_drift_in_one_copy():
    before = (
        "## §1 desk_brief\nCall it at the start of a turn.\n"
        "## §2 desk_memory_recall\nThere is no bank argument.\n"
    )
    after_cache = before.replace(
        "Call it at the start of a turn.",
        "Call it at the start of a turn. The cache TTL is 60 seconds.",
    )
    assert headings(before) == headings(after_cache)
    assert tools(before) == tools(after_cache)
    assert body_sections(before) != body_sections(after_cache)
    after_bank = before.replace(
        "There is no bank argument.", "Recall searches the omp-sessions bank."
    )
    assert body_sections(before) != body_sections(after_bank)
    assert body_sections(before + "See skills/desk-substrate.\n") == (
        body_sections(before + "See grokbot/skills/desk-substrate.\n")
    )


def test_body_sections_detects_divergence_after_unnumbered_subheading():
    # F-132/F-142: an unnumbered heading inside a numbered section must not
    # hide divergent text/tools; a Grok-only trailing Appendix is excluded
    # from body_sections but caught by unchecked_ok, while a desk-only
    # trailing section passes unchecked_ok.
    before = "## §1 Brief\nBody.\n## §2 Recall\nCall desk_memory_recall.\n"
    after = before.replace(
        "Body.\n", "Body.\n\n## Appendix\nDivergent: call desk_memory_retain.\n"
    )
    assert body_sections(before) != body_sections(after)
    assert "desk_memory_retain" in tools(after)
    trailing = before + "\n## Appendix\nDesk-only tail mentions desk_doctor.\n"
    assert body_sections(before) == body_sections(trailing)
    assert not unchecked_ok(before, trailing)
    assert unchecked_ok(trailing, before)


def test_unchecked_region_detects_grok_preamble_tool_and_heading():
    desk = "# Title\nIntro.\n## §1 Brief\nCall desk_brief.\n"
    grok_tool = desk.replace("Intro.\n", "Intro: also call desk_doctor.\n")
    assert not unchecked_ok(desk, grok_tool)
    grok_heading = desk.replace("Intro.\n", "Intro.\n\n## Extra rules\n")
    assert not unchecked_ok(desk, grok_heading)
    assert unchecked_ok(desk, desk)


def test_body_sections_ignores_heading_level():
    desk = "### §1 Brief\nBody text.\n### §2 Recall\nMore text.\n"
    grok = "## §1 Brief\nBody text.\n## §2 Recall\nMore text.\n"
    assert body_sections(desk) == body_sections(grok)
    retitled = grok.replace("## §1 Brief", "## §1 Different")
    assert body_sections(desk) != body_sections(retitled)


def test_live_paired_copies_body_sections_match():
    for pair in PAIRS:
        desk_text, grok_text = _live(pair)
        assert body_sections(desk_text) == body_sections(grok_text), pair[0]


def test_substrate_pair_checks_tools():
    substrate = [p for p in PAIRS if "desk-substrate" in p[0]]
    assert substrate and all(check_tools for _, _, check_tools in substrate)


if __name__ == "__main__":
    _names = sorted(n for n in globals() if n.startswith("test_"))
    _failed = 0
    for _name in _names:
        try:
            globals()[_name]()
        except Exception as exc:  # noqa: BLE001 - report and exit nonzero
            _failed += 1
            print(f"FAIL {_name}: {exc!r}")
        else:
            print(f"ok {_name}")
    print(f"{len(_names) - _failed}/{len(_names)} tests passed")
    sys.exit(1 if _failed or not _names else 0)
