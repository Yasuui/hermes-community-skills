# Hermes browser tool bridge

This reference captures how to use browse.sh domain skills with Hermes browser tools.

## Core idea
- A browse.sh domain skill is a **playbook** for a site.
- Hermes browser tools are the **executor**.
- The skill tells the agent *what strategy to use*; Hermes tools carry it out.

## Mapping
- `new_tab(url)` → `browser_navigate(url)`
- screenshot / `capture_screenshot()` → `browser_snapshot()` or `browser_vision()`
- coordinate click / `click_at_xy(x, y)` → `browser_click()` when available, otherwise `computer_use`
- text input → `browser_type()`
- JS / DOM inspection / page state → `browser_console(expression=...)`
- clean API / authenticated endpoint path → `terminal` with `curl` or `execute_code`

## Practical workflow
1. Load the domain skill for the target site.
2. Read whether it recommends API-first or browser-first execution.
3. Prefer API-first when the skill exposes a clean endpoint.
4. Prefer browser tools when the skill needs session state, JS rendering, or interactive UI.
5. If a step is brittle in the UI, look for an endpoint or page state in the skill before clicking around.

## Heuristic
- If the skill says "skip the UI, use authenticated endpoints directly", do that with terminal/API tools.
- If the skill says the browser session matters, keep the work inside Hermes browser tools so cookies, auth, and page state remain intact.
- Treat domain skills as reusable knowledge; do not re-invent the flow each session.

## Best-fit cases
- LinkedIn, GitHub, shopping, forms, research portals, and other authenticated or JS-heavy sites.
- Any task where a specific site playbook is more reliable than generic browsing.

## Resulting pattern
- browse.sh skill = instructions
- Hermes browser tools = execution
- terminal = direct API fallback when the skill exposes one
