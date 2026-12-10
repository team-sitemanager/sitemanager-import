#!/usr/bin/env python3
"""extract_fields.py <package> – sitemanager-import skill, spec sm-package/2.
Reads the fields from components/<id>/component.html (data-sm-field, data-sm-repeater/data-sm-item),
writes them into component.json ("fields" with type and default) and fills "fields" of every
placement in pages/*.json with the same values (header/footer are layout components: content = default). Images become media: references
(src looked up in media.json by url or file). One source of truth: the HTML.
Run it again after every change to a component.html (it overwrites "fields" and placement values).
Types: embed (data-sm-integration), option (data-sm-options), color (data-sm-color), album (data-sm-album; value = the album slug,
"media_type": "image" when the item template – the first child – has an <img>, otherwise "file"; spec change 64),
video/audio, icon (svg), image (img), link (a: href), repeater, richtext (div with blocks),
text (the rest; inline <em>/<br>/<strong>/<small>/<span>/<a>; a div without block children is text too).
Internal link values (paths such as /, /diensten/banden, /contact#form) become page:<slug>[#anchor];
the href in component.html stays a path so the preview works.
Buttons (spec change 39) are two fields: <name>_link on the <a class="c-btn"> (link) and <name>_text on its <span class="c-btn__label"> (text);
a button without them, or with other names, is reported. Kept from an earlier run: label, help, row_label
(per field and repeater sub-field), the label of a block type and the component's block_labels. A block type without a label
gets an English one ("Heading", "Text", "Buttons", "Button", "List item"; spec change 49: labels the CMS user sees are English).
Content as a list of blocks (spec change 45): items with a block type (data-sm-item="heading") give the repeater "blocks"
(one block per type, its fields from the first item of that type) and every row "_block"; a repeater inside an item is a field of
its block with its own rows. data-sm-tag="h1|…|h6" on a heading adds the option <field>_level (target "tag"); data-sm-option="<name>" +
data-sm-options (+ data-sm-option-attr="data-…") adds an option that switches a class or an attribute (target "class" / "attr:<attribute>").
Every option field lists its options; an option field in a repeater gets "default" (the value of a new row, Q52): kept from
component.json, otherwise the value of the first item of that type (heading level h1 → h2). An item on a void element is an error. albums: "<field>", "<repeater>.<field>" (nested repeaters: "<repeater>.<repeater>.<field>").
Forms (spec change 43/44): a <form data-sm-form="<name>"> becomes one field {"name", "type": "form", "fields": [...], recipient,
subject, submit, success, error, redirect, copy_to_visitor}. Per control (input/select/textarea; radio and checkbox per group):
type, label (<label for>, <legend> or .s-label), required, width (style="--width: 50%"), placeholder, autocomplete, options,
layout (s-flexdir--row = "row"). Settings from attributes on the <form>: data-sm-recipient, data-sm-subject, data-sm-success,
data-sm-error (or data-msg-success/-error on .s-form__msg), data-sm-redirect (a path becomes page:<slug>), data-sm-copy-to-visitor;
submit = the label of the submit button. A text per language already in component.json is kept while its primary-language text
is unchanged; a setting without an attribute keeps its earlier value. A placement keeps its own override object for the form.
Running text is rich text (spec change 48): a richtext field gets "editor": "inline" ("basic" when a value holds a list) unless
component.json already has one (kept); internal links inside a text or richtext value (href="/path") become href="page:<slug>".
Detail templates and lists of a collection (spec change 57): data-sm-source="item:<key>" next to data-sm-field makes the value
"item:<key>" (the field of the item, on a detail template or in the row of a list; the element's content is only the example).
An option or colour field may take its value from an options or text field of the item (Q65 c): data-sm-source on a
data-sm-field with data-sm-options / data-sm-color, or data-sm-option-source="item:<key>" next to data-sm-option.
<ul data-sm-list="<name>" data-sm-collection="<slug>"> with exactly one row template data-sm-item becomes a field
{"name", "type": "list", "collection", "fields": [row fields with default item:<key> or a fixed value], "default": settings};
the settings (categories, filters, order, limit …) are kept from component.json and from every placement (a placement keeps its own object).
Own detail pages of an item (spec change 62): pages/<collection>/<key>.json (any JSON under pages/, also in subfolders) is read like a page;
on such a page ("item" in the file) a placement KEEPS its own values for the top-level fields (the content of that item, e.g. text and quote
components shared by every own page of the collection); missing fields get the default from the HTML.
Rich text with the block editor (spec change 63): a richtext value with images (<img src> → media:<id>), a row of images
(<figure data-sm-images>), an embed (<iframe>), a row of buttons (<div class="c-btn-group">), a divider (<hr>), columns (data-sm-columns)
or a custom embed (data-sm-embed) gets "editor": "full" (also over a lower editor set by hand, with a note). An internal link to an item's
detail page (/<collection page>/<item slug>) becomes item:<collection>/<key> in rich text; in a link field it becomes page:<collection page>
(a link field cannot point to one item yet)."""
import json, os, sys, re, unicodedata
from bs4 import BeautifulSoup, Tag

