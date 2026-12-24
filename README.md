# Hermes Community Skills

A small registry of skills for [Hermes Agent](https://github.com/NousResearch/hermes-agent). A Python script validates the skills and generates the catalog. The point of the project is the trust rule: **a skill cannot call itself verified.**

![Catalog page showing seven skills, none of them verified yet](docs/assets/community-desktop.png)

## How verification works

A skill is marked verified only when all of these are true:

1. `skills/community-overrides.json` has an attestation for it.
2. The attestation names the repository owner, and the `author` in `SKILL.md` matches.
3. The SHA-256 in the attestation matches every file in the skill folder.

Change one byte in the folder and the build fails until the owner reviews the change and updates the hash. A `verified` field in a skill's own metadata is ignored. A folder that borrows another skill's name is rejected. [The tests](tests/test_build_catalog.py) cover each way of faking it.

No skill is verified today. To verify one, the owner reads it and adds an `attestation` with their handle and the `content_sha256` that the catalog lists for it, in a commit of their own.

"Runtime tested" works the same way. It needs a link to evidence, and no skill has it today.

## Install a skill

Read the skill first. Then:

```bash
hermes skills install https://raw.githubusercontent.com/Yasuui/hermes-community-skills/main/skills/community/<skill-name>/SKILL.md
```

## Add a skill

```bash
mkdir -p skills/community/my-skill
cp SKILL_TEMPLATE.md skills/community/my-skill/SKILL.md
pip install -r requirements-dev.txt
python3 scripts/build_catalog.py    # validate and regenerate the catalog
python3 -m pytest -q
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for the rules.

## View the catalog

There is no hosted site right now. Run it locally:

```bash
python3 -m http.server 8000 --directory docs
```

Open <http://localhost:8000>. It is plain HTML, CSS and JavaScript with no build step.

## Limits

- Verified means "the owner wrote this and reviewed this exact version". It does not mean safe, and it does not mean tested.
- The build cannot tell who edited the attestation file. A pull request that changes it must be caught in review.
- Skills by other people cannot be verified yet. They are listed as unverified.
- The content checks catch common mistakes, not a determined attacker. See [SECURITY.md](SECURITY.md).

## Layout

| Path | What it is |
|---|---|
| `skills/community/` | The skills |
| `skills/community-overrides.json` | Attestations, featured list, review notes |
| `scripts/build_catalog.py` | Validator and generator |
| `skills/skills.json`, `docs/data/community.json` | Generated. Do not edit. |
| `docs/` | Static catalog page |

## License

MIT. A skill may declare its own license in its metadata.
