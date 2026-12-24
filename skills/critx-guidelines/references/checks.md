# Automated checks and review boundaries

Of the 73 `CX-*` rules, 44 name at least one `tool` in `checked_by` and 29 require review alone. Run the checks affected by your change and release type (`verification.json`).

## 1. Consumer lock and lint baseline

Verify `critx-guidelines.lock` digests (`policy_sha256` for normative policy files, `inventory_sha256` for the indexed closure), `[workspace.lints]`, and declared member deviations (`[package.metadata.critx-guidelines.deviations.<group>.<lint>]` with `J-*` reason prefixes):

```sh
critx-workflow guidelines update --from "$GUIDELINES_ROOT" --check
```

Covers: `CX-RUST-LINTS`. Verify the pinned `rust-toolchain.toml` and MSRV (`CX-RUST-TOOLCHAIN`) separately via Cargo and CI builds (`GAPS.md` row 19).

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

- Run `ci/check_trace.py` where configured to check local `Implements:` and `Verifies:` tag syntax and target existence (`CX-TRACE-TAG`, `CX-TRACE-CHECK`); changed-input impact (`CX-TRACE-IMPACT`) and bound evidence freshness require separate diff and examiner checks (`GAPS.md` rows 14 and 15).
- Run `regen run --root .` to build guides, check glossary term diagnostics (`CX-DOC-TERMS`), and render agent text; example execution and claim-to-evidence parity (`CX-DOC-TASK`, `CX-DOC-CLAIMS`), page and prose budgets (`CX-DOC-8020`), and keyboard and accessible text-view checks on representative visualizations (`CX-DOC-SHOW`) require their dedicated test suites or review (`GAPS.md` rows 14 to 19).
- Run `critx-cert assess`, `analyze`, and `audit` against bound originals without re-executing producers.
- Inspect outgoing content before every public write, including contribution-flow pushes and pull requests (`AoU-5`).

## 6. Assurance-driven design

For consequential or severe changes, challenge the GSN goal and plan before dispatch. Record the falsifying observation and obtain an independent verdict on that revision (`CX-ADD-CLAIM-FIRST`, `CX-ADD-CHALLENGE`).

- Select checks with `critx-workflow repo-graph impact`. Run `critx-workflow repo-graph check` against current sources. Stop handoff on stale notes and review affected invariants before rebinding (`CX-ADD-GRAPH-IMPACT`).
- Check ReGen provenance and losses, then verify staged runner bindings with `critx-workflow infra verify` (`CX-ADD-TRANSFORM`, `CX-ADD-SEPARATION`).
- Resolve `add-check` for the `add-bundle` activity. Use `critx-workflow add check` and `critx-workflow add bundle`, then examine the frozen entry and inventory offline with `critx-cert verify --reader critx.add-bundle/1` (`CX-ADD-BUNDLE-GATE`). Report affected goals in development. Require current results for candidate goals or deferrals and for all shipped claims at release. Missing tools leave checks unexamined (`GAPS.md` rows 24 and 25).

## 7. Formal proofs

- **Lean (`CX-VERIFY-CLEAN`, `CX-VERIFY-TIE`, `CX-VERIFY-PIN`):** Verify `proof-tools.toml` pins (review-checked per `CX-VERIFY-PIN`), run `lake build`, and verify `#print axioms` output uses only Lean's standard foundational axioms (`propext`, `Classical.choice`, `Quot.sound`) plus the native-computation axiom for listed `native_decide` uses on finite enumerations; `sorryAx` and any custom or unlisted axiom are prohibited. `V5` credit on Rust code requires exhaustive mechanical agreement over the claimed domain, including encodings and rejections; sampled agreement supports at most `V2` or `V3` (for systematic coverage of declared input classes), and untied models are documentation only.
- **Kani (`CX-VERIFY-CLAIM`, `CX-VERIFY-RUN`):** Run guarded harnesses with `kani::cover!` reachability assertions, sufficient unwinding bounds, and classified outcomes (`pass`, `property failure`, `insufficient unwinding`, `timeout`, or `resource exhaustion`); only a completed required check with passing unwinding assertions earns proof credit.
- **Freshness and incremental scope (`CX-VERIFY-FRESH`, `CX-VERIFY-INCREMENTAL`):** Bind proof artifacts to the exact input digests they cover and re-verify affected harnesses when covered code, harnesses, dependencies, flags, bounds, or tool pins change (`GAPS.md` row 15).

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
