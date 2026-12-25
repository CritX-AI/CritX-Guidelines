# Use case and design goals

You run CritX with your [[agent|agents]] inside your own account on machines you control, with no shared server or user directory to administer. Collaborators on the same team or across organizations share specifications, records, pins, and evidence through git so every participant's tools read identical bytes and reproduce the same checks.

Every rule in this guide follows from the design goals and assumptions of use below. See Foundation's [Core and values](https://critx.ai/foundation/assurance-driven-design/) for the conceptual assurance-driven design model and [Assurance-driven design](assurance-driven-design.md) for the normative `CX-ADD-*` enforcement rules (`G13`).

```regen-include
goals
```

## Scope

Each installation serves one user and their agents. The [assumptions of use](#assumptions-of-use) cover the machine, account, operating system, filesystem, toolchains and git. Teams and external collaborators [cooperate through git](#cooperation-through-git) from separate checkouts. An [[enrolled-runner|enrolled runner]] belongs to you and may receive workspace sources and execute its catalog suites without per-run approval (AoU-2).

Choose the smallest [work profile](work-modes.md) that fits the change. A `quick` edit needs no authored lifecycle record. Reuse passing verification when the inputs match and the freshness rules permit it.

## Roles

When a new Rust version introduces a lint, an agent can propose the update and the [[author|author]] can fix the affected code. Someone independent of the author reviews the result.

- The [[owner|owner]] is the person accountable for the scope. The owner decides policy changes and planning exceptions, judges reserved acceptance criteria and separately authorizes release operations.
- The [[author|author]] is the person or agent that produces a change, runs affected checks and explains any site-level exceptions.
- An [[agent|agent]] is software acting for the user within the assigned scope. It can propose a pin, edit a record or run checks. It cannot make owner decisions.
- The [[critic|critic]] independently examines the exact plan before dispatch and issues a verdict for that revision.
- The [[reviewer|reviewer]] independently checks the delivered bytes against the requirements and records findings. A plan verdict cannot substitute for this review.

See [maintenance activities](maintenance.md#activities) for the assignment of each task and [work modes](work-modes.md#what-the-records-answer) for reviewer independence.

## Out of scope

CritX does not run a shared multi-user service or synchronize live state between devices. One writer owns a working tree and its local state at a time (AoU-4). Use separate worktrees or disjoint files for parallel changes.

Local-adversarial threats are also excluded (AoU-6): CritX assumes no attacker controls your account, enrolled runner, local tools, or workspace state. Untrusted inputs remain strictly in scope as bounded, fail-closed data: readers enforce explicit limits, refuse malformed or oversized payloads, and never let input content authorize an operation or select a reader, executable, or policy. Treat unreviewed changes received from other participants as untrusted input until reviewed.

## Cooperation through git

Store specifications and design sources in git, keeping independently revised records in separate files with canonical bytes that stay stable across platforms.

- Pin encodings with golden bytes, record raw input digests separately from canonical result digests, fix line endings on bound files (`-text` in `.gitattributes`), and exclude machine-local paths from compared payloads (CX-PLAT-BYTES).
- Keep `.critx/work/` local and git-ignored by default. Review any tracked record or export as a source change, and keep credentials and raw diagnostics out of tracked and outgoing files.
- Bind each judged file set with an [[inventory|inventory]], resolving every logical key through the supplied baseline, run, or delivery view; a newer file at the same path never replaces an older bound version.

When building from sibling checkouts, keep exact cross-repository registry pins in the source manifests and select local providers through a generated Cargo overlay outside the repositories. Every consumer of a shared crate must resolve to the same source, while a standalone registry build uses the matching registry-resolved lock.

## Assumptions of use

```regen-include
assumptions-of-use
```
