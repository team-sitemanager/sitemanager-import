# Collections (spec changes 56, 57, 58, 60, 62 and 63)

A **collection** is a list of similar items the client manages in the CMS: services, projects, cars, team members, FAQ. Use one when the site has several pages or blocks with the same structure (the old site had a page per service with a heading, text and a photo) or when the client will add items over time. A one-off text page stays a page.

The project needs the **Collections module** (dynamic content) of the platform: the import never installs it and stops at the step Collections with a link to the modules of the project. Say so in `report.md` ("this package needs the Collections module: N collections, M items").

## Contents
- [Structure: sm-package.json → collections[]](#structure)
- [Items: collections/<slug>.jsonl](#items)
- [Values per field type](#values-per-field-type)
- [Pages, menu, links and redirects](#pages-menu-links-and-redirects)
- [Detail template](#detail-template-spec-change-57)
- [Own detail pages](#own-detail-pages-spec-change-62)
- [Articles: rich text with the block editor](#articles-rich-text-with-the-block-editor-spec-change-63)
- [Lists of a collection](#lists-of-a-collection-spec-change-57)
- [Checks](#checks)

## Structure

```json
"collections": [{
  "slug": "services",                  // a-z0-9-, also the file name collections/services.jsonl
  "name": "Diensten",                  // content: primary language or {"nl": "…", "fr": "…"}
  "page": "diensten",                  // the page in pages[] with "type": "collection", "collection": "services"
  "detail_pages": true,                // default true; false = list only (FAQ)
  "order": "manual",                   // "manual" (order per item) | "newest" (default)
  "fields": [
    {"key": "intro", "label": "Intro", "type": "longtext", "list": true, "required": true},
    {"key": "photo", "label": "Photo", "type": "image", "list": true},
    {"key": "body", "label": "Body text", "type": "richtext"},
    {"key": "kind", "label": "Type", "type": "options", "options": [{"value": "new", "label": "New build", "default": true}, {"value": "reno", "label": "Renovation"}]}
  ],
  "categories": [{"key": "mechanical", "label": "Onderhoud en techniek", "children": [{"key": "tyres-cat", "label": "Banden"}]}],
  "filters": [{"key": "featured", "label": "Uitgelicht", "default": false}],
  "relations": [{"key": "team", "label": "Team members", "collection": "team", "multiple": true}]
}]
```

- **Names (naming rule):** `slug` and every `key` are English (`a-z0-9_-`); `name`, `categories[].label` and `filters[].label` are content (client's language, string or object per language code); `fields[].label`, `relations[].label` and the `value`/`label` of options are **English** (the CMS user sees them as labels of the system, spec change 49).
- **Keys** are unique over fields, categories (the whole tree), filters and relations together. Reserved as field key: `key`, `title`, `slug`, `published`, `order`, `seo`, `old_url` – title, slug, SEO/OG and published are fixed parts of every item and have no `fields[]` entry.
- **Field types:** `text` (a short label), `longtext` (plain text over several lines, e.g. the intro of a card), `richtext` (running text with headings, links, lists), `image`, `number` (`decimals: true` for a decimal number), `link`, `options` (one of a list; at most one `default`), `date` (`time: true` for date + time), `icon`, `audio`, `video`, `file`, `album`. Only the fields the design needs; `list: true` on the fields that belong in the CMS list (title-like fields and a photo; none = the import takes the first), `required: true` where an empty value breaks the design.
- **Categories** = a tree (`children`, max 3 levels) for grouping. A list only shows items in a chosen category: in a collection with categories, give every item at least one (an item without a category is in no list – warning); a collection without categories gets one default category from the import with every item in it (spec change 60 c, nothing to do in the package); **filters** = yes/no features (`default`); **relations** = links to items of another collection of the package (`multiple` true/false).

## Items

`collections/<slug>.jsonl` – JSON Lines: **one item per line**, UTF-8 without BOM, `\n`, no empty lines, no array around them. The import reads it line by line, so tens of thousands of items are fine. Write it with a script, never by hand-wrapping lines:

```python
with open("collections/services.jsonl", "w", encoding="utf-8", newline="\n") as f:
    for it in items: f.write(json.dumps(it, ensure_ascii=False) + "\n")
```

| Key | Required | Value |
|---|---|---|
| `key` | yes | unique in the collection, `a-z0-9_-`, English/ASCII; the import remembers the item by it (a second run adds nothing twice) |
| `title` | yes | content (string or object per language code) |
| `slug` | with `detail_pages` | content, `a-z0-9-`, unique per language in the collection |
| `published` | no | true/false (default true), also per language code |
| `order` | no | 1, 2, 3 … only with `order: "manual"` (otherwise the order of the file) |
| `seo` | `title` + `description` with `detail_pages` | the keys of `pages[].meta`: `title`, `description`, `og_title`, `og_description`, `og_image` (`media:<id>`), `structured_data`, `keywords`, `noindex`, `nofollow`, `canonical` |
| `old_url` | no | the URL of the item on the old site (redirect) |
| `fields` | no | key → value (below); a missing field = empty |
| `categories` | no | list of category keys |
| `filters` | no | filter key → true/false |
| `relations` | no | relation key → list of item keys of the target collection (`multiple: false`: one key as a string) |

A language without text gets the text of the primary language (the AI translation at the end of the import translates collections too).

## Values per field type

| Type | Value |
|---|---|
| `text`, `longtext` | text |
| `richtext` | HTML with only `p`, `h2`–`h6`, `strong`, `em`, `a`, `ul`/`ol`/`li`, `br`; links to a page `page:<slug>`, a document `media:<id>` |
| `number` | a JSON number (decimals only with `decimals: true`) |
| `options` | the `value` of an option |
| `image`, `video`, `audio`, `file` | `media:<id>` of `media.json` with that `type` (the step Media imports them first; list them in `media.json` with `used_in` `collections/<slug>/<key>.<field>`) |
| `icon` | `media:<id>` (svg) |
| `album` | `album:<slug>` of `albums[]` |
| `link` | `page:<slug>` (+ `#anchor`), an external URL or `media:<id>` (document) |
| `date` | `YYYY-MM-DD`, with `time`: `YYYY-MM-DDTHH:MM` |

Text from the old site: take it word for word, only clean it up (split paragraphs, odd spacing), and say what you changed in `report.md`. Images: as everywhere, prefer the client's own photos over stock.

## Pages, menu, links and redirects

- The collection page is a page in `pages[]` with `"type": "collection"`, `"collection": "<slug>"` (`built` with its components, among them the list of the collection – or `placeholder`): the overview with the list, and the slug page of the detail pages (`/<page>/<item-slug>`). Exactly one per collection.
- Pages that become items are **removed** from `pages[]` and from the menu; their `meta` becomes the item's `seo`, their `old_url` the item's `old_url`.
- **Links to an item:** inside a list `item:link`; **in rich text** `item:<collection>/<item-key>` (spec change 63 d; in `component.html` write the path `/<collection page>/<item slug>`, `extract_fields.py` converts it; in a `.jsonl` value write `item:` yourself), also between items of the same collection. In a link field (outside a list) and in the menu a link to one item is not in the spec yet: it points to the collection page (`page:<collection page>`; `item:<collection>/<key>` there is an error); describe in `report.md` where they will be needed later.
- `old_url` of an item: the import redirects to the detail page (with a detail template), otherwise to the collection page.

## Detail template (spec change 57)

When every item's detail page has the same structure in the design (the usual case: SiteManager's rule is "templates as much as possible"), deliver **one detail template**: the platform then builds one hidden detail page, and every item shows its own content in it. Without a template every detail page would have to be filled and built on its own.

```json
"collections": [{"slug": "services", "detail_pages": true, "…": "…",
  "detail": {"templates": [{"key": "default", "label": "Service", "file": "pages/services-default.json"}]}}]
```

- **One template per collection for now** (the first is the default; more templates and `detail: {"template": "<key>"}` per item are reserved for later and an error now; an **own detail page** per item is `detail: {"file": …}`, spec change 62, below). `key` a-z0-9_-, `label` English (the name in the CMS). `detail` only with `detail_pages: true`.
- The file `pages/<collection>-<key>.json` is a page JSON that is **not** in `pages[]` or the menu, with `"template": "<collection>/<key>"` instead of `"page"` and **no `meta`** (the SEO of a detail page = the item's `seo`). Header and footer come from `layout` as on every page.
- `build_preview.py <package> <collection>-<key>` builds `preview/<collection>-<key>.html` with the first published item.

### Values from the item: `item:<key>`

A field of a component on the template shows a field of the item when its value is `"item:<key>"`: `title`, `link` (URL of the detail page), `seo_title`, `seo_description`, `date_from`/`date_to` (not filled by a package yet) or a key of `fields[]`. Mark it in the HTML with **`data-sm-source="item:<key>"`** next to `data-sm-field`; write the first item's content in the element as the example. `extract_fields.py` writes the `item:` value into `component.json` and every placement. Every other value is fixed content of the template, the same for every item (buttons, headings, a call block).

| field of the component | may take |
|---|---|
| `text` | `title`, `seo_title`, `seo_description`, `date_from`/`date_to`; item fields `text`, `longtext`, `number`, `options` (its label), `date` |
| `richtext` | the same + item fields `richtext` |
| `image` | `image` · `link`: `link`, item fields `link` and `file` · `video`/`audio`/`icon`/`album`: the same type |
| `option`, `color` | item fields `options` and `text` (spec change 60 b): the item's value goes straight into the class or attribute, so every value is `a-z`, `0-9`, `-` (error otherwise); a value missing from `data-sm-options` is a warning. HTML: `data-sm-source` on a `data-sm-field` with `data-sm-options`/`data-sm-color`, or `data-sm-option-source="item:<key>"` next to `data-sm-option` (e.g. a badge per card: `<span class="badge new" data-sm-option="badge" data-sm-options="none\|new\|promo" data-sm-option-source="item:badge">`) |
| `embed`, `form`, repeater, list | nothing (error) |

- Only on fields at the **top level** of the component (and in the row of a list) – not in a repeater row or a list of blocks (open question to the platform). So a template component writes the fields it takes from the item as plain fields, not as a content group (`.l-content-container` with `data-sm-item="heading"`).
- **A component with `item:` values belongs to the template**: not on a regular page, not in the layout, not on the templates of two collections. A component without such values (a call-to-action band, a component with only a list) may stand on regular pages and on the template.
- Put every field the template shows in the collection (and make the H1 field `required`): the detail page takes everything from the item.

## Own detail pages (spec change 62)

An item can have an **own detail page** instead of the template: a detail page with only that item, built like a regular page with its own components and content. A collection may mix: an item without an own page gets the default template. **Prefer the template** (SiteManager's rule: templates as much as possible; the content lives in fields of the item, e.g. `body` with `editor: "full"`). An own page only when an item really has its own structure (other sections, its own gallery, a case with another order).

```json
{"key": "bike-frames", "title": "…", "slug": "fietsframe-spuiten", "detail": {"file": "pages/news/bike-frames.json"}, "seo": {"title": "…", "description": "…"}, "fields": {"date": "2026-12-01", "intro": "…", "photo": "media:…"}}
```

- **The file** `pages/<collection>/<item-key>.json` (recommended path): `"item": "<collection>/<item-key>"` instead of `"page"`/`"template"`, only `components` (content; header and footer come from `layout`), **no `meta`** (SEO = the item's `seo`), not in `pages[]` or the menu; one file per item, and the item points to it.
- **Values:** `item:<key>` on top-level fields and in list rows, as on a template (e.g. a hero with title, date and photo from the item); every other value is the **content of that placement**. A layout of text, quote, text, image … becomes a **series of components** (`article-text`, `quote`, `article-text`, a gallery), so the design's style stays; the same components may stand on every own page of the collection (and twice on one page), each placement with its own content. `extract_fields.py` keeps the own values of a placement on an own page (the HTML of the component holds the example of one placement) and converts paths and image `src` in them.
- **A component with `item:` values belongs to one collection** (its template and own pages), never on a regular page or in `layout`. A component that shows a field of the item on the template (`article-body` with `item:body`) cannot hold its own text on an own page (the source belongs to the field of the component): use another component there (`article-text`).
- **Components of the detail pages:** a component that stands only on detail pages of one collection is linked to that collection by the import (the editor sees it there, not on regular pages). On an own page the editor may also use the regular components; `collections[].detail.own_components_only: true` limits an own page to the components of the detail pages – then the package itself puts no regular component on an own page either (`check_package.py`).
- **Redirects:** `old_url` → the detail URL (`/<collection page>/<item slug>`), as with a template.
- **Preview:** `build_preview.py <package> <collection>-<item-key>` → `preview/<collection>-<item-key>.html`; `item:link` of such an item points to it; the preview of the template uses the first item without an own page.

## Articles: rich text with the block editor (spec change 63)

Blog, news, cases: the article lives in **one rich text field with the full block editor** (`editor: "full"`), so the client's content creator builds an article as in a document writer (text and headings, lists, images, embeds, buttons, columns, dividers). The import turns the HTML into Editor.js blocks (projects v0.5 or version 1 with Editor.js).

- **With a template:** a field of the item, `{"key": "body", "label": "Body", "type": "richtext", "editor": "full"}`; the items carry the HTML in `fields.body`; the template shows it with a component with one rich text field `data-sm-source="item:body"` (e.g. `article-body`; `extract_fields.py` gives it `editor: "full"` from the example in the HTML – keep it the same as the field of the item).
- **On an own page:** components with `editor: "full"` (`article-text`) and between them own components (`quote`, a gallery).
- **Allowed HTML** (`fields-and-markers.md#rich-text-with-the-block-editor`): `p`, `h2`–`h6`, lists, inline formatting; image `<img src="media:<id>" alt="…">` (an image of `media.json`); a row of 2–4 images `<figure data-sm-images>`; an embed `<iframe>` of YouTube (`youtube.com/embed`), Vimeo or Google Maps; a row of 1–4 buttons `<div class="c-btn-group"><a class="c-btn" data-button-type="…" href="…">`; `<hr>`; columns `<div data-sm-columns="1-1"><div>…</div><div>…</div></div>` (no columns in columns). `blockquote`, `figcaption` and `table` have no block yet (a quote becomes paragraphs, a caption a paragraph, a table HTML the client cannot edit): avoid them in a field of an item. No own `div`s, classes or `style`.
- **Style** the article with its field (`.article h2`, `.article img`, `.article a:not(.c-btn)`), never the buttons (`.c-btn` comes from `buttons[]`).

## Lists of a collection (spec change 57)

A list shows items of a collection in a component (the cards on the collection page, "other services" on the template, a selection on the home page). The platform repeats **one row template** for the items; the HTML holds exactly that one row (no example rows: the preview fills the list from the `.jsonl`, and the content lives once, in the collection).

```html
<ul class="cards" data-sm-list="cards" data-sm-collection="services">
  <li data-sm-item><a data-sm-field="link" data-sm-source="item:link" href="/diensten/onderhoud">
    <img data-sm-field="photo" data-sm-source="item:photo" src="…" alt="…">
    <h3 data-sm-field="title" data-sm-source="item:title">Onderhoud en herstellingen</h3>
    <span data-sm-field="more_text">Meer info</span></a></li>
</ul>
```

- `data-sm-list="<name>"` (a field name, unique in the component) + `data-sm-collection="<slug>"` on the container, inside a block (not the root, not the block itself, not in a repeater, no list in a list); the row template has no block type and no repeater, form or embed inside. An image in the row stays in the row.
- `component.json` (written by `extract_fields.py`): `{"name": "cards", "type": "list", "collection": "services", "fields": [{"name": "link", "type": "link", "default": "item:link"}, …, {"name": "more_text", "type": "text", "default": "Meer info"}], "default": {"order": "manual"}}`. Every row field has a source or a fixed value.
- **Settings** = the value of the list field in the placement (and in `default`, used where there is no placement, e.g. in the layout): `categories` (keys; missing = all), `match` (`any`|`all`), `filters` (filter key → true/false), `order` (`manual` only for a collection with manual order, `title`, `date_from`, `field:<key>` of a text/number/date/options field) + `direction` (`asc`|`desc`), `limit` (0 = all), `navigation` (`none`|`pagination`|`load_more`|`scroll`, see below), `load_more_text`, `random` (true/false); or `items: ["<key>", …]` for a fixed selection (not together with categories/filters/order). A fixed selection is a setting of the **list field**, so it holds for every placement of the component: all placements have `items`, or none (mixed = error: make two components). On a detail page the platform leaves out the current item. **Order on a collection with `order: "newest"`:** a list always sorts by a setting and creation order does not exist there, so set `order` (`title`, `field:<date field>` + `direction: "desc"`, or `date_from`); without it the import takes title A–Z (warning; spec change 60 a). `date_from`/`date_to` are the publication period of an item (the package does not fill them). `extract_fields.py` keeps the settings of every placement; write them in `pages/<slug>.json`.
- The same field (e.g. a card text) used on the collection page and the home page comes from the item in both lists: one text, no duplicates.
- Links to one item outside a list are not in the spec yet: they point to the collection page.

### Load more, scroll and filters on the website (spec change 58)

A visitor can load more items and filter the list. The package only **marks** the controls; the import writes the platform markup, the library (SM Filter), the JS and the CSS, and turns on Open data of the collection.

```html
<div class="l-container" data-sm-block="list">
  <div class="svc-filter" data-sm-filterbar="cards">
    <div class="svc-filter__group" data-sm-filter-group="type" data-sm-filter-type="buttons">
      <button type="button" class="svc-filter__chip" data-sm-filter-all data-sm-field="filter_all">Alle diensten</button>
      <button type="button" class="svc-filter__chip">Onderhoud en techniek</button>   <!-- example for the design only -->
    </div>
  </div>
  <ul class="cards" data-sm-list="cards" data-sm-collection="services"><li data-sm-item>…</li></ul>
  <div class="svc-more"><button type="button" class="c-btn" data-button-type="secondary" data-sm-load-more="cards" data-sm-field="more_label">Meer diensten</button></div>
</div>
```

- **Load more:** `data-sm-load-more="<list>"` on a `<button>` in the **same block** as the list, **outside** the row (below the grid, never a cell of it), with one text field (`data-sm-field` on the button itself). Placement: `"navigation": "load_more"` + `"limit"` = the number per click. Without a button: `"load_more_text"` (string or object per language) for the platform's default button; without both, the import falls back to pagination. `"navigation": "scroll"` loads while scrolling, without a button. The button disappears when nothing is left (`.s-hidden`, CSS of the import). A platform button (`.c-btn` + `data-button-type`) is fine and needs no `span.c-btn__label`.
- **Filter bar:** `data-sm-filterbar="<list>"` in the same block (optional `data-sm-logic="and|or"` between groups, default `and`). Per group `data-sm-filter-group="<category-key>"` + `data-sm-filter-type`: `buttons` (one choice), `buttons_multi` (several) or `select` (a dropdown); optional `data-sm-logic` inside the group (default `or`). In the group exactly **one template** with `data-sm-filter-all` and a text field: the button "All" (`buttons`, `buttons_multi`) or the `<option>` "All" inside a `<select>` (`select`). The platform makes one button/option per subcategory with the category's label; other buttons or options in the HTML are examples for the design (no `data-sm-field`) and are left out. Style the buttons with their own class (not a `btn`/`button` name) and the active one with `.s-active`.
- **Categories:** a filter group is a **main category with subcategories**. Flat categories that must be filtered get a main category above them (e.g. `type` → `mechanical`, `body-and-paint`); items keep naming only their subcategory, the import adds the main category.
- **New items:** after "load more" or a filter, new elements enter the list. JS that works on the items (reveal, counters, sliders) follows them with the event `sm-list:change` (bubbles, on the list) or a MutationObserver like `assets/base.js`.
- **Detail pages:** loading more there does not leave out the current item: use a fixed `limit` without navigation on a template.
- **Preview:** `build_preview.py` renders the first `limit` items, makes the filter buttons from the template like the import, and simulates load more, scroll and filters (with `.s-active`, `.s-hidden` and `sm-list:change`).

## Checks

`check_package.py` checks the structure and every line of every `.jsonl` file (valid JSON, unique key and slug, title, SEO with detail pages, fields/categories/filters/relations exist, values per type, `media:`/`album:`/`page:` exist, related item keys exist in the file of the target collection) and reports errors as `collections/<slug>.jsonl:<line>`. For spec change 57 also: `detail.templates` (one, the file with `"template"`, not in `pages[]`), every `item:` value (key exists, type fits, only on a template or in a list row, not in a repeater row), a component with `item:` values not on a regular page or in the layout, every list (one row template, an existing collection, settings with existing category/filter/item/field keys) and every link value (`page:`, `media:`, `item:link`, a full URL, `mailto:`, `tel:`, `#anchor` of a `data-sm-anchor`; a placeholder such as `#facebook` is an error). For spec change 58: a load-more button or filter bar outside the block of its list or inside the row, without a text field, a group outside a filter bar, without exactly one `data-sm-filter-all`, with an unknown type or a key that is not a category with children, `data-sm-logic` other than `and`/`or`, a fixed selection on some placements only (errors); `load_more` without a button and without `load_more_text`, a button whose placement has no `load_more`, `load_more`/`scroll` on a template, component JS that does not follow new items (warnings). For spec change 62: `detail.file` (exists, `"item"` matches, not in `pages[]`, not a template, one item per file, no `detail.template`, not with `detail_pages: false`), a file with `"item"` that no item points to, `own_components_only` (errors), `meta` on an own page or another path (warnings). For spec change 63: every rich text value against the preset of its field (component and collection; errors and warnings as in `fields-and-markers.md`), `item:<collection>/<key>` links in rich text (the item exists, the collection has detail pages), `item:<collection>/<key>` in a link field (error). `make_zip.py` allows `.jsonl` only in `collections/`. `expected_result.py` lists the collections and items for the import test.
