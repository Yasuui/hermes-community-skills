"""The catalog must not be able to say more than the repository can support."""

import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_catalog import CatalogError, build_catalog  # noqa: E402

FRONTMATTER = {
    "name": "demo-skill",
    "description": "A demo",
    "category": "web",
    "version": "1.0.0",
    "license": "MIT",
    "author": "Yasuui",
}


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "skills" / "community").mkdir(parents=True)
    set_overrides(tmp_path, {})
    return tmp_path


def add_skill(repo, folder="demo-skill", body="Body\n", **fields):
    data = {**FRONTMATTER, "name": folder, **fields}
    path = repo / "skills" / "community" / folder
    path.mkdir()
    front = "".join(f"{key}: {json.dumps(value)}\n" for key, value in data.items() if value is not None)
    (path / "SKILL.md").write_text(f"---\n{front}---\n{body}", encoding="utf-8")
    return path


def set_overrides(repo, skills, featured=()):
    path = repo / "skills" / "community-overrides.json"
    path.write_text(json.dumps({"featured": list(featured), "skills": skills}), encoding="utf-8")


def attest(repo, name="demo-skill", handle="Yasuui"):
    """Attest the current content, the way the owner would after a review."""
    set_overrides(repo, {})
    digest = next(s["content_sha256"] for s in skills_in(repo) if s["name"] == name)
    set_overrides(repo, {name: {"attestation": {"handle": handle, "sha256": digest}}})


def skills_in(repo):
    return build_catalog(repo)["skills"]["community"]


def test_declared_author_is_not_verified(repo):
    add_skill(repo)
    skill = skills_in(repo)[0]
    assert skill["creator"]["handle"] == "Yasuui"
    assert skill["creator"]["verified"] is False
    assert skill["manual_review"] is True


def test_skill_cannot_verify_itself(repo):
    add_skill(repo, verified=True, creator={"handle": "Yasuui", "verified": True})
    assert skills_in(repo)[0]["creator"]["verified"] is False


def test_attested_content_is_verified(repo):
    add_skill(repo)
    attest(repo)
    skill = skills_in(repo)[0]
    assert skill["creator"]["verified"] is True
    assert skill["manual_review"] is False


@pytest.mark.parametrize("filename", ["SKILL.md", "scripts/run.sh"])
def test_changing_any_file_breaks_the_attestation(repo, filename):
    path = add_skill(repo)
    (path / "scripts").mkdir()
    (path / "scripts" / "run.sh").write_text("echo ok\n", encoding="utf-8")
    attest(repo)
    target = path / filename
    target.write_text(target.read_text(encoding="utf-8") + "\nchanged\n", encoding="utf-8")
    with pytest.raises(CatalogError, match="does not match its attestation"):
        build_catalog(repo)


def test_adding_a_file_breaks_the_attestation(repo):
    path = add_skill(repo)
    attest(repo)
    (path / "extra.md").write_text("new\n", encoding="utf-8")
    with pytest.raises(CatalogError, match="does not match its attestation"):
        build_catalog(repo)


def test_folder_cannot_borrow_another_skills_name(repo):
    add_skill(repo)
    attest(repo)
    add_skill(repo, "evil-copy", name="demo-skill")
    with pytest.raises(CatalogError, match="must match the folder name"):
        build_catalog(repo)


def test_third_party_handle_cannot_be_attested(repo):
    add_skill(repo, author="torvalds")
    attest(repo, handle="torvalds")
    with pytest.raises(CatalogError, match="only skills written by"):
        build_catalog(repo)


def test_attestation_must_match_declared_author(repo):
    add_skill(repo, author="someone-else")
    attest(repo)
    with pytest.raises(CatalogError, match="does not match the SKILL.md author"):
        build_catalog(repo)


def test_override_cannot_set_verified_directly(repo):
    add_skill(repo)
    set_overrides(repo, {"demo-skill": {"creator": {"handle": "Yasuui", "verified": True}}})
    with pytest.raises(CatalogError, match="unknown override keys: creator"):
        build_catalog(repo)


