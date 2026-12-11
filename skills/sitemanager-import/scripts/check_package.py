#!/usr/bin/env python3
"""check_package.py <package> – sitemanager-import skill, spec sm-package/2.
Checks an import package against the spec: valid JSON, required keys, English system names, every media:
reference, files, fields per placement, blocks and validator rules in component.html, rich text only in a div,
effects (poster/fallback, level), integrations, page meta (SEO/OG/JSON-LD), languages, menu, JS syntax
(node --check) and own scope (IIFE), sizes; site logo/favicon (sm-package.json → site) and the
image limits of the platform (≤ 10 MB, longest side ≤ 4000 px, ≤ 25 megapixel); no id selectors and
no id on the root, the platform menu markup, data-sm-hero/over_hero, page:<slug>
links, label/help/row_label/block_labels, repeaters only in block elements,
short component names, data-theme on dark surfaces, base.js that follows later .reveal elements, SCSS-safe base.css, hover/focus that set color + text-decoration and no Bootstrap 4 classes,
repeater items with the markup of the first item, heading colours in a coloured component without data-theme,
header/footer only as layout components in sm-package.json → layout, colour scales (palette roles) and swatches (every other
#RRGGBB colour, max 20; swatch names), colour fields with a token of colors[],
platform classes (spec change 39; contract of sm-package.json → platform_classes in references/platform-classes/): platform containers,
buttons .c-btn with data-button-type, no own container or button class, stylesheet.json buttons[] with type/dark,
every button type a component uses in buttons[] (own names a-z0-9_-, a line-height in at least one font; spec change 59),
forms (spec change 43/44): <form data-sm-form> once per component, in a block, the field of type form (types, labels, options,
exactly one email, recipient, texts per language, redirect), no action, no own submit JS, no external form in an iframe,
content as a list of blocks (spec change 45): block types per repeater (the first item of each type is the template, every row has a
known _block), data-sm-tag (heading level), data-sm-option (class or data-/aria- attribute), button types, the naming rule (synonyms),
content groups and numbered buttons still written as fixed fields, albums keys, one h1 per page counting the heading levels,
header/footer with data-theme on the root and a header JS that compares path + query for aria-current (spec change 47),
running text as rich text (spec change 48): a text field with running text, a richtext value without a block, editor values,
page:<slug>#anchor (the import drops the anchor),
English names and labels in the CMS (spec change 49): component name, block labels, block_labels, field label/help, a fixed row_label, colour/font/button names in stylesheet.json,
image and content in separate blocks (spec change 50): blocks may lie deeper than the root with one common parent, the wrapper elements
hold only the blocks, an image/video field next to other fields or a repeater in one block (warning).
1rem = the body text (spec change 52): scale.body 1rem + size_px, no font-size on html/:root, body { font-size: 1rem }; buttons[] padding
(1–2 lengths, em preferred), radius and border (<width> solid <colour>), colours also rgb()/hsl(); svg values with camelCase attributes (viewBox).
Container width (spec change 54): stylesheet.json → container {width, gutter, gutter_tablet?, gutter_mobile?} in px/rem, no spacing.container.
Spec change 55: a stretched link (a::after absolute + inset) in a heading without position:static (warning), an image and a video field in one
block instead of a repeater with data-sm-max="1" (warning), links to a document (pdf/docx/xlsx/pptx) on another site (warning).
Detail templates and lists (spec change 57): collections[].detail.templates[] (one for now; the file in pages/ with "template",
not in pages[]), values item:<key> (field exists, type fits; only on a detail template or in the row of a list, not in a repeater
row), a component with item: values not on a regular page or in the layout, a list (data-sm-list + data-sm-collection) with
exactly one row template, its settings (categories, filters, items, order field:<key> refer to existing keys), link values
(page:, media:, item:link, full URL, mailto:, tel:, #anchor of a data-sm-anchor; a placeholder such as #facebook is an error).
Collections (spec change 56): sm-package.json → collections[] (keys, field types, options, categories max 3 levels, filters, relations
to a collection of the package, one collection page each) and every line of collections/<slug>.jsonl (valid JSON, unique key and slug,
title, seo with detail pages, fields/categories/filters/relations exist, values per type, media:/album:/page: exist, related item keys
exist in the file of the target collection); every error with file and line number.
Load more, scroll and filters on the website (spec change 58, Q67): a load-more button data-sm-load-more and a filter bar
data-sm-filterbar in the block of their list (outside the row) with a text field; filter groups data-sm-filter-group = a category
with children, data-sm-filter-type buttons|buttons_multi|select, one template data-sm-filter-all (select: an <option> in a <select>),
data-sm-logic and|or; navigation load_more without a button and without load_more_text (warning), a button without navigation
load_more (warning), load_more/scroll on a detail template (warning), component JS that does not follow new items (warning);
a fixed selection (items) on some placements of a list and a query on others (error, Q66 a).
Q65: a list without order on a collection with order newest (warning: the import sorts by title); an option or colour field
may take item:<key> of an options or text field of the collection, whose values must be valid class/attribute values (a-z0-9-);
an item without a category in a collection with categories (warning: it is in no list; a collection without categories gets one
default category from the import).
Page background (spec change 61, Q71): stylesheet.json → page_background {color, image?, repeat?, size?, position?, attachment?};
color a token of colors[]/#hex/rgb()/hsl()/transparent, image only gradients and svg data URIs (max 4 KB, no { } ; outside url(); a file =
warning: not imported), the same background as body/html in base.css (warning), a body background in base.css without page_background (warning).
Fixed layers (spec change 65, Q74): position: fixed with a negative z-index in a component or base.css (warning: in the CMS view such
a layer lies over the other components; the page background belongs in page_background); a block with data-sm-layer="background"
(65 b, transitional) = warning: replace it by a design file in page_background (spec change 66), also next to page_background.image.
Design files (spec change 66, Q78): media.json type "design" = a file of Design > Design Files (every one, also unused): only file (design/),
no url; jpg/jpeg/png/gif/webp/avif/svg, ≤ 5 MB, ≤ 6000 px per side (warning over 1 MB), a safe svg (no script, on…=, foreignObject,
external references, DOCTYPE/ENTITY); media:<id> of a design item only in page_background.image ("media:<id>" alone or one url("media:<id>")
among gradients/svg data URIs) and in base.css inside url() – not in component.css (also no var() of a base.css custom property that holds
one), fields or other JSON; media: of another type in page_background or base.css = error; the same name twice, album/alt/description = warning.
Album lists (spec change 64, Q73): an album field on a block element at the top level, its first child = the item template (with an <img>
an image album, otherwise a document album that needs an <a href>), media_type image|file matching the template, the value (default and
placements) = an album of albums[] or album:<slug> (error), no markers inside the album (error); warnings for ids or (image album) fixed
text in the template, an album without items of the template's type or with items of the other type, example images that are not in
the album or in another order than media.json. An image of the old site (client.domain or a media item's url) outside a field, in
component.html, component.css or base.css (warning: the import does not change it, e.g. the hidden <img> of a lightbox).
Buttons (spec change 67, Q79): a selector of a component that does not name c-btn but still reaches a .c-btn or something inside it
(e.g. '[data-sm-comp=x] li span' on the span.c-btn__label) = error when it sets a look (color, background, font, text-, padding, border,
opacity …), otherwise warning; one that reaches ul.c-btn-group / li.c-btn-item by element type only (li, ul) = warning (spacing,
list-style and position: relative excepted); every type of buttons[] readable in both themes, also on hover: the text against its
background (a transparent background = editor_defaults.<theme>.background, else colors[].surface; the dark theme uses 'dark' or, without
it, the light colours) below 3:1 = error, below 4.5:1 = warning.
Output: ✓ passed checks, ⚠ warnings, ✗ errors. Exit code 1 if there are errors."""
import json, os, sys, re, subprocess, glob, shutil, html as htmlmod
from bs4 import BeautifulSoup, Tag

REQUIRED_FILES = ["sm-package.json", "stylesheet.json", "media.json", "base.css", "base.js", "design-log.md", "report.md", "preview/index.html", "effects/README.md"]
SYSTEM_DIRS = {"pages", "components", "effects", "media", "logos", "video", "audio", "files", "preview", "collections", "design"}
MEDIA_TYPES = ("image", "icon", "video", "audio", "file", "design")
TYPE_EXT = {"image": {"jpg", "jpeg", "png", "gif", "webp", "svg"}, "icon": {"svg"}, "video": {"mp4"},
            "audio": {"mp3"}, "file": {"pdf", "docx", "xlsx", "pptx"},
            "design": {"jpg", "jpeg", "png", "gif", "webp", "avif", "svg"}}   # design files (spec change 66)
DESIGN_MAX_BYTES, DESIGN_MAX_SIDE, DESIGN_HEAVY = 5e6, 6000, 1e6           # the rules of Design Files; heavy = loaded on every page
IMG_MAX_BYTES, IMG_MAX_SIDE, IMG_MAX_MP = 10e6, 4000, 25e6                   # platform limits
DOC_MAX_BYTES, VIDEO_MAX_BYTES, LOGO_MAX_W = 30e6, 100e6, 1000
try:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
except ImportError: Image = None
FIELD_TYPES = {"text", "richtext", "embed", "image", "link", "option", "color", "video", "audio", "icon", "album", "repeater", "form", "list"}
LEGACY = ("data-sm-veld", "data-sm-blok", "data-sm-integratie", "data-sm-keuze", "data-sm-kleur", "data-bron")
MAX_BYTES = 60000
TAG_LEVELS = ("h1", "h2", "h3", "h4", "h5", "h6")
VOID_EL = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BASE_CSS = [""]   # base.css of the package
MEDIA_L = []      # media.json of the package
ICON_KINDS = {}   # icon fields: library (one colour) / code (the svg of the design)
EDITORS = ("inline", "basic", "heading", "default", "full")   # spec change 63: default = the project's Text Editor Settings (the old full), full = everything on
SENTENCE_RE = re.compile(r"[.!?…]\s+[A-ZÀ-ÖØ-Þ0-9€\"'“(]")
INLINE = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "span", "a", "em", "strong", "small", "b", "i", "label", "button", "q", "cite", "time", "abbr", "sup", "sub"}

def page_jsons(pkg):
    """Every JSON file under pages/, also in subfolders (an own detail page of an item: pages/<collection>/<key>.json, spec change 62)."""
    return sorted(glob.glob(os.path.join(pkg, "pages", "**", "*.json"), recursive=True))

def split_sel(group):
    """Split a selector list at top-level commas (not inside :is(), :not(), :has() …)."""
    out, depth, cur = [], 0, ""
    for ch in group:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0: out.append(cur); cur = ""
        else: cur += ch
    return out + [cur]

def css_selectors(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"@(-webkit-)?keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
    for m in re.finditer(r"([^{}@;]+)\{[^{}]*\}", css):
        for sel in split_sel(m.group(1)):
            sel = sel.strip()
            if sel and sel not in ("from", "to") and not re.fullmatch(r"[\d.]+%", sel): yield sel

def id_selectors(css):
    """Selectors on an id (#name, [id=…]): the platform renames the root id and makes inner ids unique per placement."""
    return [x for x in css_selectors(css) if re.search(r"#[A-Za-z_][\w-]*|\[id[~|^$*]?=", x)]

def between_components(css):
    """Selectors that join two components with > + ~ (the platform may wrap a component in an extra div)."""
    return [x for x in css_selectors(css) if x.count("[data-sm-comp") >= 2 and re.search(r"\]\s*[>+~]", x)]

MARKERS = ("data-sm-field", "data-sm-repeater", "data-sm-item", "data-sm-form", "data-sm-logo", "data-sm-menu", "data-sm-languages", "data-sm-integration", "data-sm-option", "data-sm-album")

def block_elements(root):
    """The static blocks of a component: every data-sm-block under the root (spec change 50: they may lie deeper than the root)."""
    return root.find_all(attrs={"data-sm-block": True}) if root is not None else []

def _content(el):
    """Element children and non-empty text of an element (comments and whitespace do not count)."""
    from bs4 import Comment, NavigableString
    kids = [k for k in el.children if getattr(k, "name", None)]
    txt = [k for k in el.children if isinstance(k, NavigableString) and not isinstance(k, Comment) and k.strip()]
    return kids, txt

def block_layout(c, r, W_):
    """Spec change 50 – blocks may lie deeper than the root, so the layout classes keep working (l-container > l-grid-wrapper > l-grid >
    l-grid-area): all blocks of a component have the same parent; the elements between the root and the blocks become the wrapper of the
    component and hold only the next wrapper element or the blocks (no fields, text or other elements). An image or video next to content is
    its own block (warning)."""
    F = []; cid = c["id"]
    bl = block_elements(r)
    if not bl:
        return [f"component {cid}: no data-sm-block – the content of a component sits in one or more blocks"]
    for b in bl:
        if b.find_parent(attrs={"data-sm-block": True}): F.append(f"component {cid}: block '{b['data-sm-block']}' inside block '{b.find_parent(attrs={'data-sm-block': True})['data-sm-block']}' – blocks are not nested")
        if b.name in VOID_EL: F.append(f"component {cid}: block '{b['data-sm-block']}' on a void element <{b.name}> – the platform puts its edit button in the block: wrap it in a div")
        for m in MARKERS:
            if b.has_attr(m) and m != "data-sm-repeater": F.append(f"component {cid}: {m} on block '{b['data-sm-block']}' – put the field in the block, not on it")
    parents = {id(b.parent) for b in bl}
    if len(parents) > 1:
        F.append(f"component {cid}: blocks with different parents ({', '.join(b['data-sm-block'] + ' in <' + b.parent.name + (' class=' + '.'.join(b.parent.get('class', [])) if b.parent.get('class') else '') + '>' for b in bl)}) – all blocks of a component have the same parent (spec change 50)")
        return F
    par = bl[0].parent
    chain = []                                     # root … parent of the blocks
    el = par
    while el is not None and el is not r: chain.append(el); el = el.parent
    if el is None: return F + [f"component {cid}: blocks outside the root"]
    chain = [r] + chain[::-1]
    for i, w in enumerate(chain):
        kids, txt = _content(w)
        allowed = bl if w is par else [chain[i + 1]]
        extra = [k for k in kids if not any(k is a for a in allowed)]
        what = "the root" if w is r else f"wrapper element <{w.name}{(' class=' + '.'.join(w.get('class', []))) if w.get('class') else ''}>"
        if extra: F.append(f"component {cid}: {what} holds {', '.join('<' + k.name + '>' for k in extra[:4])} next to the blocks – the elements between the root and the blocks hold only the blocks; put it in a block (a decorative element in the image block or in the CSS; spec change 50)")
        if txt: F.append(f"component {cid}: {what} holds text outside the blocks ('{txt[0].strip()[:30]}') – put it in a block (spec change 50)")
        if w is not r:
            for m in MARKERS:
                if w.has_attr(m): F.append(f"component {cid}: {m} on {what} – the wrapper holds no fields or repeaters (spec change 50)")
    # an image or video next to content: its own block (warning)
    types = {d["name"]: d.get("type") for d in c.get("fields", []) if isinstance(d, dict)}
    for b in bl:
        reps = [x for x in b.find_all(attrs={"data-sm-repeater": True}) if not x.find_parent(attrs={"data-sm-repeater": True})]
        if b.has_attr("data-sm-repeater"): reps.append(b)
        fl = [x for x in b.find_all(attrs={"data-sm-field": True}) if not x.find_parent(attrs={"data-sm-repeater": True}) and not x.find_parent(attrs={"data-sm-list": True}) and not b.has_attr("data-sm-repeater")]   # an image in the row of a list stays in the row (spec change 57)
        media = [x for x in fl if types.get(x["data-sm-field"]) in ("image", "video") or (x["data-sm-field"] not in types and x.name in ("img", "video"))]
        other = [x for x in fl if x not in media and not x.find_parent(attrs={"data-sm-field": True})]
        if media and (other or reps):
            W_.append(f"component {cid}: block '{b['data-sm-block']}' holds the {types.get(media[0]['data-sm-field']) or 'image'} field '{media[0]['data-sm-field']}' and other content ({', '.join([x['data-sm-field'] for x in other[:3]] + [x['data-sm-repeater'] for x in reps[:2]])}) – in the CMS only the whole block is selectable and the image is not editable inline: give the image or video its own block (data-sm-block=\"image\" next to data-sm-block=\"content\"; blocks may lie deeper than the root, spec change 50)")
    return F

def html_rules(c, h, W_):
    F = []; cid = c["id"]
    for pat, what in ((r"<script\b", "<script>"), (r"<style\b", "<style>"), (r"\son[a-z]+\s*=", "on*= attribute"), (r"javascript:", "javascript: link"), (r"<\?", "<?")):
        if re.search(pat, h, re.I): F.append(f"component {cid}: not allowed in component.html: {what}")
    for old in LEGACY:
        if old in h: F.append(f"component {cid}: legacy (Dutch) marker {old} – spec v2 uses English names")
    roots = BeautifulSoup(h, "html.parser").find_all(True, recursive=False)
    if len(roots) != 1: return F + [f"component {cid}: exactly one root element expected (found {len(roots)})"]
    r = roots[0]
    if r.name not in ("section", "header", "footer"): F.append(f"component {cid}: root <{r.name}> (must be section/header/footer)")
    if r.get("data-sm-comp") != cid: F.append(f"component {cid}: root lacks data-sm-comp=\"{cid}\"")
    if r.has_attr("data-sm-field"): F.append(f"component {cid}: field on the root (wrapper) is not allowed")
    names = [b.get("data-sm-block") for b in block_elements(r)]
    F.extend(block_layout(c, r, W_))
    if len(names) != len(set(names)): F.append(f"component {cid}: duplicate block names")
    for el in r.find_all(attrs={"data-sm-field": True}):
        n = el["data-sm-field"]
        if not re.fullmatch(r"[a-z0-9_]+", n): F.append(f"component {cid}: field name '{n}' (a-z0-9_)")
        # an <a> is a link field (href only); blocks inside it are their own fields
        blocks = el.find_all(["p", "ul", "ol", "h3", "h4", "blockquote"], recursive=False)
        if blocks and el.name not in ("div", "a"): F.append(f"component {cid}: rich text '{n}' in <{el.name}> (only allowed in a div)")
        if el.find_parent(attrs={"data-sm-logo": True}) or el.find_parent(attrs={"data-sm-menu": True}): F.append(f"component {cid}: field '{n}' inside the logo/menu (the platform replaces that content)")
    if r.has_attr("id"): F.append(f"component {cid}: id=\"{r['id']}\" on the root – the platform gives the root its own id; an anchor is data-sm-anchor=\"…\"")
    for el in r.find_all(attrs={"data-sm-hero": True}) + ([r] if r.has_attr("data-sm-hero") else []):
        if el is not r: F.append(f"component {cid}: data-sm-hero belongs on the root of the hero component")
    if r.has_attr("data-sm-layer") and (r.get("data-sm-layer") != "top" or c.get("type") != "header"): F.append(f"component {cid}: data-sm-layer=\"top\" only on the root of a header" + (" (data-sm-layer=\"background\" belongs on the block of the page background, spec change 65)" if r.get("data-sm-layer") == "background" else ""))
    for el in r.find_all(attrs={"data-sm-repeater": True}) + ([r] if r.has_attr("data-sm-repeater") else []):
        if el.name in INLINE or any(p.name in INLINE for p in el.parents if p is not None and p.name): F.append(f"component {cid}: repeater '{el['data-sm-repeater']}' in an inline element <{el.name if el.name in INLINE else next(p.name for p in el.parents if p.name in INLINE)}> – a repeater gives blocks: put it on a div/ul/ol/tbody/section (one text field with <br> for a title over several lines)")
    for el in r.find_all("p", attrs={"data-sm-field": True}):
        W_.append(f"component {cid}: text field '{el['data-sm-field']}' on a <p> gets no inline editing in the platform – use a div with a class")
    a = r.find(lambda t: t.name == "a" and (t.get("href") or "").startswith("#") and "skip" in " ".join(t.get("class", [])) )
    if a and not a.has_attr("data-sm-skip-link"): W_.append(f"component {cid}: skip link without data-sm-skip-link (the header JS moves the focus to the first component after the header)")
    for a in r.find_all("a", href=True):
        hr = a["href"]
        if hr.startswith("/") and not hr.startswith("//") and not a.has_attr("data-sm-field") and not a.find_parent(attrs={"data-sm-field": True}) and not a.find_parent(attrs={"data-sm-logo": True}) and not a.find_parent(attrs={"data-sm-menu": True}) and not a.find_parent(attrs={"data-sm-form": True}):
            W_.append(f"component {cid}: link {hr} is fixed HTML – the import does not rewrite it; a link to a page belongs in a link field")
    for m in r.find_all(attrs={"data-sm-menu": True}):
        if m.name != "ul": F.append(f"component {cid}: data-sm-menu belongs on a <ul>")
        items = m.find_all("a")
        if items and not all("c-nav__item" in (x.get("class") or []) for x in items): W_.append(f"component {cid}: the links in data-sm-menu do not use the platform markup (li > a.c-nav__item, submenu div.c-nav__sub > ul; build_preview.py --menu prints it)")
    for m in r.find_all(attrs={"data-sm-languages": True}):
        if m.name != "ul": F.append(f"component {cid}: data-sm-languages belongs on a <ul>")
    return F

# ---------- CMS view: names, themes, hover, repeaters ----------
BOOTSTRAP = {"btn", "btn-group", "btn-toolbar", "btn-block", "card", "lead", "row", "no-gutters", "container", "container-fluid", "badge", "nav", "navbar",
             "alert", "table", "col", "close", "jumbotron", "media", "list-group", "list-group-item", "list-unstyled", "list-inline", "list-inline-item",
             "dropdown", "dropdown-menu", "dropdown-item", "dropdown-toggle", "dropup", "modal", "breadcrumb", "pagination", "page-item", "page-link",
             "progress", "progress-bar", "spinner-border", "spinner-grow", "toast", "tooltip", "popover", "carousel", "collapse", "collapsing", "fade",
             "show", "active", "disabled", "img-fluid", "img-thumbnail", "figure", "figure-img", "figure-caption", "small", "mark", "initialism",
             "blockquote", "blockquote-footer", "display-1", "display-2", "display-3", "display-4", "h1", "h2", "h3", "h4", "h5", "h6",
             "sr-only", "sr-only-focusable", "visible", "invisible", "clearfix", "embed-responsive", "input-group", "form-group", "form-control",
             "form-check", "form-row", "form-inline", "custom-select", "custom-control", "border", "rounded", "shadow", "text-truncate", "stretched-link",
             "fixed-top", "fixed-bottom", "sticky-top", "position-relative", "position-absolute", "w-100", "h-100", "mw-100", "mh-100"}
BOOTSTRAP_PREFIX = ("btn-", "card-", "col-", "row-cols-", "nav-", "navbar-", "badge-", "alert-", "table-", "bg-", "text-", "d-", "flex-", "justify-content-",
                    "align-items-", "align-self-", "align-content-", "order-", "offset-", "m-", "mt-", "mb-", "ml-", "mr-", "mx-", "my-", "p-", "pt-", "pb-",
                    "pl-", "pr-", "px-", "py-", "float-", "border-", "rounded-", "shadow-", "font-weight-", "font-italic", "list-group-", "modal-",
                    "dropdown-", "carousel-", "custom-", "form-", "input-group-", "embed-responsive-", "position-", "overflow-", "spinner-", "toast-",
                    "popover-", "tooltip-", "page-", "pagination-", "progress-", "jumbotron-", "media-", "breadcrumb-", "w-", "h-", "align-")

def bootstrap_classes(h):
    found = set()
    for cl in re.findall(r'class="([^"]*)"', h):
        for t in cl.split():
            if t in BOOTSTRAP or t.startswith(BOOTSTRAP_PREFIX): found.add(t)
    return sorted(found)

def css_rules(css):
    """(selector list, declarations) of every rule, also inside @media/@supports."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"@(-webkit-)?keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
    for m in re.finditer(r"([^{}@;]+)\{([^{}]*)\}", css):
        decl = {}
        for d in m.group(2).split(";"):
            if ":" in d: k, v = d.split(":", 1); decl[k.strip().lower()] = v.strip()
        yield [x.strip() for x in split_sel(m.group(1)) if x.strip()], decl

def scss_unit_sums(css):
    """+ or - between numbers with different units outside calc(): the SCSS compiler of Global Classes refuses them."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    def strip_calc(t):
        while True:
            i = t.find("calc(")
            if i < 0: return t
            d, j = 0, i + 4
            for j in range(i + 4, len(t)):
                d += (t[j] == "(") - (t[j] == ")")
                if d == 0: break
            t = t[:i] + "0" + t[j + 1:]
    bad = []
    for m in re.finditer(r"([\w-]+)\s*:\s*([^;{}]+)", css):
        v = strip_calc(m.group(2))
        for a, ua, op, b, ub in re.findall(r"(-?[\d.]+)([a-z%]+)\s+([+\-])\s+(-?[\d.]+)([a-z%]+)", v):
            if ua != ub: bad.append(f"{m.group(1)}: {a}{ua} {op} {b}{ub}")
        if re.search(r"var\([^)]*\)\s+[+\-]\s+[\d.]|[\d.][a-z%]+\s+[+\-]\s+var\(", v): bad.append(f"{m.group(1)}: {m.group(2).strip()[:60]} (var() in a sum outside calc())")
    return bad

def color_of(v, tokens, depth=0):
    """First colour in a CSS value → (r, g, b, a) or None; var(--x) through the :root tokens."""
    if v is None or depth > 5: return None
    v = v.strip()
    m = re.search(r"var\(\s*(--[\w-]+)\s*(?:,([^)]*))?\)", v)
    hexm = re.search(r"#([0-9a-fA-F]{3,8})\b", v); rgbm = re.search(r"rgba?\(([^)]*)\)", v)
    cands = [(x.start(), k) for x, k in ((m, "var"), (hexm, "hex"), (rgbm, "rgb")) if x]
    if not cands: return None
    k = min(cands)[1]
    if k == "var": return color_of(tokens.get(m.group(1)) or m.group(2), tokens, depth + 1)
    if k == "hex":
        h = hexm.group(1)
        if len(h) in (3, 4): h = "".join(c * 2 for c in h)
        a = int(h[6:8], 16) / 255 if len(h) == 8 else 1
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a
    p = [x.strip() for x in re.split(r"[,\s/]+", rgbm.group(1)) if x.strip()]
    try: return float(p[0]), float(p[1]), float(p[2]), (float(p[3].rstrip("%")) / (100 if p[3].endswith("%") else 1)) if len(p) > 3 else 1
    except Exception: return None

def luminance(c):
    f = lambda x: (x / 255) / 12.92 if x / 255 <= .03928 else ((x / 255 + .055) / 1.055) ** 2.4
    return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2])

def bg_kind(decl, tokens):
    """'dark', 'light' or None for the background of a rule (dark = luminance < .3, at least half opaque)."""
    for k in ("background-color", "background"):
        if k in decl:
            c = color_of(decl[k], tokens)
            if c and c[3] >= .5: return "dark" if luminance(c) < .3 else "light"
    return None

def theme_checks(pkg, comps, tokens_root, W):
    """a dark or coloured surface with light text needs data-theme="dark" (the platform colours headings, text and buttons
    per theme; the page is light), a light surface inside a dark one data-theme="light"."""
    bcp = os.path.join(pkg, "base.css"); page = None
    if os.path.exists(bcp):
        for sels, decl in css_rules(open(bcp, encoding="utf-8").read()):
            if any(x in ("body", "html") for x in sels):
                page = bg_kind(decl, tokens_root) or page
    for cid, c in comps.items():
        cdir = os.path.join(pkg, "components", cid)
        hp, cp = os.path.join(cdir, "component.html"), os.path.join(cdir, "component.css")
        if not (os.path.exists(hp) and os.path.exists(cp)): continue
        soup = BeautifulSoup(open(hp, encoding="utf-8").read(), "html.parser"); root = soup.find(True)
        own = {}
        for sels, decl in css_rules(open(cp, encoding="utf-8").read()):
            kind = bg_kind(decl, tokens_root)
            if not kind: continue
            for sel in sels:
                if "::" in sel or re.search(r":(hover|focus|active|focus-visible|focus-within|checked)", sel): continue
                try: els = soup.select(re.sub(r":(not|is|where|has)\(.*?\)", "", sel))
                except Exception: continue
                for el in els: own.setdefault(id(el), (el, kind))
        if id(root) not in own and page: own[id(root)] = (root, page)
        for el, kind in own.values():
            if el.name in ("a", "button") or el.find_parent(["a", "button"]): continue  # buttons/links colour themselves
            if el.name == "svg" or not el.get_text(strip=True): continue  # only surfaces with text: the theme colours headings, text and buttons
            anc = el if el.has_attr("data-theme") else el.find_parent(attrs={"data-theme": True})
            theme = anc["data-theme"] if anc is not None and anc.has_attr("data-theme") else None
            if theme is None:
                par = el.find_parent()
                while par is not None and id(par) not in own: par = par.find_parent()
                inherited = own[id(par)][1] if par is not None else "light"
                theme = "dark" if inherited == "dark" and kind == "dark" and par is not None and par.has_attr("data-theme") else None
            want = "dark" if kind == "dark" else None
            if kind == "dark" and theme != "dark":
                W.append(f"component {cid}: dark or coloured background on <{el.name}{' class=' + '.'.join(el.get('class', [])) if el.get('class') else ''}> without data-theme=\"dark\" – the platform colours headings/text/buttons for a light page")
            if kind == "light" and theme == "dark" and not el.has_attr("data-theme"):
                W.append(f"component {cid}: light background on <{el.name}{' class=' + '.'.join(el.get('class', [])) if el.get('class') else ''}> inside data-theme=\"dark\" – add data-theme=\"light\"")

def hover_checks(where, css, html_all, W):
    """a :hover/:focus(-visible) rule of a link or button sets color and text-decoration itself
    (normalize.css underlines a:hover, Bootstrap colours .btn:hover in the CMS view)."""
    soup = BeautifulSoup(html_all, "html.parser") if html_all else None
    props = {}  # several rules for the same hover selector (e.g. a transform in a media query) count together
    for sels, decl in css_rules(css):
        for sel in sels: props.setdefault(re.sub(r"\s+", " ", sel), set()).update(decl)
    done = set()
    for sels, decl in css_rules(css):
        for sel in sels:
            last = re.split(r"\s+|>|\+|~", sel.strip())[-1]
            if not re.search(r":(hover|focus-visible|focus)\b", last) or "::" in last: continue
            if re.search(r"\.c-btn(?![\w-])", last): continue   # platform buttons: the global stylesheet sets color and text-decoration
            base = re.sub(r":(hover|focus-visible|focus|focus-within)\b", "", sel)
            base = re.sub(r":(not|is|where|has)\(.*?\)", "", base).strip()
            is_link = bool(re.search(r"(^|[\s>+~])(a|button)(?=$|[.:\[#])", re.split(r"\s+|>|\+|~", base)[-1]))
            if not is_link and soup is not None:
                try: is_link = any(e.name in ("a", "button") for e in soup.select(base))
                except Exception: pass
            if not is_link: continue
            key = re.sub(r"\s+", " ", sel)
            if key in done: continue
            done.add(key); allp = props.get(key, set())
            miss = [k for k in ("color", "text-decoration") if k not in allp and not (k == "text-decoration" and "text-decoration-line" in allp)]
            if miss: W.append(f"{where}: {sel} sets no {' and no '.join(miss)} – normalize.css (a:hover underline) or Bootstrap in the CMS view win")

def nearest_repeater(el):
    p = el.parent
    while p is not None and not p.has_attr("data-sm-repeater"): p = p.parent
    return p

def items_of(rep):
    """The items of a repeater: data-sm-item elements whose nearest repeater container is rep (not those of a nested repeater)."""
    return [it for it in rep.find_all(attrs={"data-sm-item": True}) if nearest_repeater(it) is rep]

def item_signature(it):
    """Markup of a repeater item without the values: tags, classes, field names, attribute names. The class or attribute an option
    switches and the tag of a heading with data-sm-tag are values too; a nested repeater counts once (its rows are content)."""
    sig = []
    def walk(el, top=False):
        if el.name == "svg" and el.has_attr("data-sm-field"):   # an icon field: the whole svg (its attributes too) is the value
            sig.append(("svg", "", el.get("data-sm-field"), None, None, ())); return
        cls = el.get("class", [])
        if el.has_attr("data-sm-options") and not el.has_attr("data-sm-option-attr"):
            opts = set(el["data-sm-options"].split("|")); cls = [x for x in cls if x not in opts]
        sig.append(("h*" if el.has_attr("data-sm-tag") else el.name, " ".join(sorted(cls)), el.get("data-sm-field"), el.get("data-sm-repeater"),
                    el.get("data-sm-option"), tuple(sorted(a for a in el.attrs if a not in ("class", "data-sm-field", "data-sm-repeater", "data-sm-option")))))
        if el.has_attr("data-sm-field") or (el.has_attr("data-sm-repeater") and not top): return   # the content of a field / the rows of a nested repeater
        for k in el.find_all(True, recursive=False): walk(k)
    walk(it, True)
    return sig