INLINE_OK = {"em", "br", "strong", "small", "span", "a"}
INTEG = {}
KEEP = ("label", "help", "row_label", "editor")
# English label of a block type (spec change 49: names and labels the CMS user sees are English)
BLOCK_LABELS = {"list_item": "List item", "button": "Button", "buttons": "Buttons", "heading": "Heading", "subheading": "Subheading",
                "eyebrow": "Eyebrow", "text": "Text", "features": "Features", "feature": "Feature", "links": "Links", "link": "Link",
                "divider": "Divider", "image": "Image", "icon": "Icon", "logo": "Logo", "contact": "Contact details", "phone": "Phone",
                "email": "E-mail", "address": "Address", "social": "Social media", "rating": "Rating", "price": "Price", "quote": "Quote",
                "badge": "Badge", "list": "List"}
PRIMARY = [None]
FORM_SETTINGS = (("recipient", "data-sm-recipient"), ("subject", "data-sm-subject"), ("success", "data-sm-success"),
                 ("error", "data-sm-error"), ("redirect", "data-sm-redirect"), ("copy_to_visitor", "data-sm-copy-to-visitor"))
NO_FIELD_INPUT = {"hidden", "submit", "button", "reset", "image"}
PAGES = {}   # internal path -> page slug
EXAMPLES = {}   # component -> rich text field -> the example HTML of a field with data-sm-source
ITEMS = {}   # internal path of an item's detail page -> (collection, key, collection page slug) (spec change 63 d)
FULL_RE = re.compile(r"<(img|figure|iframe|hr)\b|class=\\?\"c-btn-group|data-sm-columns|data-sm-embed")   # blocks that need editor full

def slugify(t):
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def page_paths(sm):
    """Paths of every page in the new structure: /<slug>, and /<main item>/<slug> for submenu pages."""
    prim = next((l["code"] for l in sm.get("languages", []) if l.get("primary")), None)
    lab = lambda v: (v.get(prim) or next(iter(v.values()), "")) if isinstance(v, dict) else (v or "")
    out = {}
    for i, p in enumerate(sm.get("pages", [])):
        out["/" + p["slug"]] = p["slug"]
        if i == 0 or p["slug"] == "home": out["/"] = p["slug"]
    for m in sm.get("menu", []):
        parent = m.get("page") or slugify(lab(m.get("label")))
        for c in m.get("children") or []:
            if c.get("page"): out[f"/{parent}/{c['page']}"] = c["page"]
    return out

def item_paths(sm, pkg):
    """/<collection page path>/<item slug> → (collection, key, collection page) for every item of a collection with detail pages."""
    out = {}
    for c in sm.get("collections") or []:
        if c.get("detail_pages") is False: continue
        bases = [p for p, sl in PAGES.items() if sl == c.get("page") and p != "/"]
        f = os.path.join(pkg, "collections", f"{c.get('slug')}.jsonl")
        if not bases or not os.path.exists(f): continue
        for line in open(f, encoding="utf-8"):
            try: it = json.loads(line)
            except Exception: continue
            sl = it.get("slug"); sl = (sl.get(PRIMARY[0]) or next(iter(sl.values()), None)) if isinstance(sl, dict) else sl
            if sl:
                for b in bases: out[f"{b}/{sl}"] = (c["slug"], it.get("key"), c["page"])
    return out

def to_page(v, warn, where, rich=False):
    if not isinstance(v, str) or not v.startswith("/") or v.startswith("//"): return v
    path, _, frag = v.partition("#"); path = path.rstrip("/") or "/"
    if path in PAGES: return f"page:{PAGES[path]}" + (f"#{frag}" if frag else "")
    if path in ITEMS:   # spec change 63 d: a link to one item – only in rich text for now
        col, key, cpage = ITEMS[path]
        if rich: return f"item:{col}/{key}"
        warn.append(f"{where}: {v} is the detail page of item {col}/{key} – a link field cannot point to one item yet: page:{cpage}")
        return f"page:{cpage}"
    warn.append(f"{where}: internal link {v} is not a page of sm-package.json (left as a path)")
    return v

def media_index(pkg):
    idx = {}
    for m in json.load(open(os.path.join(pkg, "media.json"), encoding="utf-8")):
        if m.get("url"): idx[m["url"]] = m["id"]
        if m.get("file"): idx[os.path.normpath(m["file"])] = m["id"]
    return idx

def src_to_media(src, idx):
    if src in idx: return "media:" + idx[src]
    p = os.path.normpath(re.sub(r"^(\.\./)+", "", src))
    return "media:" + idx[p] if p in idx else None

SVG_CASE = ("viewBox", "preserveAspectRatio", "gradientUnits", "gradientTransform", "patternUnits", "patternTransform", "clipPathUnits",
            "maskUnits", "maskContentUnits", "markerWidth", "markerHeight", "refX", "refY", "stdDeviation", "textLength", "pathLength", "spreadMethod")
SVG_TAGS = ("linearGradient", "radialGradient", "clipPath", "feGaussianBlur", "foreignObject", "textPath")

def svg_case(s):
    """The HTML parser lowercases attribute and tag names; SVG needs camelCase (viewBox, not viewbox) for an XML parser such as the icon library."""
    if "<svg" not in s: return s
    for a in SVG_CASE: s = re.sub(r"(<[a-zA-Z][^<>]*?\s)" + a.lower() + r"(\s*=)", lambda m: m.group(1) + a + m.group(2), s)
    for t in SVG_TAGS: s = re.sub(r"(</?)" + t.lower() + r"(?=[\s>/])", r"\g<1>" + t, s)
    return s

def inner(el): return svg_case("".join(str(c) for c in el.contents).strip())

TAG_LEVELS = ["h1", "h2", "h3", "h4", "h5", "h6"]

