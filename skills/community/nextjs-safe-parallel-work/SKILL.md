---
name: nextjs-safe-parallel-work
description: Safe concurrent editing patterns when multiple terminals, agents, or humans are working on the same Next.js codebase. Covers route-group isolation, branch awareness, and conflict avoidance.
version: 1.1.0
category: software-development
license: MIT
tags: [nextjs, concurrency, workflow]
tested: schema-only
tested_note: Workflow patterns validated at documentation level.
---

# Next.js Safe Parallel Work

When multiple terminals or agents are editing the same Next.js repo simultaneously:

## Core Rules
- Give each agent or terminal its own `git worktree` and branch when you can. The rules below are for when you must share one checkout.
- Always run `git status` and `git branch --show-current` first to understand the active branch.
- Identify route groups (`(marketing)`, `(dashboard)`, `(admin)`) and treat them as ownership boundaries.
- Never modify files under a route group that another terminal has claimed (user will explicitly state this).
- Shared code (`lib/`, `types/`, database migrations, shared API routes) has no route group to protect it. Agree on one owner before editing it.

## Pitfalls to Avoid
- Touching a route group another session is working on.
- Creating broad refactors that cross route groups.
- Running `git add -A`. It commits the other session's untracked files. Add paths by name.

## Recommended Workflow
1. Ask user which route groups or directories are off-limits.
2. Write down the directories you own for this task and stay inside them.
3. Use granular commits (one logical change per commit).
4. Document the safe scope in the commit message.
