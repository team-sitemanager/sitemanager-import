# Checklist without scripts

Use this when Python/`node` are not available (e.g. Claude Design). It mirrors `check_package.py`, `check_migration.py` and `make_zip.py`. Go through every line and report the result in `report.md → Checks` with "checked by hand". The SiteManager import validates the zip again on upload.

## Fields by hand (instead of extract_fields.py)

For every component, write `fields` in `component.json` from the HTML:
- one entry per `data-sm-field` outside repeaters: `{ "name", "type", "default" }` (types and how to recognise them: `fields-and-markers.md`); images get `"album"` from `albums` and `default` `"media:<id>"`; a `richtext` field gets `"editor": "inline"` (`"basic"` when it holds a list) and its value as HTML with internal links as `page:<slug>`;
- one entry per `data-sm-repeater`: `{ "name", "type": "repeater", "fields": [ {name, type} … ], "default": [ {…}, … ] }` with one row per `data-sm-item`;
- a repeater whose items have a block type (`data-sm-item="heading"`) gets `"blocks": [ {name, fields: [...]} … ]` instead of `fields` (one block per type, fields taken from the first item of that type) and every row gets `"_block"`; a repeater inside an item is a field of that block with its own rows; `data-sm-tag` adds the option field `<field>_level` (`options` = the listed tags, `target: "tag"`, value = the tag); `data-sm-option` adds an option field (`options`, `target: "attr:<attribute>"` or `"class"`, value = the attribute value or the class present);
- one entry per `data-sm-form`: `{ "name", "type": "form", "fields": [ {type, label, required, width, placeholder, autocomplete, options, layout} … ], "recipient", "subject", "submit", "success", "error" }` (no `default`; see `spec-summary.md#forms`);
- a field that appears twice is listed once;
- for every placement in `pages/*.json` (content components only), `fields` = the same values (`name → default`); header/footer layout components are not placed (their content is `default`).

## Package (check_package)

Files and names
- [ ] root has `sm-package.json`, `stylesheet.json`, `media.json`, `base.css`, `base.js`, `design-log.md`, `report.md`, `preview/index.html`, `effects/README.md`
- [ ] root folders only `pages components effects media logos video audio files preview`
- [ ] all JSON is valid (no comments, no trailing commas); all system names English, no legacy Dutch markers
- [ ] every file and folder name uses only `A-Z a-z 0-9 . _ -` (no spaces, no accents)

sm-package.json
- [ ] `spec` = `sm-package/2`; `client.name`, `client.slug` (a-z0-9-); `mode` move-and-improve|build; `level` standard|premium
- [ ] `languages`: each has `code`, `locale`, `name`, `folder` (a-z0-9-); exactly one `primary`
- [ ] `pages`: unique slugs; `status` built (with an existing `file`) or placeholder; `old_url` one string
- [ ] every page has `meta` with `title` (≤ 65), `description` (≤ 160), `og_title`, `og_description`, `og_image` = `media:<id>` of an image (≥ 1200 px); `structured_data` objects have `@context` and `@type`, no `<script>`, only `media:` ids that exist; `noindex`/`nofollow` booleans; `canonical` `self` or URL
- [ ] `menu`: each item exactly one of `page` (existing slug) / `url` / `anchor` (a-z0-9-, and a component root with `data-sm-anchor`), except a main item with only `label` + `children` (menu label without page); `children` only one level deep
- [ ] `menu`: every page only once in the whole menu (main + submenus), never the home page as a child; a main item whose page is also one of its children is written as a label without `page`
- [ ] `llms.txt` in the root + `"llms": {"file": "llms.txt", "source": "memory"|"generated"}` (spec change 68): UTF-8 without BOM, ≤ 1 MB, no `<?`/`<script`; first line `# <client.name>`, a `> summary`; every link to the site is a NEW URL of a page of the package (`/<main item>/<slug>` for a submenu page, `/<collection page>/<item slug>`, the language folder when multilingual), never an `old_url` or a page that no longer exists; external links are fine
- [ ] `menu`: labels a string or an object per language code of `languages`; `pages[].slugs` only for language codes of `languages` (not the primary one), slugs a-z0-9- without the main item
- [ ] `integrations`: type embed (with `placement` footer|component:<id>|page:<slug> and `code`) or link