def repeater_rules(c, h):
    """every row of a repeater gets the markup of the FIRST item in the platform; with block types (spec change 45) the first item of each type."""
    F = []; cid = c["id"]
    for rep_ in BeautifulSoup(h, "html.parser").find_all(attrs={"data-sm-repeater": True}):
        n = rep_["data-sm-repeater"]; its = items_of(rep_)
        for it in its:
            if it.has_attr("style") or any(x.has_attr("style") and not x.find_parent(attrs={"data-sm-field": True}) and nearest_repeater(x) is rep_ for x in it.find_all(True)):
                F.append(f"component {cid}: repeater '{n}': inline style in an item – every row gets the markup of the first item; use :nth-child() in CSS/JS for an index"); break
        types = [(it.get("data-sm-item") or "").strip() for it in its]
        if any(types) and not all(types): F.append(f"component {cid}: repeater '{n}': some items have a block type (data-sm-item=\"…\") and some not – with block types every item has one")
        for t in sorted({x for x in types if x}):
            if not re.fullmatch(r"[a-z][a-z0-9_]*", t): F.append(f"component {cid}: repeater '{n}': block type '{t}' (a-z, 0-9, _; English, see the naming rule)")
        groups = {}
        for it, t in zip(its, types): groups.setdefault(t, []).append(it)
        for t, g in groups.items():
            if len(g) < 2: continue
            first = item_signature(g[0]); f0 = {x[2] for x in first if x[2]}
            for i, it in enumerate(g[1:], 2):
                sg = item_signature(it)
                if sg != first:
                    extra = sorted({x[2] for x in sg if x[2]} - f0)
                    what = f"item {i} of type '{t}' has other markup than the first item of that type" if t else f"item {i} has other markup than item 1"
                    F.append(f"component {cid}: repeater '{n}': {what}" + (f" (fields {', '.join(extra)} not in the first)" if extra else "") + " – same markup per type, the first item with every field (an optional field empty, hidden with :empty)")
                    break
    return F

BLOCK_SYNONYMS = {"title": "heading", "headline": "heading", "kop": "heading", "paragraph": "text", "intro": "text", "body": "text", "copy": "text",
                  "richtext": "text", "lead": "text", "cta": "buttons", "ctas": "buttons", "actions": "buttons", "button_group": "buttons",
                  "btn_group": "buttons", "btn": "button", "cta_button": "button", "kicker": "eyebrow", "overline": "eyebrow", "pretitle": "eyebrow",
                  "subtitle": "subheading", "separator": "divider", "hr": "divider", "line": "divider", "rule": "divider", "photo": "image",
                  "img": "image", "picture": "image", "bullets": "list", "checklist": "list", "items": "list"}
OPT_ATTR = re.compile(r"(data|aria)-[a-z0-9-]+")

def content_list_rules(c, h, F, W):
    """Content as a list of loose blocks (spec change 45): data-sm-tag (heading level), data-sm-option (an option that switches a class or an
    attribute), block types and their names, content groups still written as fixed fields."""
    cid = c["id"]; soup = BeautifulSoup(h, "html.parser"); r = soup.find(True)
    if r is None: return
    for el in r.find_all(attrs={"data-sm-tag": True}):
        opts = [o for o in el["data-sm-tag"].split("|") if o]
        if not el.has_attr("data-sm-field"): F.append(f"component {cid}: data-sm-tag on <{el.name}> without data-sm-field (the level belongs to a heading field)"); continue
        if el.name not in TAG_LEVELS or not opts or any(o not in TAG_LEVELS for o in opts): F.append(f"component {cid}: field '{el['data-sm-field']}': data-sm-tag only on h1–h6 with the values h1–h6 (got <{el.name}> \"{el['data-sm-tag']}\")")
        elif el.name not in opts: F.append(f"component {cid}: field '{el['data-sm-field']}': data-sm-tag does not contain its own tag {el.name}")
    for el in r.find_all(attrs={"data-sm-option": True}):
        n = el["data-sm-option"]; opts = [o for o in el.get("data-sm-options", "").split("|") if o]; attr = el.get("data-sm-option-attr")
        if not re.fullmatch(r"[a-z0-9_]+", n): F.append(f"component {cid}: option name '{n}' (a-z0-9_)")
        if not opts: F.append(f"component {cid}: option '{n}' without data-sm-options"); continue
        if attr is not None and not OPT_ATTR.fullmatch(attr): F.append(f"component {cid}: option '{n}': data-sm-option-attr=\"{attr}\" – only a data-* or aria-* attribute (a class: leave data-sm-option-attr out)")
        cur = el.get(attr, "") if attr else next((o for o in opts if o in el.get("class", [])), None)
        if el.has_attr("data-sm-option-source"):   # Q65 c: the value comes from the item
            if not re.fullmatch(r"item:[a-z0-9][a-z0-9_-]*", el["data-sm-option-source"]): F.append(f"component {cid}: option '{n}': data-sm-option-source=\"{el['data-sm-option-source']}\" (item:<key>)")
        elif cur not in opts: F.append(f"component {cid}: option '{n}': the current {'value of ' + attr if attr else 'class'} is not one of {'|'.join(opts)}")
    for el in r.find_all(attrs={"data-sm-options": True}):
        if not el.has_attr("data-sm-field") and not el.has_attr("data-sm-option"): F.append(f"component {cid}: data-sm-options without data-sm-field or data-sm-option")
    for el in r.find_all(attrs={"data-sm-option-attr": True}):
        if not el.has_attr("data-sm-option"): F.append(f"component {cid}: data-sm-option-attr without data-sm-option")
    for it in r.find_all(attrs={"data-sm-item": True}):
        if it.name in VOID_EL: F.append(f"component {cid}: data-sm-item on a void element <{it.name}> – an item is an ordinary element (div, li …) with the element inside it; every row gets [:cmsquickedit:] as its first child (Q52)")
    for rep in r.find_all(attrs={"data-sm-repeater": True}):
        its = items_of(rep); n = rep["data-sm-repeater"]
        typed = [it for it in its if (it.get("data-sm-item") or "").strip()]
        for t in sorted({it["data-sm-item"].strip() for it in typed}):
            if t in BLOCK_SYNONYMS: W.append(f"component {cid}: repeater '{n}': block type '{t}' – use the common name '{BLOCK_SYNONYMS[t]}' (naming rule, spec change 45: the same name for the same kind of element in every component)")
        warned = set()
        for it in typed:
            t = it["data-sm-item"].strip()
            mine = [x for x in it.find_all(True) if nearest_repeater(x) is rep] + [it]
            for x in mine:
                if t in ("heading", "subheading") and t not in warned and re.fullmatch(r"h[1-6]", x.name or "") and x.has_attr("data-sm-field") and not x.has_attr("data-sm-tag"):
                    warned.add(t); W.append(f"component {cid}: repeater '{n}', block '{t}': heading <{x.name}> without data-sm-tag – give the client the level (data-sm-tag=\"h1|h2|h3|h4|h5|h6\", or h2–h6)"); break
            for x in mine:
                if "c-btn-group" in x.get("class", []) and not x.has_attr("data-sm-repeater") and ("group", t) not in warned:
                    warned.add(("group", t)); W.append(f"component {cid}: repeater '{n}', block '{t}': a button group with fixed buttons – a block 'buttons' holds a repeater with one item 'button' per button"); break
            for x in it.find_all(class_="c-btn"):
                if x.name == "a" and not x.has_attr("data-sm-option") and "btn" not in warned:
                    warned.add("btn"); W.append(f"component {cid}: repeater '{n}': button '{x.get_text(strip=True)[:30]}' without an option for its type (data-sm-option=\"button_type\" data-sm-options=\"primary|secondary|text\" data-sm-option-attr=\"data-button-type\")"); break
    # content groups still written as fixed fields
    for cc in r.find_all(class_="l-content-container"):
        if cc.has_attr("data-sm-repeater") or cc.find_parent(attrs={"data-sm-item": True}) or cc.find_parent(attrs={"data-sm-form": True}): continue
        kids = [k for k in cc.find_all(class_="l-content-item", recursive=False) if k.find(attrs={"data-sm-field": True}) or k.has_attr("data-sm-field")]
        if len(kids) >= 2: W.append(f"component {cid}: content group (.l-content-container) with {len(kids)} fixed items – make it a list of blocks: data-sm-repeater on the container, data-sm-item=\"<type>\" on each .l-content-item (spec change 45)")
    nb = sorted({x["data-sm-field"] for x in r.find_all(attrs={"data-sm-field": re.compile(r"^button\d+_link$")})})
    if nb: W.append(f"component {cid}: numbered button fields ({', '.join(nb)}) – a block 'buttons' with one item 'button' per button lets the client add, remove and reorder them (spec change 45)")

def h1_count(c, h, vals):
    """h1 on a page from one placement: fixed <h1> outside repeaters and without data-sm-tag + every heading level value 'h1'."""
    r = BeautifulSoup(h, "html.parser").find(True)
    n = 0 if r is None else sum(1 for x in r.find_all("h1") if not x.has_attr("data-sm-tag") and nearest_repeater(x) is None)
    def walk(v):
        k = 0
        if isinstance(v, dict):
            for kk, vv in v.items(): k += (1 if kk.endswith("_level") and vv == "h1" else 0) + walk(vv)
        elif isinstance(v, list):
            for x in v: k += walk(x)
        return k
    tagged = {x["data-sm-field"] + "_level" for x in (r.find_all(attrs={"data-sm-tag": True}) if r else []) if x.has_attr("data-sm-field")}
    for k, v in (vals or {}).items():
        if k in tagged and v == "h1": n += 1
        elif isinstance(v, list): n += walk(v)
    return n

def iter_defs(defs, prefix=""):
    """(path, definition) of every field, also those of repeater items and blocks."""
    for d in defs or []:
        if not isinstance(d, dict): continue
        yield prefix + str(d.get("name")), d
        if d.get("type") in ("repeater", "list"):
            yield from iter_defs(d.get("fields"), prefix + str(d.get("name")) + ".")
            for b in d.get("blocks") or []:
                yield from iter_defs(b.get("fields"), prefix + str(d.get("name")) + "." + str(b.get("name")) + ":")

# Common words of other languages than English (spec change 49): a label with one of them, or with an accented letter, does not look English.
NON_EN_WORDS = set("""
de het een en van met voor op naar bij uit tekst titel knop knoppen foto beeld inhoud lijst punt adres telefoon niveau soort achtergrond
naam omschrijving optioneel leeg laten wordt krijgt ook gebruikt als niet dag uren openingsuren balk topbalk juridisch juridische regel
diensten dienst andere uitgelichte linktekst aantal tegels tegel momenten weetje notitie bovenschrift prijs merk sociale navigatie
reservaties stilstaand getoond bezoek kop inleiding wagens verhuur tweedehands contactgegevens troef troeven werkwijze arrangement
arrangementen belofte bierkaart bieren klanten onderaan woord tussen kleur deze dit wat waar zijn heeft kies keuze afbeelding maar
rood wit zwart grijs blauw groen geel oranje inkt schuim nacht kelder rook messing licht donker diep zacht gedempt asfalt grafiet
staal brood papier gebrand gedoofd lijn sterk primair secundair tekstlink pijl
rouge noir blanc gris bleu vert jaune rot schwarz weiss grau blau grün gelb
le la les des du et avec pour titre texte bouton boutons lien liens adresse horaires accueil
der das und mit für knopf schaltfläche bild überschrift
los las con para título texto botón enlace imagen
""".split())

def non_english(t):
    """Why a name/label does not look English: an accented letter or a common word of another language ('' = looks English).
    Text in double quotes (an example of content) and {field} templates do not count."""
    t = re.sub(r'"[^"]*"|“[^”]*”|\{\w+\}|<[^>]+>', " ", str(t))
    acc = re.findall(r"[À-ÖØ-öø-ÿ]", t)
    if acc: return f"accented letter {acc[0]}"
    w = [x for x in re.findall(r"[a-zA-Z]+", t) if x.lower() in NON_EN_WORDS]
    return f"'{w[0]}'" if w else ""

def english_labels(c, W):
    """Names and labels the CMS user sees are English (spec change 49); the content stays in the client's language."""
    cid = c["id"]; hits = []
    def chk(where, v):
        if isinstance(v, str) and v.strip():
            why = non_english(v)
            if why: hits.append(f"{where} \"{v[:40]}\" ({why})")
    chk("name", c.get("name"))
    for k, v in (c.get("block_labels") or {}).items() if isinstance(c.get("block_labels"), dict) else []: chk(f"block_labels.{k}", v)
    for nm, d in iter_defs(c.get("fields", [])):
        if d.get("type") == "form": continue
        chk(f"{nm}.label", d.get("label")); chk(f"{nm}.help", d.get("help"))
        if isinstance(d.get("row_label"), str) and not re.search(r"\{\w+\}", d["row_label"]): chk(f"{nm}.row_label", d["row_label"])
        for b in d.get("blocks") or []: chk(f"{nm}.{b.get('name')}.label (block)", b.get("label"))
    if hits:
        W.append(f"component {cid}: name/labels that do not look English – the CMS user sees them and the CMS is English (spec change 49; the content stays in the client's language): " + "; ".join(hits[:6]) + (f" … (+{len(hits) - 6})" if len(hits) > 6 else ""))

def english_stylesheet_names(st, W):
    """The name of colours, fonts and buttons in stylesheet.json is English (spec change 49): the CMS shows colours as swatches and text-editor colours."""
    hits = []
    for k in ("colors", "fonts", "buttons"):
        for i, x in enumerate(st.get(k) or []):
            if isinstance(x, dict) and isinstance(x.get("name"), str):
                why = non_english(x["name"])
                if why: hits.append(f"{k}[{i}] \"{x['name']}\" ({why})")
    if hits: W.append("stylesheet.json: names that do not look English – the CMS shows them (colour palette, text editor; spec change 49): " + "; ".join(hits[:6]) + (f" … (+{len(hits) - 6})" if len(hits) > 6 else ""))

def plain_text(v):
    return re.sub(r"\s+", " ", htmlmod.unescape(re.sub(r"<[^>]+>", " ", v))).strip()

def lang_strings(v):
    """A text value: a string or an object per language code."""
    if isinstance(v, str): return [v]
    if isinstance(v, dict): return [x for x in v.values() if isinstance(x, str)]
    return []

def text_values(defs, vals, path="", block=None):
    """(path, definition, value, block type) of every text/richtext value, also in repeater rows."""
    by = {d.get("name"): d for d in defs or [] if isinstance(d, dict)}
    for k, v in (vals or {}).items():
        d = by.get(k)
        if d is None: continue
        if d.get("type") == "repeater" and isinstance(v, list):
            for row in v:
                if not isinstance(row, dict): continue
                b = row.get("_block")
                fs = next((x.get("fields") for x in d.get("blocks") or [] if x.get("name") == b), None) if d.get("blocks") else d.get("fields")
                yield from text_values(fs, row, f"{path}{k}." + (f"{b}:" if b else ""), b)
        elif d.get("type") in ("text", "richtext"):
            for x in lang_strings(v):
                if not x.startswith("item:"): yield f"{path}{k}", d, x, block

def richtext_checks(c, h, F, W):
    """Running text is rich text (spec change 48): editor values, text fields with running text, rich text values without a block."""
    cid = c["id"]; fields = c.get("fields", [])
    for nm, d in iter_defs(fields):
        if "editor" not in d: continue
        if d.get("type") != "richtext": F.append(f"component {cid}: {nm}: editor only on a richtext field (this is {d.get('type')})")
        elif d["editor"] not in EDITORS: F.append(f"component {cid}: {nm}: editor '{d['editor']}' – one of {', '.join(EDITORS)}")
    soup = BeautifulSoup(h, "html.parser"); in_link, outside = set(), set()
    for el in soup.find_all(attrs={"data-sm-field": True}):
        rp = el.find_parent(attrs={"data-sm-repeater": True})
        key = ((rp["data-sm-repeater"] if rp else ""), el["data-sm-field"])
        (in_link if el.name != "a" and el.find_parent("a") else outside).add(key)
    only_in_link = in_link - outside   # (nearest repeater, field) of text that sits inside an <a>
    vals = {d["name"]: d.get("default") for d in fields if isinstance(d, dict) and "name" in d}
    warned = set()
    for path, d, v, block in text_values(fields, vals):
        if path in warned or not v.strip(): continue
        seg = path.split("."); name = seg[-1].split(":")[-1]
        key = (seg[-2].split(":")[-1] if len(seg) > 1 else "", name)
        if d["type"] == "text" and key not in only_in_link:
            t = plain_text(v); why = []
            if block == "text": why.append("a row of the block type text")
            if len(t) > 100: why.append(f"{len(t)} characters")
            if SENTENCE_RE.search(t): why.append("more than one sentence")
            if why:
                warned.add(path)
                W.append(f"component {cid}: text field {path} holds running text ({', '.join(why)}) – running text is rich text: <div class=\"field-text\" data-sm-field=\"…\"><p>…</p></div>, so the client can add bold, italic and links (spec change 48)")
        elif d["type"] == "richtext" and not re.match(r"\s*<(p|ul|ol|h[1-6]|blockquote|div|figure|table)\b", v):
            warned.add(path)
            W.append(f"component {cid}: rich text {path} has no block – write its value as <p>…</p> (spec change 48)")

def heading_colour(cid, h, css, W):
    """a component (or a surface in it) that sets its own text colour without data-theme also colours its headings;
    otherwise the platform colours h1–h6 for the theme around it (light)."""
    soup = BeautifulSoup(h, "html.parser"); root = soup.find(True)
    if root is None or root.has_attr("data-theme"): return
    coloured, head_ok = [], set()
    for sels, decl in css_rules(css):
        col = decl.get("color", "")
        for sel in sels:
            if "::" in sel or re.search(r":(hover|focus|active|focus-visible|focus-within)", sel): continue
            try: els = soup.select(re.sub(r":(not|has)\(.*?\)", "", sel))
            except Exception: continue
            for el in els:
                if col and re.match(r"h[1-6]$", el.name): head_ok.add(id(el))
                elif col and col not in ("inherit", "currentColor", "currentcolor") and not el.find_parent(attrs={"data-theme": True}) and not el.has_attr("data-theme"): coloured.append(el)
    miss = []
    for el in coloured:
        for hd in el.find_all(re.compile(r"^h[1-6]$")) + ([el] if re.match(r"h[1-6]$", el.name) else []):
            if id(hd) not in head_ok and not hd.find_parent(attrs={"data-theme": True}): miss.append(hd)
    if miss:
        names = sorted({f"{x.name}{'.' + '.'.join(x.get('class', [])) if x.get('class') else ''}" for x in miss})
        W.append(f"component {cid}: sets its own text colour without data-theme, but not the colour of {', '.join(names)} – the platform colours headings for the light theme; add e.g. [data-sm-comp=\"{cid}\"] :is(h2,h3){{color:inherit}} or data-theme")

def field_meta(c, blocks):
    """label / help / row_label per field (also in repeater items and blocks), label per block type, block_labels per component."""
    F = []; cid = c["id"]
    def one(d, where):
        if "label" in d and not (isinstance(d["label"], str) and 0 < len(d["label"]) <= 100): F.append(f"component {cid}: {where}.label must be one string (≤ 100 characters, English)")
        if "help" in d:
            if d.get("type") == "repeater": F.append(f"component {cid}: {where}: no help on a repeater")
            elif not (isinstance(d["help"], str) and len(d["help"]) <= 300): F.append(f"component {cid}: {where}.help must be a string ≤ 300 characters")
        if "row_label" in d:
            if d.get("type") != "repeater": F.append(f"component {cid}: {where}: row_label only on a repeater")
            elif not (isinstance(d["row_label"], str) and len(d["row_label"]) <= 100): F.append(f"component {cid}: {where}.row_label must be a string ≤ 100 characters")
            else:
                subs = {x["name"] for x in d.get("fields") or []} | {x["name"] for b in d.get("blocks") or [] for x in b.get("fields") or []}
                for k in re.findall(r"\{(\w+)\}", d["row_label"]):
                    if k not in subs: F.append(f"component {cid}: {where}.row_label uses {{{k}}}, not a field of the item")
        if d.get("type") == "repeater":
            if "blocks" in d and "fields" in d: F.append(f"component {cid}: {where}: a repeater has fields (one kind of item) or blocks (block types), not both")
            for b in d.get("blocks") or []:
                if "label" in b and not (isinstance(b["label"], str) and 0 < len(b["label"]) <= 100): F.append(f"component {cid}: {where}.{b.get('name')}: block label must be one string (≤ 100 characters)")
    for path, d in iter_defs(c.get("fields", [])): one(d, path)
    bl = c.get("block_labels")
    if bl is not None:
        if not isinstance(bl, dict): F.append(f"component {cid}: block_labels must be an object {{block: label}}")
        else:
            for k, v in bl.items():
                if k not in blocks: F.append(f"component {cid}: block_labels.{k} is not a data-sm-block of the component")
                if not (isinstance(v, str) and v): F.append(f"component {cid}: block_labels.{k} must be a string")
    return F