def option_value(el, opts, attr):
    """The current value of an option: the value of its attribute, or the option present in the class list."""
    if attr: return el.get(attr, "")
    cls = el.get("class", [])
    return next((o for o in opts if o in cls), opts[0] if opts else "")

def field_of(el, idx, err, cid):
    """(type, value, extra keys of the field definition) of an element with data-sm-field."""
    if el.has_attr("data-sm-integration"):
        n = el["data-sm-integration"]
        if n not in INTEG: err.append(f"{cid}: integration {n} is not in sm-package.json → integrations"); return "embed", "", {}
        return "embed", INTEG[n], {}
    if el.has_attr("data-sm-options") and not el.has_attr("data-sm-option"):
        opts = [o for o in el["data-sm-options"].split("|") if o]
        return "option", option_value(el, opts, None), {"options": opts}
    if el.has_attr("data-sm-color"): return "color", el["data-sm-color"], {}
    if el.has_attr("data-sm-album"):   # album list (spec change 64): the first child is the item template; with an <img> an image album, else documents
        tpl = next((c for c in el.children if isinstance(c, Tag)), None)
        kind = "image" if tpl is not None and (tpl.name == "img" or tpl.find("img")) else "file"
        return "album", el["data-sm-album"], {"media_type": kind}
    if el.name in ("video", "audio"):
        ref = src_to_media(el.get("src", "") or (el.find("source") or {}).get("src", ""), idx)
        if not ref: err.append(f"{cid}: {el.name} without a media item in media.json")
        return el.name, ref, {}
    if el.name == "svg": return "icon", svg_case(str(el)), {}
    if el.name == "img":
        ref = src_to_media(el.get("src", ""), idx)
        if not ref: err.append(f"{cid}: image without a media item in media.json: {el.get('src')}")
        return "image", ref, {}
    if el.name == "a": return "link", el.get("href", ""), {}
    blocks = [c for c in el.children if isinstance(c, Tag) and (c.name in ("p", "ul", "ol", "h2", "h3", "h4", "h5", "h6", "blockquote", "figure", "hr", "iframe", "table")
              or (c.name == "img" and not c.has_attr("data-sm-field")) or (c.name == "div" and (c.has_attr("data-sm-columns") or c.has_attr("data-sm-embed") or "c-btn-group" in (c.get("class") or []))))]
    if blocks or el.get("data-sm-type") == "richtext": return "richtext", inner(el), {}
    for t in el.find_all(True):
        if t.name not in INLINE_OK: err.append(f"{cid}: field '{el.get('data-sm-field')}' contains <{t.name}> (text allows inline tags only; use a div for rich text)")
    return "text", inner(el), {}

def own_scope(el, scope):
    """True when no repeater container or item lies between el and scope (el belongs to this level)."""
    if el is scope: return True
    p = el.parent
    while p is not None and p is not scope:
        if p.has_attr("data-sm-repeater") or p.has_attr("data-sm-item"): return False
        p = p.parent
    return True

def add_field(out, n, t, v, extra, err, cid):
    if n in out:
        if out[n][:2] != (t, v): err.append(f"{cid}: field '{n}' occurs more than once with a different value")
        return
    out[n] = (t, v, extra)

SOURCE_RE = re.compile(r"item:[a-z0-9][a-z0-9_-]*")

def sourced(el, idx, err, cid):
    """(type, value, extra) of a field; with data-sm-source="item:<key>" the value is that source (spec change 57)."""
    src = el.get("data-sm-source")
    if src is None: return field_of(el, idx, err, cid)
    t, ex_v, ex = field_of(el, idx, [], cid)   # the example content needs no media item
    if t == "richtext": EXAMPLES.setdefault(cid, {})[el.get("data-sm-field")] = ex_v   # its editor follows the example (spec change 63)
    if not SOURCE_RE.fullmatch(src): err.append(f"{cid}: field '{el.get('data-sm-field')}': data-sm-source=\"{src}\" (item:<key>)")
    return t, src, ex

def fields_in(scope, idx, err, cid, include_self=False):
    """Fields of one level: data-sm-field, the heading level of data-sm-tag (<field>_level) and data-sm-option (spec change 45)."""
    out = {}
    mark = lambda e: e.has_attr("data-sm-field") or e.has_attr("data-sm-option") or e.has_attr("data-sm-tag")
    cand = ([scope] if include_self and mark(scope) else []) + scope.find_all(mark)
    for el in cand:
        if el is not scope and not own_scope(el, scope): continue
        if el.find_parent(attrs={"data-sm-form": True}):
            err.append(f"{cid}: field '{el.get('data-sm-field') or el.get('data-sm-option')}' is inside the form – the import replaces the whole <form>, so fields inside it are lost"); continue
        if el.has_attr("data-sm-field"):
            n = el["data-sm-field"]; t, v, ex = sourced(el, idx, err, cid)
            add_field(out, n, t, v, ex, err, cid)
            if el.has_attr("data-sm-tag"):
                opts = [o for o in el["data-sm-tag"].split("|") if o]
                bad = [o for o in opts if o not in TAG_LEVELS]
                if bad or el.name not in TAG_LEVELS: err.append(f"{cid}: field '{n}': data-sm-tag only on h1–h6 with values h1–h6 (got <{el.name}> {el['data-sm-tag']})")
                elif el.name not in opts: err.append(f"{cid}: field '{n}': data-sm-tag must contain the heading's own tag {el.name}")
                add_field(out, n + "_level", "option", el.name, {"options": opts, "target": "tag"}, err, cid)
        elif el.has_attr("data-sm-tag"): err.append(f"{cid}: data-sm-tag on <{el.name}> without data-sm-field – the level belongs to a heading field")
        if el.has_attr("data-sm-option"):
            n = el["data-sm-option"]; opts = [o for o in el.get("data-sm-options", "").split("|") if o]; attr = el.get("data-sm-option-attr")
            if not opts: err.append(f"{cid}: option '{n}' without data-sm-options")
            v = option_value(el, opts, attr)
            src = el.get("data-sm-option-source")   # Q65 c: the option takes the value of the item (a list row or a detail template)
            if src is not None:
                if not SOURCE_RE.fullmatch(src): err.append(f"{cid}: option '{n}': data-sm-option-source=\"{src}\" (item:<key>)")
                v = src
            elif opts and v not in opts: err.append(f"{cid}: option '{n}': current value '{v}' is not in data-sm-options")
            add_field(out, n, "option", v, {"options": opts, "target": f"attr:{attr}" if attr else "class"}, err, cid)
    return out

