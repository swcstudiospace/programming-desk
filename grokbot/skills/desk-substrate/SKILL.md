---
name: desk-substrate
description: >-
  How Grok Bot reads substrate brief, durability, and skill-lifecycle behavior
  through the seat gateway. Substrate tool names are not called.
---

# Desk substrate

Grok Bot reaches the substrate only through the seat gateway
(`grokbot/skills/desk-shared-memory`). Do not call `memory_brief`, `memory_search`,
`memory_write`, `skills_list`, or `skills_approve`. Do not open Hindsight, RAGFlow, or a
substrate address.

Sync: `skills/desk-substrate/SKILL.md` is the desk copy of this skill. Edit both copies in
the same PR so substantive rules do not diverge, and run
`python3 grokbot/skills/check_skill_sync.py` — it fails if the copies' numbered sections
(number, title), `desk_*` tool names, or per-section body rules drift apart. That guard was
not executed for this head in the shell-disabled CI session, and neither was
`ci/tests/test_check_skill_sync.py` (incl. its live paired-copy tests), so paired-copy
drift is unproven until they are run before merge.

`swcstudiospace/agent-substrate` was not readable (GitHub 404) and its files were not opened.
Behaviour from the `feb597f` history digest (`40890e4`, `a735372`, `1e5e719`, `6e0dfd4`,
`feb597f`: single-flight, shadow SWR/profile, recall snapshot, `SUBSTRATE_SKILLS_GOVERNANCE`,
migrate/sweep semantics, stat paths) is digest-only with no verifiable source in this repo,
so none of it is asserted here. Do not invent, set, or pass any substrate flag or field from
that digest; verify against the opened substrate source before asserting any of it.

```
Need substrate behavior?
│
├─ Start of a turn ──▶ desk_brief. Read substrate and recall as two results. §1
├─ profile or if_none_match ──▶ Not arguments of desk_brief. §1
├─ A remembered fact ──▶ desk_memory_recall. No bank argument. §2
├─ skills CLI, migrate, drill, skills_approve ──▶ Not a gateway call. §3
└─ About to say the brief was compact or a 304 ──▶ The gateway does not say that. §1
```

## §1 Brief, gateway-verifiable only

`desk_brief` accepts `graph_id`, `task_id`, `refresh` only (`contracts/tool-rosters/_core.yaml`);
`profile`, `if_none_match`, and a bank name are validation errors. Gateway-source details
(cache TTL/value, upstream method/path/payload, revision-marker codes) are **not asserted**
here: those source files are not in this diff and were not inspected for this PR, so do not
rely on any such value until verified against opened source in a PR that includes it. Read
the substrate result and the recall result separately, so an empty substrate string is not
read as an empty recall, and do not treat a `cached: true` result as HTTP 304. Do not call
the result compact or full.

## §2 Recall and retain

`desk_memory_recall` has no bank argument in its roster schema
(`contracts/tool-rosters/_core.yaml`); `desk_memory_retain` likewise takes no bank argument
there and still requires `receipt_path` or `source` (`skills/hindsight-memory`). Which banks
gateway recall searches is **not asserted** here: gateway source is not in this diff and was
not inspected for this PR. Whether recall searches `omp-sessions` is likewise **not
asserted** here. `omp-sessions` contents, count, shape, and tagging are unverified
and are not asserted here. Do not retain into `omp-sessions`.

## §3 Skill lifecycle

No `skills` CLI subcommand, migrate, drill, or `skills_approve` is a desk tool, and none is
asserted here from the digest. A skill still enters a seat's default set only by a reviewed
pull request, `scripts/generate-templates.py`, and `skills/pack-sync`.