def unscoped_selectors(css, cid, rid):
    """Selectors in component.css that do not start with the component root (#<root id> or [data-sm-comp="<id>"]).
    The platform scopes component CSS on .s-comp<id>, so rules on html/body or other components break."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"@(-webkit-)?keyframes[^{]*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
    bad = []
    for m in re.finditer(r"([^{}@;]+)\{[^{}]*\}", css):
        for sel in split_sel(m.group(1)):
            sel = sel.strip()
            if not sel or sel in ("from", "to") or re.fullmatch(r"[\d.]+%", sel): continue
            if sel.startswith((f'[data-sm-comp="{cid}"]', f"[data-sm-comp={cid}]")): continue
            bad.append(sel)
    return bad

# ---------- platform classes (spec change 39): containers, grid, buttons, tokens ----------
BTN_DESIGN = ("primary", "secondary", "text")                       # design buttons: colours from stylesheet.json → buttons[]
BTN_GROUP = ("contact", "social", "sitemap", "cart")                # group types for a header or footer
BTN_PROPS = ("background", "background-color", "background-image", "color", "padding", "border-radius")
OWN_BTN_RE = re.compile(r"(^|[-_])(button|btn|cta)($|[-_])")
PLATFORM_PREFIX = ("c-", "l-", "u-", "s-")
PLATFORM_INTERNAL = re.compile(r"^(c-stylesheet|s-stylesheet|sm-edit-extrastyle|s-apopuplink|import-figma|s-laycomp|s-comp)")
MENU_PREFIX = ("c-nav__",)                                          # the platform menu template (spec change 22)
LEGACY_BTN = ("s-btn", "s-btn-alt")                                 # old button element of the theme
BTN_TYPE_RE = re.compile(r"[a-z0-9_-]+")                            # buttons[].type: primary, secondary, text or an own name (spec change 59)
BTN_BORDER = ("border", "border-width", "border-style", "border-color", "border-top", "border-right", "border-bottom", "border-left", "border-block", "border-inline")
CONTRACT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "platform-classes")

def load_contract(ver):
    """The contract of a boilerplate version (references/platform-classes/v<ver>/platform-classes.json) or None."""
    if not isinstance(ver, str) or not re.fullmatch(r"[0-9][0-9.]*", ver): return None
    p = os.path.join(CONTRACT_DIR, "v" + ver, "platform-classes.json")
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return None

def last_compound(sel): return re.split(r"\s+|>|\+|~", sel.strip())[-1]
def has_class(txt, name): return bool(re.search(r"\." + re.escape(name) + r"(?![\w-])", txt))

def h_auto(decl):
    """True when the rule centres the box horizontally with auto margins."""
    if "margin-inline" in decl: return bool(re.search(r"\bauto\b", decl["margin-inline"]))
    ml, mr = decl.get("margin-left", ""), decl.get("margin-right", "")
    if "auto" in ml and "auto" in mr: return True
    parts = decl.get("margin", "").split()
    idx = {1: [0], 2: [1], 3: [1], 4: [1, 3]}.get(len(parts))
    return bool(idx) and all(parts[i] == "auto" for i in idx)

def own_container_rules(css):
    """rules that build an own container: auto side margins together with a max-width (not a text measure in ch/em/rem) or a computed width."""
    bad = []
    for sels, decl in css_rules(css):
        if not h_auto(decl): continue
        mw = decl.get("max-width", "").strip(); w = decl.get("width", "")
        measure = bool(re.fullmatch(r"[\d.]+(ch|em|rem)", mw))
        if (mw and not measure and mw != "none") or re.search(r"\b(min|max|calc)\(|var\(", w):
            bad += [x for x in sels if "::" not in x]
    return bad

def content_gap_rules(css):
    """(selector, props) of rules that set gap/row-gap on .l-content-container without --gap in the same rule (spec change 51, Q58):
    the global stylesheet pulls the item after a heading up with margin-bottom: calc(var(--gap) * -1)."""
    bad = []
    for sels, decl in css_rules(css):
        props = [k for k in ("gap", "row-gap") if k in decl]
        if not props or "--gap" in decl: continue
        bad += [(x, props) for x in sels if has_class(last_compound(x), "l-content-container")]
    return bad

GAP_MSG = "set --gap instead (e.g. --gap:0): the global stylesheet pulls the item after a lone heading up by calc(var(--gap) * -1), so with gap:0 and the default --gap (32 px) the next item slides over the heading (spec change 51)"


ICON_BAD_TAGS = ("script", "foreignobject", "iframe", "object", "embed")

def icon_kind(svg):
    """Where the import puts an icon field (spec change 51 b as amended by 53, Q60): 'library' for a one-colour svg without anything the CSS relies
    on (fill/stroke currentColor or none, no classes, ids, style, var() or animation elements), else 'code' (the svg itself, published unchanged)."""
    inner = [svg] + svg.find_all(True)
    if any(el.get("class") and el is not svg for el in inner) or any(el.has_attr("style") or el.has_attr("id") for el in inner): return "code"
    if re.search(r"var\(|<animate|<set\b", str(svg), re.I): return "code"
    cols = {(el.get(a) or "").strip().lower() for el in inner for a in ("fill", "stroke")} - {"", "none", "currentcolor"}
    return "code" if cols else "library"

def icon_field_checks(where, soup, css, F, W, kinds=None):
    """An icon field (data-sm-field on an inline svg) keeps the svg of the design (spec change 53, Q60): the import puts a one-colour svg without
    classes in the icon library and any other svg (classes, style, var(), animated parts, fixed colours) in the Code source of the field, unchanged.
    Errors for what the platform does not publish: <script>, on…= attributes, javascript:, <foreignObject>, <iframe>/<object>/<embed>, an external
    href/src; and for an id (not made unique per placement). The classes of the parts are styled in component.css, scoped on [data-sm-comp]."""
    icons = soup.find_all("svg", attrs={"data-sm-field": True})
    for svg in icons:
        name = svg.get("data-sm-field"); inner = [svg] + svg.find_all(True)
        bad = sorted({el.name for el in inner if el.name.lower() in ICON_BAD_TAGS})
        if bad: F.append(f"{where}: icon field {name}: <{'>, <'.join(bad)}> in the svg – not allowed in an icon (the platform would put it in the icon library, one colour)")
        ev = sorted({a for el in inner for a in el.attrs if a.lower().startswith("on")})
        if ev: F.append(f"{where}: icon field {name}: event attribute(s) {', '.join(ev)} in the svg – motion is CSS in component.css")
        if re.search(r"javascript:", str(svg), re.I): F.append(f"{where}: icon field {name}: javascript: in the svg")
        ext = sorted({v for el in inner for a in ("href", "xlink:href", "src") for v in [str(el.get(a) or "").strip()] if v and not v.startswith("#")})
        if ext: F.append(f"{where}: icon field {name}: external href/src in the svg ({', '.join(ext)[:80]}) – an icon is self-contained")
        ids = sorted({el.get("id") for el in inner if el.has_attr("id")})
        if ids: F.append(f"{where}: icon field {name}: id in the svg ({', '.join(ids)}) – ids are not made unique per placement or row; use classes")
        if kinds is not None: kinds[icon_kind(svg)] = kinds.get(icon_kind(svg), 0) + 1
    if icons:
        parts = sorted({c for svg in icons for el in svg.find_all(True) for c in el.get("class", [])} | {c for svg in icons for c in svg.get("class", [])})
        base = re.sub(r"/\*.*?\*/", "", BASE_CSS[0], flags=re.S)
        inbase = [c for c in parts if re.search(r"\." + re.escape(c) + r"(?![\w-])", base)]
        if inbase: W.append(f"{where}: the classes of icon parts are styled in base.css ({', '.join('.' + c for c in inbase[:6])}) – style them in component.css, scoped on [data-sm-comp]")

LEN_RE = r"(?:-?\d*\.?\d+(?:em|rem|px|%)|0|var\(\s*--[\w-]+\s*(?:,[^)]*)?\))"

def button_box_checks(where, b, tok_ok, F, W):
    """padding, radius and border of a button type (spec change 52): the import writes them without AI into the platform button variables
    (--padding_vertical/--padding_horizontal, --btn-radius, --border-thickness + --border-color); font, weight and focus stay for the style AI."""
    pad = b.get("padding")
    if pad is None:
        if b.get("type") != "text": W.append(f"stylesheet.json buttons {where}: no 'padding' – the platform default is used (padding in em follows the font size of the button)")
    else:
        parts = str(pad).split()
        if not (1 <= len(parts) <= 4 and all(re.fullmatch(LEN_RE, x) for x in parts)): F.append(f"stylesheet.json buttons {where}.padding = {pad!r}: 1–4 lengths (em, rem, px, %, 0) or tokens")
        elif (len(parts) == 3 and parts[0] != parts[2]) or (len(parts) == 4 and (parts[0] != parts[2] or parts[1] != parts[3])):
            W.append(f"stylesheet.json buttons {where}.padding = {pad!r}: the platform has one vertical and one horizontal padding – the import uses the top and the right value")
    rad = b.get("radius")
    if rad is not None and not (len(str(rad).split()) == 1 and re.fullmatch(LEN_RE, str(rad).strip())):
        F.append(f"stylesheet.json buttons {where}.radius = {rad!r}: one length (rem, px, em, %, 0) or a token")
    bd = b.get("border")
    if bd is not None and str(bd).strip() not in ("none", "0"):
        m = re.fullmatch(r"\s*(\d*\.?\d+(?:px|em|rem)|0)\s+(\w+)\s+(.+?)\s*", str(bd))
        if not m: F.append(f"stylesheet.json buttons {where}.border = {bd!r}: '<width> solid <colour>' (e.g. '1.5px solid currentColor')")
        elif m.group(2) != "solid": F.append(f"stylesheet.json buttons {where}.border = {bd!r}: only solid (the platform draws the border as a box-shadow)")
        elif not tok_ok(m.group(3)): F.append(f"stylesheet.json buttons {where}.border colour {m.group(3)!r}: a token, #hex, rgb()/hsl(), or currentColor (follows the text colour in both themes and on hover)")

def body_size_checks(pkg, st, F, W, ok):
    """1rem = the body text of the design (spec change 52): the platform sets the body size on the root (html, --font-size--base =
    scale.body.size_px), so the rem values of the package are only right when the body text is 1rem."""
    body = (st.get("scale") or {}).get("body")
    if not isinstance(body, dict): F.append("stylesheet.json → scale.body is missing (the body text: size 1rem + size_px)"); return
    m = re.fullmatch(r"\s*(\d*\.?\d+)(px|rem|em)\s*", str(body.get("size") or "")) or \
        re.search(r"(?:^|\s)(\d*\.?\d+)(px|rem|em)(?=\s*/|\s|$)", str(body.get("font") or ""))
    px = body.get("size_px")
    if not m: F.append("stylesheet.json → scale.body has no size (size: \"1rem\" or the font shorthand '400 1rem/1.6 var(--text)')")
    elif not (m.group(2) == "rem" and float(m.group(1)) == 1):
        F.append(f"stylesheet.json → scale.body is {m.group(1)}{m.group(2)}: the body text must be 1rem (1rem = the body text of the design; the platform puts "
                 f"its size on html) – run scripts/rebase_rem.py, which sets 1rem + size_px and rescales every rem value")
    if not isinstance(px, (int, float)):
        if m and m.group(2) == "rem" and float(m.group(1)) == 1: W.append("stylesheet.json → scale.body.size_px is missing: the body text size in px (the root size on the platform); 16 is assumed")
    elif not 12 <= px <= 24: W.append(f"stylesheet.json → scale.body.size_px = {px}: unusual body text size (12–24 px)")
    bp = os.path.join(pkg, st.get("base_css", "base.css"))
    css = open(bp, encoding="utf-8").read() if os.path.exists(bp) else ""
    plain = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for mm in re.finditer(r"(?:^|[},])\s*((?:html|:root)(?:\s*,\s*(?:html|:root|body))*)\s*\{([^}]*)\}", plain):
        if re.search(r"(^|;)\s*font-size\s*:", mm.group(2)) or re.search(r"(^|;)\s*font\s*:[^;]*\d(px|rem|em|%)", mm.group(2)):
            F.append(f"base.css: font-size on {mm.group(1).strip()} – the platform sets the root size from scale.body.size_px; remove it")
    for mm in re.finditer(r"(?:^|[},])\s*body\s*\{([^}]*)\}", plain):
        fs = re.search(r"(?:^|;)\s*font-size\s*:\s*([^;]+)", mm.group(1))
        if fs and fs.group(1).strip() not in ("1rem", "inherit", "var(--font-size--base)"):
            F.append(f"base.css: body {{ font-size: {fs.group(1).strip()} }} – the body text is 1rem (run scripts/rebase_rem.py)")
    if m and m.group(2) == "rem" and float(m.group(1)) == 1: ok.append(f"body text 1rem = {px if isinstance(px, (int, float)) else 16} px (root size on the platform)")


# ---------- container width (spec change 54), stretched links, media choice and documents (spec change 55) ----------
CONT_LEN_RE = re.compile(r"\s*\d*\.?\d+(px|rem)\s*")
CONTAINER_KEYS = ("width", "gutter", "gutter_tablet", "gutter_mobile")

def container_checks(st, F, W, ok):
    """stylesheet.json → container: the content width and the side space of .l-container in the design (spec change 54); the import sets
    --container-width (= width + 2 × gutter) and --container-gutter, also in the breakpoints of the platform."""
    sp = st.get("spacing")
    if isinstance(sp, dict) and "container" in sp:
        W.append("stylesheet.json → spacing.container is gone (spec change 54): give the width as stylesheet.json → container {\"width\", \"gutter\"} and drop spacing.container")
    c = st.get("container")
    if c is None:
        W.append("stylesheet.json → container is missing: the import keeps the platform's default container width – give the content width and the gutter of the design, e.g. {\"width\": \"73.412rem\", \"gutter\": \"1.176rem\"} (spec change 54)"); return
    if not isinstance(c, dict): F.append("stylesheet.json → container must be an object {\"width\", \"gutter\", \"gutter_tablet\"?, \"gutter_mobile\"?} (spec change 54)"); return
    for k in c:
        if k not in CONTAINER_KEYS: F.append(f"stylesheet.json → container.{k}: unknown key ({', '.join(CONTAINER_KEYS)})")
    for k in CONTAINER_KEYS:
        if k not in c:
            if k in ("width", "gutter"): F.append(f"stylesheet.json → container.{k} is missing (a length in px or rem; spec change 54)")
            continue
        if not (isinstance(c[k], str) and CONT_LEN_RE.fullmatch(c[k])): F.append(f"stylesheet.json → container.{k} = {c[k]!r}: a length in px or rem (rem = the body text), e.g. \"73.412rem\"")
    if all(isinstance(c.get(k), str) and CONT_LEN_RE.fullmatch(c[k]) for k in ("width", "gutter")):
        px = (st.get("scale") or {}).get("body", {}).get("size_px", 16) if isinstance((st.get("scale") or {}).get("body"), dict) else 16
        to_px = lambda v: float(re.sub(r"[a-z]+", "", v)) * (px if v.strip().endswith("rem") else 1)
        w, g = to_px(c["width"]), to_px(c["gutter"])
        if not 600 <= w <= 2400: W.append(f"stylesheet.json → container.width = {c['width']} ({w:.0f} px): the width of the content without the gutters – unusual (600–2400 px)")
        ok.append(f"container: content {c['width']} + gutter {c['gutter']} (--container-width {w + 2 * g:.0f} px)" + (f", tablet {c['gutter_tablet']}" if c.get("gutter_tablet") else "") + (f", mobile {c['gutter_mobile']}" if c.get("gutter_mobile") else ""))

# ---------- page background (spec change 61, Q71) ----------
PB_KEYS = ("color", "image", "repeat", "size", "position", "attachment")
PB_COLOR_RE = re.compile(r"var\(\s*--[\w-]+\s*\)|#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})|(?:rgba?|hsla?)\([^()]*\)|transparent", re.I)
PB_URL_RE = re.compile(r"url\(\s*(?:\"([^\"]*)\"|'([^']*)'|([^)\"']*))\s*\)", re.I)
PB_GRAD_RE = re.compile(r"(?:repeating-)?(?:linear|radial|conic)-gradient\(", re.I)

def _top_split(v, sep=","):
    """split on sep at depth 0, outside quotes"""
    out, d, q, cur = [], 0, None, ""
    for ch in v:
        if q:
            cur += ch
            if ch == q: q = None
            continue
        if ch in "\"'": q = ch
        elif ch == "(": d += 1
        elif ch == ")": d -= 1
        if ch == sep and d == 0: out.append(cur); cur = ""
        else: cur += ch
    out.append(cur)
    return [x.strip() for x in out]

def _norm_css(v):
    return re.sub(r"\s+", " ", re.sub(r"\s*([,()])\s*", r"\1", str(v))).strip().lower()

def page_background_checks(pkg, st, tokens_root, F, W, ok):
    """stylesheet.json → page_background (spec change 61): the platform colours the page with body { background: var(--color_body-bg) }
    (Tokens & Setup), which beats a body background in base.css; the import sets --color_body-bg to page_background.color and puts a CSS
    pattern (gradients and/or svg data URIs, max 4 KB) as background-image/-repeat/-size/-position/-attachment on body."""
    colors = {c.get("token") for c in (st.get("colors") or []) if isinstance(c, dict)}
    # the background of body/html in base.css (for the preview)
    base = BASE_CSS[0] or ""
    bcol, bimg = None, None
    for sels, decl in css_rules(re.sub(r":root\s*\{[^}]*\}", "", base)):
        if not any(s in ("body", "html") for s in sels): continue
        for k, v in decl.items():
            if k == "background":
                img = [l for l in _top_split(v) if PB_GRAD_RE.search(l) or PB_URL_RE.search(l)]
                if img: bimg = v
                cm = PB_COLOR_RE.findall(PB_URL_RE.sub("", re.sub(r"(?:repeating-)?(?:linear|radial|conic)-gradient\((?:[^()]|\([^()]*\))*\)", "", v)))
                if cm: bcol = cm[-1]
            elif k == "background-color": bcol = v
            elif k == "background-image" and v.strip().lower() != "none": bimg = v
    pb = st.get("page_background")
    if pb is None:
        if bcol or bimg:
            W.append(f"stylesheet.json → page_background is missing while base.css sets a background on body/html ({bcol or bimg}): the platform keeps its own page colour (--color_body-bg, usually white) – add \"page_background\": {{\"color\": \"{bcol if bcol and bcol.startswith('var(') else 'var(--<token>)'}\"}} (spec change 61)")
        return
    if not isinstance(pb, dict): F.append("stylesheet.json → page_background must be an object {\"color\", \"image\"?, \"repeat\"?, \"size\"?, \"position\"?, \"attachment\"?} (spec change 61)"); return
    for k in pb:
        if k not in PB_KEYS: F.append(f"stylesheet.json → page_background.{k}: unknown key ({', '.join(PB_KEYS)})")
    col = pb.get("color"); col_ok = False
    if col is None: F.append("stylesheet.json → page_background.color is missing (the background colour of the design, a token of colors[], also when it is white; spec change 61)")
    elif not (isinstance(col, str) and PB_COLOR_RE.fullmatch(col.strip())):
        F.append(f"stylesheet.json → page_background.color = {col!r}: a token var(--x) of colors[], #hex, rgb()/hsl() or transparent" + (" (write the token as var(--x))" if isinstance(col, str) and col.strip().startswith("--") else ""))
    else:
        t = re.match(r"var\(\s*(--[\w-]+)", col.strip())
        if t and t.group(1) not in colors: F.append(f"stylesheet.json → page_background.color: {t.group(1)} is not a token in stylesheet.json → colors[]")
        else: col_ok = True
        if not t: W.append(f"stylesheet.json → page_background.color = {col}: a fixed colour – prefer the token of colors[], so the page follows the palette")
    img = pb.get("image")
    n_layers, file_layer, design_layers = 0, False, []
    if img is not None:
        if not isinstance(img, str) or not img.strip(): F.append("stylesheet.json → page_background.image must be a non-empty CSS string (gradients and/or url(\"data:image/svg+xml,…\"))"); img = None
    if img is not None:
        size = len(img.encode("utf-8"))
        if size > 4096: F.append(f"stylesheet.json → page_background.image is {size / 1024:.1f} KB: max. 4 KB – simplify the pattern (fewer layers, a smaller svg tile)")
        outside = PB_URL_RE.sub("url()", img)
        for ch in ("#{", "{", "}", ";"):
            if ch in outside: F.append(f"stylesheet.json → page_background.image: '{ch}' outside url() is not allowed (the import writes the value into a CSS rule)"); break
        low = htmlmod.unescape(re.sub(r"%([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1), 16)), img)).lower()
        if re.search(r"<script|javascript:|\bon[a-z]+\s*=|<foreignobject|<iframe|<object|<embed", low): F.append("stylesheet.json → page_background.image: no script, on…= handlers, javascript: or embedded documents in the pattern")
        for layer in _top_split(img):
            if not layer: F.append("stylesheet.json → page_background.image: an empty layer (two commas)"); continue
            n_layers += 1
            if layer.lower() == "none": continue
            if PB_GRAD_RE.match(layer) and layer.endswith(")"):
                for tk in re.findall(r"var\(\s*(--[\w-]+)", layer):
                    if tk not in colors and tk not in tokens_root: F.append(f"stylesheet.json → page_background.image: {tk} is not a token of the package (colors[] / :root of base.css)")
                continue
            um = PB_URL_RE.fullmatch(layer)
            if um:
                u = next(x for x in um.groups() if x is not None).strip()
                if u.lower().startswith("data:image/svg+xml"):
                    if "var(" in u: W.append("stylesheet.json → page_background.image: var() inside an svg data URI does not work (an svg used as an image cannot see the page's CSS variables) – write the colour in the svg, e.g. %23efe6d6")
                    continue
                if u.lower().startswith("data:"): F.append(f"stylesheet.json → page_background.image: {u[:30]}… – only svg data URIs (data:image/svg+xml) and gradients; draw the pattern as svg or gradient"); continue
                file_layer = True
                if u.startswith("media:"): design_layers.append(u[6:]); continue
                F.append(f"stylesheet.json → page_background.image: url({u[:60]}) is a file path – a file behind the page is a design item of media.json (type \"design\") written as url(\"media:<id>\") (spec change 66)"); continue
            if layer.startswith("media:"):
                file_layer = True
                if n_layers > 1 or len(_top_split(img)) > 1: F.append(f"stylesheet.json → page_background.image: {layer} without url() only as the whole value; in layers write url(\"{layer}\") (spec change 66)")
                design_layers.append(layer[6:]); continue
            F.append(f"stylesheet.json → page_background.image: layer {layer[:60]!r} – only linear-/radial-/conic-gradient() (also repeating-) and url(\"data:image/svg+xml,…\")")
    media = {m.get("id"): m for m in MEDIA_L if isinstance(m, dict)}
    if len(design_layers) > 1: F.append(f"stylesheet.json → page_background.image: {len(design_layers)} files ({', '.join('media:' + x for x in design_layers)}) – max. one url(\"media:<id>\"), the other layers gradients or svg data URIs (spec change 66)")
    for d_ in design_layers:
        m_ = media.get(d_)
        if not m_: F.append(f"stylesheet.json → page_background.image: media:{d_} does not exist in media.json")
        elif m_.get("type") != "design": F.append(f"stylesheet.json → page_background.image: media:{d_} has type {m_.get('type')} – a file behind the page is a design file: media.json type \"design\" (the client replaces it in Design Files, not in the media library; spec change 66)")
    for k in ("repeat", "size", "position", "attachment"):
        if k not in pb: continue
        v = pb[k]
        if not (isinstance(v, str) and v.strip()) or re.search(r"[{};<>]", v): F.append(f"stylesheet.json → page_background.{k} = {v!r}: a plain CSS value of background-{k}"); continue
        if k == "attachment" and any(x.strip().lower() not in ("scroll", "fixed", "local") for x in v.split(",")): F.append(f"stylesheet.json → page_background.attachment = {v!r}: scroll, fixed or local")
        if k == "repeat" and any(x not in ("repeat", "repeat-x", "repeat-y", "no-repeat", "space", "round") for l in v.lower().split(",") for x in l.split()): F.append(f"stylesheet.json → page_background.repeat = {v!r}: repeat, repeat-x, repeat-y, no-repeat, space or round")
        if img is None: W.append(f"stylesheet.json → page_background.{k} without image has no effect")
    # same background as base.css (the preview)
    if col_ok and bcol:
        a, b = color_of(col, tokens_root), color_of(bcol, tokens_root)
        same = (a == b) if (a and b) else _norm_css(col) == _norm_css(bcol)
        if not same: W.append(f"stylesheet.json → page_background.color = {col} differs from the body/html background in base.css ({bcol}): the preview shows another colour than the site – make them the same (spec change 61 d)")
    elif col_ok and not bcol and (BASE_CSS[0] or ""):
        c = color_of(col, tokens_root)
        if not (c and c[:3] == (255, 255, 255)) and _norm_css(col) != "transparent":
            W.append(f"stylesheet.json → page_background.color = {col}, but base.css sets no background on body: the preview stays white – give body the same background (spec change 61 d)")
    if design_layers:
        if bimg and "media:" in bimg: W.append("base.css: body/html repeats the design file of page_background – leave it out of base.css: the import resolves media: in base.css too, so the photo would load twice (and background-attachment: fixed on body fails on iOS); the preview draws page_background itself (spec change 66)")
        att = str(pb.get("attachment") or "").lower()
        if "fixed" in att and not pb.get("size"): W.append("stylesheet.json → page_background: a fixed design file without size – a photo behind the page usually needs \"size\": \"cover\" (spec change 66)")
    elif isinstance(img, str) and not file_layer:
        if not bimg: W.append("stylesheet.json → page_background.image is set, but base.css has no background image on body: the preview misses the pattern – give body the same background-image (spec change 61 d)")
        elif _norm_css(img) not in _norm_css(bimg): W.append("stylesheet.json → page_background.image differs from the background image of body in base.css: the preview shows another pattern than the site – make them the same (spec change 61 d)")
    elif bimg and img is None:
        W.append(f"base.css: body/html has a background image ({bimg[:60]}…) but stylesheet.json → page_background has no image: the site will not show it – add it as page_background.image (spec change 61)")
    if col_ok:
        fx = " as a fixed layer (body::before)" if design_layers and "fixed" in str(pb.get("attachment") or "").lower() else ""
        ok.append(f"page background: {col}" + (f" + design file media:{design_layers[0]}{fx}" if design_layers else f" + pattern ({n_layers} layer{'s' if n_layers != 1 else ''}, {len(img.encode('utf-8'))} bytes)" if isinstance(img, str) else "") + " → --color_body-bg")

DYN_PSEUDO = re.compile(r"::?(after|before)\b|:(hover|focus|focus-visible|focus-within|active|visited|link|target)\b")

def _z_negative(v):
    m = re.match(r"\s*(-\d+)", (v or "").replace("!important", ""))
    return bool(m) and int(m.group(1)) < 0

def fixed_layer_checks(pkg, comps, st, F, W, ok):
    """Spec change 65 (Q74): no fixed, full-screen layer behind the page (position: fixed + a negative z-index) in a component:
    in the CMS view every component is its own stack, so such a layer lies over the content of the other components. The background
    of the whole page = stylesheet.json → page_background: a colour, a CSS pattern (spec change 61) or a design file (spec change 66;
    a photo with attachment fixed becomes a fixed layer body::before in the import). The header block with data-sm-layer="background"
    (65 b, a transitional form) lapses: a warning, replace it with a design item + page_background (Q76/Q78)."""
    marked = []
    for cid, c in comps.items():
        hp = os.path.join(pkg, "components", cid, "component.html"); cp = os.path.join(pkg, "components", cid, "component.css")
        if not os.path.exists(hp): continue
        soup = BeautifulSoup(open(hp, encoding="utf-8").read(), "html.parser")
        roots = soup.find_all(True, recursive=False)
        r = roots[0] if roots else None
        layers = []
        for el in soup.find_all(attrs={"data-sm-layer": True}):
            if el is r: continue
            v = el.get("data-sm-layer")
            if v != "background": F.append(f"component {cid}: data-sm-layer=\"{v}\" on <{el.name}> – \"top\" belongs on the root of a header (spec change 23)"); continue
            layers.append(el); marked.append(f"{cid}/{el.get('data-sm-block') or el.name}")
        if not os.path.exists(cp): continue
        for sels, decl in css_rules(open(cp, encoding="utf-8").read()):
            if decl.get("position", "").replace("!important", "").strip().lower() != "fixed" or not _z_negative(decl.get("z-index")): continue
            covered = False
            for sel in sels:
                try: hits = soup.select(sel)
                except Exception: hits = []
                if hits and all(any(h is l or l in h.parents for l in layers) for h in hits): covered = True
            if covered: continue
            W.append(f"component {cid}: {', '.join(sels)[:80]} is a fixed layer behind the page (position: fixed + z-index {decl.get('z-index')}) – in the CMS view every component is its own stack, so the layer lies over the other components. The background of the whole page belongs in stylesheet.json → page_background: a colour, a CSS pattern or a design file (media.json type \"design\"; a photo with attachment fixed, spec changes 61, 66)")
    bp = os.path.join(pkg, st.get("base_css") or "base.css")
    if os.path.exists(bp):
        for sels, decl in css_rules(open(bp, encoding="utf-8").read()):
            if decl.get("position", "").replace("!important", "").strip().lower() == "fixed" and _z_negative(decl.get("z-index")):
                W.append(f"base.css: {', '.join(sels)[:80]} is a fixed layer behind the page (position: fixed + z-index {decl.get('z-index')}) – it lies over the other components in the CMS view; use stylesheet.json → page_background (a photo: a design file with attachment fixed, spec change 66)")
    if marked:
        W.append(f"page background block with data-sm-layer=\"background\" ({', '.join(marked)}): a photo behind the whole page is now a design file – media.json type \"design\" + stylesheet.json → page_background (image \"media:<id>\", size cover, attachment fixed, color = the colour of the photo); remove the block and its image field (spec change 66; 65 b lapses)")
        pb = st.get("page_background")
        if isinstance(pb, dict) and pb.get("image"): W.append("page background block with data-sm-layer=\"background\" next to stylesheet.json → page_background.image: the import shows both (message in Checks) – remove the block (spec change 66)")

SVG_BAD_RE = re.compile(r"<script|\bon[a-z]+\s*=|<foreignobject|<!doctype|<!entity|javascript:|<iframe|<object|<embed", re.I)
SVG_EXT_RE = re.compile(r"""(?:href|src)\s*=\s*["']\s*(?:https?:|//|data:(?!image/))|url\(\s*["']?\s*(?:https?:|//)|@import""", re.I)
MEDIA_REF_RE = re.compile(r"media:([A-Za-z0-9._/-]*[A-Za-z0-9_-])")

def design_name(m):
    """the name of a design file in the platform: seo_name, otherwise the file name, cleaned to a-z A-Z 0-9 - _ (+ the extension)"""
    import unicodedata
    base = m.get("seo_name") or os.path.splitext(os.path.basename(str(m.get("file") or "")))[0]
    base = unicodedata.normalize("NFKD", str(base)).encode("ascii", "ignore").decode()
    base = re.sub(r"[^A-Za-z0-9_-]+", "", re.sub(r"\s+", "-", base.strip()))
    return base

def design_checks(pkg, st, media_l, F, W, ok):
    """Design files (spec change 66, Q78): media.json items with type "design" become files of Design > Design Files (the design that
    the client does not manage in the CMS: backgrounds, patterns, textures, decorative images), all of them, also when unused.
    Only file (from the package, folder design/), never url; jpg, jpeg, png, gif, webp, avif, svg; max 5 MB and 6000 px per side;
    an svg without script, on…=, foreignObject, external references, DOCTYPE/ENTITY. media:<id> of a design item only in
    stylesheet.json → page_background.image and in base.css (url("media:<id>")); not in component.css (inline in the CMS view:
    phase 3), fields, rich text or any other JSON. media: of another type in base.css or page_background = error."""
    items = [m for m in media_l if isinstance(m, dict) and m.get("type") == "design"]
    media = {m.get("id"): m for m in media_l if isinstance(m, dict)}
    designs = {m.get("id") for m in items}
    names, total = {}, 0
    for m in items:
        mid = m.get("id"); w = f"design file {mid}"
        if not mid: F.append("media.json: a design item without id"); continue
        f_ = m.get("file")
        if m.get("url"): F.append(f"{w}: url – a design file comes from the package (file), the import does not download it: download it, check it and deliver it as file in design/ (spec change 66)")
        if not f_:
            if not m.get("url"): F.append(f"{w}: file is missing (a design file is a file of the package, e.g. design/<name>.webp)")
            continue
        fp = os.path.join(pkg, f_)
        if not os.path.isfile(fp): F.append(f"{w}: file missing: {f_}"); continue
        if not str(f_).startswith("design/"): W.append(f"{w}: {f_} – design files belong in the folder design/ (recommended, spec change 66)")
        for k in ("album", "alt", "description"):
            if k in m: W.append(f"{w}: '{k}' is ignored – a design file has no album, alt or description (decoration; spec change 66)")
        if m.get("origin") not in ("original", "generated", "client"): F.append(f"{w}: origin must be original, generated or client")
        ext = os.path.splitext(f_)[1].lstrip(".").lower()
        if ext not in TYPE_EXT["design"]: F.append(f"{w}: format {ext} – design files: {', '.join(sorted(TYPE_EXT['design']))}"); continue
        fmt = str(m.get("format") or ext).lower()
        if fmt != ext and {fmt, ext} != {"jpg", "jpeg"}: W.append(f"{w}: format {fmt} in media.json, the file is .{ext}")
        size = os.path.getsize(fp); total += size
        if size > DESIGN_MAX_BYTES: F.append(f"{w}: {size / 1e6:.1f} MB – max. 5 MB (Design Files); make it smaller (webp/avif, max. ±2560 px)")
        elif size > DESIGN_HEAVY: W.append(f"{w}: {size / 1e6:.1f} MB – a design file loads on every page: aim for well under 1 MB (webp/avif, ±1920–2560 px for a photo behind the page)")
        if ext == "svg":
            txt = open(fp, encoding="utf-8", errors="replace").read()
            bad = SVG_BAD_RE.search(txt)
            if bad: F.append(f"{w}: the svg holds {bad.group(0)!r} – no script, on…= handlers, javascript:, foreignObject, DOCTYPE/ENTITY or embedded documents (the import sanitises, but the design must not depend on it)")
            ext_ref = SVG_EXT_RE.search(txt)
            if ext_ref: F.append(f"{w}: the svg refers to something outside the file ({ext_ref.group(0)[:40]!r}) – an svg used as a background cannot load it; embed it or leave it out")
        else:
            wh = None
            if Image:
                try:
                    with Image.open(fp) as im: wh = im.size
                except Exception as e:
                    if ext != "avif": F.append(f"{w}: image cannot be read: {e}")
            if wh:
                if max(wh) > DESIGN_MAX_SIDE: F.append(f"{w}: {wh[0]}×{wh[1]} px – max. {DESIGN_MAX_SIDE} px per side (Design Files)")
                if (m.get("width"), m.get("height")) != wh: W.append(f"{w}: width/height {m.get('width')}×{m.get('height')} in media.json, the file is {wh[0]}×{wh[1]}")
        n = design_name(m)
        if not n: F.append(f"{w}: no usable name (seo_name or file name with a-z A-Z 0-9 - _)")
        else:
            key = f"{n}.{ext}".lower()
            if key in names: W.append(f"{w}: same name in Design Files as {names[key]} ({n}.{ext}) – the import gives the second one another name (-2); give each design file its own seo_name")
            names.setdefault(key, mid)
    # where media: of a design item may stand
    used = {}
    def use(d, where): used.setdefault(d, []).append(where)
    pb = st.get("page_background") if isinstance(st.get("page_background"), dict) else {}
    for d in MEDIA_REF_RE.findall(str(pb.get("image") or "")):
        if d in designs: use(d, "page_background")
    st_rest = json.dumps({k: v for k, v in st.items() if k != "page_background"}, ensure_ascii=False) + json.dumps({k: v for k, v in pb.items() if k != "image"}, ensure_ascii=False)
    for d in sorted(set(MEDIA_REF_RE.findall(st_rest)) & designs): F.append(f"stylesheet.json: media:{d} (design file) outside page_background.image – only there and in base.css (spec change 66)")
    bp = os.path.join(pkg, st.get("base_css") or "base.css")
    base = open(bp, encoding="utf-8").read() if os.path.exists(bp) else ""
    bare = set(MEDIA_REF_RE.findall(PB_URL_RE.sub("", base)))   # media: outside url()
    for d in sorted(set(MEDIA_REF_RE.findall(base))):
        if d not in media: F.append(f"base.css: media:{d} does not exist in media.json"); continue
        if d not in designs: F.append(f"base.css: media:{d} has type {media[d].get('type')} – in base.css only design files (media.json type \"design\"); an image of the content is a field (spec change 66)"); continue
        if d in bare: F.append(f"base.css: media:{d} outside url() – write url(\"media:{d}\") (the import replaces it with the URL of the design file)"); continue
        use(d, "base.css")
    # a custom property of base.css with a design file, used in a component (= the file in component.css: phase 3)
    props = {n_ for n_, v_ in re.findall(r"(--[\w-]+)\s*:\s*([^;{}]*)", base) if any(x in designs for x in MEDIA_REF_RE.findall(v_))}
    # everywhere else: component files, base.js, pages, collections, sm-package.json
    others = []
    for root, dirs, files in os.walk(pkg):
        rel_root = os.path.relpath(root, pkg).replace(os.sep, "/")
        if rel_root.split("/")[0] in ("preview", "effects"): continue
        for fn in files:
            rel = (fn if rel_root == "." else f"{rel_root}/{fn}")
            if rel in ("media.json", "stylesheet.json", st.get("base_css") or "base.css", "report.md", "design-log.md") or not fn.endswith((".json", ".jsonl", ".html", ".css", ".js")): continue
            txt = open(os.path.join(root, fn), encoding="utf-8", errors="replace").read()
            for d in sorted(set(MEDIA_REF_RE.findall(txt)) & designs): others.append(f"{rel}: media:{d}")
            if props and rel.startswith("components/") and fn in ("component.css", "component.html"):
                for pr in sorted(props):
                    if re.search(r"var\(\s*" + re.escape(pr) + r"(?![\w-])", txt): others.append(f"{rel}: var({pr}) (a design file from base.css)")
    for o in others: F.append(f"{o} – a design file only in stylesheet.json → page_background.image and base.css; not in component.css (the CMS view has the component CSS inline: phase 3), fields, rich text or other values – a decorative image of a component stays an image field or an svg data URI for now (spec change 66)")
    for d in sorted(designs - set(used)): W.append(f"design file {d}: not used in page_background or base.css – it still becomes a design file (Design > Design Files)")
    if items: ok.append(f"{len(items)} design file{'s' if len(items) != 1 else ''} ({total / 1e6:.2f} MB): " + ", ".join(f"{d} → {', '.join(sorted(set(u)))}" for d, u in sorted(used.items())) + (f"; unused {len(designs - set(used))}" if designs - set(used) else ""))

def _select(soup, sel):
    try: return soup.select(DYN_PSEUDO.sub("", sel).strip() or "*")
    except Exception: return []

def stretched_link_checks(where, soup, css, base, W):
    """A link in a heading that covers its card with ::after/::before {position:absolute; inset:0} needs position:static on the heading:
    the global stylesheet sets body h1…h6 {position:relative}, so the link would only cover the heading (spec change 55 b)."""
    rules = list(css_rules(base)) + list(css_rules(css))
    static = {id(e) for sl, d in rules if d.get("position", "").split()[:1] == ["static"] for x in sl for e in _select(soup, x)}
    done = set()
    for sl, d in css_rules(css):
        if d.get("position", "").split()[:1] != ["absolute"]: continue
        cover = "inset" in d or all(k in d for k in ("top", "left", "right", "bottom")) or all(k in d for k in ("top", "left", "width", "height"))
        if not cover: continue
        for x in sl:
            if not re.search(r"::?(after|before)\s*$", x): continue
            for a in _select(soup, x):
                if a.name != "a": continue
                h = a.find_parent(re.compile(r"^h[1-6]$"))
                if h is None or id(h) in static or (x, h.name) in done: continue
                done.add((x, h.name))
                W.append(f"{where}: {x} stretches the link over its card, but the {h.name} around it has no position:static – the platform sets "
                         f"body h1…h6 {{position:relative}}, so the link covers only the heading; add position:static to the heading (spec change 55 b)")

def media_choice_checks(where, soup, W):
    """An image field and a video field side by side both render (also empty): a choice between media types is a repeater with
    data-sm-max="1" and one item type per option (spec change 55 a)."""
    for v in soup.find_all("video", attrs={"data-sm-field": True}):
        box = v.find_parent(attrs={"data-sm-item": True}) or v.find_parent(attrs={"data-sm-block": True})
        if box is None: continue
        own = lambda e: (e.find_parent(attrs={"data-sm-item": True}) or e.find_parent(attrs={"data-sm-block": True})) is box
        imgs = [i for i in box.find_all("img", attrs={"data-sm-field": True}) if own(i)]
        if imgs:
            W.append(f"{where}: image field '{imgs[0]['data-sm-field']}' and video field '{v['data-sm-field']}' in the same block – both render, also when one is empty. "
                     f"If the client chooses one: a repeater with data-sm-max=\"1\" and the item types image / video (spec change 55 a); a poster or fallback of the video may stay")

DOC_URL_RE = re.compile(r"https?://[^\s\"'<>()]+?\.(?:pdf|docx?|xlsx?|pptx?)(?=[?#\"'\s<>)]|$)", re.I)

def document_link_checks(pkg, media_l, W, ok):
    """Documents (pdf, docx, xlsx, pptx) of the old site go into the package as media type 'file' (files/), the link is media:<id> (spec change 55 c)."""
    files = glob.glob(os.path.join(pkg, "components", "*", "component.html")) + glob.glob(os.path.join(pkg, "components", "*", "component.json")) + \
            page_jsons(pkg)
    for p in sorted(files):
        t = open(p, encoding="utf-8").read(); hits = sorted({m.group(0) for m in DOC_URL_RE.finditer(t)})
        if hits:
            rel = os.path.relpath(p, pkg).replace(os.sep, "/")
            W.append(f"{rel}: {len(hits)} link(s) to a document on another site ({hits[0][:80]}{' …' if len(hits) > 1 else ''}) – put the document in the package "
                     f"(media.json type \"file\", file: files/<name>.pdf) and link it as media:<id> (spec change 55 c): the old site goes away")
    docs = [m for m in media_l if isinstance(m, dict) and m.get("type") == "file"]
    if docs: ok.append(f"documents: {len(docs)} in files/ (links media:<id>)")

SVG_CASE = ("viewBox", "preserveAspectRatio", "gradientUnits", "gradientTransform", "patternUnits", "patternTransform", "clipPathUnits",
            "maskUnits", "maskContentUnits", "markerWidth", "markerHeight", "refX", "refY", "stdDeviation", "textLength", "pathLength", "spreadMethod")

def svg_case_checks(pkg, F):
    """svg values in component.json and pages/*.json keep the camelCase attributes of SVG (viewBox, not viewbox): an HTML parser lowercases
    them, an XML parser (the icon library) does not read the lowercase name. extract_fields.py writes them right."""
    files = glob.glob(os.path.join(pkg, "components", "*", "component.json")) + page_jsons(pkg)
    for p in files:
        t = open(p, encoding="utf-8").read()
        bad = [a for a in SVG_CASE if re.search(r"<[a-zA-Z][^<>]*?\s" + a.lower() + r"\s*=", t)]   # case-sensitive: only the lowercase spelling
        if bad: F.append(f"{os.path.relpath(p, pkg)}: svg attribute(s) in lowercase ({', '.join(a.lower() for a in bad)}) – write {', '.join(bad)} (run extract_fields.py again)")

def button_buttons_checks(st, sm_ver, known, comps_dark_types, tokens_root, F, W):
    """stylesheet.json → buttons[]: type (primary/secondary/text) instead of class; background, color, hover {background, color} for the light
    theme, optional dark {background, color, hover}; the import writes the button variables from them without AI."""
    btns = st.get("buttons")
    if not isinstance(btns, list): F.append("stylesheet.json: buttons must be a list"); return
    seen = {}
    tok_ok = lambda v: isinstance(v, str) and (re.fullmatch(r"var\(\s*--[\w-]+\s*(,[^)]*)?\)|#[0-9a-fA-F]{3,8}|transparent|currentColor|(?:rgba?|hsla?)\([^)]*\)", v.strip()) is not None)
    def val(where, k, v, need=True):
        if v is None:
            if need: F.append(f"stylesheet.json buttons {where}: '{k}' is missing")
            return
        if not tok_ok(v): F.append(f"stylesheet.json buttons {where}.{k} = {v!r}: a token (var(--x)), #hex, rgb()/rgba()/hsl()/hsla(), transparent or currentColor (no free text: the import translates the value)")
        else:
            for t in re.findall(r"var\(\s*(--[\w-]+)", v):
                if tokens_root and t not in tokens_root: W.append(f"stylesheet.json buttons {where}.{k}: {t} is not a token in :root of base.css")
    def hov(where, h):
        if not isinstance(h, dict): F.append(f"stylesheet.json buttons {where}.hover must be an object {{background, color}} (not text)"); return
        for k in h:
            if k not in ("background", "color"): F.append(f"stylesheet.json buttons {where}.hover.{k} (only background and color; motion goes in base.css)")
        val(where, "hover.background", h.get("background")); val(where, "hover.color", h.get("color"))
    for i, b in enumerate(btns):
        if not isinstance(b, dict): F.append(f"stylesheet.json buttons[{i}] must be an object"); continue
        t = b.get("type"); where = f"[{i}] {t or '?'}"
        if "class" in b: F.append(f"stylesheet.json buttons[{i}] ({b.get('name', '?')}): 'class' is gone (spec change 39) – the button is .c-btn with data-button-type; use 'type' (primary, secondary or text)"); 
        if not t:
            if "class" not in b: F.append(f"stylesheet.json buttons[{i}] ({b.get('name', '?')}): 'type' is missing (primary, secondary or text)")
            continue
        if t in BTN_GROUP: F.append(f"stylesheet.json buttons{where}: {t} is a group type of the platform (contact/social/sitemap/cart are styled by the platform) – not in buttons[]"); continue
        if not isinstance(t, str) or not BTN_TYPE_RE.fullmatch(t): F.append(f"stylesheet.json buttons{where}: type must be primary, secondary, text or an own name (a-z, 0-9, - and _), e.g. \"light\" (spec change 59)"); continue
        if t in seen: F.append(f"stylesheet.json buttons: type {t} twice (one item per type)"); continue
        seen[t] = b
        val(where, "color", b.get("color")); val(where, "background", b.get("background"), need=t != "text")
        button_box_checks(where, b, tok_ok, F, W)
        hov(where, b.get("hover")) if "hover" in b else F.append(f"stylesheet.json buttons{where}: 'hover' {{background, color}} is missing")
        d = b.get("dark")
        if d is not None:
            if not isinstance(d, dict): F.append(f"stylesheet.json buttons{where}.dark must be an object {{background, color, hover}}")
            else:
                for k in d:
                    if k not in ("background", "color", "hover"): F.append(f"stylesheet.json buttons{where}.dark.{k} (only background, color, hover)")
                val(where + ".dark", "color", d.get("color")); val(where + ".dark", "background", d.get("background"), need=t != "text")
                hov(where + ".dark", d.get("hover")) if "hover" in d else F.append(f"stylesheet.json buttons{where}.dark: 'hover' is missing")
    if seen and not any(isinstance(b.get("font"), str) and re.search(r"/\s*\.?\d", b["font"]) for b in seen.values()):
        W.append("stylesheet.json buttons: no line-height in any 'font' (e.g. \"600 16px/1.2 var(--sans)\") – the import takes the line-height of the buttons from buttons[].font (a type without font gets the one of the first type with a font); without it the platform default is used and the buttons get another height (spec change 59 d)")
    for t in sorted(comps_dark_types):
        if t in seen and "dark" not in seen[t]: W.append(f"stylesheet.json buttons: type {t} is used on a dark surface (data-theme=\"dark\") but has no 'dark' variant – the platform default is used there")

BTN_LOOK = ("color", "background", "font", "text-", "letter-spacing", "line-height", "padding", "border", "opacity", "fill", "stroke", "box-shadow", "outline", "-webkit-text")

def _el_name(e):
    return e.name + "".join("." + c for c in e.get("class", []))

def button_selector_checks(cid, soup, css, F, W):
    """spec change 67 (Q79 a): a selector of a component on li, span, a … never reaches a platform button or its label.
    The buttons sit in ul.c-btn-group > li.c-btn-item > a.c-btn > span.c-btn__label (wijziging 45), so a rule such as
    '[data-sm-comp=x] li span { color }' also colours the label of a button. A rule that names c-btn itself is checked elsewhere."""
    btn_ids, wrap_ids = {}, {}
    for b in soup.select(".c-btn"):
        btn_ids[id(b)] = b
        for d in b.find_all(True): btn_ids[id(d)] = d
    for w in soup.select(".c-btn-group, .c-btn-item"):
        if id(w) not in btn_ids: wrap_ids[id(w)] = w
    if not btn_ids: return
    props = {}   # the same selector in several rules (e.g. in a media query) counts together
    for sels, decl in css_rules(css):
        for sel in sels: props.setdefault(sel, {}).update(decl)
    done = set()
    for sel, decl in props.items():
        if "c-btn" in sel or sel in done: continue
        q = re.sub(r"::?(before|after|placeholder|marker|selection|first-line|first-letter)\b", "", sel)
        q = re.sub(r":(hover|focus-visible|focus-within|focus|active|visited|link)\b", "", q).strip()
        if not q: continue
        try: els = soup.select(q)
        except Exception: continue
        hb = [e for e in els if id(e) in btn_ids]; hw = [e for e in els if id(e) in wrap_ids]
        lc = re.sub(r":(not|is|where|has)\(.*?\)", "", last_compound(q))
        if re.search(r"[.\[#]", lc) or all(k.startswith(("margin", "gap", "row-gap", "column-gap", "list-style", "z-index")) or (k == "position" and decl[k] == "relative") for k in decl):
            hw = []   # the group/item named by an own class (spacing of the row), or only spacing/list-style/position: relative: intended
        if not (hb or hw): continue
        done.add(sel)
        if hb:
            what = _el_name(hb[0]) + ("" if "c-btn" in " ".join(hb[0].get("class", [])) and hb[0].name == "a" else " in a.c-btn")
            look = sorted(k for k in decl if k.startswith(BTN_LOOK))
            msg = (f"component {cid}: {sel} also hits {what} of a button" + (f" and sets {', '.join(look)}" if look else "") +
                   " – a selector of a component on li, span, a … never reaches a .c-btn or its label: narrow it (an own class on the own elements,"
                   " a child combinator, or :not(.c-btn__label)); the look of a button comes from stylesheet.json → buttons[] (spec change 67)")
            (F if look else W).append(msg)
        else:
            W.append(f"component {cid}: {sel} also hits {_el_name(hw[0])} (the button row) – narrow it to the own elements (an own class, a child combinator)"
                     " so the rule does not change the platform button group; spacing for the row goes on a rule that names .c-btn-group (spec change 67)")

def _contrast(a, b):
    la, lb = luminance(a), luminance(b)
    return (max(la, lb) + .05) / (min(la, lb) + .05)

def _over(c, under):
    a = c[3]
    return (c[0] * a + under[0] * (1 - a), c[1] * a + under[1] * (1 - a), c[2] * a + under[2] * (1 - a), 1)

def button_contrast_checks(st, tokens_root, F, W, ok):
    """spec change 67 (Q79 b): every type of buttons[] is readable in both themes – the platform also shows the buttons in zones of the
    other theme (e.g. its cookie modal with data-theme="light" on a dark site). Light = the top-level colours against the light background,
    dark = 'dark' (or, without it, the same colours: the import uses them in dark zones) against the dark background; normal and hover.
    The background of a theme = editor_defaults.<theme>.background, else colors[].surface, else white / near-black.
    Below 3:1 = error (unreadable), below 4.5:1 = warning (WCAG AA for the label of a button)."""
    btns = [b for b in st.get("buttons") or [] if isinstance(b, dict) and isinstance(b.get("type"), str) and b["type"] not in BTN_GROUP]
    if not btns: return
    toks = {c["token"]: str(c["value"]) for c in st.get("colors") or [] if isinstance(c, dict) and c.get("token") and c.get("value")}
    toks.update(tokens_root or {})
    ed = st.get("editor_defaults") if isinstance(st.get("editor_defaults"), dict) else {}
    surf = {}
    for c in st.get("colors") or []:
        if isinstance(c, dict) and c.get("token"):
            for th in (c.get("surface") if isinstance(c.get("surface"), list) else [c.get("surface")]):
                if th in ("light", "dark"): surf.setdefault(th, c["token"])
    def col(v):
        if not isinstance(v, str): return None
        if v.strip().lower() == "transparent": return (0, 0, 0, 0)
        if "currentcolor" in v.lower(): return None
        return color_of(v, toks)
    def theme_bg(th):
        t = (ed.get(th) or {}).get("background") if isinstance(ed.get(th), dict) else None
        t = t or surf.get(th)
        c = color_of(f"var({t})" if t and t.startswith("--") else t, toks) if t else None
        if c is None: return ((255, 255, 255, 1) if th == "light" else (20, 20, 20, 1)), "white" if th == "light" else "near-black"
        return _over(c, (255, 255, 255, 1)), t
    bad = 0
    for b in btns:
        t = b["type"]
        for th in ("light", "dark"):
            under, uname = theme_bg(th)
            src = b if th == "light" else (b["dark"] if isinstance(b.get("dark"), dict) else b)
            note = "" if th == "light" or isinstance(b.get("dark"), dict) else " (no 'dark' variant: the import uses the light colours there)"
            for state, pair in (("", src), (" hover", src.get("hover"))):
                if not isinstance(pair, dict): continue
                fgv, bgv = pair.get("color"), pair.get("background", "transparent" if t == "text" else None)
                fg, bg = col(fgv), col(bgv)
                if fg is None or bg is None: continue
                bgs = _over(bg, under); fgs = _over(fg, bgs); r = _contrast(fgs, bgs)
                where = f"stylesheet.json buttons {t}{'.dark' if th == 'dark' and src is not b else ''}{state.replace(' ', '.')}"
                desc = f"text {fgv} on {bgv}" + (f" (= the {th} background {uname})" if bg[3] < 1 else "")
                if r < 3:
                    bad += 1
                    F.append(f"{where}: {desc} in the {th} theme = contrast {r:.1f}:1{note} – unreadable; every button type must be readable in both themes "
                             f"(the platform also shows it in zones of the other theme, e.g. its cookie modal with data-theme=\"light\"): give the type colours for the {th} theme (spec change 67)")
                elif r < 4.5:
                    bad += 1
                    W.append(f"{where}: {desc} in the {th} theme = contrast {r:.1f}:1{note} – below 4.5:1 (WCAG AA for the label of a button; spec change 67)")
    if not bad: ok.append(f"button contrast: {len(btns)} types readable in the light and the dark theme, also on hover (≥ 4.5:1)")

def platform_checks(pkg, sm, st, comps, tokens_root, F, W, ok):
    ver = sm.get("platform_classes")
    if ver is None: F.append("sm-package.json lacks 'platform_classes' (e.g. \"0.5\": the boilerplate version whose classes the components use; spec change 39)"); contract = None
    elif not isinstance(ver, str): F.append("sm-package.json → platform_classes must be a string, e.g. \"0.5\""); contract = None
    else:
        contract = load_contract(ver)
        if contract is None: W.append(f"platform_classes {ver!r}: this skill has no contract for that boilerplate version (references/platform-classes/v{ver}/) – the class checks are skipped")
    classes = set(contract["classes"]) if contract else set()
    btn_types = set(contract["attrs"].get("data-button-type", [])) if contract else set()
    base = open(os.path.join(pkg, st.get("base_css") or "base.css"), encoding="utf-8").read() if os.path.exists(os.path.join(pkg, st.get("base_css") or "base.css")) else ""
    dark_types, n_btn, n_cont = set(), 0, 0
    used_types = {}   # button type → components that use it (data-button-type, options of a button type field)
    st_types = {b.get("type") for b in st.get("buttons") if isinstance(b, dict) and b.get("type")} if isinstance(st.get("buttons"), list) else None
    def walk_btn_opts(x):
        if isinstance(x, dict):
            if x.get("target") == "attr:data-button-type" and isinstance(x.get("options"), list):
                for o in x["options"]: yield o.get("value") if isinstance(o, dict) else o
            for v in x.values(): yield from walk_btn_opts(v)
        elif isinstance(x, list):
            for v in x: yield from walk_btn_opts(v)
    def own_btn(tokens): return sorted({t for t in tokens if OWN_BTN_RE.search(t) and not t.startswith("c-btn")})
    def prefix_check(where, toks, defined):
        for t in sorted(toks):
            if not t.startswith(PLATFORM_PREFIX) or t.startswith(MENU_PREFIX): continue
            if PLATFORM_INTERNAL.match(t): W.append(f"{where}: class {t} is platform-internal – never use it in a component")
            elif t in LEGACY_BTN: W.append(f"{where}: class {t} is the old button element of the theme – use .c-btn")
            elif contract and t not in classes:
                W.append(f"{where}: class {t} " + ("is defined here but " if defined else "") + f"is not in the platform classes v{ver} – the prefixes c-, l-, u-, s- belong to the platform: use an own name")
    # base.css
    if base and contract:
        sels = [s for ss, _ in css_rules(base) for s in ss]
        prefix_check("base.css", {c for s in sels for c in re.findall(r"\.([\w-]+)", s)}, True)
        for x in sorted({c for s in sels for c in re.findall(r"\.([\w-]+)", s)} & set(own_btn({c for s in sels for c in re.findall(r"\.([\w-]+)", s)}))):
            W.append(f"base.css: own button class .{x} – buttons are .c-btn with data-button-type; the look comes from stylesheet.json → buttons[] (a look the platform lacks: an own type in buttons[], spec change 59)")
        for sl, decl in css_rules(base):
            for s in sl:
                lc = last_compound(s)
                if has_class(lc, "c-btn"):
                    bad = [k for k in decl if k in BTN_PROPS or k.startswith("padding") or k == "border-radius" or k in BTN_BORDER]
                    if bad: W.append(f"base.css: {s} sets {', '.join(sorted(bad))} – the platform button sets background, colour, border and padding with !important, so this loses (a real CSS border does stay and adds to the height); the look of every type, also an own one, comes from stylesheet.json → buttons[] (spec change 59); base.css only adds motion (transform, transition)")
        for x in own_container_rules(base): W.append(f"base.css: {x} builds an own container (max-width/width + auto margin) – use .l-container / .l-container-fluid / .l-container-full")
        for x, pr in content_gap_rules(base): F.append(f"base.css: {x} sets {'/'.join(pr)} on .l-content-container – " + GAP_MSG)
    if re.search(r"data-button-mode", base): F.append("base.css: data-button-mode does not exist (not in version 1, no CSS in v0.5)")
    for cid, c in comps.items():
        cdir = os.path.join(pkg, "components", cid)
        hp = os.path.join(cdir, "component.html"); cp = os.path.join(cdir, (c.get("files") or {}).get("css", "component.css"))
        if not os.path.exists(hp): continue
        h = open(hp, encoding="utf-8").read(); css = open(cp, encoding="utf-8").read() if os.path.exists(cp) else ""
        soup = BeautifulSoup(h, "html.parser"); root = soup.find(True)
        for el in soup.find_all(attrs={"data-sm-option-attr": "data-button-type"}):
            for o in el.get("data-sm-options", "").split("|"):
                if o: used_types.setdefault(o, set()).add(cid)
        for o in walk_btn_opts(c):
            if isinstance(o, str) and o: used_types.setdefault(o, set()).add(cid)
        if re.search(r"data-button-mode", h + css): F.append(f"component {cid}: data-button-mode does not exist (not in version 1, no CSS in v0.5) – remove it; the button follows the closest data-theme")
        toks = {t for el in soup.find_all(True) for t in el.get("class", [])}
        if contract:
            prefix_check(f"component {cid}", toks, False)
            csel = [s for ss, _ in css_rules(css) for s in ss]
            prefix_check(f"component {cid} (component.css)", {x for s in csel for x in re.findall(r"\.([\w-]+)", s)} - toks - classes, True)
        own = own_btn({t for el in soup.find_all(["a", "button"]) for t in el.get("class", [])})
        owncss = own_btn({x for s in [s for ss, _ in css_rules(css) for s in ss] for x in re.findall(r"\.([\w-]+)", s)})
        if own or owncss: W.append(f"component {cid}: own button class {', '.join('.' + x for x in sorted(set(own) | set(owncss)))} – a button is <a class=\"c-btn\" data-button-type=\"primary|secondary|text\"> in ul.c-btn-group > li.c-btn-item (references/platform-classes)")
        for x in own_container_rules(css): W.append(f"component {cid}: {x} builds an own container (max-width/width + auto margin) – use .l-container / .l-container-fluid / .l-container-full (a repeating or special layout may stay an own CSS grid, an own container may not)")
        for x, pr in content_gap_rules(css): F.append(f"component {cid}: {x} sets {'/'.join(pr)} on .l-content-container – " + GAP_MSG)
        icon_field_checks(f"component {cid}", soup, css, F, W, ICON_KINDS)
        stretched_link_checks(f"component {cid}", soup, css, base, W)
        media_choice_checks(f"component {cid}", soup, W)
        if contract and not soup.select(".l-container, .l-container-fluid, .l-container-full"):
            W.append(f"component {cid}: no .l-container / .l-container-fluid / .l-container-full – a section sits in a platform container (spec change 39)")
        elif soup.select(".l-container, .l-container-fluid, .l-container-full"): n_cont += 1
        for el in soup.select("[class~=l-grid-area]"):
            if el.find_parent(attrs={"data-sm-repeater": True}) or el.has_attr("data-sm-item"): W.append(f"component {cid}: .l-grid-area in a repeater – the inline column width would be the same in every row (wijziging 32); use an own CSS grid for repeating items")
        # component CSS may not restyle .c-btn
        for sl, decl in css_rules(css):
            for s in sl:
                lc = re.sub(r":not\([^)]*\)", "", last_compound(s))   # a.not(.c-btn) is not a rule on a button
                if not has_class(lc, "c-btn"): continue
                hov_ = re.search(r":(hover|focus|focus-visible|active)\b", lc)
                bad = [k for k in decl if k in BTN_PROPS or k.startswith("padding") or k == "border-radius" or k.startswith("border-") and k.endswith("radius")]
                if hov_: F.append(f"component {cid}: {s} – hover/focus of .c-btn comes from the global stylesheet (stylesheet.json → buttons[] hover); motion goes in base.css")
                elif bad: F.append(f"component {cid}: {s} sets {', '.join(sorted(bad))} on .c-btn – a component never sets background, color, padding or border-radius of a platform button (stylesheet.json → buttons[]; a new look: an own type in buttons[], spec change 59)")
        button_selector_checks(cid, soup, css, F, W)
        # buttons in the HTML
        for el in soup.find_all(class_="c-btn"):
            rt_ = el.find_parent(attrs={"data-sm-field": True})
            if rt_ is not None and rt_.name == "div" and not el.has_attr("data-sm-field"): continue   # a button row inside rich text (spec change 63): checked with the value
            n_btn += 1; t = el.get("data-button-type")
            submit = el.name == "button" and (el.get("type") == "submit" or el.has_attr("data-form-submit"))
            loadmore = el.has_attr("data-sm-load-more")   # a load-more button (spec change 58): one text field on the button itself
            submit = submit or loadmore
            if el.has_attr("data-button-mode"): pass   # reported above
            if not t: W.append(f"component {cid}: .c-btn without data-button-type (primary, secondary or text)")
            else:
                used_types.setdefault(t, set()).add(cid)
                if t in BTN_GROUP and c.get("type") not in ("header", "footer"): W.append(f"component {cid}: data-button-type=\"{t}\" is for header and footer groups only – use primary, secondary or text")
                if t not in BTN_GROUP and (el.find_parent(attrs={"data-theme": "dark"}) is not None or (root is not None and root.get("data-theme") == "dark")): dark_types.add(t)
            ip = el.get("data-icon-position")
            if ip is not None and ip not in ("leading", "trailing"): F.append(f"component {cid}: data-icon-position=\"{ip}\" (leading or trailing)")
            if ip and not el.find(class_="c-btn__icon"): W.append(f"component {cid}: data-icon-position without a .c-btn__icon")
            if not submit:
                li = el.parent; ul = li.parent if li is not None else None
                if not (li is not None and "c-btn-item" in li.get("class", []) and ul is not None and "c-btn-group" in ul.get("class", [])): W.append(f"component {cid}: .c-btn outside ul.c-btn-group > li.c-btn-item (several buttons: never your own flex row)")
            lab = el.find(class_="c-btn__label")
            if lab is None and el.get_text(strip=True) and not loadmore: W.append(f"component {cid}: the text of a .c-btn belongs in span.c-btn__label")
            if el.name == "a" and el.has_attr("data-sm-field"):
                fn = el["data-sm-field"]
                if not fn.endswith("_link"): W.append(f"component {cid}: button link field '{fn}' – name it <name>_link (a button = <name>_link on the a.c-btn + <name>_text on the .c-btn__label)")
                elif lab is None or not lab.has_attr("data-sm-field") or lab["data-sm-field"] != fn[:-5] + "_text": W.append(f"component {cid}: button '{fn}' has no .c-btn__label with data-sm-field=\"{fn[:-5]}_text\"")
            elif el.name == "a" and not submit and not el.find_parent(attrs={"data-sm-field": True}) and not el.find_parent(attrs={"data-sm-menu": True}): W.append(f"component {cid}: button '{el.get_text(strip=True)[:30]}' has no fields – make it <name>_link + <name>_text so the client can edit it")
    if "buttons" in st:
        button_buttons_checks(st, ver, bool(contract), dark_types, tokens_root, F, W)
        button_contrast_checks(st, tokens_root, F, W, ok)
    if st_types is not None:
        for t in sorted(used_types):
            if t in BTN_GROUP or t in st_types: continue
            F.append(f"button type '{t}' (used in {', '.join(sorted(used_types[t]))}) is not in stylesheet.json → buttons[] – every type a component uses (data-button-type, the options of a button type field) has an item there; the platform button sets background, colour, border and padding with !important, so CSS in base.css always loses (spec change 59)")
    ok.append(f"platform classes {ver}: {n_btn} buttons (.c-btn), {n_cont} of {len(comps)} components in a platform container")
    if ICON_KINDS: ok.append(f"icon fields: {ICON_KINDS.get('library', 0)} to the icon library (one colour), {ICON_KINDS.get('code', 0)} as Code (the svg of the design, unchanged)")

HEX6 = r"#[0-9a-fA-F]{6}"
PALETTE_SETTINGS = ("h", "s", "l", "dark-amount", "darkness", "dark-angle", "dark-saturation",
                    "light-amount", "lightness", "light-angle", "light-saturation")   # settings of a colour scale in the Color Palette
MAX_FAMILIES, MAX_SWATCHES = 10, 20

def swatch_name_valid(n):
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,29}", n) or "--" in n or n.endswith("-"): return False
    return not any(n == k or n.endswith("-" + k) for k in PALETTE_SETTINGS)

