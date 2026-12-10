# Fields, blocks and markers in component.html

The import turns `component.html` into a SiteManager code component: the **root** becomes the wrapper, each **block** becomes a static or repeater block, each **field** becomes an editable CMS field with the HTML value as its content. The markers below are the only way to say what is editable, so mark everything the client should be able to change, and nothing that is pure decoration.

## Root and blocks

```html
<section data-sm-comp="services" class="reveal">        <!-- root = wrapper: no fields, no id -->
  <div class="l-container services__head" data-sm-block="head">
    <div class="eyebrow" data-sm-field="eyebrow">Onze diensten</div>
    <h2 data-sm-field="heading">Alles voor uw wagen, onder één dak</h2>
  </div>
  <ul class="cards" data-sm-block="cards" data-sm-repeater="cards">
    <li class="card" data-sm-item>
      <img data-sm-field="image" src="https://…/onderhoud.jpg" alt="…" width="1600" height="1067" loading="lazy">
      <h3 data-sm-field="title">Onderhoud</h3>
      <a class="link-arrow" data-sm-field="link" href="/onderhoud-en-herstellingen"><span data-sm-field="link_text">Meer over onderhoud</span></a>
    </li>
    <li class="card" data-sm-item>…same structure…</li>
  </ul>
</section>
```

- Exactly **one root** element: `section` (content), `header` or `footer`, with `data-sm-comp="<id>"` (= folder name). Allowed on the root: classes, `aria-*`, `data-sm-effect`, `data-fx-*`, `data-sm-anchor`, `data-sm-hero` (the hero), `data-sm-layer="top"` (a header). **No `id` on the root**: the platform gives the root its own id (`scomp<item-id>`); an anchor is `data-sm-anchor`. No fields on the root.
- Every piece of content sits in a **block**: `data-sm-block="<name>"` (unique within the component). In the CMS each block is selectable on its own and gets its own edit buttons.
- **Blocks may lie deeper than the root** (spec change 50), so the layout classes keep working: `section > .l-container > .l-grid-wrapper > .l-grid > .l-grid-area[data-sm-block]`. Rules: all blocks of a component have **the same parent** (the root or one element under it); the elements between the root and the blocks become the **wrapper** of the component and hold **only** the next wrapper element or the blocks (no fields, no text, no other elements; whitespace and comments are fine). A block is a normal element, never a void element (`img`, `hr` …): wrap an image in a `div` or `figure`.
- **An image or a video is its own block, wherever it is** (spec change 50): a photo next to text, a background photo, a poster. Only then can the client select it in the CMS and replace it inline; in a block with other fields only the whole block is selectable. Name it `image` (or `media`, `background`), the text next to it `content`; with several, `<part>_image`. A decorative element of the image (an overlay, a coloured band, an effect canvas) goes **in the image block** or in the CSS (`::before`/`::after`), not next to the blocks. Inside a repeater row (cards, tiles, a block type `image` in a list of blocks) the image stays in its row: the row is what the client selects.

```html
<section data-sm-comp="visit">
  <div class="l-container"><div class="l-grid-wrapper"><div class="l-grid">       <!-- wrapper: only the blocks -->
    <div class="l-grid-area" data-sm-block="content">
      <div class="l-content-container" data-sm-repeater="content">…</div>
    </div>
    <div class="l-grid-area" data-sm-block="image">
      <div class="visit__media"><img data-sm-field="image" src="…" alt="…" width="2000" height="1335" loading="lazy"></div>
    </div>
  </div></div></div>
</section>
```
- Name the blocks for the CMS in `component.json → block_labels`, in English: `{"content": "Content", "image": "Image"}`.
- A block may itself be the repeater container (as above) or contain one.
- One level holds either only static blocks or only repeater items.

## Field types

