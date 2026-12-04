# Naming rule: English for the system, the client's language for the content

SiteManager is an English-language platform and this skill is used by agencies in many countries.

**English** – everything the platform or the scripts read:
- file and folder names of the package: `sm-package.json`, `stylesheet.json` (never a translated name), `media.json`, `base.css`, `base.js`, `pages/`, `components/`, `effects/`, `media/`, `logos/`, `video/`, `preview/`, `design-log.md`, `report.md`
- JSON keys and fixed values: `fields`, `default`, `type: "text"`, `status: "built"`, `origin: "generated"`, `level: "standard"`, `mode: "move-and-improve"`
- `data-*` markers: `data-sm-comp`, `data-sm-block`, `data-sm-field`, `data-sm-repeater`, `data-sm-item`, `data-sm-integration`, `data-sm-options`, `data-sm-option`, `data-sm-option-attr`, `data-sm-tag`, `data-sm-color`, `data-sm-album`, `data-sm-logo`, `data-sm-menu`, `data-sm-languages`, `data-sm-anchor`, `data-sm-effect`, `data-fx-*`, `data-origin`
- slugs of components, blocks, block types (`data-sm-item="heading"`), fields, effects and albums (`hero`, `opening_hours`, `condensation`, `home-services`); block types and their fields follow one vocabulary in every component (`fields-and-markers.md#naming-rule-for-block-types-and-their-fields`)
- script names
- **everything the CMS user sees as a name or label of the system** (spec change 49; the CMS is English and its users do not all speak the client's language): the component `name` (component list and library), the labels of block types (`blocks[].label`: "Heading", "Text", "Buttons", "Button", "List item"), `block_labels`, field `label` and `help`, a fixed `row_label` (a template with a field of the row, `"{title}"`, shows the content), the values of options (`h1`–`h6`, `primary`/`secondary`/`text`, own variants such as `light`), and the `name` of colours, fonts and buttons in `stylesheet.json` (colours appear as swatches of the Color Palette and as colours of the text editor: "Ink", "Deep red", not "Inkt", "Rood diep")

**The client's primary language** – the content:
- texts and field values (`default`), `alt`, menu labels, page titles, meta, the texts of a form (labels, options, messages: the visitor sees them)
- SEO names and file names of images (`garage-gevel.jpg`, `seo_name`) – written without spaces or accents (`a-z0-9-`, e.g. `maisplank.jpg`), because the import skips other file names
- page slugs and URLs (`/diensten`, `/de-kaart`)
- album names (`"name": "Home – Diensten"`)
- `description` of a component (not shown to the editor: context for Cody; English is fine too)
- `report.md` and `design-log.md`

`check_package.py` warns for a name, label, help text, fixed `row_label` or colour/font/button name in `stylesheet.json` that does not look English (accented letters, or common Dutch, French, German or Spanish words; text in double quotes and `{field}` do not count).

CSS class names come from the design and may stay as they are (they are code, not read by the import), but prefer English for new ones.

Legacy Dutch markers from early packages (`data-sm-veld`, `data-sm-blok`, `data-sm-integratie`, `data-sm-keuze`, `data-sm-kleur`, `data-bron`, `stijl.json`, `sm-pakket.json`) are rejected by `check_package.py` and by the import.
