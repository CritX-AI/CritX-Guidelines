# Diagnostics and exit codes

A conversion can finish even if the tool cannot install the result. A check can finish and find an unmet requirement. Tell the caller which operation finished, what they can rely on and what they can safely do next.

The [diagnostic rules](#diagnostic-rules) apply to existing and new commands, libraries, services, hooks and user interfaces. Use the same outcome to produce the human explanation, the machine record and the host status.

## Explain a failure

Name the operation and the affected input first. Give the relevant location, cause and corrective action. A user can act on “Cannot read `inputs.json`: permission denied. Check read access to that file.” A stack trace or an operating system error number alone leaves the user to identify the file.

For a [[bound|limit]], identify the resource in `budget`, report `observed` and `ceiling` in the same units and give a concrete remedy in `next` (CX-RUST-BOUNDS). If the limit is configurable, identify the effective setting and where to change it. If the format fixes the limit, describe how to reduce the input or choose another representation. A [size guide](https://regen.critx.ai/guide/workload-size/) can explain the tradeoffs; keep the immediate remedy in the diagnostic (CX-DOC-DIAG-ERROR).

Use a stable code for automation, a precise location for correction and a short message for the person reading it. Preserve `code`, `message`, `where` and `next` across equivalent CLI and MCP refusals (CX-RUST-REFUSE). The [worker-count example](configuration.md#distinguish-missing-from-invalid) shows how to identify a setting without dumping the configuration. A library returns the outcome to its caller, which chooses the presentation. Report the same cause once.

## Decide whether to warn

Ask whether the requested result still meets its contract (CX-DOC-DIAG-WARNING).

| Observation | Outcome and action |
| --- | --- |
| An optional reading preference cannot be saved. | Apply the preference on this page. Explain that it may not persist and how to enable storage. |
| A required input is unreadable. | Refuse the operation. Name the input and explain how to restore access. |
| A check completed with an unmet obligation. | Return the finding with the evidence that supports it. Keep the obligation open. |
| The connection closed after a write began. | Identify the last confirmed state. Check the destination or recovery record before repeating the write. |

Label a nonfatal warning, state the consequence and name the available remedy. Show it where the user acts. In a web interface, announce status changes without stealing focus. Group repeated warnings by cause and report how many occurrences you omitted when the count is known.

## Preserve the caller's contract

Document the exit codes for the command, including the distinction between an unfavorable result and a request that could not be examined. For example, `critx-cert assurance-case-check` returns `0` for a complete passing case, `1` for failed or unknown obligations and `2` for a refusal or usage error. ReGen uses `5` for a limit and `8` for an installation or recovery that needs attention. Interpret these numbers in the context of the command that returned them (CX-DOC-DIAG-EXIT).

- Write the requested result to stdout. If the caller asked for JSON or a protocol frame, even a refusal must follow that interface. Put progress and explanatory text on stderr or the host's diagnostic channel. Use the documented warning field when one exists.
- Keep an editor hook's decision separate from its process status. An MCP request can fail while the session stays open. Orderly end of input between requests closes the session; a truncated request is a different outcome.
- Check the final write and flush. A consumer that closes a pipe early must not trigger a panic. If the destination failed, return the documented failure status without claiming that the user received the result. Do not retry an uncertain external effect automatically.

## Choose what to log

Start with the least detail needed to diagnose the operation (CX-DOC-DIAG-LOG). Use `error` for an operation that failed, `warning` for a usable result with a limitation, `info` for a useful state change and `debug` or `trace` only when explicitly requested. A quiet library can pass structured events to a caller-supplied sink. It does not need its own logger.

Use an operation or request identifier to correlate events. Preserve the location the user needs to fix the input, but exclude unrelated machine paths. Never log tokens, pairing codes, full environment variables, raw documents or entire argument lists, even in a debug trace. Escape embedded newlines and terminal controls in displayed values. Use the format's serializer for machine records so that escaping does not change the underlying value.

Bound individual events and repeated output. Keep persistent logs in local user state outside shared repositories, with a size limit and retention period. Keep diagnostic logs out of deterministic results and [assurance evidence](assurance.md) unless the evidence contract explicitly selects and binds them.

## Diagnostic rules

```regen-include
rules-diagnostics
```

## Check the boundary

1. Run a successful operation, an optional degradation where supported, a well-formed negative result and an invalid request. Capture the process status, stdout and stderr separately. Check the actual destination as well as the message.
2. Parse the complete machine response with its consumer. Compare the code, location, outcome and corrective action across equivalent frontends. Check that the warning leaves the result usable and a refusal leaves no false success.
3. Exercise the exact limit and the first value above it. Check that plain runs, evidence-recording runs, CLI and MCP agree on the budget, values and remedy. Repeat with a long name, a line break and a terminal control. Confirm the remedy survives truncation and the value cannot create a second log entry.
4. Use a disposable secret marker and inspect normal and verbose outputs. Reject any disclosure. Test a closed pipe and a failed destination separately. If a change reached the destination, confirm the recovery advice before trying it again.
