#!/usr/bin/env python3
"""Build and validate the static Hermes community skill catalog.

Trust rules enforced here:

* A skill cannot describe itself as verified. ``creator.verified`` is computed.
* Verified needs an attestation in ``community-overrides.json`` that names the
  repository owner, matches the ``author`` in SKILL.md, and carries the SHA-256
  of the skill folder. Changing any file in the folder fails the build until the
  owner reviews it and updates the digest.
* "Runtime tested" can only come from an override that links to evidence.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]
REPO_OWNER = "Yasuui"
REPO_URL = f"https://github.com/{REPO_OWNER}/hermes-community-skills"
RAW_REPO_URL = f"https://raw.githubusercontent.com/{REPO_OWNER}/hermes-community-skills/main"

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,62}[a-z0-9]$")
HANDLE_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}$")
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)
# Same pattern Hermes uses to decide which support files to download.
SUPPORT_REF_RE = re.compile(
    r"(?:\]\(|`|(?:^|[\s\"']))((?:references|templates|scripts|assets|examples)/[^\s)`\"'<>]+)", re.M
)
HTTPS_RE = re.compile(r"^https://[^\s\"'<>]+$")

VALID_TEST_STATUS = {"schema-only", "runtime", "not-tested", "not-applicable"}
VALID_MATURITY = {"active", "experimental", "reference", "deprecated", "external-project", "manual-review"}
OVERRIDE_KEYS = {"attestation", "maturity", "test_status", "test_note", "test_evidence", "source_url"}
PERSONA_AUTHORS = {"chief", "community", "manual-review", "unknown"}

# Content that must never be published in a skill. Shapes of real values, not
# words like "token", so documentation about credentials does not trip it.
FORBIDDEN_CONTENT = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY"),
    "API credential": re.compile(
        r"\bsk-[A-Za-z0-9_-]{20,}|\bgh[pousr]_[A-Za-z0-9]{30,}|\bgithub_pat_\w{30,}"
        r"|\bAIza[\w-]{35}|\bAKIA[A-Z0-9]{16}\b|\bxox[abps]-[\w-]{20,}"
    ),
    "wallet address or raw key": re.compile(r"\b0x(?:[a-fA-F0-9]{64}|[a-fA-F0-9]{40})\b"),
    "personal home path": re.compile(r"(?<![\w>}~.$-])/(?:Users|home)/[A-Za-z0-9._-]+"),
    "download piped to a shell": re.compile(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b"),
}


class CatalogError(ValueError):
    """Input that must be fixed before a catalog can be published."""


def clean_text(value: Any) -> str:
    if value is None:
        return ""
    return re.sub(r"\s+", " ", str(value)).strip()


def as_list(value: Any) -> list[str]:
    items = value if isinstance(value, list) else [value]
    return [clean_text(item) for item in items if clean_text(item)]


def load_frontmatter(text: str, name: str) -> dict[str, Any]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        raise CatalogError(f"{name}: SKILL.md needs YAML frontmatter between --- lines")
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        raise CatalogError(f"{name}: invalid YAML frontmatter: {exc}") from exc
    if not isinstance(data, dict):
        raise CatalogError(f"{name}: frontmatter must be a mapping")
    return data


def read_skill_files(folder: Path) -> dict[str, str]:
    """Return every file in a skill folder, refusing links and binary files."""
    files: dict[str, str] = {}
    for path in sorted(folder.rglob("*")):
        relative = path.relative_to(folder).as_posix()
        if path.is_symlink():
            raise CatalogError(f"{folder.name}: {relative} is a symlink")
        if path.is_dir():
            continue
        try:
            files[relative] = path.read_bytes().decode("utf-8")
        except UnicodeDecodeError as exc:
            raise CatalogError(f"{folder.name}: {relative} is not a UTF-8 text file") from exc
    if "SKILL.md" not in files:
        raise CatalogError(f"{folder.name}: missing SKILL.md")
    return files


def content_digest(files: dict[str, str]) -> str:
    digest = hashlib.sha256()
    for relative in sorted(files):
        for part in (relative.encode("utf-8"), files[relative].encode("utf-8")):
            digest.update(len(part).to_bytes(8, "big"))
            digest.update(part)
    return digest.hexdigest()


def content_errors(name: str, files: dict[str, str]) -> list[str]:
    errors = []
    for relative, text in files.items():
        for label, pattern in FORBIDDEN_CONTENT.items():
            match = pattern.search(text)
            if match:
                line = text.count("\n", 0, match.start()) + 1
                errors.append(f"{name}: {relative}:{line} contains a {label}")
    # Hermes refuses to install a skill when a referenced support file is missing.
    for reference in sorted({ref.rstrip(".,;:") for ref in SUPPORT_REF_RE.findall(files["SKILL.md"])}):
        if reference not in files:
            errors.append(f"{name}: SKILL.md references missing file {reference}")
    return errors


def creator_from(name: str, author: str, override: dict[str, Any], digest: str) -> dict[str, Any]:
    if author and not HANDLE_RE.match(author):
        raise CatalogError(f"{name}: author must be a GitHub handle, got {author!r}")
    declared = "" if author.lower() in PERSONA_AUTHORS else author
    attestation = override.get("attestation")

    if attestation is None:
        return {
            "handle": declared,
            "url": f"https://github.com/{declared}" if declared else "",
            "verified": False,
            "evidence": "Declared in SKILL.md, not verified." if declared else "No creator declared in SKILL.md.",
        }

    if not isinstance(attestation, dict) or set(attestation) != {"handle", "sha256"}:
        raise CatalogError(f"{name}: attestation needs exactly 'handle' and 'sha256'")
    if attestation["handle"] != REPO_OWNER:
        raise CatalogError(f"{name}: only skills written by {REPO_OWNER} can be attested")
    if declared != attestation["handle"]:
        raise CatalogError(f"{name}: attested handle does not match the SKILL.md author")
    if attestation["sha256"] != digest:
        raise CatalogError(
            f"{name}: content does not match its attestation. "
            f"Review the change, then set sha256 to {digest}"
        )
    return {
        "handle": declared,
        "url": f"https://github.com/{declared}",
        "verified": True,
        "evidence": f"Attested by the repository owner for content sha256 {digest[:12]}.",
    }


def test_status_from(name: str, data: dict[str, Any], override: dict[str, Any]) -> tuple[str, str]:
    status = clean_text(override.get("test_status") or data.get("tested") or "not-tested")
    if status not in VALID_TEST_STATUS:
        raise CatalogError(f"{name}: invalid test status {status!r}")
    evidence = clean_text(override.get("test_evidence"))
    if status == "runtime" and not (override.get("test_status") == "runtime" and HTTPS_RE.match(evidence)):
        raise CatalogError(f"{name}: runtime status needs an override with an https test_evidence link")
    return status, evidence


def maturity_from(name: str, data: dict[str, Any], override: dict[str, Any]) -> str:
    declared = clean_text(data.get("status")).lower()
    maturity = clean_text(override.get("maturity"))
    if not maturity:
        maturity = declared if declared in {"active", "deprecated"} else "manual-review"
    if maturity not in VALID_MATURITY:
        raise CatalogError(f"{name}: invalid maturity {maturity!r}")
    return maturity


def build_skill(folder: Path, override: dict[str, Any], featured: bool) -> dict[str, Any]:
    name = folder.name
    if not NAME_RE.match(name):
        raise CatalogError(f"{name}: invalid folder name")
    if not isinstance(override, dict):
        raise CatalogError(f"{name}: override must be an object")
    unknown = sorted(set(override) - OVERRIDE_KEYS)
    if unknown:
        raise CatalogError(f"{name}: unknown override keys: {', '.join(unknown)}")

    files = read_skill_files(folder)
    data = load_frontmatter(files["SKILL.md"], name)
    # Overrides are keyed by name, so a mismatch would let one folder borrow
    # another skill's verified status.
    if data.get("name") != name:
        raise CatalogError(f"{name}: frontmatter name must match the folder name")

    errors = content_errors(name, files)
    for field in ("description", "category", "version", "license"):
        if not clean_text(data.get(field)):
            errors.append(f"{name}: missing {field}")
    version = clean_text(data.get("version"))
    if version and not VERSION_RE.match(version):
        errors.append(f"{name}: version must look like 1.2.3, got {version!r}")
    source_url = clean_text(override.get("source_url"))
    if source_url and not HTTPS_RE.match(source_url):
        errors.append(f"{name}: source_url must be an https URL")
    if errors:
        raise CatalogError("\n".join(errors))

    digest = content_digest(files)
    author = clean_text(data.get("author"))
    creator = creator_from(name, author, override, digest)
    test_status, test_evidence = test_status_from(name, data, override)
    source_path = f"skills/community/{name}/SKILL.md"

    return {
        "name": name,
        "title": clean_text(data.get("title") or name),
        "version": version,
        "category": clean_text(data["category"]),
        "description": clean_text(data["description"]),
        "tags": sorted(set(as_list(data.get("tags")))),
        "license": clean_text(data["license"]),
        "platforms": as_list(data.get("platforms")),
        "requires": as_list(data.get("requires")),
        "maturity": maturity_from(name, data, override),
        "test_status": test_status,
        "test_note": clean_text(override.get("test_note") or data.get("tested_note")),
        "test_evidence": test_evidence,
        "featured_tier": "featured" if featured else "standard",
        "creator": creator,
        "source_url": source_url,
        "repository_path": source_path,
        "install_url": f"{RAW_REPO_URL}/{source_path}",
        "content_sha256": digest,
        "manual_review": not creator["verified"],
        "review_notes": [] if creator["verified"] else ["creator-provenance"],
    }


def build_catalog(root: Path = ROOT) -> dict[str, Any]:
    try:
        config = json.loads((root / "skills" / "community-overrides.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CatalogError(f"community-overrides.json: {exc}") from exc
    if not isinstance(config, dict):
        raise CatalogError("community-overrides.json must be an object")
    overrides = config.get("skills", {})
    featured = set(as_list(config.get("featured")))

    community = root / "skills" / "community"
    entries = sorted(community.iterdir())
    names = {path.name for path in entries}
    errors = [f"{name}: override for a skill that does not exist" for name in sorted(set(overrides) - names)]
    errors += [f"{name}: featured skill does not exist" for name in sorted(featured - names)]

    skills = []
    for path in entries:
        if path.is_symlink() or not path.is_dir():
            errors.append(f"{path.name}: skills/community may contain only folders")
            continue
        try:
            skills.append(build_skill(path, overrides.get(path.name, {}), path.name in featured))
        except CatalogError as exc:
            errors.append(str(exc))
    if errors:
        raise CatalogError("\n".join(errors))

    skills.sort(key=lambda item: (item["featured_tier"] != "featured", item["name"]))
    return {
        "name": "hermes-community-skills",
        "schema_version": "3",
        "description": "Generated community skill registry for Hermes Agent with explicit provenance and review status.",
        "repository": REPO_URL,
        "generated_from": ["skills/community/*/", "skills/community-overrides.json"],
        "skills": {
            "featured": sorted(featured),
            "count": len(skills),
            "manual_review_count": sum(skill["manual_review"] for skill in skills),
            "community": skills,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="fail if generated catalog files are stale")
    args = parser.parse_args()

    try:
        catalog = build_catalog()
    except CatalogError as exc:
        print(f"catalog build failed:\n{exc}", file=sys.stderr)
        return 1

    payload = json.dumps(catalog, indent=2, ensure_ascii=False) + "\n"
    outputs = (ROOT / "skills" / "skills.json", ROOT / "docs" / "data" / "community.json")
    if args.check:
        stale = [p for p in outputs if not p.exists() or p.read_text(encoding="utf-8") != payload]
        for path in stale:
            print(f"{path.relative_to(ROOT)} is stale; run scripts/build_catalog.py", file=sys.stderr)
        if not stale:
            print(f"{catalog['skills']['count']} skills valid, catalog is current.")
        return 1 if stale else 0

    for path in outputs:
        path.write_text(payload, encoding="utf-8")
    print(f"Generated {catalog['skills']['count']} skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
