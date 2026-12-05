# Pack: SaaS and dashboards (starter)

Starter depth in v0.1.0: key patterns and rules, no full component specs. If the user needs a pattern below built out completely (a data grid, a complex filter builder), say it is beyond the starter pack, build it carefully with the phase 3 method, and log the decisions. Deeper coverage is planned for a later version.

## Contents
1. Principles
2. Density and layout
3. Patterns
4. Tokens to consider adding
5. Accessibility
6. Checklist

## 1. Principles

- **Scan first, then act.** Users return daily; they want status, then to do the next thing quickly.
- **Density is a feature**, within accessibility limits: compact control heights (28-32px) are fine for pointer users with 24px minimum targets, but offer comfortable mode if touch use appears in AUD-2.
- **Consistency beats novelty.** The same pattern for the same job everywhere (one way to filter, one way to confirm).
- **State is the content:** empty, loading, partial, error and "no permission" states are designed, not afterthoughts.

## 2. Density and layout

- App shell: top bar (account, search, help) + side navigation (collapsible) + content. Content has a max width for reading screens (settings, forms) and is fluid for data screens.
- Spacing: `space.stack.*` between related items, `space.section.*` between regions. Table rows use `inset.xs`/`sm`; forms use `stack.lg`.
- Breakpoints: collapse the side nav to a menu button below `md`; tables become cards or scroll horizontally inside a labeled region (never page-level horizontal scroll).

## 3. Patterns

- **Data table:** real `<table>` with `<th scope>`, sortable headers as buttons with `aria-sort`, sticky header, row hover/selected states, truncation with title or expansion, column alignment (numbers right, with tabular numerals), row actions in a menu. Pagination or virtualized scrolling for large sets; announce result counts changing.
- **Filters and search:** visible applied filters as removable chips; "Clear all"; the result count; empty result state with a suggestion. Filters persist in the URL.
- **Forms and settings:** one column; label above; help text; inline validation on blur, summary on submit with links to fields; unsaved-changes guard; destructive actions separated and confirmed by naming what will be deleted.
- **Dashboards and charts:** a title, a takeaway, units, and a text alternative or data table for every chart; do not encode meaning by color alone (add labels, patterns or direct labels); limit to five series; use a categorical palette whose steps are distinguishable (do not just reuse brand tints). Colorblind-safe by checking luminance difference between series.
- **Status:** badges with text (and icon) for states: active, pending, failed. Consistent mapping to `status.*` tokens.
- **Notifications:** toasts for brief confirmations, banners for persistent states, an inbox for history.
- **Navigation:** current section marked `aria-current`; breadcrumbs for depth; a command palette is an enhancement with full keyboard support.
- **Permissions and empty states:** explain what is missing and who can fix it; offer the next action.
- **Bulk actions:** selection count, select-all semantics (page vs. all), undo where possible.

## 4. Tokens to consider adding

- `component.table.{header-bg,row-hover,row-selected,border,cell-padding}`
- `component.chart.{series-1..5, grid, axis}` (check contrast of series against the plot background at 3:1 for graphical objects)
- `semantic.size.sidebar-width`, `semantic.size.content-max`
- Tabular numeral rule: `font-variant-numeric: tabular-nums` on numeric columns.

## 5. Accessibility

- Table semantics and keyboard navigation; do not use `div`s for tabular data.
- Charts: text alternative plus accessible data table; do not depend on hover tooltips.
- Sticky headers and footers must not hide focused elements (2.4.11).
- Dense UIs still need 24px targets and visible focus.
- Announce async updates (saved, loaded N results) politely and sparingly.

## 6. Checklist

- [ ] Empty, loading, error, no-permission states for every list/table
- [ ] Tables are real tables; sort and selection are exposed to assistive tech
- [ ] Charts have non-color encodings and a data alternative
- [ ] Destructive actions name the target and are reversible or confirmed
- [ ] Works at 1280px dense and at 375px usable
