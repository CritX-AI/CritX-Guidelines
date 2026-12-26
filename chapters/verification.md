# Formal verification

Choose a proof method by the failure you need to rule out. Bounded model checking covers all modeled executions within explicit limits. Deductive verification establishes a property under stated hypotheses. Both depend on how closely the checked program and its assumptions match production.

## Verification routes by language

Use the [verification strength](assurance.md#verification-strength) assigned to each [[claim|claim]]. Independent review (`V1`) checks intent and scope in all three languages. For an existing proof, recover its intent before citing it in the [[gsn-argument|GSN argument]] (CX-VERIFY-INTENT). The Rust kernel requirements in CX-VERIFY-SCOPE still apply.

| Method | C | C++ | Rust |
| --- | --- | --- | --- |
| Specification examples (`V2`) | Unity cases, run directly or through CTest | GoogleTest cases, run directly or through CTest | nextest cases and golden outputs |
| Systematic tests and analysis (`V3`) | Boundary tests and fuzzing with sanitizers, plus `cppcheck` | Property tests and fuzzing with sanitizers, plus `clang-tidy` or `cppcheck` | Boundary and property tests, fuzzing, Clippy and Miri on supported paths |
| Bounded model checking (`V4`) | CBMC harness against the production function | CBMC harness for the supported language subset and concrete template instantiations | Kani harness against the production function |
| Deduction or model agreement (`V5`) | [Frama-C WP](https://www.frama-c.com/fc-plugins/wp.html) on ACSL contracts or Lean 4 agreement with C | Lean 4 agreement with C++ or source-derived SMT obligations | Lean 4 agreement with Rust or source-derived SMT obligations |

Reconcile the test population with execution reports at the same granularity. A CTest entry that starts a test binary establishes one invocation. To claim every GoogleTest or Unity case ran, compare case IDs from discovery with individual outcomes.

Use static diagnostics to identify paths worth exercising. Sanitizers and Miri cover the paths the tests execute. Record assumptions about foreign code at each language boundary (CX-RUST-UNSAFE). A clean analysis report alone cannot establish systematic test coverage.

## Check the limits of a proof

For a bounded proof, match the target's integer widths, build options and input limits to production. Check that callers enforce the input [[bound|bound]] and that the harness can reach the assertion after applying all assumptions. With CBMC, use [separate runs for coverage and unwinding assertions](https://manpages.debian.org/testing/cbmc/cbmc.1.en.html#Standard_Checks) on the same harness and bounds. A coverage witness establishes reachability. The property run must also complete with sufficient unwinding (CX-VERIFY-CLAIM, CX-VERIFY-RUN).

For a deductive proof over source, connect the function's preconditions to its callers. For C, retain the ACSL contract, memory model and Frama-C WP results for every required verification condition. For a pinned SMT solver, preserve the translation from source to formulas, the arithmetic semantics and the outcome of each obligation. An unknown result or timeout leaves that obligation open.

For a separate model, compare the implementation and model at the production interface. Include invalid encodings, rejection behavior and state changes. Keep the Lean build (`lake build`) and axiom report with the theorem (CX-VERIFY-CLEAN). Sampled vectors support `V2` or, for systematic input classes, `V3`. Only exhaustive agreement transfers the theorem to the implementation over that domain (CX-VERIFY-TIE).

## Check the execution environment and probe effects

Production harnesses (CX-VERIFY-ADJACENT) and exhaustive model agreement (CX-VERIFY-TIE) connect a proof to the implementation. A proof that a controller selects the correct output can still leave the physical response time open.

For a [[target-measurement|target measurement]], compare the observed environment with the one the claim requires (CX-VERIFY-TARGET). Software-in-the-loop (SIL) simulation can exercise the control logic while omitting interrupt latency. If the claim requires a hardware-in-the-loop (HIL) bench or an embedded target, a SIL result leaves that obligation open. Check the sample count, clock domain and channel scale before interpreting a timing margin.

For [[instrumentation-equivalence|instrumentation equivalence]], first compare the measured and shipped binary digests (CX-VERIFY-EQUIV). If they differ, align the paired traces by stimulus and initial state. Matching final outputs can hide a fault latch that tripped and cleared between samples. Check the deadline and probe overhead separately whenever the claim limits timing.

```regen-diagram
{
  "format": "regen.diagram/1",
  "id": "execution-evidence",
  "title": "Paired runs across environments",
  "description": "Use the same stimuli for each pair. A hardware claim needs a new measurement in the required environment.",
  "root": "pairs",
  "views": [{
    "id": "pairs",
    "title": "Behavior and timing by environment",
    "description": "Compare traces within each required environment. Moving to a bench or device requires new runs.",
    "size": "fit",
    "layout": {
      "kind": "data_flow",
      "lanes": [{"id": "baseline", "label": "Baseline"}, {"id": "common", "label": "Paired measurements"}, {"id": "probes", "label": "With probes"}],
      "steps": [{"id": "input", "label": "Inputs"}, {"id": "build", "label": "Run"}, {"id": "sil", "label": "SIL simulation"}, {"id": "hil", "label": "HIL bench"}, {"id": "device", "label": "Embedded target"}]
    },
    "nodes": [
      {"id": "corpus", "label": "Shared stimulus corpus", "description": "Pair runs by stimulus and starting state.", "group": "common", "stage": "input", "data": {"kind": "component", "role": "input"}},
      {"id": "shipped", "label": "Uninstrumented binary", "description": "Identify the shipped artifact for this environment by digest.", "group": "baseline", "stage": "build", "data": {"kind": "component"}},
      {"id": "instrumented", "label": "Instrumented binary", "description": "Identify the probe build and check isolation from the control loop.", "group": "probes", "stage": "build", "data": {"kind": "component"}},
      {"id": "simulation", "label": "Compare paired traces", "technical": "sil_simulation", "description": "Simulated behavior leaves required hardware measurements open.", "group": "common", "stage": "sil", "data": {"kind": "component"}},
      {"id": "bench", "label": "Check bench samples", "technical": "hil_bench", "description": "Compare the new trace pair and bench measurements against the planned limits.", "group": "common", "stage": "hil", "data": {"kind": "component", "role": "external"}},
      {"id": "target", "label": "Check device budgets", "technical": "embedded_target", "description": "Use the device clock to check deadlines and probe overhead alongside behavior.", "group": "common", "stage": "device", "data": {"kind": "component", "role": "external"}}
    ],
    "edges": [
      {"id": "baseline-run", "from": "corpus", "to": "shipped", "label": "stimuli"},
      {"id": "probe-run", "from": "corpus", "to": "instrumented", "label": "stimuli"},
      {"id": "reference", "from": "shipped", "to": "simulation", "label": "trace"},
      {"id": "observed", "from": "instrumented", "to": "simulation", "label": "trace"},
      {"id": "bench-run", "from": "simulation", "to": "bench", "label": "rerun"},
      {"id": "target-run", "from": "bench", "to": "target", "label": "rerun"}
    ]
  }]
}
```

The claim determines which environments need measurements. Keep the original samples and traces with the [bound evidence](assurance.md#bind-evidence-across-projects). Check [reader availability](../GAPS.md) for `critx.target-measurement/1` and `critx.instrumentation-equivalence/1` before crediting offline examination.

## Offline examination and independent replay

CritX Workflow selects checks from the trusted catalog, records each attempt and stages the originals with `critx-workflow handoff`. Bind the production sources, harnesses, contracts or models, dependency locks, `proof-tools.toml`, target configuration, original reports and any replay recipe by key, length and digest in the [[inventory|inventory]] (`critx.inventory/1`). Keep the two uses of that inventory separate (CX-ADD-SEPARATION).

| Question | Operation | Evidence to retain |
| --- | --- | --- |
| What did the original run report? | CritX CERT examines a frozen proof receipt with `critx-cert verify --reader critx-proof-receipt/1`. Use `critx-cert test` for JUnit and discovery, and `critx-cert assess` for SARIF against the selected baseline. Offline examination executes no producer. | The original receipt, reports and `critx.examination/1` result with any unmet obligations |
| Can an independent run reproduce the result? | A replay-capable CERT installation uses a separately selected [[verification-recipe|verification recipe]] (`critx.verification-recipe/1`). It materializes an isolated checkout from the verified inventory, repeats the selected steps offline with the pinned tools and writes outputs to fresh scratch space. | A separate run record and comparison of check IDs, bounds and outcomes with the originals, including missing or differing results |

The trusted plan selects the executable, reader and comparison policy. The recipe and reports cannot grant execution authority (AoU-6). Preserve both attempts and leave any disputed result open.

Check `critx-cert capabilities` for installed readers. CritX CERT 0.3.0 provides [opt-in replay](../GAPS.md) through `critx-cert repeat` with `--allow-exec` and explicit `--tool DRIVER=ABS_PATH` bindings.

## Rules

```regen-include
rules-verify
```