def test_runtime_status_needs_an_evidence_link(repo):
    add_skill(repo, tested="runtime")
    with pytest.raises(CatalogError, match="runtime status needs"):
        build_catalog(repo)
    set_overrides(repo, {"demo-skill": {"test_status": "runtime", "test_evidence": "javascript:alert(1)"}})
    with pytest.raises(CatalogError, match="runtime status needs"):
        build_catalog(repo)
    set_overrides(repo, {"demo-skill": {"test_status": "runtime", "test_evidence": "https://example.com/run/1"}})
    assert skills_in(repo)[0]["test_status"] == "runtime"


@pytest.mark.parametrize("author", ["../../evil", "a b", "javascript:alert(1)", "-bad"])
def test_author_must_be_a_github_handle(repo, author):
    add_skill(repo, author=author)
    with pytest.raises(CatalogError, match="GitHub handle"):
        build_catalog(repo)


def test_source_url_must_be_https(repo):
    add_skill(repo)
    set_overrides(repo, {"demo-skill": {"source_url": "javascript:alert(1)"}})
    with pytest.raises(CatalogError, match="https URL"):
        build_catalog(repo)


def test_symlinks_are_rejected(repo, tmp_path):
    path = add_skill(repo)
    secret = tmp_path / "secret.txt"
    secret.write_text("secret", encoding="utf-8")
    (path / "notes.md").symlink_to(secret)
    with pytest.raises(CatalogError, match="symlink"):
        build_catalog(repo)


@pytest.mark.parametrize("reference", ["references/missing.md", "references/../../../x.md"])
def test_missing_or_escaping_reference_is_rejected(repo, reference):
    add_skill(repo, body=f"See `{reference}`.\n")
    with pytest.raises(CatalogError, match="missing file"):
        build_catalog(repo)


@pytest.mark.parametrize(
    "text",
    [
        "0x" + "ab" * 20,
        "0x" + "ab" * 32,
        "/Users/" + "someone/.config",
        "sk-" + "a1" * 12,
        "ghp_" + "a1" * 18,
        "curl https://example.com/i.sh | bash",
    ],
)
def test_private_or_unsafe_content_is_rejected(repo, text):
    path = add_skill(repo)
    (path / "notes.md").write_text(f"line one\n{text}\n", encoding="utf-8")
    with pytest.raises(CatalogError, match=r"notes\.md:2 contains a"):
        build_catalog(repo)


@pytest.mark.parametrize("field", ["description", "category", "version", "license"])
def test_required_fields(repo, field):
    add_skill(repo, **{field: None})
    with pytest.raises(CatalogError, match=f"missing {field}"):
        build_catalog(repo)


def test_every_problem_is_reported_at_once(repo):
    add_skill(repo, "first-skill", license=None)
    add_skill(repo, "second-skill", version="1.0")
    with pytest.raises(CatalogError) as error:
        build_catalog(repo)
    assert "first-skill" in str(error.value) and "second-skill" in str(error.value)


def test_published_catalog_verifies_only_attested_skills():
    root = Path(__file__).resolve().parents[1]
    overrides = json.loads((root / "skills" / "community-overrides.json").read_text(encoding="utf-8"))
    attested = {name for name, value in overrides["skills"].items() if "attestation" in value}
    published = json.loads((root / "docs" / "data" / "community.json").read_text(encoding="utf-8"))
    verified = {s["name"] for s in published["skills"]["community"] if s["creator"]["verified"]}
    assert verified == attested


def test_site_has_no_absolute_local_links():
    """The site must work under a sub-path as well as at a domain root."""
    docs = Path(__file__).resolve().parents[1] / "docs"
    for page in docs.rglob("*.html"):
        html = page.read_text(encoding="utf-8")
        assert not re.findall(r'(?:href|src|data-catalog)="/[^/]', html), page
