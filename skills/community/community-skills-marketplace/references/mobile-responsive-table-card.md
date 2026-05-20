# Mobile-responsive table-to-card conversion

Session-specific detail for the community skills site mobile responsiveness fix.

## The problem

The live site had `min-width: 980px` (later `640px`) on `.skills-table`, forcing horizontal scroll on phones. The 6-column table (Skill, Creator, Category, Tested, Install, Remove) was unusable below ~800px.

## The solution: CSS breakpoint strategy

### Desktop (≥760px)
- Normal table layout with `min-width: 640px` inside `.table-wrap` (overflow-x: auto)
- Hero uses `grid-template-columns: minmax(0, 1.7fr) minmax(280px, 0.9fr)`
- Toolbar uses `grid-template-columns: minmax(280px, 1fr) auto minmax(0, 2fr)`

### Tablet (≤1080px)
- Hero collapses to single column
- Toolbar collapses to single column
- Chips justify flex-start

### Mobile (≤760px)
- `thead` hidden (`display: none`)
- `tbody` and `tr` become `display: block` / `display: grid`
- Each `<td>` gets a label via `data-label` attribute + `content: attr(data-label)` on `::before`
- First `<td>` (skill name) hides its `::before` label
- `.table-wrap` goes full-bleed (negative margins, no side borders)
- Stat cards go 1-column
- Topbar tabs wrap and center
- Command grid goes single column

### Small mobile (≤480px)
- Action buttons stack full-width (`display: block; width: 100%`)
- Stat cards go 3-column but very tight (10px padding)

## data-label approach (vs nth-child)

Previous CSS used:
```css
tbody tr td:nth-child(2)::before { content: 'Creator'; }
tbody tr td:nth-child(3)::before { content: 'Category'; }
/* etc. */
```

Problem: community and managed pages have different column schemas. Hardcoded nth-child rules conflict with each other and with the `attr()` approach.

Fixed: JS sets `data-label="Creator"` etc. on each `<td>`, CSS reads `content: attr(data-label)`. One rule covers both page types.

## JS changes needed

In `createCommunityRow()`:
```js
createEl('td', { className: 'cell', attrs: { 'data-label': 'Creator' } }, [...])
```

In `createManagedRow()`:
```js
createEl('td', { className: 'cell', attrs: { 'data-label': 'Tier' } }, [...])
```

The `createEl` helper already supports `attrs` as arbitrary attributes — no changes to the helper itself.

## Source-of-truth divergence

The live Vercel deployment served completely different files than what was in git `docs/`. The live site used a "simple table-first UI" (~15KB CSS) while git had an older "Linear-inspired Design System" (~17.5KB CSS). Fix: download live files with `curl`, overwrite `docs/` versions, then make responsive edits on top of the live source.