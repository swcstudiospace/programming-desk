# grokbot/skills

Canonical sources for the skills Lead saves into Grok Bot. Owner: LEAD
(`ownership.yaml`, `grokbot/**`).

`index.json` is the list. One row per skill:

| Field | Meaning |
|---|---|
| `name` | Frontmatter `name`. Grok Bot invokes it as `/<name>`. |
| `repo` | `owner/name` of the git repository that holds the file. |
| `path` | Path of that `SKILL.md` inside `repo`. |
| `ref` | Git ref where `path` was verified to exist. |
| `default_branch` | The repository's default branch. After a pending row merges, this is the ref Lead re-saves from. |
| `pending` | True while `path` is not on `default_branch`. `ref` is then the open draft branch. |
| `pending_pr` | The open draft pull request as a full URL string (e.g. `https://github.com/swcstudiospace/programming-desk/pull/224`), when one exists. Not a bare integer. Omit the key when there is no open draft. |
| `owner_seat` | The desk seat that re-saves the skill: `bot-00-programming-lead`. `claude-ultrathink` and `agent-swarm` have no `ownership.yaml`, so this is the desk seat, not a path owner in those repositories. |
| `purpose` | One line, taken from the skill. |

## One-way flow

The standing source is the repository default branch, after the indexed change has merged. Lead re-saves that `SKILL.md` into Grok Bot. Grok Bot's copy never writes back.

Re-save is manual. Grok Bot keeps skills in one account-wide private library, and this repository has no installer for that library. Until a Marketplace plugin exists, paste the file and save it as a skill named the frontmatter `name` (desktop only). That is the route in `docs/upgrade-plan-desk-v2.md` §8.3. A reviewed pull request here does not by itself change what a Bot has loaded.

A copy already saved in Grok Bot is a mirror. A fix is a pull request against the indexed repository, then another re-save after that pull request merges. The same one-way rule as `skills/pack-sync`: unmerged work is not the standing source, and nothing flows from the Bot back to git.

While `pending` is true, the file exists on `ref` and not on `default_branch`. Re-save from `ref` only to try the draft. After the pull request merges, clear `pending_pr`, set `pending` false, re-save again from `default_branch` and treat that as the source.

When `pending` is false and `pending_pr` is set, the path is already on `default_branch` and that open draft changes the file: re-save from `default_branch` for the standing copy, and from the draft branch only to try the unmerged text. This is the `index.json` note, restated so README and index cannot disagree. Omit `pending_pr` when there is no open draft. After that pull request merges, clear `pending_pr` and re-save from `default_branch`.

Exception: `desk-substrate` has **no index entry** while merge-blocked. Its receipt records G-1 FAIL (`skills/**` is owned by `bot-06-quality-security`, not the `bot-00` branch author) and G-2 FAIL (`approved_by` missing): **merge-blocked, not merge-ready. Do not merge this head or re-save it as a standing or approved skill** — the earlier pending-draft entry was removed (F-76) so this pending-until-merged workflow cannot put an unapproved, unscanned skill into the account-wide Grok Bot library from its draft ref. Re-add the entry as standing (`ref: main`, `pending: false`, no `pending_pr`) only after `bot-06-quality-security` owns/approves the `skills/**` change, `approved_by` is recorded, and a cured merge lands the path on `default_branch`.

Paired copies (`skills/desk-shared-memory` ↔ `grokbot/skills/desk-shared-memory`, `skills/desk-substrate` ↔ `grokbot/skills/desk-substrate`) are audience-adapted, not byte-identical. Unverified for this head: `python3 grokbot/skills/check_skill_sync.py` is intended to fail if their numbered sections (number, title), their `desk_*` tool names, or their per-section body rules drift apart; run it and `ci/tests/test_check_skill_sync.py` in any PR that edits either copy. Neither was executed for this head in the shell-disabled CI session, so paired-copy drift is unproven until they are run before merge.

## Skills

