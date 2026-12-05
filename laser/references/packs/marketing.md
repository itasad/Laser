# Pack: Marketing and landing pages (starter)

Starter depth in v0.1.0. Marketing sites are where a brand is most expressive, so this pack is mostly about **permitted expression**: where the system flexes and where it must not.

## Contents
1. Principles
2. Expression with guardrails
3. Patterns
4. Tokens to consider adding
5. Performance and SEO
6. Accessibility
7. Checklist

## 1. Principles

- **One page, one job.** Each page has a single primary action; every section serves it.
- **Message before decoration.** A visitor decides in seconds; the headline and the proof carry that, not effects.
- **Same system, bigger voice.** Marketing uses the product's tokens at a larger, airier setting, not a separate look.

## 2. Expression with guardrails

Allowed to flex (and log as decisions):
- A **spacious density** layer for marketing (bigger `space.section.*`, larger type steps up to `text.5xl`/display).
- One-off hero treatments (gradient, illustration) as **named tokens or documented Exceptions**, never silent hard-coded values.
- Heavier use of the signature detail and accent color.

Not allowed to flex: contrast minimums, focus visibility, reduced motion, target sizes, real text instead of text baked into images.

Avoid when the page is trying to be trustworthy: autoplaying media with sound, parallax that fights scrolling, carousels that hide key content, modals on load.

## 3. Patterns

- **Hero:** headline (h1, one per page), one supporting sentence, one primary and one secondary action, one image or product shot. The primary action label says what happens ("Start free trial"), not "Submit".
- **Social proof:** logos (with accessible names), short quotes with a real name and role, numbers with a source and date. Do not invent testimonials or metrics; use only what the user provides.
- **Feature sections:** icon or image + heading + short text; alternate layouts sparingly; keep reading order logical.
- **Pricing:** plans as a comparison with a real table or consistently structured cards; the recommended plan marked with text, not just color; billing toggle exposed as a switch/radio group with the effect stated; a note on taxes and cancellation when relevant.
- **FAQ:** `<details>/<summary>` or an accordion with correct ARIA; questions as real headings or buttons.
- **Call to action band** at the end repeating the primary action.
- **Forms (waitlist, contact):** minimal fields, visible labels, clear success and error states, privacy note with a link.
- **Footer:** navigation, legal links, contact.
- **Navigation:** simple top nav with a single prominent action; mobile menu as a button with `aria-expanded`.

## 4. Tokens to consider adding

- `semantic.space.section.xl` and a `marketing` density override
- `component.hero.{bg,fg,padding-y}`; `semantic.color.brand-gradient` (as a `gradient` token) documented as an Exception if not reusable
- `semantic.text.display` already exists; add `text.6xl` only if the brand needs it
- Section background variants (`surface.canvas`, `surface.sunken`, `surface.inverse`) so alternating bands stay in-system

## 5. Performance and SEO

- Images: modern formats, explicit width/height, lazy-load below the fold, meaningful `alt`.
- Fonts: self-host, `font-display: swap`, subset to needed weights; fewer weights load faster.
- Core content is real HTML text (not an image or a script-rendered shell); one h1; ordered headings; descriptive link text; title and meta description per page.
- Keep animation to transform and opacity.

## 6. Accessibility

- Text over images or gradients needs an explicit contrast check (use a scrim token behind text) in the worst-case region of the image.
- Skip link to main content; landmarks; visible focus on every link and button, including on dark bands.
- Video: captions; no autoplay with sound; a pause control for motion longer than 5 seconds.
- Respect reduced motion for any scroll or entrance animation.

## 7. Checklist

- [ ] One primary action per page, repeated consistently
- [ ] No invented proof; every claim sourced by the user
- [ ] Hero text passes contrast over its background in all breakpoints
- [ ] Any one-off visual is a token or a logged Exception
- [ ] Works at 375px, 768px, 1280px; no horizontal scroll
- [ ] Page loads fast with images and fonts handled