| `type` (written by extract_fields.py) | Marker | Rules |
|---|---|---|
| `text` | `data-sm-field` on an element without block children | **short labels only**: headings, eyebrows, button and link texts, a price, a phone number, an e-mail address, an address line, labels in lists ([Running text is rich text](#running-text-is-rich-text)); inline `<em> <strong> <br> <small> <span> <a>` allowed; in `h1–h6`, `div`, `span`, `li`, `td`… **Not on a `<p>`** (no inline editing in the platform) |
| `richtext` | `data-sm-field` on a **`<div>`** containing blocks (`p`, `ul`, `ol`, `h2`–`h6`, `blockquote`, `figure`, `img`, `iframe`, `hr`, a `c-btn-group`, `data-sm-columns`), or a div with `data-sm-type="richtext"` | **every piece of running text**, also a single paragraph: `<div class="… field-text" data-sm-field="text"><p>…</p></div>`; only on a `div`, never on `p`, `h*`, `span`, `a`, inside an `<a>` or in an attribute; optional `editor` in `component.json` ([Running text is rich text](#running-text-is-rich-text)). A div with only inline content is a `text` field |
| `image` | `data-sm-field` on `<img>` | `src` must be a `url` or `file` of a media item; value becomes `media:<id>`; album from `component.json → albums` |
| `link` | `data-sm-field` on `<a>` (the `href`) | the visible text is a separate `text` field inside it (`<name>_text`); internal path, external URL, `tel:`, `mailto:`. In the HTML an internal link is a path (the preview works); `extract_fields.py` writes it as **`page:<slug>`** (or `page:<slug>#<anchor>`) in `default` and the placements. A document: `media:<id>` (type `file`; spec change 55 c): put the pdf/docx/xlsx/pptx in `files/` with a `media.json` item and write the package path as `href` (`../../files/<name>.pdf`, so the preview works); `extract_fields.py` writes `media:<id>`. Never a link to a document on the old site (it goes away; `check_package.py` warns). **A link to a page is always a field**: the import does not rewrite paths in fixed HTML (logo link in the footer: `logo_link`) |
| `option` | `data-sm-field` + `data-sm-options="a\|b\|c"` on the element whose **class** switches; or `data-sm-option="<name>"` + `data-sm-options` (+ `data-sm-option-attr="data-…"` for an attribute) on any element, also next to its `data-sm-field` ([Content as a list of blocks](#content-as-a-list-of-blocks)); a heading level: `data-sm-tag="h1\|…\|h6"` → `<field>_level` | value = the option present in the class list, the value of the attribute, or the tag On a detail template or in a list row the value may come from the item: `data-sm-option-source="item:<key>"` next to `data-sm-option` (an `options`/`text` field of the collection, values `a-z0-9-`; spec change 60 b) |
| `color` | `data-sm-field` + `data-sm-color="<value>"` on the element that sets a CSS variable in `style` (`data-sm-color="--red-deep" style="--band: var(--red-deep)"`) | **preferably a token of `stylesheet.json → colors[]`** (`--red-deep` or `var(--red-deep)`): the import links the field to that colour scale (shade 500) or swatch of the Color Palette, so it follows the palette; a `#RRGGBB` value stays a fixed colour. A token that is not in `colors[]` is an error |
| `video` / `audio` | `data-sm-field` on `<video>` / `<audio>` (`src` or `<source>`) | media item required; video poster = a separate `image` field |
| `icon` | `data-sm-field` on an inline `<svg>` | the SVG is the value: a one-colour svg becomes an icon of the **icon library**, any other svg the **Code** source of the field, unchanged ([Icons](#icons)) |
| `album` | `data-sm-field` + `data-sm-album="<album-slug>"` on the container of a gallery/slider/document list the client fills | an **album list**: the container is a block element, its **first child** is the item template; with an `<img>` an image album, without one a document album; value = the album slug; the import shows **every** item of the album in the order of `media.json` ([Album lists](#album-lists)) |
| `list` | `data-sm-list="<name>" data-sm-collection="<slug>"` on the container of items of a collection | exactly one row template `data-sm-item`; its fields take `data-sm-source="item:<key>"` or a fixed value; settings per placement (spec change 57, `references/collections.md`). Load more and filters on the website: `data-sm-load-more="<list>"` on a button and `data-sm-filterbar="<list>"` with groups `data-sm-filter-group` / `data-sm-filter-type` / one `data-sm-filter-all`, in the block of the list (spec change 58) |
| `embed` | `<div data-sm-field="<name>" data-sm-integration="<integration name>"></div>` (empty) | the code comes from `integrations[].code`; never style the widget |
| `repeater` | `data-sm-repeater="<name>"` on the container, `data-sm-item` on each item (`data-sm-item="<block type>"` for a content group: [Content as a list of blocks](#content-as-a-list-of-blocks)) | sub-fields per item; optional `data-sm-max="n"`. **Every row gets the markup of the FIRST item**: all items have the same markup (only field values differ), the first item contains every field (an optional field = empty element, hidden with `:empty`), no inline `style` per item (an index via `:nth-child()` in CSS or JS). **The container is a block element** (`div`, `ul`, `ol`, `tbody`, `section`), never inside `p`, `h1–h6`, `span`, `a` … (a repeater gives blocks). A title over several lines = one `text` field with `<br>` |
| `form` | `<form data-sm-form="<name>">` in a block (see [Forms](#forms)) | one per component, never on the root, in a repeater or in an inline element; written as one field with the fields of the form and its settings; the import replaces the field markup with the platform form |

Field names: `a-z0-9_`, unique per component (in a repeater: per level), English (`image`, `heading`, `text`, `button_link`, `button_text`, `hours`, `day`, `time`). The **same field may appear more than once** with the same value (e.g. `cta_link` in the nav and in a sticky bar): it is one field.

### Icons

Spec change 53 (Q60; replaces 51 b). An icon the client may change is an `icon` field: `data-sm-field` on the inline `<svg>` of the design. **Keep the svg as designed – do not simplify it.** The import picks the source of the field itself:

1. **Icon library** – a one-colour svg without anything the CSS relies on: shapes with `fill`/`stroke="currentColor"` or `none` (stroke width, line caps and `transform` as attributes), no classes, `style`, `var()` or animation elements inside. The component colours it with `color` on a wrapper.
2. **Code** – any other svg: classes on its parts, `style`, `var()`, parts that animate, fixed colours. The svg is published unchanged as the Code source of the field (the client can still switch to an icon or an image in the CMS), so the component CSS keeps reaching its parts (`.fan-card__icon .drop`).

The image library (an svg as `<img>`) is a choice of the client in the CMS, not of the package.

Rules for every icon svg:
- `viewBox` (camelCase; `extract_fields.py` writes svg values with camelCase attributes);
- the classes of the parts are styled in `component.css`, scoped on `[data-sm-comp="<id>"]`, never in `base.css`; keyframes prefixed with the component id;
- **no** `id` (not made unique per placement or row), `<script>`, `on…=` attributes, `javascript:`, `<foreignObject>`, `<iframe>`/`<object>`/`<embed>` or an external `href`/`src` – `check_package.py` errors (the platform would otherwise put the svg in the icon library, one colour).

```html
<span class="card__icon"><svg data-sm-field="icon" class="i-water" viewBox="0 0 64 64" aria-hidden="true"><circle class="disc" cx="32" cy="32" r="32"/><path class="glyph drop" d="M32 14c5 7 10 12.5 10 18.5a10 10 0 0 1-20 0C22 26.5 27 21 32 14z"/></svg></span>
```
```css
[data-sm-comp="services"] .card__icon svg{display:block;inline-size:3.5rem;block-size:3.5rem}
[data-sm-comp="services"] .card__icon .disc{fill:var(--code)}
[data-sm-comp="services"] .card__icon .glyph{fill:var(--paper)}
[data-sm-comp="services"] .card:hover .i-water .drop{animation:services-drop 1.3s ease infinite}
```

**The CMS shows an icon field as a list with limit 1** with the block types Icon (icon library) / Image (svg) / Code (svg): the import builds that list itself (spec change 55 a). Keep `data-sm-field="icon"` on the svg; never write such a list by hand for an icon.

An icon font is allowed when the design has one, but through global classes in `base.css` (`<i class="…">`), never as a field type.

**Coloured words** in a `text` or `richtext` value: `<span data-sm-text-color="--red">vandaag</span>` with a token from `stylesheet.json → colors[]` that has `editor`. The import turns it into a text-editor colour the client can change. Do not use a one-off class or inline `style` for this.

```html
<h2 data-sm-field="heading">Uw wagen, <span data-sm-text-color="--red">vandaag</span> nog klaar</h2>
```

**Buttons** = link + text, in a content group as a block `buttons` with one item `button` per button ([Content as a list of blocks](#content-as-a-list-of-blocks)). A fixed button outside a content group (the call to action of the navigation):

```html
<ul class="c-btn-group"><li class="c-btn-item" data-theme="inherit"><a class="c-btn" data-button-type="primary" data-sm-field="cta_link" href="/contact"><span class="c-btn__label" data-sm-field="cta_text">Maak een afspraak</span></a></li></ul>
```

The platform button `.c-btn` (`data-button-type` primary/secondary/text, optional `data-icon-position` leading/trailing with `div.c-btn__icon`); name the fields `<name>_link` + `<name>_text` and put `_text` on the `span.c-btn__label` (`extract_fields.py` warns otherwise). Never an own button class, never styling on `.c-btn` in a component: the look is `stylesheet.json → buttons[]` (`references/platform-classes/`).


**Opening hours** as a repeater in a table:

```html
<table><tbody data-sm-repeater="hours">
  <tr data-sm-item><th scope="row" data-sm-field="day">Maandag</th><td data-sm-field="time">11:30 – 17:00</td></tr>
</tbody></table>
```

A field inside a repeater item belongs to the item (`hours.day`), not to the component.

### Choice between media types

Spec change 55 a. When the client may choose between media types for one place (an image **or** a video in the hero, a photo **or** an embedded map), write a repeater with **`data-sm-max="1"`** and one block type per option; the first item is the default, the others are templates (`extract_fields.py` keeps only the first row as the value, the preview hides the other items). Never two media fields side by side: both render, also when one is empty (`check_package.py` warns for an `image` and a `video` field in one block, a poster or fallback of the video aside). The repeater is the image block of the component (spec change 50).

```html
<div class="hero__media" data-sm-block="media" data-sm-repeater="media" data-sm-max="1">
  <div class="hero__item" data-sm-item="image"><img data-sm-field="image" src="../../media/home/hero.webp" alt="…" width="1920" height="1280"></div>
  <div class="hero__item" data-sm-item="video"><video data-sm-field="video" src="../../video/hero.mp4" muted loop playsinline></video></div>
</div>
```

Icons are the exception: an `icon` field stays one field, the import makes the list (see [Icons](#icons)).

### Album lists

Spec change 64 (Q73; the import is built and tested by the platform). A gallery, slider or document list whose items the client manages in the media library is **one** `album` field: `data-sm-field="<name>" data-sm-album="<album-slug>"` on the container. The import makes it an album list of the platform: every item of the album, in the order of `media.json`, each built from the item template. A new photo in the album appears on the site without touching the component.

```html
<div class="gallery__photos" data-sm-field="photos" data-sm-album="fotoboek">
  <a class="gallery__thumb" href="../../media/fotoboek/hal-met-ramen.jpg"><img src="../../media/fotoboek/hal-met-ramen.jpg" alt="…" width="900" height="1200" loading="lazy"></a>
  <a class="gallery__thumb" href="…"><img src="…" alt="…" width="900" height="1200" loading="lazy"></a>   <!-- examples for the preview -->
</div>
```

- **Value** (`component.json → default`, `pages/<slug>.json`): the album slug of `sm-package.json → albums` (`"photos": "fotoboek"`, written by `extract_fields.py` from `data-sm-album`); the import also accepts `album:<slug>`, as in a collection.
- **Container** = a block element (`div`, `ul`, `ol`, `section` …), never `p`, `span`, `a` or a heading; at the top level of the component (not in a repeater or list).
- **Item template** = the **first child element**; the other children are examples for the preview only (the import drops them). Give them the images of the album in the order of `media.json` (`check_package.py` warns otherwise); the preview builds the list from the album as the import does.
- **Image album** – the template has an `<img>`: its `src`, `alt`, `width`/`height` become the variables of the item, and so does every other attribute in the template that points to the same image (a lightbox link `href`, a `data-full`). No fixed text in the template: a `figcaption` or label appears with every image (warning); an image album has no text per item, the alt comes from the media item.
- **Document album** – the template has no `<img>`: its `<a href>` becomes the link to the file; a link with only text gets the file name. The documents are `media.json` items `type: "file"` (`files/<name>.pdf`) with that album.
- `extract_fields.py` writes `"media_type": "image"` or `"file"` on the field (from the template); it must match the template.
- **No markers inside the album** (`data-sm-field`, `data-sm-repeater`, `data-sm-item`, `data-sm-block`, `data-sm-option`): the import does not read them (error). **No ids** in the template (the import removes them, every item would repeat the id; warning).
- **Lightbox**: the JS reads the items from the album container (`querySelectorAll` on the item class) and never counts on a fixed number. An `<img>` outside the album that shows the large photo (the hidden image of a lightbox) is **not a field**: the import leaves it as it is, so it has **no `src`** (the JS sets it on opening). A `src` to the old site would stay in the published HTML and break when the old site goes away (`check_package.py` warns for every image of the old domain or of a media item's `url` outside a field, also in `component.css`/`base.css`).

## Running text is rich text

Spec change 48. In the CMS a `text` field is one line without formatting; the client cannot make a word bold or add a link afterwards. So:

- **Every piece of running text is a `richtext` field**, also when it is one paragraph or one short sentence: the block type `text` (also a short line such as the legal line of the footer), intros, descriptions in cards and features, the text of a review or a quote, the introduction of a section, a note under a form that is a sentence. Markup: the field on a `div` with a class, the text in `<p>`:

  ```html
  <div class="intro field-text" data-sm-field="text"><p>Onderhoud en herstellingen voor <strong>alle merken</strong>. <a href="/contact">Maak een afspraak</a>.</p></div>
  ```

  The value in `default` and in `pages/<slug>.json` is that HTML (`<p>`, `<strong>`, `<em>`, `<a>`; `<ul>`/`<ol>` only with the editor `basic` or higher; images, buttons … only with `full`).
- **Short labels stay `text`**: headings and titles (with `<em>`/`<br>`), eyebrows, button and link texts, a price, a phone number, an e-mail address, an address line, labels in lists (`list_item`, a day and a time, a name in a list).
- **Text inside an `<a>`** (a card or tile that is one link) stays `text`: rich text can hold links, and a link inside a link is invalid. Make the card a non-link with a button if its description must be rich text.
- **`editor`** (optional, per `richtext` field in `component.json`): which text editor the client gets.

  | `editor` | Client can | Use for |
  |---|---|---|
  | `inline` | paragraphs with bold, italic, underline and links | running text (the default `extract_fields.py` writes) |
  | `basic` | `inline` + lists and alignment | text that has or may get a list (`extract_fields.py` writes it when the value has a list) |
  | `heading` | one title as a heading block | rarely |
  | `default` | the project's Text Editor Settings (what `full` meant before spec change 63) | rarely: when the project's own settings should decide |
  | `full` | everything the editor can: images, a row of images, embeds, buttons, columns, dividers | an article (blog, news, cases) or a text in which the client must put images or buttons |

  The import passes it on as Cody does (only with Editor.js; ignored with CKEditor). `extract_fields.py` keeps a value set by hand, but writes `full` when a value holds images, embeds, buttons, columns or a divider (spec change 63). A `richtext` field of a collection may have the same `editor` (`collections[].fields[]`).
- **Links in rich text**: in `component.html` an internal link is a path (the preview works); `extract_fields.py` writes it as `page:<slug>` in the value, which becomes an internal link of the text editor. External URLs, `mailto:` and `tel:` stay as they are. **No anchor on another page** (`page:<slug>#anchor`, in rich text or in a link field): the import drops the anchor for now (the link goes to the top of the page); an anchor on the same page (`#anchor`) is fine.
- **Rich text with the block editor** (spec change 63, `editor: "full"`): the value may hold these blocks; the import turns each into an Editor.js block.

  | in the value | becomes |
  |---|---|
  | `p`, `h2`–`h6`, `ul`/`ol`/`li` (nested), `strong`, `em`, `u`, `s`, `sub`, `sup`, `a`, `br`, `span data-sm-text-color` | text, heading, list |
  | `<img src="media:<id>" alt="…">` or `<figure><img …></figure>` (in `component.html` the real `src`; `extract_fields.py` writes `media:<id>`) | image from the media library |
  | `<figure data-sm-images><img …><img …></figure>` (2–4) | row of images |
  | `<iframe src="https://www.youtube.com/embed/…">`, `player.vimeo.com/video/…`, `google.com/maps/embed…` | embed (another iframe = error) |
  | `<div class="c-btn-group"><a class="c-btn" data-button-type="primary" href="…">Text</a> …</div>` (1–4, types from `buttons[]`) | row of buttons |
  | `<hr>` | divider |
  | `<div data-sm-columns="1-2"><div>…</div><div>…</div></div>` – `1-1`, `1-2`, `2-1`, `1-3`, `3-1`, `1-1-1`, `1-2-1`, `2-1-1`, `1-1-2`, `1-1-1-1`; as many children as columns; all blocks above inside a column, no columns in columns | columns |
  | `<div data-sm-embed="custom">…</div>` | own embed code (only when really needed) |
  | `blockquote`, `figcaption`, `table` | no block yet (warning): paragraphs / a paragraph below the image / HTML the client cannot edit |
  | own `div`s, classes, `style`, `id`, other elements | error |

  Links: `page:<slug>`, `item:<collection>/<item-key>` (the detail page of an item; in `component.html` the path `/<collection page>/<item slug>`), `media:<id>` (document), external, `mailto:`, `tel:`, `#anchor`. A class on a link is lost at the first edit (warning): style links via the field. With `inline`, `basic`, `heading` and `default` none of the blocks above except text, headings (`heading`, `default`) and lists (`basic`, `default`) – `check_package.py` errors. Style the blocks via the field (`.article img`, `.article hr`) and never restyle `.c-btn` (use `a:not(.c-btn)` for links).
- **CSS**: style the field (`.field-text`, `.intro`), not the `p` inside it – a selector such as `:is(p,.field-text)` would then match both and double a margin. Spacing between paragraphs comes from `base.css`: `.field-text > * + * { margin-top: .75em }` (and `p { margin: 0 }`).

## Content as a list of blocks

A **content group** – the stack of loose elements in one column (eyebrow, heading, text, buttons, a short list, a note …), usually the `.l-content-container` – is a **repeater with block types**: each element is a row of its own block type. In the CMS the client can then select, change, add, remove and reorder every element, and Cody can add a block that the design did not have yet. Never write a content group as fixed fields (`title`, `intro`, `button1_link`, `button2_link` …).

```html
<div class="l-content-container" data-sm-repeater="content">
  <div class="l-content-item" data-sm-item="eyebrow"><div class="eyebrow field-text" data-sm-field="eyebrow">Onze diensten</div></div>
  <div class="l-content-item" data-sm-item="heading"><h2 data-sm-field="heading" data-sm-tag="h1|h2|h3|h4|h5|h6">Alles voor uw wagen</h2></div>
  <div class="l-content-item" data-sm-item="text"><div class="field-text" data-sm-field="text"><p>Van onderhoud tot carrosserie.</p></div></div>
  <div class="l-content-item" data-sm-item="divider"><hr class="divider"></div>
  <div class="l-content-item" data-sm-item="buttons">
    <ul class="c-btn-group" data-sm-repeater="buttons">
      <li class="c-btn-item" data-theme="inherit" data-sm-item="button"><a class="c-btn" data-button-type="primary" data-sm-option="button_type" data-sm-options="primary|secondary|text" data-sm-option-attr="data-button-type" data-sm-field="button_link" href="/contact"><span class="c-btn__label" data-sm-field="button_text">Maak een afspraak</span></a></li>
      <li class="c-btn-item" data-theme="inherit" data-sm-item="button"><a class="c-btn" data-button-type="secondary" data-sm-option="button_type" data-sm-options="primary|secondary|text" data-sm-option-attr="data-button-type" data-sm-field="button_link" href="tel:+3293290301"><span class="c-btn__label" data-sm-field="button_text">Bel ons</span></a></li>
    </ul>
  </div>
</div>
```

- **Block type** = the value of `data-sm-item` (`a-z`, `0-9`, `_`). Items of the same type share their markup: **the first item of each type is the template of that type** (only field values differ, the first item has every field). With block types every item of the repeater has a type; `data-sm-item` without a value stays one kind of item (older packages).
- **One element per item**: the item is the wrapper (`.l-content-item` in a `.l-content-container`, `li`, or an own class), the element sits inside it. A row is one CMS unit with at most one inline-editable field. The item is always an **ordinary element, never a void element** (`hr`, `img`, `input` …): the platform puts `[:cmsquickedit:]` as the first child of every row – also of a block without fields such as a `divider` (`<div class="l-content-item" data-sm-item="divider"><hr class="divider"></div>`) – so the client can select, move and remove it.
- **Buttons** = a block `buttons` that holds a repeater `buttons` with one item `button` per button – also for a single button, so the client can add a second one. The look is an option of the button, not a block type: `data-sm-option="button_type"` with the button types of `stylesheet.json → buttons[]` (the platform types and own types such as `light`, spec change 59) on the `a.c-btn`; every option value has an item in `buttons[]`. All buttons of one repeater have the same markup (also the icon: `data-icon-position` + `.c-btn__icon` on every button or on none).
- **Heading level** = `data-sm-tag` on the heading with its field: `data-sm-tag="h1|h2|h3|h4|h5|h6"` (all six; h2–h6 when the design clearly allows no h1, e.g. in a footer or a section below the hero). The current tag is the value; `extract_fields.py` writes the option field `<field>_level` (`heading_level`). The look of a level comes from the global stylesheet; component CSS that styles `h1` keeps working while the client keeps that level. One `h1` per page stays the rule for the content (`check_package.py` counts the levels per page).
- **Options on any element** (spec change 45): `data-sm-option="<name>"` + `data-sm-options="a|b|c"` switches the **class** of that element (the option present in the class list is the value), with `data-sm-option-attr="data-…"` (or `aria-…`) it switches that **attribute** (its value is the value). It may sit on an element that also has a `data-sm-field` (the button link). The older `data-sm-field` + `data-sm-options` (class) stays valid.
- **Lists in a block**: a block whose content is a list holds its own repeater (`list` → items `list_item`, `links` → items `link`, `features` → items `feature`). Max. 3 nested levels (component → content → list).
- **When**: every content group with text and/or buttons – in content components (hero, intro, text + image, CTA, contact column …) **and in header and footer** (top bar with contact links, footer columns, legal line). **Not** for a fixed structure where the order is the design: repeaters of equal items (cards, reviews, opening hours, steps), the fields inside a card, a form, the logo, the menu, the language switch and the call to action of the navigation (fixed blocks of the header), images and backgrounds next to the text (their own block), and elements that component JS or an effect relies on (a word-by-word statement, a scroll scene).
- **CSS and JS** work for any number and order of rows: style the item by its class and the element inside it; no `:nth-child()` that assumes a fixed order, no `+`/`~` between rows, no JS that expects a certain row. No `id` on a heading in a row that the root references (`aria-labelledby`): ids in a row are made unique per row.

### Naming rule for block types and their fields

The same kind of element has the **same name in every component** (Cody and the client recognise it): English, short, singular, named after **what the element is**, not after its text or place. Use these names; a new name only for a new kind of element, in the same style:

| Block type | Element | Fields |
|---|---|---|
| `eyebrow` | short label above a heading | `eyebrow` |
| `heading` | title (h1–h6) | `heading`, `heading_level` (from `data-sm-tag`) |
| `subheading` | subtitle | `subheading` (+ `subheading_level`) |
| `text` | paragraph(s) | `text` (always rich text: `<p>` inside) |
| `buttons` → `button` | button group → one button | `buttons` (repeater); `button_link`, `button_text`, `button_type` |
| `list` → `list_item` | bullet list | `list` (repeater); `list_item` |
| `features` → `feature` | list of title + text | `features` (repeater); `feature_title`, `feature_text` |
| `links` → `link` | list of plain links | `links` (repeater); `link`, `link_text` |
| `divider` | line | – (a block without fields) |
| `image` / `icon` / `logo` | image, icon, logo in the flow | `image` / `icon` / `logo` (+ `logo_link`) |
| `contact` | address, phone, e-mail as one card | `address`, `phone_link`, `phone_text`, `email_link`, `email_text` |
| `phone` / `email` / `address` | one contact link | `<type>_link`, `<type>_text` (`address` alone: `address`) |
| `social` | social links | `social_link`, `social_text`, or a repeater `social` with an item per network |
| `rating`, `price`, `quote`, `badge` | score, price, quote, badge | `<type>` + `<type>_<part>` (`price_unit`, `quote_author`, `rating_label`) |

- **Fields**: the main field has the name of the block type; other fields `<type>_<part>`; a link + its visible text `<type>_link` + `<type>_text` (for the type `link`: `link` + `link_text`). Field names are unique within one repeater level.
- **Repeater**: `content` for the only content group of a component, otherwise `<part>_content` (`head_content`, `brand_content`, `legal_content`).
- **Variant of the same element** (a large intro next to normal text): an option (`data-sm-option="text_size" data-sm-options="is-lead|is-body"`) rather than a new type; a new type only for another kind of element.
- `check_package.py` warns for a common synonym (`title`, `intro`, `cta`, `kicker`, `separator` …).

`component.json` (written by `extract_fields.py`; labels per block and field are kept on a new run):

```json
{ "name": "content", "type": "repeater", "label": "Content",
  "blocks": [
    { "name": "heading", "label": "Heading", "fields": [ { "name": "heading", "type": "text" },
        { "name": "heading_level", "type": "option", "options": ["h1", "h2", "h3", "h4", "h5", "h6"], "target": "tag", "default": "h2" } ] },
    { "name": "text", "label": "Text", "fields": [ { "name": "text", "type": "richtext", "editor": "inline" } ] },
    { "name": "buttons", "label": "Buttons", "fields": [ { "name": "buttons", "type": "repeater", "blocks": [
        { "name": "button", "label": "Button", "fields": [ { "name": "button_link", "type": "link" },
            { "name": "button_type", "type": "option", "options": ["primary", "secondary", "text"], "target": "attr:data-button-type", "default": "primary" },
            { "name": "button_text", "type": "text" } ] } ] } ] } ],
  "default": [
    { "_block": "heading", "heading": "Alles voor uw wagen", "heading_level": "h2" },
    { "_block": "text", "text": "Van onderhoud tot carrosserie." },
    { "_block": "buttons", "buttons": [ { "_block": "button", "button_link": "page:contact", "button_type": "primary", "button_text": "Maak een afspraak" } ] } ] }
```

**Default of an option for a new row**: an option field in a list has `default` = the value a row gets when the client adds it in the CMS (the rows of the pages keep the value the package sets per row). `extract_fields.py` fills it from the first item of that type and turns a heading level `h1` into `h2` (a new heading in a list is rarely the page title); change it in `component.json` where needed – `h1` only where a new heading really is the page title – and the next run keeps it. Without `default` the import takes the value of the template.

A repeater has `fields` (one kind of item) or `blocks` (block types); every row of a repeater with `blocks` has `_block`. An option field has `options` and `target` (`class` when absent, `tag`, `attr:<attribute>`). The rows of a placement (`pages/<slug>.json → fields`) have the same form. An album for an image in a row: `albums["<repeater>.<field>"]` (block types are not part of the key).

## Forms

A contact or request form is a real `<form data-sm-form="<name>">` in a block of a component. The import turns it into the form of the platform (the same structure as the forms Cody builds: hidden token fields, the containers **Form fields** with one row per field and **Form actions** with the Mail action, SM_Form, the captcha of the project), without AI. It **replaces the field markup** of the package with the platform templates and keeps only the classes of the `<form>` element.

```html
<section data-sm-comp="contact-form">
  <div class="l-container" data-sm-block="content">
    <div class="l-content-container">
      <div class="l-content-item"><h2 data-sm-field="heading">Stel uw vraag</h2></div>
      <div class="l-content-item">
        <form class="s-form contact-form__form" data-sm-form="contact" method="post"
              data-sm-recipient="info@garagevoorbeeld.be" data-sm-subject="Vraag via de website"
              data-sm-success="Bedankt voor uw bericht. We antwoorden zo snel mogelijk."
              data-sm-error="Uw bericht kon niet verstuurd worden. Probeer het opnieuw.">
          <div class="s-form__fields">
            <div class="s-field__wrapper s-field__input" style="--width: 50%;"><input class="s-input" id="cf-first" type="text" autocomplete="given-name" required><label class="s-label" for="cf-first">Voornaam</label></div>
            <div class="s-field__wrapper s-field__input" style="--width: 50%;"><input class="s-input" id="cf-mail" type="email" autocomplete="email" required><label class="s-label" for="cf-mail">E-mail</label></div>
            <div class="s-field__wrapper s-field__select" style="--width: 50%;"><select class="s-select" id="cf-topic"><option value="" disabled selected hidden>Maak een keuze</option><option>Onderhoud</option><option>Banden</option></select><label class="s-label" for="cf-topic">Onderwerp</label></div>
            <fieldset class="s-field__wrapper s-group__radio" style="--width: 50%;"><legend class="s-label">Voorkeur</legend><div class="s-radio__opts s-flexdir--row"><label><input type="radio" name="cf-when" value="vm"> Voormiddag</label><label><input type="radio" name="cf-when" value="nm"> Namiddag</label></div></fieldset>
            <div class="s-field__wrapper s-field__textarea"><textarea class="s-textarea" id="cf-msg" required></textarea><label class="s-label" for="cf-msg">Uw vraag</label></div>
            <div class="s-field__wrapper s-field__submit"><button class="c-btn" type="submit" data-button-type="primary"><span class="c-btn__label">Verstuur</span></button></div>
          </div>
          <div class="s-form__msg" aria-live="polite"></div>
        </form>
      </div>
    </div>
  </div>
</section>
```

- **Where**: anywhere inside a block (not on the root, not in a repeater, not inside an inline element such as `p`, `span`, `a`, `label`). **One form per component.** No `data-sm-field`, `data-sm-repeater` or `data-sm-block` inside the `<form>`: the import replaces it as a whole, so markers inside it are lost. Texts next to the form (heading, intro, a privacy note with a link) are ordinary fields outside the `<form>`.
- **Field types**: `text`, `email`, `tel`, `number`, `date`, `url` (an `<input>`), `textarea`, `select`, `radio`, `checkbox` (a group of inputs; a single consent box is a checkbox with one option). **Exactly one `email`** (the reply-to of the mail). Not supported: `file`, `password`, `time`, hidden fields (check_package errors).
- **Per field** (`extract_fields.py` reads it): `label` from `<label for>` (or `<legend>` / `.s-label` for a group), `required` from `required`, `width` from `style="--width: 50%"` on `.s-field__wrapper` (100, 75, 66, 50, 33 or 25), `placeholder`, `autocomplete` (`given-name`, `family-name`, `name`, `organization`, `tel`, `street-address`, `postal-code`, `address-level2`, `country-name`, `on`, `off`), `options` (the `<option>`s; a first empty `<option value="" disabled>` is the placeholder; radio/checkbox: the text of each `<label>`), `layout` `row` when the options have `s-flexdir--row`. Options are plain text: a link in an option is left out (warning) – put it in a text field next to the form.
- **Settings** on the `<form>`: `data-sm-recipient` (the client's e-mail address; always fill it in – without it the import sends to the brand information or the user who imports and reports it), `data-sm-subject`, `data-sm-success`, `data-sm-error` (or `data-msg-success`/`data-msg-error` on `.s-form__msg`), `data-sm-redirect` (a thank-you page: a path such as `/bedankt` becomes `page:bedankt`, or an https URL), `data-sm-copy-to-visitor` (a copy to the visitor). The button label of the submit button becomes `submit`.
- **Style** only through the form classes of the platform (`references/platform-classes/`, section 4 "Forms": `.s-form`, `.s-form__fields`, `.s-field__wrapper`, `.s-input`, `.s-select`, `.s-textarea`, `.s-label`, `.s-group__radio`, `.s-group__checkbox`, `.s-radio__opts`, `.s-checkbox__opts`, `.s-field__submit`, `.s-form__msg`) and an own class on the `<form>` (scoped from the root: `[data-sm-comp="contact-form"] .contact-form__form .s-input{…}`). Write the fields in the markup above (input before label, as the platform templates), so the preview looks like what the import builds. The submit button is the platform `.c-btn` (`type="submit"`); never restyle it.
- **Never**: an `action`, own submit JavaScript (`addEventListener('submit'…)`, `.submit()`, `onsubmit`), an AJAX or `mailto:` form, or a form of an external service in an iframe (Google Forms, Typeform, Jotform, HubSpot …): the platform form sends itself.
- **Size**: the import saves a component and its form in one go (max. 40 field actions; the form takes ±20). Keep the form in its own component with only a few other fields (heading, intro, a note); more than ±20 own fields next to a form is a warning.

`component.json` (written by `extract_fields.py`; no `default` on a form):

```json
{ "name": "contact", "type": "form", "recipient": "info@garagevoorbeeld.be", "subject": "Vraag via de website", "submit": "Verstuur",
  "success": "Bedankt voor uw bericht. We antwoorden zo snel mogelijk.", "error": "Uw bericht kon niet verstuurd worden. Probeer het opnieuw.",
  "fields": [
    { "type": "text", "label": "Voornaam", "required": true, "width": 50, "autocomplete": "given-name" },
    { "type": "email", "label": "E-mail", "required": true, "width": 50 },
    { "type": "select", "label": "Onderwerp", "width": 50, "placeholder": "Maak een keuze", "options": ["Onderhoud", "Banden"] },
    { "type": "radio", "label": "Voorkeur", "width": 50, "layout": "row", "options": ["Voormiddag", "Namiddag"] },
    { "type": "textarea", "label": "Uw vraag", "required": true }
  ] }
```

Texts (`label`, `placeholder`, each option, `subject`, `submit`, `success`, `error`) may be an object per language code (`{"nl": "Voornaam", "fr": "Prénom"}`); `extract_fields.py` keeps such an object while the primary-language text in the HTML stays the same. A page may override the settings for its placement: `pages/<slug>.json → components[].fields.contact = {"recipient": "verkoop@…"}` (keys `recipient`, `subject`, `submit`, `success`, `error`, `redirect`, `copy_to_visitor`, `fields`); `extract_fields.py` keeps that object. A component with a form has no own fields whose name starts with `form_` (the platform uses `form_fields`, `form_actions`, `form_submit`, …).

## Logo, menu, language menu

These are platform elements, not fields:

```html
<div class="logo" data-sm-logo><a href="/"><img src="https://…/logo.svg" alt="Bistro Voorbeeld" width="300" height="81"></a></div>
<nav aria-label="Hoofdmenu">
  <ul class="nav__list" data-sm-menu><li><a class="c-nav__item" href="/" data-title="Home" target="_self">Home</a></li><li><a class="c-nav__item" href="/diensten" target="_self" data-title="Diensten">Diensten<i class="fa-regular fa-chevron-down" data-media="desktop" aria-hidden="true"></i></a><div class="c-nav__sub"><ul><li><a class="c-nav__item" href="/diensten/banden" target="_self">Banden</a></li></ul></div></li></ul>
</nav>
<ul data-sm-languages><li><a href="/nl/">NL</a></li><li><a href="/fr/">FR</a></li></ul>   <!-- multilingual only -->
```

- `data-sm-logo`: the import replaces the **content** with `[:swlogo:]` = the site logo (`sm-package.json → site.logo`), i.e. the logo of the **navigation**. Use it in the header. Elsewhere only when it shows exactly that logo; another version (e.g. a white logo in the footer) is an ordinary image field with its own media item in the logo album:

```html
<a class="foot-logo" href="/"><img data-sm-field="logo" src="https://…/logo-white.svg" alt="Bistro Voorbeeld" width="300" height="81" loading="lazy"></a>
```
- `<ul data-sm-menu>`: the import replaces the `<li>`s with `[:swmenu:]` (the menu tree from `sm-package.json → menu`); the `nav`/`ul` and their classes stay. **`[:swmenu:]` renders with the project's menu template; the package does not change it**. Write the menu in that markup (`python3 scripts/build_preview.py --menu <package>` prints it; `build_preview.py` puts it in the preview too):
  - page: `<li><a class="c-nav__item" href="{link}" data-title="{name}" target="{target}">{name}</a></li>`
  - main page with a submenu: `<li><a class="c-nav__item" href="{link}" target="{target}" data-title="{name}">{name}<i class="fa-regular fa-chevron-down" data-media="desktop" aria-hidden="true"></i></a><div class="c-nav__sub"><ul>`; a menu label without a page: the same with `href="#"`
  - subpage: `<li><a class="c-nav__item" href="{link}" target="{target}">{name}</a></li>`; end of a submenu: `</ul></div></li>`
  - Style `.c-nav__item` and `.c-nav__sub` (not `li > ul`); hide or style the chevron `<i>`. There is no active class: the header JS sets `aria-current="page"` on the link of the current page, and prevents the click on a label (`href="#"`). Compare **path and query** (`pathname + search`): in the CMS view every menu link has the same path (`…/index.php?page=vcmspage.php&pagid=N`), so comparing the path alone marks every item as active:

```js
  const norm = p => p.replace(/\/+$/, '') || '/';
  const here = norm(location.pathname) + location.search;
  root.querySelectorAll('.c-nav__item').forEach(a => {
    const h = a.getAttribute('href') || '';
    if (h === '#') { a.addEventListener('click', e => e.preventDefault()); return; }
    const u = new URL(h, location.href);
    if (u.origin === location.origin && !u.hash && norm(u.pathname) + u.search === here) a.setAttribute('aria-current', 'page');
  });
  ```
 A footer `data-sm-menu` gets the same markup.
  - A **mega menu** is not `[:swmenu:]` but ordinary fields in the header (a repeater with link and text fields, internal links as `page:<slug>`).
- `<ul data-sm-languages>` → `[:swlangmenu:]`.
- Never put fields inside these elements.

## Anchors (one-pagers)

```html
<section data-sm-comp="about" data-sm-anchor="over-ons">…</section>
```

with `{ "label": "Over ons", "anchor": "over-ons" }` in `menu[]`. The platform renders the anchor as `<div id="over-ons" data-anchor="true">` around the component, so never join two components in CSS with `>`, `+` or `~`.

## Header: skip link, layer, hero

```html
<header data-sm-comp="header" data-theme="light" data-sm-layer="top">
  <div data-sm-block="bar" class="bar"><div class="l-container bar__in">
    <a class="skip" href="#main" data-sm-skip-link>Naar de inhoud</a> …
```

- **Skip link**: `data-sm-skip-link`. The header is a layout component with the same HTML on every page, so it cannot point to an id per page: the header JS moves the focus to the first content component (the first `[data-sm-comp]` that is not a header or footer component; `#main` keeps working in the preview).
- **`data-theme` on the root of every header and footer component**, also a light one (`data-theme="light"`): they sit in the layout, outside `main#sw_content`, so without a theme the buttons of the global stylesheet have no colour (an empty button with only its border). check_package warns.
- `data-sm-layer="top"` on the root of a fixed/sticky header (the CMS view keeps it on top). A header that lies fixed over the hero (`over_hero: true`): the root is `position: relative` with a `z-index`, the fixed bar is a child; no `transform`/`filter` on an ancestor of the fixed bar.
- **Page background photo** (spec change 65): never a fixed layer behind the page (`position: fixed` + negative `z-index`) in a component – in the CMS view every component is its own stack and the layer covers the others. A colour or CSS pattern = `stylesheet.json → page_background`. A photo behind the whole page, until the import can set a file as page background (design files): one block of the header with `data-sm-layer="background"` and exactly one image field; the CMS view puts it behind all components:

  ```html
  <div class="hdr__bg" data-sm-block="background" data-sm-layer="background"><img class="hdr__bg-img" data-sm-field="background" src="../../media/site/…-baksteen.jpg" alt="…" width="2000" height="1600"></div>
  ```
  `block_labels: {"background": "Page background"}`, `page_background.color` = the colour of the photo, a line in `report.md`.
- The hero component has **`data-sm-hero`** on its root. Pages without a hero (placeholders, later pages) need a solid header: put the page-wide rule in `base.css`, e.g. `body:not(:has([data-sm-hero])) [data-sm-comp="header"]{position:sticky;top:0}` + a background on the bar (not with `+`/`~`; there is no page class on `body`).

## Ids

Ids **inside** a component may stay (`<nav id="menu">` with `aria-controls="menu"`, `aria-labelledby`, `for`, `href="#…"`): the import makes them unique per placement (`menu-[:swpageitemid:]`, in a repeater item `[:swpagelistid:]`). Therefore **CSS and JS never select on an id** – only on `[data-sm-comp="<id>"]` and classes.

## The platform around the component

- **Name**: `component.json → name` is the name in the CMS component list: short (≤ ±30 characters, e.g. "Header", "Diensten", "Google-reviews"); the explanation goes in `description`.
- **Theme**: the platform stylesheet colours headings, text and buttons per theme (`@scope ([data-theme="light"])` / `[data-theme="dark"]`) and the page is light, so a heading on a dark band becomes dark ink. **Every element with a dark or coloured background and light text (section, band or card) gets `data-theme="dark"`**; a light surface with text inside a dark one gets `data-theme="light"` (e.g. a paper note on a dark hero). On the root when the whole component is dark. Header and footer always carry `data-theme` on their root (they are outside `main`). A site that is dark everywhere also sets `sm-package.json → site.theme: "dark"` (the colour mode of the site in version 1), but keeps `data-theme` on its components (version 0, mixed pages).

```html
<section data-sm-comp="reviews" data-theme="dark">…<span class="reviews__badge" data-theme="light">Google-reviews</span>…</section>
```

- **Headings in a coloured component without `data-theme`**: the platform colours `h1`–`h6` for the theme around the component (light) and that wins over the inherited colour. A component that sets its own text colour (e.g. a background that changes from light to dark while scrolling) also sets the colour of its headings: `[data-sm-comp="day"] :is(h2,h3){color:inherit}`.
- **Hover and focus**: the platform loads `normalize.css` (`a:hover { text-decoration: underline }`) and the CMS view Bootstrap 4 (`.btn:hover { color: #212529 }`). Every `:hover` / `:focus-visible` of a button or link sets **`color` and `text-decoration`** itself (`color: inherit` keeps the colour it had): `.button:hover, .button:focus-visible { color: var(--white); text-decoration: none; … }`.
- **Headings are `position: relative`** (global stylesheet: `body h1…h6 { position: relative }`). A card that is clickable as a whole through the link in its heading (`.card h3 a::after { content: ""; position: absolute; inset: 0 }`) sets **`position: static` on the heading**, otherwise the link covers only the heading (spec change 55 b; `check_package.py` warns; the preview has the same rule):

```css
[data-sm-comp="services"] .card{position:relative}
[data-sm-comp="services"] .card h3{position:static}
[data-sm-comp="services"] .card h3 a::after{content:"";position:absolute;inset:0;border-radius:inherit}
```

- **No Bootstrap 4 class names** (`btn`, `card`, `lead`, `row`, `container`, `badge`, `nav`, `navbar`, `alert`, `table`, `col-*`, `d-*`, `text-*`, `bg-*`, …): in the CMS view they get Bootstrap's style. Own names: `.button`, `.button--line`, `.service-card`, `.intro`.

## Labels in the CMS form

Optional in `component.json → fields[]` (kept by `extract_fields.py`): `label` (one string in **English**, ≤ 100 characters; also for repeater sub-fields), `help` (English, ≤ 300 characters, not on a repeater), `row_label` on a repeater (a fixed English name or a template with a field of the item, e.g. `"{title}"`, ≤ 100 characters), and `block_labels` on the component (`{"<block>": "Label"}`, English). The label of a block type is `blocks[].label` (English; `extract_fields.py` writes it from the vocabulary when it is missing: "Heading", "Text", "Buttons", "Button"). Without `label` the import derives an English one from the name (`Button1 text`). **Names and labels the CMS user sees are English** (spec change 49, `naming-rule.md`): the CMS is English and its users do not all speak the client's language – the content (field values) stays in the client's language. `check_package.py` warns for a label that does not look English.

## Forbidden in component.html

`<script>`, `<style>`, `on*=` attributes (`onclick`, `onload`…), `javascript:` links, `<?`; unbalanced tags; more than 60 000 bytes. Behaviour goes in `component.js` (IIFE, all instances), styles in `component.css`.

## component.css scope

Every selector starts from the root: `[data-sm-comp="services"] .card{…}` – never an id. The platform adds its own scope (`.s-comp<id>`) around component CSS, so a selector such as `html.menu-open .nav` or `body{…}` in `component.css` will not match after the import. Page-wide states (scroll lock for an open mobile menu, a class on `<html>`) belong in `base.css`; the component JS may still toggle the class.

## component.js pattern

```js
/* component <id>: what it does. Own scope, all instances. */
(() => {
  document.querySelectorAll('[data-sm-comp="day"]').forEach(root => {
    // work only inside root
  });
})();
```

## From existing HTML: how to decide

- Text a client would change (headings, intros, prices, hours, addresses, button labels) → field: running text → `richtext` (a `div` with `<p>`), a short label → `text` ([Running text is rich text](#running-text-is-rich-text)).
- A contact, request or booking form of the site itself → `<form data-sm-form>` ([Forms](#forms)); a form of an external service (iframe or script) → rebuild it as a platform form, or keep it as an `embed` field only when it is a real booking/ordering tool, not a contact form. Fixed micro-copy that belongs to the design (an arrow "→", a decorative number) → no field.
- A list whose length may change (services, reviews, team, hours) → repeater; a fixed pair of columns → static fields.
- Background photos are `<img>` with `object-fit: cover` (migration rule 8), so they become image fields.
- A third-party widget (`<script>` or `<iframe>` from a booking/ordering/map service) → `embed` field + `integrations[]`; a plain link to such a service → `link` field + an integration of type `link`.
