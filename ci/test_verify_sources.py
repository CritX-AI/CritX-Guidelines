"""Exercise the offline checks against the repository and in-memory changes."""

import json
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from ci import verify_sources


@contextmanager
def edited_source(name: str, replacement: bytes | dict) -> Iterator[None]:
    path = Path(name)
    read = verify_sources.read

    def read_copy(source: Path) -> bytes:
        if source != path:
            return read(source)
        return replacement if isinstance(replacement, bytes) else json.dumps(replacement).encode()

    with patch.object(verify_sources, "read", read_copy):
        yield


@contextmanager
def edited_record(name: str) -> Iterator[dict]:
    document = verify_sources.record(Path(name))
    with edited_source(name, document):
        yield document


def bundle_activity(verification: dict) -> dict:
    return next(row for row in verification["activities_by_release_type"] if row["id"] == "add-bundle")


class VerifySourcesTests(unittest.TestCase):
    def test_upstream_partition_includes_group_defaults(self) -> None:
        upstream = json.loads(verify_sources.verify_sources())["upstream"]
        self.assertEqual(len(upstream["resolved_anchors"]), 90)
        self.assertEqual(upstream["named"], 23)
        self.assertEqual(upstream["inherited_by_heading"], 67)
        self.assertIn("M-PANIC-CONTINUATION", upstream["resolved_anchors"])

    def test_unmapped_upstream_heading(self) -> None:
        with edited_record("upstream/decisions.json") as document:
            document["groups"] = [g for g in document["groups"] if g["group"] != "Correctness"]
            with self.assertRaisesRegex(ValueError, "unmapped Microsoft rule M-PANIC-CONTINUATION"):
                verify_sources.verify_sources()

    def test_named_upstream_rule_cannot_fall_back_to_default(self) -> None:
        with edited_record("upstream/decisions.json") as document:
            document["groups"][0]["ids"].remove("M-DESIGN-FOR-AI")
            with self.assertRaisesRegex(ValueError, "explicit Microsoft rule IDs"):
                verify_sources.verify_sources()

    def test_duplicate_upstream_id_across_groups(self) -> None:
        with edited_record("upstream/decisions.json") as document:
            document["groups"][1]["ids"].append("M-DESIGN-FOR-AI")
            with self.assertRaisesRegex(ValueError, "duplicate Microsoft rule M-DESIGN-FOR-AI"):
                verify_sources.verify_sources()

    def test_unknown_upstream_override(self) -> None:
        with edited_record("upstream/decisions.json") as document:
            document["groups"][0]["rules"][0]["id"] = "M-UNKNOWN"
            with self.assertRaisesRegex(ValueError, "unresolved Microsoft heading #M-UNKNOWN"):
                verify_sources.verify_sources()

    def test_unknown_chapter_and_release_references(self) -> None:
        for path, citation, reason in (
            ("chapters/index.md", "[[no-such-term]]", "unknown glossary term 'no-such-term'"),
            ("chapters/index.md", "[[release|claim]]", "unknown glossary term 'release'"),
            ("chapters/index.md", "CX-NO-SUCH-RULE", "unresolved citation CX-NO-SUCH-RULE"),
            ("policies/release.md", "[[unknown|release]]", "unknown glossary term 'unknown'"),
            ("policies/release.md", "AoU-99", "unresolved citation AoU-99"),
        ):
            data = verify_sources.read(Path(path)) + f"\n{citation}\n".encode()
            with self.subTest(citation=citation), edited_source(path, data):
                with self.assertRaisesRegex(ValueError, reason):
                    verify_sources.verify_sources()

    def test_unknown_record_references(self) -> None:
        for path, collection, field, citation in (
            ("rules/rust.json", None, "title", "G99"),
            ("upstream/decisions.json", None, "summary", "D-OPEN-99"),
            ("profiles/quick.json", None, "name", "J-UNKNOWN"),
            ("goals.json", "goals", "statement", "CX-NO-SUCH-RULE"),
            ("justifications.json", "classes", "example", "M-UNKNOWN"),
            ("verification.json", "levels", "evidence", "AoU-99"),
            ("glossary.json", "entries", "definition", "G99"),
            ("decisions.json", "decisions", "resolution", "D-OPEN-99"),
        ):
            with self.subTest(path=path, citation=citation), edited_record(path) as document:
                row = document[collection][0] if collection else document
                row[field] += f"\n{citation}"
                with self.assertRaisesRegex(ValueError, f"unresolved citation {citation}"):
                    verify_sources.verify_sources()

    def test_unknown_link_in_glossary_definition(self) -> None:
        for link in ("[[no-such-term]]", "[[no-such-term|GSN argument]]"):
            with self.subTest(link=link), edited_record("glossary.json") as glossary:
                glossary["entries"][0]["definition"] += f"\n{link}"
                with self.assertRaisesRegex(ValueError, "unknown glossary term 'no-such-term'"):
                    verify_sources.verify_sources()

    def test_serves_requires_goal_ids(self) -> None:
        with edited_record("rules/doc.json") as family:
            family["rules"][0]["serves"] = ["AoU-1"]
            with self.assertRaisesRegex(ValueError, "serves cites unknown goal AoU-1"):
                verify_sources.verify_sources()

    def test_weakened_workspace_lints(self) -> None:
        path = "lints/workspace-lints.toml"
        source = verify_sources.read(Path(path))
        for original, replacement, lint in (
            ('unsafe_code = "forbid"', 'unsafe_code = "deny" # unsafe_code = "forbid"', "unsafe_code"),
            ("[workspace.lints.rust]", '[workspace.lints.rust]\nunused_must_use = "allow"', "unused_must_use"),
            ("[workspace.lints.rust]", '[workspace.lints.rust]\nunused-must-use = "allow"', "unused-must-use"),
            ('unwrap_used = "warn"', 'unwrap_used = "allow"', "unwrap_used"),
            ('pedantic = { level = "warn", priority = -1 }', 'pedantic = "warn"', "pedantic"),
            ('todo = "deny"', "", "todo"),
            ('unused_dependencies = "deny"', "", "unused_dependencies"),
            ('unused_dependencies = "deny"', 'unused_dependencies = "warn"', "unused_dependencies"),
            ('pedantic = { level = "allow", priority = -1 }', "", "pedantic"),
            ('pedantic = { level = "allow", priority = -1 }',
             'pedantic = { level = "allow", priority = 1 }', "pedantic"),
        ):
            data = source.replace(original.encode(), replacement.encode())
            with self.subTest(lint=lint, replacement=replacement), edited_source(path, data):
                with self.assertRaisesRegex(ValueError, lint):
                    verify_sources.verify_sources()

    def test_unexpected_lint_tables_and_overrides(self) -> None:
        path = "lints/workspace-lints.toml"
        source = verify_sources.read(Path(path))
        for table, addition, key in (
            (None, "[extra]", "extra"),
            (None, "[workspace.lints.other]", "other"),
            ("workspace.lints.rust", 'unsafe-code = "allow"', "unsafe-code"),
            ("workspace.lints.rust", 'unused_must_use = "deny"\nunused-must-use = "warn"', "unused-must-use"),
            ("workspace.lints.clippy", 'all = { level = "allow", priority = 1 }', "all"),
            ("workspace.lints.clippy", 'restriction = { level = "allow", priority = 1 }', "restriction"),
            ("workspace.lints.cargo", 'unused-dependencies = "allow"', "unused-dependencies"),
            ("workspace.metadata.critx-guidelines.binary-only.lints.clippy", 'panic = "allow"', "panic"),
        ):
            line = b"\n" + addition.encode()
            if table:
                header = f"[{table}]".encode()
                data = source.replace(header, header + line)
            else:
                data = source + line
            with self.subTest(addition=addition), edited_source(path, data):
                with self.assertRaisesRegex(ValueError, f"unexpected key .*{key}"):
                    verify_sources.verify_sources()

    def test_explicit_unused_must_use(self) -> None:
        path = "lints/workspace-lints.toml"
        source = verify_sources.read(Path(path))
        header = b"[workspace.lints.rust]"
        for key in ("unused_must_use", "unused-must-use"):
            for level in ("warn", "deny", "forbid"):
                data = source.replace(header, header + f'\n{key} = "{level}"'.encode())
                with self.subTest(key=key, level=level), edited_source(path, data):
                    lints = verify_sources.check_lints({"lints": path})
                    self.assertEqual(lints["unused_must_use"], level)

    def test_profile_requires_activity_id_and_release_type(self) -> None:
        with edited_record("profiles/change.json") as profile:
            profile["checks"] = ["regen-docs"]  # The activity ID for this catalog check is documentation.
            with self.assertRaisesRegex(ValueError, "unknown activity regen-docs"):
                verify_sources.verify_sources()
        with edited_record("profiles/quick.json") as profile:
            profile["defaults"]["release_type"] = "quick"
            with self.assertRaisesRegex(ValueError, "unknown defaults.release_type"):
                verify_sources.verify_sources()

    def test_activity_catalog_checks(self) -> None:
        for checks in ([], [" "], ["trace", "trace"]):
            with self.subTest(checks=checks), edited_record("verification.json") as verification:
                verification["activities_by_release_type"][0]["catalog_checks"] = checks
                with self.assertRaisesRegex(ValueError, "trace.catalog_checks"):
                    verify_sources.verify_sources()

    def test_activity_columns(self) -> None:
        for phase, field in (("development", "obligation"), ("candidate", "scope"), ("release", "freshness")):
            with self.subTest(phase=phase), edited_record("verification.json") as verification:
                verification["activities_by_release_type"][0][phase][field] = "unknown"
                with self.assertRaisesRegex(ValueError, f"trace.{phase}.{field}"):
                    verify_sources.verify_sources()

    def test_every_rule_names_verification_methods(self) -> None:
        for checks in ([], [{"kind": "other", "by": "CI"}], [{"kind": "review", "by": " "}]):
            with self.subTest(checks=checks), edited_record("rules/test.json") as family:
                family["rules"][0]["checked_by"] = checks
                with self.assertRaisesRegex(ValueError, "checked_by"):
                    verify_sources.verify_sources()

    def test_repository_allows_release_in_both_namespaces(self) -> None:
        receipt = json.loads(verify_sources.verify_sources())
        contract = receipt["add_contract"]
        self.assertEqual(contract["goal"], "G13")
        self.assertEqual(contract["activity"], "add-bundle")
        self.assertEqual(contract["catalog_check"], "add-check")
        self.assertEqual(contract["obligations"], {"candidate": "required", "release": "required"})
        self.assertIn("release", contract["release_types"]["ids"])
        domains = verify_sources.record(Path("glossary.json"))["domains"]
        self.assertIn("release", [row["id"] for row in domains])
        self.assertNotIn("verification.json#/release_types", receipt["ids"]["definitions"])

    def test_governing_goal(self) -> None:
        with edited_record("goals.json") as document:
            document["goals"] = [goal for goal in document["goals"] if goal["id"] != "G13"]
            with self.assertRaisesRegex(ValueError, "G13"):
                verify_sources.verify_sources()

    def test_rule_order(self) -> None:
        with edited_record("rules/add.json") as family:
            family["rules"].reverse()
            with self.assertRaisesRegex(ValueError, "CX-ADD rules in policy order"):
                verify_sources.verify_sources()

    def test_rule_content(self) -> None:
        for field, empty in (("statement", " "), ("rationale", ""), ("checked_by", [{"kind": "tool", "by": " "}])):
            with self.subTest(field=field), edited_record("rules/add.json") as family:
                family["rules"][0][field] = empty
                with self.assertRaisesRegex(ValueError, field):
                    verify_sources.verify_sources()

    def test_required_bundle_obligations(self) -> None:
        for phase in ("candidate", "release"):
            with self.subTest(phase=phase), edited_record("verification.json") as verification:
                bundle_activity(verification)[phase]["obligation"] = "report_only"
                with self.assertRaisesRegex(ValueError, rf"add-bundle\.{phase}\.obligation"):
                    verify_sources.verify_sources()

    def test_bundle_must_include_add_check(self) -> None:
        with edited_record("verification.json") as verification:
            bundle_activity(verification)["catalog_checks"] = ["other-check"]
            with self.assertRaisesRegex(ValueError, "add-check"):
                verify_sources.verify_sources()

    def test_duplicate_within_namespace(self) -> None:
        for path, field in (("glossary.json", "entries"), ("verification.json", "release_types")):
            with self.subTest(field=field), edited_record(path) as document:
                rows = document[field]
                rows[1]["id"] = rows[0]["id"]
                with self.assertRaisesRegex(ValueError, f"duplicate ID .*#/{field}/0 .*#/{field}/1"):
                    verify_sources.verify_sources()
