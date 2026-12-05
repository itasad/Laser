# Pack: AI products (deep)

Patterns for products where a person works with a model: chat, assistants, copilots, agents, generation tools. This is the deepest pack in v0.1.0. Read it when the brief's product type (PRD-3) includes an AI product, and when the user asks for chat, prompt input, streaming, agent or citation UI.

## Contents
1. What is different about AI interfaces
2. Design principles
3. Token additions
4. Patterns
   - Message (user and assistant)
   - Prompt input
   - Streaming and thinking states
   - Agent steps and status
   - Citations and sources
   - Confidence and uncertainty
   - Errors, retries, empty states
   - Feedback and controls
5. Accessibility specifics
6. Motion
7. Trust, safety and cost risks
8. Pattern checklist

## 1. What is different about AI interfaces

Compared with ordinary product UI, AI output is **slow, probabilistic, long, and sometimes wrong**. The interface therefore carries jobs that others do not:
- **Latency is normal.** Seconds to minutes. The UI must show that work is happening and what kind.
- **Output arrives gradually** (streaming) and can be cancelled, regenerated, edited.
- **Output can be wrong or invented.** Users need cues for how far to trust it and how to check.
- **Actions can have side effects** (agents). Users need visibility and control before and during.
- **Input is open-ended**, so the empty state and suggestions do the work of onboarding.

## 2. Design principles

1. **Show state honestly:** idle, thinking, streaming, tool use, waiting for the user, done, failed, cancelled. Each is visually distinct and not carried by color alone.
2. **Keep the user in control:** Stop is always reachable while generating; users can edit and resend; destructive or external actions ask first.
3. **Make checking cheap:** sources, steps and inputs are one click away, not buried.
4. **Don't fake certainty or humanity:** no fake typing delays on instant answers; no confidence bar that is not backed by a real signal; label AI-generated content where the product requires it.
5. **Protect reading:** model output is long-form text. Typography and measure (about 60-75 characters per line) matter more here than in dashboards.
6. **Calm during streaming:** avoid layout shifts and flashing; keep the scroll position under the user's control.

## 3. Token additions

The scaffold gives semantic tokens and three components (button, input, card). AI patterns add component tokens through the **extend flow**: record decisions in `LASER.md`, add these under the `component` tier, then validate, check contrast, build. Adjust the aliases to the system's actual semantic tokens.

```json
"message": {
  "$description": "Chat message tokens.",
  "user": {
    "bg": {"$type": "color", "$value": "{semantic.color.action.primary.subtle}"},
    "fg": {"$type": "color", "$value": "{semantic.color.content.$root}"}
  },
  "assistant": {
    "bg": {"$type": "color", "$value": "{semantic.color.surface.$root}"},
    "fg": {"$type": "color", "$value": "{semantic.color.content.$root}"}
  },
  "radius": {"$type": "dimension", "$value": "{semantic.radius.container}"},
  "gap": {"$type": "dimension", "$value": "{semantic.space.stack.lg}"},
  "measure": {"$type": "dimension", "$value": {"value": 44, "unit": "rem"},
              "$extensions": {"laser": {"literal": "Reading measure in rem, about 70 characters."}}}
},
"prompt": {
  "$description": "Prompt input tokens.",
  "bg": {"$type": "color", "$value": "{semantic.color.surface.raised}"},
  "border": {"$type": "color", "$value": "{semantic.color.line.strong}"},
  "radius": {"$type": "dimension", "$value": "{semantic.radius.container}"},
  "shadow": {"$type": "shadow", "$value": "{semantic.shadow.raised}"},
  "padding": {"$type": "dimension", "$value": "{semantic.space.inset.md}"}
},
"citation": {
  "$description": "Source chip tokens. Background is surface.raised because the link color is verified against surface, canvas and raised; on surface.sunken it measured 4.38:1 and failed.",
  "bg": {"$type": "color", "$value": "{semantic.color.surface.raised}"},
  "fg": {"$type": "color", "$value": "{semantic.color.content.link}"},
  "border": {"$type": "color", "$value": "{semantic.color.line.$root}"},
  "radius": {"$type": "dimension", "$value": "{semantic.radius.pill}"}
},
"step": {
  "$description": "Agent step tokens. Each state carries an icon plus text, never color alone.",
  "running": {"fg": {"$type": "color", "$value": "{semantic.color.status.info.fg}"}, "bg": {"$type": "color", "$value": "{semantic.color.status.info.bg}"}},
  "done":    {"fg": {"$type": "color", "$value": "{semantic.color.status.success.fg}"}, "bg": {"$type": "color", "$value": "{semantic.color.status.success.bg}"}},
  "failed":  {"fg": {"$type": "color", "$value": "{semantic.color.status.danger.fg}"}, "bg": {"$type": "color", "$value": "{semantic.color.status.danger.bg}"}},
  "waiting": {"fg": {"$type": "color", "$value": "{semantic.color.status.warning.fg}"}, "bg": {"$type": "color", "$value": "{semantic.color.status.warning.bg}"}}
}
```

