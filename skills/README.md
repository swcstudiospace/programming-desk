# Skills

Progressive-disclosure capability packs. A bot loads the smallest amount of guidance that lets it
act correctly, and goes deeper only when its decision tree says to.

## Levels

| Level | Content | When |
|---|---|---|
| **L1 — Summary** | First ~30 lines: what it does, when it applies, the decision tree | On load |
| **L2 — Method** | The body: procedure, rubrics, failure modes | When executing |
| **L3 — References** | `references/` files: deep detail, edge cases | Only when L2 points there |

A bot cites which level informed a non-obvious decision, so a reviewer can tell whether a mistake
came from the skill or from its application.

## Map

| Skill | Bots | Purpose |
|---|---|---|
| `gotxcot-uplift` | LEAD | First XML uplift, GoT 5–8, sequential CoT 4–8 steps/node, kickoff, second uplift with URLs |
| `trackplan-dispatch` | LEAD | Dispatch the second-uplift XML to Cursor Cloud Agent (default) or Hermes |
| `greptile-merge-gate` | QUALITY | Merge-claim Greptile gate. Does not replace G-1…G-6 — the split is in `docs/quality-gates.md` § *Greptile is not a gate* |
| `verification-receipts` | all | The G-2 artefact. **Always loaded.** |
| `verify` | LEAD, QUALITY | Router and proof standard. Maps a real run onto the G-2 receipt |
| `verify-web` | WEB | Browser and Vercel preview proof. Does not promote |
| `verify-desktop` | WEB | Desktop-shell window proof |
| `verify-ios` | IOS | Minimum-OS run, plus the Linux-safe checks that are not a Simulator |
| `verify-android` | ANDROID | minSdk device proof. A `skipped:` line is not a pass |
| `verify-infra` | INFRA | Plan review and read-only health. Does not redeploy |
| `verify-systems` | SYSTEMS | Service tests that can fail |
| `pack-sync` | 5, 0, all | Refresh the box pack from GitHub `main`. One direction only — the pack never writes back |
| `contract-first-changes` | 1, 6 | Breaking-change analysis, consumer impact |
| `code-review` | 6 | Review order, what to flag, what to let go |
| `debugging` | all | Reproduce → isolate → fix → verify |
| `platforms/rust` | 1 | Ownership, errors, async, testing |
| `platforms/python` | 1 | Typing, packaging, testing, async |
| `platforms/deno-typescript` | 2 | Permissions, modules, types |
| `platforms/android` | 3 | Compose, coroutines, lifecycle, release |
| `platforms/ios` | 4 | SwiftUI, concurrency, App Review |
| `platforms/vercel` | 2 | Edge runtime, deploys, rollback |
| `platforms/terraform-k8s` | 5 | State, plans, progressive delivery |
| `platforms/remote-dev-machine` | 5, all | The shared dev box: access and safety |
| `security/secrets-handling` | 6, all | Detection, rotation, exposure response |
| `security/supply-chain` | 6 | Dependency provenance, licences, CVEs |
| `desk-bootstrap` | all | First run from a template: connector, register, prompt install, doctor green |
| `desk-doctor` | all | `/desk doctor`: reading the integrity report, what repair does and does not do |
| `desk-gateway` | all | Calling `desk_*` tools: rosters, fail-open/closed, g5/g6 fields, 20 s deadline, 403 |
| `hindsight-memory` | all | Retain/recall discipline, banks, redaction, weekly reflect |
| `desk-substrate` | all | Substrate brief, durability, and skill lifecycle as seen through the gateway (gateway-verifiable rules only; digest-only substrate behaviour not asserted). **Merge-blocked/not merge-ready:** its receipt records G-1 FAIL (`skills/**` owned by `bot-06-quality-security`) and G-2 FAIL (`approved_by` missing) — do not merge this head or treat it as approved/standing until that is cured; its Grok Bot index entry was removed while merge-blocked, so it cannot be re-saved into the account-wide Grok Bot library as an unapproved/unscanned skill; re-add it as standing (`ref: main`) only after a cured merge lands the path on `main`. Paired copy intended comparison (numbered sections, core tool names, per-section body rules) by `grokbot/skills/check_skill_sync.py` and `ci/tests/test_check_skill_sync.py`, unverified for this head; neither was executed for this head in the shell-disabled CI session, so drift is unproven until run before merge |
| `desk-shared-memory` | all | The eight core gateway tools, including brief cache and recall (`omp-sessions` contents unverified; whether `desk_memory_recall` searches it is not asserted — gateway source not inspected) |
| `ragflow-docs` | all | Docs search finds where; the file is the fact. Datasets and citing |
| `tool-packs` | 2, 3, 4 | Loading and unloading app packs, the 20-tool ceiling, pack authoring |
| `platforms/railway-tailscale` | 5 | Forwarders per Railway project, ACL tags, VPS cutover, rollback |
| `projects/spectrumwebco-marketing` | 2, 0 | Next.js marketing site: Convex Sydney, Tavus PAL, Supabase auth, Vercel. Deploy needs Ming's yes |
| `projects/omega-prime` | 0, 1 | Omega Prime at omes-bot `2322d46`: v17 XML prompts, Purple-Team batches 07–18. Deploy needs Ming's yes |

## Authoring rules

1. **L1 must be sufficient to decide** whether L2 is needed.
2. **Every rule states its consequence.** "Do X" is weaker than "Do X, because otherwise Y".
3. **Worked examples over abstractions.** One good and one bad beats three paragraphs.
4. **Reference the gate ID** where a rule maps to one, so gate and skill change together.
5. **No duplication.** A rule needed by two skills belongs in `_shared/core-directives.xml`.

## Growth path

Add a skill when a bot has made the same class of mistake **twice**. Skills written ahead of
evidence encode guesses.

Likely next, in the order they usually earn their place: `performance-profiling`,
`incident-response`, `database-design`, `api-versioning`, `accessibility`, and per-service
`domains/<service>` skills once services grow their own conventions.
