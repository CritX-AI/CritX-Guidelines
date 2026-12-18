# Configuration best practices

A report uses four workers on your machine and two on a colleague's. Both of you checked out the same project. Which setting won, and can you reproduce the other run without editing a shared file?

## Trace a setting to its source

Consider a report tool with this illustrative `report.toml` at the project root:

```toml
version = 2
output = "build/reports"

[profiles.base]
workers = 2
formats = ["html", "json"]

[profiles.preview]
extends = "base"
formats = ["html"]
```

The tool accepts 1 to 32 workers. Selecting `preview` inherits `workers` from `base` and replaces the entire `formats` list. The report goes to `build/reports` under the project root even if the editor launches the tool from a subdirectory.

| Source, lowest precedence first | Supplied value | Effective workers so far |
| --- | --- | --- |
| Built-in default | 1 | 1 |
| User preferences | 3 | 3 |
| Project | Omitted | 3 |
| Selected profile | 2 from `base` | 2 |
| Allowed environment variable `REPORT_WORKERS` | `4` | 4 |
| Explicit request parameter | 6 | 6 |

Without the explicit parameter, the environment explains the four-worker run. With neither override, both clients use two workers. An explanation for the last row can say `workers = 6 (request)` without printing the entire environment. Saving a change to `output` must not write `workers = 6` into the project.

## Choose a format and a home

Use the project's existing format when it represents the settings precisely. TOML suits hand-edited profiles; UTF-8 JSON suits generated records exchanged between tools. Give each file one documented interpretation. A new extension or a second parser is rarely necessary for a new setting.

Keep shared paths relative and portable. Put a machine-specific preference in the platform's user configuration directory, outside the checkout. Resolve [paths](platforms.md) where they were declared, before passing the settings to another component. Keep generated state and caches separate so clearing a cache never resets a preference.

## Distinguish missing from invalid

An absent optional preferences file leaves the defaults in effect. A path the caller selected explicitly must resolve to a readable file. A permission error is a [[refusal|refusal]] in either case.

For this example, `formats = []` would clear the list, but a report requires at least one format. Reject the empty result rather than restoring the parent's list. Reject `extends = "preveiw"` at the reference and a cycle at the edge that closes it. A misspelled key or an invalid worker count still fails when a higher layer would hide it.

![Defaults, user settings and project settings precede the selected profile. Preview inherits two workers from base and keeps only HTML. An environment value of 4 yields to a request for 6 workers. A value of 0 fails validation even with the same request.](../docs/configuration.svg)

If the environment contains `REPORT_WORKERS=0`, both CLI and MCP can return the same diagnostic:

```json
{
  "code": "workers_out_of_range",
  "where": "REPORT_WORKERS",
  "message": "Expected 1 to 32 workers.",
  "next": "Set REPORT_WORKERS to an integer from 1 to 32 or unset it."
}
```

Resolve credentials separately. A publishing profile can name an allowed credential reference; selecting the profile grants no permission to publish. If lookup fails, identify the reference and the corrective action without echoing the secret or the surrounding file.

## Preserve intent across versions

Suppose version 1 called the setting `jobs` and defaulted to two workers, while version 2 uses `workers` and defaults to one. An explicit migration can rename `jobs = 3` to `workers = 3`. For a standalone profile that relied on the old default, preserve two workers explicitly at the default's precedence. If the destination cannot express that without masking an inherited value, refuse the migration and identify the conflict.

Validate the proposed settings before replacing the selected file. If the disk fills while staging the replacement, the old file must still open. Reading a project never doubles as a migration.

## Configuration rules

```regen-include
rules-configuration
```
