# Assurance-driven design

A reader can reject a 1,025-byte document in one read and accept the same bytes in two reads. Split the [reader fixture](work-modes.md#from-a-spec-to-a-verified-change) after byte 1,024 to expose a counter that resets on each read. This example plans the checks for that change and leaves their results open.

## One limit across two reads

The assurance delta is the change to the claim, its assumptions and the evidence it needs. In [[assurance-driven-design|assurance-driven design]] (G13), the [split read](#doc-diagram-1-view-claims) changes both the [checks you select](#doc-diagram-1-view-transform-and-graph) and the [results you need at handoff](#doc-diagram-1-view-offline-gate).

```regen-diagram
{
  "format": "regen.diagram/1",
  "id": "assurance-driven-design-loop",
  "title": "One limit across two reads",
  "description": "A proposed assurance delta for REQ-READER-1. The checks have no execution evidence yet.",
  "root": "root",
  "views": [
    {
      "id": "root",
      "title": "Reader handoff",
      "description": "Open a branch to inspect the proposed acceptance checks, their reach or the frozen delivery.",
      "size": "fit",
      "layout": {"kind": "assurance_case"},
      "nodes": [
        {"id": "Handoff", "label": "The handoff covers the split read", "focal": true, "data": {"kind": "goal", "statement": "The delivery supports the size-limit claim for the selected single-read and split-read fixtures.", "status": "in_progress"}},
        {"id": "Scope", "label": "One document per stream", "data": {"kind": "context", "statement": "REQ-READER-1 limits a document to 1,024 raw bytes. The reader receives one otherwise valid document per stream."}},
        {"id": "Plan", "label": "Follow the claim to the delivery", "data": {"kind": "strategy", "statement": "Distinguish a document limit from a per-read limit, trace the affected paths and examine the exact delivery.", "status": "in_progress"}},
        {"id": "Claim", "label": "Both reads enforce one limit", "child": "claims", "data": {"kind": "goal", "statement": "The reader applies the same document limit to both input schedules.", "status": "not_run"}},
        {"id": "Impact", "label": "Checks reach both callers", "child": "transform-and-graph", "data": {"kind": "goal", "statement": "The derived checks exercise both callers of the shared reader on the selected runner cells.", "status": "not_run"}},
        {"id": "Gate", "label": "Evidence matches the delivery", "child": "offline-gate", "data": {"kind": "goal", "statement": "The handoff binds the observations and review to the reader revision under examination.", "status": "not_run"}}
      ],
      "edges": [
        {"id": "scope", "from": "Handoff", "to": "Scope", "relation": "in_context_of"},
        {"id": "approach", "from": "Handoff", "to": "Plan", "relation": "supported_by"},
        {"id": "claim", "from": "Plan", "to": "Claim", "relation": "supported_by"},
        {"id": "coverage", "from": "Plan", "to": "Impact", "relation": "supported_by"},
        {"id": "binding", "from": "Plan", "to": "Gate", "relation": "supported_by"}
      ]
    },
    {
      "id": "claims",
      "title": "Document limit",
      "description": "A single oversized read cannot distinguish the two designs. Keep the payload fixed and change its delivery.",
      "size": "fit",
      "layout": {"kind": "assurance_case"},
      "nodes": [
        {"id": "Claim", "label": "Both reads enforce one limit", "focal": true, "data": {"kind": "goal", "statement": "The reader applies the same document limit to both input schedules.", "status": "not_run"}},
        {"id": "Harness", "label": "The harness controls read sizes", "data": {"kind": "assumption", "statement": "The fixture harness can force and observe the split at the reader boundary without an intervening buffer merging the reads."}},
        {"id": "Control", "label": "Valid inputs still pass", "data": {"kind": "goal", "statement": "The reader accepts valid documents of 1,023 and 1,024 bytes. Rejecting everything would fail these controls.", "status": "not_run", "undeveloped": true}},
        {"id": "Refusal", "label": "Byte 1,025 triggers refusal", "data": {"kind": "goal", "statement": "One read of 1,025 bytes and two reads of 1,024 and 1 byte yield the same documented refusal and name the limit parameter.", "status": "not_run", "undeveloped": true}},
        {"id": "Reset", "label": "The counter could reset", "data": {"kind": "goal", "statement": "If each read starts a new count, both chunks fit and the reader accepts an oversized document.", "status": "unknown", "undeveloped": true}}
      ],
      "edges": [
        {"id": "boundary", "from": "Claim", "to": "Harness", "relation": "in_context_of"},
        {"id": "control", "from": "Claim", "to": "Control", "relation": "supported_by"},
        {"id": "refusal", "from": "Claim", "to": "Refusal", "relation": "supported_by"},
        {"id": "defeater", "from": "Reset", "to": "Refusal", "relation": "challenges"}
      ]
    },
    {
      "id": "transform-and-graph",
      "title": "Check scope",
      "description": "Follow the byte unit from the requirement to the test and the shared reader to its callers.",
      "size": "fit",
      "layout": {"kind": "assurance_case"},
      "nodes": [
        {"id": "Impact", "label": "Checks reach both callers", "focal": true, "data": {"kind": "goal", "statement": "The derived checks exercise both callers of the shared reader on the selected runner cells.", "status": "not_run"}},
        {"id": "Spec", "label": "ReGen preserves the unit", "data": {"kind": "goal", "statement": "The imported requirement and generated test table preserve the raw byte count, split point and expected refusal.", "status": "not_run", "undeveloped": true}},
        {"id": "Graph", "label": "Workflow finds both paths", "data": {"kind": "goal", "statement": "The current repository graph links the reader to the CLI and MCP callers, their checks and the invariant about cumulative bytes.", "status": "not_run", "undeveloped": true}},
        {"id": "Cells", "label": "Runner cells use the fixtures", "data": {"kind": "goal", "statement": "The selected cells run each caller against the bound fixtures with the same configured limit.", "status": "not_run", "undeveloped": true}}
      ],
      "edges": [
        {"id": "unit", "from": "Impact", "to": "Spec", "relation": "supported_by"},
        {"id": "paths", "from": "Impact", "to": "Graph", "relation": "supported_by"},
        {"id": "runs", "from": "Impact", "to": "Cells", "relation": "supported_by"}
      ]
    },
    {
      "id": "offline-gate",
      "title": "Offline gate",
      "description": "A changed reader or stale review breaks the link between the observations and the proposed delivery.",
      "size": "fit",
      "layout": {"kind": "assurance_case"},
      "nodes": [
        {"id": "Gate", "label": "Evidence matches the delivery", "focal": true, "data": {"kind": "goal", "statement": "The handoff binds the observations and review to the reader revision under examination.", "status": "not_run"}},
        {"id": "Owner", "label": "Human decisions", "data": {"kind": "context", "statement": "The domain owner judges residual risk. The owner separately authorizes each release operation or named batch under AoU-5."}},
        {"id": "Bundle", "label": "Workflow binds the originals", "data": {"kind": "goal", "statement": "One flat inventory identifies the bundle, policy lock, case, graph, trace counts, transformation and runner records, results and independent review.", "status": "not_run", "undeveloped": true}},
        {"id": "Exam", "label": "CERT checks frozen bytes", "data": {"kind": "goal", "statement": "The offline examiner checks the selected bindings and graph freshness without invoking any producer.", "status": "not_run", "undeveloped": true}}
      ],
      "edges": [
        {"id": "authority", "from": "Gate", "to": "Owner", "relation": "in_context_of"},
        {"id": "originals", "from": "Gate", "to": "Bundle", "relation": "supported_by"},
        {"id": "examination", "from": "Gate", "to": "Exam", "relation": "supported_by"}
      ]
    }
  ]
}
```

## Define the observation before dispatch

Use `critx-workflow gsn` to update the [[gsn-argument|GSN argument]] for `REQ-READER-1`. The proposed reader counts raw bytes across one document before decoding. The test harness must observe the actual read sizes because buffering could merge the two chunks (CX-ADD-CLAIM-FIRST).

Freeze these examples as `critx.plan/1` criteria for the CLI and MCP callers. Hold the configured limit at 1,024 bytes and use otherwise valid documents.

| Bytes at the reader | Expected observation | Fault exposed |
| --- | --- | --- |
| 1,023 in one read | Accept the document | Refusal below the limit |
| 1,024 in one read | Accept the document | Off-by-one refusal |
| 1,025 in one read | Return the documented refusal and name the limit parameter | Missing size check |
| 1,024 followed by 1 | Return the same refusal for the same document | Counter reset between reads |

Use `critx-workflow gsn challenge` to record the reset as a counter-goal (CX-ADD-CHALLENGE). If the reader accepts the split input, inspect where the counter resets, revise the design and repeat the checks. If the harness reports only one read, repair the fixture and leave the split-read goal `undeveloped: true`. Passing examples support [V2](assurance.md#verification-strength) only for the schedules observed.

## Find the callers and test the design

The parser, both callers and the runner configuration can each change the outcome. Keep the requirement, fixture and topology tied to their sources as you follow the change through the repository.

1. Convert the specification's CSV fixture table to JSON Lines with `regen convert` (CX-ADD-TRANSFORM); expect a deterministic output record for every fixture row.
2. Follow the byte unit and split point to their source spans with `regen trace`, and check `regen measure` or `regen roundtrip` for lost conditions; if a constraint drops, repair the mapping and regenerate the fixtures.
3. Inspect the reader boundary with `regen diagram` and the linked claims with `regen gsn` so the visual views match the updated requirement scope.
4. Stage the runner topology through ReGen with `critx-workflow infra setup`, and verify the staged infrastructure bundle offline with `critx-workflow infra verify` before assigning fixtures (CX-ADD-SEPARATION).
5. Record the cumulative-byte invariant with the [[agent|agent]] using `critx-workflow repo-graph forge annotate` in `.critx/repo-graph.forge.json`: the count resets only when a new document starts.
6. Build the [[repository-graph|repository graph]] with `critx-workflow repo-graph build`, then query `critx-workflow repo-graph impact --changed src/reader.rs` (CX-ADD-GRAPH-IMPACT). Expect both callers, their tests and the affected claim; if a link is missing, include the unresolved scope and repair the trace.
7. Run `critx-workflow work --work-id WORK --critic` for lifecycle-admitted plan criticism and obtain an approving `critx.critic-verdict/1` for the exact plan revision before dispatching a worker in its own worktree (AoU-4). For supplementary cross-family challenge briefs outside lifecycle admission, dispatch an isolated read-only [[critic|critic]] with `critx-workflow delegate run`.
8. After implementation, run `critx-workflow repo-graph check`. A stale note stops handoff; review the invariant against the new bytes, rebind it with `critx-workflow repo-graph forge verify-note`, rebuild the graph and rerun the impact and freshness checks.
9. Run the selected checks and bind each result to the tested reader and fixtures. Have an independent [[reviewer|reviewer]] inspect the delivered bytes and observed read sizes; if the review uncovers a new input path, reopen the claim and repeat the impact query for that path.

## Examine the handoff offline

For a candidate or release, freeze the delivery after review. Confirm that the consumer provides the [required checks and reader](../GAPS.md) before relying on the result (CX-ADD-BUNDLE-GATE).

1. Run `critx-workflow add check` against the current delivery. Reconcile the requirement trace counts with both callers and their results. Reopen the affected goal if either caller lacks a result.
2. Use `critx-workflow add bundle` to package the handoff. Check that the flat [[inventory|inventory]] (`critx.inventory/1`) binds the bundle, `critx-guidelines.lock`, argument, graph, trace counts, transformation receipts, infrastructure bindings, results and review records. Keep `domain_acceptance` and `release_authorized` false.
3. Examine the frozen entry offline with `critx-cert verify --reader critx.add-bundle/1 --input inventory.json add-bundle.json`. A missing reader leaves the bundle unexamined, and any digest or gate mismatch returns the delivery to Workflow without invoking a producer.

Scale this loop to the active [work profile and risk floor](work-modes.md#classify-the-change): `add-bundle` reports affected goals during development and gates candidate and release handoffs under the [activity table](assurance.md#activities-by-release-type). Passing bundle examination never grants Domain Acceptance or [AoU-5 release authorization](../policies/release.md#release-authorization), which remain separate decisions by the accountable [[owner|owner]].

## Rules

```regen-include
rules-add
```
