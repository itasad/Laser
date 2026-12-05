# Output: React + TypeScript

## Contents
1. Principles
2. Setup
3. Using tokens
4. Component pattern
5. Headless libraries
6. Theme provider
7. Testing and checks
8. Common mistakes

## 1. Principles

- **Tokens stay CSS variables.** React components consume `var(--...)`; they do not import values into JS. That keeps theming (a `data-theme` attribute swap) free of re-renders and works with server rendering.
- **Styling approach follows the project** (TEC-1): Tailwind classes, CSS Modules, plain CSS, or CSS-in-JS. Do not add a second styling system.
- **Native elements first**, headless library for complex widgets (section 5).

## 2. Setup

```ts
// src/main.tsx (or the framework's root layout)
import "./tokens/build/tokens.css";        // or tailwind.css for Tailwind projects
```

Copy or reference `tokens/build/tokens.ts` for typed access. If tokens live outside `src`, configure the bundler path (Vite alias, tsconfig `paths`) rather than duplicating files.

## 3. Using tokens

**CSS Modules or plain CSS (recommended):**

```css
/* Button.module.css */
.root { min-height: var(--button-height-md); padding-inline: var(--button-padding-x-md);
        border-radius: var(--button-radius); font: var(--button-font); }
.primary { background: var(--button-primary-bg); color: var(--button-primary-fg); }
.primary:hover { background: var(--button-primary-bg-hover); }
.root:focus-visible { outline: 2px solid transparent; box-shadow: var(--shadow-focus); }
```

**Tailwind:** classes as in `html-tailwind.md`.

**Inline style (dynamic values only):** `style={{ color: cssVar("color-content-muted") }}` with the typed helper from `tokens.ts`; `TokenName` makes a typo a compile error.

## 4. Component pattern

```tsx
import { forwardRef, type ButtonHTMLAttributes, type MouseEvent } from "react";
import styles from "./Button.module.css";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
  loading?: boolean;
};

export const Button = forwardRef<HTMLButtonElement, Props>(function Button(
  { variant = "primary", size = "md", loading = false, className, onClick, children, ...rest }, ref) {
  // While loading the button stays focusable (so screen reader users keep their place)
  // but ignores clicks, which prevents double submits.
  const handleClick = (e: MouseEvent<HTMLButtonElement>) => {
    if (loading) { e.preventDefault(); return; }
    onClick?.(e);
  };
  return (
    <button
      type="button"
      {...rest}
      ref={ref}
      className={[styles.root, styles[variant], styles[size], className].filter(Boolean).join(" ")}
      aria-busy={loading || undefined}
      onClick={handleClick}
    >
      {loading && <span className={styles.spinner} aria-hidden="true" />}
      {children}
    </button>
  );
});
```

Rules the pattern encodes: forward the ref; spread native props; default `type="button"` (avoids accidental form submits); every state of the matrix has a prop or CSS state; loading keeps the label and blocks repeat clicks.

Variants and sizes are a closed union, not free strings, so off-system values cannot be passed.

## 5. Headless libraries

Recommend for: dialog, popover, menu, combobox, select with search, tabs, tooltip, toast. They provide keyboard handling, focus management and ARIA, with no visual style, so they do not conflict with a from-scratch identity. Common choices: Radix Primitives, React Aria (Components), Headless UI. Pick one (ask the user, or follow the project) and do not mix them. Style the parts with Laser tokens; mark that choice as a decision in `LASER.md` (TEC-3). Check current install and API docs before writing code, since these libraries change.

## 6. Theme provider

```tsx
const KEY = "theme";
export function setTheme(t: "light" | "dark" | "system") {
  const el = document.documentElement;
  if (t === "system") el.removeAttribute("data-theme"); else el.setAttribute("data-theme", t);
  try { localStorage.setItem(KEY, t); } catch {}
}
```

Apply the stored theme before React hydrates (inline script in the HTML head or the framework's equivalent), otherwise users see a flash. No context provider is needed for color: CSS handles it.

## 7. Testing and checks

- `find_hardcoded.py src/ --tokens tokens/laser.tokens.json` clean on new code.
- Unit tests assert behavior (disabled does not fire, loading blocks clicks, aria attributes), not pixel values.
- Add `eslint-plugin-jsx-a11y` if the project uses ESLint (suggest; do not install without the user).
- Visual check in a browser: both themes, 375px, tab through.

## 8. Common mistakes

- Importing hex values from `tokens.ts` into component styles (bypasses theming; use `cssVar`).
- Using `useEffect` to read the theme and re-render everything.
- Creating `variant: string` props, which lets any string through.
- Removing the label while loading, which loses meaning for screen reader users.
- Forgetting `type="button"` on buttons inside forms.
