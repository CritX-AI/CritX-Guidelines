"""Check the local policy and optionally compare a guide with two HEAD builds."""

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from collections.abc import Iterator
from pathlib import Path

BASE = Path("cert/baseline-1.2.0-policy.json")
BASE_SHA256 = "08ce245661a4d56a1a90653ed07b9a113cd95803ab684e296d55e77622404197"
BASE_SCHEMAS_SHA256 = "2054024e554f85912f482d7a579b7728c1b1658ebc1dd9bedcdbf899d89f5146"
BASE_RULES_SCHEMA_SHA256 = "30093d0cb7f1cd045b521a1fd53cf6c1947d291cae79c3f33cf865d103c81d22"
RULES_SCHEMA_SHA256 = "3c9629c8c730a3c167efeb252368cc00a53d01ff01f96218a5a4440195784221"
SCHEMAS_SHA256 = "4b4842a4b152ecbc47737b17280447180baf625c75ddfeaf3dcbd8636b4a859a"
MIT_SHA256 = "7df20dcdf9197e9945c14858d41c60f11b52b93e5b69e2b63416b874d598d322"
# Only the 67 rules inherited by heading in 1.3.0 may lack an individual
# entry. Pin their sorted IDs so a deleted entry cannot become implicit.
INHERITED_ANCHORS_SHA256 = "21921c638f0f0bbe0f6a5f89e53a3b6dd1bfed653a9ed53d25a3a2cffb5c9f80"
RECEIPT = Path("evidence/source-verification.json")
ADD_RULE_IDS = [
    "CX-ADD-CLAIM-FIRST", "CX-ADD-CHALLENGE", "CX-ADD-GRAPH-IMPACT",
    "CX-ADD-TRANSFORM", "CX-ADD-SEPARATION", "CX-ADD-BUNDLE-GATE",
]
# Match complete IDs, leaving family prefixes such as CX-ADD- and CX-ADD-* intact.
CITATION = re.compile(
    r"\b(?:(?P<rules>CX-[A-Z0-9-]+)|(?P<assumptions_of_use>AoU-[0-9]+)|(?P<goals>G[0-9]+)"
    r"|(?P<decisions>D-OPEN-[0-9]+)|(?P<classes>J-[A-Z-]+)|(?P<upstream>M-[A-Z0-9-]+))\b(?!-)"
)
GLOSSARY_LINK = re.compile(r"\[\[([^\[\]|\r\n]*)(?:\|[^\[\]\r\n]*)?\]\]")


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


