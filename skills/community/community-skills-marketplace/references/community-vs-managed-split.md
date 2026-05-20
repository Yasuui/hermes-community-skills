# Community vs managed split

Session note for Hermes community skills marketplace work.

## Durable takeaways

- Keep the public front page community-only.
- Move Hermes-managed / packaged / update-shipped skills to a separate page.
- Do not mix provenance in the same visual list if the user is trying to compare what they authored vs what Hermes shipped later.
- Show `tested` metadata only for community-added skills.
- Use quick-copy install/remove commands to reduce friction.
- Keep creator attribution visible with GitHub handles.

## Practical UI pattern

Recommended page split:

- `/` → community marketplace
- `/built-in/` → Hermes-managed catalog

Recommended community row fields:

- skill name
- category
- creator handle
- tested badge / note
- install command
- remove command
- inspect / details action

Recommended removal UX:

- primary: copy a one-line Hermes uninstall command
- secondary: show the manual `rm -rf` fallback path only as a last resort

## Validation pattern

Before publishing a community catalog:

- validate skill frontmatter/schema
- parse the JSON payloads
- check the front-end build/runtime for syntax errors
- verify the public site renders both surfaces cleanly