def nearest_repeater(el):
    p = el.parent
    while p is not None and not p.has_attr("data-sm-repeater"): p = p.parent
    return p

def items_of(rep):
    """The items of a repeater: data-sm-item elements whose nearest repeater container is rep (not those of a nested repeater)."""
    return [it for it in rep.find_all(attrs={"data-sm-item": True}) if nearest_repeater(it) is rep]

def reps_in(scope):
    """Repeater containers of one level (not inside an item or another repeater below scope)."""
    out = []
    for rep in scope.find_all(attrs={"data-sm-repeater": True}):
        p = rep.parent; ok = True
        while p is not None and p is not scope:
            if p.has_attr("data-sm-item") or p.has_attr("data-sm-repeater"): ok = False; break
            p = p.parent
        if ok: out.append(rep)
    return out

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

def item_fields(it, idx, err, cid):
    if it.name in VOID: err.append(f"{cid}: data-sm-item on a void element <{it.name}> – an item is an ordinary element (div, li …) with the element inside it; every row gets [:cmsquickedit:] as its first child")
    defs, row = {}, {}
    for k, (t, v, ex) in fields_in(it, idx, err, cid, include_self=True).items():
        defs[k] = {"name": k, "type": t, **ex}; row[k] = v
    for rep in reps_in(it):
        d, rows = repeater_def(rep, idx, err, cid)
        if d is None: continue
        if d["name"] in defs: err.append(f"{cid}: '{d['name']}' is both a field and a repeater in one item")
        defs[d["name"]] = d; row[d["name"]] = rows
    return defs, row

def repeater_def(rep, idx, err, cid):
    """Definition + rows of a repeater. Items with a block type (data-sm-item="heading", spec change 45) give "blocks":
    one block per type, the first item of each type is its template, every row carries "_block"."""
    n = rep["data-sm-repeater"]
    if rep.find_parent(attrs={"data-sm-form": True}): err.append(f"{cid}: repeater '{n}' is inside the form (lost in the import)"); return None, None
    items = items_of(rep)
    types = [(it.get("data-sm-item") or "").strip() for it in items]
    d = {"name": n, "type": "repeater"}; rows = []
    if any(types):
        if not all(types): err.append(f"{cid}: repeater '{n}': some items have a block type (data-sm-item=\"…\") and some not – give every item its type")
        blocks = {}
        for it, b in zip(items, types):
            b = b or "item"
            if not re.fullmatch(r"[a-z][a-z0-9_]*", b): err.append(f"{cid}: repeater '{n}': block type '{b}' (a-z, 0-9, _)")
            sub, row = item_fields(it, idx, err, cid)
            bl = blocks.setdefault(b, {})
            for k, sd in sub.items(): bl.setdefault(k, sd)
            rows.append({"_block": b, **row})
        d["blocks"] = [{"name": b, "fields": list(f.values())} for b, f in blocks.items()]
    else:
        sub = {}
        for it in items:
            sd, row = item_fields(it, idx, err, cid)
            for k, x in sd.items(): sub.setdefault(k, x)
            rows.append(row)
        d["fields"] = list(sub.values())
    if rep.has_attr("data-sm-max"):
        d["max"] = int(rep["data-sm-max"])
        # a choice between block types (spec change 55 a: data-sm-max="1" with an item per type, e.g. image / video): every item is a
        # template, the value holds only the first max rows
        rows = rows[:d["max"]]
    return d, rows

def lists_in(scope):
    """List containers (data-sm-list) of one level: not inside an item or a repeater below scope (spec change 57)."""
    out = []
    for el in scope.find_all(attrs={"data-sm-list": True}):
        p = el.parent; ok = True
        while p is not None and p is not scope:
            if p.has_attr("data-sm-item") or p.has_attr("data-sm-repeater") or p.has_attr("data-sm-list"): ok = False; break
            p = p.parent
        if ok: out.append(el)
    return out

def list_rows(lst):
    """The row templates of a list: data-sm-item elements with no other item/list/repeater between them and the list."""
    out = []
    for it in lst.find_all(attrs={"data-sm-item": True}):
        p = it.parent; ok = True
        while p is not None and p is not lst:
            if p.has_attr("data-sm-item") or p.has_attr("data-sm-repeater") or p.has_attr("data-sm-list"): ok = False; break
            p = p.parent
        if ok: out.append(it)
    return out

