# Hermes Community Skills Registry

![Hermes Community Skills animated banner](docs/assets/registry-banner.gif)

A static, provenance-aware registry for community Hermes skills.

The site is generated from the skill files in this repository. Public catalog data comes from `skills/community/*/SKILL.md` plus the explicit review and provenance overrides in `skills/community-overrides.json`. If creator attribution or runtime validation is not supported by repository evidence, the catalog leaves it blank or marks it for manual review.

Browse: https://hermes-community-skills.vercel.app

Repository: https://github.com/Yasuui/hermes-community-skills

## Product Preview

Desktop registry view:

![Hermes Community Skills desktop screenshot](docs/assets/community-desktop.png)

Mobile registry view:

![Hermes Community Skills mobile screenshot](docs/assets/community-mobile.png)

Static preview artwork is also available at [`docs/assets/registry-banner.png`](docs/assets/registry-banner.png) and [`docs/assets/registry-preview.svg`](docs/assets/registry-preview.svg).

## Current Status

- Community catalog: generated from in-repo `SKILL.md` files.
- Provenance: verified only when supported by frontmatter or an override with evidence.
- Runtime status: shown per skill as `schema-only`, `runtime`, `not-tested`, or `not-applicable`.
- Hermes-managed catalog: under reconstruction. The previous generated data mixed unresolved lookup errors with real names, so the managed page is intentionally empty until a trustworthy source is added.

## Catalog Pipeline

Run the generator whenever a community skill or override changes:

```bash
python3 scripts/build_catalog.py
```

Validate generated files are up to date:

```bash
python3 scripts/build_catalog.py --check
```

Generated outputs:

- `skills/skills.json`: canonical community registry payload.
- `docs/data/community.json`: static site mirror.

Manual inputs:

- `skills/community/<skill-name>/SKILL.md`: skill instructions and declared metadata.
- `skills/community-overrides.json`: featured list, verified creator evidence, source URLs, maturity, test status, and manual review notes.

## Metadata Discipline

Community skills should declare as much of this frontmatter as they can support:

```yaml
---
name: my-skill
description: "What the skill helps Hermes do"
version: 1.0.0
author: github-handle
category: software-development
tags: [testing, automation]
license: MIT
platforms: [macos, linux]
requires:
  - "Hermes Agent"
tested: schema-only
tested_note: "Frontmatter and docs validated; runtime not executed."
---
```

Do not invent attribution. If a skill came from an external project, put the verified creator/source evidence in `skills/community-overrides.json`. If the creator is unknown, leave it for manual review.

## Installing a Community Skill

Use the install command shown on the site, or install directly from the raw `SKILL.md` path:

```bash
hermes skills install https://raw.githubusercontent.com/Yasuui/hermes-community-skills/main/skills/community/<skill-name>/SKILL.md
```

Manual install remains possible:

```bash
mkdir -p ~/.hermes/profiles/<profile>/skills/community
cp -R skills/community/<skill-name> ~/.hermes/profiles/<profile>/skills/community/
```

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). In short:

1. Add or update `skills/community/<skill-name>/SKILL.md`.
2. Add override evidence only when it is externally verifiable or directly supported by the skill file.
3. Run `python3 scripts/build_catalog.py`.
4. Open a PR with the regenerated JSON.

Security reports should follow [SECURITY.md](SECURITY.md). Public issues are fine for normal bugs; do not disclose suspected malicious skills or leaked credentials publicly.

## License

MIT, unless a specific skill declares a different license in its own metadata.
