# Naming rule: English for the system, the client's language for the content

SiteManager is an English-language platform and this skill is used by agencies in many countries.

**English** – everything the platform or the scripts read:
- file and folder names of the package: `sm-package.json`, `stylesheet.json` (never a translated name), `media.json`, `base.css`, `base.js`, `pages/`, `components/`, `effects/`, `media/`, `logos/`, `video/`, `preview/`, `design-log.md`, `report.md`
- JSON keys and fixed values: `fields`, `default`, `type: "text"`, `status: "built"`, `origin: "generated"`, `level: "standard"`, `mode: "move-and-improve"`
- `data-*` markers: `data-sm-comp`, `data-sm-block`, `data-sm-field`, `data-sm-repeater`, `data-sm-item`, `data-sm-integration`, `data-sm-options`, `data-sm-option`, `data-sm-option-attr`, `data-sm-tag`, `data-sm-color`, `data-sm-album`, `data-sm-logo`, `data-sm-menu`, `data-sm-languages`, `data-sm-anchor`, `data-sm-effect`, `data-fx-*`, `data-origin`
- slugs of components, blocks, block types (`data-sm-item="heading"`), fields, effects and albums (`hero`, `opening_hours`, `condensation`, `home-services`); block types and their fields follow one vocabulary in every component (`fields-and-markers.md#naming-rule-for-block-types-and-their-fields`)
- script names

**The client's primary language** – the content:
- texts and field values, `alt`, `description`, menu labels, page titles, meta
- SEO names and file names of images (`garage-gevel.jpg`, `seo_name`) – written without spaces or accents (`a-z0-9-`, e.g. `maisplank.jpg`), because the import skips other file names
- page slugs and URLs (`/diensten`, `/de-kaart`)
- album names (`"name": "Home – Diensten"`), component `name` and `description`, colour/font names and roles in `stylesheet.json`
- `report.md` and `design-log.md`

CSS class names come from the design and may stay as they are (they are code, not read by the import), but prefer English for new ones.

Legacy Dutch markers from early packages (`data-sm-veld`, `data-sm-blok`, `data-sm-integratie`, `data-sm-keuze`, `data-sm-kleur`, `data-bron`, `stijl.json`, `sm-pakket.json`) are rejected by `check_package.py` and by the import.
