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
- Every **direct child** of the root has `data-sm-block="<name>"` (unique within the component). A purely decorative child (a canvas, an overlay) is a block too.
- A block may itself be the repeater container (as above) or contain one.
- One level holds either only static blocks or only repeater items.

## Field types

| `type` (written by extract_fields.py) | Marker | Rules |
|---|---|---|
| `text` | `data-sm-field` on an element without block children | inline `<em> <strong> <br> <small> <span> <a>` allowed; in `h1–h6`, `div`, `span`, `li`, `td`… **Not on a `<p>`** (no inline editing in the platform): a paragraph of text is `<div class="… field-text" data-sm-field="…">` |
| `richtext` | `data-sm-field` on a **`<div>`** containing blocks (`p`, `ul`, `ol`, `h3`, `h4`, `blockquote`), or a div with `data-sm-type="richtext"` | only on a `div`, never on `p`, `h*`, `span`, `a` or in an attribute; a div with only inline content is a `text` field |
| `image` | `data-sm-field` on `<img>` | `src` must be a `url` or `file` of a media item; value becomes `media:<id>`; album from `component.json → albums` |
| `link` | `data-sm-field` on `<a>` (the `href`) | the visible text is a separate `text` field inside it (`<name>_text`); internal path, external URL, `tel:`, `mailto:`. In the HTML an internal link is a path (the preview works); `extract_fields.py` writes it as **`page:<slug>`** (or `page:<slug>#<anchor>`) in `default` and the placements. A document: `media:<id>` (type `file`). **A link to a page is always a field**: the import does not rewrite paths in fixed HTML (logo link in the footer: `logo_link`) |
| `option` | `data-sm-field` + `data-sm-options="a\|b\|c"` on the element whose **class** switches | value = the option present in the class list |
| `color` | `data-sm-field` + `data-sm-color="<value>"` on the element that sets a CSS variable in `style` (`data-sm-color="--red-deep" style="--band: var(--red-deep)"`) | **preferably a token of `stylesheet.json → colors[]`** (`--red-deep` or `var(--red-deep)`): the import links the field to that colour scale (shade 500) or swatch of the Color Palette, so it follows the palette; a `#RRGGBB` value stays a fixed colour. A token that is not in `colors[]` is an error |
| `video` / `audio` | `data-sm-field` on `<video>` / `<audio>` (`src` or `<source>`) | media item required; video poster = a separate `image` field |
| `icon` | `data-sm-field` on an inline `<svg>` | the SVG is the value |
| `album` | `data-sm-field` + `data-sm-album="<album-slug>"` on the container of a gallery/slider the client fills | the first child is the item template |
| `embed` | `<div data-sm-field="<name>" data-sm-integration="<integration name>"></div>` (empty) | the code comes from `integrations[].code`; never style the widget |
| `repeater` | `data-sm-repeater="<name>"` on the container, `data-sm-item` on each item | sub-fields per item; optional `data-sm-max="n"`. **Every row gets the markup of the FIRST item**: all items have the same markup (only field values differ), the first item contains every field (an optional field = empty element, hidden with `:empty`), no inline `style` per item (an index via `:nth-child()` in CSS or JS). **The container is a block element** (`div`, `ul`, `ol`, `tbody`, `section`), never inside `p`, `h1–h6`, `span`, `a` … (a repeater gives blocks). A title over several lines = one `text` field with `<br>` |
| `form` | `<form data-sm-form="<name>">` in a block (see [Forms](#forms)) | one per component, never on the root, in a repeater or in an inline element; written as one field with the fields of the form and its settings; the import replaces the field markup with the platform form |

Field names: `a-z0-9_`, unique per component, English (`title`, `intro`, `image`, `button1_link`, `button1_text`, `hours`, `day`, `time`). The **same field may appear more than once** with the same value (e.g. `cta_link` in the nav and in a sticky bar): it is one field.

**Coloured words** in a `text` or `richtext` value: `<span data-sm-text-color="--red">vandaag</span>` with a token from `stylesheet.json → colors[]` that has `editor`. The import turns it into a text-editor colour the client can change. Do not use a one-off class or inline `style` for this.

```html
<h2 data-sm-field="heading">Uw wagen, <span data-sm-text-color="--red">vandaag</span> nog klaar</h2>
```

**Buttons** = link + text:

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
  - Style `.c-nav__item` and `.c-nav__sub` (not `li > ul`); hide or style the chevron `<i>`. There is no active class: the header JS sets `aria-current="page"` on the link of the current path, and prevents the click on a label (`href="#"`). A footer `data-sm-menu` gets the same markup.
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
<header data-sm-comp="header" data-sm-layer="top">
  <div data-sm-block="bar" class="bar"><div class="l-container bar__in">
    <a class="skip" href="#main" data-sm-skip-link>Naar de inhoud</a> …
```

- **Skip link**: `data-sm-skip-link`. The header is a layout component with the same HTML on every page, so it cannot point to an id per page: the header JS moves the focus to the first content component (the first `[data-sm-comp]` that is not a header or footer component; `#main` keeps working in the preview).
- `data-sm-layer="top"` on the root of a fixed/sticky header (the CMS view keeps it on top). A header that lies fixed over the hero (`over_hero: true`): the root is `position: relative` with a `z-index`, the fixed bar is a child; no `transform`/`filter` on an ancestor of the fixed bar.
- The hero component has **`data-sm-hero`** on its root. Pages without a hero (placeholders, later pages) need a solid header: put the page-wide rule in `base.css`, e.g. `body:not(:has([data-sm-hero])) [data-sm-comp="header"]{position:sticky;top:0}` + a background on the bar (not with `+`/`~`; there is no page class on `body`).

## Ids

Ids **inside** a component may stay (`<nav id="menu">` with `aria-controls="menu"`, `aria-labelledby`, `for`, `href="#…"`): the import makes them unique per placement (`menu-[:swpageitemid:]`, in a repeater item `[:swpagelistid:]`). Therefore **CSS and JS never select on an id** – only on `[data-sm-comp="<id>"]` and classes.

## The platform around the component

- **Name**: `component.json → name` is the name in the CMS component list: short (≤ ±30 characters, e.g. "Header", "Diensten", "Google-reviews"); the explanation goes in `description`.
- **Theme**: the platform stylesheet colours headings, text and buttons per theme (`@scope ([data-theme="light"])` / `[data-theme="dark"]`) and the page is light, so a heading on a dark band becomes dark ink. **Every element with a dark or coloured background and light text (section, band or card) gets `data-theme="dark"`**; a light surface with text inside a dark one gets `data-theme="light"` (e.g. a paper note on a dark hero). On the root when the whole component is dark. A site that is dark everywhere also sets `sm-package.json → site.theme: "dark"` (the colour mode of the site in version 1), but keeps `data-theme` on its components (version 0, mixed pages).

```html
<section data-sm-comp="reviews" data-theme="dark">…<span class="reviews__badge" data-theme="light">Google-reviews</span>…</section>
```

- **Headings in a coloured component without `data-theme`**: the platform colours `h1`–`h6` for the theme around the component (light) and that wins over the inherited colour. A component that sets its own text colour (e.g. a background that changes from light to dark while scrolling) also sets the colour of its headings: `[data-sm-comp="day"] :is(h2,h3){color:inherit}`.
- **Hover and focus**: the platform loads `normalize.css` (`a:hover { text-decoration: underline }`) and the CMS view Bootstrap 4 (`.btn:hover { color: #212529 }`). Every `:hover` / `:focus-visible` of a button or link sets **`color` and `text-decoration`** itself (`color: inherit` keeps the colour it had): `.button:hover, .button:focus-visible { color: var(--white); text-decoration: none; … }`.
- **No Bootstrap 4 class names** (`btn`, `card`, `lead`, `row`, `container`, `badge`, `nav`, `navbar`, `alert`, `table`, `col-*`, `d-*`, `text-*`, `bg-*`, …): in the CMS view they get Bootstrap's style. Own names: `.button`, `.button--line`, `.service-card`, `.intro`.

## Labels in the CMS form

Optional in `component.json → fields[]` (kept by `extract_fields.py`): `label` (one string in the primary language, ≤ 100 characters; also for repeater sub-fields), `help` (≤ 300 characters, not on a repeater), `row_label` on a repeater (a fixed name or a template with a field of the item, e.g. `"{title}"`, ≤ 100 characters), and `block_labels` on the component (`{"<block>": "Label"}`). Without `label` the import derives one from the name (`Button1 text`).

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

- Text a client would change (headings, intros, prices, hours, addresses, button labels) → field.
- A contact, request or booking form of the site itself → `<form data-sm-form>` ([Forms](#forms)); a form of an external service (iframe or script) → rebuild it as a platform form, or keep it as an `embed` field only when it is a real booking/ordering tool, not a contact form. Fixed micro-copy that belongs to the design (an arrow "→", a decorative number) → no field.
- A list whose length may change (services, reviews, team, hours) → repeater; a fixed pair of columns → static fields.
- Background photos are `<img>` with `object-fit: cover` (migration rule 8), so they become image fields.
- A third-party widget (`<script>` or `<iframe>` from a booking/ordering/map service) → `embed` field + `integrations[]`; a plain link to such a service → `link` field + an integration of type `link`.
