# Accessibility: what Laser enforces

Laser's floor is **WCAG 2.2 level AA**. This file lists the rules that bear on a design system, which part the scripts check, and which parts need a human. Conformance is a property of a finished product; a design system makes it achievable and checks what it can.

## Contents
1. What the scripts check vs. what they cannot
2. Color and contrast
3. Focus
4. Target size and spacing
5. Motion
6. Forms and errors
7. Component behavior (keyboard, names, roles)
8. Per-component checklist
9. Testing beyond scripts

## 1. What the scripts check vs. what they cannot

| Checked automatically | Needs a human or a browser |
|---|---|
| Contrast ratio of every defined text/background pair, both themes (`check_contrast.py`) | Contrast of text over images, gradients, or translucent layers beyond the defined pairs |
| Focus ring color vs. surfaces (3:1) | Whether focus is actually visible and not covered in the real layout |
| Removed focus outlines in code (`find_hardcoded.py`) | Keyboard order, traps, shortcuts |
| Font sizes in rem; touch-size tokens exist | Real target sizes in the rendered layout |
| Reduced-motion token overrides exist | Whether any animation still plays or flashes |
| | Screen reader names, roles, announcements |

Say this plainly to the user. Passing the scripts is necessary, not sufficient.

## 2. Color and contrast

- **1.4.3 Contrast (Minimum):** 4.5:1 for normal text; 3:1 for large text (at least 24px, or 18.66px and bold). Laser checks 4.5:1 for all text pairs, which is simpler and safe.
- **1.4.11 Non-text Contrast:** 3:1 for the visual boundary of inputs and controls, icons that carry meaning, and focus indicators. Decorative dividers are exempt. Disabled controls are exempt, but keep them distinguishable.
- **1.4.1 Use of Color:** never convey state by color alone. Errors need text or an icon; links in running text need an underline or other non-color cue.
- Text on translucent or image backgrounds: define the pair explicitly, or add a scrim token and check against it. Check pairs in **every theme**; dark mode fails more often than light.
- Placeholder text counts as text: it needs 4.5:1 too, and never replaces a label.

## 3. Focus

- **2.4.7 Focus Visible (AA):** every keyboard-focusable element shows a visible indicator. Use `:focus-visible` so mouse clicks do not show rings but keyboard use always does.
- **2.4.11 Focus Not Obscured (Minimum) (AA, new in 2.2):** a focused element is not entirely hidden behind sticky headers, footers, or cookie banners. Add scroll padding equal to the sticky height (`scroll-padding-top`).
- **2.4.13 Focus Appearance** is AAA in WCAG 2.2, not required for AA. Laser's ring (2px, 3:1, with a surface-colored gap) is designed to meet its intent anyway.
- Never write `outline: none` without a replacement. Use `outline: 2px solid transparent` plus `box-shadow: var(--shadow-focus)`: the transparent outline stays visible in Windows forced-colors (high-contrast) mode where box-shadow is dropped. In Tailwind v4 that is `outline-hidden` (v4's `outline-none` removes the outline entirely).
- Focus order follows reading order; no positive `tabindex`; modals trap focus and restore it on close.

## 4. Target size and spacing

- **2.5.8 Target Size (Minimum) (AA, new in 2.2):** pointer targets at least 24x24 CSS px, or enough spacing around smaller ones. Tokens: `size.touch-min` (24px) and `size.touch-comfortable` (44px, recommended for touch). Inline text links are exempt.
- Do not rely on a small icon's visual size: enlarge the hit area with padding.
- **2.5.7 Dragging Movements (AA, new in 2.2):** anything dragged (sliders, reordering) also has a single-pointer alternative (buttons, inputs).

## 5. Motion

- **Reduced motion:** the generated CSS sets `prefers-reduced-motion: reduce` overrides: durations shorten and spring easings become plain. This is good practice rather than an AA requirement (2.3.3 Animation from Interactions is AAA); Laser includes it by default because vestibular discomfort is real.
- **2.2.2 Pause, Stop, Hide (A):** moving or auto-updating content lasting over 5 seconds needs a pause control. **2.3.1 (A):** nothing flashes more than three times per second.
- Do not animate layout properties (width, height, top) for decoration; transform and opacity are cheaper and gentler.

## 6. Forms and errors

- Every input has a visible, programmatically associated `<label>`. Placeholders are hints, not labels.
- Errors: text, not just a red border; linked to the field (`aria-describedby`); announced (`role="alert"` or an `aria-live` region); tells the user how to fix it (**3.3.1, 3.3.3**).
- **3.3.7 Redundant Entry (A):** do not make users retype information already given in the same flow.
- **3.3.8 Accessible Authentication (Minimum) (AA):** no cognitive-test-only login (e.g. memorizing, transcribing); allow paste and password managers.
- Required fields are marked in text, not only with a color or asterisk with no explanation.

## 7. Component behavior (keyboard, names, roles)

Visual tokens cannot give a component its behavior. Use native elements first (`<button>`, `<a href>`, `<input>`, `<select>`, `<dialog>`). When a custom widget is needed (menu, combobox, tabs, dialog), follow the WAI-ARIA Authoring Practices pattern, or use a headless library (Radix, React Aria, Headless UI) that already implements it. Recommend that to non-expert users: it carries behavior, not look, so it does not violate a from-scratch identity.

Minimum keyboard contract: Tab reaches it, Enter or Space activates buttons, Escape closes overlays, arrow keys move within composite widgets (tabs, menus, radio groups), focus is never lost.

## 8. Per-component checklist

A component is not done until each applies:
- [ ] Reachable and operable with keyboard alone
- [ ] Visible `:focus-visible` using `shadow-focus` or equivalent; passes 3:1 in both themes
- [ ] Text passes 4.5:1 in every state (rest, hover, active, disabled-if-text-is-informative), both themes
- [ ] Boundary or icon passes 3:1 where it identifies the control
- [ ] Hit area at least 24px (44px on touch-first products)
- [ ] Accessible name (label, `aria-label`, or visible text) and correct role
- [ ] State exposed to assistive tech (`aria-expanded`, `aria-selected`, `aria-invalid`, `disabled`, `aria-busy` for loading)
- [ ] Error/loading/empty states do not rely on color alone
- [ ] Respects reduced motion; no motion needed to understand content
- [ ] Still works at 200% zoom and 320px width without horizontal scroll (reflow, 1.4.10)

## 9. Testing beyond scripts

- Keyboard-only pass of every screen.
- Zoom to 200% and 400%; set the browser's minimum font size larger.
- Screen reader spot check: NVDA (free, Windows), VoiceOver (macOS/iOS), TalkBack (Android).
- Windows High Contrast (forced-colors) check: focus rings and borders must remain visible.
- Prefer real users with disabilities when the product's stakes justify it.
- Tools to suggest, not run for the user: axe DevTools, Lighthouse accessibility audit, WAVE.