media.json
- [ ] design files (spec change 66): every design element the client does not manage in the CMS (photo behind the page, pattern/texture file) is `type: "design"` with only `file` in `design/` (no `url`, `album`, `alt`), jpg/png/gif/webp/avif/svg, ≤ 5 MB and 6000 px (aim < 1 MB), a safe svg; `media:` of it only in `page_background.image` and `url("media:<id>")` in `base.css` – never in `component.css` or a field
- [ ] unique ids; each item (other than `design`) has `id`, `album`, `type` (image|icon|video|audio|file), `alt`, `origin` (original|generated|client), `used_in`, and `url` or `file`; the format fits the type
- [ ] `sm-package.json → site`: optional `theme` `light`|`dark` (dark only for a site that is dark everywhere; components keep their `data-theme`); `logo` and `favicon` are `media:<id>` of images; `site.logo` = the logo in the header (`data-sm-logo`); another logo version elsewhere is an image field with its own media item, not `data-sm-logo`
- [ ] every image (url or file) ≤ 10 MB, longest side ≤ 4000 px, ≤ 25 megapixel (`width`/`height` filled in); larger → downloaded, max. 1920 px wide, delivered as `file` with `source_url`; logos svg or png ≤ ±1000 px without extra lines hidden by CSS; no network → a clear note in `report.md`
- [ ] `id` starts with `<album>/`; the album exists in `sm-package.json → albums`
- [ ] every `file`, `generation` and `variants` path exists; video mp4 ≤ 100 MB with a `poster`; audio and documents ≤ 30 MB
- [ ] every `media:<id>` anywhere in the package exists in media.json; unused items are explained in the report
- [ ] documents (pdf, docx, xlsx, pptx) of the old site are in `files/` as type `file` and linked as `media:<id>`; no link to a document on another site (spec change 55 c)

stylesheet.json
- [ ] has `colors`, `fonts`, `fonts_source` (object with `url`), `scale`, `buttons`, `base_css`, `base_js`; every colour value equals its token in `:root` of base.css
- [ ] `page_background.color` = the background of the design as a token of `colors[]` (also white); a pattern only as CSS in `image` (gradients and/or an svg data URI with the colours written out, ≤ 4 KB, no `{ } ;` outside `url()`), a file only as a design file `media:<id>` (one per `image`; spec change 66); `body` in `base.css` has the same colour/pattern, not the design file (spec change 61)
- [ ] no `position: fixed` with a negative `z-index` in a component or `base.css` (it covers the other components in the CMS view); a photo behind the whole page = a design file in `page_background` (`size: cover`, `attachment: fixed`, `color` = the colour of the photo), no header block with `data-sm-layer="background"` (spec change 66; 65 b lapses)
- [ ] `container` = the content width and the gutter of `.l-container` in the design (`width`, `gutter`, optional `gutter_tablet`/`gutter_mobile`; px or rem); no `spacing.container` (spec change 54)
- [ ] the body text is **1rem** (`scale.body` 1rem + `size_px`; `body{font-size:1rem}`; no font-size on `html`/`:root`) and every rem in `base.css` and `component.css` is relative to it (spec change 52)
- [ ] every button type a component uses (`data-button-type`, the options of a button type field) has an item in `buttons[]`, also an own type (`a-z0-9_-`, e.g. `light`); no button look and no CSS `border` on `.c-btn` in `base.css`; at least one `font` gives the line-height (e.g. `600 16px/1.2 …`) (spec change 59)
- [ ] every type in `buttons[]` is readable in **both** themes, also on hover: the text against its background (a transparent background = the background of the theme, `editor_defaults.<theme>.background`) ≥ 4.5:1; the dark theme uses `dark` or, without it, the light colours – the platform also shows the buttons in zones of the other theme (its cookie modal is `data-theme="light"`, also on a dark site) (spec change 67)
- [ ] no selector of a component reaches a button by accident: rules on `li`, `span`, `a`, `ul` … are narrowed to the own elements (an own class, a child combinator, `:not(.c-btn__label)`), so they never touch `.c-btn`, its label or icon (error when such a rule sets a look) nor `ul.c-btn-group`/`li.c-btn-item` (warning) (spec change 67)
- [ ] every type in `buttons[]` has `padding` (vertical + horizontal, preferably `em`), `radius` and, for an outline button, `border` (`<width> solid <colour>`); colours a token, hex, `rgb()/hsl()`, `transparent` or `currentColor`
- [ ] roles: if any colour has `palette`, there is exactly one `primary` and one `secondary`, and no family twice; `editor` is `light`/`dark` (or a list); `surface` at most one `dark` and one `light`, only with palette roles; `editor_defaults` uses tokens from `colors[]`; `fonts[].use` is heading/body/accent; `breakpoints` are numbers
- [ ] colour scales = the `palette` roles only (2–4, never more than 10); every other `#RRGGBB` colour becomes a swatch: at most 20 of them (with roles: all; without roles: only `editor`/`editor_defaults`/`surface` colours)
- [ ] no colour token that ends with a palette setting (`-h`, `-s`, `-l`, `-lightness`, `-darkness`, `-light-angle`, `-dark-amount`, …): the import would rename the swatch to `<name>-c`
- [ ] every `color` field (`data-sm-color`, `default`, placements) uses a token of `colors[]` (`--token` or `var(--token)`) where the colour belongs to the design system; a `#RRGGBB` only for a one-off fixed colour
- [ ] every `data-sm-text-color="--token"` (component.html and field values) uses a token from `colors[]` that has `editor`

