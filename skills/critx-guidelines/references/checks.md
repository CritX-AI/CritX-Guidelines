# Automated checks and review boundaries

Of the 75 `CX-*` rules, 46 name at least one `tool` in `checked_by` and 29 require review alone. Run the checks affected by your change and release type (`verification.json`).

## 1. Consumer lock and lint baseline

Verify `critx-guidelines.lock` digests (`policy_sha256` for normative policy files, `inventory_sha256` for the indexed closure), `[workspace.lints]`, and declared member deviations (`[package.metadata.critx-guidelines.deviations.<group>.<lint>]` with `J-*` reason prefixes):

```sh
critx-workflow guidelines update --from "$GUIDELINES_ROOT" --check
```

Covers: `CX-RUST-LINTS`. Verify the pinned `rust-toolchain.toml` and MSRV (`CX-RUST-TOOLCHAIN`) separately via Cargo and CI builds (`GAPS.md` row 6).

## 2. Clippy ratchet and suppressions

Run the repository ratchet checker where configured (`ci/lint-sites.py`) and `cargo clippy --all-targets` (plus `cargo clippy --target <triple>` for platform splits):

- Zero new violation sites; fixing a site removes it from the ratchet in the same change.
- Zero ratchet entries and zero crate-level relaxations on release kernels (`critx-wire`, `critx-protocol`, CERT kernels; `D-OPEN-01`).
- Require `#[expect(lint, reason = "J-CLASS: specific rationale")]`, documented `unsafe` allowlists, non-panicking untrusted input handling, explicit bounds, and `#[ignore = "reason"]`.

Covers: `CX-RUST-LINTS`, `CX-RUST-EXPECT`, `CX-RUST-UNSAFE`, `CX-RUST-REFUSE`, `CX-RUST-BUG`, `CX-RUST-BOUNDS`, `CX-RUST-STD-FIRST`, `CX-TEST-SKIP`, `CX-PLAT-SPLIT`.

## 3. Offline dependencies

Run `cargo deny check` and build offline with `--locked` (`cargo ... --locked --offline`), checking exact dependency versions, provider origins, and a single resolved `critx-review` ID.

Covers: `CX-RUST-DEPS`, `CX-RUST-TOOLCHAIN`, `AoU-3`.

## 4. Guarded tests, parity, and coverage

On Linux workstations with a systemd user manager, point `GUARD` to the host guard script (`GUARD=/path/to/critx-workflow/tools/scripts/guarded-validation.py`) and set a dedicated `CARGO_TARGET_DIR` per working tree (`AoU-4`). Non-Linux hosts and enrolled runners use their configured platform validation containment instead of the Linux systemd script:

```sh
GUARD=/path/to/critx-workflow/tools/scripts/guarded-validation.py
CARGO_TARGET_DIR="$PWD/target-check" python3 "$GUARD" --memory-mib 8192 --seconds 1800 -- cargo nextest run --profile ci
CARGO_TARGET_DIR="$PWD/target-check" python3 "$GUARD" --memory-mib 8192 --seconds 1800 -- cargo test --doc
CARGO_TARGET_DIR="$PWD/target-check" python3 "$GUARD" --memory-mib 8192 --seconds 1800 -- cargo llvm-cov nextest --branch
```

Coverage reports diagnose untested lines and branches and never gate work alone (`D-OPEN-05`). Include CLI/MCP parity tests, malformed-input refusal tests (checking `code`, `where`, and `next`), boundary tests (below, at, and above limits), skill size tests (`SKILL.md < 4,096` bytes), and native cross-platform comparisons where affected.

Covers: `CX-RUST-NEXTEST`, `CX-RUST-DOCS`, `CX-RUST-TESTS`, `CX-RUST-PARITY`, `CX-RUST-DETERMINISM`, `CX-PLAT-PATH`, `CX-PLAT-BYTES`, `CX-PLAT-STACK`, `CX-TEST-HERMETIC`, `CX-TEST-CLOSURE`, `CX-TEST-PORTABLE-DEPS`, `CX-TEST-FLAKY`, `CX-DOC-AGENTS`.

## 5. Traceability, docs, and evidence examination

- Run `ci/check_trace.py` where configured to check `Implements:` and `Verifies:` tag syntax and target existence (`CX-TRACE-TAG`, `CX-TRACE-CHECK`).
- Use `critx-workflow verify --incremental` for changes. Check each reused cell's input digest and evidence freshness. Rerun affected or unresolved cells and keep release runs unfiltered (`CX-TRACE-IMPACT`, `GAPS.md` rows 4 and 5).
- Run `regen run --root .` to build guides, check glossary term diagnostics (`CX-DOC-TERMS`), and render agent text; example execution and claim-to-evidence parity (`CX-DOC-TASK`, `CX-DOC-CLAIMS`), page and prose budgets (`CX-DOC-8020`), and keyboard and accessible text-view checks on representative visualizations (`CX-DOC-SHOW`) require their dedicated test suites or review (`GAPS.md` row 7).
- Run `critx-cert assess`, `analyze`, and `audit` against bound originals without re-executing producers.
- Inspect outgoing content before every public write, including contribution-flow pushes and pull requests (`AoU-5`).

## 6. Assurance-driven design

For consequential or severe changes, challenge the GSN goal and plan before dispatch. Record the falsifying observation and obtain an independent verdict on that revision (`CX-ADD-CLAIM-FIRST`, `CX-ADD-CHALLENGE`).

