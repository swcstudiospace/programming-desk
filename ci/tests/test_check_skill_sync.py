#!/usr/bin/env python3
"""Focused checks for grokbot/skills/check_skill_sync.py (F-60/F-61/F-84).

Proves the sync guard executes, passes on the live paired copies, and that
its tool comparison ignores module/path tokens such as ``desk_gateway``
while still detecting a missing core tool name and per-section body drift.

    python3 -m pytest ci/tests/test_check_skill_sync.py -q
"""

from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT = REPO_ROOT / "grokbot" / "skills" / "check_skill_sync.py"


def _load():
    spec = importlib.util.spec_from_file_location("check_skill_sync", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_live_paired_copies_pass():
    result = subprocess.run(
        [sys.executable, str(SCRIPT)], capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "ok:" in result.stdout


def test_tools_ignores_module_and_path_tokens():
    module = _load()
    text = "see desk_gateway/tools/core.py and desk_grokbot_skills/desk_briefmentions"
    assert module.tools(text) == set()


def test_tools_detects_missing_core_tool():
    module = _load()
    full = " ".join(module.CORE_TOOLS)
    assert module.tools(full) == set(module.CORE_TOOLS)
    assert module.tools(full.replace("desk_doctor", "desk_gateway")) == set(
        module.CORE_TOOLS
    ) - {"desk_doctor"}


def test_tools_matches_word_boundaries_only():
    module = _load()
    assert module.tools("desk_briefs desk_brief_x xdesk_brief") == set()
    assert module.tools("`desk_brief` §1 desk_brief.") == {"desk_brief"}


def test_tools_ignores_frontmatter_intro_and_sync_note_mentions():
    # F-110: with numbered headings present, tools() counts only section
    # bodies — a tool named solely in frontmatter, the introduction/sync
    # note, or the decision tree must not count. Heading-less fragments
    # still fall back to the whole fragment.
    module = _load()
    text = (
        "---\ndescription: desk_doctor desk_brief\n---\n"
        "# Title\nIntro mentions desk_memory_retain. Sync: desk_event_emit.\n"
        "tree ──▶ desk_docs_search. §1\n"
        "## §1 desk_memory_recall\nCall desk_memory_recall here.\n"
    )
    assert module.tools(text) == {"desk_memory_recall"}
    assert module.tools("desk_brief") == {"desk_brief"}


def test_sections_counts_numbered_headings_only():
    module = _load()
    text = "## §1 Brief\nprose mentions §2 and §9\n### §2 Recall\ntree ──▶ §3\n"
    # §3/§9 appear only in prose/tree, so they are not sections (F-66).
    assert module.sections(text) == {"1", "2"}


def test_sections_detects_removed_heading_despite_prose_mention():
    module = _load()
    before = "### §1 Brief\n### §2 Recall\nlater prose cites §2\n"
    after = "### §1 Brief\nlater prose cites §2\n"
    assert module.sections(before) != module.sections(after)
    assert module.sections(after) == {"1"}


def test_live_copy_heading_removal_is_detected_despite_prose_mention():
    # F-74/F-92: against the live paired copies, removing one numbered
    # heading line from one copy must be detected even though a §N prose
    # mention remains. The heading to remove is derived from the parsed
    # live headings (not from fixed prose wording) and the remaining
    # mention is added by this test to the mutated text, so unrelated
    # prose edits to the live file cannot break it.
    module = _load()
    desk_text = (REPO_ROOT / "skills/desk-substrate/SKILL.md").read_text(encoding="utf-8")
    grok_text = (REPO_ROOT / "grokbot/skills/desk-substrate/SKILL.md").read_text(encoding="utf-8")
    live_headings = module.headings(grok_text)
    assert module.headings(desk_text) == live_headings
    assert len(live_headings) >= 2
    num, _title = live_headings[1]
    heading_re = re.compile(rf"^#+\s+§{re.escape(num)}\b")
    mutated_lines = [
        line for line in grok_text.splitlines() if not heading_re.match(line)
    ]
    # Setup precondition only: synthetic prose mention in the mutated text
    # that must not mask the removal (not an assertion about live prose).
    mutated = "\n".join(mutated_lines) + f"\nprose mention §{num} remains\n"
    assert f"§{num}" in mutated
    assert module.headings(mutated) == [h for h in live_headings if h[0] != num]
    assert module.headings(mutated) != module.headings(desk_text)
    assert module.sections(mutated) != module.sections(desk_text)
    assert num not in module.sections(mutated)


def test_body_sections_detects_rule_drift_in_one_copy():
    # F-84: identical headings and tools, but a changed rule sentence inside
    # a section body (cache/bank/retain semantics) must be detected.
    module = _load()
    before = (
        "## §1 desk_brief\nCall it at the start of a turn.\n"
        "## §2 desk_memory_recall\nThere is no bank argument.\n"
    )
    after_cache = before.replace(
        "Call it at the start of a turn.",
        "Call it at the start of a turn. The cache TTL is 60 seconds.",
    )
    assert module.headings(before) == module.headings(after_cache)
    assert module.tools(before) == module.tools(after_cache)
    assert module.body_sections(before) != module.body_sections(after_cache)
    after_bank = before.replace(
        "There is no bank argument.", "Recall searches the omp-sessions bank."
    )
    assert module.body_sections(before) != module.body_sections(after_bank)
    # Re-wrapping and the grokbot/skills/ path prefix are normalised away.
    assert module.body_sections(before + "See skills/desk-substrate.\n") == (
        module.body_sections(before + "See grokbot/skills/desk-substrate.\n")
    )


def test_body_sections_detects_divergence_after_unnumbered_subheading():
    # F-132: an unnumbered heading inside a numbered section (before the
    # next numbered heading) must not hide divergent text/tools after it;
    # only a trailing unnumbered section after the last §N is excluded.
    module = _load()
    before = "## §1 Brief\nBody.\n## §2 Recall\nCall desk_memory_recall.\n"
    after = before.replace(
        "Body.\n", "Body.\n\n## Appendix\nDivergent: call desk_memory_retain.\n"
    )
    assert module.body_sections(before) != module.body_sections(after)
    assert "desk_memory_retain" in module.tools(after)
    trailing = before + "\n## Appendix\nDesk-only tail.\n"
    assert module.body_sections(before) == module.body_sections(trailing)


def test_body_sections_ignores_heading_level():
    # F-125: ### §N in one copy vs ## §N in the other must normalise alike
    # (live desk-substrate pair), while a retitled heading still differs.
    module = _load()
    desk = "### §1 Brief\nBody text.\n### §2 Recall\nMore text.\n"
    grok = "## §1 Brief\nBody text.\n## §2 Recall\nMore text.\n"
    assert module.body_sections(desk) == module.body_sections(grok)
    retitled = grok.replace("## §1 Brief", "## §1 Different")
    assert module.body_sections(desk) != module.body_sections(retitled)


def test_live_paired_copies_body_sections_match():
    # F-84: against the live files, both pairs carry identical normalised
    # per-section bodies, not only identical headings and tools.
    module = _load()
    for desk_path, grok_path, _check_tools in module.PAIRS:
        desk_text = (REPO_ROOT / desk_path).read_text(encoding="utf-8")
        grok_text = (REPO_ROOT / grok_path).read_text(encoding="utf-8")
        assert module.body_sections(desk_text) == module.body_sections(
            grok_text
        ), desk_path


def test_substrate_pair_checks_tools():
    module = _load()
    substrate = [p for p in module.PAIRS if "desk-substrate" in p[0]]
    assert substrate and all(check_tools for _, _, check_tools in substrate)


if __name__ == "__main__":
    # Running this file directly must run the tests, not report a vacuous
    # success (F-69): invoke every test_* function and fail on any error.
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
