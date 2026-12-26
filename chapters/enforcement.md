# Enforcement

Run the same check definitions locally and in CI, scoped to the affected change and release type. Execute them directly or through a test runner so ordinary CI needs no daemon, database, or browser; opt into durable campaigns only when native execution needs restartable recovery.

## Where checks run

| Where | What to do |
| --- | --- |
| Local work | Run affected checks before handing off a change. Use the host validation guard where available (or platform resource and process limits) with a dedicated Cargo target directory per active validation; keep routine edit-test-fix loops free of manual gates. |
| Local pre-commit | In the release repository layout, run `.githooks/pre-commit` for applicable local checks on `main` (or when `CRITX_PRE_COMMIT=1` is set), including offline `critx-cert` assurance-case verification when `critx-cert` is installed; routine feature branches skip it by default. |
| CI | Use the shared `ci/workflow-template.yml` (CX-TEST-CI-ENV), requesting targets via a CI branch or manual dispatch and comparing against trusted base rules. Select affected lint, test, proof, trace, and documentation checks, and run offline `critx-cert` examination over `nextest` discovery vs. JUnit reports, `assurance-case.json`, and staged `critx.add-bundle/1` handoffs; keep release trains and publication jobs out of routine CI. |
| Native and release checks | Run planned suites and feature sets across supported targets on enrolled runners, which accept sources and run catalog suites without prompting. Count every missing required cell as unexamined, never as a pass. |

Verify check availability before relying on a result; [`GAPS.md`](../GAPS.md) lists checks current tools cannot yet perform. A recorded test observation can support its own claim while another required check remains unavailable, without ever counting as a pass for that unrun obligation.

For commands, hooks and services, [exercise the diagnostic contract](diagnostics.md#check-the-boundary) in the host that receives the result. A successful build alone says nothing about a tool's error output.

## Ratchet

Track existing violation sites by lint, crate, file, and item. New crates start empty, no change may introduce a new site, and fixing a site removes it from the baseline in the same change. Absence from a Linux-only scan does not prove a Windows-only site disappeared; require an invocation covering that target or bound source confirming removal. At release, enforce the kernel zero-violation threshold in CX-RUST-LINTS (D-OPEN-01) while non-kernel crates continue shrinking their [[ratchet|ratchet]].

## Deterministic checks

In a consumer repository, set `GUIDELINES_ROOT` to the guidelines checkout and [pin the policy](maintenance.md#pinning-and-updating) with `critx-workflow guidelines update --from "$GUIDELINES_ROOT"`. In CI, add `--check` to detect drift without changing the lock or lint settings. Follow every `checked_by` entry for each applicable rule. A tool result alone cannot settle a review finding.

```regen-diagram
{
  "format": "regen.diagram/1",
  "id": "enforcement",
  "title": "From policy pin to offline examination",
  "description": "Evaluate each check named by the rule. A deviation needs a site-specific reason and supplies no pass credit.",
  "root": "checks",
  "views": [{
    "id": "checks",
    "title": "Rule checks and deviations",
    "description": "A rule can require both a tool result and review. Bind the results and any exceptions to the same delivery.",
    "size": "fit",
    "layout": {"kind": "flowchart", "direction": "down"},
    "nodes": [
      {"id": "update", "label": "critx-workflow guidelines update", "description": "Pin the selected guidelines commit and policy version in the consumer.", "data": {"kind": "start"}},
      {"id": "lock", "label": "critx-guidelines.lock", "description": "In CI, compare both digests and effective lint settings with --check.", "data": {"kind": "step"}},
      {"id": "method", "label": "Check kind?", "technical": "checked_by", "description": "Follow each entry for the applicable rule, including both paths when it names both kinds.", "data": {"kind": "decision"}},
      {"id": "tool", "label": "Run automated checks", "description": "Keep missing or unavailable checks unexamined.", "data": {"kind": "step"}},
      {"id": "review", "label": "Review the delivery", "description": "Review-only rules rely entirely on these findings.", "data": {"kind": "step"}},
      {"id": "results", "label": "Collect findings", "data": {"kind": "merge"}},
      {"id": "deviation", "label": "Deviation?", "data": {"kind": "decision"}},
      {"id": "reason", "label": "Review the J-* class and reason", "description": "Check the site and the fields required by the class. A deferral leaves the claim open.", "data": {"kind": "step"}},
      {"id": "cert", "label": "critx-cert", "technical": "offline examination", "description": "Examine the frozen inventory without invoking producers.", "data": {"kind": "end"}}
    ],
    "edges": [
      {"id": "pin", "from": "update", "to": "lock"},
      {"id": "select", "from": "lock", "to": "method"},
      {"id": "automated", "from": "method", "to": "tool", "label": "tool"},
      {"id": "judgment", "from": "method", "to": "review", "label": "review"},
      {"id": "reports", "from": "tool", "to": "results"},
      {"id": "findings", "from": "review", "to": "results"},
      {"id": "assess", "from": "results", "to": "deviation"},
      {"id": "exception", "from": "deviation", "to": "reason", "label": "yes"},
      {"id": "direct", "from": "deviation", "to": "cert", "label": "no"},
      {"id": "examine", "from": "reason", "to": "cert"}
    ]
  }]
}
```

Pin static checks to the exact tools, configuration, inputs and target. Run them offline. For empirical checks, record the environment, limits and seeds as applicable. Retain every attempt. A pass after a failure on unchanged inputs leaves the obligation unmet. A verified infrastructure interruption permits a retry.

## Justification classes

Every deviation requires a defined justification class rather than free text alone. Open every `#[expect(…, reason)]`, crate exception, and deferral reason with a class ID followed by the site-specific rationale.

```regen-include
justification-classes
```

Review deviations per release from a generated [[justification-inventory|justification inventory]] grouped by class, crate, and rule, checking each class's required fields: `J-TEST` applies only to test code, and `J-PERFORMANCE` cites a measurement. For `J-DEFERRED`, verify the target release, reopening trigger, and owner planning-authorization reference. A candidate may list "authorization pending," but until the inventory cites the owner's authorization, the entry defers nothing: the activity or site remains outstanding and a release cannot carry it. Verify that each reason fits its specific site, and never claim automated inventory coverage until the check exists.

## Human- and agent-tailored transformations

ReGen turns the same policy records into chapter tables with linked definitions for readers and a compact `agents/all.txt` for agents. Cite stable rule IDs in reviews and findings so either audience can locate the governing requirement.

## Review and acceptance

Review [consequential and severe changes](work-modes.md#classify-the-change) independently and bind findings to the exact delivered bytes in `critx.review/1`. Changing a gate or its trust boundary is itself at least `consequential`.

Match every [[evidence-basis-criterion|evidence-basis criterion]] to its frozen check definition, current verifier inputs, policy, and required targets. A valid CI report never covers changed verifier inputs, an untested target, or an older commit when an activity requires the release commit. Missing or stale required support remains unmet, and owner-only judgments remain pending. Neither an examination nor a fulfilled decision authorizes a release.
