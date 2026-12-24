# Formal verification

Reach for a `V4` or `V5` formal method when a bounded proof or mechanical refinement rules out a kernel fault that example testing cannot exhaust (CX-VERIFY-SCOPE). State the [[claim|claim]], property, and input domain first, then review the harness assertions, hypotheses, and unwinding bounds against that recorded intent before crediting any result (CX-VERIFY-INTENT).

## Matching formal methods to kernel properties

| Kernel property | Method | Scope boundary |
| --- | --- | --- |
| Panic-, overflow-, and out-of-bounds-free helpers or finite state machines | Kani harness beside the Rust kernel | Valid only within the proved unwinding and input-size [[bound|bound]]; verify that production callers enforce that ceiling |
| Protocol semantics, terminal acceptance rules, and multi-step refinement | Lean 4 model (`lake build`) paired with a Rust mechanical agreement binary | Sampled vectors earn `V4` credit for compared cases; `V5` Rust credit requires exhaustive agreement over the claimed domain |
| Absence of undefined behavior along exercised `unsafe` or FFI paths | Miri on allowlisted crates (and Kani where target modeling permits) | `unsafe` is forbidden by default; document residual foreign-code assumptions explicitly |
| Parser and decoder invariants beyond bounded proof ceilings | Property-based round-trip/canonicality suites and limit-boundary fuzzing | Complements `V4`/`V5` proofs on untrusted byte streams under the [release fuzz budgets](assurance.md#activities-by-release-type) |

Bind every checked Rust source, Lean module, lockfile, and harness input to the [[gsn-argument|GSN goal]] it supports, and record `CX-VERIFY-INTENT` for any pre-existing proof before citing it in a release claim. Scope, freshness, complementary platform checks, and candidate `J-DEFERRED` deferrals follow [Assurance and verification strategy](assurance.md#activities-by-release-type).

## Rules

```regen-include
rules-verify
```
