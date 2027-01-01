# Cross-platform code and testing

Back every platform claim with current passing [[platform-cell|cell]] evidence executed on that platform. Each cell covers its bound inputs, native target, OS version, feature selection, and executed cases. Record exclusions and reasons in the platform deviation register; a skipped test or a Linux pass provides zero evidence for an untested Windows or macOS case.

## Support matrix

Each release requires passing native tests on the applicable targets below. Minimum versions move upward whenever the enrolled runners upgrade (D-OPEN-12); the tested toolchain is Rust 1.100.1.

```regen-include
tested-environments
```

## Code rules

```regen-include
rules-platform
```

## Test rules

```regen-include
rules-test
```

## Native evidence by release type

The [activity table](assurance.md#activities-by-release-type) requires native `portable` suites for affected products during development, and both `portable` and `extended` suites across shipped configurations on all applicable release-blocking targets for candidates and releases. Freeze suite revision, target, features, and covered units before dispatch. Candidates may reuse a matching cell; releases require fresh cells on the release commit. Count a multi-unit cell once, and never count an infrastructure smoke run as product evidence.

Run suites unattended on [[enrolled-runner|enrolled runners]]. The controller verifies collection before accepting a result for the original cell, attempt, and input digests. Missing or unstarted cells stay in the required population, and late or duplicate replies never replace the selected attempt. Retain every attempt: a passing retry may recover a settled infrastructure interruption, whereas a failed test on identical inputs stays on record.

Select suites for the code you actually ship. A fixture exercising Clippy does not establish product lint coverage; report any target or feature set without a bound result as unexamined (GAPS.md row 5).

## Separate UI and browser diagnostics in CI

Within the native-suite boundary of CX-TEST-CI-ENV, static builds, guide rendering, link verification, and script syntax or DOM contract checks remain gating [[deterministic-check|deterministic checks]] in CI. Live headless browser walks (Chromium, Firefox, WebDriver, or BiDi sessions) run as informational diagnostics in a separate Linux CI job rather than inside native target suite jobs.

Browser engines depend on host graphics libraries, font rasterization metrics, and compositor or driver timing outside the repository's pinned Rust, C, and C++ closure. Running them inside a native target cell couples platform qualification to browser package updates and viewport focus or scroll quirks. Non-blocking browser setup and structured warning output (CI annotations, step summaries, and retained capture artifacts where applicable) report detected layout, keyboard-navigation, and theme regressions when browser checks complete and emit explicit warnings when browser setup is unavailable, without invalidating native target evidence.

## Check the execution environment and probe effects

Production harnesses (CX-VERIFY-ADJACENT) and exhaustive model agreement (CX-VERIFY-TIE) connect a proof to the implementation. A proof that a controller selects the correct output can still leave the physical response time open.

For a [[target-measurement|target measurement]], compare the observed environment with the one the claim requires (CX-VERIFY-TARGET). Software-in-the-loop (SIL) simulation can exercise the control logic while omitting interrupt latency. If the claim requires a hardware-in-the-loop (HIL) bench or an embedded target, a SIL result leaves that obligation open. Check the sample count, clock domain and channel scale before interpreting a timing margin.

For [[instrumentation-equivalence|instrumentation equivalence]], first compare the measured and shipped binary digests (CX-VERIFY-EQUIV). If they differ, align the paired traces by stimulus and initial state. Matching final outputs can hide a fault latch that tripped and cleared between samples. Check the deadline and probe overhead separately whenever the claim limits timing.

![Shared stimulus corpus drives uninstrumented and instrumented builds into paired trace comparison in SIL simulation, followed by new paired runs on HIL benches and embedded targets.](../docs/execution-environments.svg)

The claim determines which environments need measurements. Keep the original samples and traces with the [bound evidence](assurance.md#bind-evidence-across-projects). Use `critx-cert capabilities` to check for readers of `critx.target-measurement/1` and `critx.instrumentation-equivalence/1` before crediting offline examination.
