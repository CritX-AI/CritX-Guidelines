# Release policy

Development is private by default. A local commit does not change the [risk class](../chapters/work-modes.md#classify-the-change) of its contents, and a mission scoped to local work stays local. Releases are `severe` from candidate preparation through promotion. Require independent plan criticism and review of the current delivery across the full release scope. Neither repository setup nor a passing build, review, or examination authorizes a release.

## Routine pushes

Limit the checked routine push path to private remotes. The checker must verify that the remote matches the designated origin, the host marks it private, anonymous reads fail, and no public mirror or push-triggered job publishes the work. Push only to a non-default branch, without tags, force, or URL substitution. If the checker cannot verify every condition, stop rather than using the routine path; refusal is never permission to bypass the check.

Pushing to a public repository is publication. It requires either the owner's authorization for that operation or a named contribution flow (a push to a non-default branch or fork plus a pull request from it), which covers only that push and that pull request.

## Release authorization

Public writes, default-branch landings, tags, pull requests, mirrors, uploads, publication, releases, deployment, signing, visibility changes, and history rewrites each require the owner's explicit acknowledgment, except the push and pull request of a named contribution flow. The owner names each operation, alone or in a named batch, either in an instruction in the conversation driving the work or in a recorded release authorization.

For every covered operation, the acknowledgment specifies the reviewed revision or artifact digest, exact action, destination, audience, consequences, and any permitted guard bypass. An acknowledged batch stays valid for its named operations until finished, including after an interruption or in a later session, provided the bytes and destinations still match and the owner has not withdrawn it; any operation outside the batch waits. Permission for a different operation or earlier work, a guard pass, and domain acceptance do not authorize this operation.

Before every public write, including the push and pull request of a contribution flow, inspect the outgoing content for scope, confidentiality, third-party rights, supported claims, and infrastructure disclosure. Before any operation requiring authorization, also verify that the outgoing bytes and destination match the owner's acknowledgment, stopping if it is missing, ambiguous, or stale. For a release, `critx.release-authorization/1` records the owner's allow or deny against the fulfilled release-column decision and exact outgoing inventory; it does not execute the operation.

Record every authorized operation individually, including each operation inside a batch. Retain its authorization reference, actual revision or artifact digest, destination, timestamp, and observed effect privately. When resuming an interrupted batch, consult those receipts so completed operations never repeat; a receipt never authorizes a new action.
