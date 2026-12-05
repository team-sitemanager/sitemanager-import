---
name: sitemanager-import
description: Build and check a SiteManager import package (spec sm-package/2) – turn a finished website design or existing HTML into a zip that SiteManager imports without AI work, with languages, pages and menu, SEO per page, stylesheet, media albums, code components with editable fields, contact forms, integrations and optional effects. Use this whenever someone wants to import a website into SiteManager – migrating an existing site or bringing in a newly designed one –, prepare a package or zip for the SiteManager import, convert HTML into SiteManager components or add data-sm-field markers, write sm-package.json / media.json / stylesheet.json, or check, fix or zip an existing import package, even if they only say "make this site ready for SiteManager" or "why does my package fail the import".
---

# SiteManager import package

An import package is one folder (uploaded as a zip) per client that the SiteManager import turns into a working project step by step (only projects on boilerplate v1, or boilerplate v0.5 with page components in the header/footer; nothing else is supported): A languages, B pages and menu (+ SEO), C stylesheet (+ colour palette and text-editor colours), D media, E components (+ forms), F placement and content (incl. coloured words in texts), G checks and report (+ AI translation). Everything that is decided (structure, texts, images, albums, style, code, effects) is written down in files, so the platform executes it instead of guessing. The spec `sm-package/2` is the contract between this skill and the import: the package must follow it exactly, and the skill never invents keys the import does not know.