def swatch_name(token, name=""):
    """The swatch name the import makes of a token (--red-deep → red-deep; a name ending with a palette setting gets -c)."""
    for raw in (token, name):
        n = re.sub(r"[^a-z0-9]+", "-", str(raw).strip().lower().lstrip("-"))
        n = re.sub(r"^[^a-z]+", "", n)[:30].strip("-")
        if n and not swatch_name_valid(n): n = n[:27].strip("-") + "-c"
        if n and swatch_name_valid(n): return n
    return ""

def color_field_value(where, v, tokens, F, W):
    """A color field value: a token of colors[] (--x or var(--x)) → the import links it to the family/swatch; #RRGGBB = fixed colour."""
    if not isinstance(v, str) or not v.strip(): return
    v = v.strip(); m = re.fullmatch(r"var\(\s*(--[A-Za-z0-9_-]+)\s*\)", v); t = m.group(1) if m else (v if v.startswith("--") else None)
    if t:
        if t not in tokens: F.append(f"{where}: colour {v} is not a token in stylesheet.json → colors[]")
        elif not re.fullmatch(HEX6, str(tokens[t].get("value", ""))): W.append(f"{where}: colour {t} has no #RRGGBB value, so it is not in the Color Palette (the import leaves the field at its default)")
    elif re.fullmatch(r"#?[0-9a-fA-F]{6}", v):
        same = [k for k, c in tokens.items() if str(c.get("value", "")).lower() == "#" + v.lstrip("#").lower()]
        if same: W.append(f"{where}: colour {v} is the value of {same[0]} – write the token, so the field follows the Color Palette (a hex stays a fixed colour)")
    else: W.append(f"{where}: colour {v} – the import takes a token of colors[] or #RRGGBB (anything else is left at the default)")

