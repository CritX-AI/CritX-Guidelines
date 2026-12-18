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

Select suites for the code you actually ship. A fixture exercising Clippy does not establish product lint coverage; report any target or feature set without a bound result as unexamined (GAPS.md row 15).
