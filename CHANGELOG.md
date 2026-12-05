# Changelog

## 2.0.0-beta.11 – 2026-12-04
Content spacing and icons (spec change 51, Q58; import test of the platform).
- **The spacing of a `.l-content-container` is `--gap`, never `gap`**: the global stylesheet pulls the item after a lone heading up by `calc(var(--gap) * -1)`, so `gap:0` with the default `--gap` (32 px) put the text over the heading in the platform while the preview looked right. `check_package.py`: error for `gap`/`row-gap` on `.l-content-container` without `--gap` (component CSS and `base.css`). `platform-preview-v0.5.css` has the same `:has` rule now, so the preview shows it.
- **An `icon` field is an icon of the icon library**: one colour (`fill`/`stroke="currentColor"`), `viewBox`, no classes, `style`, `var()` or animation inside the svg; the coloured disc or badge and every hover or motion are CSS on a wrapper. Order of sources: icon library > svg of the image library (multi-colour, an `image` field) > embed code (field type still open: until then keep such an svg as fixed markup). An icon font only through global classes in `base.css`. `check_package.py`: error for classes or `style` inside an icon svg; warnings for other colours, `var()`/`animate`/`use`/`image` inside, and component CSS that styles shapes inside an svg next to an icon field.
- `references/fields-and-markers.md#icons` (new), `platform-classes/v0.5/platform-classes.md`, `spec-summary.md`, `checklist.md`, `SKILL.md`.
- `check_migration.py` rule 6: a class that an option switches (`data-sm-options` on the item, without `data-sm-option-attr`) no longer counts as different markup (cards with a colour variant failed the rule; `check_package.py` already handled it).
- `build_preview.py`: a button border with decimals (`1.5px`) is read correctly (was read as `5px`).

## 2.0.0-beta.10 – 2026-12-04
Image and content in separate blocks (spec change 50, Q56).
- **Every image or video is its own block, wherever it is** (a photo next to text, a background photo, a poster): `data-sm-block="image"` next to `data-sm-block="content"`. In the CMS the client can then select the image on its own and replace it inline; in a block with other fields only the whole block is selectable. Decoration of the image (overlay, band, effect canvas) goes in the image block or the CSS. Inside a repeater row the image stays in the row.
- **Blocks may lie deeper than the root**, so the layout classes keep working (`.l-container > .l-grid-wrapper > .l-grid > .l-grid-area[data-sm-block]`): all blocks of a component share one parent; the elements between the root and the blocks are the wrapper and hold only the blocks.
- `check_package.py`: errors for blocks with different parents, a field, text or other element in the wrapper elements, nested blocks, a block on a void element (`img`) or a field on a block element; warning for a block with an `image`/`video` field and other fields or a repeater. `block_labels` may name any block of the component. `expected_result.py` lists the deeper blocks.
- `SKILL.md`, `references/fields-and-markers.md#root-and-blocks` (example on the grid areas), `spec-summary.md` (new section), `effect-contract.md` (background image + canvas in one block), `checklist.md`.

## 2.0.0-beta.9 – 2026-12-04
Running text as rich text (spec change 48, Q54) and English names and labels in the CMS (spec change 49, Q55).
- **Names and labels the CMS user sees are English** (spec change 49): component `name`, `blocks[].label`, `block_labels`, field `label` and `help`, a fixed `row_label`, option values. The content stays in the client's language (field values, alt, SEO, page slugs and titles, menu labels, album names, form texts). Replaces "in the primary language" of spec change 25 for labels. `references/naming-rule.md`, `fields-and-markers.md` (examples in English), `spec-summary.md`, `checklist.md`, `SKILL.md`.
- The `name` of colours, fonts and buttons in `stylesheet.json` is English too (the CMS shows colours as swatches and text-editor colours); `check_package.py` warns for one that does not look English.
- `extract_fields.py`: a block type without a label gets an English one from the vocabulary ("Heading", "Text", "Buttons", "Button", "List item"); labels set by hand are kept.
- `check_package.py`: warning for a component name, block label, `block_labels`, field label/help or fixed `row_label` that does not look English (an accented letter or a common Dutch/French/German/Spanish word; text in double quotes and `{field}` do not count).
- Every piece of running text is a `richtext` field, also a single paragraph: the block type `text`, intros, descriptions in cards and features, review texts, section introductions – `<div class="… field-text" data-sm-field="text"><p>…</p></div>`, value HTML with `<p>` (bold, italic, links). Short labels stay `text` (headings, eyebrows, button and link texts, price, phone, e-mail, an address line, labels in lists), and so does text inside an `<a>`. Style the field, not the `p` inside it; `base.css` gives the space between paragraphs.
- Optional `editor` per `richtext` field in `component.json`: `inline` (paragraphs with bold, italic, underline and links), `basic` (+ lists and alignment), `heading`, `full`. The import passes it on as Cody does (Editor.js only).
- `extract_fields.py`: writes `editor: "inline"` (`basic` when a value holds a list) and keeps a value set by hand; internal links inside a text or rich text value (`href="/path"`) become `page:<slug>`.
- `check_package.py`: warnings for a `text` field with running text (more than ±100 characters, more than one sentence, or in a row of the type `text`; not inside an `<a>`), a `richtext` value without a block, `page:<slug>#anchor` (the import drops the anchor for now); errors for an `editor` outside the four values or on a field that is not `richtext`; `page:` links inside rich text values are checked too.
- `expected_result.py` lists the rich text fields with their editor.
- `SKILL.md`, `references/fields-and-markers.md#running-text-is-rich-text` (new), `spec-summary.md`, `checklist.md`.

