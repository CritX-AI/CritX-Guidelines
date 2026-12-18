# Rollout and guideline decisions

Measure the cost of running checks in one repository before expanding CI across a workspace. The rollout changes where checks run, not which rules apply.

1. **Select the policy:** pin a versioned `critx-guidelines` commit or offline bundle, keeping the pinned Microsoft guidelines text and its license and consulting the adoption records before changing how any rule applies.
2. **Start with the shipped scope:** map supported products, configurations, and platform claims in the ReGen-rendered GSN argument, marking undeveloped goals and approved deferrals explicitly.
3. **Record the lint baseline:** copy the workspace lints into each Rust workspace and list existing violation sites; start new crates with an empty baseline and apply CX-RUST-LINTS at release (D-OPEN-01).
4. **Pilot enforcement:** run affected checks in one repository before enabling broader CI. Exercise fixtures for stale evidence, a missing required cell, an invalid deferral, and a broken trace link as those checks become available, logging unimplemented checks in [`GAPS.md`](../GAPS.md); measure runtime and memory and drop checks that answer no concrete question.
5. **Check candidate coverage:** select native cells from shipped configurations and [activities by release type](assurance.md), freeze each cell's suite, target, and features, and report missing, failed, and stale results separately while counting multi-unit cells once.
6. **Promote the exact delivery:** verify release-column obligations, policy pins, the GSN argument, and review findings against the outgoing bytes. For a combined release, also verify every selected commit and resolved dependency through the [[release-train|release train]]; follow the [release policy](../policies/release.md) before any external write.

For a clean source import, first compare the root commit's paths, modes, and bytes against the pinned selection (the root import need not compile). At the buildable product revision, build and package offline using only selected sources and pinned dependencies, then repeat the functional check on the combined candidate. This catches hidden dependencies on excluded material without burdening routine CI with release preconditions.

## Guideline decisions

These decisions govern the current policy.

```regen-include
guideline-decisions
```
