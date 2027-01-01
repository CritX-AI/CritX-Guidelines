<picture>
  <source media="(prefers-color-scheme: dark)" srcset="regen/shell-library/assets/r1.svg">
  <img src="regen/shell-library/assets/r1-paper.svg" alt="CritX Guidelines" width="72" height="72">
</picture>

# CritX development guidelines

These guidelines provide a strongly opinionated approach to developing dependable Rust-based, Linux-first tooling as well as C, C++, and Rust components for safety-related systems. Choose the [project engagement mode](chapters/work-modes.md#choose-a-project-engagement-mode) (`greenfield`, `migrated`, or zero-footprint `external_overlay`) that fits the repository and the [verification method](chapters/verification.md#verification-routes-by-language) (`V1`–`V5`) each claim requires; domain-specific rules and standards compliance mappings are deliberately kept out of these guidelines.

![Policy sources feed two processes. ReGen builds the HTML guide and agent text. CritX CERT examines the bound records and assurance case.](docs/guide-build.svg)

CritX is single-user, Linux-first tooling that uses Rust by default for shipped behavior (`CX-RUST-SHIP`), adapting Microsoft's Pragmatic Rust Guidelines for untrusted inputs and reproducible outputs. You run it with your agents in your own account on machines you control, while collaborators within and across organizations cooperate through git on identical specifications, records, pins, and evidence so every participant reproduces the same checks from the same bytes. Proportionate [work profiles](chapters/work-modes.md#select-a-work-profile) (`quick`, `change`, `mission`, `release`) and risk floors (`routine`, `consequential`, `severe`) scale verification rigor to consequence while keeping domain acceptance and release authorization (`AoU-5`) with accountable people.

## Read the guide

Start with the [rendered guide](https://critx.ai/guidelines/) or the [source index](chapters/index.md). GitHub renders raw `regen-include` fences and `[[term|label]]` tags in chapter sources; [build the guide](#build-from-source) and open `public/index.html` to browse rendered tables and glossary links. For agents, load the condensed [guidelines skill](skills/critx-guidelines/SKILL.md) for selective progressive-disclosure rule lookup without loading `public/agents/all.txt` upfront; use `public/agents/all.txt` when running a full-policy audit. Cite rule IDs in reviews and commits so the next reader can trace every requirement directly.

### Rust rules

| ID | Rule | Requirement | Checked by |
| --- | --- | --- | --- |
| `CX-RUST-SHIP` | Ship behavior in Rust | Use Rust by default for shipped behavior and from the outset for compiled components. Limit shipped scripts to thin host bindings and browser presentation. | Review of entry points, languages, and runtime dependencies |
| `CX-RUST-TOOLCHAIN` | Pinned toolchain and edition | Use edition 2024, resolver 3, and Rust 1.100.x. Set published libraries’ minimum supported Rust version (MSRV) two stable releases behind the pin (1.98). | Toolchain file check, CI builds of published feature configurations at the MSRV, and feature probes on the pin |
| `CX-RUST-LINTS` | Workspace lint baseline | Apply the pinned baseline to every member. Reject new violations and remove fixed ones from the baseline. At release, allow no outstanding violations in `critx-wire`, `critx-protocol`, or CERT kernels. | Comparison of effective lint tables with the baseline and listed deviations and Clippy diagnostics against the applicable limits |
| `CX-RUST-REFUSE` | Untrusted input is refused, never a panic | Return a typed refusal for every user-triggered failure. Report the same documented, stable code, message, location, and corrective action in CLI and MCP. | Panic-related lints, refusal-code registry check, malformed-input tests in both interfaces, and fuzzing |

### Verification strengths

Use the [strength records](verification.json) to select evidence for each claim. The [route matrix](chapters/verification.md#verification-routes-by-language) compares methods by language.

| Strength | Name | What it establishes | Where to check |
| --- | --- | --- | --- |
| <img src="docs/ranks/v1.svg" alt="" width="28" height="14"> `V1` | Reviewed | Plausibility and design conformance, as judged | [Independent review](chapters/enforcement.md#review-and-acceptance) |
| <img src="docs/ranks/v2.svg" alt="" width="28" height="14"> `V2` | Example-tested | Correct behavior on the tested cases | [Discovery and reports from CTest, Unity, GoogleTest, or nextest](chapters/assurance.md#map-existing-reports) |
| <img src="docs/ranks/v3.svg" alt="" width="28" height="14"> `V3` | Systematically tested | Behavior across input classes and platforms, with stated residual risk | [Systematic tests, analysis, and native cells](chapters/assurance.md#complementary-methods-across-tiers) |
| <img src="docs/ranks/v4.svg" alt="" width="28" height="14"> `V4` | Bounded proof | Every input within the stated bounds and assumptions satisfies the checked assertions, including any checks for panics, overflow, and out-of-bounds access | [CBMC and Kani harnesses](chapters/verification.md#check-the-limits-of-a-proof) |
| <img src="docs/ranks/v5.svg" alt="" width="28" height="14"> `V5` | Tied model or deductive proof | The property under the proved contract's preconditions or over the domain where the implementation exhaustively agrees with the proved model | [Frama-C WP, SMT obligations, and Lean agreement](chapters/verification.md#check-the-limits-of-a-proof) (`CX-VERIFY-TIE`) |

![Bounded evidence and offline examination](docs/bounded-evidence.svg)

*CritX CERT checks bound evidence against obligations offline; human reviewers decide domain acceptance.*

### Overview

- [Overview](chapters/index.md). Find the policy sources and see how ReGen builds the guide and agent text while CritX CERT examines bound records and the assurance case.
- [Core values and engineering culture](chapters/culture.md). Apply integrity, respect, discernment, and balance across collaborative practice and intellectual honesty, attention and interface restraint, multimodal parity, offline custody, and explicit AI boundaries.
- [Use case and design goals](chapters/use-case.md). Check the roles, design goals, and assumptions of use; the model assumes a trusted local account and toolchain and excludes shared multi-user services, concurrent writers to one working tree, live cross-device sync, and local adversaries.
- [Work modes and default tailoring](chapters/work-modes.md). Choose a project engagement mode (`greenfield`, `migrated`, or `external_overlay`), work profile, and risk floor for changes ranging from routine edits to combined releases.
- [Glossary](chapters/glossary.md). Look up shared terms defined in the [glossary records](glossary.json).

![Work profile selection and owner release boundary](docs/profile-selection.svg)

*The `quick`, `change`, `mission`, and `release` profiles tailor checks; only the owner can authorize a release (`AoU-5`).*

### Implementation

- [Design documentation and traceability](chapters/documentation.md). Keep design records, requirements, implementation, and verification synchronized with drift checks and example-page standards.
- [Rust guidelines](chapters/rust.md). Use Rust by default for shipped behavior and apply [CritX's adaptation of Microsoft's rules](chapters/rust.md#baseline-and-adaptation) and the workspace lint table.
- [Scripting guidelines](chapters/scripting.md). Limit Python or TypeScript to development scripts or thin host bindings, and prefer WebAssembly from the shared Rust crate for web applications.
- [Configuration best practices](chapters/configuration.md). Trace inherited settings to their source, distinguish missing from invalid overrides, and preserve user intent across versions.
- [Diagnostics and exit codes](chapters/diagnostics.md). Explain failures with actionable next steps, distinguish warnings from errors, preserve machine contracts, and bound logs.

### Verification

- [Assurance and verification strategy](chapters/assurance.md). Connect each release claim to bound evidence across engagement modes, select verification strengths (`V1`–`V5`), track four coverage dimensions, and state what remains untested.
- [Assurance-driven design](chapters/assurance-driven-design.md). Apply [Foundation's design model](https://critx.ai/foundation/assurance-driven-design/) and the `CX-ADD-*` rules to state falsifiable claims, challenge assumptions, and examine the repository handoff offline.
- [Formal verification](chapters/verification.md). Select a proof method by language, check its bounds and assumptions, and separate offline receipt examination from independent replay.
- [Cross-platform code and testing](chapters/platforms.md). Plan native suites for each supported target and verify execution environments, target measurements, and instrumentation equivalence.

### Lifecycle

- [Enforcement](chapters/enforcement.md). Run identical check definitions locally and in CI, shrink the lint ratchet, and document exceptions with justification classes.
- [Maintenance](chapters/maintenance.md). Pin, update, version, and review policy revisions across repositories.
- [Rollout and guideline decisions](chapters/rollout.md). Pilot checks in one repository before expanding CI and inspect the recorded guideline decisions.
- [Release policy](policies/release.md). Check which public writes and release operations require owner authorization before publishing.

## Pin the guidelines in a repository

Record the full guidelines commit and the policy `version` from `guidelines.json` in the project or its [external overlay](chapters/work-modes.md#choose-a-project-engagement-mode). For an overlay, keep all settings outside the target checkout and apply them to staged inputs only.

For a Cargo workspace, copy [workspace lints](lints/workspace-lints.toml) into the root `Cargo.toml` and have members inherit them or carry a complete copy with [declared exceptions](chapters/rust.md#lint-baseline) so CI can check out the pinned commit and verify your effective tables. Repositories without a root `Cargo.toml` skip the Cargo lint setup.

A `critx-guidelines.lock` file binds the full commit and policy version to separate digests for normative policy files and all indexed sources; see [pinning and updating](chapters/maintenance.md#pinning-and-updating) for digest boundaries and lint update rules.

To give coding agents selective progressive-disclosure access to the threat model, work profiles, rule records, and check boundaries without loading `public/agents/all.txt` upfront, install [`skills/critx-guidelines`](skills/critx-guidelines/SKILL.md) with `critx-workflow host install --host claude-code|agy --root <project> --tools <bin-dir> --source-root workflow=<path> --source-root guidelines=<path>`, or copy `skills/critx-guidelines/` into your agent skills directory and set `CRITX_GUIDELINES=<path>`.

For Rust CI, copy the [workflow template](ci/workflow-template.yml), [nextest configuration](ci/nextest.toml), and [`ci/cert_gate.py`](ci/cert_gate.py). Trigger targets via a CI branch or manual dispatch, requesting every release-blocking target for each release candidate. The template tests consumer workspaces with the toolchain in `rust-toolchain.toml` (Rust 1.100.1), and its header documents how the hosted images differ from the tested native systems (`CX-TEST-CI-ENV`).

The template runs `critx-cert` (`0.3.0`) offline to compare `nextest` discovery with JUnit reports. When both `ci/cert_gate.py` and `assurance-case.json` are present, it checks `assurance-case.json` for completeness via `ci/cert_gate.py`; when `.critx/handoff/add-bundle.json` and `.critx/handoff/inventory.json` are staged, CERT also examines the handoff with the `critx.add-bundle/2` reader.

## Policy revision

Source revision 74 expands the [offline source checks](#verify-sources-and-guide-output) and records the [examination boundary](evidence/gaps.md) alongside the evidence. The normative policy digest remains unchanged.

Policy `1.3.0` aligns the [ADD handoff](chapters/assurance-driven-design.md#enforcing-the-repository-handoff) with version `0.4.0` of `critx-wire` (`CX-ADD-GRAPH-IMPACT`, `CX-ADD-BUNDLE-GATE`). The `critx.add-bundle/2` format separates the observed repository graph (`critx.repo-graph/2`) from its optional architectural overlay (`critx.repo-graph-overlay/1`), and CritX Workflow summarizes the graph in a session brief (`critx.repo-brief/1`). The policy clarifies [when incremental checks can reuse results](rules/trace.json) and extends the [Kani harness requirement](rules/verify.json) to selected ReGen and Workflow kernels (`CX-TRACE-IMPACT`, `CX-VERIFY-SCOPE`).

A [verification recipe](chapters/verification.md#offline-examination-and-independent-replay) (`critx.verification-recipe/1`) specifies the inputs, tool pins, steps, and expected results for independent replay. For [cross-platform and target execution checks](chapters/platforms.md#check-the-execution-environment-and-probe-effects), `CX-VERIFY-TARGET` limits measurement claims to the environment recorded in `critx.target-measurement/1`, and `CX-VERIFY-EQUIV` requires evidence of binary identity or behavioral equivalence in `critx.instrumentation-equivalence/1` before an instrumented run can support a claim about the shipped binary. Under `CX-TEST-CI-ENV`, deterministic build, rendering, link, and script checks remain gating in CI while [live UI and browser diagnostics](chapters/platforms.md#separate-ui-and-browser-diagnostics-in-ci) run in a separate, informational job.

Under [assurance-driven design](chapters/assurance-driven-design.md) (`G13`), identify an observation that would overturn the design before consequential or severe implementation. Use ReGen to keep projections tied to their sources, CritX Workflow to coordinate checks, and CritX CERT to examine frozen evidence offline.

![Assurance-driven design cycle and gates](docs/add-cycle.svg)

*At any of the six `CX-ADD-*` gates, a failed assumption reopens the affected claim in the central GSN argument.*

The policy applies to both existing and new implementations, including how they read, resolve, validate, and write configuration. Use Rust by default for every shipped implementation — from local computations to services and web applications — and keep Python or TypeScript for development or thin bindings to independently changing hosts. For the web, prefer WebAssembly from shared Rust, limit JavaScript or TypeScript to browser bindings and presentation, and replace existing scripts when stable behavior, repeated use, safety, or service reliability warrants it. The tested Rust toolchain is Rust 1.100.1, and the workflow template expects consumer workspaces pinned to that version.

The [release policy](policies/release.md) limits routine pushes to private remotes. A named public contribution flow covers only its branch or fork push and pull request, never a default-branch landing. The owner may acknowledge release operations individually or in a named batch, either in the conversation driving the work or in a recorded release authorization; an unfinished batch resumes in a later session while its bytes and destinations still match and the owner has not withdrawn permission.

The [decision records](decisions.json) state how the policy resolves each issue, and each policy revision appends a `history` entry listing every changed record and the reason for the change. Verification strengths and release-type activities in the [Assurance chapter](chapters/assurance.md) render from [verification records](verification.json). Resolve check IDs in the runner's trusted catalog and verify the results for the selected inputs and targets before crediting a check.

## Build from source

Install [ReGen](https://regen.critx.ai/) 2.2.0 from [crates.io](https://crates.io/crates/regen-cli/2.2.0) with Rust 1.100.1 and Cargo's bin directory on `PATH`.

```sh
rustup toolchain install 1.100.1 --profile minimal
cargo +1.100.1 install regen-cli --version "=2.2.0" --locked
```

To build the guide with the [Linux container](https://regen.critx.ai/guide/start/#run-the-container), run Docker from the repository root.

```sh
docker run --rm --network=none --user "$(id -u):$(id -g)" -v "$PWD:/work" ghcr.io/critx-ai/regen:v2.2.0 run --root .
```

For an offline installation, use a [ReGen checkout](https://github.com/CritX-AI/ReGen) at `../ReGen` with the locked dependencies cached locally. The checkout defaults to `v2.2.0`. Set `REGEN_COMMIT` to the full SHA when testing a reviewed commit.

```sh
git -C ../ReGen checkout --detach "${REGEN_COMMIT:-v2.2.0}"
cargo +1.100.1 install --locked --offline --path ../ReGen/crates/regen-cli
```

With either Cargo installation, build the guide from the repository root.

```sh
regen run --root .
```

ReGen reads the current records and renders the guide offline with the [component shell](regen/shell-library/library.json). The shell code uses the MIT License; the [CritX mark](regen/shell-library/NOTICE.txt) has separate terms. Open `public/index.html` for the HTML guide or `public/agents/all.txt` for the agent edition. Treat `public/` as disposable build output; never edit generated rule tables or agent text by hand.

## Verify sources and guide output

Run `python3 ci/verify_sources.py` from the repository root with Python 3.11 or later. The verifier recomputes the [offline receipt](evidence/source-verification.json) from local sources. It checks the Microsoft commit and text digest against the [frozen 1.2.0 criteria](cert/baseline-1.2.0-policy.json), verifies the MIT notice and resolves each rule to its [group or individual decision](upstream/decisions.json). Of the 90 pinned rules, 23 have individual entries and 67 inherit their group's decision by heading.

The verifier checks definition IDs, citations, explicit glossary links and rule verification methods. It parses the workspace lint tables and resolves profile checks to activities. Each activity must name at least one catalog check and specify a valid obligation, scope and freshness for each release type. The [examination boundary](evidence/gaps.md) identifies the results that require hosted jobs, consumer runs or human review.

Policy `1.3.0` preserves all 30 criteria with updated version and status expectations, then adds `prefix-add` for [the new rule family](rules/add.json). The schema digest covers the sorted, compact JSON map from role to path and file SHA-256; only the [rules schema](schema/rules.schema.json) changed.

Use `python3 ci/verify_sources.py --guide public` to compare every file with two fresh builds from separate `git archive HEAD` exports. CI preserves any committed tree for comparison. For a release, run the comparison at the tagged commit with the staged guide directory as the argument; rebuilding in that directory first would overwrite the bytes under test.

## Examine the bound sources

Install [CritX CERT](https://critx.ai/cert) 0.3.0 from [crates.io](https://crates.io/crates/critx-cert/0.3.0) with the features used for the [assessment](evidence/assessment.json). This version supports `0.2.x` and `0.3.x` contract readers.

```sh
cargo +1.100.1 install critx-cert --version "=0.3.0" --locked --features cli,mcp,review-graph,archive,db-snapshots,transformation-receipts
EVIDENCE_EXAMINER="$(command -v critx-cert)"
```

Run both checks from the repository root.

```sh
"$EVIDENCE_EXAMINER" assess guidelines.json --input cert-input.json --reader critx.guidelines/2 --policy cert/policy.json --view baseline:guidelines.json=cert-input.json --format json
"$EVIDENCE_EXAMINER" assurance-case-check assurance-case.json --input cert-input.json --format json
```

`assess` checks the bound bytes, schemas, IDs, cross-references, upstream pins and policy criteria. `assurance-case-check` exits `0` only for a complete, passing [argument](assurance-case.json). An open challenge can leave `completeness` unknown (exit `1`) even when structure and evidence bindings pass. To trace a specific open or disputed goal, run `critx-cert analyze assurance-case.json --input cert-input.json --reader critx.assurance-case/2 --gsn <ID>` with that goal's ID.

Read the objection and follow the challenged inference before using the result. For example, two local builds can agree without establishing that the delivered guide matches either build.

Reading the assessment or building the guide requires no examiner. Without the pinned CLI, report the bound sources as unexamined. These examinations neither run the checks in a consuming repository nor grant acceptance or release authority.

## Rebind after a reviewed change

Without the pinned examiner, leave the assessment, double-build comparison and `cert-input.json` unchanged. Report the bound sources as unexamined.

The two commands above evaluate a proposed policy on its own terms rather than proving it preserves the governing policy. When reviewing a policy change, bind the governing base inventory via `--view baseline:guidelines.json=BASE_INVENTORY` and the governing policy bytes as a separate key via `--policy BASE_POLICY_KEY`. Supply planned version or upstream-pin expectations independently instead of copying them from the proposal, and inspect obligation changes before adoption; a proposal cannot clear a base obligation by deleting it.

`cert-input.json` is a flat `critx.inventory/1` of selected original files, not a consumer lock. Because the examiner reads this inventory without discovering its closure, refresh the bindings from the repository root after review. The case uses the source receipt, assessment and double-build comparison. Generated guide trees and local settings stay outside the inventory.

After reviewing changes to the offline checks or their inputs, regenerate the source receipt with `python3 ci/verify_sources.py --write-receipt`. Bind the verifier, frozen policy and receipt in both inventories and update the receipt digest in Sn7 and Sn8 before assessing the selection.

To renew directly with the pinned examiner, use the same order as the maintainer command below. Keep Sn6, Sn7 and Sn8 attached to G2, G6, CG1 and CG2 while detaching Sn3 through Sn5, then reattach Sn3 through Sn5 in the final case. Recompute each selected file's byte length and SHA-256, excluding the assessment and double-build comparison under renewal. Save the passing `assess` JSON as `evidence/assessment.json`, then compare the guide with the two exports. Record the compared paths, sizes, digests, tool identity and assessment digest in `evidence/double-build.json`. Attach the solutions, advance the case revision, restore both evidence entries, rebind the final inventory and repeat both examinations.

Build the maintainer command in a [CritX Workflow](https://critx.ai/workflow) 0.2.0 checkout with the `guidelines-evidence` feature and locked dependencies.

```sh
cargo build --locked --offline -p critx-workflow --no-default-features --features guidelines-evidence --bin critx-guidelines-evidence
```

Add the directory containing the built command to `PATH`, and from the Guidelines checkout set `REVISION` to the reviewed commit while leaving the preceding case, inventory, assessment, and double-build comparison intact. Set `EVIDENCE_EXAMINER` and `REGEN` to resolved absolute paths to regular executable files outside the export (for example via `readlink -f`, not symlinks), because `critx-guidelines-evidence` rejects symlinks for `--examiner` and `--regen`. Set `EXAMINER_SHA256` and `REGEN_SHA256` to their expected SHA-256 digests from the trusted build records, and set `REGEN_COMMIT` to the full [ReGen build](#build-from-source) commit or the exact tag (`v2.2.0`) for a tagged build.

```bash
set -eo pipefail
work=$(mktemp -d)
mkdir "$work/reviewed"
git archive "$REVISION" | tar -xf - -C "$work/reviewed"
critx-guidelines-evidence --source "$work/reviewed" --out "$work/renewal" \
  --examiner "$EVIDENCE_EXAMINER" --examiner-sha256 "$EXAMINER_SHA256" \
  --regen "$REGEN" --regen-sha256 "$REGEN_SHA256" --regen-commit "$REGEN_COMMIT"
```

To revise the argument as well, pass `--case-draft FILE` with a reviewed direct successor of the exported case. Increment its revision number by one and set `predecessor_sha256` to `sha256:` followed by the digest of the exact preceding file. Keep that draft with the intermediate case so a reader can follow the revision chain.

The command writes the renewal outside the export:

1. Detach solutions Sn3–Sn5, reopen their goals and examine the selected sources without relying on the evidence under renewal. The intermediate case cites the exact preceding case.
2. Build the public guide twice from the same bound inputs in fresh directories. Compare the output population and every file byte for byte.
3. Attach the assessment and comparison, link the final case to the intermediate revision and examine the final inventory and case.

Inspect the intermediate case, both final reports, and the inventory changes. Exit `0` puts the four replacement files in `$work/renewal/staged/`, whereas exit `3` puts them in `$work/renewal/open/` when policy checks, case structure, and evidence bindings pass while the argument remains incomplete. You can retain those files together for further development, without counting the renewal as a complete argument; on refusal, correct the reported cause and use a new output directory.

After choosing a revision, copy all four files together into the reviewed tree and repeat both examinations above. The command never updates a consumer lock or publishes a guide, so compare any shipped tree with the rebuild separately.

## License

The policy and code use the [MIT License](LICENSE). The upstream copy retains [Microsoft's MIT notice and license](upstream/LICENSE-MIT-microsoft.txt). See the [notice](NOTICE.md) for the CritX artwork.
