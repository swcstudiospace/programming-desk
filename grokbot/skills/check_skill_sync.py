#!/usr/bin/env python3
"""Fail if paired skills/ and grokbot/skills/ copies drift in section or tool coverage.

The pairs are audience-adapted, not byte-identical: this checks that both copies
carry the same numbered sections and the same desk_* tool names. Numbered
sections are collected from headings only (`### §N ...` lines), never from
prose or decision-tree mentions of `§N`, so removing a heading cannot be
masked by a remaining mention (F-66). The ordered (number, title) heading
list is also compared, not only the set of numbers, so removing or
retitling a heading in one copy fails even if its `§N` number is reused or
still mentioned in prose (F-74). Tool comparison is restricted to the eight core gateway tool names
in contracts/tool-rosters/_core.yaml, matched on word boundaries, so module or
path tokens such as ``desk_gateway`` are never mistaken for tool names (F-61).
Per-section body text under each numbered heading is also compared
(normalised for whitespace and the `grokbot/skills/` path prefix, and cut at
an unnumbered heading only after the last numbered section, so a desk-only
trailing section is not compared), so a rule, cache, bank, or retain sentence
that changes in one copy's section body — including after an unnumbered
sub-heading inside a numbered section — fails even when its heading and tool
names are unchanged (F-84/F-132). Tool names are collected from the whole
text, frontmatter, introduction, sync notes and trailing sections included
(F-142), and the regions body_sections() does not compare are checked
asymmetrically in main(): core-tool names and unnumbered headings appearing
in the Grok copy's frontmatter/introduction (before the first numbered
heading) or its trailing unnumbered sections must already appear in the
corresponding desk-copy region, so divergent Grok-only instructions there
fail while legitimate desk-only framing/trailing sections still pass.
Run: python3 grokbot/skills/check_skill_sync.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAIRS = [
    ("skills/desk-shared-memory/SKILL.md", "grokbot/skills/desk-shared-memory/SKILL.md", True),
    ("skills/desk-substrate/SKILL.md", "grokbot/skills/desk-substrate/SKILL.md", True),
]

# The eight core tools named in contracts/tool-rosters/_core.yaml. Only these
# exact names count as tool mentions; desk_gateway and other desk_* tokens
# (modules, paths) are excluded.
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
    # Numbered headings only (e.g. "## §1 ..." / "### §2 ..."). §N tokens in
    # prose, tables, or decision trees are cross-references, not sections,
    # and must not keep this check passing after a heading is removed.
    return set(re.findall(r"^#{1,6}\s+§(\d+)\b", text, flags=re.MULTILINE))


def headings(text):
    # Ordered (number, normalised title) pairs from numbered headings only.
    # Unlike sections(), this also fails if a heading is retitled, reordered,
    # or removed and its number reused in another heading (F-74).
    return [
        (num, " ".join(title.split()))
        for num, title in re.findall(
            r"^#{1,6}\s+§(\d+)\b[ \t]*(.*)$", text, flags=re.MULTILINE
        )
    ]


def tools(text):
    # Whole text (F-142): frontmatter, introductions, sync notes, decision
    # trees and trailing unnumbered sections are re-saved with the Grok copy,
    # so a core tool named only there must count. Restricting this to
    # numbered-section bodies (the old F-110 contract) made those regions a
    # blind spot for divergent instructions.
    return set(_TOOL_RE.findall(text))


def preamble(text):
    # Region body_sections() does not compare: everything before the first
    # numbered heading (frontmatter, introduction, sync note, decision tree).
    match = _HEADING_RE.search(text)
    return text[: match.start()] if match else text


def trailing(text):
    # Region body_sections() cuts away: from the first unnumbered heading
    # after the last numbered heading to end of file ("" when there is none).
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


def unchecked_drift(desk_text, grok_text):
    # F-142: fail on Grok-only tool mentions or unnumbered headings in the
    # unchecked regions (preamble/frontmatter/introduction and trailing
    # sections). Asymmetric by design: desk-only framing and desk-only
    # trailing sections (e.g. desk-substrate Failure modes/Gate mapping)
    # are legitimate audience differences and still pass.
    problems = []
    for label, region in (("preamble", preamble), ("trailing", trailing)):
        desk_region = region(desk_text)
        grok_region = region(grok_text)
        extra_tools = set(_TOOL_RE.findall(grok_region)) - set(
            _TOOL_RE.findall(desk_region)
        )
        if extra_tools:
            problems.append(
                f"{label} tools only in grokbot copy: {sorted(extra_tools)}"
            )
        extra_headings = set(_region_headings(grok_region)) - set(
            _region_headings(desk_region)
        )
        if extra_headings:
            problems.append(
                f"{label} headings only in grokbot copy: {sorted(extra_headings)}"
            )
    return problems


def body_sections(text):
    # Map each §N to its normalised body (heading line plus text up to the
    # next numbered heading). Only the chunk after the last numbered heading
    # is cut at its first unnumbered heading, so a desk-only trailing section
    # is not compared; an unnumbered sub-heading inside any earlier section
    # must not hide divergent text after it (F-132).
    # Whitespace is collapsed, the audience path prefix is normalised, and
    # the heading level (leading hashes) is stripped, so `### §1 ...` in one
    # copy vs `## §1 ...` in the other does not fail while a retitled heading
    # still differs (F-125); re-wrapping or `grokbot/skills/` vs `skills/`
    # references do not fail; any sentence-level rule change inside a
    # section does (F-84).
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
        # Strip the heading level so ### §N and ## §N normalise alike (F-125).
        chunk = re.sub(r"^#{1,6}\s+", "", chunk, count=1)
        bodies[match.group(1)] = " ".join(chunk.split())
    return bodies


def main():
    failed = False
    for desk_path, grok_path, check_tools in PAIRS:
        desk = (ROOT / desk_path).read_text(encoding="utf-8")
        grok = (ROOT / grok_path).read_text(encoding="utf-8")
        if sections(desk) != sections(grok) or headings(desk) != headings(grok):
            print(f"FAIL sections differ: {desk_path} {headings(desk)} != {grok_path} {headings(grok)}")
            failed = True
        if check_tools and tools(desk) != tools(grok):
            print(f"FAIL desk_* tools differ: {desk_path} {sorted(tools(desk))} != {grok_path} {sorted(tools(grok))}")
            failed = True
        desk_bodies = body_sections(desk)
        grok_bodies = body_sections(grok)
        differing = sorted(
            (set(desk_bodies) | set(grok_bodies)) - {
                n for n in desk_bodies.keys() & grok_bodies.keys()
                if desk_bodies[n] == grok_bodies[n]
            },
            key=lambda n: int(n),
        )
        if differing:
            print(
                f"FAIL section body differs (§{', §'.join(differing)}): "
                f"{desk_path} != {grok_path}"
            )
            failed = True
        for problem in unchecked_drift(desk, grok):
            print(f"FAIL unchecked region drift ({problem}): {desk_path} != {grok_path}")
            failed = True
    if failed:
        return 1
    print("ok: paired skill copies carry the same numbered sections, desk_* tools and section bodies")
    return 0


if __name__ == "__main__":
    sys.exit(main())
