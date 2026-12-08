# Platform classes – boilerplate v0.5

Contract between the import skill and the platform's global stylesheet for boilerplate **v0.5** (`sm-package.json → platform_classes: "0.5"`). A later boilerplate gets its own folder (`platform-classes/v1/`, …); the skill reads the version from the manifest and uses the matching contract.

**Rule: use these classes and attributes when they exist; do not invent a parallel class for the same thing.** Look and feel (colours, radius, spacing, fonts) comes from the global stylesheet, so a later change there reaches every component.

This file records the *contract* (class names, attributes, tokens), not the CSS itself: the CSS belongs to the platform and changes. `platform-classes.json` next to it lists every class, data attribute and custom property for the checks.

## 1. Page layout: containers, grid, content

Section skeleton (from the boilerplate's own components):

```html
<section class="u-section-spacer" data-theme="light">
  <div class="l-container">                      <!-- or l-container-fluid / l-container-full -->
    <div class="l-grid-wrapper">
      <div class="l-grid" data-direction-desktop="horizontal" data-justify-desktop="start" data-align-desktop="start">
        <div class="l-grid-area" style="width:58.33%">
          <div class="l-content-container">
            <div class="l-content-item"><h2>Title</h2></div>
            <div class="l-content-item"><div class="c-text">Text</div></div>
            <div class="l-content-item"><ul class="c-btn-group"><li class="c-btn-item">…</li></ul></div>
          </div>
        </div>
        <div class="l-grid-area" style="width:41.66%">…</div>
      </div>
    </div>
  </div>
</section>
```

| Class | Meaning |
|---|---|
| `.l-container` | centred, `max-width: var(--container-width)`, side padding `var(--container-gutter)` |
| | **Width** (spec change 54): `--container-width` = the content width + 2 × the gutter (`max-width` of `.l-container`, box-sizing border-box), `--container-gutter` = the side padding. The package sets both through `stylesheet.json → container: {"width", "gutter", "gutter_tablet"?, "gutter_mobile"?}` (the import writes them, also in the breakpoints 992 / 576 px); never set them in `base.css` |
| `.l-container-fluid` | full width with the gutter |
| `.l-container-full` | full width, no gutter (heroes, bands) |
| `.l-grid-wrapper` | container-query context (`grid`); breakpoints of the grid are container queries (< 768 px tablet, < 480 px mobile in the CSS) |
| `.l-grid` | flex row, `gap: var(--space-padding--md)`. Attributes per device: `data-direction-{desktop,tablet,mobile}` = `horizontal` / `horizontal-reverse` / `vertical` / `vertical-reverse`; `data-justify-{…}` and `data-align-{…}` = `start` / `center` / `end` / `space-between` |
| `.l-grid-area` | a column; width is an inline `style="width:NN%"` (desktop), forced to 100 % in vertical directions |
| `.l-grid--comp` | grid of a page component (`data-wrapper-direction="vertical"` / `"content-first"` in the boilerplate's components) |
| `.l-content-container` / `.l-content-item` | vertical stack with `gap: var(--gap)` (default `--space-padding--md`); one item per block (heading, text, buttons). Handles the spacing after a heading itself: `.l-content-item:has(> :is(h1…h6):only-child):not(:last-child){margin-bottom: calc(var(--gap) * -1)}` (the heading's own margin is the space). **Change the spacing with `--gap`, never with `gap`** (`gap:0` with the default `--gap` pulls the next item over the heading) |
| `.l-content`, `.l-hero-canvas`, `.l-visual`, `.l-visual-item` | hero structure: `.s-hero-comp` (+ `.s-hero-desktop--full`/`--split`, `.s-hero-mobile--full`/`--split`, `.s-hero-content--center`) → `.l-container-full` → `.l-hero-canvas` → `.l-content` + `.l-visual` |
| `.l-gallery`, `.l-gallery-wrapper`, `.l-gallery--logos`, `.l-area` | gallery / logo wall |
| `.u-section-spacer` | `margin-bottom: var(--space-section--outer)` between sections |
| `[data-aspect-ratio]` | `square` / `landscape` / `video` / `portrait` (token `--aspect-ratio--*`) |

Legacy (also present in the theme, for older panels): `.container`, `.row`, `.col`, `.col-{xs,sm,md,lg,xl}-{1..12|auto}`. Do not use them in generated components.

## 2. Buttons

Markup (a link; a `<button>` for form submits and scripted actions):

```html
<ul class="c-btn-group">
  <li class="c-btn-item" data-theme="inherit">
    <a class="c-btn" data-button-type="primary" data-icon-position="trailing" href="…" target="_self"
       data-title="Order online" aria-label="Order online">
      <span class="c-btn__label">Order online</span>
      <div class="c-btn__icon"><i class="" aria-hidden="true"></i></div>
    </a>
  </li>
</ul>
```

Settings are **data attributes**, not extra classes:

| Attribute | Values | Notes |
|---|---|---|
| `data-button-type` | `primary`, `secondary`, `text`, `contact`, `social`, `sitemap`, `cart` | `primary`/`secondary` are the design buttons (colours from the palette, per theme); `text` = link-like; `contact`/`social`/`sitemap`/`cart` are group types for header/footer (also `data-group-type` on `.c-btn-group`) |
| `data-button-mode` | – | **Do not set.** Present in v0.5 markup but no CSS uses it; removed in version 1. The button follows the closest `data-theme`. |
| `data-icon-position` | `leading`, `trailing` | `.c-btn--icon-leading` is the class alias of `leading` |

Rules:
- The look is defined **only** in the global stylesheet (element "Buttons"). A component never sets `background`, `color`, `padding`, `border-radius` or hover/focus of a `.c-btn`.
- Several buttons: `ul.c-btn-group > li.c-btn-item`. Do not wrap them in your own flex rows.
- Form submit: `<button class="c-btn" type="submit" data-button-type="primary" data-form-submit>` (as in Cody's form templates, `vibe_form_templates.php`).
- Old classes `.s-btn` and `.s-btn-alt` exist in the theme (old button element, e.g. the cookie modal). Do not use them for new components.
- If the design needs a button look that does not exist: add an own type to `stylesheet.json → buttons[]` (e.g. `{"type": "light", …}`) and use it as `data-button-type="light"`, not as a component class and not in `base.css` – the platform button sets its look with `!important`, so CSS of the package loses; the import creates the type in the element Buttons (spec change 59).

Fields: a button stays two fields in the package (`<name>_link` + `<name>_text`). `data-sm-field="…_link"` goes on the `<a class="c-btn">`, `data-sm-field="…_text"` on `<span class="c-btn__label">`.

## 3. Text, headings, theme

- Headings are the plain elements `h1`–`h6` (typography from the stylesheet; `--font-headings`, `--font-body`, scale tokens `--font-scale--up-N` / `--down-N`). Do not add heading classes.
- **Headings are `position: relative`** (global stylesheet: `body h1, body h2, … body h6 { position: relative }`). A card that is clickable as a whole through the link in its heading (stretched link: `.card h3 a::after { content: ""; position: absolute; inset: 0 }`) must set **`position: static` on the heading** (`.card h3 { position: static }`), otherwise the `::after` covers only the heading (spec change 55 b). The card itself is `position: relative`.
- Body text: `<div class="c-text">` (text fields on a `div`, never `<p>`, as in the existing spec rule). Section title helper `.c-title`.
- Theme: `data-theme="light"` / `"dark"` on the section root (already a spec rule, change 28); `dark` and `light` also exist as classes in the CSS; use the attribute. Buttons and headings colour themselves from it.
- Radius, shadow, spacing, colour tokens (use these in the component CSS instead of literal values):
  - radius `--radius-size--{sm,md,lg}` (4 / 12 / 24 px), shadow `--shadow-size--{sm,md,lg,xl}`, transition `--transition-speed--default`
  - spacing `--space-padding--{xs,sm,md,lg,xl}` (12 / 24 / 32 / 48 / 72 px), `--space-section--{outer,inner}`, `--container-width`, `--container-gutter`, `--intro-width`
  - colours: scales `--color-primary--{50…950}` and `--color-secondary--{50…950}`, text `--color-text--{light,dark}`, headings `--color-headings--{light,dark}`, body background `--color_body-bg`

## 4. Components that already exist (use them, do not rebuild)

| Block | Classes |
|---|---|
| Card | `.c-card-wrapper` > `.c-card` (+ `__visual`, `__header`, `__content`, `__details`, `__footer`, `__profile`, `__social`); `data-card-type` = `content`, `collection`, `quote`, `fb-post`, `ig-post` |
| Feature list | `.c-feature-wrapper`, `.c-feature-group`, `.c-feature-item`, `.c-feature__content-container`, `.c-feature__content-item` |
| Accordion | `.c-accordion-group`, `.c-accordion-item`, `__trigger`, `__title`, `__content`, `__state-icon`, `__context-icon` |
| Opening hours | `.c-hours-wrapper`, `.c-hours`, `.c-hours-item`, `__day`, `__details` |
| Metrics | `.c-metric-wrapper`, `.c-metric-group`, `.c-metric-item`, `.c-metric`, `__header`, `__number`, `__prefix`, `__suffix`, `__title`, `__highlight` |
| Quote / review | `.c-quote-wrapper`, `.c-quote`, `-header`, `-content`, `-logo`, `-time`; `.c-greviews-*`; `data-quote-source="google"`, `data-rating-stars` |
| Table | `.c-table-wrapper`, `.c-table` |
| Image / video / icon | `.c-img-container`, `.c-img__link`, `.c-video-container`, `.c-visual__overlay`, `.c-icon`, `.c-icon-container`; `data-fit` = `cover`/`contain`; `data-icon-type` = `plain`/`badge` |
| Slider | `.s-slider` (Splide: `splide__*`); `data-slider-type` = `image`, `logo`, `review`, `fb-feed`, `ig-feed`; `data-controls` = `floating`/`grouped` |
| Other | `.c-breadcrumbs`, `.c-date`, `.c-plugin` (`data-plugin-type` = `default`, `gmaps`, `none`, `video`), `.c-social-container` |
| Forms | `.s-form`, `.s-form__fields`, `.s-form__msg`, `.s-field__wrapper` (width via `--width`), `.s-field__input` / `__textarea` / `__select` (`.s-input` `.s-textarea` `.s-select`, `.s-label`), `.s-group__radio` / `.s-group__checkbox` (`.s-radio__opts`, `.s-checkbox__opts`, `.s-flexdir--col`/`--row`, `.s-radio__indicator`, `.s-check__indicator`), `.s-field__submit`, `.s-optin__info` |
| Lists on the website (SM Filter, spec change 58) | `.s-active` = the active filter button (style it with the button's own class: `.x__chip.s-active`), `.s-hidden` = the load-more button when nothing is left (CSS of the import), `.s-show__all` = the "All" template of a filter group (set by the import) |
| Navigation | `.s-menu`, `.s-navmenu`, `.s-pageheader`, `.s-crumb`, `.s-delimiter`, `.s-index` (the header/footer menu template of the platform, see `[:swmenu:]`) |
| Utilities | `.s-hidden`, `.s-invisible`, `.s-truncate`, `.u-section-spacer` |

Platform-internal (never use in a component): `.c-stylesheet*` and `.s-stylesheet` (the stylesheet preview page), `.sm-edit-extrastyle`, `.s-apopuplink`, `.import-figma`, `.s-laycomp*` / `.s-comp*` (generated wrappers).

## 5. Rules for the skill

1. **Reuse first.** For a button, section container, grid, content stack, card, accordion, form field, hours or metric: use the class from this file. Only when no class fits does the component define its own (own prefix, from the component root).
2. **Layout.** A section is `.l-container` (or `-fluid` / `-full`); content is stacked in `.l-content-container > .l-content-item`; its spacing is `--gap` (set `--gap:0` and margins on the elements, never `gap:0`: the item after a lone heading is pulled up by `--gap`, spec change 51). Simple splits: `.l-grid-wrapper > .l-grid > .l-grid-area` with the column width as inline `style="width:%"` on the `.l-grid-area` (never on a repeater item), direction/alignment per device via the `data-*` attributes. An own CSS grid stays allowed for repeating items and special layouts, with the tokens. No own `max-width` + `margin: auto` container. Never the legacy `.container`, `.row`, `.col-*` (they are also Bootstrap 4 names).
3. **Buttons.** `.c-btn` + `data-button-type` (`primary` / `secondary` / `text`; `contact`, `social`, `sitemap`, `cart` only in a header or footer) and optionally `data-icon-position`, in `ul.c-btn-group > li.c-btn-item`, label in `span.c-btn__label`. No `data-button-mode`. No own button class. A component never sets `background`, `color`, `padding`, `border-radius` or hover/focus on `.c-btn`: the look comes from `stylesheet.json → buttons[]` (written to the global stylesheet by the import) and from the global stylesheet. A look that the platform does not have is an own type in `stylesheet.json → buttons[]` (spec change 59), never CSS in `base.css`.
4. **Tokens.** Component CSS uses the tokens above (`var(--space-padding--md)`, `var(--radius-size--md)`, `var(--color-primary--500)`, `var(--container-width)`) instead of literals where a token exists.
5. **A look the boilerplate does not have** (a button style, a card variant) goes to `stylesheet.json` / `base.css`, so it is global, not buried in one component.
6. **Fields.** A button stays two fields: `<name>_link` on the `<a class="c-btn">` and `<name>_text` on the `<span class="c-btn__label">`.
7. **Checks.** `check_package.py` reads `platform_classes` and applies these rules: warning for an own button class, an own container (`max-width` + `margin: auto`) or a class of the legacy list; error for `gap`/`row-gap` on `.l-content-container` without `--gap` (spec change 51), an override of `.c-btn` properties, `data-button-mode`, an unknown `data-button-type` and a `buttons[]` item without a valid `type`. An unknown version (no folder here) skips the class checks with a warning.
8. **Forms** (spec change 43). A form is `<form data-sm-form="<name>">`; the import replaces its field markup with the platform templates (`div.s-field__wrapper.s-field__input|__textarea|__select` with `style="--width: N%"`, `input.s-input` / `textarea.s-textarea` / `select.s-select` before `label.s-label`; `div.s-group__radio|__checkbox > div.s-radio__opts|s-checkbox__opts.s-flexdir--col|--row`; `div.s-field__wrapper.s-field__submit > button.c-btn[type=submit]`; `div.s-form__msg`). Only the classes of the `<form>` element survive. Write the preview in that markup and style forms only through these classes (scoped from the component root, via an own class on the `<form>`); never restyle the submit `.c-btn`.
9. **Stretched links** (spec change 55 b). A heading whose link covers the whole card with `a::after { position: absolute; inset: 0 }` gets `position: static` (the platform makes every heading `position: relative`). `check_package.py` warns when it is missing.
10. **Container width** (spec change 54). The width of `.l-container` comes from `stylesheet.json → container` (content width + gutter), not from `base.css` or the component CSS.
