---
name: desk-substrate
description: How a desk seat reads substrate brief, durability, and skill-lifecycle behavior through the gateway, without calling substrate tool names.
bots: [all]
gates: [G-2, G-4]
---

# Desk substrate

## When this applies (L1)

Use this when a turn depends on what `desk_brief` actually contains, on whether a memory is still
inside its TTL, or on a skill-lifecycle command. The desk reaches the substrate only through
`desk_*` tools. Substrate MCP names (`memory_brief`, `memory_search`, `memory_write`,
`skills_list`, `skills_approve`) are not desk tools: calling them is an unknown tool
(`skills/desk-gateway` §1).

Sync: `grokbot/skills/desk-substrate/SKILL.md` is the Grok Bot copy of this skill. Edit both
copies in the same PR so substantive rules do not diverge, and run
`python3 grokbot/skills/check_skill_sync.py` — it fails if the copies' numbered sections
(number, title), `desk_*` tool names, or per-section body rules drift apart. That guard was
not executed for this head in the shell-disabled CI session, and neither was
`ci/tests/test_check_skill_sync.py` (incl. its live paired-copy tests), so paired-copy
drift is unproven until they are run before merge.

```
Need substrate behavior?
│
├─ Start of a turn ──▶ desk_brief. Read substrate and recall as two results. §1
├─ Want profile or if_none_match on that call? ──▶ The desk schema has no such field. §1
├─ Want a fact from memory ──▶ desk_memory_recall. No bank argument. §2
├─ Want to keep a fact ──▶ desk_memory_retain. Same evidence rule as skills/hindsight-memory. §2
├─ skills CLI, migrate, drill, skills_approve ──▶ Not a desk call. §3
└─ About to claim the brief was compact, fresh, or a 304 ──▶ The gateway does not say that. §1
```

## Unverified substrate behaviour — not asserted

`swcstudiospace/agent-substrate` returned GitHub 404 from this seat and its files were not
opened. Behaviour previously cited from the `feb597f` history digest (`40890e4`, `a735372`,
`1e5e719`, `6e0dfd4`, `feb597f`: single-flight, shadow SWR/profile, recall snapshot,
`SUBSTRATE_SKILLS_GOVERNANCE`, migrate/sweep semantics, stat paths) is digest-only with no
verifiable source in this repo, so none of it is asserted here as a seat instruction. Do not
rely on, invent, set, or pass any substrate flag, field, profile, etag, or subcommand from
that digest. Verify against the opened substrate source before asserting any of it.

---

## Method (L2)

### §1 Brief, gateway-verifiable only

`desk_brief` accepts `graph_id`, `task_id`, `refresh` only (`contracts/tool-rosters/_core.yaml`);
`profile`, `if_none_match`, and a bank name are validation errors. Gateway-source details
(cache TTL/value, upstream method/path/payload, revision-marker codes) are **not asserted**
here: those source files are not in this diff and were not inspected for this PR, so do not
rely on any such value until verified against opened source in a PR that includes it. Read
the substrate result and the recall result separately, so an empty substrate string is not
read as an empty recall, and do not treat a `cached: true` result as HTTP 304. Do not call
the result compact or full.

### §2 Recall and retain

`desk_memory_recall` has no bank argument in its roster schema
(`contracts/tool-rosters/_core.yaml`); `desk_memory_retain` likewise takes no bank argument
there and still requires `receipt_path` or `source` (`skills/hindsight-memory`). Which banks
gateway recall searches is **not asserted** here: gateway source is not in this diff and was
not inspected for this PR. Whether recall searches `omp-sessions` is likewise **not
asserted** here. `omp-sessions` contents, count, shape, and tagging are unverified
and are not asserted here. Do not retain into `omp-sessions`.

### §3 Skill lifecycle

No `skills` CLI subcommand, migrate, drill, or `skills_approve` is a desk tool, and none is
asserted here from the digest. A skill still enters a seat's default set only by a reviewed
pull request, `scripts/generate-templates.py`, and `skills/pack-sync`.

---

## Failure modes

| Mode | Symptom | Fix |
|---|---|---|
| `profile` or `if_none_match` on `desk_brief` | Validation error | Those fields are not desk arguments |
| Gateway cache confused with substrate cache | `refresh: true` expected to change substrate behaviour | Do not assert cache TTL or scope from sources not in this PR |
| Empty substrate string read as no recall | — | Read `recall` on the same `desk_brief` |
| Cached brief treated as HTTP 304 | Gateway/upstream details not asserted here | A cached result is not HTTP 304; do not assert etag/revision-marker behaviour unverified |
| `skills_approve` or `skills` CLI from a seat | Unknown tool | Stop. §3 |

---

## Gate mapping

| Rule | Gate or directive | Why |
|---|---|---|
| Desk tool names and arguments stay the roster schema | G-4 | Substrate fields the gateway does not forward are not desk arguments |
| Digest-only substrate behaviour is not asserted | G-2, PD-1 | Upstream files were not opened (404); unverified claims must not be seat instructions |
| No migrate, drill, or skill approve from a seat | PD-5 | Those are not roster tools |