## 2.0.0-beta.8 – 2026-12-04
Header and footer in the layout (spec change 47, Q53).
- Header and footer components always have `data-theme` on their root (`light` or `dark`, also a light header): they sit in the layout outside `main`, and without a theme the platform buttons have no colour. `check_package.py` warns.
- The header JS marks the active menu item by path **and** query (`pathname + search`): in the CMS view all menu links share one path. Snippet in `references/fields-and-markers.md`; `check_package.py` warns for a header script that compares the path only.
- The import keeps `data-sm-menu` and `data-sm-languages`; CSS may select them. `SKILL.md`, `fields-and-markers.md`, `spec-summary.md`, `checklist.md`.

## 2.0.0-beta.7 – 2026-12-04
Additions to spec change 45 (decisions of the platform, Q52).
- An option field in a list has `default`: the value of a new row the client adds in the CMS (the rows of the pages keep their own values). `extract_fields.py` fills it from the first item of that type (heading level `h1` → `h2`) and keeps a value set by hand. `check_package.py`: warning for an option field in a list without `default`, error for a `default` outside `options`.
- An item is an ordinary element, never a void element (`hr`, `img`, `input` …): every row gets `[:cmsquickedit:]` as its first child, also a block without fields such as `divider`. `check_package.py` and `extract_fields.py`: error for `data-sm-item` on a void element.
- `references/fields-and-markers.md`, `spec-summary.md`, `checklist.md`, `SKILL.md`.

## 2.0.0-beta.6 – 2026-12-04
Content as a list of blocks (spec change 45; asked by the platform, Q50).
- Every content group (a stack of loose elements in one column: eyebrow, heading, text, buttons …; usually `.l-content-container`), also in header and footer, is a repeater with **block types**: `data-sm-item="<type>"` on every item, one element per item. Items of one type share their markup (the first item of each type is its template). In the CMS the client can add, move and remove every element. Logo, menu, language switch and the call to action of the navigation stay fixed blocks; repeaters of equal items, cards, forms and images next to the text stay as they are.
- New markers: `data-sm-tag="h1|…|h6"` (heading level → option field `<field>_level`, target `tag`) and `data-sm-option="<name>"` + `data-sm-options` (+ `data-sm-option-attr="data-…"`): an option that switches a class or an attribute, also next to a `data-sm-field` (the button type: `button_type` → `data-button-type`). Option fields now always list `options` (and `target` when it is not `class`).
- Buttons in a content group: a block `buttons` with one item `button` per button (`button_link`, `button_text`, `button_type`); all buttons of one group with the same markup.
- Naming rule and vocabulary for block types and their fields (`eyebrow`, `heading`, `subheading`, `text`, `buttons`/`button`, `list`/`list_item`, `features`/`feature`, `links`/`link`, `divider`, `image`, `logo`, `contact`, `phone`, `email`, `address`, `social`, `rating`, `price`, `quote`, `badge`; main field = type name, other fields `<type>_<part>`; repeater `content` or `<part>_content`).
- `extract_fields.py`: nested repeaters (a repeater inside an item becomes a field of its block with its own rows; before, every repeater was written at the top level), `blocks` + `_block`, `data-sm-tag`, `data-sm-option`, labels of block types kept, albums for nested images (`<repeater>.<field>`). Output for existing packages without block types is unchanged.
- `check_package.py`: per-type template check, mixed typed/untyped items, type names, `data-sm-tag`, `data-sm-option`/`-attr`, button types in the options, rows with `_block` and option values in `default` and placements (also nested), synonyms as type names, content groups and numbered buttons still written as fixed fields, a heading block without a level, a button without its type option, `albums` keys that are no image field, more than one h1 per page counting the levels. Negative test: 15 cases, all reported as expected.
- `check_migration.py` rule 6 compares the items per block type. `expected_result.py` lists the rows per block type and notes the content lists.
- `references/fields-and-markers.md#content-as-a-list-of-blocks` (new), `spec-summary.md`, `naming-rule.md`, `checklist.md`, `SKILL.md`.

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
