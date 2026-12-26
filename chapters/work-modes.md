# Work modes and default tailoring

Choose where CritX can store policy and run checks, then select the smallest [[work-profile|work profile]] that covers the change and its risks. All three project engagement modes use the same [verification routes for C, C++ and Rust](verification.md#verification-routes-by-language) and the same risk floors.

## Choose a project engagement mode

### Tailored new project (`greenfield`)

Start with the supported targets, build configurations and failures the project must rule out. Commit `critx-guidelines.lock`, the `.critx/` catalog mappings, lint baselines and `proof-tools.toml` in the initial commit. Map each applicable check to its tools, inputs and expected reports. Start new components with empty violation baselines and apply the [workspace lints](rust.md#lint-baseline) to Cargo members.

### Existing project (`migrated`)

Keep the existing CMake/CTest, Make or Cargo jobs running. Map one suite at a time into the CritX Workflow catalog. Capture the expected test IDs in `critx.test-discovery/1` before execution, or retain native nextest discovery. Compare those IDs with the [mapped reports](assurance.md#map-existing-reports) alongside current CI before expanding the scope.

Use the existing SARIF findings as the `lint-ratchet` baseline for each target and configuration. Reject new sites and remove fixed ones. Keep uncovered activities visible during migration. A candidate can carry a scoped `J-DEFERRED` entry under the [release activity rules](assurance.md#activities-by-release-type). A proposed [[deferral|deferral]] leaves the activity outstanding until the planning record covers it.

### Zero-footprint external overlay (`external_overlay`)

Use an [[external-overlay|external overlay]] for an upstream, supplier or frozen project whose checkout and environment must remain unchanged. Point `critx-workflow --root` at a separate directory. Keep `critx-guidelines.lock`, the `.critx/` catalog, baselines, `proof-tools.toml`, the [[verification-recipe|verification recipe]] (`critx.verification-recipe/1`) and `.critx/work/` records there.

Bind the target revision and exact source bytes in an [[inventory|inventory]]. Stage those inputs in an isolated checkout. Direct build products, caches, temporary files, reports and process settings to the isolated run. Leave the target free of generated files, hooks, tool installations and environment changes. If a build writes into its source tree, run it on the staged copy and account for generated inputs there (CX-TEST-HERMETIC, CX-TEST-CLOSURE).

### Assumptions in every mode

The [assumptions of use](use-case.md#assumptions-of-use) apply to the project and any overlay. Use the trusted host and toolchains (AoU-1), select only enrolled remote runners (AoU-2) and build offline from pinned inputs (AoU-3). Keep one writer per tree and local state (AoU-4). Keep work private under the [release policy](../policies/release.md) (AoU-5).

AoU-6 excludes a local adversary. Treat supplied files as bounded data and refuse malformed or oversized inputs (CX-RUST-REFUSE, CX-RUST-BOUNDS). Only the user or a trusted plan can select supplied code to execute. The checkout and its reports cannot select tools, readers or policy.

## Select a work profile

The [policy index](../guidelines.json) defines four profiles in `critx.profile/1` format. Select one by `name@version`. An explicit selection overrides `quick@1.0.0`, the default, but cannot lower the repository's risk floors.

```regen-diagram
{
  "format": "regen.diagram/1",
  "id": "profile-selection",
  "title": "Work profiles and release authority",
  "description": "Select a default profile for the scope. Independent review applies at both higher risk floors.",
  "root": "scope",
  "views": [{
    "id": "scope",
    "title": "Profile by risk and scope",
    "description": "Plan consequential or severe work even when the change starts with a spec. Release preparation is always severe.",
    "size": "fit",
    "layout": {"kind": "flowchart", "direction": "down"},
    "nodes": [
      {"id": "risk", "label": "Highest risk floor", "description": "Compare the profile, trusted path rules, tool effects and actual consequences.", "data": {"kind": "start"}},
      {"id": "scope", "label": "Scope?", "description": "Use the release path for a candidate or release. Plan other work at either higher floor.", "data": {"kind": "decision"}},
      {"id": "spec", "label": "Has a spec?", "data": {"kind": "decision"}},
      {"id": "quick", "label": "quick@1.0.0", "description": "Run the affected checks without authoring lifecycle records.", "data": {"kind": "end"}},
      {"id": "change", "label": "change@1.0.0", "description": "Trace the requirements to implementation and checks.", "data": {"kind": "end"}},
      {"id": "mission", "label": "mission@1.0.0", "technical": "consequential or severe", "description": "Arrange independent plan criticism and review of the delivered change.", "data": {"kind": "end"}},
      {"id": "prepare", "label": "release@1.0.0", "technical": "severe", "description": "Prepare the candidate with a checked argument and explicit residual risks.", "data": {"kind": "step"}},
      {"id": "promote", "label": "Promote candidate to release", "description": "Satisfy the release column for the exact delivery, including freshness requirements.", "data": {"kind": "step"}},
      {"id": "owner", "label": "AoU-5 owner authorization", "description": "Only the owner can authorize publication of the reviewed bytes to the named destination.", "data": {"kind": "end"}}
    ],
    "edges": [
      {"id": "classify", "from": "risk", "to": "scope"},
      {"id": "routine", "from": "scope", "to": "spec", "label": "routine"},
      {"id": "unplanned", "from": "spec", "to": "quick", "label": "no"},
      {"id": "specified", "from": "spec", "to": "change", "label": "yes"},
      {"id": "plan", "from": "scope", "to": "mission", "label": "planned"},
      {"id": "ship", "from": "scope", "to": "prepare", "label": "release"},
      {"id": "candidate", "from": "prepare", "to": "promote"},
      {"id": "permission", "from": "promote", "to": "owner", "label": "request"}
    ]
  }]
}
```

- `quick`: reversible edits such as typos or local refactors that need no spec. Run only the affected checks and author no lifecycle record.
- `change`: feature or bug-fix work backed by a spec. Keep the spec in git, import its requirements with ReGen, run affected checks, and trace each requirement to code and verification. Add a plan for consequential, severe or owner-judged scope.
- `mission`: work needing a frozen plan and independent criticism before dispatch. Have the delivered change reviewed independently because the [[critic-verdict|critic verdict]] covers only the plan; record dependencies and recovery where they affect the outcome, and opt into durable execution only when recovery or coordination benefits.
- `release`: prepare a candidate, then promote under the release column before requesting release authorization. Maintain the central [[gsn-argument|GSN argument]] and satisfy the required [activities by release type](assurance.md); a combined release also uses a [[release-train|release train]], whereas a single product does not.

Four orthogonal settings control proportionate verification without conflating scope, rigor, or authority:

| Setting | What it determines |
| --- | --- |
| [[risk-class|Risk class]] | `routine`, `consequential`, or `severe`: which scope requires independent plan criticism and review of the delivery. |
| [[rigor|Rigor]] | `exploratory`, `scope_limited`, and `prototype` report observed cases; `engineered` requires a declared population and pass condition to claim completeness; `release_grade` and `critical` also reconcile every declared target and required output. |
| [[release-type|Release type]] | `development` (including prerelease), `candidate`, or `release`: which activities apply, their scope, and how fresh their results must be. |
| [[verification-strength|Verification strength]] | The evidence method required for a specific claim: a development kernel may require `V4`, while independent review suffices for a release documentation claim. |

## Classify the change

Apply the highest floor set by the profile, trusted path rules, tool effects and actual consequences. A one-line edit can change which inputs a parser accepts or which results a release check credits.

- `routine`: correct a typo or refactor a local helper without changing behavior. An enrolled run, local commit or checked private non-publishing push does not by itself raise the floor.
- `consequential`: change a boundary that others rely on, even if you can roll back the change. Examples include changing a parser's refusal limit, granting a service a privilege, handling a secret or changing a pass condition. A reversible deployment can interrupt other users before you roll it back.
- `severe`: prepare a release, make an irreversible change to shared state or affect safety-critical behavior. Deleting the only shared backup leaves no way to restore it. Changing a safety interlock is severe even if you can revert the code: a later fix cannot prevent harm during use.

Changes to credential handling, sensitive data, privileges, trust boundaries, acceptance and refusal rules, bounds, `unsafe`, check criteria or gates are at least `consequential`. The same floor applies to deployments, public writes and legal, financial or other effects on people or external systems. Changing a parser limit is consequential in development; shipping that same change in a release is severe. Both classes require independent criticism of the plan before dispatch and independent review of the delivered bytes.

Only the [[owner|owner]] can lower a discretionary classification at planning, with a recorded scope and reason. No decision lowers a mandatory floor. Reclassify before dispatch if scope shifts, and report missing optional declarations without refusing the work.

## From a spec to a verified change

Write each requirement as an observable, checkable statement. This spec changes a parser's refusal behavior, so use the `mission` profile and reference the requirement in the plan:

| ID | Shall | Acceptance | Strength |
| --- | --- | --- | --- |
| `REQ-READER-1` | The reader shall reject a document one byte above its configured size limit. | At a limit of 1,024 bytes, a 1,025-byte fixture returns the documented refusal and names the limit parameter. | ![](../docs/ranks/v2.svg) `V2` |

**Verification strength:** ![](../docs/ranks/v2.svg) `V2` — Example-tested (see [verification strength](assurance.md#verification-strength)).

Declare `Domain` and `Targets` whenever the claim depends on them, and leave unspecified scope unknown instead of inferring platform coverage from the host running the test. Tag the implementation with `Implements: REQ-READER-1` in module docs and the check with `Verifies: REQ-READER-1` (CX-TRACE-TAG). This example proves one boundary observation; a claim over all oversized inputs requires a stronger method and explicit domain.

Keep the [[requirement-set|requirement set]] source and trace tags in git. Test below, at and above the limit, and report unexamined links as gaps (see [`GAPS.md`](../GAPS.md) for current trace-check coverage). Have the [[critic|critic]] examine the plan and the [[reviewer|reviewer]] check the delivered parser and tests against `REQ-READER-1`. If routine work expands to either higher class, reuse the existing requirement IDs in the plan.

The [assurance-driven design example](assurance-driven-design.md) splits the same document across two reads to catch a counter that resets between chunks.

## What the records answer

| Record | Question it answers |
| --- | --- |
| [[requirement-set|Requirement set]] (`regen.requirement-set/1`) | What shall the delivered change do, and how will it be checked? |
| Plan (`critx.plan/1`) and [[critic-verdict|critic verdict]] (`critx.critic-verdict/1`) | Which scope, checks, and criteria are frozen, and did the independent critic approve that exact revision for dispatch? |
| Run (`critx.run/1`) | Which inputs did this tool stage consume, where did it execute, and what happened? Build and verification stay separate by default. |
| Review (`critx.review/1`) | What did the reviewer find on the exact delivered bytes, and what remains open? Review annotations stay separate from the artifact. |
| Decision (`critx.decision/1`) | Which criteria did the bound evidence establish, and which await owner judgment? |
| [[release-authorization|Release authorization]] (`critx.release-authorization/1`) | Which release effects did the owner allow or deny for the exact promoted delivery, individually or in a named batch? |

Select trusted profiles and record any [[tailoring|tailoring]] at planning. Resolve independent critic and reviewer routes up front and credit only the routes actually used. For agent-authored `consequential` or `severe` scope, a separate stateless process from a different provider family reviews the delivered change. Only if the owner records a `delivered_review_family` tailoring at planning may a separate stateless process from the same family perform that review.

Execute in-scope builds, tests, fixes, and retests autonomously without pausing for extra approvals. Current passing evidence closes an [[evidence-basis-criterion|evidence-basis criterion]] under its frozen conditions; once only [[owner-basis-criterion|owner-basis criteria]] remain, execution finishes as `awaiting_acceptance`. Even a fulfilled decision grants no permission to publish, deploy, or sign; follow the [release policy](../policies/release.md).