This skill does **not** design the website. Its input is a design that is already finished (HTML/CSS/JS, a design tool export, or an existing site's HTML) plus the facts about the client. Its output is a valid package, a preview built from the package, the checks, a zip and a test plan.

## What to read when

| Need | Read |
|---|---|
| The package layout and every file's keys | `references/spec-summary.md` (always, before writing JSON) |
| Marking fields, blocks, repeaters, logo, menu in `component.html` | `references/fields-and-markers.md` |
| A contact or request form (`<form data-sm-form>`) | `references/fields-and-markers.md#forms` and `references/spec-summary.md#forms` |
| Effects (canvas/WebGL/heavy animation) | `references/effect-contract.md` (only if the design has them) |
| Platform classes (layout containers, grid, buttons, tokens) of the project's boilerplate version | `references/platform-classes/v<version>/platform-classes.md` (the version in `sm-package.json → platform_classes`; read it before writing any component HTML) |
| The 18 migration rules the HTML must meet | `references/migration-rules.md` |
| Which names are English and which are in the client's language | `references/naming-rule.md` |
| Checking without the scripts (e.g. Claude Design, no Python) | `references/checklist.md` |

## Before you start: gather the inputs

1. **The design**: the HTML page(s) with CSS and JS, and where the image files live. If only a URL of the current site exists, read it page by page (structure, texts, image URLs, menu, meta, integrations).
2. **The facts**: client name, domain, primary language (+ other languages), the sitemap (which pages exist, which are built now and which are placeholders), old URLs that need a redirect, integrations (booking widgets, ordering links, maps), forms (fields, which are required, and the e-mail address that receives them).
3. **Mode and level**: `mode` = `move-and-improve` (an existing site is migrated) or `build` (no old site); `level` = `standard` (CSS animations only) or `premium` (effect recipes). Ask if it is not clear; default is `standard`.

When a fact is unknown (opening hours, a review score, an address detail), leave it out and list it as a question in `report.md`. Never make facts up: the package goes live as the client's website.

## Workflow

Work in this order. Each step names the files it produces. Keep the package folder clean: only the files and folders of the spec (the check fails on unknown folders in the root).

### 1. Read the design and plan the components

Split every page into **header**, **sections** and **footer** (migration rules 1–3: one `<header>`, one `<main>` with only `<section id>` children, one `<footer>`). Each visual band becomes one component. A section that appears on several pages with the same design is **one** component with several placements. Decide per component:

- `type`: `header` | `content` | `footer`. Header and footer are **layout components**: they go into the header and footer area of the platform layout as page components, listed in `sm-package.json → layout`, and are never placed on a page. The package is only for boilerplate v1 and for boilerplate v0.5 projects with `layout.header_footer = "pagecomps"`; there is no fallback to linked components. One content for all pages (the `default` in `component.json`). More than one per area is allowed and kept in order (e.g. an announcement bar + the navigation; a CTA band that closes every page + the footer).
- the **blocks**: every piece of content sits in a `data-sm-block="<name>"`. Blocks may lie deeper than the root so the layout classes keep working (`.l-container > .l-grid-wrapper > .l-grid > .l-grid-area[data-sm-block]`): all blocks of a component share one parent, and the elements between the root and the blocks hold only the blocks (spec change 50). **Every image or video is its own block** (`image` next to `content`, a background photo with its effect canvas), so the client can select and replace it inline in the CMS; inside a repeater row it stays in the row. English names in `block_labels` (`"Content"`, `"Image"`).
- the **fields**: every text, image, link, button, list the client must be able to edit. Buttons are two fields (`<name>_link` + `<name>_text`) on the platform button (`.c-btn`, see step 2). Repeating items (cards, opening hours, reviews) are a **repeater**.
- the **content groups**: every stack of loose elements in one column (eyebrow, heading, text, buttons, a short list …), also in header and footer, is a **list of blocks** (spec change 45): a repeater with one row per element, `data-sm-item="<block type>"` (`heading` with the level as option, `text`, `buttons` with one `button` per button, `list`, `divider` …). The client can then add, move and remove each element; fixed structures (cards, hours, a form, logo, menu, the navigation's call to action, images next to the text) stay as they are. Markup, vocabulary and the naming rule: `references/fields-and-markers.md#content-as-a-list-of-blocks`.
- whether the header lies over the hero (`over_hero: true`), and anchors for one-pagers (`data-sm-anchor` on the root, `menu[].anchor`).
- **forms**: a contact or request form of the site is a `<form data-sm-form="<name>">` in its own component (one form per component, few other fields: heading, intro, a note). A form of an external service in an iframe is rebuilt as a platform form.

Check the HTML against `references/migration-rules.md` now and fix structure problems in the design before you split it (one h1 in the hero, each section starts with one h2, all text in the HTML, images as `<img>` with alt/width/height, tokens in `:root`, …). Fixing later means fixing in many components.

### 2. Write the components

For each component create `components/<id>/` (`id` = English slug, `a-z0-9-`):

- `component.html` – one root element (`section`, `header` or `footer`) with `data-sm-comp="<id>"`, blocks and field markers (`references/fields-and-markers.md`). No `<script>`, `<style>`, `on*=` attributes or `javascript:` links; max 60 000 bytes. Keep real example values and real image `src` so the HTML works without the platform. Package images that are local files are referenced from the component folder as `../../media/<album>/<file>`.
- **Platform classes (reuse first).** A component uses the classes of the global stylesheet when they exist; the contract for the boilerplate version is in `references/platform-classes/v<ver>/` (`sm-package.json → platform_classes`, e.g. `"0.5"`; read the version from the manifest, never assume it; an unknown version only skips the class checks). Layout: a section sits in `.l-container` (`-fluid`, `-full`) with `.l-content-container > .l-content-item` for stacked content and `.l-grid-wrapper > .l-grid > .l-grid-area` (inline `width`) for simple splits; an own CSS grid stays allowed for repeating items and special layouts, using the tokens (`--space-padding--*`, `--radius-size--*`, `--container-width`, `--color-*`), but never an own container (max-width + auto margin) and not the legacy `.container/.row/.col-*`. Buttons: `ul.c-btn-group > li.c-btn-item > a.c-btn[data-button-type=primary|secondary|text][data-icon-position=leading|trailing]` with the label in `span.c-btn__label` and the fields `<name>_link`/`<name>_text`; `contact/social/sitemap/cart` only in header/footer; no `data-button-mode`. A component never sets background, color, padding, border-radius or hover on `.c-btn`; the look comes from `stylesheet.json → buttons[]` (import writes it into the button variables). A missing variant goes in `base.css` as `.c-btn[data-button-type="x"]`. Classes with the prefixes `c-`, `l-`, `u-`, `s-` belong to the platform: own classes use another name. The spacing of a `.l-content-container` is **`--gap`**, never `gap` (the global stylesheet pulls the item after a lone heading up by `--gap`; spec change 51). Every heading is `position: relative` on the platform: a card made clickable by the link in its heading (`h3 a::after{position:absolute;inset:0}`) sets `position: static` on the heading (spec change 55 b).
- **Icons** (spec change 53, replaces 51 b): an `icon` field keeps the svg of the design – do not simplify it. The import picks the source: a one-colour svg without classes (`fill`/`stroke="currentColor"` or `none`) goes to the icon library, any other svg (classes, `style`, `var()`, parts that animate, fixed colours) becomes the Code source of the field and is published unchanged, so the component CSS still reaches its parts. Style the parts in `component.css`, scoped on `[data-sm-comp]` (never in `base.css`); no ids, `<script>`, `on…=`, `javascript:`, `<foreignObject>`, `<iframe>/<object>/<embed>` or external `href`/`src` inside; `viewBox` in camelCase (`references/fields-and-markers.md#icons`).
- **Choice between media types** (spec change 55 a): an image *or* a video in one place is a repeater with `data-sm-max="1"` and one item type per option (`data-sm-item="image"` / `"video"`), never two media fields side by side (both render). An `icon` field stays one field: the import makes the list Icon / Image (svg) / Code (svg) itself (`references/fields-and-markers.md#choice-between-media-types`).
- **1rem = the body text of the design** (spec change 52): the platform puts the body size on the root (`html`), so write the body text as `1rem` (`stylesheet.json → scale.body` 1rem + `size_px`, `body{font-size:1rem}` in `base.css`, no font-size on `html`/`:root`) and every other rem relative to it (17 px body: a 40 px heading is `2.353rem`, not `2.5rem`). Rem in `@media` conditions stays on the browser's 16 px. A design that sets the root itself (`html{font-size:106.25%}`, design-only) already has 1rem = body: leave that rule out of `base.css` and put the px (17) in `size_px`. A package written on a 16 px root: `python scripts/rebase_rem.py <package>` rescales every rem value and sets 1rem + `size_px`.
- **Running text is rich text** (spec change 48): every intro, paragraph, card description, review text and the block type `text` is a `richtext` field – `<div class="… field-text" data-sm-field="text"><p>…</p></div>` – so the client can add bold, italic and links later; only short labels (headings, eyebrows, button and link texts, price, phone, e-mail, an address line, labels in lists) and text inside an `<a>` stay `text`. Style the field, not the `p` inside it. `extract_fields.py` gives each rich text field `"editor": "inline"` (`basic` with a list; `heading`/`full` by hand) – `references/fields-and-markers.md#running-text-is-rich-text`.
- `component.css` – plain CSS (no SCSS). Every selector starts from the component root (`#<root id>` or `[data-sm-comp="<id>"]`): the platform scopes component CSS on the component, so a rule on `html`, `body` or another section (e.g. `html.menu-open` for a mobile menu) silently stops working – put such page-wide rules in `base.css`. Keyframes prefixed with the id, colours via tokens.
- `component.js` – optional; an IIFE that handles **all** instances (`querySelectorAll('[data-sm-comp="<id>"]')`), no globals.
- `component.json` – `id`, `name` (short human name in **English**, e.g. "Services", "Opening hours": the CMS user sees it; spec change 49), `kind: "code"`, `type`, `over_hero`, `description`, `files`, `albums` (field → album slug), `effect` (or none), `libraries` (names from the SiteManager catalogue, never CDN URLs), `integrations`. Leave `fields` empty: step 7 fills it.
- `component.json → ai_instructions` for every **content** component (not header/footer): English, generic, the platform format `Purpose:` / `Usage Context:` (`* Use when:` 3–5 bullets, `* Do not use when:` 2–4) / `Building Instructions:` (2–5 bullets), ≤ 320 words, plain ASCII. Write them now, while the design decisions are fresh: they are the only place where the fixed number of rows, text lengths, image ratios and heading levels reach the AI that later builds other pages with this component. No client, brand or current content; no class names. A signature piece that must never be placed elsewhere gets `"do_not_use"`. Format and example: `references/spec-summary.md#ai_instructions`.

Logo and menu are **not** fields: mark the logo wrapper of the navigation (header) with `data-sm-logo` and the menu list with `<ul data-sm-menu>`; the platform inserts the site logo and the menu tree. Write the menu in the markup of the platform's menu template (`a.c-nav__item`, submenu `div.c-nav__sub > ul`; `build_preview.py --menu` prints it) and style those classes; the header JS marks the active page. Platform rules (`references/fields-and-markers.md`): no `id` on the root and never select on an id in CSS/JS (use `[data-sm-comp]` and classes; anchors = `data-sm-anchor`); repeaters only in block elements, text fields on a `div` with a class rather than a `p`; skip link `data-sm-skip-link`; the hero root `data-sm-hero`; links to pages are link fields (`page:<slug>` in the values); optional `label`/`help`/`row_label`/`block_labels` for the CMS form. A logo elsewhere (footer) is an image field (`<img data-sm-field="logo" …>`) with its own media item, unless it shows exactly the site logo.

**Forms** (spec change 43): `<form data-sm-form="contact">` anywhere in a block, never in a repeater or an inline element; one `<input>`/`<select>`/`<textarea>` (or radio/checkbox group) per field with a `<label for>`, in the markup of the platform templates (`div.s-field__wrapper` with `style="--width: 50%"`, `input.s-input` before `label.s-label`), exactly one `type="email"`, a submit `button.c-btn[type=submit]`; the recipient (the client's address, always), subject and messages as `data-sm-recipient`, `data-sm-subject`, `data-sm-success`, `data-sm-error` (optional `data-sm-redirect`, `data-sm-copy-to-visitor`) on the `<form>`. The import replaces the field markup with the platform form: style it only through the form classes and an own class on the `<form>`; no `action`, no submit JavaScript, no markers inside the `<form>`, no own field names starting with `form_`. Details: `references/fields-and-markers.md#forms`.

Widgets (reservations, booking, maps) are never coded into a component: they become an empty `embed` field `<div data-sm-field="…" data-sm-integration="<name>"></div>` with the original code in `sm-package.json → integrations[].code`.

### 3. `media.json` and albums

List **every** image, logo, icon and video the package uses, once (`references/spec-summary.md#media-json`):

- `id` = `<album>/<seo-name>`; `album` must exist in `sm-package.json → albums`. One album per component with several/client images, single images in the album of their page, logos in a logo album.
- `url` for images that are online (the import fetches the original; remove CDN size variants or transformations when you can) or `file` for images in the package (`media/<album>/…`, `logos/…`). Real images first: generate an image only when one is missing, mark it `origin: "generated"`, never show the real business/team/product as if it were real, and ask the client for real material in `report.md`.
- `alt` (and `description`) in the client's language (object per language code), `seo_name`, `width`, `height`, `origin`, `used_in`.
- `type`: `image`, `icon` (svg for the icon library), `video` (mp4), `audio` (mp3, in `audio/`) or `file` (pdf, docx, xlsx, pptx, in `files/`). An svg with type `image` stays an image (colours kept).
- **Site logo and favicon**: `sm-package.json → site: { "logo": "media:<id>", "favicon": "media:<id>" }`. `site.logo` is the logo of the **navigation** (the `data-sm-logo` in the header). Another version of the logo (e.g. white in the footer) is **not** `data-sm-logo` but an ordinary `image` field with its own media item in the logo album. The favicon is a png 512 with `variants` 32 and 180 in `logos/`, also referenced from `pages/home.json → meta.favicon`. Keep `used_in` `site:logo …` / `sitewide/favicon` as information (older imports read it as a fallback).
- **Size limits of the platform**: an image (url or file) must be ≤ 10 MB, longest side ≤ 4000 px and ≤ 25 megapixel (`check_package.py` reports an error). For a larger image: download it, make it max. 1920 px wide (keep the format; a png with transparency stays png), save it as `media/<album>/<seo_name>.<ext>`, set `file`, the real `width`/`height`, and keep the original URL as `source_url` (information only). Logos: preferably svg, otherwise a png of max. ±1000 px wide, cropped to the logo itself (no web address or tagline lines that the CSS would have to hide). If you cannot download (no network), say so clearly in `report.md` ("image too large, a smaller version is needed") and ask the user for the file.
- Video: mp4 (H.264/AAC) ≤ 100 MB (background video ≤ 10–15 MB without sound) with a `poster` image; audio and documents ≤ 30 MB.
- **Documents of the old site** (certificates, price lists, brochures as pdf/docx/xlsx/pptx): download them into `files/<seo-name>.pdf`, add a `media.json` item with `type: "file"` (and `source_url`), and write the package path as `href` of the link field; `extract_fields.py` makes it `media:<id>` and the import links to the file in the media library. Never link to the old site (spec change 55 c).

### 4. `stylesheet.json`, `base.css`, `base.js`

`stylesheet.json` describes the design system with the **same values** as `:root` in `base.css`: `colors` (token, name, value, role), `fonts` + `fonts_source` (object `{type, url}`), `scale` (body = **1rem** + `size_px`, h1–h3, label), `buttons[]` (`type` primary/secondary/text, `background`/`color`/`hover{background,color}` for the light theme, optional `dark`, values a token, hex, `rgb()/rgba()/hsl()/hsla()`, `transparent` or `currentColor`; **`padding`** (one vertical + one horizontal value, preferably in `em` so it follows the font size), **`radius`** and **`border`** (`<width> solid <colour>`, `currentColor` follows the text colour in both themes and on hover) – the import writes these into the platform button variables without AI; font, weight and focus are set by the style AI), `links`, `spacing`, **`container`** (`{"width", "gutter"}` = the content width of `.l-container` and the space at its sides in the design, px or rem; optional `gutter_tablet`/`gutter_mobile`; the import sets `--container-width` = width + 2 × gutter and `--container-gutter`; spec change 54 – no `spacing.container`), `radius`, `motion`, `image_grade`, `base_css`, `base_js`. The import maps it without interpretation, so do not describe what is not in the CSS. `base.css` holds the tokens and sitewide styles (plain CSS, no `@import`); `base.js` holds the one sitewide IntersectionObserver for `.reveal → .is-visible` (template: `assets/base.js`).

`base.css` goes to Global Classes and is **compiled as SCSS**: a sum of different units outside `calc()` fails (`clamp(2rem, 1.5rem + 2vw, 3rem)` → write `clamp(2rem, calc(1.5rem + 2vw), 3rem)`). `base.js` may be loaded in the head and runs in the CMS view, where components come into the page later and again after every edit: start after `DOMContentLoaded` and follow new `.reveal` elements with a `MutationObserver` on `document.body` (pattern: `references/spec-summary.md#basejs`). Hover/focus rules set `color` and `text-decoration`; no Bootstrap 4 class names (`btn`, `card`, `lead`, `row`, `container`, `col-*` …; the platform's own `.c-btn` and `.l-*` classes are fine); dark surfaces get `data-theme="dark"` (`references/fields-and-markers.md`). Component `name` short (≤ ±30 characters, the CMS list), the explanation in `description`.

Give the platform the **roles** (`references/spec-summary.md#stylesheetjson`), so the colour palette and the text editor match the design without AI guessing:
- `palette`: which colour is `primary` (usually the brand colour) and which is `secondary` (usually the dark text/band colour); optionally `accent`, `neutral`.
- `editor`: the colours a client may give to words in the text editor, per environment (`light`/`dark` band) – brand colour, text colour, white.
- `surface`: the background colour of the dark bands and of the light bands (one each).
- `editor_defaults`: default text and background in the text editor for light and dark bands.
- `fonts[].use`: `heading` and `body`.
- Colour scales and swatches: only a `palette` colour becomes a colour scale (family with shades; keep it to 2–4 roles, max 10); **every other `#RRGGBB` colour becomes a swatch** `--color-swatch-<token>` (one exact value, max 20). So max ±10 roles + 20 other colours: merge near-duplicates first. Tokens a-z/0-9/`-` and never ending with a palette setting (`-h`, `-s`, `-l`, `-lightness`, `-darkness`, `-light-angle`, …): write `--blue-light`, not `--blue-l`.
- `color` fields (a band or accent colour the client may change): give `data-sm-color` (and so `default` and the placements) a **token** (`--red-deep`), not a hex: the import links the field to the family or swatch, so it follows the palette. A hex stays a fixed colour.

If a text in the design has a coloured word (a highlighted word in a heading or intro), write it as `<span data-sm-text-color="--token">…</span>` with a token that has `editor`, not as a styled `<em>` or a one-off class: then the client can change or remove the colour in the editor.

### 5. `sm-package.json`, pages and meta

- `sm-package.json`: `spec: "sm-package/2"`, `platform_classes` (version of the platform classes contract, e.g. `"0.5"`), `client` (`name`, `slug`, `domain`), `mode`, `level`, `languages[]` (`code`, `locale`, `name`, `folder`, exactly one `primary`), `source`, `site`, `layout` (`{"header": ["header"], "footer": ["footer"]}`: the component ids in the header and footer area of the layout, in order), `pages[]`, `menu[]`, `albums[]`, `integrations[]`, `libraries` (union, info), `effects` (recipes used), `checks`.
- `pages[]`: one entry per page of the sitemap, built or placeholder. Page slugs are in the client's language (they are URLs). `old_url` (one string) for redirects from the old site; only for pages that existed on the old site (the home page needs none).
- **`pages[].meta` for every page, placeholders too**: `title` (≤ 65 characters), `description` (≤ 160), `og_title`, `og_description`, `og_image` (`media:<id>`, an image ≥ 1200 px), optional `structured_data` (one Schema.org JSON-LD object or a list, with `@context` and `@type`, no `<script>` tag, only facts you know; typically the business type on home – `Restaurant`, `AutoRepair`, `LocalBusiness` … –, `Service` on service pages, `Menu` on a menu page, `ContactPage` on contact), `keywords`, `noindex`, `nofollow`, `canonical`.
- `menu[]`: items with `page`, `url` (+ `external`) or `anchor`; `children` for one submenu level. Every page only once in the whole menu; a main item without its own page = only `label` + `children` (menu label); subpages get `/<main item>/<slug>` as URL, so `old_url` redirects follow the new structure. Multilingual: labels as an object per language code, optional `pages[].slugs` per other language (see `references/spec-summary.md`).
- `pages/<slug>.json` for every built page: `page`, `meta` (same title/description + `theme_color`, `favicon`), `components[]` in page order with **only content components** (header and footer are in `layout`, not on the page).

### 6. Effects (only for `level: premium` and only if the design has them)

Follow `references/effect-contract.md`: recipe files in `effects/<name>.js`, `data-sm-effect` on the section root, parameters as `data-fx-*`, a fallback, `effect` block in `component.json`, `effects/README.md` with one row per recipe. A `standard` package contains no premium recipes; `effects/README.md` then says so.

### 7. Run the checks (scripts)

The scripts live in this skill's `scripts/` folder (Python 3 + `beautifulsoup4`; `node` for the JS syntax check). Run them from anywhere with the package folder as argument:

```bash
S=<skill>/scripts; P=<package folder>
python3 $S/rebase_rem.py $P          # only when scale.body is not 1rem yet: 1rem = body text, rescales every rem value
python3 $S/extract_fields.py $P      # fields (and forms) from the HTML → component.json + placements (re-run after every HTML change)
python3 $S/build_preview.py $P       # preview/index.html from the package only (add a page slug for other built pages)
python3 $S/check_package.py $P       # spec check: must end with RESULT: OK
python3 $S/check_migration.py $P/preview/index.html --md   # 18 rules: 0 FAIL
python3 $S/make_zip.py $P [outdir]   # zip <client>_sm2_<date>_<time>.zip, refuses if check_package fails
python3 $S/expected_result.py $P > <tests>/<client>-import.md   # test plan for the import
```

Fix the package, never the preview (the preview is rebuilt from the package). Fix errors at the source: a field error in the HTML → change `component.html` and run `extract_fields.py` again. Warnings are allowed but each one is explained in `report.md` (e.g. an unused logo variant, a photo narrower than 1200 px → ask the client for a better one).

Then open the preview over http(s) (not `file://` when fonts or external images are involved) on desktop (1440 px), mobile (390 px) and with reduced motion, and check there are no JS errors and that every section looks like the design. If you cannot open a browser, say so in `report.md` instead of claiming it was checked.

**Without scripts** (Claude Design, no Python): do steps 1–6 the same way, fill `fields` in `component.json` and the placements by hand, and go through `references/checklist.md` item by item. Say in `report.md` that the checks were done by hand; the import validates again on upload.

### 8. `design-log.md`, `report.md`, delivery

- `design-log.md` (client's language): the decisions that shaped the package (structure, components, level, image choices, integrations), so a later revision stays consistent.
- `report.md` (client's language) with these sections: what changes, open questions for the client (unknown facts, better photos, generated images to approve), integrations and how they come back, redirects, forms (what is sent where; the recipient to confirm with the client), things the spec cannot carry yet (e.g. a second old URL for one page, a form action other than Mail: describe them), and **Controle/Checks** with the output of `check_package.py`, the `check_migration.py --md` table and the browser check.
- Deliver: the package folder, the zip, the test plan, and a short summary (pages built/placeholder, components, media, integrations, warnings, open questions).

## Revisions

When a package needs a change, edit the package files (not the preview), then repeat step 7 and make a **new** zip (new timestamp in the name: never overwrite a delivered zip). Uploading a package with the same `client.slug` replaces the previous one in SiteManager. Note the change in `design-log.md`.

## Things that commonly go wrong

- A content group written as fixed fields (`title`, `intro`, `button1_link`, `button2_link`): the client cannot add, move or remove one element. Make it a list of blocks (`data-sm-repeater` + `data-sm-item="<type>"`, buttons as `buttons` → `button` with the option `button_type`, headings with `data-sm-tag`); check_package warns.
- A header or footer without `data-theme` on its root: they sit in the layout outside `main`, so the platform buttons lose their colour; always set `data-theme="light"` or `"dark"` (check_package warns). A header script that marks the active page by path only: in the CMS view all menu links share one path, so compare `pathname + search`.
- A void element as item (`<hr data-sm-item="divider">`): wrap it (`<div class="l-content-item" data-sm-item="divider"><hr></div>`), every row needs a first child for the CMS. An option in a list without a sensible `default` (the value of a new row): `extract_fields.py` fills it from the first item (`h1` → `h2`); set `h1` by hand only where a new heading really is the page title.
- Two items of one block type with different markup (one button with an icon, the other without): the first item of each type is the template, so all items of a type share their markup (check_package errors).
- Own button classes (`.button`, `.btn`, `.cta`) or button styling in a component: use `.c-btn` with `data-button-type`; the look is `stylesheet.json → buttons[]` (check_package errors).
- Own container (`.wrap`, max-width + `margin: auto`) or legacy `.container/.row/.col-*`: use `.l-container` and the platform grid.
- `sm-package.json` without `platform_classes`: the checks cannot tell which contract applies.
- Rem values written on a 16 px root while the body text is 17 px (`body{font-size:1.0625rem}`): on the platform the root is the body text, so every rem size grows by 6 %. Write the body as `1rem` + `scale.body.size_px` and the rest relative to it, or run `rebase_rem.py` (check_package errors).
- An icon simplified to fit the icon library (the disc moved to a wrapper, the animated parts dropped): keep the svg of the design with its classes; the import makes it a Code icon (spec change 53). Only an id, script, event attribute or external reference inside is an error.

- A card whose heading link covers it with `a::after` (stretched link) works in the design but not on the platform: the global stylesheet makes every heading `position: relative`. Set `position: static` on the heading (check_package warns).
- Two media fields side by side for "image or video": both render, also empty. Use a repeater with `data-sm-max="1"` and an item per type (spec change 55 a).
- Links to pdfs on the old site: download them into `files/` and link `media:<id>` (spec change 55 c).
- No `stylesheet.json → container`: the platform keeps its own container width (1240 px), so every section is slightly wider or narrower than the design.

- Content components without `ai_instructions` (Maya cannot use them until Cody writes them, with AI), or instructions that name the client, describe the current texts, or mention classes: they must be generic and English.
- Header or footer placed on a page (or a `sitewide` key): they are layout components and belong only in `sm-package.json → layout`.
- A form as a note in `report.md`, an own submit script, an `action`, a `mailto:` form or an iframe of a form service: since spec change 43 a form is `<form data-sm-form>` and the platform sends it. Also: a form without `data-sm-recipient` (the mail goes to the brand information or the importer), a second e-mail field, a link inside a checkbox option (the platform shows options as plain text: put the privacy link in a text next to the form), or fields marked inside the `<form>` (lost in the import).
- Rich text in a `<p>`/`<h*>`/`<span>`: rich text fields are only allowed on a `<div>` with blocks inside.
- Running text written as a `text` field (`<div class="field-text">Lange zin …</div>` without `<p>`): in the CMS it becomes one line without formatting. Wrap it in `<p>` (`check_package.py` warns). A link in rich text to an anchor on another page (`/contact#form`): the import drops the anchor – link to the page. A component selector `:is(p,.field-text)` with a margin doubles once the text is in a `<p>`: select the field only.
- A field on the component root, content outside the blocks, blocks with different parents, or a field/text in the wrapper elements between the root and the blocks (spec change 50).
- A photo or video in the same block as the text, buttons or list next to it (only the whole block is selectable in the CMS, the image cannot be replaced inline): give it its own block (spec change 50). A block on an `<img>` (void element): wrap it.
- An image whose `src` is not in `media.json` (`extract_fields.py` reports it): add the media item, use the exact same URL.
- Text injected by JavaScript (`innerHTML`, counters that write text): the import cannot make it editable. Keep all text in the HTML.
- Placeholders without `meta`, or an `og_image` that is not an image in `media.json`.
- Dutch or other non-English system names (`data-sm-veld`, `stijl.json`, field `titel`): system names are English, content is in the client's language (`references/naming-rule.md`). The same goes for what the CMS user sees as a name or label of the system: component `name`, block and field labels, `help`, a fixed `row_label` are English ("Opening hours", not "Openingsuren"); the field values stay in the client's language.
- JavaScript outside an IIFE, or a component script that only handles the first instance.
- CSS in a component that targets `html`/`body` or another section (check_package warns): move it to `base.css`.
- File names with spaces or accents (`maïsplank.jpg`): the import skips them. Use `a-z0-9-` (content language is fine: `maisplank.jpg`).
- Colours that only exist as shades or one-off hex values in a component: every colour the design uses is a token in `colors[]` (palette roles = colour scales, max 10; other `#RRGGBB` colours = swatches, max 20), otherwise the platform reports it at the checks step.
- A zip name in another format than `<client-slug>_sm2_YYYY-MM-DD_HHMM.zip`: always let `make_zip.py` name it.
- Tracking scripts, analytics and cookie banners from the old site: never put them in the package; list them in `report.md` (they are project settings).
