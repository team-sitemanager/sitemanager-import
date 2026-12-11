# sm-package/2 – summary of the spec

The full spec is maintained by SiteManager; this summary covers everything a package needs and is what the import expects. JSON is strict JSON: no comments, no trailing commas.

## Contents
- [Folder layout](#folder-layout)
- [layout](#layout)
- [sm-package.json](#sm-packagejson)
- [pages/<slug>.json](#pagesslugjson)
- [components/<id>/](#componentsid)
- [Blocks: image and content apart](#blocks-image-and-content-apart)
- [Content as a list of blocks](#content-as-a-list-of-blocks)
- [Forms](#forms)
- [Collections](#collections)
- [media.json](#mediajson)
- [stylesheet.json](#stylesheetjson)
- [Zip](#zip)
- [What the import does with it](#what-the-import-does-with-it)
- [Not in the spec yet](#not-in-the-spec-yet)

## Folder layout

```
<client-slug>/
  sm-package.json        manifest
  stylesheet.json        tokens, fonts, scale, buttons
  base.css / base.js     sitewide base style and the one reveal observer
  media.json             every image, logo, icon, video: album, alt/SEO, origin, use
  pages/<slug>.json      meta + components in order (built pages only)
  components/<id>/       component.html, component.css, component.js (optional), component.json
  effects/README.md      (+ <name>.js recipes for premium)
  media/<album>/         local images (own or generated) + <file>.json (origin/prompt) when generated
  logos/                 favicon png 512 + 32 + 180, own logo files
  video/                 mp4 + poster (when used)
  audio/                 mp3 (when used)
  files/                 documents: pdf, docx, xlsx, pptx (when used)
  design/                design files: page background photo, pattern/texture files (spec change 66, when used)
  collections/<slug>.jsonl  items of a collection, one JSON object per line (spec change 56, when used)
  llms.txt               llms.txt for the live site (llmstxt.org), links to the NEW URLs (spec change 68; make_llms_txt.py)
  preview/index.html     built from the package (not imported); preview/assets/ for lighter preview images
  design-log.md          decisions (client's language)
  report.md              client/sales report + result of the checks (client's language)
```

No other folders in the root. Required files: `sm-package.json`, `stylesheet.json`, `media.json`, `base.css`, `base.js`, `design-log.md`, `report.md`, `preview/index.html`, `effects/README.md`.

## sm-package.json

```json
{
  "spec": "sm-package/2",
  "platform_classes": "0.5",
  "client": { "name": "Garage Voorbeeld", "slug": "garage-voorbeeld", "domain": "garagevoorbeeld.be" },
  "mode": "move-and-improve",
  "level": "standard",
  "languages": [ { "code": "nl", "locale": "nl-BE", "name": "Nederlands", "folder": "nl", "primary": true } ],
  "source": { "url": "https://www.garagevoorbeeld.be/", "read": "2026-11-26", "platform": "Wix" },
  "design": { "round": "R1", "log": "design-log.md" },
  "site": { "logo": "media:logos/garage-logo", "favicon": "media:logos/favicon", "theme": "light" },
  "layout": { "header": ["header"], "footer": ["footer"] },
  "pages": [
    { "slug": "home", "title": "Home", "file": "pages/home.json", "menu": true, "status": "built",
      "meta": { "title": "…", "description": "…", "og_title": "…", "og_description": "…", "og_image": "media:home/garage-gevel",
                "structured_data": { "@context": "https://schema.org", "@type": "AutoRepair", "name": "Garage Voorbeeld", "image": "media:home/garage-gevel" } } },
    { "slug": "diensten", "title": "Diensten", "menu": true, "status": "placeholder", "old_url": "https://www.garagevoorbeeld.be/onzediensten",
      "meta": { "title": "…", "description": "…", "og_title": "…", "og_description": "…", "og_image": "media:home/werkplaats-brug" } }
  ],
  "menu": [
    { "label": "Home", "page": "home" },
    { "label": "Diensten", "page": "diensten", "children": [ { "label": "Banden", "page": "banden" } ] },
    { "label": "Over ons", "anchor": "over-ons" },
    { "label": "Take-away", "url": "https://order.example.com/…", "external": true }
  ],
  "albums": [ { "slug": "logos", "name": "Logo's" }, { "slug": "home", "name": "Home" } ],
  "integrations": [
    { "name": "Restomax", "type": "embed", "purpose": "reservations", "placement": "footer", "field": "footer.reservations_widget", "editable": false, "code": "<script …></script>" },
    { "name": "GoCar", "type": "link", "purpose": "used cars", "url": "https://…", "editable": false, "used_in": ["home/cars"] }
  ],
  "libraries": [],
  "effects": [],
  "checks": { "rules": "18 migration rules", "result": "report.md#checks" }
}
```

Required keys: `spec`, `platform_classes` (version of the platform classes contract the components are written for; `references/platform-classes/v<version>/`), `client` (`name`, `slug` a-z0-9-), `mode` (`move-and-improve` | `build`), `level` (`standard` | `premium`), `languages`, `layout`, `pages`, `menu`, `albums`, `integrations`, `libraries`. `source`, `design`, `effects`, `checks` are informative.

- **site**: `logo` = `media:<id>` of the logo of the navigation (`data-sm-logo` in the header → `[:swlogo:]` and the logo in Website Settings); `favicon` = `media:<id>` of the favicon (png 512). Without `site` the import falls back to `used_in` `site:logo` / `sitewide/favicon` and `pages/home.json → meta.favicon`. Optional `theme` (`light` | `dark`, default light): the colour mode of the whole site – boilerplate v1: the import sets it (Design > Appearance); boilerplate v0.5: only a message. It does **not** replace `data-theme` per component: every component with its own dark or light background keeps its `data-theme` (needed for version 0 and mixed pages). The text version of the logo is the name from the project's Company Information (otherwise `client.name`). `media:<id>` values in `structured_data` become `https://<website domain>/swfiles/files/<file>` (domain = `client.domain`, adjustable in the import).
- **languages[]**: `code`, `locale`, `name` (as shown in the language menu), `folder` (URL folder, a-z0-9-), `primary` (exactly one). Language management is a paid platform module: the import never installs it; a multilingual package can still be imported as a one-language site. **Translations** (optional): any text value (field values, `title`, `meta`, menu labels, alt) may be an object per language code `{"nl": "…", "fr": "…"}`; a plain string = the primary language. Missing languages are filled by the platform's AI translation after the user agrees.
- **pages[]**: `slug` (unique, client's language), optional `slugs` (slug per other language code), `title`, `status` (`built` needs `file`; `placeholder` = empty page in sitemap/menu), `menu` (true/false), `old_url` (one string, 301 redirect), `type` (omit; `collection` + `collection: "<slug>"` for the page of a collection, spec change 56).
- **pages[].meta** (required for every page): `title` (≤ 65), `description` (≤ 160), `og_title`, `og_description`, `og_image` = `media:<id>` of an image (≥ 1200 px wide recommended). Optional: `structured_data` (JSON-LD object or list with `@context` + `@type`; `media:<id>` values inside become URLs after the import; no `<script>`; no invented facts such as third-party review scores or unknown opening hours), `keywords`, `noindex`, `nofollow` (booleans), `canonical` (`self` or a URL).
- **menu[]**: exactly one of `page` (slug), `url` (+ `external: true` for a new window), `anchor` (one-pager: a menu page with external URL `#<anchor>` in the same window; the component root carries `data-sm-anchor="<anchor>"`). `children` = one submenu level, same shape. The platform renders the menu through `[:swmenu:]` (one standard menu; anything else is a custom menu inside a component and does not belong in `menu[]`). Menu rules:
  - **Every page appears only once in the whole menu** (main menu and submenus together); the home page is never a child.
  - A main item **with its own page** (`page` + `children`) becomes a clickable page with a submenu.
  - A main item **without its own page** has **only `label` + `children`** (no `page`/`url`/`anchor`): the platform makes it a menu label ("no page", opens the submenu). If the old site's main item points to a page that is also one of its children (e.g. "Rental" → `car-rental`, also the first child), write the main item as a label and keep the page only in the submenu.
  - Subpages get the URL `/<main item slug>/<slug>` (for a label: the slug of the label); keep `pages[].slug` **without** the main item. `old_url` redirects go to that new URL.
  - **Multilingual**: `label` may be an object per language code (`{"nl": "Diensten", "fr": "Services"}`), labels without a page too; the menu is one tree for all languages. Optional **`pages[].slugs`** = the slug per other language (`{"fr": "pneus"}`); `pages[].slug` stays the primary-language slug and the key `menu[].page` refers to. Without a translation the other languages get the primary text and slug (AI translation at the end of the import).
- **integrations[]**: `type` `embed` (the code goes into an `embed` field; `placement` = `footer` (every page, in a footer layout component) | `component:<id>` (a layout component too) | `page:<slug>`; `field` = `<component>.<field>`; `code` = the original embed code, unchanged) or `link` (only a URL used in link fields). Tracking, analytics and cookie banners are never included, only reported.
- **llms (spec change 68)**: `"llms": {"file": "llms.txt", "source": "memory" | "generated"}` + `llms.txt` in the **root** (UTF-8 without BOM, max 1 MB, no `<?` or `<script`). The import puts it online in the step Pages and menu (after the redirects) as the extra file `/llms.txt`; a site that already has one (usually the one of Memory) gets the option "Overwrite the existing llms.txt" (on by default). No llms.txt in the package = only a message in Checks and report. Every package gets one:
  - **source `memory`**: the project's SiteManager Memory already has an llms.txt (MCP tool `get_current_llms_txt`, or the download) → take it over with `make_llms_txt.py <package> --from <file> --write`.
  - **source `generated`**: no access to Memory → `make_llms_txt.py <package> --write` builds it from the package: H1 = `client.name`, a blockquote with the description of the home page, a section with the pages (menu order, then other built pages), a section per collection with detail pages, a section per other language, `## Optional` = placeholder pages outside the menu (privacy, accessibility); one line per link `- [Title](URL): meta description`.
  - **Links always to the new URLs** on the live domain: `https://<client.domain>/<slug>`, `/<main item>/<slug>` for a submenu page, `/<collection page>/<item slug>` for a detail page, `/<folder>/…` on a multilingual site. The llms.txt of Memory points to the old, crawled site (e.g. `/onzediensten`, `/blank`): `--from` turns every `old_url` (pages and items) into the new URL and drops links to pages that no longer exist. One file per site, in the primary language (with the links of the other languages in their own section).
- **libraries** per component in `component.json` (names from the SiteManager library catalogue, e.g. `"Swiper"`); the list in `sm-package.json` is the union (info).

## layout

```json
"layout": { "header": ["announcement", "header"], "footer": ["cta", "footer"] }
```

- Required. The component ids that go into the **header area** and the **footer area** of the platform layout, in order. The platform renders them on every page, before and after the page content (published: `layheader`/`layfooter`; their CSS/JS goes into the layout file, the JS runs once per page).
- Every id is a component with `type` `header` (header area) or `footer` (footer area); each area has at least one component; a component is in one area only.
- A layout component is **never** in `pages/*.json`. Its content is the `default` in `component.json` (one content for all pages = the layout item).
- Only for boilerplate v1 and boilerplate v0.5 projects with `"layout": {"header_footer": "pagecomps"}` (the two start templates). No linked header/footer components any more, no `sitewide` key.
- Cookie banners and modals of the template are already layout components in the project: never put them in the package.

## pages/<slug>.json

```json
{
  "page": "home",
  "meta": { "title": "…", "description": "…", "og_title": "…", "og_description": "…", "og_image": "media:home/garage-gevel",
            "theme_color": "#e8182a", "favicon": "media:logos/favicon" },
  "components": [
    { "id": "hero", "type": "content", "component": "components/hero", "fields": { "title": "…", "image": "media:home/garage-gevel" } }
  ]
}
```

- Order = order on the page; **only `content` components**. `type` must match the component's type.
- Header and footer are not on the page: see `layout` below.
- `fields` of a placement = the content of that placement (written by `extract_fields.py` from the HTML). A missing field falls back to `default`. Image values are `media:<id>`. Repeater values are lists of objects (with block types every object has `_block`).
- `meta` here may repeat `pages[].meta` and wins for built pages (keep title/description equal); it adds `theme_color` and `favicon`.

## components/<id>/

`component.html` (see `fields-and-markers.md`), `component.css` (plain CSS), optional `component.js` (IIFE), `component.json`:

```json
{
  "id": "hero", "name": "Hero", "description": "Wie, waar, wat + foto van de werkplaats en de afspraakknop.", "kind": "code", "type": "content",
  "over_hero": false,
  "ai_instructions": "Purpose:\n…\n\nUsage Context:\n* Use when:\n  - …\n* Do not use when:\n  - …\n\nBuilding Instructions:\n  - …",
  "files": { "html": "component.html", "css": "component.css" },
  "albums": { "image": "home", "cards.image": "home-services" },
  "fields": [ { "name": "image", "type": "image", "album": "home", "default": "media:home/garage-gevel" },
              { "name": "intro", "type": "richtext", "editor": "inline", "default": "<p>Onderhoud voor alle merken.</p>" } ],
  "effect": null,
  "libraries": [],
  "integrations": []
}
```

### ai_instructions

`component.json → ai_instructions` (optional, strongly recommended for every **content** component): the instructions Maya and the wireframe builder read to decide when the component goes on a page and how to fill it. The import writes them unchanged into the component (no AI); a component without them is unusable for the AI until Cody writes them in the step Checks and report. `description` stays the explanation for people, in the client's language.

- **English, plain text (ASCII: straight quotes, hyphens; the import converts typographic characters to ASCII and removes emoji), at most 320 words**, in exactly this format:

```text
Purpose:
<one or two sentences: what the component is and which job it does on a page>

Usage Context:
* Use when:
  - <3 to 5 situations>
* Do not use when:
  - <2 to 4 situations>

Building Instructions:
  - <2 to 5 rules for filling it in so it looks right>
```

- **Generic**: the component will be reused with other content and in other projects. Never the client, a brand, the website, the migration or the current texts/images; no class names, ids, placeholders, CSS or JS; no other components by name.
- **Building Instructions carry what only the designer knows**: a fixed number of repeater rows ("always exactly four rows", "2 or 4 so the grid stays even"), text lengths per field (in words), heading level (h1 only in a hero), the image ratio and kind (portrait 4:5, no text in the image), which fields belong together, when an optional field stays empty.
- `"ai_instructions": "do_not_use"` (exactly that string; the import reads a variant such as "Do not use" as `do_not_use` with a message, but the check fails on it) = the AI never puts the component on another page. Use it for signature pieces whose content and visual belong together (a one-off artwork, a scroll transition without content, a partner showcase); the import still builds and places the component where the package puts it.
- **Not on header/footer**: the import always sets `do_not_use` on layout components (a value there is ignored, check warns).
- The import validates with the same rules as the errors of `check_package.py`: a valid text is written as is and never replaced; only a missing or invalid one is written by Cody (with the invalid text as notes). A component that is already built in the project keeps its instructions on a re-import.
- `check_package.py`: warning when a content component has none; error for a wrong format (sections, order, lines outside bullets, markdown), more than 320 words, the client name/domain/slug, or implementation details; warning for a bullet count outside the ranges, a word from the client name, non-ASCII characters, text that does not look English, or a mention of the migration/current content.

- `id` = folder name (a-z0-9-). `files` may only contain `html`, `css`, `js`; each file ≤ 60 000 bytes.
- **Album list** (spec change 64): an `album` field (`data-sm-field` + `data-sm-album` on a block element) has the album slug as value (`"photos": "fotoboek"`; `album:<slug>` is accepted too) and `media_type` `image` | `file` (from the item template = the first child: with an `<img>` an image album, otherwise a document album with an `<a href>`). The import shows every item of the album in the order of `media.json`; src, alt, width/height and attributes pointing to the template image (image) or the href and, for a link with only text, the file name (document) become the item's variables; ids in the template are removed. An image of the old site outside a field (e.g. the hidden `<img>` of a lightbox) is not changed by the import: no `src`, the JS sets it.
- `fields` is written by `extract_fields.py` (one source of truth: the HTML). `albums` maps an image field (or `repeater.field`, nested `repeater.repeater.field`; block types are not part of the key) to an album slug. Internal link values become `page:<slug>[#anchor]`.
- Optional for the CMS form: per field `label` (string, **English**, ≤ 100), `help` (English, ≤ 300, not on a repeater); per repeater `row_label` (`"Service"` or `"{title}"`); per block type `blocks[].label` (English: "Heading", "Text", "Buttons", "Button"); per component `block_labels` (`{"<block>": "Label"}`). The component `name` and the `name` of colours, fonts and buttons in `stylesheet.json` are English too (spec change 49: everything the CMS user sees as a name or label of the system is English, the content stays in the client's language; `check_package.py` warns for a label that does not look English).
- Platform rules: no `id` on the root (anchor = `data-sm-anchor`), CSS/JS never on an id; menu in the markup of `[:swmenu:]` (`a.c-nav__item`, `div.c-nav__sub > ul`), active page by JS, no `menu_template`; skip link `data-sm-skip-link` (focus by the header JS); hero root `data-sm-hero`, fixed header root `data-sm-layer="top"`, pages without a hero via `body:not(:has([data-sm-hero]))` in base.css; repeaters only in block elements; text fields not on `<p>`. Details: `fields-and-markers.md`.
- `over_hero: true` only on a header that lies fixed/transparent over the first section (CSS of the package; there is no fallback any more).
- `effect` (premium only): see `effect-contract.md`.
- `integrations`: names of `sm-package.json → integrations` whose embed field is in this component.

### Blocks: image and content apart

Spec change 50 (`fields-and-markers.md#root-and-blocks`). Every image or video is its **own block** (`data-sm-block="image"` next to `data-sm-block="content"`), wherever it is (photo next to text, background, poster); its decoration (overlay, band, effect canvas) goes in the image block or the CSS. Blocks may lie **deeper than the root** (on the `.l-grid-area`s under `.l-container > .l-grid-wrapper > .l-grid`): all blocks share one parent; the elements in between are the wrapper and hold only the blocks. Names in `block_labels`, English. Inside a repeater row the image stays in the row.
- `check_package.py`: errors for blocks with different parents, fields/text/other elements in the wrapper elements, nested blocks, a block on a void element; a warning for a block with an `image`/`video` field and other fields or a repeater.

### Content spacing and icons

Spec change 51 (Q58). (a) The spacing of a `.l-content-container` is `--gap` (`--gap:0` + margins on the elements), never `gap`: the global stylesheet pulls the item after a lone heading up by `calc(var(--gap) * -1)`; `check_package.py` errors on `gap`/`row-gap` without `--gap` and the preview CSS has the same rule. (b) replaced by spec change 53 (below).

### Root size and buttons

Spec change 52 (Q59). **1rem = the body text of the design**: the platform puts the body size on the root (`html`, `--font-size--base`), so `scale.body` is `1rem` with its size in `size_px` (e.g. 17), `base.css` has `body{font-size:1rem}` and no font-size on `html`/`:root`, and every rem in `base.css` and `component.css` is relative to the body text (rem in `@media` conditions stays on the browser's 16 px). `check_package.py` errors when `scale.body` is not 1rem; `rebase_rem.py` converts a package written on a 16 px root; the preview sets `html{font-size:<size_px>px}`. **Buttons**: the import writes `padding` (one vertical and one horizontal value; preferably `em`), `radius` and `border` (`<width> solid <colour>`, drawn as a box-shadow, not counted in the size; `currentColor` follows the text colour, also on hover) of each type into the platform button variables, without AI; colours may also be `rgb()/rgba()/hsl()/hsla()`. Font, weight and focus are set by the style AI. **Own types** (spec change 59, Q68): `type` is `primary`, `secondary`, `text` or an own name (`a-z`, `0-9`, `-`, `_`; not `contact`/`social`/`sitemap`/`cart`); every type a component uses (`data-button-type`, the options of a button type field) has an item in `buttons[]`, also an own type such as `light` (spec change 59). The import creates an own type in the platform element Buttons (colours, hover, `dark` – without `dark` the same colours in dark zones –, padding, radius, border) and shows it in the stylesheet preview. The platform button sets background, text colour, border and padding with `!important`, so CSS of the package on `.c-btn[data-button-type="…"]` always loses: no button look in `base.css` (only motion). **Line-height**: the import takes it from `buttons[].font` (a type without `font` gets the one of the first type with a font) – give it in at least one `font` (warning). A real CSS `border` from `base.css` counts in the height (the `border` of `buttons[]` is a box-shadow): leave it out or count it in the padding. **Readable in both themes** (spec change 67, Q79): the platform shows the buttons also in zones of the other theme (its cookie modal is `data-theme="light"`, also on a dark site), so every type – the top-level colours in the light theme, `dark` (or, without it, the same colours) in the dark theme, normal and hover – has a text that contrasts with its background; a transparent background = the background of the theme (`editor_defaults.<theme>.background`, else `colors[].surface`). `check_package.py`: below 3:1 error, below 4.5:1 warning. **No selector reaches a button by accident** (spec change 67): the buttons are `ul.c-btn-group > li.c-btn-item > a.c-btn > span.c-btn__label`, so a rule of a component on `li`, `span`, `a` or `ul` (e.g. `[data-sm-comp="x"] li span { color }` for a list) also hits the button; narrow it to the own elements (an own class, a child combinator, `:not(.c-btn__label)`). `check_package.py`: error when such a rule sets a look on the `.c-btn` or inside it, warning when it changes the button group or item by element type.

### Icons

Spec change 53 (Q60; replaces 51 b). An `icon` field keeps the svg of the design. The import picks the source: a one-colour svg without classes, ids, `style`, `var()` or animation elements → icon library; any other svg → the Code source of the field, published unchanged. Style the parts in `component.css`, scoped on `[data-sm-comp]`; no `id`, `<script>`, `on…=`, `javascript:`, `<foreignObject>`, `<iframe>/<object>/<embed>` or external `href`/`src` inside (errors); `viewBox` in camelCase (`fields-and-markers.md#icons`).

### Container width

Spec change 54 (Q61 d). `stylesheet.json → container: {"width": "73.412rem", "gutter": "1.176rem", "gutter_tablet"?, "gutter_mobile"?}` = the content width of `.l-container` in the design (without the sides) and the space at the sides, in px or rem (rem = the body text). The import sets the platform variables `--container-width` (= width + 2 × gutter, the `max-width` of `.l-container`) and `--container-gutter`, with the tablet/mobile gutter in the platform breakpoints (992 / 576 px). `spacing.container` is gone. `check_package.py`: errors for an invalid width/gutter or an unknown key, warnings without `container` (the platform default stays) and for `spacing.container`. The preview uses the same values.

### Page background

Spec change 61 (Q71). `stylesheet.json → page_background: {"color", "image"?, "repeat"?, "size"?, "position"?, "attachment"?}` – **in every package**. The platform colours the page with `body { background: var(--color_body-bg) }` (Tokens & Setup) and the global `--color_body-bg` of the Color Palette (#fff); that rule beats a `body` background in `base.css`. The import sets `--color_body-bg` to `color` (a token becomes its palette variable, e.g. `var(--color-swatch-sand)`; the cookie banner and modals follow it).

- `color` (required): the background of the design as a token `var(--x)` of `colors[]` (preferred, also for white), or `#hex`, `rgb()`/`hsl()`, `transparent`.
- `image` (optional): a **CSS pattern** – one or more layers `linear-/radial-/conic-gradient()` (also `repeating-`) and/or `url("data:image/svg+xml,…")`, with tokens of the package in the gradients (inside an svg data URI write the colour out, `%23efe6d6`: an svg used as an image cannot see CSS variables); max **4 KB**; no `{`, `}`, `;` outside `url()`, no `#{`, script or `on…=`. `repeat`, `size`, `position`, `attachment` = plain CSS values. The import puts them as `background-image/-repeat/-size/-position/-attachment` on `body` in the sm-package block of Tokens & Setup.
- A **file** behind the page = a design file (spec change 66): `"image": "media:<id>"` on its own, or layers with gradients/svg data URIs and **one** `url("media:<id>")` (e.g. `linear-gradient(rgba(0,0,0,.35), rgba(0,0,0,.35)), url("media:design/bricks")`); the item has `type: "design"` (an `image`/`icon` there is an error). A **photo behind the whole page** (every page, behind every section and the footer) = a design item + `page_background` with `size: "cover"`, `position` (e.g. `center`), `repeat: "no-repeat"`, `attachment: "fixed"` and `color` = the colour of the photo (shown while it loads); with `fixed` the import writes a fixed layer `body::before` (`background-attachment: fixed` fails on iOS). A plain `url()` path to a file is an error.
- `base.css` keeps the same **colour** (and a CSS pattern) on `body` for older previews; a **design file** is not repeated in `base.css` (the import resolves `media:` there too, so the photo would load twice): `build_preview.py` draws `page_background` itself, as the import does.
- Without `page_background` the import changes nothing (no fallback to `base.css`): the page stays white.
- `check_package.py`: errors for a `color` that is no token/colour or a token missing from `colors[]`, an unknown key, an `image` layer other than gradients, svg data URIs and one `url("media:<id>")` of a design item, more than one file, an `image` over 4 KB, `{ } ;` outside `url()`, script, invalid `repeat`/`attachment`; warnings for a design file repeated in `base.css`, a fixed design file without `size`, `var()` inside an svg data URI, a missing `page_background` while `base.css` sets a body background, and a different colour or pattern in `base.css`.

**No fixed layers behind the page in a component (spec change 65, Q74).** In the CMS view every component is its own stack, so a layer with `position: fixed` and a negative `z-index` (e.g. a photo behind the whole page in the header) lies **over** the content of the other components. So:
- A colour or a pattern behind the whole page → `page_background` (above), never a layer in a component.
- A photo that belongs to one section (a hero) → an image field in its own block of that section (spec change 50), not a page background.
- A **photo behind the whole page** (all pages, behind every section and the footer) = a **design file** in `page_background` (spec change 66, above). The header block with `data-sm-layer="background"` of spec change 65 b (a transitional form) **lapses**: remove it with its image field (the import leaves the attribute alone and warns in Checks when both are there).
- `check_package.py`: warning for `position: fixed` with a negative `z-index` in `component.css` or `base.css`, for a block with `data-sm-layer="background"` (replace it by a design file), and for such a block next to `page_background.image`.

### Media choice, stretched links, documents

Spec change 55 (Q61). (a) A choice between media types (image or video) is a repeater with `data-sm-max="1"` and one block type per option, never two media fields side by side; an `icon` field stays one field (the import makes the list Icon / Image (svg) / Code (svg)) – `fields-and-markers.md#choice-between-media-types`. (b) The platform makes every heading `position: relative`: a heading whose link covers its card with `a::after { position: absolute; inset: 0 }` gets `position: static` (warning). (c) A document (pdf, docx, xlsx, pptx) of the old site goes into the package (`media.json` type `file`, `files/`), the link is `media:<id>`; a link to a document on another site is a warning.

### Running text and the text editor

Spec change 48 (`fields-and-markers.md#running-text-is-rich-text`). Every piece of running text is `richtext` (`<div class="field-text" data-sm-field="text"><p>…</p></div>`, value HTML with `<p>`), also one paragraph: the block type `text`, intros, descriptions in cards, review texts, the introduction of a section. Short labels stay `text` (headings, eyebrows, button and link texts, price, phone, e-mail, an address line, labels in lists), and so does text inside an `<a>`.
- `component.json`: a `richtext` field may have `"editor": "inline" | "basic" | "heading" | "default" | "full"` (`inline` = paragraphs with bold, italic, underline and links, the default for running text; `basic` + lists and alignment; `heading` a title as a heading block; `default` = the project's Text Editor Settings, what `full` meant before spec change 63; `full` = everything on: images, a row of images, embeds, buttons, columns, dividers – an article). The import passes it on as Cody does (Editor.js only). A `richtext` field of `collections[].fields[]` may have `editor` too (spec change 63).
- **Spec change 63 (Q70):** the allowed HTML per preset (table in `fields-and-markers.md#rich-text-with-the-block-editor`): with `full` also `<img src="media:<id>">`, `<figure data-sm-images>` (2–4 images), an `<iframe>` of YouTube/Vimeo/Google Maps, `<div class="c-btn-group"><a class="c-btn" data-button-type>` (1–4), `<hr>`, `<div data-sm-columns="1-1">` (10 widths, no columns in columns), `<div data-sm-embed="custom">`; `blockquote`/`figcaption`/`table` have no block yet (warning); own divs, classes, `style` = error. Links in rich text may be `item:<collection>/<item-key>` (the detail page of an item; not in a link field yet).
- Links in rich text: `page:<slug>` in the value (`extract_fields.py` converts the path) → an internal link of the text editor; external URLs, `mailto:`, `tel:` unchanged. No `page:<slug>#anchor` (in rich text or a link field): the import drops the anchor for now.
- `check_package.py`: warnings for a `text` field with running text (more than ±100 characters, more than one sentence, or in a row of the type `text`; not inside an `<a>`), a `richtext` value without a block (`<p>`), `page:<slug>#anchor`; errors for an `editor` outside the five values or on a field that is not `richtext`, and (spec change 63) for HTML outside the preset of the field, an `img` that is no image of `media.json`, an iframe of another service, more than 4 images or buttons in a row, a button type outside `buttons[]`, columns in columns or a width that does not fit, an `item:` link to a missing item.

### Content as a list of blocks

Spec change 45. Every content group (the stack of loose elements in one column: eyebrow, heading, text, buttons …; usually `.l-content-container`), also in header and footer, is a **repeater with block types**: `data-sm-repeater="content"` on the container, `data-sm-item="<block type>"` on each item. Items of one type share their markup (the first item of each type is the template); every item has a type.
- `component.json`: the repeater has `blocks: [{name, label?, fields: [...]}]` instead of `fields`; every row (in `default` and in the placements) has `_block`. A block may hold its own repeater (`buttons` → `button`, `list` → `list_item`, `links` → `link`).
- Buttons: a block `buttons` with one item `button` per button; the button type is an option on the `a.c-btn`: `data-sm-option="button_type" data-sm-options="primary|secondary|text" data-sm-option-attr="data-button-type"` → `{"name": "button_type", "type": "option", "options": [...], "target": "attr:data-button-type"}`.
- Heading level: `data-sm-tag="h1|h2|h3|h4|h5|h6"` on the heading (h2–h6 where the design allows no h1) → `{"name": "heading_level", "type": "option", "options": [...], "target": "tag"}`, value = the current tag. One h1 per page stays a content rule (`check_package.py` counts the levels).
- Header and footer components carry `data-theme` on their root (spec change 47); the header JS compares `pathname + search` for `aria-current`. The import keeps `data-sm-menu` / `data-sm-languages`, so CSS may select them.
- Option fields always list `options`; `target` = `class` (default), `tag` or `attr:<data-…|aria-…>`. In a list an option field has `default` = the value of a new row the client adds (Q52; `extract_fields.py` fills it from the first item, `h1` → `h2`; kept when changed by hand); the rows of the pages keep their own values. An item is an ordinary element, never a void element (`hr`, `img`, `input`): every row gets `[:cmsquickedit:]` as its first child. `data-sm-option` may sit next to a `data-sm-field` on the same element.
- Block types and fields follow one vocabulary (`fields-and-markers.md#naming-rule-for-block-types-and-their-fields`): `eyebrow`, `heading`, `subheading`, `text`, `buttons`/`button`, `list`/`list_item`, `features`/`feature`, `links`/`link`, `divider`, `image`, `icon`, `logo`, `contact`, `phone`, `email`, `address`, `social`, `rating`, `price`, `quote`, `badge`; main field = the type name, other fields `<type>_<part>`.
- Fixed (no list): repeaters of equal items (cards, reviews, hours), the fields inside a card, a form, logo / menu / language switch / the call to action of the navigation, images next to the text, elements that JS or an effect relies on.
- `check_package.py`: errors for mixed typed and untyped items, an item that differs from the first of its type, an invalid type name, `data-sm-tag` outside h1–h6 or without its own tag, an option without `data-sm-options`, `data-sm-option-attr` that is not `data-*`/`aria-*`, a button type that is not in `stylesheet.json → buttons[]` (spec change 59), a row with an unknown `_block` or an option value outside its options, a `default` outside `options`, `data-sm-item` on a void element; warnings for a content group still written as fixed fields (`.l-content-container` with fixed items, numbered button fields), an option field in a list without `default`, a heading block without `data-sm-tag`, a button without its type option, fixed buttons in a block, a common synonym as type name (`title` → `heading`), an `albums` key that is no image field, more than one h1 per page.

### Forms

A form of the site (contact, request, quote) is a field of type `form` (spec change 43, with the additions of 44). Marker in `component.html`: `<form data-sm-form="<name>">` in a block – details and markup in `fields-and-markers.md#forms`. `extract_fields.py` writes the field from the HTML:

```json
{ "name": "contact", "type": "form",
  "recipient": "info@garagevoorbeeld.be", "subject": "Vraag via de website", "submit": "Verstuur",
  "success": "Bedankt voor uw bericht.", "error": "Uw bericht kon niet verstuurd worden.", "redirect": "page:bedankt", "copy_to_visitor": false,
  "fields": [ { "type": "text", "label": "Voornaam", "required": true, "width": 50, "autocomplete": "given-name" },
              { "type": "email", "label": "E-mail", "required": true, "width": 50 },
              { "type": "select", "label": "Onderwerp", "placeholder": "Maak een keuze", "options": ["Onderhoud", "Banden"] },
              { "type": "textarea", "label": "Uw vraag" } ] }
```

- `fields` (required, in order): `type` = `text` | `email` | `tel` | `number` | `date` | `url` | `textarea` | `select` | `radio` | `checkbox`; `label` (required); optional `required` (boolean), `width` (100, 75, 66, 50, 33, 25), `placeholder`, `autocomplete` (an option of the platform), `options` (required for select/radio/checkbox: a list, each item a string or an object per language code; plain text, no links), `layout` (`row` | `column`, radio/checkbox). **Exactly one `email`** (the reply-to of the mail).
- Optional settings: `recipient` (one e-mail address; fill in the client's address – without it the import sends to the address of the brand information, otherwise to the user who imports, and reports it in Checks and report), `subject`, `submit`, `success`, `error`, `redirect` (`page:<slug>` or an https URL; then the visitor goes there instead of seeing `success`), `copy_to_visitor` (boolean).
- Texts (`label`, `placeholder`, options, `subject`, `submit`, `success`, `error`) may be an object per language code.
- **Per page**: `pages/<slug>.json → components[].fields.<name>` = an object that overrides `recipient`, `subject`, `submit`, `success`, `error`, `redirect`, `copy_to_visitor` or `fields` for that placement (e.g. another recipient). Without it the placement uses the component.
- **What the import does**: it replaces the `<form>` by the form of the platform (structure of Cody's forms: token fields, Form fields with one row per field, Form actions with the Mail action, SM_Form, the captcha of the project when installed) and keeps only the classes of the `<form>`. The field markup of the package is **not** kept: style forms only through the form classes of `references/platform-classes/` and the `<form>` element. The client edits the fields and the recipient in the CMS (Form fields / Form actions).
- **Not allowed** (check_package errors): no or more than one `email`; another type (`file`, `password`, `time`, hidden …); select/radio/checkbox without options; a form in a repeater, in an inline element or `data-sm-form` not on a `<form>`; a `<form>` without `data-sm-form`; more than one form per component; markers inside the form; an `action` or own submit JS; a form of an external service in an iframe (also in `integrations[].code`); own field names starting with `form_`. Warnings: no `recipient`; a link in an option (becomes plain text); a width or autocomplete the platform lacks; more than ±20 own fields next to a form (the import saves at most 40 field actions at once and stops with an error above that).

### Collections

Spec change 56 (optional; the project needs the Collections module). Structure in `sm-package.json → collections[]` (`slug`, `name`, `page`, `detail_pages`, `order`, `fields[]` with `key`/`label`/`type`/`list`/`required`/`options`/`decimals`/`time`, `categories[]` tree max 3 levels, `filters[]`, `relations[]`), items in `collections/<slug>.jsonl` (one item per line: `key`, `title`, `slug`, `published`, `order`, `seo` = the keys of `pages[].meta`, `old_url`, `fields`, `categories`, `filters`, `relations`). The collection page is the page in `pages[]` with `type: "collection"` and `collection: "<slug>"`. Field labels and option labels English, `name`/category/filter labels content. **Spec change 57:** `collections[].detail.templates[]` = one detail template `{key, label, file}` (file `pages/<collection>-<key>.json` with `"template": "<collection>/<key>"`, no `meta`, not in `pages[]`); a value `item:<key>` (`data-sm-source` in the HTML) = the field of the item on a template component (top level only) or in a list row; a component with `item:` values only on the template; a list = `data-sm-list="<name>" data-sm-collection="<slug>"` with one row template, field `type: "list"` with `collection`, row `fields` and settings (`categories`, `match`, `filters`, `order`, `direction`, `limit`, `navigation`, `random` or `items`) per placement; link values `page:`/`media:`/`item:link`/URL/`mailto:`/`tel:`/`#anchor` (no placeholders). Links to one item: `item:<collection>/<key>` in rich text (spec change 63), outside rich text still the collection page. Everything else: `references/collections.md`. **Spec change 58:** on the website a list can load more items (a button `data-sm-load-more="<list>"` with a text field in the block of the list, outside the row; placement `navigation: "load_more"` + `limit` per click; without a button `load_more_text`; `navigation: "scroll"` without a button) and be filtered (`data-sm-filterbar="<list>"` with groups `data-sm-filter-group="<category with children>"` + `data-sm-filter-type="buttons|buttons_multi|select"`, one template `data-sm-filter-all` per group, `.s-active` on the active button); the import writes the platform markup, SM Filter and Open data; JS on the items follows `sm-list:change`. A fixed selection `items` holds for every placement of the component (Q66 a). Details: `references/collections.md`. **Spec change 60 (Q65):** a list of a collection with `order: "newest"` needs an `order` setting (otherwise title A–Z); an option or colour field may take `item:<key>` of an `options`/`text` field (values `a-z0-9-`; `data-sm-option-source` next to `data-sm-option`); a collection without categories gets one default category from the import, an item without a category in a collection with categories is in no list. **Spec change 62 (Q69):** an item may have an **own detail page** instead of the template: `"detail": {"file": "pages/<collection>/<item-key>.json"}` on its `.jsonl` line; the file has `"item": "<collection>/<item-key>"`, only content components, no `meta`, is not in `pages[]`; `item:` values are allowed there too; the other values are the content of each placement (the same component may stand on every own page, with its own content). Components only on detail pages of one collection are linked to it; `collections[].detail.own_components_only: true` limits own pages to those components. `detail.template` per item stays an error.

## media.json

A JSON array:

```json
[
  { "id": "home/garage-gevel", "album": "home", "type": "image",
    "url": "https://static.example.com/…/garage.jpg",
    "width": 1920, "height": 1280, "format": "jpg",
    "seo_name": "garage-voorbeeld-garage-gevel", "alt": { "nl": "…" }, "description": { "nl": "…" },
    "origin": "original", "used_in": ["home/hero", "home/meta.og_image"] },
  { "id": "logos/favicon", "album": "logos", "type": "image", "file": "logos/favicon-512.png",
    "variants": { "32": "logos/favicon.png", "180": "logos/apple-touch-icon.png" },
    "width": 512, "height": 512, "format": "png", "seo_name": "…-favicon", "alt": { "nl": "…" },
    "origin": "generated", "used_in": ["sitewide/favicon"] }
]
```

- Required: `id` (= `<album>/<seo-name>`), `album`, `type` (`image` | `icon` | `video` | `audio` | `file`; `design` has its own rules, below), `url` or `file`, `alt`, `origin` (`original` | `generated` | `client`), `used_in` (may be empty: then it is only imported into its album, and the check warns).
- Optional: `width`, `height` (needed to check the size limits), `format`, `seo_name`, `description`, `quality_note` (e.g. "800 px: ask for a better photo"), `generation` (path to the prompt/origin json), `variants`, `poster` (video), `source_url` (with `file`: the original URL of an image that was downloaded and made smaller; information only, the import uses `file`).
- Types and formats: `image` jpg, png, gif, webp, svg (an svg stays an image with its colours); `icon` svg (icon library); `video` mp4; `audio` mp3 (in `audio/`); `file` pdf, docx, xlsx, pptx (in `files/`; a document of the old site always goes into the package and is linked as `media:<id>`, spec change 55 c).
- `url`: the import downloads the original in the background, one image per request. `file`: a file in the package (`media/<album>/…`, `logos/…`). Two items with the same `url` become one image in the library.
- **Limits**: image ≤ 10 MB, longest side ≤ 4000 px, ≤ 25 megapixel (the server must be able to decode it; the import itself makes images max. 1920 px wide). Larger: the skill downloads it, makes it max. 1920 px wide and delivers it as `file` with `source_url`. Logos: svg, otherwise png ≤ ±1000 px wide. Video mp4 ≤ 100 MB with `poster: "media:<id>"` (and a separate image field in the component); audio and documents ≤ 30 MB.
- **Design files** (spec change 66): every element of the design that the client does **not** manage in the CMS – a photo behind the whole page, a pattern or texture file, a decorative background – is a **design file** (Design > Design Files), not an image of the media library: a `media.json` item with `"type": "design"`, only `file` (in `design/`, never `url`: download and check it yourself), `seo_name` (the name in Design Files, cleaned to a-z A-Z 0-9 - _), `width`/`height`, `format`, `origin`, `used_in`; no `album`, `alt` or `description`. Formats jpg, jpeg, png, gif, webp, avif, svg; max 5 MB and 6000 px per side (aim well under 1 MB: it loads on every page); an svg without script, `on…=`, `foreignObject`, external references or DOCTYPE/ENTITY. Every design item becomes a design file, also an unused one. `media:<id>` of a design item only in `stylesheet.json → page_background.image` and in `base.css` as `url("media:<id>")` (also in a custom property that only `base.css` uses); **not** in `component.css` or a field yet (the CMS view has the component CSS inline – platform phase 3): a decorative image of one component stays an image field or an svg data URI. The client replaces a design file in Design Files with *Replace* (same name = same URL). Example: `{"id": "design/bricks", "type": "design", "file": "design/bricks.webp", "seo_name": "bakstenen-muur", "width": 1920, "height": 1280, "format": "webp", "origin": "original", "used_in": ["stylesheet:page_background"]}`. `check_package.py`: errors for a design item with `url`, without a file, another format, over 5 MB / 6000 px, an unsafe svg, `media:` of a design item anywhere but `page_background.image` and `base.css` (also a `var()` in a component of a custom property that holds one), `media:` outside `url()` in `base.css`, `media:` of another type in `base.css`; warnings for an unused design item, over 1 MB, the same name twice, `album`/`alt`/`description` (ignored).
- Site logo and favicon: `sm-package.json → site` (see above). `used_in` `site:logo …` / `sitewide/favicon` stay as information and fallback.

## base.js

`base.js` (sitewide, the JS panel of Global Classes) may run in the head and in the CMS view, where components are added after the load and again after every edit:

```js
(() => {
  const start = () => {
    document.documentElement.dataset.ready = '1';
    const show = el => el.classList.add('is-visible');
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } }), { threshold: .12 });
    const watch = n => { if (n.nodeType !== 1) return; if (n.matches('.reveal:not(.is-visible)')) io.observe(n); n.querySelectorAll('.reveal:not(.is-visible)').forEach(el => io.observe(el)); };
    watch(document.body);
    new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(watch))).observe(document.body, { childList: true, subtree: true });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
```

`base.css` is compiled as SCSS: sums of different units only inside `calc()`.

## stylesheet.json

```json
{
  "colors": [
    { "token": "--red",   "name": "Garage red", "value": "#e8182a", "role": "accent, primary button", "palette": "primary", "editor": ["light", "dark"] },
    { "token": "--ink",   "name": "Ink",   "value": "#151515", "role": "text, dark bands", "palette": "secondary", "surface": "dark", "editor": ["light"] },
    { "token": "--mist",  "name": "Mist",  "value": "#f4f3f1", "role": "light bands", "surface": "light" },
    { "token": "--white", "name": "Wit",   "value": "#ffffff", "role": "background", "editor": ["dark"] },
    { "token": "--red-deep", "name": "Rood diep", "value": "#b8101f", "role": "hover of the primary button, links on mist", "editor": ["light"] }
  ],
  "editor_defaults": { "light": { "text": "--ink", "background": "--white" }, "dark": { "text": "--white", "background": "--ink" } },
  "fonts": [
    { "token": "--display", "family": "Archivo", "fallback": "system-ui, sans-serif", "weights": [700, 800], "role": "headings", "use": "heading" },
    { "token": "--sans", "family": "Instrument Sans", "fallback": "system-ui, sans-serif", "weights": [400, 600], "role": "body text", "use": "body" }
  ],
  "fonts_source": { "type": "google", "url": "https://fonts.googleapis.com/css2?family=…&display=swap" },
  "scale": { "body": { "font": "400 1rem/1.6 var(--sans)", "size_px": 17 }, "h1": { "size": "clamp(2.235rem, calc(1.5rem + 3vw), 4rem)", "line_height": "1.02" } },
  "buttons": [ { "type": "primary", "name": "Primair", "background": "var(--red)", "color": "#fff", "hover": { "background": "var(--red-deep)", "color": "#fff" }, "dark": { "background": "var(--red)", "color": "#fff", "hover": { "background": "var(--red-deep)", "color": "#fff" } }, "padding": ".75em 1.4em", "radius": "4px", "border": "2px solid currentColor", "focus": "…" } ],
  "page_background": { "color": "var(--white)" },
  "links": {}, "spacing": {}, "container": { "width": "73.412rem", "gutter": "1.176rem" }, "radius": {}, "motion": {}, "image_grade": null,
  "breakpoints": { "mobile": 576, "tablet": 992, "desktop": 1200 },
  "base_css": "base.css", "base_js": "base.js"
}
```

Required: `colors` (token, name, value, role), `fonts` (token, family, fallback, weights, role), `fonts_source` (object `{type, url}`), `scale`, `buttons`, `base_css`, `base_js`; and in every package `page_background` (spec change 61: without it the page stays white on the platform). Values equal to `:root` in `base.css`. Names and roles are content (client's language). `stylesheet.json` describes design decisions, not how the platform stores them: one package works for every platform version (the import has an adapter per version).

**Roles for the platform** (optional, but give them: without roles the platform's AI has to guess):

| Key | Values | What the import does with it |
|---|---|---|
| `colors[].palette` | `primary`, `secondary` (both required as soon as one colour has a `palette`), then `accent`, `neutral` or another family name (a-z); one colour per family, max 10 families | that colour is the base (shade 500) of a **colour scale** (family, shades 50–950) in the Color Palette |
| (no `palette`) | any other colour with a `#RRGGBB` value | a **swatch** of the Color Palette: `--color-swatch-<token without -->`, one exact value without shades (max 20; see below) |
| `colors[].editor` | `"light"`, `"dark"` or a list of both | the colour can be picked in the text editor in that environment (light or dark band) |
| `colors[].surface` | `"dark"` or `"light"`, one colour per side; needs `palette` roles | the background of the dark/light bands: the darkest/lightest shades of primary and secondary are set exactly to this colour |
| `editor_defaults` | `{"light": {"text", "background"}, "dark": {"text", "background"}}` as tokens from `colors[]` | the fixed rows Default Text and Background of the text editor |
| `fonts[].use` | `heading`, `body`, `accent` | the fonts for headings and body text (without `use`: `scale.h1.font` and `scale.body.font`) |
| `breakpoints` | `{"mobile": 576, "tablet": 992, "desktop": 1200}` in px | global breakpoints (newer platform versions) |
| `page_background` | `{"color", "image"?, "repeat"?, "size"?, "position"?, "attachment"?}` (spec change 61; [Page background](#page-background)) | `--color_body-bg` of the Color Palette = `color`; a CSS pattern on `body` in Tokens & Setup |
| `container` | `{"width", "gutter", "gutter_tablet"?, "gutter_mobile"?}` in px or rem (spec change 54) | `--container-width` (= width + 2 × gutter) and `--container-gutter` of the platform, also in the breakpoints |

- **Colour scales and swatches**: only a colour with `palette` becomes a colour scale (family) of the Color Palette (shade 500 = exactly that colour, the platform calculates the other shades; max 10 families). **Every other colour with a `#RRGGBB` value becomes a swatch** `--color-swatch-<name>`: one exact value, no shades, **max 20**, not counted in the 10 families. Without any `palette` role only the colours with `editor`, `editor_defaults` or `surface` become a swatch (the platform AI sets the palette). Order for the 20 swatches: `editor`/`editor_defaults` colours first, then `surface`, then the rest; a colour with the same value as a family or an earlier swatch reuses that one. So: 2–4 roles (primary, secondary, optionally accent/neutral; never more than 10) and at most 20 other `#RRGGBB` colours. Drop near-duplicates (a line colour that is a tint of another colour) or write them as `rgba()`/`color-mix()` in the CSS; a colour without a `#RRGGBB` value is neither a family nor a swatch. White and black are the fixed text-editor colours.
- **Swatch name** = the token without `--`: a-z, 0-9 and `-`, starting with a letter, max 30 characters (the import lowercases and replaces other characters). A name that ends with a setting of a colour scale (`-h`, `-s`, `-l`, `-dark-amount`, `-darkness`, `-dark-angle`, `-dark-saturation`, `-light-amount`, `-lightness`, `-light-angle`, `-light-saturation`) gets `-c` appended by the import (`--blue-l` → `--color-swatch-blue-l-c`): avoid such tokens (`--blue-light` is fine).
- **Text-editor colours are always exact**: a colour with `editor` (or used in `editor_defaults`) is shade 500 of its family or its own swatch. `surface` still sets the darkest/lightest shades of primary and secondary (and the colour is a swatch too).
- **Colour fields follow the palette**: the value of a `color` field (`data-sm-color`, `default`, placements) may be a token of `colors[]` (`--red-deep` or `var(--red-deep)`): the import links the field to that family (shade 500) or swatch, so it changes with the palette. A `#RRGGBB` value stays a fixed colour. Prefer a token; a token that is not in `colors[]` is an error.
- The platform generates the other shades of each family; at the Checks and report step it reports shades that are not a colour of the package. So do not rely on generated shades in the design: every colour the design really uses is a token.
- **Coloured words in a text**: `<span data-sm-text-color="--red">woord</span>` inside a field value, with a token that has `editor`. At the Placement and content step the import turns it into the text-editor colour, so the client keeps it when editing. An `<em>` that the component CSS colours stays an `<em>`.
- `base.css`: the `:root` tokens go to the platform's tokens, the rest to its global classes (plain CSS, no `@import`); `base.js` goes to the global JS panel: one IIFE, no globals.

## Zip

Made by `make_zip.py`: `sm-package.json` in the zip root (no wrapping folder), whitelist `json html css js md txt jpg jpeg png gif webp svg mp4 mp3 pdf docx xlsx pptx` + `jsonl` only in `collections/`, no hidden files, symlinks or `..`, ≤ 100 MB (and not more than the free space of the project's media library), name `<client-slug>_sm2_<YYYY-MM-DD>_<HHMM>.zip`. Path segments only `A-Za-z0-9._-` (no spaces or accents in file names: the import skips them). `preview/` is unpacked but not imported. Same `client.slug` = replaces the earlier package.

## What the import does with it

The user uploads the zip as a file source in the project (AI Setup → Sources) and runs the import view step by step: **A languages** → **B pages and menu** (+ SEO, Open Graph, JSON-LD, redirects) → **C stylesheet** → **D media** (albums, logo, favicon) → **Collections** (only with `collections[]`: structure, items, relations between items; needs the Collections module) → **E components** (code components with wrapper, blocks, fields, CSS/JS, libraries, forms) → **F placement** (content per page, header/footer as page components in the layout, integrations) → **G check + AI translation**. Each step opens when the previous one is done. Steps that are not built yet on the platform show "Later".

## Not in the spec yet

Describe these in `report.md` instead of inventing keys: more than one old URL per page, more than one detail template or an own detail page per item (spec change 57 reserves `detail` for it), links and menu items to one collection item outside a list, sitewide libraries, form actions other than Mail (a newsletter or CRM link: the client adds them in the CMS). Forms themselves are in the spec since change 43 ([Forms](#forms)).
