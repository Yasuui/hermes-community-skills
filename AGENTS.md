# Hermes Community Skills

A catalog of agent skills. A skill is marked verified only when the owner has attested to its exact content.

```bash
python3 -m pytest -q
python3 scripts/build_catalog.py --check
```

## Rules

- Never write or change an owner attestation. Only the owner does that, after reading the skill.
- Editing a skill breaks its attestation on purpose. Leave it unverified and say so.
- Do not commit personal paths, wallet addresses, account names or keys in a skill.
- Run `python3 scripts/build_catalog.py` after changing anything in `skills/`, and commit the result.