Rule of thumb this snippet learned the hard way: put text only on backgrounds its color was checked against. A token is safe on a new background only after a pair for that combination passes `check_contrast.py`.

Add to `$extensions.laser.contrastPairs`: user message fg on bg, assistant fg on bg, citation fg on bg, and each step state's fg on its bg (min 4.5). Run `check_contrast.py` in both themes; for dark mode the dark file only needs overrides if a pair fails because the semantic tokens already switch.

## 4. Patterns

### Message (user and assistant)

- **Layout:** one column, centered, max width `message.measure` for readability. User messages are visually distinct (tinted bubble or right-aligned); assistant messages are often unboxed text for long reading, with a small role label (visually hidden if redundant).
- **Content:** assistant output is rich text: headings, lists, tables, code blocks with a copy button (the button is a real `<button>` with a label and success feedback), inline code, links.
- **Meta row (assistant):** copy, regenerate, rate, share. Reveal on hover and on keyboard focus (`:focus-within`), never hover-only; always visible on touch.
- **Edit user message:** inline edit with save/cancel; editing creates a branch or replaces the following turns, so say which.
- **Long messages:** do not truncate model answers with a hidden "show more" unless length is extreme; offer a clear "collapse" for quoted context instead.
- **Semantics:** the conversation is a `role="log"` (polite live region by default) containing articles or list items; each message has an accessible role label ("You said", "Assistant said").

### Prompt input

- **Structure:** a multi-line `<textarea>` with a visible label (can be visually hidden, but present), auto-growing to a max height then scrolling, a primary Send button, and optional attachments, model selector, tools.
- **Keys:** Enter sends and Shift+Enter inserts a newline is the common convention; make it configurable or show the hint, and never send while an IME composition is active (check `isComposing`). On mobile, Enter should insert a newline and the button sends.
- **State:** Send disabled when empty (with `aria-disabled` rather than removing it from focus order if explaining matters); becomes **Stop** while generating, same position, different label and icon, not just a color change.
- **Hints:** placeholder shows an example, not the label. Suggestion chips in the empty state are buttons that fill (or send) the prompt.
- **Limits:** show a character or token limit only when it matters; announce when exceeded.
- **Drafts:** keep the typed draft if generation fails or the page reloads.

### Streaming and thinking states

| State | UI | Notes |
|---|---|---|
| Submitted, waiting | Placeholder assistant message with a calm indicator and text ("Thinking") | show within 100ms of sending so the click feels registered |
| Streaming | Text appears progressively; subtle caret optional | never re-flow the whole page; reserve space where possible |
| Tool use / searching | Step line ("Searching the web", "Reading file.pdf") | it tells the user what is happening and why it takes time |
| Done | Caret removed; meta row appears; focus unchanged | |
| Stopped by user | "Stopped" note, Retry/continue control | keep what was generated |
| Failed | Inline error with retry; keep the prompt | explain in plain words |

Rules: stay out of the user's way on scroll. Auto-scroll to follow new text only while the user is already at the bottom; if they scroll up, stop following and offer a "Jump to latest" button. Do not animate each token with fade or slide; render text normally, add at most a gentle caret. Respect reduced motion by dropping the caret pulse.

**Screen readers:** do not announce every streamed token; it is unusable. Mark the message region `aria-busy="true"` while streaming (supporting technologies then wait) and announce once on completion with a polite live region ("Response complete") or by letting the finished message be read. Announce state changes (Stopped, Failed) the same way.

### Agent steps and status

For products where the model takes actions (searching, running code, editing files, calling APIs).

- **Plan and steps list:** an ordered list, each step with an icon, label, status (waiting / running / done / failed / skipped), and an expandable detail (inputs, outputs, logs). Status uses the `step.*` tokens plus an icon and text.
- **Summary first:** a collapsed "Worked for 42s, 5 steps" line that expands. Keep detail one click away for people who want to verify.
- **Approval points:** before anything with side effects (sending, deleting, paying, publishing, running unfamiliar code), show what will happen, with Approve and Deny of equal prominence, and a way to change the plan. Never auto-approve irreversible actions.
- **Control:** a visible Stop for the whole run; per-step skip or retry where it is safe.
- **Progress honesty:** show determinate progress only when there is a real denominator; otherwise show steps completed, not a fake percentage.
- **Long runs:** let the user leave and come back; show a clear final state and a notification path.
- **Semantics:** the list is `<ol>`; status text is real text; changes announced politely and rarely (one announcement per step state change is the maximum).

### Citations and sources