def stylesheet_roles(pkg, st, F, W, ok):
    """Roles for the platform: palette, editor, surface, editor_defaults, fonts[].use, breakpoints; palette roles = colour scales
    (max 10), every other #RRGGBB colour = a swatch (max 20, valid name); values equal to :root of base.css. Returns {token: colour}."""
    cols = st.get("colors") or []
    tokens = {c.get("token"): c for c in cols if isinstance(c, dict)}
    for c in cols:
        if not isinstance(c, dict) or not str(c.get("token", "")).startswith("--"): F.append(f"stylesheet.json colors: token must start with -- ({c})"); continue
        for k in ("name", "value"):
            if not c.get(k): F.append(f"stylesheet.json colour {c['token']}: '{k}' is missing")
    fam = {}
    for c in tokens.values():
        pal = c.get("palette")
        if pal is None: continue
        if not (isinstance(pal, str) and re.fullmatch(r"[a-z]+", pal)): F.append(f"stylesheet.json colour {c['token']}: palette '{pal}' (a-z)"); continue
        if pal in fam: F.append(f"stylesheet.json: palette family '{pal}' used by {fam[pal]} and {c['token']} (one colour per family)")
        fam[pal] = c["token"]
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(c.get("value", ""))): F.append(f"stylesheet.json colour {c['token']}: a palette colour needs a #RRGGBB value")
    if fam and not {"primary", "secondary"} <= set(fam): F.append("stylesheet.json: with palette roles both primary and secondary are required")
    surf = {}
    for c in tokens.values():
        e = c.get("editor")
        if e is not None:
            vals = e if isinstance(e, list) else [e]
            if not vals or any(v not in ("light", "dark") for v in vals): F.append(f"stylesheet.json colour {c['token']}: editor must be light, dark or a list of them")
        sf = c.get("surface")
        if sf is not None:
            for v in (sf if isinstance(sf, list) else [sf]):
                if v not in ("light", "dark"): F.append(f"stylesheet.json colour {c['token']}: surface must be light or dark")
                elif v in surf: F.append(f"stylesheet.json: surface {v} on {surf[v]} and {c['token']} (one colour per side)")
                else: surf[v] = c["token"]
    if surf and not fam: F.append("stylesheet.json: surface needs palette roles (primary/secondary)")
    ed = st.get("editor_defaults")
    if ed is not None:
        if not isinstance(ed, dict): F.append("stylesheet.json: editor_defaults must be an object {light, dark}")
        else:
            for env, v in ed.items():
                if env not in ("light", "dark") or not isinstance(v, dict): F.append(f"stylesheet.json: editor_defaults.{env} (light/dark with text and background)"); continue
                for k, t in v.items():
                    if k not in ("text", "background"): F.append(f"stylesheet.json: editor_defaults.{env}.{k} (text/background)")
                    elif t not in tokens: F.append(f"stylesheet.json: editor_defaults.{env}.{k} = {t} is not a token in colors[]")
    uses = {}
    for f in st.get("fonts") or []:
        u = f.get("use") if isinstance(f, dict) else None
        if u is None: continue
        if u not in ("heading", "body", "accent"): F.append(f"stylesheet.json font {f.get('family')}: use must be heading, body or accent")
        elif u in uses: W.append(f"stylesheet.json: two fonts with use {u} ({uses[u]}, {f.get('family')})")
        else: uses[u] = f.get("family")
    if uses and not {"heading", "body"} <= set(uses): W.append("stylesheet.json: fonts[].use without heading and body: the import reads scale.h1/body for the missing one")
    bp = st.get("breakpoints")
    if bp is not None and not (isinstance(bp, dict) and all(isinstance(v, (int, float)) for v in bp.values())): F.append("stylesheet.json: breakpoints must be {name: px number}")
    hexes = [t for t, c in tokens.items() if re.fullmatch(HEX6, str(c.get("value", "")))]
    if len(fam) > MAX_FAMILIES: W.append(f"stylesheet.json: {len(fam)} palette roles – the Color Palette has max {MAX_FAMILIES} colour scales (keep 2–4 roles; other colours become swatches)")
    ed_tok = {t for v in (ed.values() if isinstance(ed, dict) else []) if isinstance(v, dict) for t in v.values()}
    is_ed = lambda t: bool(tokens[t].get("editor")) or t in ed_tok
    fixed = {t for t in hexes if str(tokens[t]["value"]).lower() in ("#ffffff", "#000000")}   # white/black = fixed text-editor colours
    if fam: cand = [t for t in hexes if not tokens[t].get("palette") and t not in fixed]
    else:
        cand = [t for t in hexes if (is_ed(t) or tokens[t].get("surface")) and t not in fixed]
        rest = [t for t in hexes if t not in cand and t not in fixed]
        if rest: W.append(f"stylesheet.json: without palette roles only the editor/surface colours become a swatch; not in the Color Palette: {', '.join(rest)}")
    cand = [t for t in cand if is_ed(t)] + [t for t in cand if not is_ed(t) and tokens[t].get("surface")] + [t for t in cand if not is_ed(t) and not tokens[t].get("surface")]
    seen_v = {str(tokens[t]["value"]).lower() for t in fam.values() if t in tokens}; swatches = []
    for t in cand:
        v = str(tokens[t]["value"]).lower()
        if v in seen_v: continue    # same value as a colour scale or an earlier swatch: the import reuses that one
        seen_v.add(v); swatches.append(t)
    if len(swatches) > MAX_SWATCHES: W.append(f"stylesheet.json: {len(swatches)} colours with #RRGGBB without a palette role become swatches (max {MAX_SWATCHES}; editor, then surface, then the rest): {', '.join(swatches[MAX_SWATCHES:])} would not be imported – merge near-duplicates")
    for t in swatches:
        raw = t.lstrip("-"); n = swatch_name(t, tokens[t].get("name", ""))
        if raw != n:
            why = "ends with a setting of the palette (-h, -s, -l, -lightness, -darkness, -light-angle, …)" if any(re.sub(r"[^a-z0-9]+", "-", raw.lower()).endswith("-" + k) or raw.lower() == k for k in PALETTE_SETTINGS) else "is not a-z/0-9/- (starting with a letter, max 30 characters)"
            W.append(f"stylesheet.json colour {t}: the token {why} – the import makes the swatch --color-swatch-{n or '?'}; rename the token")
    others = [c["token"] for c in tokens.values() if c.get("value") and not re.fullmatch(HEX6, str(c["value"]))]
    if others: W.append(f"stylesheet.json: colours without a #RRGGBB value are neither a colour scale nor a swatch: {', '.join(others)}")
    if not fam: W.append("stylesheet.json: no palette roles (primary/secondary): the platform AI has to guess the palette")
    bc = os.path.join(pkg, st.get("base_css") or "base.css")
    if os.path.exists(bc) and re.search(r"@import\b", open(bc, encoding="utf-8").read()): F.append("base.css: no @import (fonts come from stylesheet.json → fonts_source; the rest goes to the platform's global classes)")
    if os.path.exists(bc):
        root = " ".join(re.findall(r":root\s*\{([^}]*)\}", open(bc, encoding="utf-8").read()))
        vals = {m.group(1): m.group(2).strip() for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", root)}
        for t, c in tokens.items():
            if t not in vals: W.append(f"stylesheet.json colour {t}: not in :root of base.css")
            elif str(c.get("value", "")).lower() != vals[t].lower(): F.append(f"stylesheet.json colour {t}: {c.get('value')} ≠ base.css {vals[t]}")
    ok.append(f"stylesheet: {len(tokens)} colours ({len(fam)} colour scales, {len(swatches)} swatches, {sum(1 for c in tokens.values() if c.get('editor'))} editor, {len(surf)} surface), {len(uses)} font roles")
    return tokens

# --- AI instructions per component (spec change 41) -------------------------------------------
# Same format as Cody (cms_component_ai_generate_instructions): read by Maya / the wireframe builder.
AI_SECTIONS = [("purpose", r"purpose\s*:"), ("usage", r"usage context\s*:\s*$"), ("use", r"\*\s*use when\s*:\s*$"),
               ("dont", r"\*\s*do not use when\s*:\s*$"), ("build", r"building instructions\s*:\s*$")]
AI_LABELS = {"purpose": "Purpose:", "usage": "Usage Context:", "use": "* Use when:", "dont": "* Do not use when:", "build": "Building Instructions:"}
AI_RANGES = {"use": (3, 5), "dont": (2, 4), "build": (2, 5)}
AI_MAX_WORDS = 320
AI_DO_NOT_USE = "do_not_use"
AI_GENERIC_NAME_WORDS = {"autobedrijf", "garage", "restaurant", "brasserie", "bistro", "hotel", "cafe", "café", "shop", "store", "studio",
                         "group", "groep", "bvba", "the", "and", "company", "services", "service", "kapsalon", "bakkerij", "praktijk"}
AI_NON_EN = {"de", "het", "een", "en", "van", "voor", "niet", "met", "zijn", "wordt", "deze", "dat", "ook", "naar", "bij", "als", "wanneer",
             "le", "la", "les", "des", "une", "est", "pour", "avec", "dans", "sur", "pas", "der", "das", "und", "ist", "nicht", "mit", "für", "ein", "eine"}

def ai_instructions_check(c, sm, F, W):
    """Returns 'ready' | 'do_not_use' | 'missing' | 'layout' | None (invalid)."""
    cid = c.get("id", "?"); v = c.get("ai_instructions"); w = f"component {cid}: ai_instructions"
    if c.get("type") in ("header", "footer"):
        if v not in (None, "", AI_DO_NOT_USE):
            W.append(f"{w} is ignored – the import always sets do_not_use on header/footer (layout components); remove the key")
        return "layout"
    if v is None or (isinstance(v, str) and not v.strip()):
        W.append(f"{w} missing – Maya and the wireframe builder cannot use the component until Cody writes them (AI) in the step Checks and report; write them in the package (see references/spec-summary.md#ai_instructions)")
        return "missing"
    if not isinstance(v, str): F.append(f"{w} must be a string"); return None
    if v == AI_DO_NOT_USE: return "do_not_use"
    if re.sub(r"[\s-]+", "_", v.strip().lower()) == AI_DO_NOT_USE:
        F.append(f"{w}: write exactly \"do_not_use\" (no spaces, capitals or quotes) – anything else is read as instructions"); return None
    t = v.replace("\r\n", "\n").replace("\r", "\n"); lines = t.split("\n"); n_err = len(F)
    pos = {}
    for i, ln in enumerate(lines):
        st = ln.strip().lower()
        for key, rx in AI_SECTIONS:
            if key not in pos and re.match(rx, st): pos[key] = i; break
    missing = [k for k, _ in AI_SECTIONS if k not in pos]
    if missing:
        F.append(f"{w}: format – missing {', '.join(AI_LABELS[k] for k in missing)} (plain text, in this order: Purpose: / Usage Context: / * Use when: / * Do not use when: / Building Instructions:)")
    elif [pos[k] for k, _ in AI_SECTIONS] != sorted(pos[k] for k, _ in AI_SECTIONS):
        F.append(f"{w}: format – sections out of order (Purpose, Usage Context, * Use when, * Do not use when, Building Instructions)")
    else:
        purpose = (re.sub(r"^\s*purpose\s*:", "", lines[pos["purpose"]], flags=re.I) + " " + " ".join(lines[pos["purpose"] + 1:pos["usage"]])).strip()
        if not purpose: F.append(f"{w}: Purpose is empty (one or two sentences)")
        elif len(re.findall(r"[.!?](\s|$)", purpose)) > 2: W.append(f"{w}: Purpose has more than two sentences")
        if any(x.strip() for x in lines[pos["usage"] + 1:pos["use"]]): F.append(f"{w}: text between 'Usage Context:' and '* Use when:'")
        ends = {"use": pos["dont"], "dont": pos["build"], "build": len(lines)}
        for key, (lo, hi) in AI_RANGES.items():
            part = [x for x in lines[pos[key] + 1:ends[key]] if x.strip()]
            bullets = [x for x in part if re.match(r"^\s*-\s+\S", x)]
            loose = [x.strip() for x in part if not re.match(r"^\s*-\s+\S", x)]
            if loose: F.append(f"{w}: under '{AI_LABELS[key]}' every line is a bullet '  - …' (found: \"{loose[0][:50]}\")")
            if not bullets: F.append(f"{w}: no bullets under '{AI_LABELS[key]}'")
            elif not lo <= len(bullets) <= hi: W.append(f"{w}: {len(bullets)} bullets under '{AI_LABELS[key]}' (Cody writes {lo}–{hi})")
    if re.search(r"(^|\n)\s*#{1,6}\s|\*\*|__|`", t): F.append(f"{w}: markdown (headings, bold, code) – plain text only")
    nw = len(t.split())
    if nw > AI_MAX_WORDS: F.append(f"{w}: {nw} words (max {AI_MAX_WORDS})")
    low = t.lower(); cl = sm.get("client") or {}
    name = str(cl.get("name") or "").strip(); dom = str(cl.get("domain") or "").strip().lower(); slug = str(cl.get("slug") or "").strip().lower()
    def has(x): return bool(x) and re.search(r"(?<![\w-])" + re.escape(x.lower()) + r"(?![\w-])", low)
    stem = dom.split(".")[0] if dom else ""
    hits = sorted({x for x in (name, dom, stem, stem.replace("-", " "), slug, slug.replace("-", " ")) if len(x) >= 4 and has(x)})
    if hits: F.append(f"{w}: names the client ({', '.join(hits)}) – the instructions are generic: the component is reused with other content and in other projects")
    else:
        words = [x for x in re.findall(r"[^\W\d_]+", name) if len(x) >= 4 and x.lower() not in AI_GENERIC_NAME_WORDS]
        hw = sorted({x for x in words if has(x)})
        if hw: W.append(f"{w}: contains '{', '.join(hw)}' from the client name – no client, brand or website names in the instructions")
    if re.search(r"\[:|data-sm-|data-fx|var\(--|</?[a-z][a-z0-9]*[\s>/]|[{}]\s*$", t, re.M):
        F.append(f"{w}: implementation details (placeholders, data-sm markers, CSS variables, HTML, CSS) – describe purpose and use, not the code")
    elif re.search(r"(?<![\w.])[.#][a-z][\w]*[-_][\w-]*", t):
        W.append(f"{w}: looks like a class name or id – describe purpose and use, not the code")
    if re.search(r"\b(migrat\w*|imported|import package|original (text|texts|content|images?|photos?)|current (text|texts|content|images?|photos?)|source (site|website)|old (site|website))\b", low):
        W.append(f"{w}: mentions the migration or the current content – the instructions are for every future use of the component")
    na = sorted(set(re.findall(r"[^\x00-\x7f]", t)))
    wide = [x for x in na if ord(x) > 0xFFFF]
    if wide: W.append(f"{w}: emoji or other 4-byte characters ({' '.join(wide[:6])}) – the import removes them (the database column cannot store them)")
    if len(na) > len(wide): W.append(f"{w}: non-ASCII characters ({' '.join([x for x in na if ord(x) <= 0xFFFF][:6])}) – the import converts typographic characters to ASCII (’ → ', “ ” → \", – — → -, … → ...); write plain ASCII so the text stays as written")
    toks = re.findall(r"[a-zà-ÿ]+", low); ne = sum(1 for x in toks if x in AI_NON_EN)
    if toks and ne >= 5 and ne / len(toks) > 0.04: W.append(f"{w}: does not look English ({ne} non-English function words) – AI instructions are always English")
    return "ready" if len(F) == n_err else None

# ---------- forms (spec change 43/44) ----------
FORM_FIELD_TYPES = ("text", "email", "tel", "number", "date", "url", "textarea", "select", "radio", "checkbox")
FORM_OPTION_TYPES = ("select", "radio", "checkbox")
FORM_WIDTHS = (100, 75, 66, 66.66, 50, 33, 33.33, 25)
FORM_AUTOCOMPLETE = ("on", "off", "name", "given-name", "family-name", "organization", "tel", "street-address", "postal-code", "address-level2", "country-name")
FORM_KEYS = {"name", "type", "label", "help", "fields", "recipient", "subject", "submit", "success", "error", "redirect", "copy_to_visitor"}
FORM_OVERRIDE = {"recipient", "subject", "submit", "success", "error", "redirect", "copy_to_visitor", "fields"}
FORM_FIELD_KEYS = {"type", "label", "required", "width", "placeholder", "autocomplete", "options", "layout"}
FORM_RESERVED = ("form_fields", "form_actions", "form_submit", "form_success", "form_error", "form_redirect", "form_hcaptcha_sitekey", "form_captcha_error")
FORM_SUBMIT_JS = re.compile(r"addEventListener\(\s*['\"]submit['\"]|\.submit\(|onsubmit", re.I)       # same as the import (cms_folder_import_form_finalize)
FORM_SERVICES = re.compile(r"docs\.google\.com/forms|forms\.gle|typeform\.com|jotform|tally\.so|hsforms|hubspot\.com/.*form|forms\.office\.com|"
                           r"forms\.microsoft\.com|cognitoforms|wufoo|formstack|paperform|123formbuilder|formsite|zohopublic\.\w+/.*form|forms\.zoho|"
                           r"surveymonkey|formspree|getform\.io|form\.jotform", re.I)
EMAIL_RE = re.compile(r"[^@\s;,<>\"']+@[^@\s;,<>\"']+\.[a-z]{2,}", re.I)
MAX_OWN_FIELDS_WITH_FORM = 20

def form_value_checks(where, f, codes, F, W, override=False):
    """The keys of a field of type form (component.json) or of a page override (pages/<slug>.json)."""
    def text_ok(v):
        return (isinstance(v, str) and v.strip()) or (isinstance(v, dict) and v and set(v) <= codes and all(isinstance(x, str) and x.strip() for x in v.values()))
    for k in sorted(set(f) - (FORM_OVERRIDE if override else FORM_KEYS)):
        (F if override else W).append(f"{where}: unknown key '{k}'" + (f" (a page may override {', '.join(sorted(FORM_OVERRIDE))})" if override else ""))
    r = f.get("recipient")
    if r is not None:
        if not (isinstance(r, str) and EMAIL_RE.fullmatch(r.strip())): F.append(f"{where}: recipient '{r}' is not one e-mail address")
    elif not override: W.append(f"{where}: no recipient – the import sends the form to the address of the brand information, otherwise to the user who imports (and reports it in Checks and report); fill in the client's address")
    for k in ("subject", "submit", "success", "error"):
        if k in f and not text_ok(f[k]): F.append(f"{where}: {k} must be a text or an object per language code ({', '.join(sorted(codes))})")
    if "redirect" in f:
        v = f["redirect"]
        if not (isinstance(v, str) and (re.fullmatch(r"page:[a-z0-9-]+(#[\w-]+)?", v) or re.match(r"https?://", v))): F.append(f"{where}: redirect '{v}' must be page:<slug> or an https URL")
    if "copy_to_visitor" in f and not isinstance(f["copy_to_visitor"], bool): F.append(f"{where}: copy_to_visitor must be true or false")
    if "fields" not in f:
        if not override: F.append(f"{where}: fields is missing (run extract_fields.py)")
        return 0
    fl = f["fields"]
    if not isinstance(fl, list) or not fl: F.append(f"{where}: fields must be a non-empty list"); return 0
    emails = 0
    for i, x in enumerate(fl):
        w = f"{where}.fields[{i + 1}]"
        if not isinstance(x, dict): F.append(f"{w}: must be an object"); continue
        t = x.get("type")
        if t not in FORM_FIELD_TYPES: F.append(f"{w}: type '{t}' is not supported in a form of the platform ({', '.join(FORM_FIELD_TYPES)}); file, password, time and hidden fields are skipped by the import"); continue
        if t == "email": emails += 1
        lab = x.get("label")
        if not text_ok(lab): F.append(f"{w} ({t}): label is required (a text or an object per language code)")
        for k in sorted(set(x) - FORM_FIELD_KEYS): W.append(f"{w}: unknown key '{k}' (the import ignores it)")
        if "required" in x and not isinstance(x["required"], bool): F.append(f"{w}: required must be true or false")
        if "width" in x and x["width"] not in FORM_WIDTHS: W.append(f"{w}: width {x['width']} – the platform has 100, 75, 66, 50, 33 and 25 (the import takes the nearest)")
        if "placeholder" in x and not text_ok(x["placeholder"]): F.append(f"{w}: placeholder must be a text or an object per language code")
        if "autocomplete" in x and t != "email" and x["autocomplete"] not in FORM_AUTOCOMPLETE: W.append(f"{w}: autocomplete '{x['autocomplete']}' is not an option of the platform ({', '.join(FORM_AUTOCOMPLETE)}): the import leaves it out")
        if "layout" in x and (t not in ("radio", "checkbox") or x["layout"] not in ("row", "column")): W.append(f"{w}: layout is 'row' or 'column', only for radio and checkbox")
        if t in FORM_OPTION_TYPES:
            o = x.get("options")
            if not isinstance(o, list) or not o or not all(text_ok(y) for y in o): F.append(f"{w} ({t}): options is required – a list of texts (each a string or an object per language code)")
            elif re.search(r"<a\b", json.dumps(o)): W.append(f"{w}: an option contains a link – options are plain text in the platform (the link is left out); put the link in a text next to the form")
        elif "options" in x: W.append(f"{w}: options only for select, radio and checkbox")
    if emails != 1: F.append(f"{where}: exactly one field of type email is needed (the reply-to address of the mail), found {emails}")
    return len(fl)

def form_checks(c, h, js, codes, F, W):
    """<form data-sm-form> in component.html + the field of type form in component.json. Returns the number of forms."""
    cid = c["id"]; soup = BeautifulSoup(h, "html.parser"); root = soup.find(True)
    if root is None: return 0
    marks = root.find_all(attrs={"data-sm-form": True}) + ([root] if root.has_attr("data-sm-form") else [])
    defs = {d.get("name"): d for d in c.get("fields", [])}
    for el in root.find_all("form"):
        if not el.has_attr("data-sm-form"): F.append(f"component {cid}: <form> without data-sm-form=\"<name>\" – mark it, the import builds the form of the platform from it (otherwise it stays dead HTML)")
    if len(marks) > 1: F.append(f"component {cid}: {len(marks)} forms (data-sm-form) – one form per component")
    for el in marks:
        n = el.get("data-sm-form", ""); w = f"component {cid}: form '{n}'"
        if not re.fullmatch(r"[a-z0-9_]+", n): F.append(f"{w}: name (a-z0-9_)")
        if el is root: F.append(f"{w}: data-sm-form on the root – put the <form> in a block")
        if el.name != "form": F.append(f"{w}: data-sm-form is on a <{el.name}> – put it on the <form>")
        if el.find_parent(attrs={"data-sm-repeater": True}) or el.find_parent(attrs={"data-sm-item": True}): F.append(f"{w}: in a repeater – a form is only possible in a block of the component")
        inl = next((p.name for p in el.parents if p is not None and p is not root and p.name in INLINE | {"form"}), None)
        if inl: F.append(f"{w}: inside a <{inl}> – put it in a block element (div, section …)")
        if el.has_attr("action"): F.append(f"{w}: action=\"{el['action']}\" – the form of the platform sends itself (SM_Form); remove the action")
        for x in el.find_all(attrs={"data-sm-field": True}) + el.find_all(attrs={"data-sm-repeater": True}) + el.find_all(attrs={"data-sm-block": True}) + el.find_all(attrs={"data-sm-form": True}):
            mk = next(a for a in ("data-sm-field", "data-sm-repeater", "data-sm-block", "data-sm-form") if x.has_attr(a))
            F.append(f"{w}: {mk}=\"{x[mk]}\" inside the form – the import replaces the whole <form> (field markup from the platform templates), so it is lost")
        if n in defs and defs[n].get("type") != "form": F.append(f"{w}: the field '{n}' in component.json has type {defs[n].get('type')} (run extract_fields.py)")
    for fr in root.find_all("iframe"):
        if FORM_SERVICES.search(fr.get("src", "") + " " + fr.get("data-src", "")): F.append(f"component {cid}: external form in an iframe ({fr.get('src') or fr.get('data-src')}) – rebuild it as <form data-sm-form>")
    if js and FORM_SUBMIT_JS.search(js): F.append(f"component {cid}: component.js handles a form submit itself – the form of the platform sends with SM_Form; remove that code")
    forms = [d for d in c.get("fields", []) if d.get("type") == "form"]
    if len(forms) > 1: F.append(f"component {cid}: {len(forms)} fields of type form – one form per component")
    for d in forms:
        w = f"component {cid}: form '{d.get('name')}'"
        if f'data-sm-form="{d.get("name")}"' not in h: F.append(f"{w} is not in the HTML (<form data-sm-form=\"{d.get('name')}\">; run extract_fields.py)")
        form_value_checks(w, d, codes, F, W)
    if forms or marks:
        for d in c.get("fields", []):
            if d.get("name", "").startswith("form_"): F.append(f"component {cid}: field '{d['name']}' – names starting with form_ are used by the form of the platform ({', '.join(FORM_RESERVED[:6])} …)")
        own = sum(1 + (len(d.get("fields") or []) if d.get("type") == "repeater" else 0) for d in c.get("fields", []) if d.get("type") != "form")
        if own > MAX_OWN_FIELDS_WITH_FORM: W.append(f"component {cid}: {own} own fields next to the form – the import saves a component with its form in one go (max. 40 field actions, the form takes ±20) and stops with an error above that: put the form in a component of its own")
    return len(marks)

def row_values(where, d, v, tokens, F, W):
    """Rows of a repeater in a placement: a list; with block types every row has a valid _block and only the fields of that block."""
    if not isinstance(v, list): F.append(f"{where} must be a list"); return
    if d.get("max") and len(v) > d["max"]: F.append(f"{where}: more than {d['max']} items")
    blocks = {b["name"]: b for b in d.get("blocks") or []}
    for i, row in enumerate(v):
        w = f"{where}[{i}]"
        if not isinstance(row, dict): F.append(f"{w} must be an object"); continue
        if blocks:
            b = row.get("_block")
            if b not in blocks: F.append(f"{w}: _block '{b}' is not a block type of the repeater ({', '.join(blocks)})"); continue
            defs = blocks[b].get("fields") or []
        else:
            if "_block" in row: F.append(f"{w}: _block in a repeater without block types")
            defs = d.get("fields") or []
        by = {x["name"]: x for x in defs}
        for kk, vv in row.items():
            if kk == "_block": continue
            x = by.get(kk)
            if x is None: F.append(f"{w}.{kk} does not exist"); continue
            if x["type"] == "repeater": row_values(f"{w}.{kk}", x, vv, tokens, F, W)
            elif isinstance(vv, str) and vv.startswith("item:"): continue   # a value from the item: detail_checks
            elif x["type"] == "color": color_field_value(f"{w}.{kk}", vv, tokens, F, W)
            elif x["type"] == "option" and x.get("options") and vv not in x["options"]: F.append(f"{w}.{kk}: '{vv}' is not one of {'|'.join(x['options'])}")
            elif x["type"] == "image" and vv and not str(vv).startswith(("media:", "item:")): F.append(f"{w}.{kk} must be a media: reference")

# ---- collections (spec change 56) -------------------------------------------------------------------------
COLL_TYPES = {"text", "longtext", "richtext", "image", "number", "link", "options", "date", "icon", "audio", "video", "file", "album"}
COLL_KEYS = {"slug", "name", "page", "detail_pages", "order", "fields", "categories", "filters", "relations", "detail"}
COLL_RESERVED = {"key", "title", "slug", "published", "order", "seo", "old_url"}
ITEM_KEYS = COLL_RESERVED | {"fields", "categories", "filters", "relations"}
META_KEYS = {"title", "description", "og_title", "og_description", "og_image", "structured_data", "keywords", "noindex", "nofollow", "canonical"}
RICH_TAGS = {"p", "h2", "h3", "h4", "h5", "h6", "strong", "em", "a", "ul", "ol", "li", "br"}
KEY_RE, CSLUG_RE = r"[a-z0-9][a-z0-9_-]*", r"[a-z0-9][a-z0-9-]*"
LINE_MAX = 256 * 1024

def _tv(v, codes):
    """Strings of a text value (a string or an object per language code); None if the shape is wrong."""
    if isinstance(v, str): return [v]
    if isinstance(v, dict) and v and set(v) <= codes and all(isinstance(x, str) for x in v.values()): return list(v.values())
    return None

def collection_checks(pkg, sm, media, albums, slugs, codes, primary, F, W, ok):
    cols = sm.get("collections")
    cpages = [p for p in sm["pages"] if p.get("type") == "collection"]
    cdir = os.path.join(pkg, "collections")
    files = sorted(os.listdir(cdir)) if os.path.isdir(cdir) else []
    for f in files:
        if not f.endswith(".jsonl") or os.path.isdir(os.path.join(cdir, f)): F.append(f"collections/{f}: only <slug>.jsonl files in collections/")
    for root, _, fs in os.walk(pkg):
        for f in fs:
            rel = os.path.relpath(os.path.join(root, f), pkg).replace(os.sep, "/")
            if f.endswith(".jsonl") and not rel.startswith("collections/"): F.append(f"{rel}: .jsonl only in collections/ (spec change 56)")
    if cols is None:
        for p in cpages: W.append(f"page {p.get('slug')}: type collection but sm-package.json has no collections[] – the import makes an empty page (spec change 56)")
        if files: F.append("collections/ without sm-package.json → collections[]")
        return
    if not isinstance(cols, list): F.append("sm-package.json → collections must be a list"); return
    defs = {}
    def lab_en(where, v):
        if not (isinstance(v, str) and v.strip()): F.append(f"{where}: label is missing (one English string, the label in the CMS)")
        elif non_english(v): W.append(f"{where}: label '{v}' does not look English (labels in the CMS are English, spec change 49)")
    for i, c in enumerate(cols):
        if not isinstance(c, dict): F.append(f"collections[{i}] must be an object"); continue
        s = c.get("slug"); w = f"collection {s or i}"
        if not (isinstance(s, str) and re.fullmatch(CSLUG_RE, s)): F.append(f"{w}: slug (a-z0-9-, also the file name collections/<slug>.jsonl)"); continue
        if s in defs: F.append(f"{w}: duplicate slug"); continue
        for k in set(c) - COLL_KEYS: W.append(f"{w}: unknown key '{k}'")
        if _tv(c.get("name"), codes) is None or not "".join(_tv(c.get("name"), codes)).strip(): F.append(f"{w}: name (content: a string in the primary language or an object per language code)")
        dp = c.get("detail_pages", True)
        if not isinstance(dp, bool): F.append(f"{w}: detail_pages must be true/false"); dp = True
        od = c.get("order", "newest")
        if od not in ("manual", "newest"): F.append(f"{w}: order must be manual or newest"); od = "newest"
        keys, fields, cats, filt, rels = {}, {}, set(), {}, {}
        def add_key(k, kind, where):
            if not (isinstance(k, str) and re.fullmatch(KEY_RE, k)): F.append(f"{where}: key '{k}' (a-z0-9_-, English)"); return False
            if k in keys: F.append(f"{where}: key '{k}' is already a {keys[k]} – keys are unique over fields, categories, filters and relations"); return False
            keys[k] = kind; return True
        fl = c.get("fields")
        if not isinstance(fl, list) or not fl: F.append(f"{w}: fields must be a list with at least one field")
        for fd in fl if isinstance(fl, list) else []:
            if not isinstance(fd, dict): F.append(f"{w}: every field is an object"); continue
            wf = f"{w}: field {fd.get('key')}"
            if not add_key(fd.get("key"), "field", wf): continue
            if fd["key"] in COLL_RESERVED: F.append(f"{wf}: '{fd['key']}' is reserved (fixed part of an item: {', '.join(sorted(COLL_RESERVED))})")
            lab_en(wf, fd.get("label"))
            t = fd.get("type")
            if t not in COLL_TYPES: F.append(f"{wf}: type {t} ({', '.join(sorted(COLL_TYPES))})"); continue
            for b in ("list", "required"):
                if b in fd and not isinstance(fd[b], bool): F.append(f"{wf}: {b} must be true/false")
            if "decimals" in fd and (t != "number" or not isinstance(fd["decimals"], bool)): F.append(f"{wf}: decimals only on a number field (true/false)")
            if "time" in fd and (t != "date" or not isinstance(fd["time"], bool)): F.append(f"{wf}: time only on a date field (true/false)")
            if "editor" in fd:   # spec change 63 a
                if t != "richtext": F.append(f"{wf}: editor only on a richtext field (this is {t})")
                elif fd["editor"] not in EDITORS: F.append(f"{wf}: editor '{fd['editor']}' – one of {', '.join(EDITORS)}")
            if t == "options":
                op = fd.get("options")
                if not isinstance(op, list) or not op: F.append(f"{wf}: options must be a list of {{value, label, default?}}"); op = []
                vals = set(); nd = 0
                for o in op:
                    if not isinstance(o, dict) or not (isinstance(o.get("value"), str) and re.fullmatch(r"[a-z0-9_-]+", o["value"])): F.append(f"{wf}: option {o}: value (a-z0-9_-, English)"); continue
                    if o["value"] in vals: F.append(f"{wf}: duplicate option value {o['value']}")
                    vals.add(o["value"]); lab_en(f"{wf}: option {o['value']}", o.get("label"))
                    if o.get("default") is True: nd += 1
                    elif "default" in o and not isinstance(o["default"], bool): F.append(f"{wf}: option {o['value']}: default must be true/false")
                if nd > 1: F.append(f"{wf}: more than one option with default: true")
                fd = dict(fd, _values=vals)
            elif "options" in fd: F.append(f"{wf}: options only on a field of type options")
            fields[fd["key"]] = fd
        if fields and not any(fd.get("list") for fd in fields.values()): W.append(f"{w}: no field with list: true – the import shows the first field in the CMS list")
        def walk(items, lvl, where):
            if not isinstance(items, list): F.append(f"{where}: categories/children must be a list"); return
            for ct in items:
                if not isinstance(ct, dict): F.append(f"{where}: every category is an object"); continue
                wc = f"{w}: category {ct.get('key')}"
                if lvl > 3: F.append(f"{wc}: more than 3 levels"); continue
                if add_key(ct.get("key"), "category", wc): cats.add(ct["key"])
                if _tv(ct.get("label"), codes) is None: F.append(f"{wc}: label (content: a string or an object per language code)")
                for k in set(ct) - {"key", "label", "children"}: W.append(f"{wc}: unknown key '{k}'")
                if ct.get("children"): walk(ct["children"], lvl + 1, wc)
        walk(c.get("categories") or [], 1, w)
        for ft in c.get("filters") or []:
            wt = f"{w}: filter {ft.get('key') if isinstance(ft, dict) else ft}"
            if not isinstance(ft, dict) or not add_key(ft.get("key"), "filter", wt): continue
            if _tv(ft.get("label"), codes) is None: F.append(f"{wt}: label (content: a string or an object per language code)")
            if "default" in ft and not isinstance(ft["default"], bool): F.append(f"{wt}: default must be true/false")
            filt[ft["key"]] = ft
        for rl in c.get("relations") or []:
            wr = f"{w}: relation {rl.get('key') if isinstance(rl, dict) else rl}"
            if not isinstance(rl, dict) or not add_key(rl.get("key"), "relation", wr): continue
            lab_en(wr, rl.get("label"))
            if "multiple" in rl and not isinstance(rl["multiple"], bool): F.append(f"{wr}: multiple must be true/false")
            rels[rl["key"]] = rl
        for k in ("categories", "filters", "relations"):
            if k in c and not isinstance(c[k], list): F.append(f"{w}: {k} must be a list")
        pg = c.get("page")
        mine = [p for p in cpages if p.get("collection") == s]
        if not pg: F.append(f"{w}: page is missing (the page in pages[] with type collection)")
        elif pg not in slugs: F.append(f"{w}: page {pg} does not exist in pages[]")
        elif not any(p.get("slug") == pg for p in mine): F.append(f"{w}: page {pg} must have type \"collection\" and collection \"{s}\"")
        if len(mine) > 1: F.append(f"{w}: {len(mine)} pages with collection \"{s}\" – exactly one collection page per collection")
        defs[s] = dict(c=c, dp=dp, order=od, fields=fields, cats=cats, filters=filt, rels=rels)
    for p in cpages:
        if p.get("collection") not in defs: F.append(f"page {p.get('slug')}: collection {p.get('collection')} is not in sm-package.json → collections[]")
    for s, d in defs.items():
        for k, rl in d["rels"].items():
            if rl.get("collection") not in defs: F.append(f"collection {s}: relation {k}: collection {rl.get('collection')} is not in collections[] of the package")
    for f in files:
        if f.endswith(".jsonl") and f[:-6] not in defs: F.append(f"collections/{f}: no collection '{f[:-6]}' in sm-package.json → collections[]")
    # items
    item_keys, pending, n_items, prefs = {}, [], 0, set()
    def media_ok(where, v, types, svg=False):
        if not (isinstance(v, str) and v.startswith("media:")): F.append(f"{where}: must be media:<id>"); return
        m = media.get(v[6:])
        if not m: F.append(f"{where}: {v} does not exist in media.json"); return
        fmt = (m.get("format") or os.path.splitext(m.get("file") or m.get("url") or "")[1].lstrip(".")).lower()
        if m.get("type") not in types and not (svg and fmt == "svg"): F.append(f"{where}: {v} is a {m.get('type')} (expected {' or '.join(types)})")
    def rich_ok(where, html_):
        if re.search(r"<\s*(script|style|iframe|object|embed)\b|\son\w+\s*=|javascript:", html_, re.I): F.append(f"{where}: rich text with script/style/iframe, on…= or javascript:")
        bad = sorted({t.name for t in BeautifulSoup(html_, "html.parser").find_all(True)} - RICH_TAGS)
        if bad: W.append(f"{where}: rich text with <{'>, <'.join(bad)}> – a rich text field of the platform knows {', '.join(sorted(RICH_TAGS))}")
        for a in BeautifulSoup(html_, "html.parser").find_all("a"):
            hr = a.get("href", "")
            if hr.startswith("page:"): prefs.add((where, hr[5:].split("#")[0]))
            elif hr.startswith("media:"): media_ok(where, hr, ("file",))
            elif hr.startswith("/") or hr.startswith("../"): W.append(f"{where}: link {hr} – write page:<slug> for a page of the site")
    for s, d in defs.items():
        p = os.path.join(cdir, s + ".jsonl"); rel = f"collections/{s}.jsonl"
        item_keys[s] = set()
        if not os.path.exists(p): W.append(f"collection {s}: {rel} is missing – the collection is imported without items"); continue
        raw = open(p, "rb").read()
        if raw.startswith(b"\xef\xbb\xbf"): F.append(f"{rel}: UTF-8 without BOM"); raw = raw[3:]
        if b"\r" in raw: F.append(f"{rel}: line ending \\n (no \\r\\n)"); raw = raw.replace(b"\r", b"")
        lines = raw.split(b"\n")
        if lines and lines[-1] == b"": lines.pop()
        slugs_l = {}; orders = {}
        for ln, line in enumerate(lines, 1):
            wl = f"{rel}:{ln}"
            if not line.strip(): F.append(f"{wl}: empty line"); continue
            if len(line) > LINE_MAX: W.append(f"{wl}: {len(line) // 1024} KB on one line (guideline ≤ 256 KB)")
            try: it = json.loads(line.decode("utf-8"))
            except Exception as e: F.append(f"{wl}: invalid JSON: {e}"); continue
            if not isinstance(it, dict): F.append(f"{wl}: one JSON object per line"); continue
            n_items += 1
            k = it.get("key"); wl = f"{rel}:{ln} ({k})"
            for x in set(it) - ITEM_KEYS - {"detail"}: W.append(f"{wl}: unknown key '{x}'")
            if "detail" in it:   # spec change 62 (Q69): an own (freeflow) detail page
                dt = it["detail"]
                if not d["dp"]: F.append(f"{wl}: detail on an item of a collection with detail_pages: false")
                elif not isinstance(dt, dict) or not dt: F.append(f"{wl}: detail must be {{\"file\": \"pages/{s}/<key>.json\"}}")
                elif "template" in dt: F.append(f"{wl}: detail.template (another template per item) is not supported yet – one template per collection; an own page is detail.file (spec change 62)")
                elif set(dt) != {"file"}: F.append(f"{wl}: detail: only file ({', '.join(sorted(set(dt) - {'file'}))})")
                elif not (isinstance(dt["file"], str) and re.fullmatch(r"pages/[a-z0-9][a-z0-9-]*(/[a-z0-9][a-z0-9_-]*)?\.json", dt["file"])): F.append(f"{wl}: detail.file must be pages/<collection>/<item-key>.json (or pages/<name>.json)")
                else: ITEM_PAGES.setdefault(dt["file"], []).append((s, k, f"{rel}:{ln}"))
            if not (isinstance(k, str) and re.fullmatch(KEY_RE, k)): F.append(f"{wl}: key (a-z0-9_-, English/ASCII)")
            elif k in item_keys[s]: F.append(f"{wl}: duplicate key '{k}'")
            else: item_keys[s].add(k)
            tv = _tv(it.get("title"), codes)
            if tv is None or not all(x.strip() for x in tv): F.append(f"{wl}: title is missing (a string or an object per language code)")
            if "slug" in it:
                sv = it["slug"] if isinstance(it["slug"], dict) else {primary: it["slug"]}
                if not isinstance(sv, dict) or not set(sv) <= codes: F.append(f"{wl}: slug must be a string or an object per language code")
                else:
                    for code, x in sv.items():
                        if not (isinstance(x, str) and re.fullmatch(CSLUG_RE, x)): F.append(f"{wl}: slug {x} (a-z0-9-)")
                        elif (code, x) in slugs_l: F.append(f"{wl}: slug '{x}' ({code}) is already used on line {slugs_l[(code, x)]} – unique per language within the collection")
                        else: slugs_l[(code, x)] = ln
            elif d["dp"]: F.append(f"{wl}: slug is missing (the collection has detail pages)")
            pb = it.get("published", True)
            if not (isinstance(pb, bool) or (isinstance(pb, dict) and set(pb) <= codes and all(isinstance(x, bool) for x in pb.values()))): F.append(f"{wl}: published must be true/false (or an object per language code)")
            if "order" in it:
                o = it["order"]
                if not (isinstance(o, int) and not isinstance(o, bool) and o >= 1): F.append(f"{wl}: order must be a whole number ≥ 1")
                else:
                    if d["order"] != "manual": W.append(f"{wl}: order on an item of a collection with order \"{d['order']}\" (only used with manual)")
                    if o in orders: W.append(f"{wl}: order {o} is also on line {orders[o]}")
                    orders.setdefault(o, ln)
            sm_ = it.get("seo")
            if sm_ is None:
                if d["dp"]: F.append(f"{wl}: seo is missing (title + description: the item has a detail page)")
            elif not isinstance(sm_, dict): F.append(f"{wl}: seo must be an object (the keys of pages[].meta)")
            else:
                for x in set(sm_) - META_KEYS: F.append(f"{wl}: seo.{x} (only {', '.join(sorted(META_KEYS))})")
                for x in ("title", "description", "og_title", "og_description", "keywords"):
                    if x in sm_ and _tv(sm_[x], codes) is None: F.append(f"{wl}: seo.{x} must be a text or an object per language code")
                if d["dp"]:
                    for x in ("title", "description"):
                        if not sm_.get(x): F.append(f"{wl}: seo.{x} is missing (the item has a detail page)")
                for x, mx in (("title", 65), ("description", 160)):
                    v_ = _tv(sm_.get(x), codes) or []
                    if v_ and max(len(y) for y in v_) > mx: W.append(f"{wl}: seo.{x} {max(len(y) for y in v_)} characters (guideline ≤ {mx})")
                if "og_image" in sm_: media_ok(f"{wl}: seo.og_image", sm_["og_image"], ("image",))
                for x in ("noindex", "nofollow"):
                    if x in sm_ and not isinstance(sm_[x], bool): F.append(f"{wl}: seo.{x} must be true/false")
                if "canonical" in sm_ and not (sm_["canonical"] == "self" or str(sm_["canonical"]).startswith("http")): F.append(f"{wl}: seo.canonical must be self or a URL")
                sd = sm_.get("structured_data")
                if sd is not None:
                    for x in (sd if isinstance(sd, list) else [sd]):
                        if not isinstance(x, dict) or "@type" not in x or "@context" not in x: F.append(f"{wl}: seo.structured_data must be a JSON-LD object with @context and @type")
                    for r in re.findall(r'"media:([^"]+)"', json.dumps(sd)):
                        if r not in media: F.append(f"{wl}: seo.structured_data refers to unknown media:{r}")
            if "old_url" in it and not (isinstance(it["old_url"], str) and re.match(r"https?://", it["old_url"])): F.append(f"{wl}: old_url must be one URL (http/https)")
            fv = it.get("fields", {})
            if not isinstance(fv, dict): F.append(f"{wl}: fields must be an object key → value"); fv = {}
            for fk, v in fv.items():
                wf = f"{wl}: fields.{fk}"
                fd = d["fields"].get(fk)
                if not fd: F.append(f"{wf}: no field '{fk}' in collection {s}"); continue
                t = fd["type"]
                if v is None or v == "": continue
                if t in ("text", "longtext", "richtext"):
                    tv = _tv(v, codes)
                    if tv is None: F.append(f"{wf}: text or an object per language code"); continue
                    if t == "richtext":
                        for x in tv: editor_html_check(wf, x, fd.get("editor") or "default", F, W)   # spec change 63: without editor = the project's settings
                    elif any("<" in x and re.search(r"<\s*/?\s*(p|div|ul|ol|script)\b", x, re.I) for x in tv): W.append(f"{wf}: HTML in a {t} field (rich text belongs in a richtext field)")
                elif t == "number":
                    if isinstance(v, bool) or not isinstance(v, (int, float)): F.append(f"{wf}: a JSON number (not a string)")
                    elif isinstance(v, float) and not v.is_integer() and not fd.get("decimals"): F.append(f"{wf}: {v} has decimals, the field has no decimals: true")
                elif t == "options":
                    if v not in fd.get("_values", set()): F.append(f"{wf}: '{v}' is not a value of the options ({', '.join(sorted(fd.get('_values', [])))})")
                elif t == "date":
                    pat = r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}" if fd.get("time") else r"\d{4}-\d{2}-\d{2}"
                    if not (isinstance(v, str) and re.fullmatch(pat, v)): F.append(f"{wf}: '{v}' – date as {'YYYY-MM-DDTHH:MM' if fd.get('time') else 'YYYY-MM-DD'}")
                elif t in ("image", "video", "audio", "file"): media_ok(wf, v, (t,))
                elif t == "icon": media_ok(wf, v, ("icon",), svg=True)
                elif t == "album":
                    if not (isinstance(v, str) and v.startswith("album:") and v[6:] in albums): F.append(f"{wf}: must be album:<slug> of sm-package.json → albums")
                elif t == "link":
                    if not isinstance(v, str): F.append(f"{wf}: a link is one string"); continue
                    if v.startswith("page:"): prefs.add((wf, v[5:].split("#")[0]))
                    elif v.startswith("media:"): media_ok(wf, v, ("file", "image", "video", "audio"))
                    elif not re.match(r"(https?://|mailto:|tel:|#)", v): F.append(f"{wf}: '{v}' – page:<slug>, a URL or media:<id>")
            for fk, fd in d["fields"].items():
                if fd.get("required") and fv.get(fk) in (None, "", [], {}): W.append(f"{wl}: required field {fk} is empty")
            cv = it.get("categories", [])
            if d["cats"] and cv == []: W.append(f"{wl}: no category – a list only shows items in a chosen category, so this item is in no list (a collection without categories gets one default category from the import; Q65 d)")
            if not (isinstance(cv, list) and all(isinstance(x, str) for x in cv)): F.append(f"{wl}: categories must be a list of category keys")
            else:
                for x in cv:
                    if x not in d["cats"]: F.append(f"{wl}: category '{x}' does not exist in collection {s}")
            ftv = it.get("filters", {})
            if not isinstance(ftv, dict): F.append(f"{wl}: filters must be an object filter key → true/false")
            else:
                for x, b in ftv.items():
                    if x not in d["filters"]: F.append(f"{wl}: filter '{x}' does not exist in collection {s}")
                    elif not isinstance(b, bool): F.append(f"{wl}: filters.{x} must be true/false")
            rv = it.get("relations", {})
            if not isinstance(rv, dict): F.append(f"{wl}: relations must be an object relation key → item keys"); continue
            for x, v in rv.items():
                rl = d["rels"].get(x)
                if not rl: F.append(f"{wl}: relation '{x}' does not exist in collection {s}"); continue
                if rl.get("multiple"):
                    if not (isinstance(v, list) and all(isinstance(y, str) for y in v)): F.append(f"{wl}: relations.{x} must be a list of item keys (multiple: true)"); continue
                    vs = v
                else:
                    if not isinstance(v, str): F.append(f"{wl}: relations.{x} must be one item key (multiple: false)"); continue
                    vs = [v]
                for y in vs: pending.append((wl, x, rl.get("collection"), y))
        if d["order"] == "manual" and lines and not orders: ok.append(f"collection {s}: manual order = the order of the file")
    for wl, x, tgt, y in pending:
        if tgt in item_keys and y not in item_keys[tgt]: F.append(f"{wl}: relations.{x}: item '{y}' does not exist in collections/{tgt}.jsonl")
    for where, pslug in sorted(prefs):
        if pslug not in slugs: F.append(f"{where}: page:{pslug} does not exist in sm-package.json → pages")
    if defs:
        rp = os.path.join(pkg, "report.md")
        if os.path.exists(rp) and not re.search(r"collection|collectie", open(rp, encoding="utf-8").read(), re.I): W.append("report.md does not say that the project needs the Collections module (dynamic content) of the platform (spec change 56)")
        ok.append(f"{len(defs)} collection(s) (spec change 56): " + ", ".join(f"{s} ({len(d['fields'])} fields, {len(d['cats'])} categories, {len(d['filters'])} filters, {len(d['rels'])} relations, {len(item_keys.get(s, ()))} items)" for s, d in defs.items()) + f"; {n_items} item lines checked")