def list_def(lst, idx, err, cid):
    n = lst["data-sm-list"]; col = lst.get("data-sm-collection", "")
    if not col: err.append(f"{cid}: list '{n}' without data-sm-collection")
    rows = list_rows(lst)
    if len(rows) != 1: err.append(f"{cid}: list '{n}' has {len(rows)} row templates (data-sm-item) – exactly one; the preview repeats it for the items")
    d = {"name": n, "type": "list", "collection": col, "fields": []}
    if rows:
        if (rows[0].get("data-sm-item") or "").strip(): err.append(f"{cid}: list '{n}': the row template has a block type – a list has one kind of row (data-sm-item without a value)")
        for k, (t, v, ex) in fields_in(rows[0], idx, err, cid, include_self=True).items():
            d["fields"].append({"name": k, "type": t, **ex, "default": v})
    return d

def component_fields(html, idx, err, cid):
    root = BeautifulSoup(html, "html.parser").find(True)
    defs, vals = [], {}
    for n, (t, v, ex) in fields_in(root, idx, err, cid).items():
        defs.append({"name": n, "type": t, **ex}); vals[n] = v
    for rep in reps_in(root):
        d, rows = repeater_def(rep, idx, err, cid)
        if d is None: continue
        defs.append(d); vals[d["name"]] = rows
    for lst in lists_in(root):
        d = list_def(lst, idx, err, cid)
        if d["name"] in vals: err.append(f"{cid}: '{d['name']}' is both a field and a list"); continue
        defs.append(d); vals[d["name"]] = {}
    return defs, vals

def button_notes(html, cid, warn):
    """Platform buttons (spec change 39): <a class="c-btn" data-sm-field="<name>_link"> with <span class="c-btn__label" data-sm-field="<name>_text">."""
    for a in BeautifulSoup(html, "html.parser").find_all(class_="c-btn"):
        if a.name == "button" and (a.get("type") == "submit" or a.has_attr("data-form-submit") or a.has_attr("data-sm-load-more")): continue   # submit; load more = one text field (spec change 58)
        lab = a.find(class_="c-btn__label"); fn = a.get("data-sm-field")
        shown = (lab or a).get_text(strip=True)[:30]
        if a.name == "a" and not fn and not a.find_parent(attrs={"data-sm-field": True}) and not a.find_parent(attrs={"data-sm-menu": True}):
            warn.append(f"{cid}: button '{shown}' has no fields – put data-sm-field=\"<name>_link\" on the a.c-btn and data-sm-field=\"<name>_text\" on its span.c-btn__label")
        elif fn and not fn.endswith("_link"): warn.append(f"{cid}: button link field '{fn}' – name it <name>_link")
        elif fn and (lab is None or lab.get("data-sm-field") != fn[:-5] + "_text"): warn.append(f"{cid}: button '{fn}' lacks span.c-btn__label with data-sm-field=\"{fn[:-5]}_text\"")
        if lab is not None and lab.has_attr("data-sm-field") and not lab["data-sm-field"].endswith("_text"): warn.append(f"{cid}: button label field '{lab['data-sm-field']}' – name it <name>_text")

# ---------- forms (spec change 43/44) ----------
def ftext(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).replace(" ,", ",").replace(" .", ".").strip() if el is not None else ""

def is_required(el):
    return el.has_attr("required") or el.get("aria-required") == "true" or el.get("data-necessity") == "required"

def field_unit(ctl, form):
    for p in ctl.parents:
        if p is form or p is None: return None
        if "s-field__wrapper" in (p.get("class") or []) or p.name == "fieldset": return p
    return None

def label_of(ctl, unit, form):
    if ctl.get("id"):
        l = form.find("label", attrs={"for": ctl["id"]})
        if l is not None: return ftext(l)
    if unit is not None:
        l = unit.find("legend") or unit.find(class_="s-label") or unit.find("label")
        if l is not None and not l.find(["input", "select", "textarea"]): return ftext(l)
    l = ctl.find_parent("label")
    if l is not None: return ftext(l)
    return ctl.get("aria-label", "").strip()

def option_of(ctl):
    """Text of a radio/checkbox option: its <label> without the input; a link is kept as HTML (check_package warns)."""
    l = ctl.find_parent("label")
    if l is None and ctl.get("id"):
        l = ctl.find_parent("form").find("label", attrs={"for": ctl["id"]}) if ctl.find_parent("form") else None
    if l is None: return ctl.get("value", "")
    if l.find("a"):
        parts = [str(c) for c in l.contents if not (isinstance(c, Tag) and c.name == "input")]
        return re.sub(r"\s+", " ", "".join(parts)).strip()
    return ftext(l)

def width_of(unit, ctl):
    for el in (ctl, unit):
        if el is None: continue
        if el.get("data-sm-width"): v = el["data-sm-width"].rstrip("%")
        else:
            m = re.search(r"--width\s*:\s*([\d.]+)\s*%?", el.get("style", ""))
            if not m: continue
            v = m.group(1)
        try: n = float(v)
        except ValueError: return None
        if abs(n - 66.66) < 0.7: n = 66
        if abs(n - 33.33) < 0.7: n = 33
        return int(n) if n == int(n) else n
    return None

def same_primary(old, new):
    if isinstance(old, dict): return PRIMARY[0] is not None and old.get(PRIMARY[0]) == new
    return False

def keep_lang(new, old):
    """A text per language from the earlier component.json stays while the primary-language text is the same."""
    if isinstance(new, list) and isinstance(old, list) and len(new) == len(old):
        return [o if same_primary(o, n) else n for n, o in zip(new, old)]
    return old if same_primary(old, new) else new

