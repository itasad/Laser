# Changelog

All notable changes to the Laser skill are documented in this file.

## [0.1.1] - 2026-12-05

### Security
- **Sanitized CSS prefixes and font family names** (`laser_tokens.py`, `validate_tokens.py`, `build_tokens.py`, `make_docs_page.py`): Reject unsafe characters in `$extensions.laser.prefix` and `fontFamily` values, escape quotes/backslashes in quoted font names, and block `</style` breakouts before embedding CSS into `docs/index.html`.
- **Hardened TypeScript comment generation** (`build_tokens.py`): Added `safe_comment()` to neutralize multi-pass `**//` (`*/`) and `/*` breakouts and newlines inside `tokens.ts` JSDoc comments and file headers.

### Fixed
- **Rule-scoped `:focus-visible` detection in audits** (`find_hardcoded.py`): Replaced the file-wide `css_focus_ok` boolean with selector-scoped CSS rule parsing so a `:focus-visible` replacement on one selector no longer suppresses `focus-removed` critical findings on unrelated selectors in the same stylesheet.
- **Cycle and bounds safety for JSON Pointer `$ref`** (`laser_tokens.py`): Fixed infinite recursion (`RecursionError`) when a `$ref` targets a token without `/$value`, added pointer cycle tracking, and replaced raw `ValueError`/`IndexError` crashes on invalid array indices with clean `TokenError` errors (`E006`).

### Tests
- Added 10 P0 regression checks in `laser/evals/run_checks.py`; verified `63/63` checks pass on Windows (Python 3.15.2).

## [0.1.0] - 2026-03-02

- Initial release of the Laser design-system builder skill, scripts, worked example (`friendly-violet`), and evaluation suite (`53/53` checks).
