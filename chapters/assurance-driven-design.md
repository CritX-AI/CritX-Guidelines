# Assurance-driven design

[CritX Foundation](https://critx.ai/foundation/) defines the suite's [design philosophy](https://critx.ai/foundation/), [core values](https://critx.ai/foundation/values/), and the full [assurance-driven design](https://critx.ai/foundation/assurance-driven-design/) model — working through a 1,024-byte split-read counterexample from falsifiable claim to non-self-authorizing [`critx.add-bundle/1`](https://critx.ai/foundation/assurance-driven-design/#03-enforce-non-self-authorizing-handoffs-in-foundation) protocol invariants. This chapter specifies how repositories tailor and enforce the six normative `CX-ADD-*` rules (`G13`) across work profiles and release handoffs.

## Tailoring across work profiles

Scale [[assurance-driven-design|assurance-driven design]] gates to the active [work profile and risk floor](work-modes.md#classify-the-change) rather than applying candidate ceremony to routine edits:

| Work profile and floor | Required `CX-ADD-*` activities before delivery decision |
| --- | --- |
| `quick` (routine, spec-free) | Run affected checks from the current workspace or [[repository-graph|repository graph]]; no authored `critx.plan/1` claim delta or `critx.add-bundle/1` package is required unless the edit crosses a `consequential` floor. |
| `change` (requirement-backed) | Keep requirement traces, deterministic ReGen projections (`CX-ADD-TRANSFORM`), and forged repository-graph notes (`CX-ADD-GRAPH-IMPACT`) fresh for the touched scope. |
| `mission` (`consequential` floor) | Freeze the governing claim, assumption bounds, and discriminating falsifier in `critx.plan/1` (`CX-ADD-CLAIM-FIRST`), record counter-goals and obtain an approving `critx.critic-verdict/1` before dispatch (`CX-ADD-CHALLENGE`), select checks across the fresh repository graph (`CX-ADD-GRAPH-IMPACT`), and keep generation, orchestration, and examination separate (`CX-ADD-SEPARATION`). |
| `release` (`candidate` and `release`, `severe` floor) | Satisfy all `mission` obligations plus `CX-ADD-BUNDLE-GATE`: package `critx.add-bundle/1` inside a flat [[inventory|inventory]] (`critx.inventory/1`) and verify every bound record offline in CritX CERT before the [[owner|owner]] judges Domain Acceptance or `AoU-5` [release authorization](../policies/release.md#release-authorization). |

For example, when a parser changes how it enforces a 1,024-byte ceiling across chunked reads, single-read examples alone cannot detect a per-read counter reset. Under `CX-ADD-CLAIM-FIRST` and `CX-ADD-CHALLENGE`, the plan freezes `1,023`, `1,024`, `1,025`, and `1,024 + 1` byte schedules alongside the counter-reset counter-goal before dispatch, uses repository-graph impact to cover both CLI and MCP callers, and leaves unexecuted schedules `undeveloped: true`.

## Enforcing the repository handoff

Confirm that the repository's installed tools expose the [required checks and readers](../GAPS.md) before crediting a gate:

1. **01 Claim and independent challenge (`CX-ADD-CLAIM-FIRST`, `CX-ADD-CHALLENGE`):** Update the [[gsn-argument|GSN argument]] with `critx-workflow gsn`, record counter-goals with `critx-workflow gsn challenge`, and obtain an approving `critx.critic-verdict/1` for the exact plan revision via `critx-workflow work --work-id WORK --critic` before dispatching a writer in its own worktree (`AoU-4`). Use `critx-workflow delegate run` for supplementary cross-family read-only challenge briefs.
2. **02 Deterministic projections and runner separation (`CX-ADD-TRANSFORM`, `CX-ADD-SEPARATION`):** Derive requirement tables, documentation includes, architecture diagrams, runner topologies (`critx-workflow infra setup` / `infra verify`), and deterministic CERT policies (`critx-workflow add policy`) through ReGen with explicit byte-span provenance and measured loss records instead of hand-editing copies.
3. **03 Fresh repository-graph blast radius (`CX-ADD-GRAPH-IMPACT`):** Co-forge architectural invariants in `.critx/repo-graph.forge.json`, build `.critx/repo-graph.json`, select affected callers and suites with `critx-workflow repo-graph impact`, and fail handoff on `critx-workflow repo-graph check` whenever changed source bytes leave any forged note stale.
4. **04 Offline bundle examination (`CX-ADD-BUNDLE-GATE`):** Reconcile trace counts and gate states with `critx-workflow add check`, package the frozen handoff inventory with `critx-workflow add bundle`, and verify it offline via `critx-cert verify --reader critx.add-bundle/1 --input inventory.json add-bundle.json`. Both `domain_acceptance` and `release_authorized` remain `false` in the bundle; passing technical examination never substitutes for human acceptance or publication permission.

## Rules

```regen-include
rules-add
```
