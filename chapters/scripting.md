# Scripting guidelines

An editor changes how it reports the selected document. A TypeScript binding can translate the new event into the same request as the CLI. Keep the document reader and the operation in [Rust](rust.md); an editor update should change only the binding.

## Decide what needs a script

| Task | Implementation |
| --- | --- |
| Generate a set of malformed files while developing a reader | Use a Python fixture generator. Users of the reader do not install Python. |
| Change the default output directory by project | Use a [configuration value](configuration.md). A different path needs no executable hook. |
| Follow a host API that changes independently of the tool | Keep a thin Python or TypeScript binding for the events and types the host supplies. |
| Add an import operation to a released tool | Implement it in Rust, even if a script helped establish the file format. |

## Share a web implementation

If the editor runs in a browser, prefer WebAssembly (WASM) compiled from the same Rust crate as the native tool. For example, let one Rust reader resolve a document selection and return either a source range or a refusal. TypeScript or JavaScript can read the browser event, call that reader and move keyboard focus to the result. It need not implement a second parser.

Exercise both builds with the same documents, including invalid selections and inputs at the limit. Compare identifiers, ranges and refusal reasons. Test keyboard navigation separately. If the browser blocks WebAssembly, a static guide can still highlight ranges that Rust computed at build time. Record the constraint and the display behavior in the binding. Do not duplicate the reader or policy checks in JavaScript.

## Keep identifiers intact

Suppose the host sends this selection:

```json
{"document": "0007", "line": 12}
```

The contract calls for a nonempty string and a positive integer no greater than 1,000,000. The identifier `"0007"` is distinct from `"7"`. Reject a numeric `document` instead of converting it to text.

In Python, `isinstance(True, int)` succeeds. Check `type(line) is int` before checking the range, or a Boolean can silently select line one. Pass the validated selection to a typed function; importing that function should not open a document.

In TypeScript, receive the message as `unknown`. Check its shape, narrow `line` to `number`, then check `Number.isSafeInteger(line)` and the range. A type assertion alone accepts `"12"`. If the operation rejects the selection, return the [[refusal|refusal]] to the editor instead of showing a successful jump.

## Retire the prototype

If a second client can reuse the same request, result and error cases, the contract is likely stable. Move recurring work with a stable contract to Rust before the next delivery. A safety check or a service that must handle repeated requests reliably can justify an earlier rewrite. Keep one-off experiments in development and port any behavior you ship (CX-SCRIPT-TRANSITION).

For the editor example, exercise both implementations with `"0007"` at lines 1 and 1,000,000. Check that `true`, `"12"`, 0 and 1,000,001 all fail at `line` without moving the cursor. Check against the contract, since two implementations can share a bug. Switch the callers together and remove the obsolete code. If host events still vary, the binding need only translate them and display the result.

## Scripting rules

```regen-include
rules-scripting
```
