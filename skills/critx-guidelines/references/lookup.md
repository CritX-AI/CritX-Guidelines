# Selective rule lookup

Resolve `GUIDELINES_ROOT` before reading policy files:

1. Read `sources.guidelines` from `critx-host.json` when configured.
2. Otherwise use `$CRITX_GUIDELINES` if set.
3. Otherwise fall back to the sibling checkout `../critx-guidelines`.

Read only the smallest record file matching your task domain. Do not load `public/agents/all.txt` or `chapters/*.md` unless performing a full-repository audit or policy revision review.

## Domain-to-record map

| Task domain | File under `GUIDELINES_ROOT` | What it contains |
| --- | --- | --- |
| Shipped behavior, Rust code, bounds, lints, `unsafe`, deps, CLI/MCP parity | `rules/rust.json`, `lints/workspace-lints.toml` | `CX-RUST-*` rules and the canonical `[workspace.lints]` baseline |
| Development scripts, adaptable interfaces and web applications | `rules/scripting.json` | `CX-SCRIPT-*` rules for Python, TypeScript, JavaScript browser bindings, WebAssembly from shared Rust (`CX-SCRIPT-WEB`) and transition to Rust |
| Configuration readers and writers | `rules/configuration.json` | `CX-CONFIG-*` rules for formats, storage, inheritance, validation, provenance, secrets, migration, and replacement |
| Microsoft Rust rule dispositions | `upstream/decisions.json` | Group default decisions plus per-rule overrides under `.groups[].rules[]` (an adopted group can still tailor or drop individual `M-*` rules such as `M-NO-META-DESIGN-DOCUMENTATION`; a rule without an override takes its group decision; open `upstream/microsoft-pragmatic-rust-guidelines.txt` only for one specific `M-*` rule) |
| Cross-platform paths, bytes, stack depth, target splits | `rules/platform.json` | `CX-PLAT-*` rules and the tested native environment matrix |
| Test suites, hermeticity, closure, skips, flakiness | `rules/test.json`, `ci/workflow-template.yml`, `ci/nextest.toml` | `CX-TEST-*` rules, shared CI template, and nextest profiles |
| Formal proofs (Kani, CBMC, Lean, Frama-C WP, SMT), target measurements and instrumentation equivalence | `rules/verify.json`, `chapters/verification.md`, `chapters/platforms.md` | `CX-VERIFY-*` rules, C, C++ and Rust routes, proof receipts, measured environments, paired traces and replay limits |
| Requirement tracing (`Implements:` / `Verifies:`) | `rules/trace.json` | `CX-TRACE-*` rules for tags, CI trace checks, impact, per-cell reuse with `verify --incremental` and unfiltered release runs |
| Assurance-driven design | `rules/add.json`, `chapters/assurance-driven-design.md` | `CX-ADD-*` rules for claims, challenges, graph impact, ReGen transformations, tool roles and offline `critx.add-bundle/2` handoff |
| Repository graph | `glossary.json` (`repository-graph`), `rules/add.json` | Session context with `repo-graph brief` and architectural invariants with `repo-graph overlay` |
| Documentation, glossary, visualizations, skills | `rules/doc.json`, `glossary.json` | `CX-DOC-*` rules (including `CX-DOC-AGENTS` skill budgets) and canonical terms |
| Error messages, warnings, process status and logging | `rules/doc.json`, `chapters/diagnostics.md` | `CX-DOC-DIAG-*`: recovery, severity, exit codes, channels, bounds and redaction |
| Threat model and design goals | `goals.json` | `G1` to `G13` and `AoU-1` to `AoU-6` |
| Project engagement, work profiles and default tailoring | `profiles/quick.json`, `profiles/change.json`, `profiles/mission.json`, `profiles/release.json`, `chapters/work-modes.md` | Greenfield setup, migration, external overlays, profile defaults, risk floors and review |
| Release operations, public writes, batch authorization | `policies/release.md` | Routine push limits, contribution flows, outgoing checks, and owner batch rules |
| Verification strengths, release activities, and freshness | `verification.json` | `V1` to `V5`, activity obligations by release type, and deferral rules |
| Deviations and justification classes | `justifications.json` | `J-FALSE-POSITIVE` through `J-DEFERRED` applicability and required fields |
| Guideline decisions and policy revision history | `decisions.json` | Closed `D-OPEN-01` to `D-OPEN-15` resolutions and per-revision change log |
| Examination boundary | `evidence/gaps.md` | Offline source, assessment and build evidence, plus hosted, consumer and human review obligations |
| Policy version, upstream pin, and file index | `guidelines.json` | Policy `version`, `source.revision`, upstream SHA-256/commit, and indexed paths |

## Single-record `jq` queries

Query one rule, justification class, or activity directly instead of reading full files:

```sh
# Read one CX rule by ID
jq '.rules[] | select(.id == "CX-RUST-BOUNDS")' "$GUIDELINES_ROOT/rules/rust.json"

# List all rule IDs and titles in a family
jq -r '.rules[] | "\(.id): \(.title)"' "$GUIDELINES_ROOT/rules/verify.json"

# Inspect one justification class or release activity
jq '.classes[] | select(.id == "J-DEFERRED")' "$GUIDELINES_ROOT/justifications.json"
jq '.activities_by_release_type[] | select(.id == "kani")' "$GUIDELINES_ROOT/verification.json"

# Inspect upstream Microsoft group defaults that are not plain adopt
jq '.groups[] | select(.decision != "adopt")' "$GUIDELINES_ROOT/upstream/decisions.json"

# Look up a specific M-* rule override alongside its group default
jq '.groups[] | {group, group_decision: .decision, rule: (.rules[]? | select(.id == "M-NO-META-DESIGN-DOCUMENTATION"))} | select(.rule != null)' "$GUIDELINES_ROOT/upstream/decisions.json"
```
