# CritX development guidelines

These guidelines provide a strongly opinionated approach to develop dependable Rust-based, Linux-first tooling as well as C, C++ and Rust components for safety-related systems.

Choose the [project engagement mode](work-modes.md#choose-a-project-engagement-mode) that fits the repository and the [verification method](verification.md#verification-routes-by-language) each claim requires; domain-specific rules and standards compliance mappings are deliberately kept out of these guidelines.

![Policy sources feed two processes. ReGen builds the HTML guide and agent text. CritX CERT examines the bound records and assurance case.](../docs/guide-build.svg)

CritX tooling remains Linux-first and uses Rust by default for shipped behavior (CX-RUST-SHIP). Collaborators share specifications, sources and evidence through git. The [use case and design goals](use-case.md) explain the assumptions behind this single-user tooling model.

## Policy sources

The current rules apply to both existing and new implementations. [`guidelines.json`](../guidelines.json) indexes the policy records. ReGen uses them to build [the guide and agent text](enforcement.md#human--and-agent-tailored-transformations), including rule tables and a [glossary](glossary.md) for readers. See [maintenance](maintenance.md) to pin and update the policy in a consumer repository.

The [release policy](../policies/release.md) governs these guidelines as well; a single repository releases without a combined [[release-train|release train]].

## Chapters

### Overview

- [Overview](index.md)\
  Find the policy records behind the guide.
- [Core values and engineering culture](culture.md)\
  Apply the four values to design and review.
- [Use case and design goals](use-case.md)\
  Check the [roles](use-case.md#roles) and assumptions of use.
- [Work modes and default tailoring](work-modes.md)\
  Choose a work profile for your change.
- [Glossary](glossary.md)\
  Look up the terms used in the guide.

### Implementation

- [Design documentation and traceability](documentation.md)\
  Trace requirements to code and tests.
- [Rust guidelines](rust.md)\
  See how [CritX adapts Microsoft's rules](rust.md#baseline-and-adaptation).
- [Scripting guidelines](scripting.md)\
  Decide when to replace a script with Rust.
- [Configuration best practices](configuration.md)\
  Trace each setting to its source.
- [Diagnostics and exit codes](diagnostics.md)\
  Explain what failed and how to fix it.

### Verification

- [Assurance and verification strategy](assurance.md)\
  Choose a verification strength (`V1`–`V5`).
- [Assurance-driven design](assurance-driven-design.md)\
  Challenge a claim with [Foundation's model](https://critx.ai/foundation/assurance-driven-design/).
- [Formal verification](verification.md)\
  Choose a proof method by language.
- [Cross-platform code and testing](platforms.md)\
  Check target measurements and timing.
- [Check gaps](../GAPS.md)\
  Find missing checks and open reviews.

### Lifecycle

- [Enforcement](enforcement.md)\
  Run the same checks locally and in CI.
- [Maintenance](maintenance.md)\
  Pin or update the policy in a repository.
- [Rollout and guideline decisions](rollout.md)\
  Pilot the checks in one repository.
- [Release policy](../policies/release.md)\
  Check when owner authorization applies.