- Start with `critx-workflow repo-graph brief`. Use `critx-workflow repo-graph impact` per target to select checks and set disjoint write fences for parallel worktrees (`AoU-4`).
- Run `critx-workflow repo-graph check` against current sources. A stale overlay note blocks handoff. Review the invariant before rebinding it with `critx-workflow repo-graph overlay verify-note --target PATH` (`CX-ADD-GRAPH-IMPACT`).
- Check ReGen provenance and losses, then verify staged runner bindings with `critx-workflow infra verify` (`CX-ADD-TRANSFORM`, `CX-ADD-SEPARATION`).
- Resolve `add-check` for the `add-bundle` activity. Run `critx-workflow add check` and `critx-workflow add bundle`, then examine the frozen handoff offline with `critx-cert verify add-bundle.json --reader critx.add-bundle/2 --input inventory.json` (`CX-ADD-BUNDLE-GATE`). Report affected goals in development. Require current results for candidate goals or deferrals and for all shipped claims at release. Missing tools leave checks unexamined (`GAPS.md` row 10).

## 7. Formal proofs and execution evidence

- Check `proof-tools.toml` against the actual proof tools, compilers and solvers. Compare each proof configuration with the production target and build (CX-VERIFY-PIN, CX-VERIFY-ADJACENT).
- Run guarded Kani or CBMC harnesses against production code. Check `kani::cover!` reachability for Rust and separate CBMC coverage goals for C and supported C++. Require passing property and unwinding assertions. Distinguish property failure, insufficient unwinding, timeout and resource exhaustion (CX-VERIFY-CLAIM, CX-VERIFY-RUN). Preserve mandatory Kani coverage under CX-VERIFY-SCOPE.
- For Lean, run `lake build` and check `#print axioms` for each theorem. Allow only `propext`, `Classical.choice`, `Quot.sound` and the native-computation axiom for listed `native_decide` uses on finite enumerations. Reject `sorryAx` and any unlisted axiom (CX-VERIFY-CLEAN). Transferring a model theorem to C, C++ or Rust at `V5` requires exhaustive mechanical agreement, including encodings and rejections. Samples support `V2` or `V3` for systematic input classes. Untied models are documentation (CX-VERIFY-TIE).
- For deductive proofs, trace ACSL contracts and Frama-C WP or SMT obligations to the production source. Check the preconditions and every required outcome. An unknown result leaves the obligation open (CX-VERIFY-INTENT, CX-VERIFY-CLAIM).
- Examine frozen `critx-proof-receipt/1` records separately from independent `critx.verification-recipe/1` replay. Check installed capabilities before crediting either result (CX-ADD-SEPARATION, `GAPS.md` row 12).
- Compare the required environment with the measured one. A simulation leaves a required bench or device check open (CX-VERIFY-TARGET). For distinct binaries, inspect paired traces, probe isolation and timing budgets (CX-VERIFY-EQUIV). Check `critx-cert capabilities` for both readers before crediting automated examination (`GAPS.md` row 12).
- **Freshness and incremental scope (`CX-VERIFY-FRESH`, `CX-VERIFY-INCREMENTAL`):** Bind proof artifacts to the exact input digests they cover and re-verify affected harnesses when covered code, harnesses, dependencies, flags, bounds, or tool pins change (`GAPS.md` row 5).

## 8. Review-only rules (29) and proportionality

Inspect these rules directly during code or design review, including existing implementations. Check shipped behavior, runtime dependencies and configuration handling. Review both consequential and severe deliveries independently against the exact delivered bytes.

- Platform and CI: `CX-PLAT-SUPPORT`, `CX-PLAT-NOSHELL`, `CX-TEST-CI-ENV`.
- Rust shipping and API design: `CX-RUST-SHIP`, `CX-RUST-ERRORS`, `CX-RUST-TYPES`.
- Scripting: `CX-SCRIPT-SCOPE`, `CX-SCRIPT-WEB`, `CX-SCRIPT-PYTHON`, `CX-SCRIPT-TYPESCRIPT`, `CX-SCRIPT-BOUNDARY`, `CX-SCRIPT-TRANSITION`.
- Configuration: `CX-CONFIG-FORMAT`, `CX-CONFIG-STORAGE`, `CX-CONFIG-ACCESS`, `CX-CONFIG-LAYERS`, `CX-CONFIG-VALIDATE`, `CX-CONFIG-PROVENANCE`, `CX-CONFIG-SECRETS`, `CX-CONFIG-MIGRATE`, `CX-CONFIG-WRITE`.
- Verification intent and structure: `CX-VERIFY-INTENT`, `CX-VERIFY-ADJACENT`, `CX-VERIFY-PIN`, `CX-VERIFY-SCOPE`.
- Operator diagnostics: `CX-DOC-DIAG-ERROR`, `CX-DOC-DIAG-WARNING`, `CX-DOC-DIAG-EXIT`, `CX-DOC-DIAG-LOG`. See `chapters/diagnostics.md`. Check channels, actionable recovery, partial effects, failed writes, control characters and secret redaction with the actual consumer.

Check `git diff --stat` against `AoU-1`, `AoU-4`, and `AoU-6` to confirm the change adds no speculative local-adversary defenses, extra lock layers, or verification ceremony outside scope.

## Result discipline and gaps

Keep failed, refused, and unrun checks distinct; a missing or skipped check is unexamined, never a pass. Check `GAPS.md` before claiming automated coverage for any rule whose tool check is still open or partial. Passing checks describe only the examined bytes and never grant owner acceptance or release authorization.
