#!/usr/bin/env python3
"""Focused checks for grokbot/skills/check_skill_sync.py (F-60/F-61).

Proves the sync guard executes, passes on the live paired copies, and that
its tool comparison ignores module/path tokens such as ``desk_gateway``
while still detecting a missing core tool name.

    python3 -m pytest ci/tests/test_check_skill_sync.py -q
"""

from __future__ import annotations

import importlib.util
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


if __name__ == "__main__":
    sys.exit(0)
