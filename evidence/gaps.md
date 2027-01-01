# Examination boundary and external evidence

The offline examination covers the files selected for CritX Guidelines. [`cert-input.json`](../cert-input.json) binds each reviewed file by path, byte length and SHA-256. A result applies only to its bound inputs (CX-VERIFY-FRESH).

- [`ci/verify_sources.py`](../ci/verify_sources.py) checks the policy and schema baselines, Microsoft pins, license and rule dispositions, definition IDs, citations and explicit glossary links. The [source receipt](source-verification.json) also records checks of the parsed Rust and Clippy settings (CX-RUST-UNSAFE, CX-RUST-LINTS), profile references, activity obligations, rule verification methods and assurance-driven design requirements.
- [`evidence/assessment.json`](assessment.json) records how `critx-cert assess` checked the selected records against their schemas and policy criteria, including the structure and evidence bindings of the case with the solutions under renewal detached.
- [`evidence/double-build.json`](double-build.json) links the assessment to a comparison of paths and file bytes across two fresh local guide builds, including assets and agent text.

| Outside the offline examination | Evidence needed |
| --- | --- |
| Hosted CI and deployed publication | Job results and artifacts for the selected commits, plus a byte comparison of the deployed guide with clean builds from its published revision (CX-DOC-CLAIMS). |
| Consumer target campaigns, fuzzing and physical qualification | Results for the consuming repository's inputs, targets and features, fuzzing logs and corpus digests, and qualification records for the required bench or device (CX-VERIFY-TARGET). |
| Human review and domain acceptance | Review of semantic fidelity and architectural assumptions against the delivered bytes, and a separate domain acceptance decision. |