| Skill | Canonical file | Ref while pending |
|---|---|---|
| `ultrathink-protocol` | `swcstudiospace/claude-ultrathink` `hosts/grok-bot/ultrathink-protocol/SKILL.md` | `main` (`pending: false`; [pull request 21](https://github.com/swcstudiospace/claude-ultrathink/pull/21) merged) |
| `ultrathink-plan` | `hosts/grok-bot/skills/ultrathink-plan/SKILL.md` in the same repository | `main` (`pending: false`) |
| `ultrathink-kickoff` | `hosts/grok-bot/skills/ultrathink-kickoff/SKILL.md` | `main` (`pending: false`) |
| `ultrathink-sync` | `hosts/grok-bot/skills/ultrathink-sync/SKILL.md` | `main` (`pending: false`) |
| `ultrathink-ship` | `hosts/grok-bot/skills/ultrathink-ship/SKILL.md` | `main` (`pending: false`) |
| `ultrathink-off` | `hosts/grok-bot/commands/ultrathink-off/SKILL.md` in the same repository | `main` (`pending: false`) |
| `ultrathink-on` | `hosts/grok-bot/commands/ultrathink-on/SKILL.md` | `main` (`pending: false`) |
| `ultrathink-quick` | `hosts/grok-bot/commands/ultrathink-quick/SKILL.md` | `main` (`pending: false`) |
| `ultrathink-skip` | `hosts/grok-bot/commands/ultrathink-skip/SKILL.md` | `main` (`pending: false`) |
| `ultrathink-status` | `hosts/grok-bot/commands/ultrathink-status/SKILL.md` | `main` (`pending: false`) |
| `ultrathink-track` | `hosts/grok-bot/commands/ultrathink-track/SKILL.md` | `main` (`pending: false`) |
| `swarm-cloud-dispatch` | `swcstudiospace/agent-swarm` `grokbot/skills/swarm-cloud-dispatch/SKILL.md` | `main` (`pending: false`; [pull request 12](https://github.com/swcstudiospace/agent-swarm/pull/12) merged) |
| `desk-shared-memory` | `grokbot/skills/desk-shared-memory/SKILL.md` in this repository | `main` (`pending: false`; [pull request 70](https://github.com/swcstudiospace/programming-desk/pull/70) merged) |
| `desk-substrate` | `grokbot/skills/desk-substrate/SKILL.md` in this repository | **Not indexed** while merge-blocked (entry removed, F-76; G-1/G-2 FAIL; path not yet on `main` — do not merge this head or re-save as standing until cured — see above) |
| `desk-run` | `grokbot/skills/desk-run/SKILL.md` in this repository | `main` (`pending: false`; [pull request 70](https://github.com/swcstudiospace/programming-desk/pull/70) merged; `pending_pr` 224 is an open draft that changes the file — standing copy is `main`) |

`desk-run` is the umbrella. It chains `ultrathink-protocol` then `ultrathink-plan`, `ultrathink-kickoff`, `ultrathink-sync` and `ultrathink-ship`, with `desk-shared-memory` context and `swarm-cloud-dispatch` dispatch, into one `/desk-run` (or `/ultrathink`) command; inside it, pstack skills run beside any `/gsd-*` command per the stage mapping in `grokbot/skills/desk-run/SKILL.md` §5 (discuss/plan/execute/review). Its canonical file is in this repository. The others stay in the repositories named above; this directory does not copy them. No removal of the `ultrathink-plan`/`-kickoff`/`-sync`/`-ship` entry points is intended.

## What is checked in here

- `index.json` — the list.
- `desk-shared-memory/SKILL.md` — the canonical memory skill. It names only the eight core gateway tools. Digest-only substrate behaviour is not asserted (upstream returned 404 and its files were not opened).
- `desk-substrate/SKILL.md` — gateway-only substrate guidance; **no index entry** while merge-blocked (removed, F-76; path not yet on `main`), still merge-blocked until G-1/G-2 are cured (see Exception above). No digest-only substrate behaviour is asserted.
- `check_skill_sync.py` — intended to fail if the paired `skills/` and `grokbot/skills/` copies of `desk-shared-memory`/`desk-substrate` drift in numbered sections (number, title), `desk_*` tools, or per-section body rules; unverified for this head — not executed (shell-disabled CI session), so drift is unproven until run before merge.
- `desk-run/SKILL.md` — the canonical `/desk-run` skill.
