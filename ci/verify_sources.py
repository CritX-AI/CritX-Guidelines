"""Check the local policy and optionally compare a guide with two HEAD builds."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

BASE = Path("cert/baseline-1.2.0-policy.json")
BASE_SHA256 = "08ce245661a4d56a1a90653ed07b9a113cd95803ab684e296d55e77622404197"
BASE_SCHEMAS_SHA256 = "2054024e554f85912f482d7a579b7728c1b1658ebc1dd9bedcdbf899d89f5146"
BASE_RULES_SCHEMA_SHA256 = "30093d0cb7f1cd045b521a1fd53cf6c1947d291cae79c3f33cf865d103c81d22"
RULES_SCHEMA_SHA256 = "3c9629c8c730a3c167efeb252368cc00a53d01ff01f96218a5a4440195784221"
SCHEMAS_SHA256 = "4b4842a4b152ecbc47737b17280447180baf625c75ddfeaf3dcbd8636b4a859a"
MIT_SHA256 = "7df20dcdf9197e9945c14858d41c60f11b52b93e5b69e2b63416b874d598d322"
RECEIPT = Path("evidence/source-verification.json")


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read(path: Path) -> bytes:
    limit = 64 * 1024 * 1024
    size = path.stat().st_size
    require(size <= limit, f"{path}: budget=bytes observed={size} ceiling={limit} next=reduce the file size")
    return path.read_bytes()


def unique_object(pairs: list[tuple]) -> dict:
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key {key[:128]!r}")
        result[key] = value
    return result


def record(path: Path) -> dict:
    value = json.loads(read(path).decode("utf-8"), object_pairs_hook=unique_object)
    require(isinstance(value, dict), f"{path}: expected an object")
    return value


def canonical(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def check_policy(index: dict) -> dict:
    require(digest(read(BASE)) == BASE_SHA256, f"restore the frozen 1.2.0 policy in {BASE}")
    expected = record(BASE)
    criteria = {row["id"]: row for row in expected["criteria"]}
    changes = {"version": "1.3.0", "status": "release"}
    for key, value in changes.items():
        criteria[key]["expected"] = value
        require(index[key] == value, f"guidelines.json: expected {key} {value}")
    added_criteria = [
        {"id": "prefix-add", "check": "binding_field_equals", "path": "rules/add.json",
         "pointer": "/prefix", "expected": "CX-ADD-"},
    ]
    expected["criteria"].extend(added_criteria)
    policy = Path("cert/policy.json")
    require(index["checks"]["policy"] == policy.as_posix(), "restore the indexed examiner policy")
    require(canonical(record(policy)) == canonical(expected),
            "cert/policy.json: restore the 1.2.0 criteria with the planned version, status and appended prefix-add")
    schemas = {}
    for role, name in index["schemas"].items():
        require(re.fullmatch(r"schema/[a-z-]+\.schema\.json", name) is not None, "invalid schema path")
        schemas[role] = [name, digest(read(Path(name)))]
    require(schemas.get("rules") == ["schema/rules.schema.json", RULES_SCHEMA_SHA256],
            "restore the 1.3.0 schema/rules.schema.json path and bytes")
    baseline_schemas = dict(schemas, rules=["schema/rules.schema.json", BASE_RULES_SCHEMA_SHA256])
    require(digest(canonical(baseline_schemas)) == BASE_SCHEMAS_SHA256,
            "restore the frozen 1.2.0 schema roles, paths and bytes for the seven unchanged roles")
    require(digest(canonical(schemas)) == SCHEMAS_SHA256, "restore the 1.3.0 schema roles, paths and bytes")
    return {
        "baseline_sha256": BASE_SHA256, "policy_sha256": digest(read(policy)),
        "criteria_preserved": len(criteria), "changed_expectations": changes,
        "added_criteria": [row["id"] for row in added_criteria],
        "baseline_schemas_sha256": BASE_SCHEMAS_SHA256,
        "schemas": schemas, "schemas_sha256": SCHEMAS_SHA256,
        "commit": criteria["pin-commit"]["expected"], "text_sha256": criteria["pin-digest"]["expected"],
    }


def check_upstream(index: dict, policy: dict, rules: dict) -> dict:
    pin = index["upstream"]
    text = Path("upstream/microsoft-pragmatic-rust-guidelines.txt")
    license_file = Path("upstream/LICENSE-MIT-microsoft.txt")
    decisions = Path("upstream/decisions.json")
    adoption = record(decisions)
    require(pin["file"] == adoption["file"] == text.as_posix() and
            pin["decisions"] == decisions.as_posix() and pin["licence_file"] == license_file.as_posix(),
            "restore the indexed Microsoft source paths")
    require(pin["commit"] == adoption["commit"] == policy["commit"], "Microsoft commit pins disagree")
    source = read(text)
    require(digest(source) == pin["sha256"] == policy["text_sha256"], "Microsoft text digest mismatch")
    require(pin["licence"] == "MIT" and digest(read(license_file)) == MIT_SHA256,
            "restore the Microsoft Corporation MIT notice and license")
    anchors = set(re.findall(r"^## .*\{ #(M-[A-Z0-9-]+) \}", source.decode("utf-8"), re.M))
    cited = set()
    for group in adoption["groups"]:
        cited.update(group["ids"])
        cited.update(row["id"] for row in group["rules"])
    for family in rules.values():
        for rule in family["rules"]:
            cited.update(rule.get("upstream", []))
    # Tailoring notes and rationales also name rules outside the structured lists.
    for document in [adoption, *rules.values()]:
        cited.update(re.findall(r"\bM-[A-Z0-9-]+", json.dumps(document)))
    require(bool(cited), "no upstream references to check")
    for name in sorted(cited):
        require(name in anchors, f"unresolved Microsoft heading #{name[:128]}")
    return {"decisions_sha256": digest(read(decisions)), "commit": pin["commit"], "text_sha256": digest(source), "resolved_anchors": sorted(cited),
            "license": "MIT License, Microsoft Corporation", "license_sha256": MIT_SHA256}


def check_ids(rules: dict) -> dict:
    groups = {
        "goals.json": ["goals", "assumptions_of_use"],
        "justifications.json": ["classes"],
        "verification.json": ["levels", "activities_by_release_type"],
        "decisions.json": ["decisions"],
        "glossary.json": ["domains", "entries"],
    }
    seen = {}
    counts = {}
    groups.update({name: ["rules"] for name in rules})
    for path, fields in groups.items():
        document = rules[path] if path in rules else record(Path(path))
        for field in fields:
            location = f"{path}#/{field}"
            rows = document[field]
            require(isinstance(rows, list) and rows, f"{location}: expected definitions")
            counts[location] = len(rows)
            for i, row in enumerate(rows):
                key = row["id"]
                here = f"{location}/{i}"
                require(isinstance(key, str) and key, f"{here}: missing ID")
                if key in seen:
                    raise ValueError(f"duplicate ID {key[:128]!r} at {seen[key]} and {here}")
                seen[key] = here
    return {"unique": len(seen), "definitions": counts,
            "source_sha256": {name: digest(read(Path(name))) for name in groups}}


def verify_sources() -> bytes:
    index = record(Path("guidelines.json"))
    policy = check_policy(index)
    rules = {path.as_posix(): record(path) for path in sorted(Path("rules").glob("*.json"))}
    require(rules and sorted(rules) == sorted(index["records"]["rules"]), "rule files differ from the index")
    result = {
        "scope": "Offline comparison with policy 1.2.0 and local Microsoft sources",
        "verifier_sha256": digest(read(Path(__file__))),
        "index_sha256": digest(read(Path("guidelines.json"))),
        "policy": policy, "upstream": check_upstream(index, policy, rules), "ids": check_ids(rules),
    }
    return (json.dumps(result, indent=2, sort_keys=True) + "\n").encode()


def tree(root: Path) -> dict:
    files = {path.relative_to(root).as_posix(): path for path in root.rglob("*") if path.is_file()}
    for key in ("index.html", "agents/all.txt"):
        require(key in files and files[key].stat().st_size > 0, f"{root}: missing or empty {key}")
    return files


def compare_guide(guide: Path) -> None:
    with tempfile.TemporaryDirectory() as work:
        trees = [tree(guide)]
        for number in ("first", "second"):
            root = Path(work) / number
            archive = root.with_suffix(".zip")
            subprocess.run(["git", "archive", "--format=zip", "-o", archive, "HEAD"], check=True)
            with zipfile.ZipFile(archive) as export:
                export.extractall(root)
            output = root / "public"
            if output.exists():
                committed = output.rename(root.with_suffix(".committed"))
                trees.append(tree(committed))
            subprocess.run(["regen", "run", "--root", "."], cwd=root, check=True)
            trees.append(tree(output))
        for key in sorted(set().union(*trees)):
            for files in trees:
                require(key in files, f"guide file population differs at {key}")
            expected = trees[0][key].read_bytes()
            require(all(files[key].read_bytes() == expected for files in trees[1:]),
                    f"guide bytes differ at {key}")
        print(f"Matched {len(trees[0])} files in {guide} and two clean HEAD builds.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--guide", type=Path, help="compare this complete guide tree with both clean builds")
    parser.add_argument("--write-receipt", action="store_true", help="renew the offline source receipt")
    args = parser.parse_args()
    receipt = verify_sources()
    if args.write_receipt:
        RECEIPT.write_bytes(receipt)
    else:
        require(read(RECEIPT) == receipt, f"{RECEIPT} is stale. Review the changed sources and renew it.")
    if args.guide:
        compare_guide(args.guide)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError, RecursionError, subprocess.CalledProcessError) as error:
        sys.exit(f"Source verification failed: {error}")
