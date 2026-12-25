# CritX development guidelines

Coding and V&V guidelines for Linux-first, Rust-based tooling. Match verification effort to required rigor and back every release claim with easily auditable evidence.

![Policy sources feed two processes. ReGen builds the HTML guide and agent text. CritX CERT examines the bound records and assurance case.](../docs/guide-build.svg)

This documentation outlines our approach to Linux-first, cross-platform tooling. Dependability and auditability in agent-assisted workflows shall be enhanced through explicit assumptions of use, clear terminology, verifiable scope increments and a focus on enabling users to understand software and system architectures, enabling reasonable design and release decisions. Collaborators within or across organizations store and exchange files through git; [use case and design goals](use-case.md) explains the scope and assumptions behind our single-user tooling model.

## Policy sources

The current rules apply to both existing and new implementations. [`guidelines.json`](../guidelines.json) indexes the policy records. ReGen uses them to build [the guide and agent text](enforcement.md#human--and-agent-tailored-transformations), including rule tables and a [glossary](glossary.md) for readers. See [maintenance](maintenance.md) to pin and update the policy in a consumer repository.

The [release policy](../policies/release.md) governs these guidelines as well; a single repository releases without a combined [[release-train|release train]].

## Chapters

### Overview

- [Overview](index.md)\
  Find the policy sources and see how ReGen and CritX CERT use them.
- [Engineering culture](culture.md)\
  Translate Foundation's [design philosophy](https://critx.ai/foundation/) and [core values](https://critx.ai/foundation/values/) into interface restraint, multimodal clarity, AI boundaries, and collaborative review.
- [Use case and design goals](use-case.md)\
  Check the single-user scope, [roles](use-case.md#roles) and assumptions of use.
- [Work modes and default tailoring](work-modes.md)\
  Pick a work profile, write a checkable spec when needed, and separate verification, acceptance, and release authority.
- [Glossary](glossary.md)\
  Look up the terms used in the guide.

### Implementation

- [Design documentation and traceability](documentation.md)\
  Keep design knowledge well structured, tag traces, and check for drift.
- [Rust guidelines](rust.md)\
  Use Rust for shipped behavior and apply the [baseline and adaptation](rust.md#baseline-and-adaptation), CritX rules, and workspace lints.
- [Scripting guidelines](scripting.md)\
  Use Python or TypeScript for development or thin host bindings. Move stable behavior to Rust and prefer WebAssembly from shared Rust for the web.
- [Configuration best practices](configuration.md)\
  Resolve overrides, explain effective settings, and migrate files safely.
- [Diagnostics and exit codes](diagnostics.md)\
  Explain failures, report degraded results and keep logs separate from machine output.

### Verification

- [Assurance and verification strategy](assurance.md)\
  Structure the GSN release argument, assign verification strengths (`V1`–`V5`), measure four coverages, and select activities and reuse rules by release type.
- [Assurance-driven design](assurance-driven-design.md)\
  Tailor and enforce the normative `CX-ADD-*` rules (`G13`) from falsifiable claim to offline `critx.add-bundle/1` examination, building on Foundation's [Core and values](https://critx.ai/foundation/assurance-driven-design/).
- [Formal verification](verification.md)\
  Record proof intent up front and match Kani, Lean agreement, Miri, and parser property harnesses to bounded kernel claims.
- [Cross-platform code and testing](platforms.md)\
  Check the support matrix and plan native suites.
- [Check gaps](../GAPS.md)\
  Find checks that still need implementation or review.

### Lifecycle

- [Enforcement](enforcement.md)\
  Run local and CI checks, shrink the lint ratchet, and record deviations.
- [Maintenance](maintenance.md)\
  Version, pin, and update the policy across repositories.
- [Rollout and guideline decisions](rollout.md)\
  Configure repository checks and inspect the recorded decisions.
- [Release policy](../policies/release.md)\
  Check which operations require owner authorization before publishing.
