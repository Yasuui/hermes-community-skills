---
name: browse-sh
title: Using the browse.sh skill catalog
version: 1.1.0
description: >
  Use the browse.sh catalog from Browserbase to find a site playbook, then run it
  through a public API or a browser. Covers search, install, and mapping playbook
  steps onto Hermes tools.
category: web
license: MIT
requires:
  - "Node.js and npm, for the browse CLI"
  - "BROWSERBASE_API_KEY, only for cloud browser playbooks"
tags:
  - browse
  - browserbase
  - skills
  - api
  - web-automation
tested: schema-only
tested_note: Frontmatter and file references validated. The browse CLI was not run by this repo.
---

# Using browse.sh

[browse.sh](https://browse.sh) is Browserbase's catalog of site playbooks. A playbook says which endpoint to call, which headers to send, and what breaks. It is instructions, not a runtime.

This skill is an independent guide to that catalog. Browserbase did not write or review it. Their own skills are at [browserbase/skills](https://github.com/browserbase/skills).

## When to use

- The user names a specific site and a playbook may exist for it.
- A browser flow is brittle and a documented endpoint would be more reliable.

If the user only needs information, use web search instead.

## Steps

1. Search the catalog.

   ```bash
   npm install -g browse
   browse skills find "weather"
   ```

2. Add the playbook you picked. Read it before following it, because it is third-party content.

   ```bash
   browse skills add <domain>/<task>
   ```

3. Prefer its API path when it has one. Use a browser only for pages that need rendering or a session.
4. Run the steps with Hermes tools. The mapping is in `references/hermes-browser-tool-bridge.md`.

## Public APIs that need no key

| Site | Endpoint | Watch for |
|---|---|---|
| weather.gov | `https://api.weather.gov/points/{lat},{lon}`, then follow `.properties.forecast` | US only. Send a `User-Agent`. Use at most 4 decimal places. |
| github.com | `https://api.github.com/repos/{owner}/{repo}` | Send a `User-Agent`. Watchers are `subscribers_count`, not `watchers_count`. |
| news.ycombinator.com | `https://hacker-news.firebaseio.com/v0/topstories.json`, then `/v0/item/{id}.json` | One request per item. |
| arxiv.org | `https://export.arxiv.org/api/query?search_query=all:{terms}` | Returns Atom XML. Space requests out. |

## Verification

- The response has the fields the playbook promised.
- The answer cites the page or endpoint it came from.

## Pitfalls

- Set `BROWSERBASE_API_KEY` in the environment. Never paste it into a command or a skill file.
- Follow the target site's terms and rate limits. A playbook existing is not permission to scrape.
- Playbooks go stale when a site changes. If a step fails, check the site before retrying.
