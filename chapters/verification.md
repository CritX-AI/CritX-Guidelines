# Formal verification

Reach for a formal method when it rules out a concrete fault that matters to shipped code (CX-VERIFY-SCOPE). State the [[claim|claim]], property, and input domain first, then review the resulting assertions, hypotheses, and bounds against that recorded intent before crediting any result (CX-VERIFY-INTENT).

Bind every checked source and verifier input, link each proof to the [[gsn-argument|GSN goal]] it supports, and declare all assumptions or stubs. Keep historical proof records tied to their original inputs; a stale proof never covers modified code.

## Method by property

| Property | Method | Example |
| --- | --- | --- |
| No panic or overflow in a bounded helper; small state-machine transitions | Kani harness beside production code | Byte-length checks in a decoder |
| Protocol semantics, acceptance and terminal rules, refinement | Lean model plus a separate mechanical agreement check calling the shipped Rust kernel | Compare model-generated accept and reject cases against the decoder |
| Undefined behavior detected on exercised paths | Miri on allowlisted crates; Kani where it can model the target | SQLite binding |
| Robustness of untrusted parsers | Fuzzing, property-based tests, and boundary tests at each limit | ReGen format readers and evidence inventory readers |
| Behavior on specified examples | Specification-derived tests with nextest | Product tests |

`lake build` verifies the Lean model, while a separate agreement program exercises the live Rust kernel against it. Sampled agreement earns credit only for the cases compared; `V5` Rust credit requires exhaustive agreement over the claimed domain. Every `V4` or `V5` [[verification-strength|verification strength]] claim also needs a complementary method, such as native cells for platform behavior.

At candidate, the activity table requires every shipped harness and model. For any proof or agreement check without a current bound result (GAPS.md row 15), record a planning deferral under `J-DEFERRED` naming the activity, scope, reason, owner authorization reference, target release, and reopening trigger. A deferral moves the activity without crediting the claim, so weaken or drop any release claim that depends on it. Apply CX-VERIFY-INTENT to every new proof, and record intent for any existing proof before citing it in a release claim.

## Rules

Select proof scope and freshness from the [activity table](assurance.md#activities-by-release-type).

```regen-include
rules-verify
```