def text_fields(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, child in value.items():
            yield key
            yield from text_fields(child)
    elif isinstance(value, list):
        for child in value:
            yield from text_fields(child)


def indexed_files(pattern: str, paths: list[str]) -> list[Path]:
    files = sorted(Path(".").glob(pattern))
    require(isinstance(paths, list) and bool(files) and [path.as_posix() for path in files] == sorted(paths),
            f"{pattern} files differ from the index")
    return files


def canonical(value: object) -> bytes:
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


def upstream_partition(source: str, adoption: dict) -> tuple[set[str], set[str]]:
    # In the pinned text, fenced Rust and TOML examples also contain "# " lines.
    anchors = {}
    heading = ""
    fenced = False
    for line in source.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and line.startswith("# "):
            heading = line[2:].strip()
        elif not fenced and (match := re.match(r"^## .*\{ #(M-[A-Z0-9-]+) \}", line)):
            key = match[1]
            require(key not in anchors, f"duplicate Microsoft heading #{key}")
            anchors[key] = heading
    require(bool(anchors) and not fenced, "check the pinned Microsoft headings and code fences")

    # Each heading has one group default. Within that group an explicit
    # override may also appear in ids, or be the only mention of the rule.
    headings = set()
    named = set()
    decisions = ("adopt", "tailor", "drop")
    for group in adoption["groups"]:
        require(group["decision"] in decisions, "invalid Microsoft group decision")
        titles = group["upstream_headings"]
        require(isinstance(titles, list) and bool(titles), "missing Microsoft group headings")
        for title in titles:
            require(nonblank(title) and title in anchors.values(), f"unresolved Microsoft group heading {str(title)[:128]!r}")
            require(title not in headings, f"duplicate Microsoft group heading {title!r}")
            headings.add(title)
        ids = group["ids"]
        require(isinstance(ids, list) and all(map(nonblank, ids)) and len(ids) == len(set(ids)),
                "duplicate or invalid Microsoft group IDs")
        require(isinstance(group["rules"], list), "expected a list of Microsoft rule overrides")
        overrides = []
        for row in group["rules"]:
            require(isinstance(row, dict) and nonblank(row.get("id")) and row.get("decision") in decisions,
                    "invalid Microsoft rule override")
            overrides.append(row["id"])
        require(len(overrides) == len(set(overrides)), "duplicate Microsoft rule override")
        for key in sorted(set(ids).union(overrides)):
            require(key not in named, f"duplicate Microsoft rule {key[:128]} across groups")
            require(key in anchors, f"unresolved Microsoft heading #{key[:128]}")
            require(anchors[key] in titles, f"{key} belongs to {anchors[key]}")
            named.add(key)
    for key, title in anchors.items():
        require(title in headings, f"unmapped Microsoft rule {key} under {title}")
    inherited = sorted(anchors.keys() - named)
    require(digest(canonical(inherited)) == INHERITED_ANCHORS_SHA256,
            "upstream/decisions.json: unmapped or reclassified rule, restore the explicit Microsoft rule IDs for 1.3.0")
    return set(anchors), named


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
    anchors, named = upstream_partition(source.decode("utf-8"), adoption)
    cited = set()
    for family in rules.values():
        for rule in family["rules"]:
            cited.update(rule.get("upstream", []))
    require(bool(cited), "no upstream references to check")
    for name in sorted(cited):
        require(name in anchors, f"unresolved Microsoft heading #{name[:128]}")
    return {"decisions_sha256": digest(read(decisions)), "commit": pin["commit"], "text_sha256": digest(source),
            "resolved_anchors": sorted(anchors), "named": len(named), "inherited_by_heading": len(anchors - named),
            "license": "MIT License, Microsoft Corporation", "license_sha256": MIT_SHA256}


def nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def collect_ids(rows: list, location: str, seen: dict[str, str]) -> None:
    require(isinstance(rows, list) and bool(rows), f"{location}: expected definitions")
    for i, row in enumerate(rows):
        here = f"{location}/{i}"
        key = row.get("id") if isinstance(row, dict) else None
        require(nonblank(key), f"{here}: missing ID")
        if key in seen:
            raise ValueError(f"duplicate ID {key[:128]!r} at {seen[key]} and {here}")
        seen[key] = here


def check_ids(rules: dict, records: dict) -> tuple[dict, dict[str, set[str]]]:
    groups = {
        "goals.json": ["goals", "assumptions_of_use"],
        "justifications.json": ["classes"],
        "verification.json": ["levels", "activities_by_release_type"],
        "decisions.json": ["decisions"],
        "glossary.json": ["domains", "entries"],
    }
    seen = {}
    counts = {}
    definitions = {}
    groups.update({name: ["rules"] for name in rules})
    for path, fields in groups.items():
        document = rules[path] if path in rules else records[path]
        for field in fields:
            location = f"{path}#/{field}"
            rows = document[field]
            collect_ids(rows, location, seen)
            counts[location] = len(rows)
            definitions.setdefault(field, set()).update(row["id"] for row in rows)
    receipt = {"unique": len(seen), "definitions": counts,
               "source_sha256": {name: digest(read(Path(name))) for name in groups}}
    return receipt, definitions


def check_references(index: dict, rules: dict, profiles: dict, records: dict,
                     definitions: dict[str, set[str]]) -> dict:
    def check_citations(path: str, text: str) -> None:
        for match in CITATION.finditer(text):
            require(match[0] in definitions[match.lastgroup], f"{path}: unresolved citation {match[0][:128]}")

    def check_links(path: str, text: str) -> int:
        count = 0
        for match in GLOSSARY_LINK.finditer(text):
            require(match[1] in definitions["entries"], f"{path}: unknown glossary term {match[1][:128]!r}")
            count += 1
        return count

    for name, family in rules.items():
        for rule in family["rules"]:
            if "serves" in rule:
                goals = rule["serves"]
                require(isinstance(goals, list) and bool(goals), f"{name}: {rule['id']}.serves needs goal IDs")
                for goal in goals:
                    require(nonblank(goal) and goal in definitions["goals"],
                            f"{name}: {rule['id']}.serves cites unknown goal {str(goal)[:128]}")

    adoption = "upstream/decisions.json"
    for name, document in (rules | profiles | records | {adoption: record(Path(adoption))}).items():
        if name == "decisions.json":
            # History can refer to retired IDs and whole rule families.
            document = document["decisions"]
        for field in text_fields(document):
            check_citations(name, field)

    release = Path("policies/release.md")
    require(index["release_policy"] == release.as_posix(), "restore the indexed release policy")
    chapters = indexed_files("chapters/*.md", index["chapters"])
    hashes = {}
    entries = records["glossary.json"]["entries"]
    links = sum(check_links("glossary.json", field) for field in text_fields(entries))
    for path in [*chapters, release]:
        data = read(path)
        text = data.decode("utf-8")
        hashes[path.as_posix()] = digest(data)
        check_citations(path.as_posix(), text)
        links += check_links(path.as_posix(), text)
    return {"glossary_links": links, "citation_namespaces": sorted(CITATION.groupindex), "source_sha256": hashes}


def check_add_contract(rules: dict, records: dict) -> dict:
    goals = records["goals.json"]["goals"]
    verification = records["verification.json"]
    require(any(goal["id"] == "G13" and goal.get("title") == "Assurance-driven design" for goal in goals),
            "goals.json: restore G13 (Assurance-driven design)")
    require("rules/add.json" in rules, "restore rules/add.json and its index entry")
    family = rules["rules/add.json"]["rules"]
    require([rule["id"] for rule in family] == ADD_RULE_IDS,
            "rules/add.json: restore the six CX-ADD rules in policy order")
    for rule in family:
        key = rule["id"]
        require(isinstance(rule.get("serves"), list) and "G13" in rule["serves"],
                f"rules/add.json: {key} must serve G13")
        for field in ("statement", "rationale"):
            require(nonblank(rule.get(field)), f"rules/add.json: restore {key}.{field}")

    release_types: dict[str, str] = {}
    collect_ids(verification["release_types"], "verification.json#/release_types", release_types)
    require(list(release_types) == ["development", "candidate", "release"],
            "verification.json: restore development, candidate and release in order")
    bundles = [row for row in verification["activities_by_release_type"] if row["id"] == "add-bundle"]
    require(len(bundles) == 1, "verification.json: expected one add-bundle activity")
    bundle = bundles[0]
    catalog = bundle.get("catalog_checks")
    require(isinstance(catalog, list) and "add-check" in catalog,
            "verification.json: restore add-check in add-bundle.catalog_checks")
    obligations = {}
    for phase in ("candidate", "release"):
        column = bundle.get(phase)
        require(isinstance(column, dict) and column.get("obligation") == "required",
                f"verification.json: set add-bundle.{phase}.obligation to required")
        obligations[phase] = column["obligation"]
    return {
        "goal": "G13", "rules": ADD_RULE_IDS, "rule_fields": ["statement", "rationale", "checked_by"],
        "activity": bundle["id"], "catalog_check": "add-check", "obligations": obligations,
        "release_types": {
            "namespace": "verification.json#/release_types", "ids": list(release_types),
            "unique": len(release_types),
            "scope": "Release types name obligation columns. Activity IDs name rows in "
                     "verification.json#/activities_by_release_type and domain IDs classify terms in "
                     "glossary.json#/domains. Column IDs are unique within their own namespace.",
        },
    }


def check_lints(index: dict) -> dict:
    path = Path("lints/workspace-lints.toml")
    require(index["lints"] == path.as_posix(), "restore the indexed workspace lints")
    data = read(path)
    document = tomllib.loads(data.decode("utf-8"))
    warn_group = {"level": "warn", "priority": -1}
    baseline = {
        "rust": {
            "unsafe_code": "forbid", "unsafe_op_in_unsafe_fn": "deny",
            "rust_2018_idioms": warn_group,
            "unexpected_cfgs": {"level": "warn", "check-cfg": ["cfg(kani)"]},
            **dict.fromkeys((
                "missing_debug_implementations", "unused_qualifications", "redundant_imports",
                "redundant_lifetimes", "unused_lifetimes", "trivial_numeric_casts",
                "ambiguous_negative_literals", "dead_code_pub_in_binary",
            ), "warn"),
        },
        "clippy": {
            "correctness": {"level": "deny", "priority": -1},
            **dict.fromkeys(("suspicious", "complexity", "perf", "style", "pedantic"), warn_group),
            "todo": "deny", "unimplemented": "deny",
            **dict.fromkeys((
                "unwrap_used", "expect_used", "panic", "dbg_macro", "indexing_slicing", "allow_attributes",
                "allow_attributes_without_reason", "undocumented_unsafe_blocks", "map_err_ignore",
                "unused_result_ok", "ignore_without_reason", "non_std_lazy_statics",
            ), "warn"),
        },
        "cargo": {"unused_dependencies": "deny"},
    }
    binary_clippy = {"pedantic": {"level": "allow", "priority": -1}}
    metadata = {"critx-guidelines": {"binary-only": {"lints": {"clippy": binary_clippy}}}}

    # Rust 1.100.1 warns by default. Admit at most one explicit spelling.
    unused_must_use = "rustc default (warn)"
    match document:
        case {"workspace": {"lints": {"rust": dict() as rust}}}:
            for lint in ("unused_must_use", "unused-must-use"):
                if lint in rust:
                    unused_must_use = rust[lint]
                    require(unused_must_use in ("warn", "deny", "forbid"),
                            f"{path}: {lint} must preserve the unused_must_use warning")
                    baseline["rust"][lint] = unused_must_use
                    break

    def check_table(table: object, expected: dict, location: str = "") -> None:
        if not isinstance(table, dict):
            raise ValueError(f"{path}: restore table {location}")
        prefix = f"{location}." if location else ""
        for key in table:
            require(key in expected, f"{path}: remove unexpected key {prefix + key[:128]!r}")
        for key, setting in expected.items():
            name = prefix + key
            value = table.get(key)
            if isinstance(setting, dict):
                check_table(value, setting, name)
            else:
                require(type(value) is type(setting) and value == setting,
                        f"{path}: restore {name} to {setting!r}")

    check_table(document, {"workspace": {"lints": baseline, "metadata": metadata}})
    return {"sha256": digest(data), **{group: len(settings) for group, settings in baseline.items()},
            "binary_only_clippy": len(binary_clippy), "unused_must_use": unused_must_use}


def check_lints_and_profiles(index: dict, rules: dict, profiles: dict, verification: dict) -> dict:
    lints = check_lints(index)
    # Use the activity enums from the schema whose digest check_policy verified.
    columns = record(Path(index["schemas"]["verification"]))["$defs"]["activity_rule"]["properties"]
    phases = [row["id"] for row in verification["release_types"]]
    activities = verification["activities_by_release_type"]
    for activity in activities:
        key = activity["id"]
        catalog = activity.get("catalog_checks")
        require(isinstance(catalog, list) and bool(catalog) and all(map(nonblank, catalog))
                and len(set(catalog)) == len(catalog),
                f"verification.json: {key}.catalog_checks needs distinct nonblank check IDs")
        for phase in phases:
            column = activity.get(phase)
            require(isinstance(column, dict) and column.keys() == columns.keys(),
                    f"verification.json: restore the {key}.{phase} obligation, scope and freshness")
            for field, spec in columns.items():
                require(column[field] in spec["enum"], f"verification.json: invalid {key}.{phase}.{field}")

    activity_ids = {row["id"] for row in activities}
    for name, profile in profiles.items():
        defaults = profile.get("defaults")
        require(isinstance(defaults, dict) and defaults.get("release_type") in phases,
                f"{name}: unknown defaults.release_type")
        checks = profile.get("checks", [])
        require(isinstance(checks, list), f"{name}: checks must be an array of activity IDs")
        for key in checks:
            require(nonblank(key) and key in activity_ids, f"{name}: unknown activity {str(key)[:128]}")
        require(len(set(checks)) == len(checks), f"{name}: duplicate activity")

    checked_rules = 0
    for name, family in rules.items():
        for rule in family["rules"]:
            checks = rule.get("checked_by")
            location = f"{name}: {rule['id']}.checked_by"
            require(isinstance(checks, list) and bool(checks), f"{location} needs a verification method")
            for check in checks:
                require(isinstance(check, dict) and check.get("kind") in ("tool", "review") and nonblank(check.get("by")),
                        f"{location} needs a tool or review method with a nonblank by field")
            checked_rules += 1
    return {"lints": lints, "activities": len(activities), "checked_rules": checked_rules,
            "profiles_sha256": {name: digest(read(Path(name))) for name in profiles}}


def verify_sources() -> bytes:
    index = record(Path("guidelines.json"))
    policy = check_policy(index)
    rules = {path.as_posix(): record(path) for path in indexed_files("rules/*.json", index["records"]["rules"])}
    profiles = {path.as_posix(): record(path) for path in indexed_files("profiles/*.json", index["profiles"])}
    records = {}
    for role in ("goals", "justifications", "verification", "decisions", "glossary"):
        name = f"{role}.json"
        require(index["records"][role] == name, f"guidelines.json: restore the {name} binding")
        records[name] = record(Path(name))
    ids, definitions = check_ids(rules, records)
    upstream = check_upstream(index, policy, rules)
    definitions["upstream"] = set(upstream["resolved_anchors"])
    result = {
        "scope": "Offline checks of policy and schema baselines, Microsoft rule dispositions, IDs, citations, "
                 "glossary links, workspace lints, profiles, activities, rule verification methods and the ADD contract",
        "verifier_sha256": digest(read(Path(__file__))),
        "index_sha256": digest(read(Path("guidelines.json"))),
        "policy": policy, "ids": ids, "add_contract": check_add_contract(rules, records),
        "upstream": upstream,
        "references": check_references(index, rules, profiles, records, definitions),
        "lints_and_profiles": check_lints_and_profiles(index, rules, profiles, records["verification.json"]),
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
    parser.add_argument("--guide", "--compare-guide", type=Path,
                        help="compare this complete guide tree with both clean builds")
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