- **Inline chip** `[1]` or a domain label after a claim; a real link or a button opening a source panel; keyboard reachable; accessible name includes the source title ("Source 1: Title, example.com").
- **Source panel/list** with title, domain, date, and the quoted passage where possible. Show which claim each source supports.
- **Distinguish** claims backed by a source from model-generated text without one. Do not decorate unsupported text with citation-like marks.
- **Broken or paywalled links:** show a state; do not leave a dead chip.
- **Hover cards** are an enhancement only; the same info must be reachable without hover.

### Confidence and uncertainty

The risk is false precision. A tidy "92% confident" label invites over-trust unless it is a calibrated, meaningful number.

- Prefer **plain-language cues** tied to evidence: "Based on 3 sources", "I couldn't find this in your documents", "This is my best guess."
- Use a numeric or graded confidence only if the product has a real, validated signal, and explain what it means in one line.
- Visual treatment: use text and icon, not color alone; do not use red/green scales that imply right/wrong; keep the treatment quiet so it does not become banner blindness.
- Give an action with every uncertainty cue: Check sources, Ask for more detail, Verify with an expert.
- For high-stakes domains (health, legal, finance), the brief (CON-*) decides the required disclaimers; do not invent legal wording.

### Errors, retries, empty states

- **Errors:** say what happened and what to do ("Couldn't reach the model. Your message is saved. Try again."). Keep the draft. Distinguish user-fixable (too long, unsupported file) from transient (retry) from account issues (limit reached).
- **Rate and usage limits:** show remaining use before it runs out, and what happens at zero; never silently degrade.
- **Safety refusals:** neutral wording, offer an alternative path; never blame the user.
- **Empty state:** a short statement of what the assistant can do, 3-4 example prompts as buttons, and any data-handling note. This is onboarding, so keep it useful rather than clever.

### Feedback and controls

- Thumbs up/down are `<button>`s with `aria-pressed`; offer an optional reason after a thumbs-down; make clear what is shared.
- Regenerate keeps the earlier version reachable (version switcher "1 of 3").
- Message actions menu uses a headless menu component.
- Settings that change behavior (model, tone, tools) are visible near the prompt and state their effect.

## 5. Accessibility specifics

- Live regions are used sparingly (section above). Never put the whole transcript in `aria-live="assertive"`.
- Focus: after sending, focus stays in the prompt input; after an error, focus does not jump unexpectedly; dialogs and menus return focus.
- Code blocks are focusable only when they scroll (`tabindex="0"` with a label), and copy buttons are labeled and announce success.
- Contrast: tinted message backgrounds and chips are the common failures; the pair checks cover them.
- Images produced by the model need alternative text or a caption describing the content.
- Do not rely on animation to convey that work is in progress; include text.

## 6. Motion

- Entrance of a new message: a short fade/rise (`duration.base`, `ease.enter`), removed under reduced motion.
- Streaming caret: slow pulse, off under reduced motion.
- Step status change: icon swap plus a brief highlight (`duration.fast`); no looping spinners for completed steps.
- Springy brands: overshoot only on small controls (Send, chips); never on streamed text or layout.

## 7. Trust, safety and cost risks

- **API keys:** never put a model provider key in client code or in a public repo; call the model from a server route, edge function or backend, and proxy requests. A key in the browser is a leaked key. Store keys in environment variables, rotate if exposed, and set spending limits at the provider.
- **User data:** state what is stored, for how long, and whether it trains models; never send sensitive data to a third party without clear disclosure and consent. Redact in logs.
- **Prompt injection:** content fetched by tools (web pages, files, emails) can contain instructions. Present tool output as data, show provenance, and require approval for actions triggered after reading untrusted content.
- **Cost:** streaming long outputs, large contexts and agents consume money quickly. Add per-user limits, max output length, and a visible usage indicator before launch; cheaper MVP path: fewer features, shorter context, a smaller model for simple tasks, caching of repeated prompts.
- **Abuse and moderation:** decide on input and output filtering and reporting paths before public launch.
- **Content labeling:** where the law or platform rules require disclosure of AI-generated content, the brief (CON-*) should say so; confirm current rules for the product's regions rather than assuming.

## 8. Pattern checklist

- [ ] All states designed: idle, waiting, streaming, tool use, done, stopped, failed
- [ ] Stop is always reachable while generating
- [ ] Streaming does not steal scroll or spam screen readers
- [ ] Sources one click away; supported vs. unsupported text is distinguishable
- [ ] Uncertainty cues are honest, text-based, and actionable
- [ ] Side-effect actions require approval with equal Approve/Deny prominence
- [ ] Draft preserved on errors; errors explain next steps
- [ ] Empty state teaches by example
- [ ] Message meta actions reachable by keyboard and touch
- [ ] Tokens for message, prompt, citation, step added with decisions and contrast pairs
- [ ] API keys server-side; data handling disclosed; cost limits set
