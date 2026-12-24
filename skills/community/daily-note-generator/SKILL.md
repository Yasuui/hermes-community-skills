---
name: daily-note-generator
description: "Create today's Markdown note from a template without overwriting a note that already exists."
version: 1.2.0
author: Yasuui
category: note-taking
tags: [daily, notes, tracking, automation]
license: MIT
platforms: [linux, macos]
tested: schema-only
tested_note: Frontmatter validated. The shell steps are not run by this repo's CI.
requires:
  - "bash"
---

# Daily Note Generator

Create one Markdown note per day with sections for a summary, tasks, focus and issues.

## When to use

- The user starts a work session and wants a structured note.
- The user keeps a daily log of tasks, models or token usage.

## Steps

1. Pick the folder. Ask the user if `DAILY_NOTES_DIR` is not set.

   ```bash
   DAILY_DIR="${DAILY_NOTES_DIR:?set DAILY_NOTES_DIR to your notes folder}"
   mkdir -p "$DAILY_DIR"
   ```

2. Create the note. This copies `template.md` if there is one, uses a default if not, and never overwrites.

   ```bash
   TODAY="$(date +%Y-%m-%d)"
   NOTE="$DAILY_DIR/$TODAY.md"
   if [ -e "$NOTE" ]; then
     echo "exists: $NOTE"
   elif [ -f "$DAILY_DIR/template.md" ]; then
     sed "s/{{date}}/$TODAY/g" "$DAILY_DIR/template.md" > "$NOTE"
   else
     printf '# %s\n\n## Summary\n\n## Tasks\n\n- [ ] \n\n## Focus\n\n## Issues\n\n## Tomorrow\n' "$TODAY" > "$NOTE"
   fi
   ```

3. Fill in only what the user said or what the session shows. Leave unknown numbers, such as token usage, blank.

## Verification

```bash
ls -l "$NOTE"
```

Run step 2 again. It must print `exists:` and leave the note unchanged.

## Pitfalls

- The date comes from the machine's local time zone.
- Notes are not committed to git. Do that yourself if you want history.
