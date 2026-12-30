# Core values and engineering culture

Our engineering practices are shaped by a culture based upon our core values. These are consistently applied across CritX repositories and are a key element for contributors and users.

[CritX Foundation](https://critx.ai/foundation/) defines the underlying philosophy, [assurance-driven design](https://critx.ai/foundation/assurance-driven-design/), wire inventories, and protocol schemas.

Four core values shape how we design systems, weigh evidence, and collaborate.

## Integrity

Dependable work begins with facts. We resolve uncertainties up front, make assumptions explicit, preserve raw inputs as they are, keep missing or failed checks distinct from verified ones, and refuse to hide unresolved gaps behind reassuring summaries.

## Respect

Tools exist to support accountable people, never to replace their judgment or extract their attention. We favor local custody, privacy by default, quiet interfaces, and direct technical criticism aimed at arguments rather than individuals.

## Discernment

Sound judgment requires knowing where observation ends and inference begins. We separate what a check measured from what an argument assumes, and we keep automated verdicts distinct from human responsibility.

## Balance

Rigor endures only when it scales with consequence. We bound complexity and resource use up front so capabilities grow only as fast as people can understand, verify, and maintain them.

These core values are adapted from [jan.toennemann.net/about](https://jan.toennemann.net/about).

## Collaborative practice and intellectual honesty

Sound verification requires a team culture where people report defects early and examine hard tradeoffs without manufactured urgency. Integrity, respect, and balance apply to daily engineering habits as strictly as to software architecture.

Engineers and owners surface uncertainties, residual risks, and failures openly while errors remain contained. Teams protect uninterrupted deep-work blocks and keep review queues sustainable; overloaded review loads turn independent inspection into ceremony. Verify claims against original bytes rather than automated consensus, move high-stakes or ambiguous disagreements from terse asynchronous threads to direct human conversation, and recognize sustained stewardship — maintenance, documentation, and thorough review — alongside shipped features.

## Attention and interface restraint

Interface restraint puts balance and respect into practice across command-line tools, documentation shells, and review workbenches. Every control earns its place by supporting the active inspection or decision task.

- Dedicate each view to one primary task and share a consistent navigation and transport shell across pages; strip decorative chrome and controls that compete for attention.
- Default to silent operation without unsolicited alerts, badges, or popups; any notification channel requires explicit user opt-in.
- Keep motion under user control: prohibit unsolicited autoplay loops, and honor `prefers-reduced-motion` across all transitions.
- Separate preview from commitment: hover or keyboard focus may preview neighboring context or metadata, whereas changing state, navigating, or committing an action requires an explicit click, tap, or keyboard activation.
- Store appearance, text spacing, and navigation visibility in local user-controlled preferences; never record reading telemetry or infer settings from behavioral tracking.

## Multimodal parity

Different readers examine the same system visually, structurally, or as plain text. Tools and [manuals](documentation.md#documentation-guidelines) present identical bound facts across complementary views so no single representation excludes careful inspection.

Interactive dependency graphs and [[gsn-argument|GSN diagrams]] pair directly with keyboard-navigable text outlines, structured tables, unmodified Markdown downloads, and plain-text agent indexes (`agents/all.txt`). Every selection, inspection, and navigation path operates on equal footing across pointer, touch, and keyboard input. Readers adjust density locally through relaxed text spacing, collapsible navigation rails, on-page outlines, and expandable `<details>` sections without leaving the document.

## Transparency, offline custody, and AI boundaries

Automated checks earn reliance only when a reader can inspect the exact inputs, rules, and ceilings behind each outcome. Every tool verdict traces back to original bytes rather than black-box authority.

- Expose the bound inputs, active limits, and remaining [check gaps](../GAPS.md) behind every automated verdict so readers distinguish verified facts from unexamined scope.
- Keep source records, schemas, session folds, and rendered guides under local, offline custody without remote telemetry or engagement scoring.
- Enforce an explicit AI boundary across all [roles](use-case.md#roles): models assist drafting, exploration, repository-graph indexing, and isolated cross-family technical criticism, while named human owners hold judgment, Domain Acceptance, and [release authorization](../policies/release.md).
- Keep objections visible through handoff: when a [[critic|critic]] or [[reviewer|reviewer]] disputes a claim or transformation, retain the challenge alongside the exact bound records it concerns until evidence resolves it ([assurance-driven design](assurance-driven-design.md)).