def form_field(form, name, old, err, warn, cid):
    controls, groups, out = [], {}, []
    for ctl in form.find_all(["input", "select", "textarea"]):
        if ctl.name == "input" and (ctl.get("type") or "text").lower() in NO_FIELD_INPUT: continue
        if ctl.find_parent("template"): continue
        typ = ctl.name if ctl.name in ("select", "textarea") else (ctl.get("type") or "text").lower()
        unit = field_unit(ctl, form)
        if typ in ("radio", "checkbox"):
            key = (typ, id(unit) if unit is not None else ctl.get("name") or id(ctl))
            if key in groups: groups[key]["ctls"].append(ctl); continue
            groups[key] = {"type": typ, "unit": unit, "ctls": [ctl]}; controls.append(groups[key]); continue
        controls.append({"type": typ, "unit": unit, "ctls": [ctl]})
    for c in controls:
        ctl, unit, typ = c["ctls"][0], c["unit"], c["type"]
        if typ in ("radio", "checkbox"):
            lab = ""
            if unit is not None:
                l = unit.find("legend") or unit.find(class_="s-label")
                lab = ftext(l) if l is not None and not l.find("input") else ""
            if not lab and len(c["ctls"]) == 1: lab = re.sub(r"<[^>]+>", "", option_of(ctl)).strip()   # a single consent box without a legend
            d = {"type": typ, "label": lab}
            if any(is_required(x) for x in c["ctls"]): d["required"] = True
            w = width_of(unit, ctl)
            if w is not None and w != 100: d["width"] = w
            d["options"] = [option_of(x) for x in c["ctls"]]
            if unit is not None and (unit.select_one(".s-flexdir--row") or "s-flexdir--row" in (unit.get("class") or []) or unit.get("data-sm-layout") == "row"): d["layout"] = "row"
        else:
            d = {"type": typ, "label": label_of(ctl, unit, form)}
            if is_required(ctl): d["required"] = True
            w = width_of(unit, ctl)
            if w is not None and w != 100: d["width"] = w
            if ctl.get("placeholder"): d["placeholder"] = ctl["placeholder"]
            if typ == "select":
                opts = []
                for i, o in enumerate(ctl.find_all("option")):
                    if o.get("value") == "" and (i == 0 or o.has_attr("disabled") or o.has_attr("hidden")):
                        if ftext(o): d["placeholder"] = ftext(o)   # "Maak een keuze" = the placeholder of the dropdown
                        continue
                    opts.append(ftext(o))
                d["options"] = opts
            if ctl.get("autocomplete") and typ != "email": d["autocomplete"] = ctl["autocomplete"]
        if not d["label"]: err.append(f"{cid}: form '{name}', field {len(out) + 1} ({typ}) has no label (<label for>, <legend> or .s-label)")
        out.append(d)
    # texts per language from the earlier run
    oldf = (old or {}).get("fields") or []
    for i, d in enumerate(out):
        if i < len(oldf) and isinstance(oldf[i], dict) and oldf[i].get("type") == d["type"]:
            for k in ("label", "placeholder", "options"):
                if k in d and k in oldf[i]: d[k] = keep_lang(d[k], oldf[i][k])
    f = {"name": name, "type": "form", "fields": out}
    for k in KEEP:
        if old and k in old: f[k] = old[k]
    sub = next((b for b in form.find_all("button") if (b.get("type") or "submit").lower() == "submit"), None) or form.find("input", attrs={"type": "submit"})
    msg = form.find(class_="s-form__msg")
    for key, attr in FORM_SETTINGS:
        v = form.get(attr)
        if v is None and msg is not None and key in ("success", "error"): v = msg.get("data-msg-" + key)
        if v is None:
            if old and key in old: f[key] = old[key]
            continue
        if key == "copy_to_visitor": v = v.strip().lower() in ("", "true", "1", "yes")
        elif key == "redirect": v = to_page(v.strip(), warn, f"{cid}.{name}.redirect")
        else: v = keep_lang(v.strip(), (old or {}).get(key))
        f[key] = v
    if sub is not None:
        lab = sub.find(class_="c-btn__label")
        st = ftext(lab or sub) if sub.name == "button" else sub.get("value", "")
        if st: f["submit"] = keep_lang(st, (old or {}).get("submit"))
    elif old and "submit" in old: f["submit"] = old["submit"]
    order = ["name", "type", "label", "help", "recipient", "subject", "submit", "success", "error", "redirect", "copy_to_visitor", "fields"]
    return {k: f[k] for k in order if k in f}

def component_forms(html, old_defs, err, warn, cid):
    root = BeautifulSoup(html, "html.parser").find(True)
    olds = {d.get("name"): d for d in old_defs if d.get("type") == "form"}
    out = []
    for form in root.find_all(attrs={"data-sm-form": True}):
        n = form["data-sm-form"]
        if form.find_parent(attrs={"data-sm-repeater": True}) or form.find_parent(attrs={"data-sm-item": True}):
            err.append(f"{cid}: form '{n}' is in a repeater – a form is only possible in a block of the component"); continue
        out.append(form_field(form, n, olds.get(n), err, warn, cid))
    return out

