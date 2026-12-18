# Assurance and verification strategy

A source file can match its pin and still be missing from a release archive. Tie each [[claim|claim]] to [[evidence|evidence]] about the artifact it names.

## Worked case: did the archive keep both files?

Suppose you package the [Microsoft Rust guidelines](#doc-diagram-1-view-sources-node-Text) and their [MIT license](#doc-diagram-1-view-sources-node-License) in a source archive. The [policy index](../guidelines.json) names both files and pins the guidelines by digest. The [archive comparison](#doc-diagram-1-view-archive) remains open: this example supplies no archive or comparison result.

```regen-diagram
{
  "format": "regen.diagram/1",
  "id": "source-archive",
  "title": "Source archive",
  "description": "A worked argument in Goal Structuring Notation (GSN). Only the reference files are bound.",
  "root": "case",
  "views": [
    {
      "id": "case",
      "title": "Source archive",
      "description": "Open the source branch for the two reference files or the archive branch for the missing checks.",
      "size": "fit",
      "layout": {"kind": "assurance_case"},
      "nodes": [
        {"id": "Pair", "label": "The archive preserves both files", "focal": true, "data": {"kind": "goal", "statement": "The source archive contains the Microsoft Rust guidelines and their MIT license at the expected paths, byte for byte.", "status": "in_progress"}},
        {"id": "Scope", "label": "Two upstream files", "data": {"kind": "context", "statement": "Only the two upstream files named in guidelines.json are in scope. The generated guide is a separate artifact."}},
        {"id": "Split", "label": "Separate source identity from delivery", "data": {"kind": "strategy", "statement": "Identify the reference files first, then compare the archive entries against those references.", "status": "in_progress"}},
        {"id": "Source", "label": "Both reference files are known", "child": "sources", "data": {"kind": "goal", "statement": "A path and a SHA-256 digest identify each reference file.", "status": "supported"}},
        {"id": "Archive", "label": "Both archive entries match", "child": "archive", "data": {"kind": "goal", "statement": "The archive has one entry at each expected path and both entries match the reference bytes.", "status": "not_run"}}
      ],
      "edges": [
        {"id": "scope", "from": "Pair", "to": "Scope", "relation": "in_context_of"},
        {"id": "approach", "from": "Pair", "to": "Split", "relation": "supported_by"},
        {"id": "inputs", "from": "Split", "to": "Source", "relation": "supported_by"},
        {"id": "output", "from": "Split", "to": "Archive", "relation": "supported_by"}
      ]
    },
    {
      "id": "sources",
      "title": "Reference files",
      "description": "These design records identify the expected contents independently of any packaging run.",
      "size": "fit",
      "layout": {"kind": "assurance_case"},
      "nodes": [
        {"id": "Source", "label": "Both reference files are known", "focal": true, "data": {"kind": "goal", "statement": "A path and a SHA-256 digest identify each reference file.", "status": "supported"}},
        {"id": "Text", "label": "Pinned Rust guidelines", "data": {"kind": "solution", "statement": "The path and SHA-256 digest identify the local copy of the Microsoft Pragmatic Rust Guidelines.", "status": "supported", "evidence": {"path": "upstream/microsoft-pragmatic-rust-guidelines.txt", "sha256": "e69533b0541a5d185ad9d8304f5eb5cf4b033135b7046f89c499b6126dced3b6", "kind": "design", "class": "design_record"}}},
        {"id": "License", "label": "Microsoft MIT license", "data": {"kind": "solution", "statement": "The accompanying MIT license names Microsoft Corporation as the copyright holder.", "status": "supported", "evidence": {"path": "upstream/LICENSE-MIT-microsoft.txt", "sha256": "7df20dcdf9197e9945c14858d41c60f11b52b93e5b69e2b63416b874d598d322", "kind": "design", "class": "design_record"}}}
      ],
      "edges": [
        {"id": "rules", "from": "Source", "to": "Text", "relation": "supported_by"},
        {"id": "notice", "from": "Source", "to": "License", "relation": "supported_by"}
      ],
      "notes": [
        "[upstream/microsoft-pragmatic-rust-guidelines.txt](../assets/source/upstream/microsoft-pragmatic-rust-guidelines.txt.txt)",
        "[upstream/LICENSE-MIT-microsoft.txt](../assets/source/upstream/LICENSE-MIT-microsoft.txt.txt)"
      ]
    },
    {
      "id": "archive",
      "title": "Archive checks",
      "description": "Neither check has run. A result would need to identify the exact archive examined.",
      "size": "fit",
      "layout": {"kind": "assurance_case"},
      "nodes": [
        {"id": "Archive", "label": "Both archive entries match", "focal": true, "data": {"kind": "goal", "statement": "The archive has one entry at each expected path and both entries match the reference bytes.", "status": "not_run"}},
        {"id": "Reader", "label": "The reader exposes duplicates", "data": {"kind": "assumption", "statement": "The archive reader lists every entry before extraction. A reader that silently overwrites duplicate paths could hide a second copy."}},
        {"id": "Paths", "label": "Each path occurs once", "data": {"kind": "goal", "statement": "Each reference path occurs exactly once in the archive listing. A missing license or a duplicate path fails this check.", "status": "not_run", "undeveloped": true}},
        {"id": "Bytes", "label": "Both contents match", "data": {"kind": "goal", "statement": "The SHA-256 of each decompressed file matches its source digest. Even a change in line endings fails this check.", "status": "not_run", "undeveloped": true}}
      ],
      "edges": [
        {"id": "listing", "from": "Archive", "to": "Reader", "relation": "in_context_of"},
        {"id": "presence", "from": "Archive", "to": "Paths", "relation": "supported_by"},
        {"id": "contents", "from": "Archive", "to": "Bytes", "relation": "supported_by"}
      ]
    }
  ]
}
```

## The release argument

Use [[gsn-argument|Goal Structuring Notation (GSN)]] to organize shipped safety and security claims in [one central argument](use-case.md). Routine changes run the affected checks without requiring a new argument.

Give each product a module with one top goal per release: the product is acceptably safe and secure for its intended use under the stated [[assumption-of-use|assumptions of use]]. Keep cross-product claims at release level. Break each goal down by fault or threat, naming the asset, trust boundary, consequence, and control. For example, a runner controller that credits stale results could report untested code as verified. Check both the matching case and the controller's response to a changed input.

Link each activity to the claim it checks. Each [[solution|solution]] cites typed evidence for the exact inputs, including source and dependency digests, tools, flags, features, and targets that affect the result. Show the method's [[verification-strength|verification strength]], freshness, and covered source digest. Record objections as counter-goals and leave goals without support undeveloped.

Render the argument with ReGen. Pair the diagram with a [keyboard-navigable text view](documentation.md#documentation-guidelines) that exposes the same claims, relationships, status, and evidence on a phone or desktop. Use one plain sentence per claim and link domain terms to the shared glossary. ReGen rejects unknown explicit references; review unmarked terms separately.

At release, bind the argument to the delivery and map shipped artifact digests to their build inputs and evidence. Examination checks case structure and the supplied bindings without running the checks or judging the claims. The owner judges reserved residual-risk criteria separately from [release authorization](../policies/release.md).

## Methods by what they demonstrate

| Demonstrates | Method | Runs in |
| --- | --- | --- |
| Behavior matches the specification | Specification-derived tests with nextest; ReGen round-trip measurements for transformations | When the relevant behavior changes |
| No panic, overflow, or out-of-bounds access in a stated kernel domain | Kani assertions paired with lints flagging risky code | As selected by the activity table |
| Undefined behavior detected on exercised paths | Miri on allowlisted crates (`unsafe` is forbidden by default; account for `unsafe` dependencies and foreign code as residual risk) | Changed allowlisted code in development; shipped allowlisted crates for a candidate or release |
| Robustness against untrusted input | Tests at every configured limit, property-based tests, and fuzzing | Affected input checks; fuzz scope and budget follow the release column |
| Protocol and refinement properties | Lean model paired with a separate mechanical agreement check against the Rust kernel | When the model, kernel, or agreement program changes; all shipped models for a candidate or release |
| Platform behavior | [[platform-cell|Native cells]] on Linux, Windows, and macOS | Affected products in development; shipped configurations for a candidate or release |
| Design conformance | Independent review of the exact delivered bytes, binding the reviewed digest, route, findings, and dispositions (a planning verdict does not count) | As required by profile, risk class, and release column |

## Verification strength

Name the property, input domain, targets, and required method for each claim. Verification strengths distinguish methods rather than scores. A thorough example suite cannot satisfy a bounded proof requirement, and unknown coverage never closes a claim.

```regen-include
verification-levels
```

## How methods work together

- Pair each [bounded or tied model proof](#verification-strength) with a complementary method. Native cells exercise platforms the proof abstracts away. Fuzzing can probe beyond a Kani [[bound|bound]].
- Match assumptions to production scope. Derive a Kani harness's unwinding bound from its input domain and check that every production entry path respects that domain. A Lean proof earns Rust credit only where [mechanical agreement is exhaustive](verification.md#rules). A review covers only the scope and bytes it names.
- Report [stale results](verification.md#rules) as stale. A stale proof earns no credit at a lower strength, and 100% line coverage does not turn example tests into systematic tests.
- Reach for property-based tests whenever an invariant states the specification more directly than examples do, such as round trips, canonical forms, and ordering guarantees.

## Coverage as a metric

Report four coverages side by side and explain every gap directly in the argument:

- Line and branch coverage via `cargo llvm-cov nextest`, [reported without a standalone gate or threshold](rollout.md#guideline-decisions)
- Claim coverage: GSN goals backed by current, passing evidence
- Platform coverage: green catalog cells per supported target
- Transformation coverage: ReGen elements carried without loss

Fix each denominator before running when claiming completeness. Report skipped, unknown, deferred, and lost items separately instead of counting them as passes, and name the instrumentation while explaining gaps directly rather than hiding behind a percentage target.

## Activities by release type

[[risk-class|Risk class]] governs plan criticism and independent delivered review. [[rigor|Rigor]] sets what completeness you can claim: `exploratory`, `scope_limited`, and `prototype` report observed cases; `engineered` requires a declared population and pass condition; `release_grade` and `critical` also reconcile every declared target and required output. [[release-type|Release type]] selects the obligations, scope, and freshness rules below. None of these settings substitutes for a claim's verification strength or authorizes a release.

Check IDs below name entries in the trusted catalog rather than runnable commands or receipts; inspect [check gaps](../GAPS.md) for current availability. For `required` activities, missing, failed, or stale evidence stays unmet unless an authorized planning deferral moves the activity; `optional` activities run when available and report absence as unexamined without refusing work; `report_only` activities display results without gating.

Report every missing required check by ID. An empty affected scope needs no run and earns no test claim. Editing a chapter or documentation page selects the affected documentation checks even under `quick`; by contrast, a spec-free `quick` edit requires no trace check because its `affected_requirements` scope is empty even if the trace graph links changed code to existing requirements. `change`, `mission`, and `release` select the trace check for their declared requirement scope. At candidate, record a planning deferral for any undeveloped goal; at release, every shipped claim requires current evidence at its stated strength.

Apply the [fuzzing budgets](rollout.md#guideline-decisions): about 60 seconds per changed fuzz target in development and 3,600 seconds per parser target for a candidate or release. Record corpus digests, retain crash inputs, and treat any incomplete campaign as failing.

```regen-include
verification-activities
```

## Incremental by default

Use [change impact](documentation.md#traceability) to select checks and the [verification rules](verification.md#rules) to decide which results you can reuse:

- Scope local and CI runs with nextest filtersets for affected crates, Kani for affected harnesses, and catalog selection for affected product cells, counting any multi-unit cell once.
- Reuse a passing result only when the acceptance predicate, property, domain, targets, methods, and every verifier input match by logical key and digest, including transitive and generated sources, resolved dependencies and lockfiles, tool versions, features, flags, target, effective profile, and tailoring.
- Compare the locked normative `policy_sha256` when checking policy drift: a chapter edit changes `inventory_sha256` without altering `policy_sha256`, so unrelated tests and proofs stay valid. Without a lock, treat any guidelines commit change as a policy change.
- Rerun affected checks whenever inputs change, impact is unknown, or a row requires `fresh_on_release_commit`; an unchanged tree at a new commit does not satisfy `fresh_on_release_commit`, and a prior delivery result never covers late edits to reviewed bytes or bindings.
- Retain every applicable attempt: a failed test or policy check followed by a pass on identical inputs remains unmet, whereas a verified pass can recover a settled infrastructure interruption. Judge fixes on their new inputs while keeping the failed attempts on record.
