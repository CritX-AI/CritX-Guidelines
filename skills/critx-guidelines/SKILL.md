---
name: critx-guidelines
description: Apply CritX rules, AoU-1 to AoU-6, work profiles, assurance-driven design and affected checks through selective lookup.
license: MIT
---

# CritX development guidelines

Apply these rules to new and existing code.

## 1. Threat model and proportionality floor

Six assumptions of use apply (`goals.json`).

- `AoU-1` (trusted execution environment): the machine, account, OS, filesystem, toolchains, and git behave as documented.
- `AoU-2` (enrolled runners): the user owns and explicitly enrolls remote runners; enrollment covers in-scope catalog work without per-run prompts.
- `AoU-3` (pinned, offline builds): toolchains and dependency locks are pinned; builds run offline from those pinned inputs.
- `AoU-4` (one writer per working tree): one writer modifies a working tree and its local state at a time; parallel work runs in separate git worktrees or on disjoint files.
- `AoU-5` (controlled publication): private by default. Inspect outgoing content before every public write, including the push and pull request of a named contribution flow; except for that push and pull request, release operations require explicit owner acknowledgment individually or in named batches while bytes and destinations match and permission remains unrevoked. Passing checks never authorize publication.
- `AoU-6` (no local adversary): exclude local attackers controlling the account, runner, tools, or local state, and skip defenses against same-UID local attackers or concurrent same-tree writers. Treat untrusted inputs as bounded, fail-closed data (`CX-RUST-REFUSE`, `CX-RUST-BOUNDS`); even valid input never authorizes an operation or chooses a reader, executable, or policy, and supplied code runs only when the user or a trusted plan explicitly selects it.

Apply the highest floor (G11). Changes to parser limits, refusals, secrets, privileges or check criteria and reversible external effects are at least `consequential`. Releases, irreversible shared effects and safety-critical effects are `severe`. Both require independent plan criticism and delivery review.

Before dispatch at either floor, name the claim, bounds and falsifying observation (G13, `CX-ADD-CLAIM-FIRST`).

- `quick@1.0.0`: spec-free routine edits with affected checks only.
- `change@1.0.0`: requirement-backed changes with trace and boundary checks.
- `mission@1.0.0`: planned, independently reviewed work.
- `release@1.0.0`: prepares a `candidate` by default with a checked assurance argument and explicit residual risks; promotion satisfies the `release`-column activities before requesting publication authorization.

Cite governing rule IDs (`CX-*`, `AoU-*`, `M-*`) in reviews, commits, and refusals. Start every `#[expect(lint, reason = "J-CLASS: specific rationale")]`, crate exception, tailoring, or deferral reason with one class from `justifications.json`: `J-FALSE-POSITIVE`, `J-GENERATED`, `J-PLATFORM`, `J-INTERFACE`, `J-TEST`, `J-PERFORMANCE`, or `J-DEFERRED`.

## 2. Selective rule lookup

Resolve the root from `critx-host.json` (`sources.guidelines`), `$CRITX_GUIDELINES`, or `../critx-guidelines`.

Ship Rust by default (`CX-RUST-SHIP`). Keep scripts for development or thin host bindings. Move stable operations to Rust. Prefer WebAssembly from shared Rust for the web (`CX-SCRIPT-WEB`).

Use [selective lookup](references/lookup.md). Reserve full chapters and `public/agents/all.txt` for audits or policy reviews.

## 3. Automated checks and review boundaries

For errors, warnings, exit codes and logging, apply `CX-DOC-DIAG-*` in `rules/doc.json` to each caller and its host.

Run [affected checks](references/checks.md). Of 75 `CX-*` rules, 46 name a tool and 29 require review alone.

Use Workflow's `repo-graph brief` for context, `repo-graph overlay` for invariants and `verify --incremental` for changes. See `rules/add.json` for `critx.add-bundle/2`.

Distinguish failures, refusals and unexamined checks. Consult `GAPS.md` before claiming coverage. A pass covers only examined bytes and never authorizes acceptance or publication.
