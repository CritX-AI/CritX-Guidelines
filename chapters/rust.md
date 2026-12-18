# Rust guidelines

Use Rust by default for every shipped implementation (CX-RUST-SHIP). A program, service, editor extension and web application can all call the same Rust computation. Expose it through the API, CLI and MCP without reimplementing its checks or failure handling. For the browser, prefer [WebAssembly from the shared crate](scripting.md#share-a-web-implementation).

Rewrite existing code when the change solves a concrete problem. For example, replace separate scripts that calculate a service quota on every request with one bounded Rust implementation. Callers then agree on rounding and refusal at the limit. A one-off [development script](scripting.md) that generates fixtures needs no port; discard it when the experiment ends.

## Baseline and adaptation

CritX builds its Rust rules on the [Microsoft Pragmatic Rust Guidelines](https://microsoft.github.io/rust-guidelines/agents/all.txt). Apply every pinned Microsoft rule by ID unless the local adoption record tailors or drops it.

The pinned upstream copy sits at [`upstream/microsoft-pragmatic-rust-guidelines.txt`](../upstream/microsoft-pragmatic-rust-guidelines.txt), with its commit identifier and SHA-256 recorded in [`guidelines.json`](../guidelines.json), alongside Microsoft's MIT notice and license in [`upstream/LICENSE-MIT-microsoft.txt`](../upstream/LICENSE-MIT-microsoft.txt). Group-level and rule-level dispositions live in [`upstream/decisions.json`](../upstream/decisions.json); any rule not listed individually inherits its group's decision.

```regen-include
upstream-groups
```

## What the base does not cover

CritX adds rules for six concerns specific to single-user assurance tooling:

- **Verification and assurance:** deciding when a property needs Kani or Lean, tying proofs to code, and attaching evidence to the GSN argument ([formal verification](verification.md)).
- **Evidence and determinism:** emitting canonical, digest-bound payloads that match byte for byte across platforms with no ambient clock or randomness.
- **Cross-platform behavior:** handling paths, case-insensitive filesystems, reserved names, line endings, stack budgets, and native suite matrices ([platforms](platforms.md)).
- **Bounded input:** sizing defaults for large workloads, letting runtime parameters override [configured limits](configuration.md) without altering fixed format bounds, and naming the parameter on refusal.
- **Supply chain:** building offline from locked, vetted dependencies, checking vendored trees, and reviewing dependency updates including build scripts and procedural macros.
- **Agent parity:** returning identical records over CLI and MCP for the same operation and inputs, with a `next` action on every refusal.

## CritX Rust rules

Run the listed automated checks wherever implemented, use human review for rules requiring judgment, and treat unimplemented checks as documented gaps. Build workspaces with the pinned toolchain and edition, keeping published libraries' MSRV two stable releases behind the pin (D-OPEN-09).

```regen-include
rules-rust
```

## Test comparable outcomes

Start with a nonempty list of expected case IDs and outcomes (CX-RUST-TESTS, M-TAUTOLOGICAL-TESTS). Fail the run if the reference engine cannot start or a fixture is missing. Check exceptions by case ID and outcome before counting matches. Two swapped outcomes leave a histogram unchanged. Count empty inputs and joint refusals separately so readers can see how many positive cases agreed.

Call the library or CLI entry point directly for each input and feature combination (CX-RUST-NEXTEST). Use a child process when the observation depends on process exit, stdio framing or atomic file replacement. This keeps process startup costs out of the matrix on both native and virtualized targets.

At each limit, compare the [refusal fields](diagnostics.md#check-the-boundary) with and without evidence recording and across CLI and MCP (CX-RUST-BOUNDS).

## Lint baseline

Copy [`lints/workspace-lints.toml`](../lints/workspace-lints.toml) into every Rust workspace and have members inherit it via `[lints] workspace = true` (CX-RUST-LINTS). Because Cargo cannot merge an inherited table with member overrides, any member requiring an exception must carry the complete baseline table plus its declared deviations.

- Keep `clippy::pedantic = "warn"` in the workspace baseline for library and mixed lib/bin packages (D-OPEN-02); binary-only members carry the full baseline with `pedantic = "allow"` until binary rollout completes.
- Add `arithmetic_side_effects = "warn"` and `as_conversions = "warn"` to parser and [[bound|bound]] crates, using justification classes for every site-level suppression.
- Check effective lint settings separately from existing violation sites; see [enforcement](enforcement.md) for the shrinking ratchet and the release zero-violation scope.

Declare each crate-level exception in the member's `Cargo.toml` under `[package.metadata.critx-guidelines.deviations.<group>.<lint>]`. Set `value` to the exact Cargo lint setting in the member's `[lints]` table, and start `reason` with a class ID from [`justifications.json`](../justifications.json) followed by a colon and the specific rationale. For example, a crate whose build script emits `cfg(linux_io_uring)` extends `check-cfg` like this:

```toml
[package.metadata.critx-guidelines.deviations.rust.unexpected_cfgs]
value = { level = "warn", check-cfg = ["cfg(kani)", "cfg(linux_io_uring)"] }
reason = "J-PLATFORM: The build script emits linux_io_uring to select the Linux backend."
```

Mirror the same `unexpected_cfgs` setting under `[lints.rust]` in that member's complete lint table.
