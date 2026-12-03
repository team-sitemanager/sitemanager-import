# Changelog

## 2.0.0-beta.5 – 2026-12-03
Forms (spec change 43, with the additions of change 44; the import builds them since 03-12, Q48).
- A form of the site is a `<form data-sm-form="<name>">` in a block of a component (one per component, not on the root, in a repeater or in an inline element). The import replaces it by the form of the platform (structure of Cody's forms: Form fields with one row per field, Form actions with the Mail action, SM_Form, captcha) without AI and keeps only the classes of the `<form>`: forms are styled through the platform form classes.
- `extract_fields.py` writes the field `{"name", "type": "form", "fields": [...], recipient, subject, submit, success, error, redirect, copy_to_visitor}` from the HTML: per control type, label (`<label for>`, `<legend>`, `.s-label`), required, width (`--width`), placeholder, autocomplete, options, layout; settings from `data-sm-recipient`, `data-sm-subject`, `data-sm-success`, `data-sm-error`, `data-sm-redirect`, `data-sm-copy-to-visitor` on the `<form>` and the submit label. Texts per language and a page override of the form are kept.
- `check_package.py`: errors for no or more than one `email`, an unsupported field type, select/radio/checkbox without options, a form in a repeater or inline element, `data-sm-form` not on a `<form>`, a `<form>` without `data-sm-form`, more than one form per component, markers inside the form, an `action`, own submit JS (component.js, base.js), an external form in an iframe (also in `integrations[].code`), own field names `form_*`, an invalid recipient/redirect/page override; warnings for no recipient (the import falls back to the brand information or the user), a link in an option (becomes plain text), a width or autocomplete the platform lacks, more than ±20 own fields next to a form (max. 40 field actions per save).
- `check_migration.py` rule 14: `data-sm-form`, no `action`, exactly one e-mail field. `expected_result.py`: new section "Forms" in the test plan. `assets/platform-preview-v0.5.css`: approximation of the form classes for the preview.
- `SKILL.md`, `references/fields-and-markers.md#forms`, `spec-summary.md#forms` (forms are no longer "not in the spec yet"), `migration-rules.md` rule 14, `checklist.md`, `platform-classes/v0.5/platform-classes.md` (rule 8).

## 2.0.0-beta.4 – 2026-12-03
AI instructions per component (spec change 41, with the additions of change 42; confirmed by the platform, Q47).
- `component.json → ai_instructions` (optional, recommended for every content component): English, plain ASCII, the platform format Purpose / Usage Context (Use when 3–5, Do not use when 2–4) / Building Instructions (2–5), max 320 words, generic (no client, brand, current content, classes). `"do_not_use"` keeps the component away from the AI (signature pieces). Not on header/footer: the import always sets `do_not_use` there. The import writes the text into the component without AI; without it, the platform generates them in the step Checks and report.
- `check_package.py`: errors for format, length, client name/domain/slug and implementation details (the import uses the same rules to decide whether a text is valid); warnings for a missing value, bullet counts outside the ranges, a word from the client name, typographic characters (the import converts them to ASCII) and emoji (the import removes them), non-English text, a mention of the migration, or a value on header/footer. The summary line counts written / do_not_use / missing.
- `expected_result.py`: new section "AI instructions" in the test plan.
- `SKILL.md` (step 2, things that go wrong), `references/spec-summary.md#ai_instructions` (format + rules), `references/checklist.md`.

## 2.0.0-beta.3 – 2026-12-02
Platform classes and buttons (spec change 39).
- New: `references/platform-classes/v0.5/` (`platform-classes.md` = the contract incl. the rules for the skill, `platform-classes.json` = machine-readable class/attribute/variable lists). The contract is per boilerplate version; the skill reads the version from `sm-package.json → platform_classes` (required, e.g. `"0.5"`). An unknown version skips the class checks (warning).
- Components use the global-stylesheet classes when they exist: layout in `.l-container*` with `.l-content-container > .l-content-item` or `.l-grid-wrapper > .l-grid > .l-grid-area`; an own CSS grid stays allowed for repeating items and special layouts (tokens `--space-padding--*`, `--radius-size--*`, `--container-width`, `--color-*`), an own container and legacy `.container/.row/.col-*` do not.
- Buttons are `.c-btn` (`data-button-type` primary/secondary/text, `data-icon-position`) in `ul.c-btn-group > li.c-btn-item`, label in `span.c-btn__label`, fields `<name>_link` + `<name>_text`. A component never sets background, colour, padding, radius or hover on `.c-btn`; a missing variant goes in `base.css` as `.c-btn[data-button-type="x"]`.
- `stylesheet.json → buttons[]`: `class` is gone, new `type`; `background`/`color`/`hover{background,color}` for the light theme, optional `dark`; tokens allowed.
- `check_package.py`: platform checks (manifest `platform_classes`, platform container per section, no own container/button class, button markup and `data-button-type`, header/footer-only types, `buttons[]` with `type` and `dark` on dark surfaces, platform prefixes `c- l- u- s-` only for contract classes); `.c-btn` is excluded from the hover/focus check.
- `check_migration.py` rule 13 and `references/migration-rules.md`: platform buttons. `extract_fields.py`: warns for a button without `span.c-btn__label` / `_text` name.
- `build_preview.py` + `assets/platform-preview-v0.5.css`: preview-only approximation of the platform classes, tokens and buttons (from `stylesheet.json → buttons[]`), so the preview looks like the platform without being part of the package.
- `SKILL.md`, `references/spec-summary.md`, `fields-and-markers.md`, `checklist.md` updated.

## 2.0.0-beta.2 – 2026-12-01
- Custom swatches in the Color Palette: only a colour with `palette` becomes a colour scale (family, max 10); every other `#RRGGBB` colour becomes a swatch `--color-swatch-<token>` (exact, no shades, max 20; without palette roles only the `editor`/`editor_defaults`/`surface` colours). Text-editor colours are always exact. `references/spec-summary.md`, `fields-and-markers.md`, `checklist.md`, `SKILL.md` (step 4, things that go wrong).
- `color` fields may take a token of `colors[]` (`--red-deep` or `var(--red-deep)`): the import links the field to the colour scale (shade 500) or swatch, so it follows the palette; a `#RRGGBB` stays a fixed colour.
- `check_package.py`: warning above 20 swatches (after merging equal values; white/black are fixed text-editor colours), above 10 palette roles, and for a token the import renames (ending with a palette setting such as `-h`, `-s`, `-l`, `-lightness` → `-c`; characters outside a-z/0-9/-); error for a `color` field (default or placement) with a token that is not in `colors[]`; warning for a `color` field with a hex that equals a token. The summary line counts colour scales and swatches.
- `expected_result.py`: the Stylesheet section lists the colour scales and the swatches.
- `expected_result.py`: a `|` in a page title no longer breaks the SEO table of the test plan.

The major version follows the package spec: skill 2.x writes `sm-package/2`. A new spec version (`sm-package/3`) means a new major version of the skill.

## 2.0.0-beta.1 – 2026-12-01
First version in this repository (was the internal skill `sitemanager-migration` v0.1).
- Renamed to `sitemanager-import`.
- Header and footer are layout components (`sm-package.json → layout`); only for projects on boilerplate v1, or boilerplate v0.5 with page components in the header/footer. No backwards compatibility with linked header/footer components.
- Stylesheet roles (palette, editor, surface, editor_defaults, fonts[].use).
- Internal notes, client examples and evals removed from the public skill (evals live in the private team repository).
