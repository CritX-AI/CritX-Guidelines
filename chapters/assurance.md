# Assurance and verification strategy

Tie each [[claim|claim]] to [[evidence|evidence]] for the exact artifact, configuration and target it covers. For dependable tools, trace the specified behavior through the implementation to its checks. For safety-critical systems, also connect each safety requirement to the hazard it controls, the operating assumptions and the remaining system-level checks. A proof about a function covers only its part of that argument.

## Bind evidence across projects

The [project engagement mode](work-modes.md#choose-a-project-engagement-mode) determines where CritX Workflow reads the policy and records its work. The property, target and required method determine which results the claim needs.

| Mode | Basis for the comparison | What to keep visible |
| --- | --- | --- |
| `greenfield` | The first committed policy lock, catalog mappings, proof pins and lint baselines | Expected tests and proof obligations for each build configuration |
| `migrated` | The established CI suite, its discovery manifest and the SARIF baseline for each target | Differences in case IDs, outcomes and finding sites, plus activities still outside the migration |
| `external_overlay` | The target revision and file digests paired with the policy, catalog and recipe in the [[external-overlay|external overlay]] | Which inputs came from the target and which came from the overlay, including external harnesses and stubs |

Use `critx-workflow work` to select scope and `critx-workflow run` to dispatch the catalog checks. Keep the original reports alongside derived views in the frozen [[inventory|inventory]]. Link the result to the matching requirement and GSN goal. A [[verification-recipe|verification recipe]] describes how to repeat a check. Keep its [independent replay result](verification.md#offline-examination-and-independent-replay) separate from the offline examination of the first attempt.

### Map existing reports

Select the ReGen mapping for the producer's report format in the trusted catalog. Record its version, the original and mapped digests and any omitted fields (CX-ADD-TRANSFORM). The following mapping names identify the required conversion. Check [availability](../GAPS.md) for the installed tools.

| ReGen mapping | Compare | Unresolved evidence |
| --- | --- | --- |
| `ctest-xml` | Test IDs and outcomes in JUnit against `critx.test-discovery/1` for the same configuration | Missing, duplicate, skipped or unexpected cases |
| `cppcheck-xml`, `clang-tidy` | Rule and site identities in SARIF against the matching `lint-ratchet` baseline | New sites, lost identities or findings absent only because the scan scope changed |
| `cbmc-json`, `kani-json` | Harness and property IDs, reachability, unwinding and outcomes against the planned obligations | Unreachable properties, insufficient bounds, incomplete runs or omitted results |

Use native nextest discovery and JUnit directly when available. Preserve original proof reports with the `critx-proof-receipt/1` record. A mapping that loses an outcome cannot support a claim about that outcome.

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

When a claim changes, use Foundation's [assurance-driven design](https://critx.ai/foundation/assurance-driven-design/) model to challenge its assumptions and apply the [`CX-ADD-*` handoff rules](assurance-driven-design.md) to the affected scope.

Give each product a module with one top goal per release: the product is acceptably safe and secure for its intended use under the stated [[assumption-of-use|assumptions of use]]. Keep cross-product claims at release level. Break each goal down by fault or threat, naming the asset, trust boundary, consequence, and control. For example, a runner controller that credits stale results could report untested code as verified. Check both the matching case and the controller's response to a changed input.

Link each activity to the claim it checks. Each [[solution|solution]] cites typed evidence for the exact inputs, including source and dependency digests, tools, flags, features, and targets that affect the result. Show the method's [[verification-strength|verification strength]], freshness, and covered source digest. Record objections as counter-goals and leave goals without support undeveloped.

Render the argument with ReGen. Pair the diagram with a [keyboard-navigable text view](documentation.md#documentation-guidelines) that exposes the same claims, relationships, status, and evidence on a phone or desktop. Use one plain sentence per claim and link domain terms to the shared glossary. ReGen rejects unknown explicit references; review unmarked terms separately.

At release, bind the argument to the delivery and map shipped artifact digests to their build inputs and evidence. Offline examination verifies case structure and supplied bindings without rerunning producers or judging claims; the owner judges reserved residual-risk criteria separately from [release authorization](../policies/release.md).

## Verification strength

Name the property, input domain, targets and required method for each claim. Each strength identifies a distinct method. A thorough example suite cannot satisfy a bounded proof requirement, and unknown coverage leaves the claim open.

```regen-include
verification-levels
```

### Complementary methods across tiers

The verification strength fixes the method for a claim. [Target measurements and instrumentation equivalence](verification.md#check-the-execution-environment-and-probe-effects) establish which observations apply to the shipped binary in its operating environment.

```regen-diagram
{
  "format": "regen.diagram/1",
  "id": "bounded-evidence",
  "title": "Evidence for a release claim",
  "description": "Choose the required strength per claim. Measurements and probe checks constrain which executions the evidence covers.",
  "root": "evidence",
  "views": [{
    "id": "evidence",
    "title": "Evidence and examination",
    "description": "CERT examines supplied records offline. The owner judges Domain Acceptance.",
    "size": "fit",
    "layout": {"kind": "architecture", "direction": "right"},
    "nodes": [
      {"id": "V1", "label": "V1 Independent review", "description": "Compare the design with the applicable rules.", "data": {"kind": "component", "role": "input"}},
      {"id": "V2", "label": "V2 Example tests", "description": "Reconcile discovered cases with observed outcomes.", "data": {"kind": "component", "role": "input"}},
      {"id": "V3", "label": "V3 Systematic tests", "technical": "Static analysis", "description": "Check the declared input classes and targets with tests and supporting analysis.", "data": {"kind": "component", "role": "input"}},
      {"id": "V4", "label": "V4 Bounded model checking", "technical": "Kani, CBMC", "description": "Retain the harness bounds and evidence that the checked properties were reachable.", "data": {"kind": "component", "role": "input"}},
      {"id": "V5", "label": "V5 Deduction or tied model", "technical": "Frama-C WP, SMT, Lean", "description": "Record the proved contract or the domain of exhaustive agreement with production code.", "data": {"kind": "component", "role": "input"}},
      {"id": "target", "label": "Target measurements", "technical": "CX-VERIFY-TARGET", "description": "Compare the observed environment with the one the claim requires.", "data": {"kind": "component", "role": "external"}},
      {"id": "probes", "label": "Instrumentation equivalence", "technical": "CX-VERIFY-EQUIV", "description": "Check whether the run represents the shipped binary for these stimuli.", "data": {"kind": "component", "role": "external"}},
      {"id": "inventory", "label": "Sealed inventory", "technical": "critx.inventory/1", "description": "Identify each original by logical key, length and digest.", "focal": true, "data": {"kind": "component", "role": "store"}},
      {"id": "cert", "label": "Offline CERT examination", "technical": "No Domain Acceptance", "description": "Report findings for the records examined. Domain Acceptance remains a human decision.", "data": {"kind": "component"}}
    ],
    "edges": [
      {"id": "judgments", "from": "V1", "to": "inventory"},
      {"id": "cases", "from": "V2", "to": "inventory"},
      {"id": "classes", "from": "V3", "to": "inventory"},
      {"id": "bounds", "from": "V4", "to": "inventory"},
      {"id": "hypotheses", "from": "V5", "to": "inventory"},
      {"id": "samples", "from": "target", "to": "inventory"},
      {"id": "pairs", "from": "probes", "to": "inventory"},
      {"id": "originals", "from": "inventory", "to": "cert"}
    ]
  }]
}
```

- Pair every `V4` or `V5` proof with [native platform cells](platforms.md) and parser fuzzing or property tests that probe beyond the proof domain.
- Check production callers against Kani or CBMC harness bounds, contract preconditions and the [domain of model agreement](verification.md#check-the-limits-of-a-proof). Exercise rejection paths and cross-language calls on the target.
- Report stale results at their original strength with their freshness status (CX-VERIFY-FRESH). Use property tests for round trips, canonical forms and ordering invariants.

## Coverage as a metric

Report four coverages side by side and explain every gap directly in the argument:

- Line and branch coverage from the target's instrumentation, such as gcov or LLVM coverage for C and C++ and `cargo llvm-cov nextest` for Rust, [reported without a standalone threshold](rollout.md#guideline-decisions)
- Claim coverage: GSN goals backed by current, passing evidence
- Platform coverage: green catalog cells per supported target
- Transformation coverage: ReGen elements carried without loss

Fix each denominator before running when claiming completeness. Report skipped, unknown, deferred, and lost items separately instead of counting them as passes, and name the instrumentation while explaining gaps directly rather than hiding behind a percentage target.

## Activities by release type

Use the [work mode settings](work-modes.md#select-a-work-profile) to identify the applicable scope. The table gives the required activities and freshness for `development`, `candidate` and `release`. Check IDs refer to entries in the trusted catalog. See [check gaps](../GAPS.md) for current availability.

Keep language-specific checks distinct. For C and C++ claims, map the selected tests, analysis and proofs to their own catalog entries with the required targets and freshness. A CBMC result cannot satisfy a required `kani` check, and agreement with C++ cannot establish `lean-rust-agreement` for a Rust kernel.

Missing, failed or stale results leave a `required` activity unmet. At `candidate`, a `J-DEFERRED` planning record can move an activity. Record its scope, reason, owner authorization reference, target release and reopening trigger. A [[deferral|deferral]] supplies no claim support. Every shipped claim needs current evidence at its stated strength for `release`.

Run `optional` activities when available and report absence as unexamined without refusing work. Show `report_only` results without gating the decision.

Report every missing required check by ID. An empty affected scope needs no run and earns no test claim: editing a chapter selects the affected documentation checks even under `quick`, whereas a spec-free `quick` edit requires no trace check because `affected_requirements` is empty. `change`, `mission`, and `release` select trace verification for their declared requirement scope, and parser fuzzing follows the [recorded budgets](rollout.md#guideline-decisions) (roughly 60 seconds per changed target in development and 3,600 seconds per parser target for a candidate or release, retaining corpus digests and crash inputs).

```regen-include
verification-activities
```

## Incremental by default

Use [change impact](documentation.md#traceability) to select checks and the [verification rules](verification.md#rules) to decide which results you can reuse:

- Select affected tests with CTest filters, Make targets or nextest filtersets. Include affected CBMC and Kani harnesses, contracts and model agreement checks. Count each selected product cell once.
- Reuse a passing result only when the acceptance predicate, property, domain, targets, methods, and every verifier input match by logical key and digest, including transitive and generated sources, resolved dependencies and lockfiles, tool versions, features, flags, target, effective profile, and tailoring.
- Compare the locked normative `policy_sha256` when checking policy drift: a chapter edit changes `inventory_sha256` without altering `policy_sha256`, so unrelated tests and proofs stay valid. Without a lock, treat any guidelines commit change as a policy change.
- Rerun affected checks whenever inputs change, impact is unknown, or a row requires `fresh_on_release_commit`; an unchanged tree at a new commit does not satisfy `fresh_on_release_commit`, and a prior delivery result never covers late edits to reviewed bytes or bindings.
- Retain every applicable attempt: a failed test or policy check followed by a pass on identical inputs remains unmet, whereas a verified pass can recover a settled infrastructure interruption. Judge fixes on their new inputs while keeping the failed attempts on record.