def keep_meta(new, old, sub=False):
    """Copy label/help/row_label of the earlier component.json (also for repeater sub-fields and the label of a block)."""
    o = {d["name"]: d for d in old if isinstance(d, dict) and "name" in d}
    for d in new:
        od = o.get(d["name"])
        if not od: continue
        for k in KEEP:
            if k in od and (k != "editor" or d["type"] == "richtext") and (k != "row_label" or d["type"] == "repeater"): d[k] = od[k]
        if sub and d["type"] == "option" and "default" in od: d["default"] = od["default"]   # default for a new row (spec change 45, Q52)
        if d["type"] == "list": keep_meta(d["fields"], od.get("fields", []), True)
        if d["type"] == "repeater":
            if "blocks" in d:
                ob = {b.get("name"): b for b in od.get("blocks", []) if isinstance(b, dict)}
                for b in d["blocks"]:
                    if b["name"] in ob:
                        if "label" in ob[b["name"]]: b["label"] = ob[b["name"]]["label"]
                        keep_meta(b["fields"], ob[b["name"]].get("fields", []), True)
            else:
                keep_meta(d["fields"], od.get("fields", []), True)

def block_labels(defs):
    """A block type without label gets an English one (vocabulary, otherwise the type name in words); a label set by hand is kept."""
    for d in defs:
        if d["type"] != "repeater": continue
        for b in d.get("blocks") or []:
            if not b.get("label"): b["label"] = BLOCK_LABELS.get(b["name"]) or b["name"].replace("_", " ").capitalize()
            block_labels(b["fields"])
        block_labels(d.get("fields") or [])

def row_fields(d, row):
    """The field definitions of one row of a repeater (its block when the repeater has block types)."""
    if "blocks" in d: return next((b["fields"] for b in d["blocks"] if b["name"] == row.get("_block")), [])
    return d.get("fields", [])

def walk_values(defs, vals, fn, where):
    by = {d["name"]: d for d in defs}
    for k in list(vals):
        d = by.get(k)
        if d is None: continue
        if d["type"] == "repeater" and isinstance(vals[k], list):
            for i, row in enumerate(vals[k]):
                if isinstance(row, dict): walk_values(row_fields(d, row), row, fn, f"{where}.{k}[{i}]")
        else: vals[k] = fn(d, vals[k], f"{where}.{k}")

HREF_RE = re.compile(r'href="(/[^"]*)"')

def link_values(defs, vals, warn, where, idx=None):
    """Link fields → page:<slug>, or media:<id> for a document (or other file) of media.json (spec change 55 c: the href in the HTML is
    the package path, e.g. ../../files/attest.pdf, so the preview works); internal links inside a text/richtext value too (spec change 48)."""
    def fn(d, v, w):
        if d["type"] == "link" and idx and isinstance(v, str) and v and not v.startswith(("/", "#", "tel:", "mailto:", "page:", "media:")):
            ref = src_to_media(v, idx)
            if ref: return ref
        if d["type"] == "link": return to_page(v, warn, w)
        if d["type"] in ("text", "richtext") and isinstance(v, str) and "href=" in v:
            v = HREF_RE.sub(lambda m: 'href="' + to_page(m.group(1), warn, w, rich=True) + '"', v)
        if d["type"] == "richtext" and isinstance(v, str) and "<img" in v and idx:   # spec change 63: an image in rich text is media:<id>
            def img_src(m):
                if m.group(1).startswith("media:"): return m.group(0)
                ref = src_to_media(m.group(1), idx)
                if not ref: warn.append(f"{w}: image {m.group(1)} in rich text is not in media.json"); return m.group(0)
                return f'src="{ref}"'
            v = re.sub(r'src="([^"]+)"', img_src, v)
        return v
    walk_values(defs, vals, fn, where)

def set_editors(defs, vals, warn=None, cid=""):
    """editor of a richtext field (spec change 48): kept when set by hand, otherwise inline, or basic when a value holds a list;
    full when a value holds images, embeds, buttons, columns or a divider (spec change 63), also over a lower editor set by hand."""
    seen = {}
    walk_values(defs, vals, lambda d, v, w: (seen.setdefault(id(d), []).append(v), v)[1] if d["type"] == "richtext" else v, "")
    for d in defs:   # a field from the item (data-sm-source): the example in the HTML decides
        if d["type"] == "richtext" and d["name"] in EXAMPLES.get(cid, {}): seen.setdefault(id(d), []).append(EXAMPLES[cid][d["name"]])
    def walk(ds):
        for d in ds:
            if d["type"] == "richtext" and any(FULL_RE.search(str(x)) for x in seen.get(id(d), [])) and d.get("editor") != "full":
                if d.get("editor") and warn is not None: warn.append(f"{cid}: {d['name']}: editor {d['editor']} → full (the value holds images, embeds, buttons, columns or a divider; spec change 63)")
                d["editor"] = "full"
            if d["type"] == "richtext" and "editor" not in d:
                d["editor"] = "basic" if any(re.search(r"<(ul|ol)\b", str(x)) for x in seen.get(id(d), [])) else "inline"
            if d["type"] == "repeater":
                walk(d.get("fields") or [])
                for b in d.get("blocks") or []: walk(b["fields"])
    walk(defs)

def set_albums(defs, alb, prefix=""):
    """albums: "<field>" or "<repeater>.<field>" (nested: "<repeater>.<repeater>.<field>"; block types are not part of the key)."""
    for d in defs:
        key = prefix + d["name"]
        if d["type"] == "image" and key in alb: d["album"] = alb[key]
        if d["type"] in ("repeater", "list"):
            set_albums(d.get("fields") or [], alb, key + ".")
            for b in d.get("blocks") or []: set_albums(b["fields"], alb, key + ".")

