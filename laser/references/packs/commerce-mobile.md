# Pack: E-commerce and mobile apps (starter)

Starter depth in v0.1.0. Covers storefront and checkout patterns and mobile-first rules. Native iOS/Android components are out of scope: Laser's output is web (HTML/CSS/React); for native apps it can still provide the token values and rules, and should say so.

## Contents
1. Principles
2. Mobile-first rules
3. Patterns
4. Tokens to consider adding
5. Trust, payment and data risks
6. Accessibility
7. Checklist

## 1. Principles

- **Reduce effort at every step.** Every extra field or tap costs completions.
- **Make state obvious:** price, stock, delivery, what is in the cart, what step of checkout.
- **Build trust visibly** (returns, security, delivery) without clutter.
- **Design for thumbs:** primary actions in the lower half, reachable one-handed.

## 2. Mobile-first rules

- Design at 375px first, then expand; breakpoints are `min-width` (`breakpoint.*`).
- Touch targets 44px (`size.touch-comfortable`), at least 8px between neighbors; the 24px AA minimum is a floor, not a goal.
- Inputs 16px or larger so mobile browsers do not zoom on focus; correct `inputmode`, `autocomplete` and `type` (email, tel, numeric).
- Sticky bottom bars (add to cart, checkout) must not cover focused content (2.4.11) or the on-screen keyboard's active field; add bottom padding.
- Respect safe areas (`env(safe-area-inset-*)`) on devices with notches or home indicators.
- Orientation and zoom must not be locked.

## 3. Patterns

- **Product card:** image with alt text, name, price (with currency, and sale price shown with the original, both readable by screen readers: "Was X, now Y"), rating with text ("4.5 out of 5, 120 reviews"), one clear action; the whole card has one link target.
- **Product detail:** gallery (swipe plus visible buttons), variant selectors as radio groups with out-of-stock states marked in text, quantity stepper with labeled buttons, delivery estimate, add to cart with loading and success feedback.
- **Listing and filters:** filter sheet on mobile (dialog with focus trap), applied filters as chips, sort control, result count, pagination or "load more" that preserves position and focus.
- **Cart:** line items with image, name, variant, price, quantity, remove; clear subtotal, shipping and tax lines; empty state with a path back.
- **Checkout:** a short linear flow with progress ("Step 2 of 3") and a persistent order summary; guest checkout; address autofill; inline validation; payment fields from the payment provider's hosted components (see risks); one primary action per step; a confirmation page with order number.
- **Bottom navigation (mobile app):** 3-5 destinations, icon + label, `aria-current`; never hide the label.
- **Order tracking and account:** status timeline as an ordered list with text states.
- **Toasts/snackbars:** brief confirmations with an Undo; not for errors the user must act on.

## 4. Tokens to consider adding

- `semantic.size.bottom-bar` (height), `semantic.space.safe-bottom`
- `component.price.{fg, sale-fg, strike-fg}`: sale color must pass 4.5:1 and not be the only sale cue
- `component.badge.{sale, new, low-stock}` using status tokens plus text
- `component.rating.{star-fg, star-empty}` (3:1 for graphical objects)
- `semantic.color.status.*` mapping for stock states

## 5. Trust, payment and data risks

- **Never handle raw card data yourself.** Use the payment provider's hosted fields or checkout so card numbers never touch your code or logs; this keeps the product out of the heaviest compliance scope. Never put secret keys in client code.
- Collect only needed personal data; explain why for optional fields; show privacy and returns links near the payment step.
- Show the total including fees and taxes before the final step; no hidden costs, no pre-checked add-ons, no fake urgency or fake stock counters. These are both bad practice and, in many regions, regulated.
- Confirm current legal requirements for the user's regions (consumer rights, cookie consent, accessibility laws); do not state specifics from memory as fact.

## 6. Accessibility

- Variant pickers as `fieldset`/`legend` with radio inputs; swatches have text names, not color alone.
- Quantity steppers and sliders have keyboard and single-pointer alternatives.
- Error summary at the top of checkout, linked to fields; focus moves to it after a failed submit.
- Carousels: pause control, no auto-advance by default, keyboard operable, not the only path to products.
- Price and sale information available as text.

## 7. Checklist

- [ ] Every flow works one-handed at 375px with 44px targets
- [ ] Inputs have correct type, inputmode, autocomplete, and 16px+ text
- [ ] Sale, stock and status are not conveyed by color alone
- [ ] Checkout is short, linear, with guest option and a persistent summary
- [ ] Payment uses hosted provider fields; no secrets in client code
- [ ] Totals are transparent; no dark patterns
