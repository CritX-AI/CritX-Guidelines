# Assurance-driven design

Before changing a safety or security property, state what would disprove it. If a check contradicts an assumption, revise the design or narrow the claim and rerun the affected checks.

[Core values and engineering culture](culture.md) explains how we weigh evidence and give technical criticism. The `CX-ADD-*` rules apply [CritX Foundation's assurance-driven design model](https://critx.ai/foundation/assurance-driven-design/) and [handoff protocol](https://critx.ai/foundation/assurance-driven-design/#03-enforce-non-self-authorizing-handoffs-in-foundation) to work in a repository.

```regen-diagram
{
  "format": "regen.diagram/1",
  "id": "assurance-driven-design",
  "title": "Assurance-driven design",
  "description": "Revise the claim or the design when a check contradicts an assumption.",
  "root": "cycle",
  "views": [{
    "id": "cycle",
    "title": "From claim to examined handoff",
    "description": "Each gate contributes to the same argument. An unresolved finding reopens the affected claim.",
    "size": "fit",
    "layout": {"kind": "loop", "hub": "argument", "stations": ["claim", "challenge", "impact", "transform", "review", "handoff"]},
    "nodes": [
      {"id": "claim", "label": "State a falsifiable claim", "technical": "CX-ADD-CLAIM-FIRST", "description": "Name the bounds and the observation that would overturn the claim.", "data": {"kind": "step"}},
      {"id": "challenge", "label": "Challenge the plan", "technical": "CX-ADD-CHALLENGE", "description": "An independent critic looks for a fault that all planned checks would miss.", "data": {"kind": "step"}},
      {"id": "impact", "label": "Trace the impact", "technical": "CX-ADD-GRAPH-IMPACT", "description": "Select affected callers, requirements and checks from current graphs.", "data": {"kind": "step"}},
      {"id": "transform", "label": "Trace transformations", "technical": "CX-ADD-TRANSFORM", "description": "Connect each projection to its sources and account for losses.", "data": {"kind": "step"}},
      {"id": "review", "label": "Resolve review findings", "technical": "critx.review/1", "description": "Review the delivered bytes independently. Keep open objections with the evidence.", "data": {"kind": "step"}},
      {"id": "handoff", "label": "Examine the handoff offline", "technical": "CX-ADD-BUNDLE-GATE", "description": "CritX CERT examines the frozen bundle. Humans retain Domain Acceptance and release authority.", "data": {"kind": "step"}},
      {"id": "argument", "label": "Current GSN argument", "technical": "CX-ADD-SEPARATION", "description": "ReGen renders the argument, Workflow binds the delivery and CERT examines it offline.", "data": {"kind": "component"}}
    ],
    "edges": [
      {"id": "plan", "from": "claim", "to": "challenge"},
      {"id": "scope", "from": "challenge", "to": "impact"},
      {"id": "select", "from": "impact", "to": "transform"},
      {"id": "delivery", "from": "transform", "to": "review"},
      {"id": "bundle", "from": "review", "to": "handoff"},
      {"id": "revisit", "from": "handoff", "to": "claim"},
      {"id": "bounds", "from": "claim", "to": "argument"},
      {"id": "objections", "from": "challenge", "to": "argument"},
      {"id": "callers", "from": "impact", "to": "argument"},
      {"id": "losses", "from": "transform", "to": "argument"},
      {"id": "findings", "from": "review", "to": "argument"},
      {"id": "results", "from": "handoff", "to": "argument"}
    ]
  }]
}
```

## Tailoring across work profiles

The [work profile and risk floor](work-modes.md#classify-the-change) determine which [[assurance-driven-design|assurance-driven design]] checks apply.

| Work profile | Required scope |
| --- | --- |
| `quick` | Run affected checks for routine, spec-free edits. No authored plan or bundle is required. Reclassify the work if its risk rises. |
| `change` | Keep requirement traces, ReGen projections and [[repository-graph|repository graph]] notes current for the affected scope. |
| `mission` | Freeze the claim, bounds and checks in the plan. Obtain independent criticism before dispatch and independent review of the delivery. |
| `release` | Apply the mission checks and examine the frozen handoff for both candidate and release. Use the [activity table](assurance.md#activities-by-release-type) to distinguish their obligations. |

## Enforcing the repository handoff

For a standalone design argument (`design_only`), check how the argument answers the objection. A resolved GSN counter-goal can satisfy this challenge check with zero review records.

For a candidate, trace the required units from the candidate goals and any deferrals. For a release, cover all shipped claims. Each unit needs witnessed records of independent criticism of the exact plan revision before dispatch and independent review of the delivered bytes. A counter-goal cannot replace either record. Missing coverage or an open blocker prevents handoff (CX-ADD-BUNDLE-GATE).

Check [reader and tool availability](../GAPS.md) before relying on a result. Keep production, orchestration and examination separate (CX-ADD-SEPARATION).

1. Update the [[gsn-argument|GSN argument]] with `critx-workflow gsn`. Record the assumption bounds and a falsifying observation in the `critx.plan/1` criteria (CX-ADD-CLAIM-FIRST).
2. Record counter-goals with `critx-workflow gsn challenge`. For consequential or severe changes, obtain an approving `critx.critic-verdict/1` for the exact plan revision with `critx-workflow work --work-id WORK --critic` before dispatch (CX-ADD-CHALLENGE, AoU-4). Use `critx-workflow delegate run` for supplementary read-only criticism across provider families.
3. Use `critx-workflow repo-graph impact` to select callers and checks. If `critx-workflow repo-graph check` reports a stale note in `.critx/repo-graph.forge.json`, review the invariant against the changed source. Rebind the reviewed note with `critx-workflow repo-graph forge verify-note --target PATH` and rebuild `.critx/repo-graph.json` before handoff (CX-ADD-GRAPH-IMPACT).
4. Generate projections with ReGen and inspect the source spans and measured losses (CX-ADD-TRANSFORM). Include runner topologies (`critx-workflow infra setup` and `infra verify`) and generated CERT policies (`critx-workflow add policy`) where applicable.
5. Bind the [independent review](enforcement.md#review-and-acceptance) to the delivered bytes. Reconcile findings, trace counts and check results with `critx-workflow add check`. Keep unsupported goals open.
6. Package the candidate or release with `critx-workflow add bundle --output NEW_DIR`. In that directory, examine the flat [[inventory|inventory]] offline with `critx-cert verify --reader critx.add-bundle/1 --input inventory.json add-bundle.json` (CX-ADD-BUNDLE-GATE).

The bundle keeps `domain_acceptance` and `release_authorized` false. The [[owner|owner]] judges Domain Acceptance separately from [release authorization](../policies/release.md#release-authorization) under AoU-5.

## Example of a counter-goal

The [reader requirement](work-modes.md#from-a-spec-to-a-verified-change) limits each document to 1,024 bytes. A counter that resets on every read can pass single-read tests at 1,023, 1,024 and 1,025 bytes. Deliver 1,024 bytes and then one more byte for the same document. Acceptance on the second read falsifies the claim.

Include both read patterns in the plan and use graph impact to identify the CLI and MCP callers. Keep goals for unexecuted schedules marked `undeveloped: true`.

## Rules

```regen-include
rules-add
```