def option_defaults(defs, rows):
    """Default of an option field in a repeater row = the value for a NEW row the client adds in the CMS (spec change 45, Q52).
    A default already in component.json is kept; otherwise the value of the first item of that block type (the template);
    a heading level h1 becomes h2 (a new heading in a list is rarely the page title – write h1 by hand where it is)."""
    for d in defs:
        if d["type"] != "repeater": continue
        groups = [(b["fields"], [r for r in rows.get(d["name"]) or [] if r.get("_block") == b["name"]]) for b in d["blocks"]] if "blocks" in d else [(d["fields"], rows.get(d["name"]) or [])]
        for fields, rs in groups:
            first = rs[0] if rs else {}
            for f in fields:
                if f["type"] == "option" and "default" not in f and f["name"] in first:
                    v = first[f["name"]]
                    if f.get("target") == "tag" and v == "h1" and "h2" in (f.get("options") or []): v = "h2"
                    f["default"] = v
            for f in fields:
                if f["type"] == "repeater": option_defaults([f], {f["name"]: [x for r in rs for x in (r.get(f["name"]) or [])]})

def summary(d):
    if d["type"] == "repeater" and "blocks" in d: return d["name"] + "[" + ",".join(b["name"] for b in d["blocks"]) + "]"
    if d["type"] == "repeater": return d["name"] + "[]"
    if d["type"] == "form": return d["name"] + f"{{form: {len(d['fields'])}}}"
    if d["type"] == "list": return d["name"] + f"<{d.get('collection')}: " + ",".join(f["name"] for f in d["fields"]) + ">"
    return d["name"]

def main(pkg):
    idx = media_index(pkg); err = []; per = {}; warn = []
    sm = json.load(open(os.path.join(pkg, "sm-package.json"), encoding="utf-8"))
    PAGES.clear(); PAGES.update(page_paths(sm))
    PRIMARY[0] = next((l["code"] for l in sm.get("languages", []) if l.get("primary")), None)
    ITEMS.clear(); ITEMS.update(item_paths(sm, pkg))
    INTEG.update({i["name"]: i.get("code", "") for i in sm.get("integrations", []) if i.get("type") == "embed"})
    for cid in sorted(os.listdir(os.path.join(pkg, "components"))):
        cdir = os.path.join(pkg, "components", cid); cj = os.path.join(cdir, "component.json")
        if not os.path.exists(cj): continue
        comp = json.load(open(cj, encoding="utf-8"))
        html_ = open(os.path.join(cdir, "component.html"), encoding="utf-8").read()
        button_notes(html_, cid, warn)
        defs, vals = component_fields(html_, idx, err, cid)
        keep_meta(defs, comp.get("fields", []))
        block_labels(defs)
        option_defaults(defs, vals)
        link_values(defs, vals, warn, cid, idx)
        olds = {d.get("name"): d for d in comp.get("fields", []) if isinstance(d, dict)}
        for d in defs:
            if d["type"] != "list": continue
            rowv = {f["name"]: f["default"] for f in d["fields"]}
            link_values(d["fields"], rowv, warn, f"{cid}.{d['name']}", idx)
            for f in d["fields"]: f["default"] = rowv[f["name"]]
            od = olds.get(d["name"]) or {}
            if isinstance(od.get("default"), dict): vals[d["name"]] = od["default"]   # the settings (spec change 57)
        set_editors(defs, vals, warn, cid)
        set_albums(defs, comp.get("albums", {}))
        for d in defs: d["default"] = vals[d["name"]]
        forms = component_forms(html_, comp.get("fields", []), err, warn, cid)
        comp["fields"] = defs + forms
        json.dump(comp, open(cj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        per[cid] = (comp, vals)
    pfiles = sorted(os.path.relpath(os.path.join(r, x), os.path.join(pkg, "pages")).replace(os.sep, "/")
                    for r, _, fs in os.walk(os.path.join(pkg, "pages")) for x in fs if x.endswith(".json"))
    for f in pfiles:   # also pages/<collection>/<key>.json (own detail page of an item, spec change 62)
        pj = os.path.join(pkg, "pages", f); page = json.load(open(pj, encoding="utf-8"))
        own = "item" in page
        for pl in page["components"]:
            cid = pl["component"].split("/")[-1]
            if cid not in per: err.append(f"{f}: component {cid} does not exist"); continue
            if per[cid][0].get("type") in ("header", "footer"): err.append(f"{f}: component {cid} (type {per[cid][0]['type']}) – layout component (sm-package.json → layout), not on a page"); continue
            forms = [d["name"] for d in per[cid][0]["fields"] if d["type"] in ("form", "list")]
            old = pl.get("fields") or {}
            pl["fields"] = dict(per[cid][1])
            for n in forms:
                if isinstance(old.get(n), dict): pl["fields"][n] = old[n]   # the page's own override (form: recipient, subject …; list: settings)
            if own:   # an own detail page: the placement keeps the content of this item (spec change 62)
                defs_ = per[cid][0]["fields"]; names = {d["name"] for d in defs_}
                mine = {k: v for k, v in old.items() if k in names and k not in forms}
                for k in set(old) - names: warn.append(f"{f}: {cid}.{k} is not a field of the component (dropped)")
                link_values(defs_, mine, warn, f"{f}: {cid}", idx)
                pl["fields"].update(mine)
        json.dump(page, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for c, (comp, _) in per.items():
        print(f"{c:10s} {len(comp['fields']):2d} fields: " + ", ".join(summary(d) for d in comp["fields"]))
    for w in warn: print("⚠", w)
    if err: print("ERRORS:"); [print(" -", x) for x in err]; sys.exit(1)
    print("OK")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
