# Contributing

## Add a skill

```bash
git checkout -b skill/my-skill
mkdir -p skills/community/my-skill
cp SKILL_TEMPLATE.md skills/community/my-skill/SKILL.md
# edit it, then:
pip install -r requirements-dev.txt
python3 scripts/build_catalog.py
python3 -m pytest -q
git add skills docs/data
```

Commit the skill and both generated JSON files, then open a pull request.

## Rules the build enforces

- `name` matches the folder name. Lowercase letters, digits and hyphens.
- `description`, `category`, `version` (like `1.2.3`) and `license` are present.
- `author`, if given, is a GitHub handle.
- Every `references/`, `scripts/`, `templates/`, `assets/` or `examples/` path named in `SKILL.md` exists. Hermes refuses the install otherwise.
- No credentials, wallet addresses, personal home paths, symlinks or binary files.

## Rules a reviewer checks

- The skill says when to use it, the steps, how to verify the result, and what goes wrong.
- `tested` is honest. Use `schema-only` unless someone ran it. `runtime` also needs a `test_evidence` link in `skills/community-overrides.json`.
- Work from another project is credited in the text and its license allows reuse.
- It is useful to a stranger. Notes about one person's machine do not belong here.

Do not add an `attestation` for your own skill. Only the repository owner does that, and only for skills they wrote. Your skill is listed with your handle and marked unverified.