Components
- [ ] folder name = `id` (a-z0-9-); `type` header|content|footer; `files` only html/css/js, each ≤ 60 000 bytes; `over_hero` only on a header
- [ ] component.html: one root (`section`/`header`/`footer`) with `data-sm-comp="<id>"`, no field on the root, all content in blocks with a unique `data-sm-block`; blocks may lie deeper (one common parent, the wrapper elements in between hold only the blocks); every image or video outside a repeater row is its own block (with its decoration), `block_labels` in English (spec change 50)
- [ ] no `<script>`, `<style>`, `on*=`, `javascript:`, `<?`; tags balanced
- [ ] every selector in component.css starts from the root (`#<root id>` / `[data-sm-comp="<id>"]`); page-wide rules (html/body) are in base.css
- [ ] no `id` on the root (anchor = `data-sm-anchor`); CSS (component and base.css) and JS never select on an id, only `[data-sm-comp]` and classes; no `>`/`+`/`~` between two components
- [ ] a card made clickable by its heading link (`a::after` absolute + inset) has `position: static` on the heading (spec change 55 b); a choice between image and video is a repeater with `data-sm-max="1"` and one item type per option, never two media fields side by side (spec change 55 a)
- [ ] `component.json → name` short (≤ ±30 characters), the explanation in `description`
- [ ] every content component has `ai_instructions`: English plain ASCII text, `Purpose:` / `Usage Context:` / `* Use when:` (3–5 `  - ` bullets) / `* Do not use when:` (2–4) / `Building Instructions:` (2–5), ≤ 320 words, no client/brand/domain, no current texts, no classes/ids/CSS; or exactly `do_not_use`; none on header/footer
- [ ] every section, band or card with a dark/coloured background and light text has `data-theme="dark"`; a light surface with text inside it `data-theme="light"`
- [ ] `sm-package.json` has `platform_classes`; sections sit in `.l-container*`; buttons are `.c-btn` (`data-button-type`, `ul.c-btn-group > li.c-btn-item`, `span.c-btn__label`), no own button class, no `.wrap`/own container, no legacy `.container/.row/.col-*`; `stylesheet.json → buttons[]` has `type` (no `class`), `dark` where a button sits on a dark surface; platform prefixes `c- l- u- s-` only for contract classes
- [ ] every `:hover`/`:focus-visible` of a link (not a `.c-btn`) sets `color` and `text-decoration`; no Bootstrap 4 class names (`btn`, `card`, `lead`, `row`, `container`, `badge`, `nav`, `col-*`, …)
- [ ] `base.js` starts after `DOMContentLoaded` and follows later `.reveal` elements (`MutationObserver` on `document.body`); `base.css` has no sums of different units outside `calc()`
- [ ] every repeater item has the markup of the first item (same tags/classes/fields, only values differ; the first item has every field, optional ones empty + `:empty`); no inline `style` per item (index via `:nth-child()`)
- [ ] content groups (`.l-content-container` and every other stack of loose elements, also in header and footer) are repeaters with block types: one element per item, every item typed, items of one type with the same markup; buttons as a block `buttons` with an item `button` per button and the option `button_type`; headings with `data-sm-tag` (h1–h6, or h2–h6); no numbered button fields (`button1_link`); logo, menu, language switch and the navigation's call to action stay fixed
- [ ] the spacing of a `.l-content-container` is set with `--gap` (e.g. `--gap:0`), never with `gap`/`row-gap` (spec change 51)
- [ ] every `icon` field keeps the svg of the design (`viewBox` in camelCase; classes of its parts styled in `component.css`, scoped on `[data-sm-comp]`); no `id`, `<script>`, `on…=`, `javascript:`, `<foreignObject>`, `<iframe>/<object>/<embed>` or external `href`/`src` inside (spec change 53)
- [ ] header and footer components have `data-theme` on their root (`light` or `dark`, also for a light header); the header JS marks the active menu item by path **and** query (`pathname + search`)
- [ ] every item with `data-sm-item` is an ordinary element (div, li …), never `hr`/`img`/`input`; every option field in a list has a `default` within its `options` (the value of a new row: `h2` for a heading unless a new heading really is the page title, the usual button type)
- [ ] block types and their fields follow the vocabulary (`eyebrow`, `heading`, `text`, `buttons`/`button`, `list`/`list_item`, `links`/`link`, `divider`, `contact` …; main field = type name, others `<type>_<part>`); repeater `content` or `<part>_content`
- [ ] CSS and JS work for any number and order of rows (no `:nth-child()` on rows of a content list, no `+`/`~` between rows, no `aria-labelledby` from the root to a heading in a row); at most one h1 per page, counting the heading levels of the rows
- [ ] a component that sets its own text colour without `data-theme` also colours its headings (`:is(h2,h3){color:inherit}`)
- [ ] component JS and recipes do not assume the DOM is ready (the import wraps them; outside the import: start after `DOMContentLoaded`)
- [ ] repeaters only on block elements (div, ul, ol, tbody, section), never inside p/h1–h6/span/a; text fields not on a `<p>` (a `div` with a class)
- [ ] `<ul data-sm-menu>` in the platform markup (`a.c-nav__item`, `div.c-nav__sub > ul`), CSS on `.c-nav__item`/`.c-nav__sub`, active page and labels (`href="#"`) by the header JS
- [ ] skip link with `data-sm-skip-link`; header root `data-sm-layer="top"` when fixed/sticky; hero root `data-sm-hero`; an `over_hero` header has a `body:not(:has([data-sm-hero]))` rule in base.css
- [ ] links to a page are fields (`page:<slug>` in the values, written by extract_fields.py); every `page:<slug>` exists
- [ ] component `name`, `blocks[].label`, `block_labels`, field `label`/`help`, a fixed `row_label` and the `name` of colours, fonts and buttons in `stylesheet.json` are **English** (the CMS user sees them; spec change 49); field values, alt, SEO, page slugs/titles, menu labels, album names and form texts stay in the client's language
- [ ] optional `label`/`help`/`row_label`/`block_labels` within their limits (label ≤ 100, help ≤ 300 not on a repeater, row_label only on a repeater with `{field}` of the item)
- [ ] every piece of running text (block type `text`, intros, descriptions in cards, review texts, section introductions) is `richtext`: a `div` with `<p>` inside, value HTML with `<p>`; short labels (headings, eyebrows, button/link texts, price, phone, e-mail, address line, labels in lists) and text inside an `<a>` stay `text`; `editor` (optional) only on a `richtext` field and one of `inline`/`basic`/`heading`/`default`/`full` (`full` for an article: images, embeds, buttons, columns, dividers; the HTML follows the table of spec change 63, no own divs, classes or `style`); internal links in rich text are `page:<slug>` in the value, never `page:<slug>#anchor`; CSS styles the field, not the `p` inside it
- [ ] field names a-z0-9_; rich text only on a `div`; no fields inside `data-sm-logo`/`data-sm-menu`; `data-sm-menu` and `data-sm-languages` on a `<ul>`
- [ ] every field in `component.json` is in the HTML; every image `src` is a media item; albums exist
- [ ] album lists (spec change 64): `data-sm-field` + `data-sm-album` on a block element at the top level, the first child = the item template (`<img>` = image album, otherwise an `<a href>` = document album, items `type: "file"`), value = the album slug (or `album:<slug>`) of `albums[]`, the album has items of that type; no markers or ids inside, no fixed text in an image template; the example children in the order of `media.json`; the JS reads the items, never a fixed number
- [ ] no image of the old site (`client.domain`, or a media item's `url`) outside a field: the hidden `<img>` of a lightbox has no `src` (the JS sets it); a fixed image the client may change is a field
- [ ] forms: every `<form>` has `data-sm-form="<name>"` (a-z0-9_), sits in a block (not the root, not in a repeater, not in an inline element), at most one per component; no `data-sm-field`/`data-sm-repeater`/`data-sm-block` inside the `<form>`; no `action`, no submit JavaScript (`addEventListener('submit'`, `.submit(`, `onsubmit`) in component.js or base.js, no form of an external service in an iframe (component or `integrations[].code`)
- [ ] the field of type `form` in `component.json`: `fields` in the order of the HTML, each with a supported `type` (text, email, tel, number, date, url, textarea, select, radio, checkbox) and a `label`; **exactly one `email`**; options for select/radio/checkbox (plain text, no links); `width` 100/75/66/50/33/25; `recipient` = the client's e-mail address (missing → the import uses the brand information or the importer: report it); texts a string or an object per language code; `redirect` `page:<slug>` or an https URL; `copy_to_visitor` true/false; a page override (`pages/<slug>.json → fields.<name>`) only with `recipient`, `subject`, `submit`, `success`, `error`, `redirect`, `copy_to_visitor`, `fields`
- [ ] a component with a form has no own field named `form_…` and at most ±20 own fields next to the form; the form is styled only through the platform form classes and an own class on the `<form>`
- [ ] effect: script exists, `data-sm-effect` in the HTML, listed in `effects`, poster or fallback, no premium effect in a standard package; no `data-sm-effect` without an effect
- [ ] `libraries` are catalogue names, not URLs; each integration has its embed field

Pages
- [ ] `sm-package.json → layout`: `header` and `footer` each list ≥ 1 existing component id with that `type`; no id in both; every `header`/`footer` component is in `layout`
- [ ] pages contain only `content` components (no header/footer, no `sitewide`); every component exists and its `type` matches
- [ ] every field of a placement exists in the component; repeater values are lists with known sub-fields and within `max` (with block types: every row has a known `_block` and only the fields of that block); option values are one of `options`; image values are `media:<id>`

Collections (spec changes 56 and 57, only with `collections[]`)
- [ ] every collection: `slug` a-z0-9- (= `collections/<slug>.jsonl`), `name`, `page` = the one page in `pages[]` with `type: "collection"` and `collection: "<slug>"`; `detail_pages` true/false, `order` manual/newest
- [ ] keys a-z0-9_-, unique over fields, categories, filters and relations; no field key `key`/`title`/`slug`/`published`/`order`/`seo`/`old_url`; field and option labels English, category/filter labels content
- [ ] field types `text longtext richtext image number link options date icon audio video file album`; `options` with `{value, label}` and at most one default; `decimals` only on number, `time` only on date; categories max 3 levels; relations to a collection of the package
- [ ] every line of the `.jsonl` is one valid JSON object (no empty lines, UTF-8 without BOM, `\n`); `key` unique, `title` present, `slug` unique per language (required with detail pages), `seo.title` + `seo.description` with detail pages
- [ ] every value fits its field type (numbers as numbers, option values, dates `YYYY-MM-DD`, `media:`/`album:`/`page:` exist); categories, filters and relation keys exist; related item keys exist in the target file
- [ ] `report.md` says the project needs the Collections module and how the detail page looks in the design
- [ ] detail template (spec change 57): `detail.templates` with one `{key, label, file}`; the file in `pages/` has `"template": "<collection>/<key>"`, no `meta`, and is not in `pages[]`/menu; every field the template shows is in the collection
- [ ] `item:<key>` values (`data-sm-source` in the HTML) exist and fit the field type; only at the top level of a template component or in a list row; components with `item:` values only on the template
- [ ] every list: `data-sm-list` + `data-sm-collection`, exactly one row template, settings with existing category/filter/item keys and a valid `order`; the same text comes from the item everywhere (no copies in fixed fields)
- [ ] spec change 60: a list of a collection with `order: "newest"` has an `order` setting; every item of a collection with categories has a category; an option/colour field from the item (`data-sm-option-source` / `data-sm-source`) uses an `options` or `text` field whose values are `a-z0-9-`
- [ ] load more and filters (spec change 58): the button `data-sm-load-more` and the filter bar `data-sm-filterbar` are in the block of their list, outside the row, with a text field; every filter group is a category with children, has a valid `data-sm-filter-type` and exactly one `data-sm-filter-all`; the active button is styled with `.s-active`; the placement has `navigation: load_more` + `limit` when there is a button; JS on the items listens to `sm-list:change` (or a MutationObserver); a fixed selection `items` on all placements of the component or on none
- [ ] no placeholder links (`#`, `#facebook`): a link is `page:`, `media:`, `item:link`, a full URL, `mailto:`, `tel:` or an anchor that exists

JavaScript
- [ ] every `.js` (outside preview/) parses and is wrapped in an IIFE: `(() => { … })();` – no globals

## Preview and the 18 rules (check_migration)

- [ ] the preview is assembled only from the package (header, main with the content components in order, footer; base.css + component CSS; base.js + component JS + recipes once); meta, og:image, favicon and JSON-LD in the head
- [ ] go through the 18 rules in `migration-rules.md` on the preview: rule 5 always by eye
- [ ] the preview works in a browser (desktop, mobile, reduced motion) without JS errors

## Zip (make_zip)

- [ ] all checks above pass
- [ ] only the types `json html css js md txt jpg jpeg png gif webp svg mp4 mp3 pdf docx xlsx pptx` (+ `jsonl` only in `collections/`); no hidden files, no spaces or accents in file names
- [ ] `sm-package.json` in the root of the zip (zip the **contents** of the folder, not the folder); ≤ 100 MB
- [ ] name `<client-slug>_sm2_<YYYY-MM-DD>_<HHMM>.zip`, a new name for every delivery

## Own detail pages and articles (spec changes 62, 63)
- [ ] an own detail page only for an item with its own structure (otherwise the template); `detail.file` = `pages/<collection>/<item-key>.json` with `"item": "<collection>/<item-key>"`, content components only, no `meta`, not in `pages[]`/menu; one file per item
- [ ] a component with `item:` values stands only on detail pages (template or own pages) of one collection; on an own page the other values are the content of that placement; a component showing `item:body` on the template is not reused with own text on an own page
- [ ] with `detail.own_components_only: true` an own page uses only components that stand on detail pages of that collection alone
- [ ] an article field (`body`) of a collection is `richtext` with `editor: "full"`; the template component shows it with `item:body` and the same `editor`
- [ ] rich text with `full`: images `media:<id>` of an image with alt, rows of 2–4 images, embeds only YouTube/Vimeo/Google Maps, 1–4 buttons in `div.c-btn-group` with a type of `buttons[]`, columns with a valid width and no columns in columns; no `blockquote`/`table` in a field of an item; links to an item as `item:<collection>/<key>` only in rich text
