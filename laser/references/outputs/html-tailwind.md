# Output: HTML, CSS and Tailwind v4

## Contents
1. Choose: plain CSS or Tailwind
2. Plain HTML + CSS
3. Tailwind v4
4. Theme switching
5. Common mistakes

## 1. Choose

- **Plain CSS** (`tokens.css`): zero tooling, readable, right for static sites, WordPress themes, or a beginner. 
- **Tailwind v4** (`tailwind.css`): right if the project already uses Tailwind or the team prefers utility classes. Laser targets Tailwind v4's CSS-first setup (`@import "tailwindcss"` and `@theme`), not the v3 `tailwind.config.js`.

Ask which the project uses (TEC-1); do not add Tailwind to a project that does not have it.

## 2. Plain HTML + CSS

```html
<link rel="stylesheet" href="tokens/build/tokens.css">
<link rel="stylesheet" href="styles.css">
```

```css
.card {
  background: var(--card-bg);
  border: 1px solid var(--card-border);
  border-radius: var(--card-radius);
  box-shadow: var(--card-shadow);
  padding: var(--card-padding);
}
h1 { font: var(--typography-heading-1); }
```

Use `.type-body`, `.type-heading-2` etc. for text styles. Prefer component tokens (`--card-*`) when a component has them; otherwise semantic tokens. Never primitives.

## 3. Tailwind v4

In the app's main stylesheet replace `@import "tailwindcss";` with:

```css
@import "./tokens/build/tailwind.css";   /* imports tailwindcss itself */
```

What Laser's generated file does (and why):
- `@theme static { --color-*: initial; ... }` clears Tailwind's default values in the namespaces Laser defines (color, font, text, radius, shadow, leading, ease, breakpoint, font-weight). From-scratch systems should not inherit someone else's palette. Consequence: `bg-blue-500`, `text-white` and `bg-gray-100` do not exist.
- Semantic tokens in Tailwind's namespaces become utilities: `--color-surface` → `bg-surface`; `--color-content-muted` → `text-content-muted`; `--color-action-primary` → `bg-action-primary`; `--radius-control` → `rounded-control`; `--shadow-focus` → `shadow-focus`; `--font-heading` → `font-heading`; `--text-lg` → `text-lg`; `--ease-emphasis` → `ease-emphasis`.
- `static` makes Tailwind emit every variable even when unused, so tokens used only through `var()` still exist.
- Tokens outside Tailwind's namespaces (`--space-inset-md`, `--duration-fast`, `--size-control-md`) are plain variables. Use Tailwind's arbitrary-value shorthand: `p-(--space-inset-md)`, `duration-(--duration-fast)`, `h-(--size-control-md)`.
- `@custom-variant dark (&:where([data-theme=dark], [data-theme=dark] *))` makes `dark:` follow the `data-theme` attribute. Because semantic colors already switch per theme, you rarely need `dark:` at all; reaching for it usually means a missing semantic token.
- `@utility type-*` gives `type-body`, `type-heading-1` etc. (complete text styles).
- With a prefix (`--prefix ls`), the file maps prefixed variables into the theme with `@theme inline`, so utilities reference the live variable and theme switching still works.

Example:

```html
<button class="bg-action-primary text-content-on-action rounded-control h-(--size-control-md) px-(--space-inset-md)
               type-label hover:bg-action-primary-hover active:bg-action-primary-active
               focus-visible:shadow-focus focus-visible:outline-hidden disabled:opacity-50">
  Save
</button>
```

Tailwind v4 notes that bite: `outline-hidden` (not `outline-none`) keeps a transparent outline for forced-colors mode; `outline-none` now removes the outline entirely. The `ring` utility is 1px by default; Laser's focus uses `shadow-focus` instead.

Not verified here: the generated Tailwind file follows the v4 documentation but has not been compiled in this build environment. On first use in a real project, run the dev build and check one utility from each namespace; fix the generator rather than the output if one is missing.

## 4. Theme switching

```html
<script>
  // Run in <head> before first paint to avoid a flash.
  try { var t = localStorage.getItem('theme'); if (t) document.documentElement.setAttribute('data-theme', t); } catch (e) {}
</script>
```

Toggle: set `document.documentElement.dataset.theme` to `"light"` or `"dark"` and save it; remove the attribute to follow the system. Offer System, Light and Dark, not just a toggle, and expose the control as buttons with `aria-pressed`.

## 5. Common mistakes

- Importing `tokens.css` and `tailwind.css` both (the Tailwind file already contains the variables in non-prefixed mode).
- Using `dark:bg-neutral-900`-style classes: those names are gone; use semantic classes.
- Editing files in `tokens/build/`.
- Using a primitive (`var(--primitive-color-brand-600)`) in a component: validate will not catch it in CSS, `find_hardcoded.py` will.
- Forgetting the transparent outline next to `box-shadow` focus (invisible in forced-colors mode).
