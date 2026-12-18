# Design documentation and traceability

Give every kind of design knowledge one authoritative home and generate it from code or records wherever possible. Let affected checks flag stale pages and broken links on the change that introduces them (G10).

## Design documentation

| Document | Home and form | Kept current by |
| --- | --- | --- |
| Design goals, use cases, assumptions of use | This policy (`critx-guidelines`) | Every assumption is cited by a GSN context node. |
| Architecture | A ReGen-native architecture model of components, interfaces, and dependencies (D-OPEN-06) | Compare dependencies with `cargo metadata` for claimed targets and features, compare interfaces with CLI commands and MCP capabilities, and review process and data boundaries. |
| Design decisions | One decision record per file: context, options, decision, consequences, status | Mark supersession explicitly; link GSN justification nodes to the records. |
| Concepts | A concept register marking entries implemented, partially implemented, or considered | Link each entry to its code or rationale; list missing work on partial entries. |
| Interfaces (CLI, MCP, record formats) | Generated help text, capability records, and schemas | Cite generated interfaces by digest rather than maintaining handwritten duplicates. |
| Use cases and best practices | Manuals with worked examples | Select fixture runs or argument checks against pinned tools under CX-DOC-CLAIMS. |
| Verification strategy | The [assurance chapter](assurance.md), runner catalog, and planning records | Compare selected checks and freshness rules against the pinned activities for the release type. |

## Traceability

Link design artifacts to code and verification through stable IDs. The doc-comment convention below implements D-OPEN-03 with ReGen as the collector; follow the [work-profile example](work-modes.md#from-a-spec-to-a-verified-change) to add a requirement and its first test.

| Element | ID | Linked to |
| --- | --- | --- |
| Design goal, assumption of use | `G1`…, `AoU-1`… | GSN context and top goals |
| Requirement | For example, `REQ-READER-1` | Implementation, checks, and plan criteria |
| Design decision | `D-2026-NNN` | GSN justifications; implementing modules |
| Concept | `C-NNN` | Decision records; implementing modules |
| Claim | GSN goal ID | Implementing modules; evidence |
| Implementation | Crate and module | `Implements: <ID>` in module docs |
| Verification | Qualified test, harness, or theorem path (crate, target, module, name) | `Verifies: <ID>` on the check, matched to discovery and recorded results |

```regen-include
rules-trace
```

## Drift checks

Run these checks in repository CI wherever the underlying tool exists; any missing check remains a documented gap, never a pass (see [`GAPS.md`](../GAPS.md)).

1. Compare each cited interface digest against the generated interface, listing affected pages whenever a command, MCP tool, or schema changes.
2. Compare cited digests against the exact bytes in the active baseline, run, or delivery view because one logical path can resolve to different bytes across views.
3. Run executable examples against disposable fixtures asserting exit status, result fields, or refusal codes; for examples with external or owner-authorized effects, validate arguments without executing the command (CX-DOC-CLAIMS). Select only affected examples so routine changes avoid release-wide runs.
4. Build first-party guides, showcases and capability receipts with the same project files, component library and schemas that users exercise (CX-DOC-CLAIMS). A parallel HTML, SVG or script generator can mask a broken component. Rebuild the tagged source in a clean directory and compare every path and file byte with the committed or shipped tree, including assets and agent text.
5. For [consequential and severe changes](work-modes.md#classify-the-change), bind the diff and design references in a `critx.review/1` record. Link findings to the affected code or docs and keep annotations separate from the artifact.

## Documentation guidelines

Lead main workflow pages with the task and a worked example; link detailed reference material from those pages. Render diagrams and transformed documentation with ReGen, and deliver agent guidance through MCP capability records and focused skills.

Apply the [diagnostic rules](diagnostics.md) to the implementation as well as the manual. The command's status, structured result and user-facing message must agree about what happened.

```regen-include
rules-doc
```

In review, check that the reader can find the task, follow the example, and tell which claims the results support. Check the scope of each page separately from its size. Mark glossary terms where needed and keep page and skill budgets in versioned configuration.

## Example-page standard

Use the same reading and navigation controls across the suite. Readers who follow a requirement from Workflow into CERT should recognize the controls and see which original record each product uses.

1. Open every example page in at most three sentences stating what the reader is inspecting, why it matters in its domain, and what to look at first; state the claim limit in that opening paragraph before any result appears.
2. Place one diagram or illustration above the fold that names the components, files, or stages the page discusses next. Use ReGen’s native viewer when readers can inspect evidence, navigate relationships or open a subargument. For a fixed overview, embed a legible SVG with a text alternative and no inactive controls.
3. Build examples from real permissively licensed upstream excerpts, real command outputs, and exact digests; never ship placeholder evidence or "replace this" templates. Record each pinned upstream file in a companion `provenance.json` (`upstream`, `commit`, `path`, `sha256`, `licence`, `read_on`) alongside its upstream notice, and reject modified excerpts in automated checks.
4. Name the engineering domain and the decision on each card. Identify the implementation language where readers inspect or run code. Distinguish a development-host model from the implementation on the target.
5. Include a compact steps strip showing where the current page sits in the worked example's sequence and which suite product and feature each step uses.
6. Reuse the ReGen guide shell’s components, typography and color roles. Select the owning product’s identity and the correct CritX mark for each appearance. Keep keyboard behavior, source links, reading controls and diagram navigation consistent. Distinguish review and release decisions from measurements and test results.
7. Whenever a page reports a count (such as carried requirements, executed tests, or passing obligations), state what the rest of the population is and why it was excluded or left unexecuted.
8. Verify every example page in both dark and light appearances at desktop (`1440 px`) and mobile (`390 px`) widths with zero horizontal page overflow, zero console or asset errors, and working offline navigation links.
