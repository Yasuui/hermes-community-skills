#!/usr/bin/env python3
"""Build and validate the static Hermes community skill catalog."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]
COMMUNITY_DIR = ROOT / "skills" / "community"
OVERRIDES_PATH = ROOT / "skills" / "community-overrides.json"
CANONICAL_PATH = ROOT / "skills" / "skills.json"
DOCS_PATH = ROOT / "docs" / "data" / "community.json"
REPO_URL = "https://github.com/Yasuui/hermes-community-skills"
RAW_REPO_URL = "https://raw.githubusercontent.com/Yasuui/hermes-community-skills/main"
WEBSITE_URL = "https://hermes-community-skills.vercel.app"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}[a-z0-9]$")
VALID_TEST_STATUS = {"schema-only", "runtime", "not-tested", "not-applicable"}
VALID_MATURITY = {"active", "experimental", "reference", "deprecated", "external-project", "manual-review"}


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [clean_text(item) for item in value if clean_text(item)]
    return [clean_text(value)] if clean_text(value) else []


def load_frontmatter(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise ValueError(f"{path}: missing YAML frontmatter")
    try:
        _, raw, _ = text.split("---", 2)
    except ValueError as exc:
        raise ValueError(f"{path}: unclosed YAML frontmatter") from exc
    data = yaml.safe_load(raw) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: frontmatter must be a mapping")
    return data


def load_overrides() -> dict[str, Any]:
    data = json.loads(OVERRIDES_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("community-overrides.json must be an object")
    data.setdefault("featured", [])
    data.setdefault("skills", {})
    return data


def category_from(data: dict[str, Any]) -> str:
    metadata = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
    hermes = metadata.get("hermes") if isinstance(metadata.get("hermes"), dict) else {}
    return clean_text(data.get("category") or hermes.get("category") or "manual-review")


def tags_from(data: dict[str, Any]) -> list[str]:
    metadata = data.get("metadata") if isinstance(data.get("metadata"), dict) else {}
    hermes = metadata.get("hermes") if isinstance(metadata.get("hermes"), dict) else {}
    tags = as_list(data.get("tags"))
    if not tags:
        tags = as_list(hermes.get("tags"))
    return sorted(dict.fromkeys(tag for tag in tags if tag))


def creator_from(data: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    declared = clean_text(data.get("author"))
    creator = copy.deepcopy(override.get("creator") or {})
    if creator:
        creator.setdefault("verified", False)
        creator.setdefault("evidence", "manual override")
        return creator
    if declared and declared.lower() not in {"chief", "community", "manual-review", "unknown"}:
        return {
            "handle": declared,
            "url": f"https://github.com/{declared}",
            "verified": False,
            "evidence": "Declared in SKILL.md but not verified by override."
        }
    return {
        "handle": "",
        "url": "",
        "verified": False,
        "evidence": "No verified public creator in SKILL.md."
    }


def maturity_from(data: dict[str, Any], override: dict[str, Any]) -> str:
    if clean_text(override.get("maturity")):
        return clean_text(override.get("maturity"))
    status = clean_text(data.get("status")).lower()
    kind = clean_text(data.get("type")).lower()
    if status == "deprecated" or data.get("deprecated"):
        return "deprecated"
    if kind == "reference":
        return "reference"
    if status == "active":
        return "active"
    return "manual-review"


def build_skill(path: Path, overrides: dict[str, Any], featured: set[str]) -> dict[str, Any]:
    data = load_frontmatter(path)
    folder_name = path.parent.name
    name = clean_text(data.get("name") or folder_name)
    override = overrides.get(name, {})
    if not isinstance(override, dict):
        raise ValueError(f"{name}: override must be an object")

    related = as_list(data.get("related_skills"))
    source_path = path.relative_to(ROOT).as_posix()
    raw_author = clean_text(data.get("author"))
    test_status = clean_text(override.get("test_status") or data.get("tested") or "not-tested")
    maturity = maturity_from(data, override)

    skill = {
        "name": name,
        "title": clean_text(data.get("title") or name),
        "version": clean_text(data.get("version") or ""),
        "category": category_from(data),
        "description": clean_text(data.get("description")),
        "tags": tags_from(data),
        "license": clean_text(data.get("license") or ""),
        "platforms": as_list(data.get("platforms")),
        "requires": as_list(data.get("requires")),
        "type": clean_text(data.get("type") or "skill"),
        "status": clean_text(data.get("status") or ""),
        "maturity": maturity,
        "test_status": test_status,
        "test_note": clean_text(override.get("test_note") or data.get("tested_note") or data.get("testedNote")),
        "featured_tier": "featured" if name in featured else "standard",
        "creator": creator_from(data, override),
        "author": raw_author,
        "maintainer": clean_text(override.get("maintainer") or ""),
        "upgraded_by": clean_text(override.get("upgraded_by") or ""),
        "source_url": clean_text(override.get("source_url") or ""),
        "repository_path": source_path,
        "install_url": f"{RAW_REPO_URL}/{source_path}",
        "manual_review": False,
        "review_notes": [],
        "related_skills": related
    }

    if not skill["creator"]["handle"] or not skill["creator"].get("verified"):
        skill["manual_review"] = True
        skill["review_notes"].append("creator-provenance")
    if not skill["version"]:
        skill["manual_review"] = True
        skill["review_notes"].append("missing-version")
    if skill["category"] == "manual-review":
        skill["manual_review"] = True
        skill["review_notes"].append("missing-category")
    if test_status not in VALID_TEST_STATUS:
        raise ValueError(f"{name}: invalid test_status {test_status!r}")
    if maturity not in VALID_MATURITY:
        raise ValueError(f"{name}: invalid maturity {maturity!r}")

    return skill


def validate_skill(skill: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    name = skill.get("name", "")
    if not NAME_RE.match(name):
        errors.append(f"{name}: invalid name")
    for field in ("category", "description", "repository_path"):
        if not clean_text(skill.get(field)):
            errors.append(f"{name}: missing {field}")
    if not isinstance(skill.get("tags"), list):
        errors.append(f"{name}: tags must be a list")
    if skill.get("creator", {}).get("verified") and not skill.get("creator", {}).get("url"):
        errors.append(f"{name}: verified creator requires url")
    return errors


def build_catalog() -> dict[str, Any]:
    overrides_data = load_overrides()
    featured = set(as_list(overrides_data.get("featured")))
    override_skills = overrides_data.get("skills", {})
    paths = sorted(COMMUNITY_DIR.glob("*/SKILL.md"))
    skills = [build_skill(path, override_skills, featured) for path in paths]
    names = {skill["name"] for skill in skills}

    unknown_overrides = sorted(set(override_skills) - names)
    unknown_featured = sorted(featured - names)
    errors = []
    if unknown_overrides:
        errors.append(f"Overrides reference missing skills: {', '.join(unknown_overrides)}")
    if unknown_featured:
        errors.append(f"Featured list references missing skills: {', '.join(unknown_featured)}")
    for skill in skills:
        errors.extend(validate_skill(skill))
    if errors:
        raise ValueError("\n".join(errors))

    skills.sort(key=lambda item: (item["featured_tier"] != "featured", item["name"]))
    source_hash = hashlib.sha256()
    source_hash.update(OVERRIDES_PATH.read_bytes())
    for path in paths:
        source_hash.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        source_hash.update(path.read_bytes())
    return {
        "name": "hermes-community-skills",
        "version": "2.0.0",
        "description": "Generated community skill registry for Hermes Agent with explicit provenance and review status.",
        "repository": REPO_URL,
        "website": WEBSITE_URL,
        "source_hash": source_hash.hexdigest(),
        "generated_from": [
            "skills/community/*/SKILL.md",
            "skills/community-overrides.json"
        ],
        "schema_version": "2026-05-20",
        "catalog_status": {
            "community": "generated",
            "managed": "under-reconstruction",
            "managed_note": "No trustworthy in-repo Hermes-managed source is available yet; public managed catalog is intentionally empty."
        },
        "skills": {
            "featured": sorted(featured),
            "count": len(skills),
            "manual_review_count": sum(1 for skill in skills if skill["manual_review"]),
            "managed_count": 0,
            "built-in": [],
            "community": skills,
            "docs_authority_url": "https://hermes-agent.nousresearch.com/docs/reference/skills-catalog"
        }
    }


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if generated catalog files are stale")
    args = parser.parse_args()

    try:
        catalog = build_catalog()
    except Exception as exc:
        print(f"catalog build failed: {exc}", file=sys.stderr)
        return 1

    if args.check:
        expected = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
        failed = False
        for path in (CANONICAL_PATH, DOCS_PATH):
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                print(f"{path.relative_to(ROOT)} is stale; run scripts/build_catalog.py", file=sys.stderr)
                failed = True
        return 1 if failed else 0

    write_json(CANONICAL_PATH, catalog)
    write_json(DOCS_PATH, catalog)
    print(f"Generated {len(catalog['skills']['community'])} community skills on {date.today().isoformat()}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