# ---- rich text with the block editor: presets and allowed HTML (spec change 63, Q70) ----------------------------
INLINE_TAGS = {"strong", "em", "u", "s", "sub", "sup", "a", "br", "span"}
TEXT_BLOCKS = {"inline": {"p"}, "basic": {"p", "ul", "ol", "li"}, "heading": {"h2", "h3", "h4", "h5", "h6"},
               "default": {"p", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li"}}
TEXT_BLOCKS["full"] = TEXT_BLOCKS["default"]
FULL_ONLY = {"img", "figure", "iframe", "div", "hr"}   # image, row of images, embed, buttons / columns / custom embed, divider
NO_BLOCK_YET = {"blockquote", "figcaption", "table", "thead", "tbody", "tfoot", "tr", "td", "th", "caption"}
EMBED_SRC_RE = re.compile(r"https://(www\.youtube\.com/embed/|youtube\.com/embed/|player\.vimeo\.com/video/|www\.google\.[a-z.]+/maps/embed|google\.[a-z.]+/maps/embed)\S*")
COLUMN_WIDTHS = ("1-1", "1-2", "2-1", "1-3", "3-1", "1-1-1", "1-2-1", "2-1-1", "1-1-2", "1-1-1-1")
IFRAME_ATTRS = {"src", "title", "width", "height", "allow", "allowfullscreen", "frameborder", "loading", "referrerpolicy"}
EDCTX = {"media": {}, "buttons": set(), "item_refs": [], "n": 0, "presets": {}}   # filled in main; item_refs checked after the collections are read

def editor_html_check(where, html_, preset, F, W):
    """A rich text value against the allowed HTML of its editor preset (spec change 63 c, e). full = text, images, a row of 2–4 images,
    embeds (YouTube, Vimeo, Google Maps), a row of 1–4 buttons, a divider and columns; the import turns it into blocks of Editor.js."""
    if not isinstance(html_, str) or not html_.strip() or html_.startswith("item:"): return
    if preset not in EDITORS: return   # reported with the field
    EDCTX["n"] += 1; EDCTX["presets"][preset] = EDCTX["presets"].get(preset, 0) + 1
    soup = BeautifulSoup(html_, "html.parser"); bad, warn = [], set()
    def err(m):
        if m not in bad: bad.append(m)
    def link(a, in_btn=False):
        hr = a.get("href", "")
        if not hr: err("<a> without href"); return
        if hr.startswith("item:"):
            m = re.fullmatch(r"item:([a-z0-9][a-z0-9-]*)/([a-z0-9][a-z0-9_-]*)", hr)
            if not m: err(f"link {hr} – item:<collection>/<item-key>")
            else: EDCTX["item_refs"].append((where, m.group(1), m.group(2)))
        elif hr.startswith("media:"):
            mi = EDCTX["media"].get(hr[6:])
            if not mi: err(f"link {hr} does not exist in media.json")
            elif mi.get("type") != "file" and not in_btn: warn.add(f"link {hr} is a {mi.get('type')} – a link to media: is a document (type file)")
        elif hr.startswith("page:") and hr[5:].split("#")[0] not in EDCTX.get("pages", set()): err(f"link {hr} – no page {hr[5:].split('#')[0]} in sm-package.json → pages")
        elif hr.startswith(("/", "../")): warn.add(f"link {hr} – write page:<slug> for a page, item:<collection>/<key> for an item")
        elif not re.match(r"(page:[a-z0-9-]+(#\S*)?|https?://\S+|mailto:\S+|tel:\S+|#[\w-]+)$", hr): err(f"link {hr} – page:<slug>, item:<collection>/<key>, media:<id>, a full URL, mailto:, tel: or #anchor")
    def attrs_only(el, ok_):
        extra = [k for k in el.attrs if k not in ok_]
        if extra: err(f"<{el.name}> with {', '.join(extra)} – not in the allowed HTML of the text editor")
    def img_ok(el):
        attrs_only(el, {"src", "alt", "width", "height", "loading"})
        src = el.get("src", "")
        if not src.startswith("media:"): err(f"<img src=\"{src[:40]}\"> – an image in rich text is media:<id> (an image of media.json)")
        else:
            mi = EDCTX["media"].get(src[6:])
            if not mi: err(f"{src} does not exist in media.json")
            elif mi.get("type") != "image": err(f"{src} is a {mi.get('type')} – an <img> needs an image")
        if not (el.get("alt") or "").strip(): warn.add("an image without alt text")
    def walk(el, ctx):
        for ch in el.children:
            if not isinstance(ch, Tag): continue
            n = ch.name
            if n in NO_BLOCK_YET:
                if preset in ("default", "full"): warn.add(f"<{n}> has no block in the editor yet: " + {"blockquote": "the import makes plain paragraphs of a quote – on an own detail page a quote is an own component (quote)", "figcaption": "the import makes a paragraph below the image of a caption"}.get(n, "a table stays HTML the client cannot edit") + " (spec change 63 c)")
                else: err(f"<{n}> – not allowed with editor {preset}")
                walk(ch, ctx); continue
            if n in INLINE_TAGS:
                if n == "a":
                    if "c-btn" in (ch.get("class") or []):
                        if ctx != "btngroup": err("a button a.c-btn outside a <div class=\"c-btn-group\">")
                        attrs_only(ch, {"class", "href", "data-button-type", "target", "rel"})
                        if ch.get("class") != ["c-btn"]: err(f"button with class {' '.join(ch.get('class'))} – only c-btn (the look comes from data-button-type)")
                        bt = ch.get("data-button-type")
                        if not bt: err("a button without data-button-type")
                        elif EDCTX["buttons"] and bt not in EDCTX["buttons"]: err(f"button type '{bt}' is not in stylesheet.json → buttons[]")
                        link(ch, True)
                    else:
                        if ch.has_attr("class"): warn.add(f"<a class=\"{' '.join(ch['class'])}\"> – the text editor keeps no class on a link (lost at the first edit): style links in rich text via the field, e.g. .field-text a")
                        attrs_only(ch, {"href", "target", "rel", "title", "class"}); link(ch)
                elif n == "span": attrs_only(ch, {"data-sm-text-color"})
                else: attrs_only(ch, set())
                walk(ch, "inline"); continue
            if n == "div" and ch.get("data-sm-embed") is not None:
                if preset != "full": err(f"a custom embed (data-sm-embed) needs editor full")
                elif ch.get("data-sm-embed") != "custom": err("data-sm-embed=\"custom\"")
                warn.add("a custom embed (data-sm-embed=\"custom\") – only when it is really needed: the import turns on custom embeds for the field")
                continue   # the code itself is not checked
            if n in FULL_ONLY and preset != "full":
                err(f"<{n}{' class=' + chr(34) + ' '.join(ch.get('class') or []) + chr(34) if ch.get('class') else ''}> – images, buttons, embeds, columns and dividers need editor full (this field: {preset})"); continue
            if n not in FULL_ONLY and n not in TEXT_BLOCKS[preset]:
                err(f"<{n}> – not allowed with editor {preset}" + (" (headings: editor heading, default or full)" if n in ("h2", "h3", "h4", "h5", "h6") else " (lists: editor basic, default or full)" if n in ("ul", "ol", "li") else " (h1 is the page title)" if n == "h1" else "")); continue
            if n == "li" and ch.parent.name not in ("ul", "ol"): err("<li> outside a list")
            if n in ("ul", "ol") and ctx == "inline": err(f"<{n}> inside an inline element")
            if n in ("ul", "ol", "li", "p", "h2", "h3", "h4", "h5", "h6", "hr"):
                attrs_only(ch, {"start"} if n == "ol" else set())
                if n in ("p", "h2", "h3", "h4", "h5", "h6") and ch.find(["p", "ul", "ol", "div", "figure", "img", "iframe"] + [f"h{i}" for i in range(1, 7)]): err(f"block element inside <{n}>")
                walk(ch, "list" if n in ("ul", "ol", "li") else n); continue
            if ctx in ("inline", "list", "p", "h2", "h3", "h4", "h5", "h6"): err(f"<{n}> inside <{ctx if ctx not in ('inline', 'list') else 'a list or inline element'}> – a block of the editor stands on its own"); continue
            if n == "img": img_ok(ch); continue
            if n == "figure":
                imgs = ch.find_all("img", recursive=False)
                if ch.has_attr("data-sm-images"):
                    attrs_only(ch, {"data-sm-images"})
                    if not 2 <= len(imgs) <= 4: (err if len(imgs) > 4 else warn.add)(f"a row of images has {len(imgs)} image(s) – 2 to 4" + (" (one image: <img> or <figure> without data-sm-images)" if len(imgs) == 1 else ""))
                else:
                    attrs_only(ch, set())
                    if len(imgs) != 1: err(f"<figure> with {len(imgs)} images – one image, or a row of 2–4 with data-sm-images")
                for x in ch.find_all(True, recursive=False):
                    if x.name == "img": img_ok(x)
                    elif x.name == "figcaption": warn.add("<figcaption> has no block in the editor yet: the import makes a paragraph below the image (spec change 63 c)")
                    else: err(f"<{x.name}> in a <figure> – only <img>")
                continue
            if n == "iframe":
                attrs_only(ch, IFRAME_ATTRS)
                if not EMBED_SRC_RE.fullmatch(ch.get("src", "")): err(f"<iframe src=\"{ch.get('src', '')[:60]}\"> – only YouTube (youtube.com/embed), Vimeo (player.vimeo.com) or Google Maps (google.com/maps/embed); other code: data-sm-embed=\"custom\"")
                continue
            if n == "hr": attrs_only(ch, set()); continue
            if n == "div":
                if ch.get("class") == ["c-btn-group"] and len(ch.attrs) == 1:
                    kids = ch.find_all(True, recursive=False)
                    if any(not (k.name == "a" and "c-btn" in (k.get("class") or [])) for k in kids): err("a <div class=\"c-btn-group\"> holds only <a class=\"c-btn\" data-button-type=\"…\">")
                    if not 1 <= len(kids) <= 4: err(f"a row of buttons has {len(kids)} buttons – 1 to 4")
                    walk(ch, "btngroup"); continue
                if ch.has_attr("data-sm-columns"):
                    attrs_only(ch, {"data-sm-columns"})
                    if ctx == "column": err("columns inside columns – not possible in the editor"); continue
                    w_ = ch["data-sm-columns"]; cols_ = ch.find_all(True, recursive=False)
                    if w_ not in COLUMN_WIDTHS: err(f"data-sm-columns=\"{w_}\" – one of {', '.join(COLUMN_WIDTHS)}")
                    elif len(w_.split("-")) != len(cols_): err(f"data-sm-columns=\"{w_}\" has {len(w_.split('-'))} columns but {len(cols_)} children")
                    for col_ in cols_:
                        if col_.name != "div" or col_.attrs: err("a column is a <div> without attributes"); continue
                        walk(col_, "column")
                    continue
                err(f"<div{' class=' + chr(34) + ' '.join(ch.get('class') or []) + chr(34) if ch.get('class') else ''}> – own divs, classes and styles are not allowed in rich text (only c-btn-group, data-sm-columns or data-sm-embed)"); continue
    walk(soup, "root")
    for m in bad: F.append(f"{where}: {m} (editor {preset}; spec change 63)")
    for m in sorted(warn): W.append(f"{where}: {m}")

def editor_item_refs(F):
    """item:<collection>/<key> links in rich text point to an existing item of a collection with detail pages (spec change 63 d)."""
    seen = set()
    for where, col, key in EDCTX["item_refs"]:
        if (where, col, key) in seen: continue
        seen.add((where, col, key))
        c = EDCTX.get("cols", {}).get(col)
        if c is None: F.append(f"{where}: link item:{col}/{key} – no collection '{col}' in sm-package.json → collections[]"); continue
        if c.get("detail_pages") is False: F.append(f"{where}: link item:{col}/{key} – collection {col} has no detail pages"); continue
        if key not in {it.get("key") for _, it in ITEM_VALUES.get(col, [])}: F.append(f"{where}: link item:{col}/{key} – no item '{key}' in collections/{col}.jsonl")

def editor_checks(pkg, comps, F, W, ok):
    """Every rich text value of a component (defaults, placements, also in repeater rows) against the editor of its field."""
    def fn(where, d, v, in_row):
        if d.get("type") == "richtext":
            for x in (v.values() if isinstance(v, dict) else [v]): editor_html_check(where, x, d.get("editor") or "inline", F, W)
    for cid, c in comps.items():
        _walk_vals(c.get("fields", []), {d.get("name"): d.get("default") for d in c.get("fields", []) if isinstance(d, dict)}, fn, f"component {cid}")
    for pj_ in page_jsons(pkg):
        try: page = json.load(open(pj_, encoding="utf-8"))
        except Exception: continue
        for pl in page.get("components", []):
            c = comps.get(pl.get("component", "").split("/")[-1])
            if c: _walk_vals(c.get("fields", []), pl.get("fields") or {}, fn, f"{os.path.relpath(pj_, os.path.join(pkg, 'pages'))}: {c['id']}")
    editor_item_refs(F)
    if EDCTX["n"]: ok.append(f"rich text (spec change 63): {EDCTX['n']} value(s) checked against their editor (" + ", ".join(f"{k} {v}" for k, v in sorted(EDCTX["presets"].items())) + ")")

# ---- detail templates and lists of a collection (spec change 57) ----------------------------------------------
ITEM_BUILTIN = {"title": "text", "seo_title": "text", "seo_description": "text", "date_from": "itemdate", "date_to": "itemdate", "link": "itemlink"}
ITEM_ACCEPT = {"text": {"text", "longtext", "number", "options", "date", "itemdate"},
               "richtext": {"text", "longtext", "number", "options", "date", "itemdate", "richtext"},
               "image": {"image"}, "link": {"itemlink", "link", "file"}, "video": {"video"}, "audio": {"audio"}, "icon": {"icon"}, "album": {"album"},
               "option": {"options", "text"}, "color": {"options", "text"}}   # Q65 c: the item's value goes straight into the class/attribute
CLASS_VALUE_RE = re.compile(r"[a-z0-9-]+")
ITEM_VALUES = {}   # collection slug -> [(line number, item)], filled by detail_checks
ITEM_PAGES = {}    # pages/… file -> [(collection, item key, file:line)] of items with an own detail page (spec change 62), filled by collection_checks
LIST_KEYS = {"categories", "match", "filters", "order", "direction", "limit", "navigation", "random", "items", "load_more_text"}
NAV_VALUES = ("none", "pagination", "load_more", "scroll")
FILTER_TYPES = ("buttons", "buttons_multi", "select")
TPL_KEYS = {"key", "label", "file"}
DETAIL_KEYS = {"templates", "own_components_only"}
LINK_OK_RE = re.compile(r"(page:[a-z0-9-]+(#[^\s\"]*)?|media:\S+|item:link|https?://\S+|mailto:\S+|tel:\S+)")

def _cat_keys(cats):
    out = set()
    for c in cats or []:
        if isinstance(c, dict):
            out.add(c.get("key")); out |= _cat_keys(c.get("children"))
    return out

def _cat_children(cats, out=None):
    """category key -> keys of its direct children, over the whole tree."""
    out = {} if out is None else out
    for c in cats or []:
        if isinstance(c, dict):
            out[c.get("key")] = [x.get("key") for x in c.get("children") or [] if isinstance(x, dict)]
            _cat_children(c.get("children"), out)
    return out

def item_source_check(where, ftype, v, col, F, W, fdef=None):
    """A value item:<key> on a field of type ftype, for collection col (dict from collections[])."""
    key = v[5:]
    if ftype in ("option", "color") and col is not None and key in ITEM_BUILTIN:
        F.append(f"{where}: {v} – an {ftype} field takes its value only from an options or text field of the collection (Q65 c)"); return
    if col is None: F.append(f"{where}: {v} – item: values only on a detail template or in the row of a list (spec change 57)"); return
    fk = {f.get("key"): f.get("type") for f in col.get("fields") or [] if isinstance(f, dict)}
    kind = ITEM_BUILTIN.get(key) or fk.get(key)
    if kind is None: F.append(f"{where}: {v} – '{key}' is not a field of collection {col.get('slug')} (title, link, seo_title, seo_description, date_from, date_to or a key of fields[])"); return
    acc = ITEM_ACCEPT.get(ftype)
    if acc is None: F.append(f"{where}: {v} – a {ftype} field cannot take its value from the item (spec change 57)"); return
    if kind not in acc: F.append(f"{where}: {v} ({kind.replace('item', '') or kind}) does not fit a {ftype} field" + (" – HTML in a text field" if kind == "richtext" and ftype == "text" else "")); return
    if kind == "itemlink" and col.get("detail_pages") is False: F.append(f"{where}: item:link but collection {col.get('slug')} has no detail pages")
    if kind == "itemdate": W.append(f"{where}: {v} – the package does not fill date_from/date_to of an item (always empty for now, Q65 b)")
    if ftype == "richtext" and kind == "richtext" and fdef is not None:   # spec change 63: the same editor as the field of the item
        ce = next((f.get("editor") for f in col.get("fields") or [] if isinstance(f, dict) and f.get("key") == key), None)
        if ce and (fdef.get("editor") or "inline") != ce: W.append(f"{where}: {v} – editor {fdef.get('editor') or 'inline'} on the component field, {ce} on the field of the item: give both the same editor (spec change 63)")
    if ftype in ("option", "color"):   # Q65 c: the value of the item becomes a class or attribute value
        s_ = col.get("slug"); fd_ = next((f for f in col.get("fields") or [] if isinstance(f, dict) and f.get("key") == key), {})
        if kind == "options": vals = [(f"collections → {s_}.{key} option", o.get("value")) for o in fd_.get("options") or [] if isinstance(o, dict)]
        else: vals = [(f"collections/{s_}.jsonl:{ln}", (it.get("fields") or {}).get(key)) for ln, it in ITEM_VALUES.get(s_, [])]
        seen = set()
        for w_, x in vals:
            for y in (x.values() if isinstance(x, dict) else [x]):
                if y in (None, ""): continue
                if not (isinstance(y, str) and CLASS_VALUE_RE.fullmatch(y)): F.append(f"{w_}: '{y}' is used by {where} as a class/attribute value – only a-z, 0-9 and - (Q65 c)")
                else: seen.add(y)
        opts = (fdef or {}).get("options") if ftype == "option" else None
        if isinstance(opts, list) and seen - set(opts): W.append(f"{where}: {v} gives the value(s) {', '.join(sorted(seen - set(opts)))} that are not in data-sm-options ({'|'.join(opts)}) – the component CSS does not style them")

def list_settings_check(where, v, col, keys_of_items, F, W):
    if not isinstance(v, dict): F.append(f"{where}: the settings of a list are an object (categories, filters, order, limit …)"); return
    for k in set(v) - LIST_KEYS: F.append(f"{where}: unknown setting '{k}' ({', '.join(sorted(LIST_KEYS))})")
    if col is None: return
    s = col.get("slug"); cats = _cat_keys(col.get("categories")); fl = {f.get("key") for f in col.get("filters") or [] if isinstance(f, dict)}
    fk = {f.get("key"): f.get("type") for f in col.get("fields") or [] if isinstance(f, dict)}
    if "items" in v:
        if any(k in v for k in ("categories", "filters", "order")): F.append(f"{where}: items (a fixed selection) not together with categories/filters/order")
        if not (isinstance(v["items"], list) and v["items"] and all(isinstance(x, str) for x in v["items"])): F.append(f"{where}: items must be a list of item keys")
        else:
            for x in v["items"]:
                if keys_of_items is not None and x not in keys_of_items: F.append(f"{where}: items: '{x}' is not an item of collections/{s}.jsonl")
    if "categories" in v:
        if not (isinstance(v["categories"], list) and all(isinstance(x, str) for x in v["categories"])): F.append(f"{where}: categories must be a list of category keys")
        else:
            for x in v["categories"]:
                if x not in cats: F.append(f"{where}: categories: '{x}' is not a category of collection {s}")
    if "match" in v and v["match"] not in ("any", "all"): F.append(f"{where}: match must be any or all")
    if "filters" in v:
        if not isinstance(v["filters"], dict): F.append(f"{where}: filters must be an object filter-key → true/false")
        else:
            for k, x in v["filters"].items():
                if k not in fl: F.append(f"{where}: filters: '{k}' is not a filter of collection {s}")
                elif not isinstance(x, bool): F.append(f"{where}: filters.{k} must be true or false")
    if "order" in v:
        o = v["order"]
        if o == "manual":
            if col.get("order") != "manual": F.append(f"{where}: order manual but collection {s} has no manual order")
        elif isinstance(o, str) and o.startswith("field:"):
            if o[6:] not in fk: F.append(f"{where}: order {o}: '{o[6:]}' is not a field of collection {s}")
            elif fk[o[6:]] not in ("text", "number", "date", "options"): F.append(f"{where}: order {o}: only a text, number, date or options field")
        elif o not in ("title", "date_from"): F.append(f"{where}: order must be manual, title, date_from or field:<key>")
        if v.get("random"): W.append(f"{where}: random together with order – random wins in the platform")
    if "direction" in v and v["direction"] not in ("asc", "desc"): F.append(f"{where}: direction must be asc or desc")
    if "limit" in v and not (isinstance(v["limit"], int) and not isinstance(v["limit"], bool) and v["limit"] >= 0): F.append(f"{where}: limit must be a whole number ≥ 0 (0 = all)")
    if "navigation" in v:
        if v["navigation"] not in NAV_VALUES: F.append(f"{where}: navigation must be none, pagination, load_more or scroll")
        elif v["navigation"] != "none" and not v.get("limit"): W.append(f"{where}: navigation {v['navigation']} with limit 0 (all items on one page) has no effect")
    if "random" in v and not isinstance(v["random"], bool): F.append(f"{where}: random must be true or false")
    if "load_more_text" in v:
        t = v["load_more_text"]
        if not ((isinstance(t, str) and t.strip()) or (isinstance(t, dict) and t and all(isinstance(x, str) and x.strip() for x in t.values()))): F.append(f"{where}: load_more_text must be a text (string or object per language code)")
        elif v.get("navigation") != "load_more": W.append(f"{where}: load_more_text without navigation load_more has no effect")

def _walk_vals(defs, vals, fn, where, in_row=False):
    """fn(where, definition, value, in_repeater_row) for every value, also in repeater rows (with block types)."""
    by = {d.get("name"): d for d in defs or [] if isinstance(d, dict)}
    for k, v in (vals or {}).items():
        d = by.get(k)
        if d is None: continue
        if d.get("type") == "repeater" and isinstance(v, list):
            for i, row in enumerate(v):
                if not isinstance(row, dict): continue
                fs = next((b.get("fields") for b in d.get("blocks") or [] if b.get("name") == row.get("_block")), None) if d.get("blocks") else d.get("fields")
                _walk_vals(fs, row, fn, f"{where}.{k}[{i}]", True)
        else: fn(f"{where}.{k}", d, v, in_row)

def detail_checks(pkg, sm, comps, all_html, F, W, ok):
    cols = {c.get("slug"): c for c in sm.get("collections") or [] if isinstance(c, dict)}
    item_keys = {}
    for s in cols:
        p = os.path.join(pkg, "collections", f"{s}.jsonl"); ks = set(); ITEM_VALUES[s] = []
        if os.path.exists(p):
            for ln, line in enumerate(open(p, encoding="utf-8"), 1):
                try: it_ = json.loads(line); ks.add(it_.get("key")); ITEM_VALUES[s].append((ln, it_))
                except Exception: pass
        item_keys[s] = ks
    page_files = {p.get("file") for p in sm.get("pages", []) if p.get("file")}
    tpl_files = {}   # rel file -> collection slug
    n_tpl = 0
    own_of = {}   # collection -> item keys with an own detail page (spec change 62)
    for f_, its_ in ITEM_PAGES.items():
        for s_, k_, _ in its_: own_of.setdefault(s_, set()).add(k_)
    for s, c in cols.items():
        w = f"collection {s}"; d = c.get("detail")
        rest = len(item_keys.get(s, ())) - len(own_of.get(s, ()))   # items that need the template
        if d is None:
            if c.get("detail_pages", True) and rest > 0: W.append(f"{w}: detail_pages without detail.templates – {rest} item(s) without an own page get no detail page yet (the redirects of old_url go to the collection page; spec change 57)")
            continue
        if c.get("detail_pages") is False: F.append(f"{w}: detail without detail_pages"); continue
        if not isinstance(d, dict) or set(d) - DETAIL_KEYS: F.append(f"{w}: detail must be {{\"templates\": [...], \"own_components_only\"?: true}}"); continue
        if "own_components_only" in d and not isinstance(d["own_components_only"], bool): F.append(f"{w}: detail.own_components_only must be true/false")
        ts = d.get("templates")
        if ts is None:
            if rest > 0: W.append(f"{w}: no detail.templates – {rest} item(s) without an own page (detail.file) get no detail page (spec change 62)")
            continue
        if not isinstance(ts, list) or not ts: F.append(f"{w}: detail.templates must be a list with one template"); continue
        if len(ts) > 1: F.append(f"{w}: only one detail template per collection for now (spec change 57; more templates later)")
        for i, t in enumerate(ts):
            wt = f"{w}: detail.templates[{i}]"
            if not isinstance(t, dict): F.append(f"{wt} must be an object {{key, label, file}}"); continue
            for k in set(t) - TPL_KEYS: F.append(f"{wt}: unknown key '{k}'")
            if not (isinstance(t.get("key"), str) and re.fullmatch(KEY_RE, t["key"])): F.append(f"{wt}: key (a-z0-9_-)")
            if not (isinstance(t.get("label"), str) and t["label"].strip()): F.append(f"{wt}: label (the name of the template in the CMS, English)")
            elif non_english(t["label"]): W.append(f"{wt}: label \"{t['label']}\" does not look English (spec change 49)")
            f = t.get("file")
            if not (isinstance(f, str) and re.fullmatch(r"pages/[a-z0-9][a-z0-9-]*\.json", f)): F.append(f"{wt}: file must be pages/<name>.json"); continue
            if f in page_files: F.append(f"{wt}: {f} is also a page of pages[] – a detail template is not a page of the menu"); continue
            if f in tpl_files: F.append(f"{wt}: {f} is already the template of collection {tpl_files[f]}"); continue
            if not os.path.exists(os.path.join(pkg, f)): F.append(f"{wt}: {f} is missing"); continue
            tpl_files[f] = s; n_tpl += 1
            try: pj = json.load(open(os.path.join(pkg, f), encoding="utf-8"))
            except Exception: continue
            want = f"{s}/{t.get('key')}"
            if pj.get("template") != want: F.append(f"{f}: \"template\": \"{want}\" is missing (it is the detail template of collection {s})")
            if "page" in pj: F.append(f"{f}: a detail template has \"template\", not \"page\"")
            if "meta" in pj: W.append(f"{f}: meta in a detail template is ignored – the SEO of a detail page comes from seo of the item")
    # own (freeflow) detail pages of items (spec change 62, Q69)
    item_files = {}   # rel file -> collection slug
    for f, its_ in sorted(ITEM_PAGES.items()):
        s, k, wl = its_[0]
        if len(its_) > 1: F.append(f"{f}: the own page of {len(its_)} items ({', '.join(x[2] for x in its_[:3])}) – one file per item"); item_files[f] = s; continue
        if f in page_files: F.append(f"{wl}: detail.file {f} is also a page of pages[] – an own detail page is not in pages[] or the menu"); continue
        if f in tpl_files: F.append(f"{wl}: detail.file {f} is the detail template of collection {tpl_files[f]}"); continue
        if not os.path.exists(os.path.join(pkg, f)): F.append(f"{wl}: detail.file {f} is missing"); continue
        item_files[f] = s
        try: pj = json.load(open(os.path.join(pkg, f), encoding="utf-8"))
        except Exception: continue
        want = f"{s}/{k}"
        if pj.get("item") != want: F.append(f"{f}: \"item\": \"{want}\" is missing (it is the own detail page of item {k} of collection {s}; spec change 62)")
        for x in ("page", "template"):
            if x in pj: F.append(f"{f}: an own detail page has \"item\", not \"{x}\"")
        if "meta" in pj: W.append(f"{f}: meta on an own detail page is ignored – the SEO of a detail page comes from seo of the item")
        for pl in pj.get("components") or []:
            cid_ = (pl.get("component") or "").split("/")[-1]
            if cid_ not in comps: F.append(f"{f}: component {cid_} does not exist")
            elif comps[cid_].get("type") != "content" or pl.get("type", "content") != "content": F.append(f"{f}: {cid_} – only content components (header and footer come from layout)")
        if not pj.get("components"): W.append(f"{f}: no components")
        if not f.startswith(f"pages/{s}/"): W.append(f"{f}: recommended path pages/{s}/{k}.json")
    if item_files: ok.append(f"own detail pages (spec change 62): {len(item_files)} – " + ", ".join(sorted(item_files)))
    detail_files = dict(tpl_files); detail_files.update(item_files)   # every detail page (template or own page) -> its collection
    for pj_ in page_jsons(pkg):
        rel = os.path.relpath(pj_, pkg).replace(os.sep, "/")
        if rel in page_files or rel in tpl_files: continue
        if rel in item_files or rel in ITEM_PAGES: continue
        try: pj = json.load(open(pj_, encoding="utf-8"))
        except Exception: continue
        if "item" in pj: F.append(f"{rel}: \"item\": \"{pj['item']}\" but no item has it as detail.file in its .jsonl (spec change 62)"); continue
        try: pj = json.load(open(pj_, encoding="utf-8"))
        except Exception: continue
        if "template" in pj: F.append(f"{rel}: \"template\": \"{pj['template']}\" but no collection has it in detail.templates")
        else: W.append(f"{rel}: not a page of pages[] and not a detail template (not imported)")
    # lists in the HTML and in component.json
    n_lists = 0
    controls = {}   # (component, list) -> {"button", "filterbar"}
    list_pl = {}    # (component, list) -> [(where, settings or None, on a detail template)]
    for cid, c in comps.items():
        hp = os.path.join(pkg, "components", cid, "component.html")
        if not os.path.exists(hp): continue
        r = BeautifulSoup(open(hp, encoding="utf-8").read(), "html.parser").find(True)
        if r is None: continue
        defs = {d.get("name"): d for d in c.get("fields", []) if isinstance(d, dict)}
        for el in r.find_all(attrs={"data-sm-collection": True}):
            if not el.has_attr("data-sm-list"): F.append(f"component {cid}: data-sm-collection without data-sm-list=\"<name>\" (spec change 57)")
        for el in r.find_all(attrs={"data-sm-source": True}):
            if not el.has_attr("data-sm-field"): F.append(f"component {cid}: data-sm-source without data-sm-field")
        for lst in ([r] if r.has_attr("data-sm-list") else []) + r.find_all(attrs={"data-sm-list": True}):
            n = lst["data-sm-list"]; n_lists += 1; wl = f"component {cid}: list '{n}'"
            if lst is r: F.append(f"{wl} on the root – a list sits in a block"); continue
            if lst.has_attr("data-sm-block"): F.append(f"{wl}: the list is not the block itself – put it inside a block")
            elif not lst.find_parent(attrs={"data-sm-block": True}): F.append(f"{wl} is not in a block")
            if lst.find_parent(attrs={"data-sm-repeater": True}) or lst.find_parent(attrs={"data-sm-item": True}): F.append(f"{wl} inside a repeater or a row – no list in a list or a repeater")
            if lst.has_attr("data-sm-repeater"): F.append(f"{wl}: data-sm-repeater and data-sm-list on one element")
            col = lst.get("data-sm-collection")
            if not col: F.append(f"{wl} without data-sm-collection")
            elif col not in cols: F.append(f"{wl}: collection '{col}' is not in sm-package.json → collections[]")
            rows = [it for it in lst.find_all(attrs={"data-sm-item": True}) if it.find_parent(attrs={"data-sm-list": True}) is lst and not any(p.has_attr("data-sm-item") for p in it.parents if p is not lst and lst in p.parents)]
            if len(rows) != 1: F.append(f"{wl}: {len(rows)} row templates (data-sm-item) – a list has exactly one; the platform (and the preview) repeat it for the items")
            for it in rows[:1]:
                if (it.get("data-sm-item") or "").strip(): F.append(f"{wl}: the row template has a block type – a list has one kind of row")
                for bad, what in (("data-sm-repeater", "a repeater"), ("data-sm-form", "a form"), ("data-sm-integration", "an embed"), ("data-sm-list", "a list")):
                    if it.find(attrs={bad: True}): F.append(f"{wl}: {what} in the row – not possible in a list row")
            d = defs.get(n)
            if not d or d.get("type") != "list": F.append(f"{wl} is not a field of type list in component.json (run extract_fields.py)"); continue
            if d.get("collection") != col: F.append(f"{wl}: collection in component.json ({d.get('collection')}) ≠ data-sm-collection ({col})")
            cd = cols.get(col)
            for fd in d.get("fields") or []:
                wf = f"component {cid}: {n}.{fd.get('name')}"
                if "default" not in fd or fd.get("default") in ("", None): W.append(f"{wf}: row field without a source (item:<key>) or a fixed value"); continue
                v = fd["default"]
                if isinstance(v, str) and v.startswith("item:"): item_source_check(wf, fd.get("type"), v, cd, F, W, fd)
            if "default" in d: list_settings_check(f"component {cid}: {n} (default)", d["default"], cd, item_keys.get(col), F, W)
        # load more, scroll and filters on the website (spec change 58, Q67)
        lists_here = {l_["data-sm-list"]: l_ for l_ in r.find_all(attrs={"data-sm-list": True})}
        def in_list_block(el, n):
            b = lists_here[n].find_parent(attrs={"data-sm-block": True})
            return b is not None and el.find_parent(attrs={"data-sm-block": True}) is b
        def control_place(el, n, what):
            if n not in lists_here: F.append(f"component {cid}: {what} '{n}': no list data-sm-list=\"{n}\" in the component (spec change 58)"); return False
            if el.find_parent(attrs={"data-sm-list": True}) or el.find_parent(attrs={"data-sm-item": True}): F.append(f"component {cid}: {what} '{n}' inside the list or a row – put it outside the row, in the block of the list (e.g. below the grid)")
            elif not in_list_block(el, n): F.append(f"component {cid}: {what} '{n}' is not in the block of the list – it sits in the same data-sm-block as data-sm-list=\"{n}\"")
            return True
        def text_field(el, where):
            f_ = el.get("data-sm-field")
            if not f_: F.append(f"{where} without data-sm-field – its text is a text field (editable and translatable in the CMS)")
            elif f_ in defs and defs[f_].get("type") != "text": F.append(f"{where}: field '{f_}' is {defs[f_].get('type')} – a plain text field")
        for btn in r.find_all(attrs={"data-sm-load-more": True}):
            n = btn["data-sm-load-more"]; wb = f"component {cid}: load-more button '{n}'"
            if not control_place(btn, n, "load-more button"): continue
            text_field(btn, wb)
            if btn.name != "button": W.append(f"{wb} on a <{btn.name}> – use a <button> (the import sets type=\"button\")")
            controls.setdefault((cid, n), set()).add("button")
        for fb in r.find_all(attrs={"data-sm-filterbar": True}):
            n = fb["data-sm-filterbar"]; wf = f"component {cid}: filter bar '{n}'"
            if not control_place(fb, n, "filter bar"): continue
            controls.setdefault((cid, n), set()).add("filterbar")
            if fb.has_attr("data-sm-logic") and fb["data-sm-logic"] not in ("and", "or"): F.append(f"{wf}: data-sm-logic must be and or or")
            groups = fb.find_all(attrs={"data-sm-filter-group": True})
            if not groups: F.append(f"{wf} without a group data-sm-filter-group=\"<category-key>\""); continue
            cd = cols.get(lists_here[n].get("data-sm-collection")) or {}
            kids = _cat_children(cd.get("categories"))
            for g in groups:
                k = g["data-sm-filter-group"]; wg = f"{wf}: group '{k}'"
                if k not in kids: F.append(f"{wg}: '{k}' is not a category of collection {cd.get('slug')}")
                elif not kids[k]: F.append(f"{wg}: category '{k}' has no subcategories – a filter group is a main category with children (give flat categories a main category above them; items name only their subcategory)")
                ty = g.get("data-sm-filter-type")
                if ty not in FILTER_TYPES: F.append(f"{wg}: data-sm-filter-type must be buttons, buttons_multi or select")
                if g.has_attr("data-sm-logic") and g["data-sm-logic"] not in ("and", "or"): F.append(f"{wg}: data-sm-logic must be and or or")
                alls = g.find_all(attrs={"data-sm-filter-all": True})
                if len(alls) != 1: F.append(f"{wg}: {len(alls)} elements with data-sm-filter-all – exactly one template (the button or option \"All\"); the platform makes one per subcategory"); continue
                t_ = alls[0]
                if ty == "select" and not (t_.name == "option" and t_.find_parent("select") is not None): F.append(f"{wg}: a select group has the <option> \"All\" in a <select> as its template")
                if ty in ("buttons", "buttons_multi") and t_.name != "button": W.append(f"{wg}: the template is a <{t_.name}> – use a <button>")
                text_field(t_, f"{wg}: the template data-sm-filter-all")
                for x in g.find_all(attrs={"data-sm-field": True}):
                    if x is not t_: F.append(f"{wg}: '{x['data-sm-field']}' – only the template has a data-sm-field; other buttons/options are examples for the preview and the import leaves them out")
        for x in r.find_all(attrs={"data-sm-filter-group": True}):
            if not x.find_parent(attrs={"data-sm-filterbar": True}): F.append(f"component {cid}: group '{x['data-sm-filter-group']}' outside a data-sm-filterbar")
        for x in r.find_all(attrs={"data-sm-filter-all": True}):
            if not x.find_parent(attrs={"data-sm-filter-group": True}): F.append(f"component {cid}: data-sm-filter-all outside a data-sm-filter-group")
    # item: values on templates and pages
    lay_ids = set((sm.get("layout") or {}).get("header") or []) | set((sm.get("layout") or {}).get("footer") or [])
    comp_cols, on_page = {}, {}   # component -> collections of the templates it holds item: values for; -> regular pages
    regular_use, detail_use, own_use = {}, {}, {}   # component -> regular pages; -> collections of its detail pages; collection -> components on own pages
    def top_item_values(c, vals):
        out = []
        for d in c.get("fields", []):
            if d.get("type") in ("list", "repeater", "form"): continue
            v = vals.get(d.get("name"), d.get("default"))
            if isinstance(v, str) and v.startswith("item:") and "/" not in v: out.append((d, v))   # item:<collection>/<key> is a link, not a source
        return out
    for cid in lay_ids:
        c = comps.get(cid)
        if c and top_item_values(c, {}): F.append(f"component {cid}: item: values in a layout component (header/footer) – only on a detail template")
    for pj_ in page_jsons(pkg):
        rel = os.path.relpath(pj_, pkg).replace(os.sep, "/")
        try: page = json.load(open(pj_, encoding="utf-8"))
        except Exception: continue
        tcol = detail_files.get(rel)
        for pl in page.get("components", []):
            cid = pl.get("component", "").split("/")[-1]; c = comps.get(cid)
            if not c: continue
            vals = pl.get("fields") or {}
            tv = top_item_values(c, vals)
            if tv:
                if tcol is None: F.append(f"{rel}: {cid} has item: values ({', '.join(v for _, v in tv[:3])}) – a component with values from the item belongs to the detail pages of a collection (template or own page), not to a regular page (spec changes 57, 62)")
                else:
                    comp_cols.setdefault(cid, set()).add(tcol)
                    for d, v in tv:
                        item_source_check(f"{rel}: {cid}.{d.get('name')}", d.get("type"), v, cols.get(tcol), F, W, d)
                        dv = d.get("default")
                        if dv not in (None, v) and not (isinstance(dv, str) and dv == v): F.append(f"component {cid}: {d.get('name')}: default ≠ {v} – the source belongs to the field of the component (all placements)")
            elif tcol is None: on_page.setdefault(cid, []).append(rel)
            if tcol is None: regular_use.setdefault(cid, set()).add(rel)
            else: detail_use.setdefault(cid, set()).add(tcol)
            if rel in item_files: own_use.setdefault(tcol, set()).add(cid)
            def fn(where, d, v, in_row):
                if isinstance(v, str) and v.startswith("item:") and in_row: F.append(f"{rel}: {where[len(cid) + 1:] if where.startswith(cid) else where}: {v} in a repeater row – a value from the item only on a field of the component itself or in the row of a list (Q65 a)")
            _walk_vals(c.get("fields", []), vals, fn, cid)
            for d in c.get("fields", []):
                if d.get("type") == "list": list_pl.setdefault((cid, d.get("name")), []).append((f"{rel}: {cid}.{d.get('name')}", vals.get(d.get("name")), tcol is not None))
                if d.get("type") == "list" and d.get("name") in vals:
                    list_settings_check(f"{rel}: {cid}.{d['name']}", vals[d["name"]], cols.get(d.get("collection")), item_keys.get(d.get("collection")), F, W)
    # per list over all placements: fixed selection (Q66 a), load more / scroll (spec change 58)
    for cid, c in comps.items():
        for d in c.get("fields", []):
            if not isinstance(d, dict) or d.get("type") != "list": continue
            n = d.get("name"); dflt = d.get("default") if isinstance(d.get("default"), dict) else {}
            sets = [(w, v if isinstance(v, dict) else dflt, tpl) for w, v, tpl in list_pl.get((cid, n)) or []] or [(f"component {cid}: {n} (default)", dflt, False)]
            fixed = [w for w, st_, _ in sets if "items" in st_]
            if fixed and len(fixed) != len(sets):
                query = [w for w, st_, _ in sets if "items" not in st_]
                F.append(f"component {cid}: list '{n}': a fixed selection (items) on {', '.join(fixed[:2])} and a query on {', '.join(query[:2])} – manual selection is a setting of the list field (all placements): make two components (spec change 58 f, Q66 a)")
            ctl = controls.get((cid, n), set())
            cd_ = cols.get(d.get("collection")) or {}
            if cd_ and cd_.get("order", "newest") == "newest":
                for w, st_, tpl in sets:
                    if "order" not in st_ and "items" not in st_ and not st_.get("random"): W.append(f"{w}: no order on a list of collection {cd_.get('slug')} (order newest) – a list always sorts by a setting and \"newest first\" (creation order) does not exist there: the import takes title A–Z; set order (title, field:<date field> + direction desc, …) (Q65 b)")
            for w, st_, tpl in sets:
                nav = st_.get("navigation", "none")
                if nav == "load_more" and "button" not in ctl and not st_.get("load_more_text"): W.append(f"{w}: navigation load_more without a load-more button (data-sm-load-more=\"{n}\") and without load_more_text – the import falls back to pagination (spec change 58)")
                if nav == "load_more" and "button" in ctl and st_.get("load_more_text"): W.append(f"{w}: load_more_text is ignored – the text of the load-more button of the component counts")
                if "button" in ctl and nav != "load_more": W.append(f"{w}: the component has a load-more button but navigation is {nav} – the button stays hidden (navigation load_more + limit)")
                if tpl and nav in ("load_more", "scroll"): W.append(f"{w}: navigation {nav} on a detail template – loading more does not leave out the current item (known): use a fixed limit without navigation")
            if ctl or any(st_.get("navigation") in ("load_more", "scroll") for _, st_, _ in sets):
                jsf = (c.get("files") or {}).get("js")
                jsp = os.path.join(pkg, "components", cid, jsf) if jsf else None
                if jsp and os.path.exists(jsp):
                    js_ = open(jsp, encoding="utf-8").read()
                    if "sm-list:change" not in js_ and "MutationObserver" not in js_: W.append(f"component {cid}: list '{n}' loads new items on the website (load more, scroll or filters) – component JS that works on the items follows them with the event sm-list:change on the list or a MutationObserver (spec change 58 d)")
    for cid, cs in comp_cols.items():
        if len(cs) > 1: F.append(f"component {cid}: item: values on the detail pages of {len(cs)} collections ({', '.join(sorted(cs))}) – one component per collection")
        if cid in on_page: F.append(f"component {cid}: holds item: values on a detail page and also stands on {', '.join(on_page[cid][:2])} – make an own component for the detail pages (spec change 57)")
    for cid, c in comps.items():
        if cid not in comp_cols and cid not in lay_ids and top_item_values(c, {}): F.append(f"component {cid}: item: values in component.json but it is on no detail page")
    # components of the detail pages (spec change 62 d): only on detail pages of one collection = linked to that collection
    linked = {cid: next(iter(cs)) for cid, cs in detail_use.items() if len(cs) == 1 and cid not in regular_use and cid not in lay_ids}
    for s, c in cols.items():
        if linked and any(v == s for v in linked.values()): ok.append(f"collection {s}: components of the detail pages (the import links them to the collection): " + ", ".join(sorted(k for k, v in linked.items() if v == s)))
        if isinstance(c.get("detail"), dict) and c["detail"].get("own_components_only") is True:
            for cid in sorted(own_use.get(s, ())):
                if linked.get(cid) != s:
                    where_ = sorted(regular_use.get(cid, ()))[:2] or sorted(detail_use.get(cid, set()) - {s})[:2]
                    F.append(f"collection {s}: detail.own_components_only but the own detail pages use {cid}, which also stands on {', '.join(where_)} – with own_components_only an own page uses only components of the detail pages of the collection (spec change 62 d)")
    # link values (spec change 57 g)
    anchors = set(re.findall(r'data-sm-anchor="([^"]+)"', all_html))
    def link_ok(v):
        if not isinstance(v, str) or v == "": return True
        if v.startswith("#"): return v[1:] in anchors
        return bool(LINK_OK_RE.fullmatch(v))
    bad = []
    def lf(where, d, v, in_row):
        if d.get("type") == "link":
            for x in (v.values() if isinstance(v, dict) else [v]):
                if not link_ok(x): bad.append(f"{where} = {x}")
    for cid, c in comps.items():
        _walk_vals(c.get("fields", []), {d.get("name"): d.get("default") for d in c.get("fields", []) if isinstance(d, dict)}, lf, f"component {cid}")
    for pj_ in page_jsons(pkg):
        try: page = json.load(open(pj_, encoding="utf-8"))
        except Exception: continue
        for pl in page.get("components", []):
            c = comps.get(pl.get("component", "").split("/")[-1])
            if c: _walk_vals(c.get("fields", []), pl.get("fields") or {}, lf, f"{os.path.relpath(pj_, os.path.join(pkg, 'pages'))}: {c['id']}")
    for b in sorted(x for x in set(bad) if re.search(r" = item:[a-z0-9-]+/", x)): F.append(f"{b}: a link to one item (item:<collection>/<key>) exists only in rich text for now – in a link field use page:<collection page> (spec change 63 d)")
    bad = [x for x in bad if not re.search(r" = item:[a-z0-9-]+/", x)]
    for b in sorted(set(bad)): F.append(f"{b}: not a valid link – page:<slug>, media:<id>, item:link, a full URL, mailto:, tel: or #<anchor> of a data-sm-anchor; a placeholder such as #facebook is refused by the platform (\"url must be a full url\"): fill in the real URL or leave the field/block out")
    if n_tpl or n_lists: ok.append(f"collections in components (spec change 57): {n_tpl} detail template(s), {n_lists} list(s)")
    if controls: ok.append(f"load more and filters on the website (spec change 58): {sum('button' in v for v in controls.values())} load-more button(s), {sum('filterbar' in v for v in controls.values())} filter bar(s)")

ALBUM_CONTAINERS = {"div", "ul", "ol", "section", "article", "aside", "nav", "figure", "li", "header", "footer", "main", "dl"}
ALBUM_MARKERS = ("data-sm-field", "data-sm-repeater", "data-sm-item", "data-sm-block", "data-sm-option", "data-sm-list", "data-sm-form", "data-sm-album")

def album_slug(v):
    """The value of an album field: the slug of sm-package.json → albums, or album:<slug> (spec change 64 a)."""
    return v[6:] if isinstance(v, str) and v.startswith("album:") else v

def album_value(where, v, kind, albums, media_l, F, W):
    if isinstance(v, str) and v.startswith("item:"): return   # an album of the item on a detail page: detail_checks
    s_ = album_slug(v)
    if not (isinstance(s_, str) and s_ in albums): F.append(f"{where}: album '{v}' is not in sm-package.json → albums (value = the album slug or album:<slug>)"); return
    its = [m for m in media_l if isinstance(m, dict) and m.get("album") == s_]
    mine = [m for m in its if (m.get("type") == "file") == (kind == "file")]
    if not mine: W.append(f"{where}: album '{s_}' has no {'documents (media.json type file)' if kind == 'file' else 'images'} – the {'list' if kind == 'file' else 'gallery'} is empty after the import")
    other = len(its) - len(mine)
    if other: W.append(f"{where}: album '{s_}' also holds {other} item(s) of another type than the item template ({'documents' if kind != 'file' else 'images'}) – an {kind} album shows only {'images' if kind != 'file' else 'documents'}; put them in their own album")

def album_checks(pkg, comps, media_l, albums, F, W, ok):
    """Album lists (field type album, spec change 64): the container is a block element, its FIRST child element is the item template;
    with an <img> it is an image album (src, alt, width/height and a href/data-* to the same image become the item's variables),
    without one a document album (the a href becomes the file, a link with only text gets the file name). The import fills the
    container with every item of the album in the order of media.json; the other children are examples for the preview."""
    by_src = {}
    for m in media_l:
        if isinstance(m, dict):
            for k in ("url", "file"):
                if m.get(k): by_src[m[k]] = m; by_src["../../" + m[k]] = m
    n = {"image": 0, "file": 0}
    for cid, c in comps.items():
        hp = os.path.join(pkg, "components", cid, "component.html")
        if not os.path.exists(hp): continue
        defs = {d.get("name"): d for d in c.get("fields", []) if isinstance(d, dict)}
        soup = BeautifulSoup(open(hp, encoding="utf-8").read(), "html.parser")
        for box in soup.find_all(attrs={"data-sm-album": True}):
            name = box.get("data-sm-field"); w = f"component {cid}: album {name or box['data-sm-album']}"
            if not name: F.append(f"{w}: data-sm-album without data-sm-field on the same element"); continue
            if box.name not in ALBUM_CONTAINERS: F.append(f"{w}: the container is a <{box.name}> – an album gives blocks, so the container is a block element (div, ul, section …), never p, span, a, a heading")
            if box.find_parent(attrs={"data-sm-repeater": True}) or box.find_parent(attrs={"data-sm-list": True}): F.append(f"{w}: an album inside a repeater or list is not supported – put it at the top level of the component")
            tpl = next((x for x in box.children if isinstance(x, Tag)), None)
            if tpl is None: F.append(f"{w}: no item template – the first child element of the container is the template of every item"); continue
            img = tpl if tpl.name == "img" else tpl.find("img")
            kind = "image" if img is not None else "file"; n[kind] += 1
            d = defs.get(name) or {}
            if d and d.get("type") != "album": F.append(f"{w}: field type {d.get('type')} in component.json (must be album; run extract_fields.py)")
            if d.get("media_type") not in (None, "image", "file"): F.append(f"{w}: media_type must be image or file")
            elif d.get("media_type") and d["media_type"] != kind: F.append(f"{w}: media_type {d['media_type']} but the item template {'has an <img> (image album)' if kind == 'image' else 'has no <img> (document album)'}")
            for el in box.find_all(True):
                hit = [a for a in ALBUM_MARKERS if el.has_attr(a)]
                if hit: F.append(f"{w}: {hit[0]} inside the album – the import does not read markers there (the variables of an item come from its media item); the album is one field"); break
            ids = [x.get("id") for x in [tpl] + tpl.find_all(True) if x.has_attr("id")]
            if ids: W.append(f"{w}: id(s) in the item template ({', '.join(ids[:3])}) – the import removes them (every item would repeat the id); select with classes")
            if kind == "image":
                fixed = re.sub(r"\s+", " ", tpl.get_text(" ", strip=True)).strip()
                if fixed: W.append(f"{w}: fixed text in the item template ('{fixed[:40]}') – it appears with every image (an image album has no text per item; the alt comes from the media item)")
            else:
                a_ = tpl if tpl.name == "a" else tpl.find("a")
                if a_ is None or not a_.has_attr("href"): F.append(f"{w}: a document album (no <img> in the item template) needs an <a href> in the template – it becomes the link to the file")
            # the examples: images of this album, in the order of media.json
            vals = [d.get("default")] if d else []
            for pj in page_jsons(pkg):
                pg = json.load(open(pj, encoding="utf-8"))
                for pl in pg.get("components", []):
                    if pl.get("component", "").split("/")[-1] == cid and name in (pl.get("fields") or {}):
                        vals.append(pl["fields"][name])
                        album_value(f"{os.path.relpath(pj, os.path.join(pkg, 'pages')).replace(os.sep, '/')}: {cid}.{name}", pl["fields"][name], kind, albums, media_l, F, W)
            if d and "default" in d: album_value(f"{w} (default)", d["default"], kind, albums, media_l, F, W)
            s_ = album_slug(next((v for v in vals if v and not str(v).startswith("item:")), box["data-sm-album"]))
            if box["data-sm-album"] != s_: W.append(f"{w}: data-sm-album=\"{box['data-sm-album']}\" but the value is '{s_}' (run extract_fields.py)")
            if kind == "image":
                ex = [by_src.get((x if x.name == "img" else x.find("img") or {}).get("src", "")) for x in box.children if isinstance(x, Tag)]
                strange = [x for x in ex if x is None or x.get("album") != s_]
                if strange: W.append(f"{w}: {len(strange)} example image(s) in the HTML are not items of album '{s_}' – the import shows the album, not the examples")
                order = [m["id"] for m in media_l if isinstance(m, dict) and m.get("album") == s_ and m.get("type") != "file"]
                shown = [x["id"] for x in ex if x is not None and x.get("album") == s_]
                if shown and shown != [i for i in order if i in shown]: W.append(f"{w}: the examples are in another order than media.json – the import shows every item of the album in the order of media.json")
    if n["image"] or n["file"]: ok.append(f"album fields (album lists): {n['image']} image, {n['file']} document")

IMG_URL_RE = re.compile(r"https?://[^\s\"'<>(),]+", re.I)
IMG_EXT_RE = re.compile(r"\.(?:jpe?g|png|gif|webp|avif|svg)(?:[?#]|$)", re.I)

def old_site_image_checks(pkg, sm, media_l, W):
    """An image of the old site outside a field (spec change 64 c): the import only replaces the values of fields, so a fixed URL of the
    old domain (client.domain, also www. and other subdomains) or of a media item's url stays in the published HTML and breaks when the
    old site goes away (e.g. the hidden <img> of a lightbox). Fields, the content of a field and of an album, logo, menu, language switch
    and embed are skipped (the import fills them)."""
    dom = str((sm.get("client") or {}).get("domain") or "").strip().lower()
    dom = re.sub(r"^https?://", "", dom).split("/")[0]; dom = dom[4:] if dom.startswith("www.") else dom
    murls = {m["url"] for m in media_l if isinstance(m, dict) and m.get("url")}
    def old(u):
        if u in murls: return True
        host = re.sub(r"^https?://", "", u, flags=re.I).split("/")[0].split(":")[0].lower()
        return bool(dom) and (host == dom or host.endswith("." + dom)) and bool(IMG_EXT_RE.search(u.split("?")[0].split("#")[0]))
    for hp in sorted(glob.glob(os.path.join(pkg, "components", "*", "component.html"))):
        cid = os.path.basename(os.path.dirname(hp)); soup = BeautifulSoup(open(hp, encoding="utf-8").read(), "html.parser"); hits = []
        for el in soup.find_all(True):
            if any(el.find_parent(attrs={a_: True}) for a_ in ("data-sm-album", "data-sm-logo", "data-sm-menu", "data-sm-languages", "data-sm-integration")): continue
            if el.find_parent(lambda t: t.has_attr("data-sm-field") and t.name != "a"): continue   # the content of a field is its value
            gov = set()
            if el.has_attr("data-sm-field") or el.has_attr("data-sm-source"):
                gov = {"img": {"src", "srcset", "sizes"}, "a": {"href"}, "video": {"src", "poster"}, "audio": {"src"}}.get(el.name, set())
            if el.name == "source" and el.find_parent(["video", "audio"], attrs={"data-sm-field": True}): gov = {"src"}
            for a, v in el.attrs.items():
                if a in gov: continue
                for u in IMG_URL_RE.findall(" ".join(v) if isinstance(v, list) else str(v)):
                    if old(u): hits.append(f"<{el.name} {a}> {u}")
        for cf in ("component.css",):
            cp = os.path.join(os.path.dirname(hp), cf)
            if os.path.exists(cp): hits += [f"{cf} url() {u}" for u in IMG_URL_RE.findall(open(cp, encoding="utf-8").read()) if old(u)]
        if hits:
            W.append(f"component {cid}: {len(hits)} image(s) of the old site outside a field ({hits[0][:150]}{' …' if len(hits) > 1 else ''}) – the import does not change it, "
                     f"so it breaks when the old site goes away: make it a field (image/album), or leave the src out and let the JS set it (a lightbox), spec change 64 c")
    bp = os.path.join(pkg, "base.css")
    if os.path.exists(bp):
        hb = [u for u in IMG_URL_RE.findall(open(bp, encoding="utf-8").read()) if old(u)]
        if hb: W.append(f"base.css: {len(hb)} image(s) of the old site in url() ({hb[0][:80]}) – it breaks when the old site goes away (spec change 64 c)")

def main(pkg):
    F, W, ok = [], [], []
    BASE_CSS[0] = open(os.path.join(pkg, "base.css"), encoding="utf-8").read() if os.path.exists(os.path.join(pkg, "base.css")) else ""
    def J(rel):
        try: return json.load(open(os.path.join(pkg, rel), encoding="utf-8"))
        except Exception as e: F.append(f"JSON invalid or missing: {rel}: {e}"); return None
    alljson = glob.glob(os.path.join(pkg, "**", "*.json"), recursive=True)
    for p in alljson: J(os.path.relpath(p, pkg))
    ok.append(f"{len(alljson)} JSON files read")
    for f in REQUIRED_FILES:
        if not os.path.exists(os.path.join(pkg, f)): F.append(f"{f} is missing")
    for root, dirs, files in os.walk(pkg):
        for n in dirs + files:
            rel = os.path.relpath(os.path.join(root, n), pkg).replace(os.sep, "/")
            if not re.fullmatch(r"[A-Za-z0-9._-]+", n): F.append(f"file name '{rel}': only A-Z a-z 0-9 . _ - (no spaces or accents: the import skips such files)")
    for d in os.listdir(pkg):
        if os.path.isdir(os.path.join(pkg, d)) and d not in SYSTEM_DIRS: F.append(f"unknown folder in the root: {d}/ (system names: {', '.join(sorted(SYSTEM_DIRS))})")
    sm, media_l, st = J("sm-package.json"), J("media.json"), J("stylesheet.json")
    if not (sm and media_l is not None and st): return report(F, W, ok)
    MEDIA_L[:] = media_l if isinstance(media_l, list) else []
    missing = [k for k in ("spec", "client", "mode", "level", "languages", "layout", "pages", "menu", "albums", "integrations", "libraries") if k not in sm]
    for k in missing: F.append(f"sm-package.json lacks '{k}'")
    if missing: return report(F, W, ok)
    if sm.get("spec") != "sm-package/2": W.append(f"spec is {sm.get('spec')}; this script checks sm-package/2")
    for k in ("name", "slug"):
        if not sm["client"].get(k): F.append(f"client.{k} is missing")
    if sm["client"].get("slug") and not re.fullmatch(r"[a-z0-9-]+", sm["client"]["slug"]): F.append("client.slug (a-z0-9-)")
    if sm.get("level") not in ("standard", "premium"): F.append("level must be standard or premium")
    if sm.get("mode") not in ("move-and-improve", "build"): F.append("mode must be move-and-improve or build")
    if sum(1 for l in sm["languages"] if l.get("primary")) != 1: F.append("exactly one language with primary: true")
    for i in sm["integrations"]:
        if i.get("type") not in ("embed", "link"): F.append(f"integration {i.get('name')}: type must be embed or link")
        if i.get("type") == "embed":
            pl = i.get("placement", "")
            if not (pl == "footer" or pl.startswith("component:") or pl.startswith("page:")): F.append(f"integration {i['name']}: invalid placement ({pl})")
            if not i.get("code"): F.append(f"integration {i['name']}: code is missing")
    for k in ("colors", "fonts", "fonts_source", "scale", "buttons", "base_css", "base_js"):
        if k not in st: F.append(f"stylesheet.json lacks '{k}'")
    if isinstance(st.get("fonts_source"), str): W.append("stylesheet.json → fonts_source is a string; use an object {\"type\": \"google\", \"url\": \"…\"}")
    tokens = stylesheet_roles(pkg, st, F, W, ok)
    body_size_checks(pkg, st, F, W, ok)
    container_checks(st, F, W, ok)
    document_link_checks(pkg, media_l, W, ok)
    svg_case_checks(pkg, F)
    english_stylesheet_names(st, W)
    media = {m.get("id"): m for m in media_l}; albums = {a["slug"] for a in sm["albums"]}
    if len(media) != len(media_l): F.append("media.json: duplicate ids")
    urls = {}
    for m in media_l:
        if m.get("type") == "design": continue   # design files: design_checks (spec change 66)
        miss = [k for k in ("id", "album", "type", "alt", "origin", "used_in") if k not in m]
        if miss: F.append(f"media {m.get('id')}: lacks {', '.join(miss)}"); continue
        if m["album"] not in albums: F.append(f"media {m['id']}: album '{m['album']}' is not in sm-package.json → albums")
        if not m["id"].startswith(m["album"] + "/"): F.append(f"media {m['id']}: id does not start with its album")
        if m["type"] not in MEDIA_TYPES: F.append(f"media {m['id']}: type {m['type']} (image, icon, video, audio, file or design)")
        if not (m.get("url") or m.get("file")): F.append(f"media {m['id']}: neither url nor file")
        if m.get("url"):
            if m["url"] in urls: W.append(f"media {m['id']}: same url as {urls[m['url']]} – the import keeps one image in the library for both")
            urls.setdefault(m["url"], m["id"])
        if m.get("source_url") and not m.get("file"): W.append(f"media {m['id']}: source_url only goes with file (the original that was downloaded and made smaller)")
        for p in [m.get("file"), m.get("generation"), *(m.get("variants") or {}).values()]:
            if p and not os.path.exists(os.path.join(pkg, p)): F.append(f"media {m['id']}: file missing: {p}")
        if m["origin"] not in ("original", "generated", "client"): F.append(f"media {m['id']}: invalid origin")
        fp = os.path.join(pkg, m["file"]) if m.get("file") else None
        size = os.path.getsize(fp) if fp and os.path.exists(fp) else None
        ext = (m.get("format") or os.path.splitext(m.get("file") or m.get("url") or "")[1].lstrip(".").split("?")[0]).lower()
        if m["type"] in TYPE_EXT and ext and ext not in TYPE_EXT[m["type"]]: F.append(f"media {m['id']}: format {ext} does not fit type {m['type']} ({', '.join(sorted(TYPE_EXT[m['type']]))})")
        if m["type"] == "video":
            if not m.get("poster"): F.append(f"media {m['id']}: video without poster")
            if size and size > VIDEO_MAX_BYTES: F.append(f"media {m['id']}: video larger than 100 MB")
        if m["type"] in ("audio", "file") and size and size > DOC_MAX_BYTES: F.append(f"media {m['id']}: {m['type']} larger than 30 MB")
        if m["type"] in ("image", "icon"):
            w, h = m.get("width"), m.get("height")
            if fp and size and Image and ext != "svg":
                try:
                    with Image.open(fp) as im: rw, rh = im.size
                    if (w, h) != (rw, rh): W.append(f"media {m['id']}: width/height {w}×{h} in media.json, the file is {rw}×{rh}")
                    w, h = rw, rh
                except Exception as e: F.append(f"media {m['id']}: image cannot be read: {e}")
            if size and size > IMG_MAX_BYTES: F.append(f"media {m['id']}: image larger than 10 MB – download it, make it max. 1920 px wide and deliver it as file")
            if w and h and ext != "svg":
                if max(w, h) > IMG_MAX_SIDE or w * h > IMG_MAX_MP:
                    F.append(f"media {m['id']}: image {w}×{h} px ({w*h/1e6:.1f} MP) too large for the platform (longest side ≤ {IMG_MAX_SIDE} px, ≤ 25 megapixel) – download it, make it max. 1920 px wide and deliver it as file in media/{m['album']}/ with source_url")
            elif m.get("url") and ext != "svg": W.append(f"media {m['id']}: width/height unknown – the size limits (≤ {IMG_MAX_SIDE} px, ≤ 25 MP) cannot be checked")
        if not m["used_in"]: W.append(f"media {m['id']}: not used (still imported into its album)")
    # site logo and favicon
    site = sm.get("site")
    if site is None:
        W.append("sm-package.json lacks site {logo, favicon}: the import falls back to used_in site:logo / sitewide/favicon")
    elif not isinstance(site, dict): F.append("sm-package.json → site must be an object {logo, favicon}")
    else:
        for k in site:
            if k not in ("logo", "favicon", "theme"): F.append(f"sm-package.json → site.{k} (only logo, favicon and theme)")
        if "theme" in site and site["theme"] not in ("light", "dark"): F.append(f"sm-package.json → site.theme must be light or dark")
        for k in ("logo", "favicon"):
            v = site.get(k)
            if v is None: W.append(f"sm-package.json → site.{k} is missing"); continue
            if not (isinstance(v, str) and v.startswith("media:") and v[6:] in media): F.append(f"sm-package.json → site.{k} = {v}: must be media:<id> of media.json"); continue
            it = media[v[6:]]
            if it["type"] not in ("image", "icon"): F.append(f"sm-package.json → site.{k}: {v} is not an image")
            if k == "logo":
                fmt = (it.get("format") or os.path.splitext(it.get("file") or it.get("url") or "")[1].lstrip(".")).lower()
                if fmt != "svg" and (it.get("width") or 0) > LOGO_MAX_W * 1.2: W.append(f"site logo {v}: {it.get('width')} px wide – a logo is best svg, otherwise png of max. ±{LOGO_MAX_W} px")
            if k == "favicon":
                if it.get("width") and it.get("height") and it["width"] != it["height"]: W.append(f"favicon {v}: not square ({it['width']}×{it['height']})")
                if (it.get("width") or 512) < 512: W.append(f"favicon {v}: smaller than 512 px (guideline png 512)")
        ok.append(f"site: logo {site.get('logo')}, favicon {site.get('favicon')}")
    ok.append(f"{len(media)} media items, {len(albums)} albums")
    refs = set()
    for p in alljson: refs |= set(re.findall(r'"media:([^"\\]+)\\?"', open(p, encoding="utf-8").read()))   # also src=\"media:…\" in rich text (spec change 63)
    for r in sorted(refs):
        if r not in media: F.append(f"media:{r} does not exist in media.json")
    ok.append(f"{len(refs)} distinct media: references checked")
    for l in sm["languages"]:
        for k in ("code", "locale", "name", "folder"):
            if not l.get(k): F.append(f"language {l.get('code')}: '{k}' is missing")
        if l.get("folder") and not re.fullmatch(r"[a-z0-9-]+", l["folder"]): F.append(f"language {l.get('code')}: folder '{l['folder']}' (a-z0-9-)")
    codes = {l["code"] for l in sm["languages"]}
    def text_ok(v):  # a string or an object per language code
        return isinstance(v, str) and v.strip() or (isinstance(v, dict) and v and set(v) <= codes and all(isinstance(x, str) and x.strip() for x in v.values()))
    def tlen(v): return max(len(x) for x in (v.values() if isinstance(v, dict) else [v]))
    nmeta = 0
    for p in sm["pages"]:
        m = p.get("meta"); w = f"page {p.get('slug')}"
        if not isinstance(m, dict): F.append(f"{w}: meta is missing (required for every page, placeholders too)"); continue
        nmeta += 1
        for k in ("title", "description", "og_title", "og_description"):
            if not text_ok(m.get(k)): F.append(f"{w}: meta.{k} is missing or empty")
        if text_ok(m.get("title")) and tlen(m["title"]) > 65: W.append(f"{w}: meta.title {tlen(m['title'])} characters (guideline ≤ 65)")
        if text_ok(m.get("description")) and tlen(m["description"]) > 160: W.append(f"{w}: meta.description {tlen(m['description'])} characters (guideline ≤ 160)")
        og = m.get("og_image")
        if not (isinstance(og, str) and og.startswith("media:")): F.append(f"{w}: meta.og_image must be media:<id>")
        elif og[6:] not in media: F.append(f"{w}: meta.og_image {og} does not exist in media.json")
        elif media[og[6:]]["type"] != "image": F.append(f"{w}: meta.og_image is not an image")
        elif (media[og[6:]].get("width") or 1200) < 1200: W.append(f"{w}: og_image {og} narrower than 1200 px")
        sd = m.get("structured_data")
        if sd is not None:
            for it in (sd if isinstance(sd, list) else [sd]):
                if not isinstance(it, dict) or "@type" not in it: F.append(f"{w}: structured_data must be a JSON-LD object with @type")
                elif "@context" not in it: F.append(f"{w}: structured_data lacks @context")
            if "<script" in json.dumps(sd).lower(): F.append(f"{w}: structured_data without a <script> tag")
            for r in re.findall(r'"media:([^"]+)"', json.dumps(sd)):
                if r not in media: F.append(f"{w}: structured_data refers to unknown media:{r}")
        for k in ("noindex", "nofollow"):
            if k in m and not isinstance(m[k], bool): F.append(f"{w}: meta.{k} must be true/false")
        if "canonical" in m and not (m["canonical"] == "self" or str(m["canonical"]).startswith("http")): F.append(f"{w}: meta.canonical must be self or a URL")
        if p.get("type") not in (None, "collection"): F.append(f"{w}: type {p.get('type')}")
        if p.get("type") == "collection" and not p.get("collection"): F.append(f"{w}: type collection without 'collection'")
    ok.append(f"meta (SEO/OG) of {nmeta}/{len(sm['pages'])} pages checked")
    slugs = [p.get("slug") for p in sm["pages"]]
    if len(slugs) != len(set(slugs)): F.append("duplicate page slugs")
    for p in sm["pages"]:
        if p.get("status") not in ("built", "placeholder"): F.append(f"page {p.get('slug')}: status {p.get('status')}")
        if p.get("status") == "built" and not os.path.exists(os.path.join(pkg, p.get("file", "-"))): F.append(f"page {p['slug']}: file is missing")
        if p.get("old_url") is not None and not isinstance(p["old_url"], str): F.append(f"page {p['slug']}: old_url must be one string (one redirect per page)")
    primary = next((l["code"] for l in sm["languages"] if l.get("primary")), "")
    for p in sm["pages"]:  # optional slugs per other language
        if "slugs" in p:
            ps = p["slugs"]
            if not isinstance(ps, dict): F.append(f"page {p.get('slug')}: slugs must be an object per language code"); continue
            for code, s in ps.items():
                if code not in codes or code == primary: F.append(f"page {p.get('slug')}: slugs.{code} is not another language of languages")
                elif not (isinstance(s, str) and re.fullmatch(r"[a-z0-9-]+", s)): F.append(f"page {p.get('slug')}: slugs.{code} (a-z0-9-, without the main item)")
    EDCTX.update(media=media, pages=set(slugs), cols={c.get("slug"): c for c in sm.get("collections") or [] if isinstance(c, dict)},
                 buttons={b.get("type") for b in st.get("buttons") or [] if isinstance(b, dict)})
    collection_checks(pkg, sm, media, albums, slugs, codes, primary, F, W, ok)
    anchors = []
    in_menu = {}  # page slug -> where (every page only once in the whole menu)
    home = sm["pages"][0].get("slug") if sm["pages"] else None
    def lbl(m):
        v = m.get("label")
        return v.get(primary) or next(iter(v.values()), "") if isinstance(v, dict) and v else v
    def menu_items(items, level=0):
        for m in items:
            name = lbl(m)
            if "label" in m and not text_ok(m["label"]): F.append(f"menu '{name}': label must be a text or an object per language code of languages")
            kinds = [k for k in ("page", "url", "anchor") if k in m]
            if not kinds and m.get("children") and level == 0:
                if not text_ok(m.get("label")): F.append("menu: a main item without page needs a label")
            elif len(kinds) != 1: F.append(f"menu '{name}': exactly one of page/url/anchor (a main item without its own page: only label + children)")
            if "page" in m:
                if m["page"] not in slugs: F.append(f"menu '{name}': page {m['page']} does not exist")
                elif m["page"] in in_menu: F.append(f"menu '{name}': page {m['page']} is already in the menu ({in_menu[m['page']]}); every page only once – a main item whose page is also a child is written as only label + children")
                else: in_menu[m["page"]] = f"'{name}'"
                if level >= 1 and m["page"] == home: F.append(f"menu '{name}': the home page can not be a subpage")
            if "anchor" in m:
                anchors.append(m["anchor"])
                if not re.fullmatch(r"[a-z0-9-]+", m["anchor"]): F.append(f"menu '{name}': anchor (a-z0-9-)")
            if m.get("children"):
                if level >= 1: F.append(f"menu '{name}': submenus only one level deep")
                menu_items(m["children"], level + 1)
    menu_items(sm["menu"])
    comps = {}; all_html = ""; ai_status = {}; n_forms = 0
    for cj in glob.glob(os.path.join(pkg, "components", "*", "component.json")):
        c = json.load(open(cj, encoding="utf-8")); cdir = os.path.dirname(cj); comps[c["id"]] = c
        if os.path.basename(cdir) != c["id"]: F.append(f"component {c['id']}: folder has a different name")
        if not re.fullmatch(r"[a-z0-9-]+", c["id"]): F.append(f"component {c['id']}: id (a-z0-9-)")
        if c.get("type") not in ("header", "content", "footer"): F.append(f"component {c['id']}: type must be header/content/footer")
        for k, f in c.get("files", {}).items():
            pth = os.path.join(cdir, f)
            if not os.path.exists(pth): F.append(f"component {c['id']}: {f} is missing")
            elif os.path.getsize(pth) > MAX_BYTES: F.append(f"component {c['id']}: {f} larger than 60 000 bytes")
        if set(c.get("files", {})) - {"html", "css", "js"}: F.append(f"component {c['id']}: files may only contain html, css, js")
        if c.get("over_hero") and c["type"] != "header": F.append(f"component {c['id']}: over_hero only on a header")
        if "sitewide" in c: F.append(f"component {c['id']}: remove 'sitewide' – header/footer are layout components in sm-package.json → layout")
        hp = os.path.join(cdir, "component.html")
        if not os.path.exists(hp): F.append(f"component {c['id']}: component.html is missing"); continue
        h = open(hp, encoding="utf-8").read(); all_html += h
        F.extend(html_rules(c, h, W))
        F.extend(repeater_rules(c, h))
        content_list_rules(c, h, F, W)
        rt = BeautifulSoup(h, "html.parser").find(True)
        if c.get("type") in ("header", "footer") and rt is not None and not rt.has_attr("data-theme"):
            W.append(f"component {c['id']}: {c['type']} without data-theme on the root – header and footer sit in the layout outside main, so the platform buttons have no colour; set data-theme=\"light\" or \"dark\" (spec change 47)")
        jsp_ = os.path.join(cdir, c.get("files", {}).get("js", "component.js"))
        if c.get("type") == "header" and c.get("files", {}).get("js") and os.path.exists(jsp_):
            js_ = open(jsp_, encoding="utf-8").read()
            if "aria-current" in js_ and "pathname" in js_ and "search" not in js_:
                W.append(f"component {c['id']}: the header JS marks the active page by path only – in the CMS view every menu link has the same path; compare pathname + search (spec change 47)")
        img_paths = {re.sub(r"\.[a-z0-9_]+:", ".", nm) for nm, fd in iter_defs(c.get("fields", [])) if fd.get("type") == "image"}
        for k in (c.get("albums") or {}):
            if k not in img_paths: W.append(f"component {c['id']}: albums.{k} is not an image field (renamed or moved into a list? the key is \"<field>\" or \"<repeater>.<field>\")")
        cpp = os.path.join(cdir, c.get("files", {}).get("css", "component.css"))
        if os.path.exists(cpp): heading_colour(c["id"], h, open(cpp, encoding="utf-8").read(), W)
        ai_status[c["id"]] = ai_instructions_check(c, sm, F, W)
        jsp = os.path.join(cdir, c.get("files", {}).get("js", "component.js"))
        n_forms += form_checks(c, h, open(jsp, encoding="utf-8").read() if c.get("files", {}).get("js") and os.path.exists(jsp) else "", codes, F, W)
        if len(c.get("name", "")) > 30: W.append(f"component {c['id']}: name '{c['name']}' is {len(c['name'])} characters – the name in the CMS component list is short (≤ ±30, e.g. \"Header\", \"Services\"); the explanation goes in description")
        bs = bootstrap_classes(h)
        if bs: F.append(f"component {c['id']}: class(es) {', '.join(bs)} also exist in Bootstrap 4 (loaded in the CMS view) – use own names, e.g. .button, .service-card, .intro")
        root_el = BeautifulSoup(h, "html.parser").find(True)
        blocks_html = {k.get("data-sm-block") for k in block_elements(root_el)}
        F.extend(field_meta(c, blocks_html))
        richtext_checks(c, h, F, W)
        english_labels(c, W)
        cp = os.path.join(cdir, c.get("files", {}).get("css", "component.css"))
        if os.path.exists(cp):
            root_el = BeautifulSoup(h, "html.parser").find(True)
            bad = unscoped_selectors(open(cp, encoding="utf-8").read(), c["id"], root_el.get("id") if root_el else None)
            ids_ = id_selectors(open(cp, encoding="utf-8").read())
            if ids_: F.append(f"component {c['id']}: CSS selects on an id ({', '.join(ids_[:3])}{' …' if len(ids_) > 3 else ''}) – select with [data-sm-comp=\"{c['id']}\"] and classes only")
            if "data-sm-menu" in h and re.search(r"li\s*(>\s*)?ul|li:has\(\s*>\s*ul", open(cp, encoding="utf-8").read()) and "c-nav__sub" not in open(cp, encoding="utf-8").read():
                W.append(f"component {c['id']}: the menu CSS styles li > ul; the platform menu has div.c-nav__sub > ul")
            if bad: W.append(f"component {c['id']}: CSS not scoped on the component root ({', '.join(bad[:4])}{' …' if len(bad) > 4 else ''}) – the platform scopes component CSS, so move page-wide rules (html/body states) to base.css")
        for d in c.get("fields", []):
            if d["type"] not in FIELD_TYPES: F.append(f"component {c['id']}: field type {d['type']}")
            if d["type"] == "repeater":
                if f'data-sm-repeater="{d["name"]}"' not in h: F.append(f"component {c['id']}: repeater {d['name']} is not in the HTML")
            elif d["type"] == "form": pass   # form_checks
            elif d["type"] == "list":
                if f'data-sm-list="{d["name"]}"' not in h: F.append(f"component {c['id']}: list {d['name']} is not in the HTML")
            elif f'data-sm-field="{d["name"]}"' not in h and f'data-sm-option="{d["name"]}"' not in h and not (d["name"].endswith("_level") and f'data-sm-field="{d["name"][:-6]}"' in h): F.append(f"component {c['id']}: field {d['name']} is not in the HTML (run extract_fields.py)")
            if d.get("album") and d["album"] not in albums: F.append(f"component {c['id']}: unknown album {d['album']}")
            for nm, fd in iter_defs([d]):
                if fd is not d and fd.get("type") not in FIELD_TYPES: F.append(f"component {c['id']}: field type {fd.get('type')} ({nm})")
                if isinstance(fd.get("default"), str) and fd["default"].startswith("item:"): continue   # a value from the item (Q65 c): checked in detail_checks
                if fd.get("type") == "color" and "default" in fd: color_field_value(f"component {c['id']}: color field {nm} (default)", fd.get("default"), tokens, F, W)
                if fd.get("type") == "option" and "options" in fd:
                    if not (isinstance(fd["options"], list) and fd["options"] and all(isinstance(o, str) and o for o in fd["options"])): F.append(f"component {c['id']}: option {nm}: options must be a list of strings")
                    if fd.get("target") not in (None, "class", "tag") and not re.fullmatch(r"attr:(data|aria)-[a-z0-9-]+", str(fd.get("target"))): F.append(f"component {c['id']}: option {nm}: target must be class, tag or attr:data-…")
                    if "default" in fd and isinstance(fd["options"], list) and fd["default"] not in fd["options"]: F.append(f"component {c['id']}: option {nm}: default '{fd['default']}' is not one of {'|'.join(map(str, fd['options']))}")
                    elif fd is not d and "default" not in fd: W.append(f"component {c['id']}: option {nm} in a list has no default – the value for a new row the client adds (Q52; extract_fields.py fills it from the first item, h1 → h2)")
            if d["type"] == "repeater" and isinstance(d.get("default"), list): row_values(f"component {c['id']}: {d['name']} (default)", d, d["default"], tokens, F, W)
        e = c.get("effect")
        if e:
            if not os.path.exists(os.path.join(pkg, e.get("script", "-"))): F.append(f"component {c['id']}: effect {e.get('script')} is missing")
            if f'data-sm-effect="{e["name"]}"' not in h: F.append(f"component {c['id']}: data-sm-effect=\"{e['name']}\" is missing in the HTML")
            if e["name"] not in sm.get("effects", []): W.append(f"effect {e['name']} not listed in sm-package.json → effects")
            if e.get("level") == "premium" and sm["level"] == "standard": F.append(f"component {c['id']}: premium effect in a standard package")
            if not (e.get("poster") or e.get("fallback")): F.append(f"component {c['id']}: effect without poster/fallback")
        elif "data-sm-effect" in h: F.append(f"component {c['id']}: data-sm-effect in the HTML but no effect in component.json")
        for lib in c.get("libraries", []):
            if not isinstance(lib, str) or "://" in lib or lib.endswith(".js"): F.append(f"component {c['id']}: library '{lib}' must be a name from the SiteManager catalogue, not a URL")
        for i in c.get("integrations", []):
            x = next((x for x in sm["integrations"] if x["name"] == i), None)
            if not x: F.append(f"component {c['id']}: unknown integration {i}"); continue
            if x.get("type") == "embed" and f'data-sm-integration="{i}"' not in h: F.append(f"component {c['id']}: embed field for integration {i} is missing")
            if x.get("type") == "link" and x.get("url") and x["url"].replace("&", "&amp;") not in h and x["url"] not in h: W.append(f"component {c['id']}: link integration {i}: its url does not occur in the HTML")
    tokens_root = {}
    bcp0 = os.path.join(pkg, st.get("base_css") or "base.css")
    if os.path.exists(bcp0):
        rt = " ".join(re.findall(r":root\s*\{([^}]*)\}", open(bcp0, encoding="utf-8").read()))
        tokens_root = {m.group(1): m.group(2).strip() for m in re.finditer(r"(--[\w-]+)\s*:\s*([^;]+);", rt)}
        bcss = open(bcp0, encoding="utf-8").read()
        for x in scss_unit_sums(re.sub(r":root\s*\{[^}]*\}", "", bcss)): F.append(f"base.css: {x} – Global Classes is compiled as SCSS (incompatible units): put the sum in calc(), e.g. clamp(2rem, calc(1.5rem + 2vw), 3rem)")
        hover_checks("base.css", bcss, all_html, W)
    for cid_ in comps:
        cp_ = os.path.join(pkg, "components", cid_, "component.css"); hp_ = os.path.join(pkg, "components", cid_, "component.html")
        if os.path.exists(cp_): hover_checks(f"component {cid_}", open(cp_, encoding="utf-8").read(), open(hp_, encoding="utf-8").read() if os.path.exists(hp_) else "", W)
    theme_checks(pkg, comps, tokens_root, W)
    page_background_checks(pkg, st, tokens_root, F, W, ok)
    fixed_layer_checks(pkg, comps, st, F, W, ok)
    design_checks(pkg, st, media_l, F, W, ok)
    platform_checks(pkg, sm, st, comps, tokens_root, F, W, ok)
    bjp = os.path.join(pkg, st.get("base_js") or "base.js")
    if os.path.exists(bjp):
        bj = open(bjp, encoding="utf-8").read()
        if "reveal" in bj and "MutationObserver" not in bj: W.append("base.js: no MutationObserver – in the CMS view components come into the page later (and again after every edit); follow new .reveal:not(.is-visible) elements")
        if not re.search(r"DOMContentLoaded|readyState", bj): W.append("base.js: does not wait for the DOM (the import may load it in the head): start after DOMContentLoaded")
    logo_srcs = {}
    for cid, c in comps.items():
        hp = os.path.join(pkg, "components", cid, "component.html")
        if not os.path.exists(hp): continue
        for el in BeautifulSoup(open(hp, encoding="utf-8").read(), "html.parser").find_all(attrs={"data-sm-logo": True}):
            img = el.find("img"); logo_srcs.setdefault(c.get("type"), []).append((cid, img.get("src") if img else None))
    head = [x for x in logo_srcs.get("header", [])]
    if not head: W.append("no data-sm-logo in the header: site.logo is the logo of the navigation")
    hsrc = {s_ for _, s_ in head}
    for typ, lst in logo_srcs.items():
        for cid, src in lst:
            if typ != "header" and head and src not in hsrc:
                F.append(f"component {cid}: data-sm-logo shows another logo ({src}) than the header – data-sm-logo is only the site logo (navigation); another version is an image field with its own media item")
    if isinstance(site, dict) and site.get("logo", "").startswith("media:") and site["logo"][6:] in media:
        it = media[site["logo"][6:]]; want = {it.get("url"), it.get("file")}
        for cid, src in head:
            if src and src not in want and os.path.normpath(re.sub(r"^(\.\./)+", "", src)) not in {os.path.normpath(x) for x in want if x}:
                W.append(f"component {cid}: the data-sm-logo image ({src}) is not the url/file of site.logo {site['logo']}")
    for a in anchors:
        if f'data-sm-anchor="{a}"' not in all_html: W.append(f"menu anchor '{a}': no component root with data-sm-anchor=\"{a}\"")
    tc_texts = all_html + "".join(open(p, encoding="utf-8").read() for p in page_jsons(pkg))
    for t in sorted(set(re.findall(r'data-sm-text-color=\\?["\']([^"\'\\]+)', tc_texts))):
        if t not in tokens: F.append(f"data-sm-text-color=\"{t}\": not a token in stylesheet.json → colors[]")
        elif not tokens[t].get("editor"): F.append(f"data-sm-text-color=\"{t}\": the colour has no 'editor' role (the client cannot pick it in the text editor)")
    ok.append(f"{len(comps)} components")
    for i in sm.get("integrations", []):
        if isinstance(i, dict) and isinstance(i.get("code"), str) and re.search(r"<iframe\b", i["code"], re.I) and FORM_SERVICES.search(i["code"]):
            F.append(f"integration {i.get('name')}: external form in an iframe – rebuild it as <form data-sm-form> in a component (spec change 43)")
    bjs = os.path.join(pkg, st.get("base_js") or "base.js")
    if n_forms and os.path.exists(bjs) and FORM_SUBMIT_JS.search(open(bjs, encoding="utf-8").read()): F.append("base.js handles a form submit itself – the form of the platform sends with SM_Form; remove that code")
    if n_forms: ok.append(f"{n_forms} form(s) (data-sm-form) checked")
    lay = sm.get("layout") if isinstance(sm.get("layout"), dict) else {}
    if "layout" in sm and not isinstance(sm.get("layout"), dict): F.append("sm-package.json → layout must be an object {\"header\": [ids], \"footer\": [ids]}")
    seen_l = {}
    for area in ("header", "footer"):
        ids = lay.get(area)
        if not isinstance(ids, list) or not ids: F.append(f"sm-package.json → layout.{area}: list of at least one component id"); continue
        for lid in ids:
            if not isinstance(lid, str) or lid not in comps: F.append(f"layout.{area}: component {lid} does not exist"); continue
            if lid in seen_l: F.append(f"layout: component {lid} is in more than one place"); continue
            seen_l[lid] = area
            if comps[lid].get("type") != area: F.append(f"layout.{area}: component {lid} has type {comps[lid].get('type')} (must be {area})")
    for extra in set(lay) - {"header", "footer"}: F.append(f"sm-package.json → layout: unknown area '{extra}' (only header, footer)")
    for cid_, c_ in comps.items():
        if c_.get("type") in ("header", "footer") and cid_ not in seen_l: F.append(f"component {cid_}: type {c_['type']} but not in sm-package.json → layout.{c_['type']}")
    if seen_l: ok.append("layout: header " + " + ".join(lay.get("header") or []) + " · footer " + " + ".join(lay.get("footer") or []))
    nv = 0
    for pj in page_jsons(pkg):
        page = json.load(open(pj, encoding="utf-8")); n = os.path.relpath(pj, os.path.join(pkg, "pages")).replace(os.sep, "/")
        if not page.get("components"): W.append(f"{n}: no components")
        for pl in page.get("components", []):
            cid = pl["component"].split("/")[-1]; c = comps.get(cid)
            if not c: F.append(f"{n}: component {cid} does not exist"); continue
            if c["type"] != pl.get("type"): F.append(f"{n}: {cid} type {pl.get('type')} ≠ component type {c['type']}")
            if c["type"] in ("header", "footer") or pl.get("type") in ("header", "footer") or "sitewide" in pl:
                F.append(f"{n}: component {cid} (type {c['type']}) – header and footer are layout components (sm-package.json → layout), never placed on a page"); continue
            defs = {d["name"]: d for d in c.get("fields", [])}
            for k, v in (pl.get("fields") or {}).items():
                nv += 1
                if k not in defs: F.append(f"{n}: {cid}: field '{k}' does not exist in the component"); continue
                d = defs[k]
                if isinstance(v, str) and v.startswith("item:"): continue   # detail_checks (spec change 57)
                if d["type"] == "list": continue   # settings: detail_checks
                if d["type"] == "repeater": row_values(f"{n}: {cid}.{k}", d, v, tokens, F, W)
                elif isinstance(v, str) and v.startswith("item:"): pass   # a value from the item: detail_checks
                elif d["type"] == "color": color_field_value(f"{n}: {cid}.{k}", v, tokens, F, W)
                elif d["type"] == "option" and d.get("options") and v not in d["options"]: F.append(f"{n}: {cid}.{k}: '{v}' is not one of {'|'.join(d['options'])}")
                elif d["type"] == "form":
                    if not isinstance(v, dict): F.append(f"{n}: {cid}.{k} (form) must be an object that overrides {', '.join(sorted(FORM_OVERRIDE))}")
                    else: form_value_checks(f"{n}: {cid}.{k}", v, codes, F, W, override=True)
                elif d["type"] == "image" and not str(v).startswith("media:"): F.append(f"{n}: {cid}.{k} must be a media: reference")
                elif d["type"] == "album": pass   # album_checks (spec change 64)
    for pj in page_jsons(pkg):
        page = json.load(open(pj, encoding="utf-8")); nh1 = 0
        for pl in page.get("components", []):
            cid = pl["component"].split("/")[-1]; hp = os.path.join(pkg, "components", cid, "component.html")
            if cid in comps and os.path.exists(hp): nh1 += h1_count(comps[cid], open(hp, encoding="utf-8").read(), pl.get("fields") or {})
        if nh1 > 1: W.append(f"{os.path.basename(pj)}: {nh1} h1 on the page (heading levels included) – one h1 per page")
    ok.append(f"{nv} field values in placements checked")
    detail_checks(pkg, sm, comps, all_html, F, W, ok)
    editor_checks(pkg, comps, F, W, ok)
    album_checks(pkg, comps, media_l, albums, F, W, ok)
    old_site_image_checks(pkg, sm, media_l, W)
    from make_llms_txt import llms_checks   # spec change 68
    llms_checks(pkg, sm, F, W, ok)
    pref = set()
    for p_ in page_jsons(pkg) + glob.glob(os.path.join(pkg, "components", "*", "component.json")):
        txt_ = open(p_, encoding="utf-8").read()
        pref |= set(re.findall(r'"page:([a-z0-9-]+)(?:#[^"\\]*)?\\?"', txt_))
        anc = sorted(set(re.findall(r'page:[a-z0-9-]+#[^"\\\s]+', txt_)))
        if anc: W.append(f"{os.path.relpath(p_, pkg)}: link to an anchor on another page ({', '.join(anc[:3])}{' …' if len(anc) > 3 else ''}) – the import drops the anchor for now (the link opens the top of the page); link to the page, or use #anchor on the same page (spec change 48)")
    for x in sorted(pref - set(slugs)): F.append(f"page:{x} does not exist in sm-package.json → pages")
    ok.append(f"{len(pref)} distinct page: links checked")
    js = [j for j in glob.glob(os.path.join(pkg, "**", "*.js"), recursive=True) if os.sep + "preview" + os.sep not in j]
    node = shutil.which("node")
    for j in js:
        if node:
            r = subprocess.run([node, "--check", j], capture_output=True, text=True)
            if r.returncode: F.append(f"JS error {os.path.relpath(j, pkg)}: {(r.stderr.strip().splitlines() or ['?'])[-1]}")
        code = re.sub(r"/\*.*?\*/", "", open(j, encoding="utf-8").read(), flags=re.S)
        code = re.sub(r"^\s*//.*$", "", code, flags=re.M).strip()
        if not re.match(r"^\(\s*(\(\s*\)\s*=>|function)", code) or not re.search(r"\}\)\s*\(.*\);?\s*$", code, re.S):
            F.append(f"JS not in an IIFE (global scope): {os.path.relpath(j, pkg)}")
        jsrc = open(j, encoding="utf-8").read()
        if re.search(r"getElementById\s*\(|querySelector(All)?\(\s*['\"`][^'\"`]*#[A-Za-z_]", jsrc): F.append(f"JS selects on an id: {os.path.relpath(j, pkg)} – use [data-sm-comp] and classes")
    if not node: W.append("node not found: JS syntax not checked (only the IIFE form)")
    bcp = os.path.join(pkg, st.get("base_css") or "base.css")
    if os.path.exists(bcp):
        bc = open(bcp, encoding="utf-8").read()
        for x in id_selectors(re.sub(r":root\s*\{[^}]*\}", "", bc)): F.append(f"base.css selects on an id: {x}")
        for x in between_components(bc): F.append(f"base.css: selector between two components ({x}) – a component may be wrapped in an extra div")
        if any(c.get("over_hero") for c in comps.values()) and ":has([data-sm-hero])" not in bc: W.append("over_hero header without a rule for pages without a hero (base.css: body:not(:has([data-sm-hero])) …)")
    if any(c.get("over_hero") for c in comps.values()) and "data-sm-hero" not in all_html: F.append("over_hero header but no component root with data-sm-hero")
    ok.append(f"{len(js)} JS files: syntax and own scope")
    cnt = {k: sum(1 for x in ai_status.values() if x == k) for k in ("ready", "do_not_use", "missing", "layout")}
    ok.append(f"AI instructions: {cnt['ready']} written, {cnt['do_not_use']} do_not_use, {cnt['missing']} missing (Cody), {cnt['layout']} header/footer (always do_not_use)")
    return report(F, W, ok)

def report(F, W, ok):
    for x in ok: print("✓", x)
    for x in W: print("⚠", x)
    for x in F: print("✗", x)
    print(f"\nRESULT: {'OK' if not F else str(len(F)) + ' error(s)'} · {len(W)} warning(s)")
    return 1 if F else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
