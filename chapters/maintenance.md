# Maintenance

Maintain the policy centrally in `critx-guidelines`. Keep each rule's original ID and `since` version permanently. Record every change in policy history so a [[reviewer|reviewer]] can tell when an obligation shifted. The [roles](use-case.md#roles) distinguish who proposes a change, who decides it and who checks the result.

## Activities

| Activity | Trigger | Who | Output |
| --- | --- | --- | --- |
| Rust toolchain bump | New stable Rust release | [[agent|Agent]] | Propose the new pin, show new lint diagnostics, and verify affected workspaces and published-crate MSRVs. |
| Upstream review | Quarterly | [[agent|Agent]] | Diff the [pinned Microsoft rules](rust.md#baseline-and-adaptation) against upstream and propose adoption, tailoring, or removal. Only the [[owner|owner]] decides to move the pin. |
| Rule change | Proposal with ratchet impact | [[owner|Owner]] at planning | Decide substance and scope. The [[author|author]] updates the records and affected baseline. |
| Release deferral | Planned obligation must move | [[owner|Owner]] at planning | Bind activity, scope, reason, authority, target release, and revisit trigger without crediting the deferred claim. |
| Crate-level exception | Member needs a distinct lint setting | [[owner|Owner]] at planning | Record member, rule, justification class, specific reason, authority, and revisit trigger while carrying the full baseline. |
| Site-level exception | Lint does not apply at one site | [[author|Author]] | Add `#[expect(lint, reason = "J-…: specific reason")]`; include consequential and severe suppressions in independent review. |
| Plan criticism | Before dispatch of consequential or severe work | [[critic|Critic]] | Check scope, obligations and review independence. Bind the verdict to the exact plan revision. |
| Candidate review | Before promotion | [[reviewer|Reviewer]] | Check the current delivery for new violation sites, stale proofs, missing platform cells, and open exceptions. Use coverage to locate gaps, not as a solo gate. |

## Versioning

The index records the policy version. Each rule retains the version that introduced it in `since`. Classify changes by their effect on existing implementations.

- Major: breaking obligations, including any change that makes previously compliant code noncompliant.
- Minor: compatible additions or relaxations.
- Patch: clarifications that preserve existing obligations.

[`guidelines.json`](../guidelines.json) holds the policy version. On every policy revision, append a `history` entry to `decisions.json` naming each changed record and its cause (`owner` or a `D-OPEN-nn` ID for owner decisions, or a short phrase otherwise). Release notes state both the policy version and the normative policy digest checked.

## Pinning and updating

Record the full guidelines commit and policy `version` from [`guidelines.json`](../guidelines.json) in the consuming project. In [overlay mode](work-modes.md#choose-a-project-engagement-mode), the [[external-overlay|external overlay]] holds the lock and lint settings. Run the updater there and keep all target-specific changes in the isolated build.

CI checks out the pinned guidelines commit and compares Cargo lint tables against `lints/workspace-lints.toml` with any declared exceptions. The lock updater writes `version` and `commit` into `critx-guidelines.lock` alongside two SHA-256 digests. Each digest covers a canonical `critx.inventory/1` of committed files.

- `policy_sha256` covers exactly the paths in `records.rules`, `records.justifications`, `records.verification`, `release_policy`, `profiles`, `lints`, `checks.policy`, `upstream.file`, and `upstream.decisions`, plus any tailoring records declared in the index.
- `inventory_sha256` covers those same files, `guidelines.json` itself, and every remaining path in `records`, `chapters`, `checks`, `schemas`, and `upstream.licence_file` (including the CI template, nextest configuration, assurance case, and Microsoft notice). Do not follow links inside listed files; unlisted files such as `LICENSE`, `NOTICE.md`, rendering templates, `evidence/`, and `cert-input.json` belong to neither digest.

In CI, the updater's `--check` mode recomputes both digests from committed files in the pinned Git checkout and compares them with the lock; consumers never take a runtime dependency on this repository.

When a lock is present, compare the normative [[policy-digest|policy digest]] to decide whether existing evidence stays reusable. A chapter edit changes `inventory_sha256` without changing `policy_sha256`, so native test results remain valid when inputs, policy, profile, and tailoring match; without a lock, treat any guidelines commit change as a policy change. [Release activities](assurance.md) may still require a fresh run on the release commit.

Apply the [lint baseline](rust.md#lint-baseline) directly from the pinned checkout or via a lock updater implementing the digest and lint rules above. For a Cargo consumer, start with `[workspace.lints]` in the root manifest and `[lints]` in each member (a single-crate root package is its own only member). The updater resets the workspace table to the baseline, while each member either inherits that table or carries a complete copy.

Declare every exception to a full member copy under `[package.metadata.critx-guidelines.deviations.<group>.<lint>]` in the member manifest, setting `value` to the Cargo lint setting and opening `reason` with a class ID from [`justifications.json`](../justifications.json), a colon, and the specific rationale (see the [lint baseline](rust.md#lint-baseline) example).

The updater accepts a copy already matching target settings, updates one matching the old baseline plus its declared deviations, and refuses unexpected edits; it does not preserve exceptions placed only in the workspace table. Review lint edits together with the lock, which is written last. Repositories without a root `Cargo.toml` update only the lock. In CI, compare effective settings and report the member, lint, and mismatch without modifying the working tree to force a pass.

This repository carries no self-lock. Select checks from the trusted base revision and examine any proposed policy as a subject, verifying planned pin or version changes against frozen expectations and actual upstream bytes. Deleting a base obligation in a proposal never erases its result; see [`GAPS.md`](../GAPS.md) for comparisons the current tooling does not yet automate.
