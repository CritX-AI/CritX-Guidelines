"""Exercise the offline checks against the repository and in-memory changes."""

import json
import unittest
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch

from ci import verify_sources


@contextmanager
def edited_record(name: str) -> Iterator[dict]:
    path = Path(name)
    document = verify_sources.record(path)
    read = verify_sources.read

    def read_copy(source: Path) -> bytes:
        return json.dumps(document).encode() if source == path else read(source)

    with patch.object(verify_sources, "read", read_copy):
        yield document


def bundle_activity(verification: dict) -> dict:
    return next(row for row in verification["activities_by_release_type"] if row["id"] == "add-bundle")


class VerifySourcesTests(unittest.TestCase):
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
