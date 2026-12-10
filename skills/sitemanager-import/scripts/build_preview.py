#!/usr/bin/env python3
"""build_preview.py <package> [page] – sitemanager-import skill, spec sm-package/2.
Builds preview/<page>.html (home → index.html) FROM THE PACKAGE ONLY: meta from sm-package.json → pages[].meta
(pages/<slug>.json → meta wins), JSON-LD, fonts from stylesheet.json, base.css + every component.css,
component.html in page order (embed integrations filled in with their code), then base.js, component.js
and every effect recipe once. The preview proves the package is complete: what is not in the package
is not in the preview. Do not edit the preview by hand: change the package and build again.
The platform classes (spec change 39: .l-container, .l-grid, .c-btn, …) belong to the platform's global stylesheet, which a
package does not contain: the preview puts an approximation in front of base.css (assets/platform-preview-v<platform_classes>.css +
the buttons generated from stylesheet.json → buttons[]). It is for the preview only, never part of the package or the import.
The root font size is the body text of the design, as on the platform (spec change 52): html { font-size: scale.body.size_px }.
The container width comes from stylesheet.json → container (spec change 54): --container-width = width + 2 × gutter.
Optional lighter image for the preview only: preview/assets/<stem>-<width>.webp is used instead of a
package image ../../<path>/<stem>.<ext> (width/height scaled).
Every <ul data-sm-menu> gets the menu of sm-package.json → menu in the markup of the platform's [:swmenu:]
template (boilerplate: li > a.c-nav__item, submenu div.c-nav__sub > ul), like the import renders it.
Run as `build_preview.py --menu <package>` to print that markup (to paste into component.html).
Collections (spec change 57): `build_preview.py <package> <collection>-<key>` builds the preview of a detail template
(collections[].detail.templates[], file pages/<collection>-<key>.json) with the FIRST published item: every field with
data-sm-source="item:<key>" gets the value of that item. A list (data-sm-list + data-sm-collection) repeats its one row template
for the items of collections/<slug>.jsonl with the settings of the placement (categories, match, filters, order, direction,
limit, items; on a detail template without the current item); item:link points to the preview of the detail template.
Load more, scroll and filters (spec change 58): a list with a load-more button (data-sm-load-more), a filter bar
(data-sm-filterbar) or navigation load_more/scroll gets every matching item in a <template> and a small preview script:
the filter groups get one button/option per subcategory (a copy of the data-sm-filter-all template, the example buttons
are left out, as in the import), .s-active on the active one, "load more" adds `limit` rows and gets .s-hidden at the end,
and every change dispatches sm-list:change on the list (new rows are new elements, as on the website).
Own detail pages (spec change 62): `build_preview.py <package> <collection>-<item-key>` builds the own page of an item (detail.file in the
.jsonl) with that item; item:link of such an item points to its own preview; the preview of the template uses the first item without an own page.
A placement whose own value of a top-level text, rich text, image or link field differs from the default (an own detail page) shows that value.
Rich text with the block editor (spec change 63): src="media:<id>" → the image, href="item:<collection>/<key>" → the preview of that item,
and an approximation of the published blocks (columns side by side and stacked on mobile, a row of images, a 16:9 embed, buttons with the
platform classes); the text style comes from base.css (.field-text).
Design files (spec change 66): url("media:<id>") of a design item in base.css and stylesheet.json → page_background.image = the file of the
package; the page background is drawn as the import writes it (after base.css; a design file with attachment fixed = body::before).
Album lists (spec change 64): an album field shows every item of its album in the order of media.json, built from the first child
(the item template) as the import does; the other children in component.html are examples only."""
import json, os, sys, re, html, glob, unicodedata, copy
from bs4 import BeautifulSoup

def read(p): return open(p, encoding="utf-8").read()

def fill_menus(h, menu):
    """Replace the content of every <ul data-sm-menu> (up to its matching </ul>) with the platform menu."""
    out, pos = [], 0
    for m in re.finditer(r'<ul\b[^>]*\bdata-sm-menu\b[^>]*>', h):
        if m.start() < pos: continue
        depth, i = 1, m.end()
        for t in re.finditer(r'<(/?)ul\b[^>]*>', h[m.end():]):
            depth += -1 if t.group(1) else 1
            if depth == 0: i = m.end() + t.start(); break
        out += [h[pos:m.end()], menu]; pos = i
    return "".join(out) + h[pos:]

def menu_html(sm):
    """The menu tree in the markup of the platform's menu template (boilerplate)."""
    prim = next((l["code"] for l in sm["languages"] if l.get("primary")), None)
    lab = lambda v: (v.get(prim) or next(iter(v.values()), "")) if isinstance(v, dict) else (v or "")
    slug = lambda t: re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()).strip("-")
    home = sm["pages"][0]["slug"] if sm["pages"] else "home"
    e = html.escape
    def link(m, parent=None):
        if m.get("url"): return m["url"], "_blank" if m.get("external") else "_self"
        if m.get("anchor"): return "#" + m["anchor"], "_self"
        if m.get("page"):
            if m["page"] == home: return "/", "_self"
            return (f"/{parent}/{m['page']}" if parent else f"/{m['page']}"), "_self"
        return "#", "_self"
    out = []
    for m in sm.get("menu", []):
        name = e(lab(m.get("label"))); href, tgt = link(m)
        if m.get("children"):
            parent = m.get("page") or slug(lab(m.get("label")))
            out.append(f'<li><a class="c-nav__item" href="{e(href)}" target="{tgt}" data-title="{name}">{name}<i class="fa-regular fa-chevron-down" data-media="desktop" aria-hidden="true"></i></a><div class="c-nav__sub"><ul>')
            for c in m["children"]:
                cn = e(lab(c.get("label"))); ch, ct = link(c, parent)
                out.append(f'<li><a class="c-nav__item" href="{e(ch)}" target="{ct}">{cn}</a></li>')
            out.append("</ul></div></li>")
        else:
            out.append(f'<li><a class="c-nav__item" href="{e(href)}" data-title="{name}" target="{tgt}">{name}</a></li>')
    return "".join(out)

SKILL_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

BORDER_RE = re.compile(r"\s*(\d*\.?\d+(?:px|em|rem)|0)\s+solid\s+(.+?)\s*")

def buttons_css(st):
    """The button look from stylesheet.json → buttons[] as the import writes it to the platform's Buttons element (spec change 52):
    colours per type and theme (light/dark, the closest data-theme wins through inherited custom properties), padding, radius and the
    border (<width> solid <colour>, drawn as a box-shadow like the platform: it does not add to the size; currentColor follows the text
    colour, also on hover). Own types (e.g. light) the same way (spec change 59). Font and focus come from the same item (the platform's style AI sets them in the real project)."""
    light, dark, rules = [], [], []
    font0 = next((b.get("font") for b in st.get("buttons", []) if isinstance(b, dict) and b.get("font")), None)   # a type without font gets the first font (spec change 59 d)
    for b in st.get("buttons", []):
        t = b.get("type")
        if not t: continue
        def vs(d):
            bg, fg = d.get("background", "transparent"), d.get("color", "inherit")
            h = d.get("hover") or {}
            return [f"--btn-{t}-bg:{bg}", f"--btn-{t}-fg:{fg}", f"--btn-{t}-hbg:{h.get('background', bg)}", f"--btn-{t}-hfg:{h.get('color', fg)}"]
        light += vs(b); dark += vs(b.get("dark") or b)
        bm = BORDER_RE.fullmatch(str(b.get("border") or ""))
        ring = f"box-shadow:0 0 0 {bm.group(1)} {bm.group(2)};" if bm else ""
        decl = f"background:var(--btn-{t}-bg);color:var(--btn-{t}-fg);" + ring + \
               (f"font:{b.get('font') or font0};" if (b.get("font") or font0) else "") + (f"padding:{b['padding']};" if b.get("padding") else "") + (f"border-radius:{b['radius']};" if b.get("radius") else "")
        rules.append(f'.c-btn[data-button-type="{t}"]{{{decl}}}\n.c-btn[data-button-type="{t}"]:hover,.c-btn[data-button-type="{t}"]:focus-visible{{background:var(--btn-{t}-hbg);color:var(--btn-{t}-hfg);}}')
    head = f":root,[data-theme=\"light\"]{{{';'.join(light)}}}\n[data-theme=\"dark\"]{{{';'.join(dark)}}}" if light else ""
    return "/* buttons from stylesheet.json → buttons[] (preview) */\n" + head + "\n" + "\n".join(rules)

def root_css(st):
    """html { font-size } = the body text of the design (scale.body.size_px), as the platform sets --font-size--base on html."""
    body = (st.get("scale") or {}).get("body") or {}
    px = body.get("size_px")
    if not isinstance(px, (int, float)):
        print("note: stylesheet.json → scale.body.size_px is missing; the preview uses a 16 px root"); px = 16
    return f"/* root = body text of the design (preview; the platform sets it from scale.body.size_px) */\nhtml{{font-size:{px}px}}"

def container_css(st):
    """--container-width / --container-gutter from stylesheet.json → container (spec change 54), as the import sets them on the platform:
    --container-width = width + 2 × gutter; gutter_tablet / gutter_mobile in the platform breakpoints (992 / 576 px)."""
    c = st.get("container")
    if not isinstance(c, dict) or not c.get("width") or not c.get("gutter"): return ""
    bp = st.get("breakpoints") or {}
    tab, mob = bp.get("tablet", 992), bp.get("mobile", 576)
    out = [f"/* container from stylesheet.json (preview; the import sets these platform variables) */",
           f":root{{--container-gutter:{c['gutter']};--container-width:calc({c['width']} + 2 * var(--container-gutter))}}"]
    if c.get("gutter_tablet"): out.append(f"@media (max-width:{tab - 0.02}px){{:root{{--container-gutter:{c['gutter_tablet']}}}}}")
    if c.get("gutter_mobile"): out.append(f"@media (max-width:{mob - 0.02}px){{:root{{--container-gutter:{c['gutter_mobile']}}}}}")
    return "\n".join(out)

def page_bg_css(st, media):
    """stylesheet.json → page_background as the import writes it (spec changes 61, 66): the colour on body (the platform rule
    body { background: var(--color_body-bg) } beats base.css), the image layers with url("media:<id>") → the design file of the package;
    a design file with attachment fixed = a fixed layer body::before (background-attachment: fixed fails on iOS)."""
    pb = st.get("page_background")
    if not isinstance(pb, dict) or not pb.get("color"): return ""
    img = pb.get("image")
    def res(v):
        v = re.sub(r"^\s*media:([^\s,]+)\s*$", r'url("media:\1")', v)
        return re.sub(r"media:([A-Za-z0-9._/-]*[A-Za-z0-9_-])", lambda m: "../" + (media.get(m.group(1)) or {}).get("file", m.group(0)), v)
    props = "".join(f"background-{k}:{pb[k]};" for k in ("repeat", "size", "position") if pb.get(k))
    out = ["/* page background from stylesheet.json (preview; the import writes it in Tokens & Setup) */", f"body{{background-color:{pb['color']}}}"]
    if isinstance(img, str) and img.strip():
        design = "media:" in img
        if design and "fixed" in str(pb.get("attachment") or "").lower():
            out.append("body{isolation:isolate;background-image:none}")
            out.append(f'body::before{{content:"";position:fixed;top:0;right:0;bottom:0;left:0;z-index:-1;pointer-events:none;background-color:{pb["color"]};background-image:{res(img)};{props}}}')
        else:
            out.append(f"body{{background-image:{res(img)};{props}" + (f"background-attachment:{pb['attachment']};" if pb.get("attachment") else "") + "}")
    return "\n".join(out)

def platform_css(sm, st):
    """Preview-only stand-in for the platform's global stylesheet classes of the boilerplate version in sm-package.json → platform_classes."""
    ver = sm.get("platform_classes")
    p = os.path.join(SKILL_DIR, "assets", f"platform-preview-v{ver}.css")
    if not (isinstance(ver, str) and os.path.exists(p)):
        print(f"note: no preview stand-in for platform_classes {ver!r}; the platform classes are unstyled in the preview"); return ""
    return read(p) + "\n" + buttons_css(st)

COLUMN_WIDTHS = ("1-1", "1-2", "2-1", "1-3", "3-1", "1-1-1", "1-2-1", "2-1-1", "1-1-2", "1-1-1-1")
def editor_css():
    """Preview only: roughly how Editor.js publishes the blocks of a rich text field with editor full (spec change 63 f)."""
    cols = "".join(f'[data-sm-columns="{w}"]{{grid-template-columns:{" ".join(x + "fr" for x in w.split("-"))}}}' for w in COLUMN_WIDTHS)
    return ("/* preview: blocks of the text editor (spec change 63) – on the platform Editor.js publishes them */\n"
            "[data-sm-columns]{display:grid;gap:var(--gap,2rem);align-items:start}" + cols +
            "@media (max-width:767.98px){[data-sm-columns]{grid-template-columns:1fr}}"
            "[data-sm-columns]>div>*+*{margin-top:1em}"
            "[data-sm-field] img:not([data-sm-field]){display:block;max-width:100%;height:auto}"
            "[data-sm-field] figure{margin:0}"
            "figure[data-sm-images]{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;gap:1rem}"
            "figure[data-sm-images] img{width:100%;height:100%;object-fit:cover}"
            "[data-sm-field] iframe{display:block;width:100%;height:auto;aspect-ratio:16/9;border:0}"
            "[data-sm-field] .c-btn-group{display:flex;flex-wrap:wrap;gap:.75rem;margin-block:1em}"
            "[data-sm-field] hr{border:0;border-top:1px solid currentColor;opacity:.25;margin-block:2em}")

# ---- collections (spec change 57) ----
def load_items(pkg, slug):
    p = os.path.join(pkg, "collections", slug + ".jsonl")
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()] if os.path.exists(p) else []

def ordered(col, items):
    its = [i for i in items if i.get("published", True) is not False]
    if col.get("order") == "manual": its.sort(key=lambda i: i.get("order") or 10**6)
    return its

def pick(col, items, st, current=None):
    """Items of a list with its settings (the platform's renderlist, roughly): random and navigation are not simulated."""
    its = [i for i in ordered(col, items) if not current or i.get("key") != current.get("key")]
    st = st if isinstance(st, dict) else {}
    if st.get("items"):
        by = {i["key"]: i for i in its}; its = [by[k] for k in st["items"] if k in by]
    else:
        cats = st.get("categories")
        if cats:
            m = all if st.get("match") == "all" else any
            its = [i for i in its if m(c in (i.get("categories") or []) for c in cats)]
        fdef = {f["key"]: f.get("default", False) for f in col.get("filters") or []}
        for k, v in (st.get("filters") or {}).items():
            its = [i for i in its if (i.get("filters") or {}).get(k, fdef.get(k, False)) == v]
        o = st.get("order")
        if o == "title": its.sort(key=lambda i: str(i.get("title")))
        elif o and o.startswith("field:"): its.sort(key=lambda i: str((i.get("fields") or {}).get(o[6:], "")))
        if st.get("direction") == "desc": its.reverse()
    if st.get("limit"): its = its[:int(st["limit"])]
    return its

PV_LIST_JS = r"""(() => {   /* preview only: load more, scroll and filters of a list (spec change 58) – on the website SM Filter of the platform does this */
  document.querySelectorAll('template[data-pv-rows]').forEach(tpl => {
    const name = tpl.dataset.pvRows, blk = tpl.closest('[data-sm-block]') || tpl.parentElement;
    const list = blk.querySelector('[data-sm-list="' + name + '"]'); if (!list) return;
    const rows = [...tpl.content.children], limit = +list.dataset.pvLimit || 0, nav = list.dataset.pvNav || 'none';
    const btn = blk.querySelector('[data-sm-load-more="' + name + '"]'), bar = blk.querySelector('[data-sm-filterbar="' + name + '"]');
    const step = limit || rows.length, sel = {};
    let shown = step;
    const match = r => {
      const cats = (r.dataset.pvCats || '').split(' '), gs = Object.keys(sel).filter(g => sel[g].length);
      if (!gs.length) return true;
      const res = gs.map(g => { const grp = bar.querySelector('[data-sm-filter-group="' + g + '"]');
        return (grp.dataset.smLogic || 'or') === 'and' ? sel[g].every(c => cats.includes(c)) : sel[g].some(c => cats.includes(c)); });
      return ((bar && bar.dataset.smLogic) || 'and') === 'or' ? res.some(Boolean) : res.every(Boolean);
    };
    const render = ev => {
      const fit = rows.filter(match);
      list.replaceChildren(...fit.slice(0, shown).map(r => r.cloneNode(true)));
      if (btn) btn.classList.toggle('s-hidden', nav !== 'load_more' || shown >= fit.length);
      if (ev) list.dispatchEvent(new CustomEvent('sm-list:change', { bubbles: true }));
    };
    if (btn) btn.addEventListener('click', () => { shown += step; render(true); });
    if (nav === 'scroll' && limit && 'IntersectionObserver' in window) {
      const s = document.createElement('div'); s.style.height = '1px'; list.after(s);
      new IntersectionObserver(es => { if (es[0].isIntersecting && shown < rows.filter(match).length) { shown += step; render(true); } }).observe(s);
    }
    if (bar) bar.querySelectorAll('[data-sm-filter-group]').forEach(g => {
      const key = g.dataset.smFilterGroup, ty = g.dataset.smFilterType, sl = g.querySelector('select'); sel[key] = [];
      if (ty === 'select' && sl) { sl.addEventListener('change', () => { const o = sl.selectedOptions[0]; sel[key] = o && o.dataset.pvFilter ? [o.dataset.pvFilter] : []; shown = step; render(true); }); return; }
      g.querySelectorAll('[data-pv-filter]').forEach(b => b.addEventListener('click', e => {
        e.preventDefault(); const v = b.dataset.pvFilter;
        sel[key] = !v ? [] : ty === 'buttons_multi' ? (sel[key].includes(v) ? sel[key].filter(x => x !== v) : [...sel[key], v]) : [v];
        g.querySelectorAll('[data-pv-filter]').forEach(x => x.classList.toggle('s-active', x.dataset.pvFilter ? sel[key].includes(x.dataset.pvFilter) : !sel[key].length));
        shown = step; render(true);
      }));
    });
    render(false);
  });
})();
"""

def cat_tree(col):
    """category key -> (parent key, [child keys]) over the whole tree, and key -> label."""
    par, kids, lab = {}, {}, {}
    def walk(cs, parent):
        for c in cs or []:
            if not isinstance(c, dict): continue
            par[c.get("key")] = parent; lab[c.get("key")] = c.get("label")
            kids[c.get("key")] = [x.get("key") for x in c.get("children") or [] if isinstance(x, dict)]
            walk(c.get("children"), c.get("key"))
    walk(col.get("categories"), None)
    return par, kids, lab

def main(pkg, page="home"):
    J = lambda *p: json.load(open(os.path.join(pkg, *p), encoding="utf-8"))
    sm, st, media = J("sm-package.json"), J("stylesheet.json"), {m["id"]: m for m in J("media.json")}
    cols = {c["slug"]: c for c in sm.get("collections") or []}
    items = {s_: load_items(pkg, s_) for s_ in cols}
    tpl_name = {}   # collection slug -> preview name of its (first) detail template
    for s_, c in cols.items():
        t_ = ((c.get("detail") or {}).get("templates") or [None])[0]
        if t_: tpl_name[s_] = os.path.splitext(os.path.basename(t_["file"]))[0]
    own_pages = {}   # preview name -> (collection, item, file) of an item with an own detail page (spec change 62)
    for s_, c in cols.items():
        for it in items[s_]:
            f_ = (it.get("detail") or {}).get("file") if isinstance(it.get("detail"), dict) else None
            if f_:
                n_ = f"{s_}-{it.get('key')}"
                if n_ in tpl_name.values(): print(f"preview name {n_} of the own page of item {it.get('key')} is also the name of a detail template"); return 1
                own_pages[n_] = (s_, it, f_)
    entry = next((p for p in sm["pages"] if p["slug"] == page), None)
    current, cur_col = None, None
    if not entry and (page in tpl_name.values() or page in own_pages):   # a detail page: the template with its first item, or an own page
        if page in own_pages: cur_col, current, file_ = own_pages[page]
        else:
            cur_col = next(s_ for s_, n_ in tpl_name.items() if n_ == page)
            first = [i for i in ordered(cols[cur_col], items[cur_col]) if not i.get("detail")]
            if not first: print(f"collection {cur_col} has no published item without an own page for the preview of the template"); return 1
            current = first[0]; file_ = cols[cur_col]["detail"]["templates"][0]["file"]
        sd = dict(current.get("seo") or {})
        entry = {"slug": page, "status": "built", "file": file_, "meta": {"title": sd.get("title") or current.get("title"), "description": sd.get("description", ""),
                 "og_title": sd.get("og_title"), "og_description": sd.get("og_description"), "og_image": sd.get("og_image") or "media:", "structured_data": sd.get("structured_data")}}
        entry["meta"] = {k: v for k, v in entry["meta"].items() if v}
        hp_ = next((p for p in sm["pages"] if p.get("file")), None)
        home_meta = dict((hp_ or {}).get("meta") or {}); home_meta.update(J(hp_["file"]).get("meta") or {} if hp_ else {})
        for k in ("favicon", "theme_color"):
            if k in home_meta: entry["meta"].setdefault(k, home_meta[k])
    if not entry or entry.get("status") != "built": print(f"page {page} is not a built page in sm-package.json"); return 1
    pag = J(entry.get("file", f"pages/{page}.json"))
    meta = dict(entry.get("meta") or {}); meta.update({k: v for k, v in (pag.get("meta") or {}).items() if not current})  # pages/<slug>.json wins
    prim = next((x["code"] for x in sm["languages"] if x.get("primary")), None)
    for k, v in list(meta.items()):
        if isinstance(v, dict) and k != "structured_data": meta[k] = v.get(prim) or next(iter(v.values()))
    def media_url(ref):
        m = media.get(ref.split(":", 1)[1])
        if not m: return ref
        return m.get("url") or ("../" + m["file"])
    def lighter(m):  # optional lighter preview image: preview/assets/<stem>-<width>.webp
        tag, src = m.group(0), m.group(1)
        stem = os.path.splitext(os.path.basename(src))[0]
        cand = sorted(glob.glob(os.path.join(pkg, "preview", "assets", stem + "-[0-9]*.webp")))
        if not cand: return tag.replace(f'src="../../{src}"', f'src="../{src}"')
        f = os.path.basename(cand[0]); w = int(re.search(r"-(\d+)\.webp$", f).group(1))
        tag = tag.replace(f'src="../../{src}"', f'src="assets/{f}"')
        ow, oh = re.search(r'\swidth="(\d+)"', tag), re.search(r'\sheight="(\d+)"', tag)
        if ow and oh and int(ow.group(1)) > w:
            tag = tag.replace(ow.group(0), f' width="{w}"').replace(oh.group(0), f' height="{round(int(oh.group(1)) * w / int(ow.group(1)))}"')
        return tag
    def txt(v):
        return v.get(prim) or next(iter(v.values()), "") if isinstance(v, dict) else ("" if v is None else str(v))
    def item_href(col, it):
        if it is None: return "#"
        if isinstance(it.get("detail"), dict) and it["detail"].get("file"): return f"{col}-{it.get('key')}.html"
        return (tpl_name[col] + ".html") if col in tpl_name else "#"
    home_slug = sm["pages"][0]["slug"] if sm["pages"] else "home"
    def rich_html(v):   # rich text values: page:, item:, media: → preview paths (spec changes 48, 63)
        v = re.sub(r'href="page:([a-z0-9-]+)', lambda m_: 'href="' + ("index" if m_.group(1) == home_slug else m_.group(1)) + '.html', str(v))
        v = re.sub(r'href="item:([a-z0-9-]+)/([a-z0-9_-]+)"', lambda m_: 'href="' + item_href(m_.group(1), next((i for i in items.get(m_.group(1), []) if i.get("key") == m_.group(2)), None)) + '"', v)
        def img_(m_):   # the editor publishes an image of the media library with its size; lazy below the fold
            mi = media.get(m_.group(1).split(":", 1)[1]) or {}
            wh = (f' width="{mi["width"]}" height="{mi["height"]}"' if mi.get("width") and mi.get("height") else "")
            return 'src="' + media_url(m_.group(1)) + '"' + wh + ' loading="lazy"'
        return re.sub(r'src="(media:[^"]+)"', img_, v)
    def item_value(it, key, col, raw=False):
        if key == "link": return item_href(col, it)
        if key == "title": return txt(it.get("title"))
        if key in ("seo_title", "seo_description"): return txt((it.get("seo") or {}).get(key[4:]))
        v = (it.get("fields") or {}).get(key)
        fd = next((f for f in cols[col].get("fields") or [] if f["key"] == key), {})
        if raw: return txt(v)
        if fd.get("type") == "options":
            return txt(next((o.get("label") for o in fd.get("options") or [] if o.get("value") == v), v))
        return v if isinstance(v, str) and v.startswith("media:") else txt(v)
    def fill_option(el, val, opts, attr):   # Q65 c: the item's value becomes the class or attribute value
        if attr: el[attr] = val; return
        el["class"] = [c_ for c_ in el.get("class", []) if c_ not in opts] + ([val] if val else [])
    def fill(el, val):
        if el.has_attr("data-sm-options") and el.has_attr("data-sm-field") and not el.has_attr("data-sm-option"):
            return fill_option(el, val, el["data-sm-options"].split("|"), None)
        if el.has_attr("data-sm-color") and el.has_attr("data-sm-field"):
            return   # a colour from the item: the preview keeps the example colour
        if el.name == "img":
            m = media.get(str(val).split(":", 1)[1]) if str(val).startswith("media:") else None
            if not m: return
            el["src"] = m.get("url") or ("../" + m["file"]); el["alt"] = txt(m.get("alt"))
            for k in ("width", "height"):
                if m.get(k): el[k] = str(m[k])
            if el.has_attr("style"): del el["style"]
        elif el.name == "a": el["href"] = val
        elif el.name in ("svg", "video", "audio"): return
        else:
            el.clear(); el.append(BeautifulSoup(rich_html(val), "html.parser"))
    def placement_fill(h, pl, comp):
        """Own values of a placement (an own detail page, spec change 62) for top-level text, rich text, image and link fields."""
        vals = pl.get("fields") or {}
        ch = [(d, vals[d["name"]]) for d in comp.get("fields", []) if isinstance(d, dict) and d.get("type") in ("text", "richtext", "image", "link")
              and d.get("name") in vals and vals[d["name"]] != d.get("default") and not (isinstance(vals[d["name"]], str) and vals[d["name"]].startswith("item:"))]
        if not ch: return h
        soup = BeautifulSoup(h, "html.parser")
        for d, v in ch:
            v = txt(v) if isinstance(v, dict) else v
            if d["type"] == "link": v = rich_html(f'href="{v}"')[6:-1] if v.startswith(("page:", "item:")) else (media_url(v) if v.startswith("media:") else v)
            for el in soup.find_all(attrs={"data-sm-field": d["name"]}):
                if el.find_parent(attrs={"data-sm-repeater": True}) or el.find_parent(attrs={"data-sm-list": True}): continue
                fill(el, v)
        return str(soup)
    def album_fill(h, pl, comp):
        """An album field (spec change 64): every item of the album, in the order of media.json, from the first child (the item template),
        as the import does; an image album gets src, alt, width/height and every attribute that pointed to the template image, a document
        album the href and (a link with only text) the file name; ids in the template are removed."""
        albs = [d for d in comp.get("fields", []) if isinstance(d, dict) and d.get("type") == "album"]
        if not albs: return h
        soup = BeautifulSoup(h, "html.parser")
        for d in albs:
            v = (pl.get("fields") or {}).get(d["name"], d.get("default"))
            slug = v[6:] if isinstance(v, str) and v.startswith("album:") else v
            for box in soup.find_all(attrs={"data-sm-field": d["name"], "data-sm-album": True}):
                tpl = next((x for x in box.children if getattr(x, "name", None)), None)
                if tpl is None: continue
                timg = tpl if tpl.name == "img" else tpl.find("img")
                kind = "image" if timg is not None else "file"
                its = [m for m in media.values() if m.get("album") == slug and (m.get("type") == "file") == (kind == "file")]
                orig = timg.get("src") if timg is not None else None
                out = []
                for m in its:
                    c = copy.copy(tpl); url = m.get("url") or ("../" + m["file"])
                    for x in [c] + c.find_all(True):
                        if x.has_attr("id"): del x["id"]
                    if kind == "image":
                        im = c if c.name == "img" else c.find("img")
                        for x in [c] + c.find_all(True):
                            for a_ in list(x.attrs):
                                if x.attrs[a_] == orig: x[a_] = url
                        im["src"] = url; im["alt"] = txt(m.get("alt"))
                        for k in ("srcset", "sizes"):
                            if im.has_attr(k): del im[k]
                        for k in ("width", "height"):
                            if m.get(k): im[k] = str(m[k])
                    else:
                        a_ = c if c.name == "a" else c.find("a")
                        if a_ is not None:
                            a_["href"] = url
                            if not a_.find(True): a_.string = os.path.basename(m.get("file") or m.get("url") or "")
                    out.append(c)
                box.clear()
                for c in out: box.append("\n"); box.append(c)
                if out: box.append("\n")
        return str(soup)
    def collections_fill(h, pl, comp):
        if "data-sm-list" not in h and not (current and ("data-sm-source" in h or "data-sm-option-source" in h)): return h
        soup = BeautifulSoup(h, "html.parser")
        defs = {d.get("name"): d for d in comp.get("fields", []) if isinstance(d, dict)}
        for lst in soup.find_all(attrs={"data-sm-list": True}):
            col = lst.get("data-sm-collection"); rows = lst.find_all(attrs={"data-sm-item": True})
            if col not in cols or not rows: continue
            row = rows[0]; d = defs.get(lst["data-sm-list"]) or {}
            st_ = (pl.get("fields") or {}).get(lst["data-sm-list"]) if isinstance((pl.get("fields") or {}).get(lst["data-sm-list"]), dict) else d.get("default")
            name = lst["data-sm-list"]; blk = lst.find_parent(attrs={"data-sm-block": True}) or lst.parent
            btn = blk.find(attrs={"data-sm-load-more": name}); bar = blk.find(attrs={"data-sm-filterbar": name})
            sd_ = st_ if isinstance(st_, dict) else {}
            nav, lim = sd_.get("navigation", "none"), int(sd_.get("limit") or 0)
            live = bool(btn or bar or nav in ("load_more", "scroll"))   # spec change 58
            its = pick(cols[col], items[col], {k: v for k, v in sd_.items() if k != "limit"} if live else st_, current if col == cur_col else None)
            par, kids, lab = cat_tree(cols[col])
            def with_parents(cs):
                out = []
                for c_ in cs or []:
                    while c_ and c_ not in out: out.append(c_); c_ = par.get(c_)
                return out
            new = []
            for it in its:
                r = copy.copy(row)
                for el in [r] + r.find_all(attrs={"data-sm-source": True}):
                    if el.has_attr("data-sm-source"): fill(el, item_value(it, el["data-sm-source"][5:], col, raw=el.has_attr("data-sm-options") and not el.has_attr("data-sm-option")))
                for el in [r] + r.find_all(attrs={"data-sm-option-source": True}):
                    if el.has_attr("data-sm-option-source"): fill_option(el, item_value(it, el["data-sm-option-source"][5:], col, raw=True), el.get("data-sm-options", "").split("|"), el.get("data-sm-option-attr"))
                if live: r["data-pv-cats"] = " ".join(with_parents(it.get("categories")))
                new.append(r)
            for x in rows: x.extract()
            for r in (new[:lim] if live and lim else new): lst.append(copy.copy(r) if live else r)
            if live:
                lst["data-pv-limit"] = str(lim); lst["data-pv-nav"] = nav
                tpl = soup.new_tag("template"); tpl["data-pv-rows"] = name
                for r in new: tpl.append(r)
                lst.insert_after(tpl)
                if btn is not None and (nav != "load_more" or len(new) <= lim or not lim): btn["class"] = btn.get("class", []) + ["s-hidden"]
                for g in (bar.find_all(attrs={"data-sm-filter-group": True}) if bar is not None else []):
                    t_ = g.find(attrs={"data-sm-filter-all": True})
                    if t_ is None: continue
                    box = t_.find_parent("select") if t_.name == "option" else g
                    for x in [x for x in box.find_all(t_.name) if x is not t_]: x.extract()   # examples: left out, as in the import
                    t_["data-pv-filter"] = ""
                    if t_.name != "option": t_["class"] = t_.get("class", []) + ["s-active"]
                    after = t_
                    for k in kids.get(g["data-sm-filter-group"]) or []:
                        b_ = copy.copy(t_)
                        for a_ in ("data-sm-filter-all", "data-sm-field"):
                            if b_.has_attr(a_): del b_[a_]
                        b_["class"] = [c_ for c_ in b_.get("class", []) if c_ != "s-active"] or None
                        if b_["class"] is None: del b_["class"]
                        b_["data-pv-filter"] = k
                        if t_.name == "option": b_["value"] = k
                        b_.string = txt(lab.get(k)) or k
                        after.insert_after(b_); after = b_
        if current:
            for el in soup.find_all(attrs={"data-sm-source": True}):
                if el.find_parent(attrs={"data-sm-list": True}): continue
                fill(el, item_value(current, el["data-sm-source"][5:], cur_col, raw=el.has_attr("data-sm-options") and not el.has_attr("data-sm-option")))
            for el in soup.find_all(attrs={"data-sm-option-source": True}):
                if el.find_parent(attrs={"data-sm-list": True}): continue
                fill_option(el, item_value(current, el["data-sm-option-source"][5:], cur_col, raw=True), el.get("data-sm-options", "").split("|"), el.get("data-sm-option-attr"))
        return str(soup)
    MENU = menu_html(sm)
    base_css = re.sub(r"media:([A-Za-z0-9._/-]*[A-Za-z0-9_-])", lambda m: "../" + media[m.group(1)]["file"] if media.get(m.group(1), {}).get("file") else m.group(0), read(os.path.join(pkg, st.get("base_css", "base.css"))))   # design files (spec change 66)
    css, head_h, main_h, foot_h, js_comp, effects = [root_css(st), platform_css(sm, st), container_css(st), editor_css(), base_css, page_bg_css(st, media)], [], [], [], [], []
    lay = sm.get("layout") or {}
    order = [{"component": "components/" + c, "type": "header"} for c in lay.get("header", [])] + \
            [pl for pl in pag["components"] if pl.get("type") not in ("header", "footer")] + \
            [{"component": "components/" + c, "type": "footer"} for c in lay.get("footer", [])]   # layout header/footer around the page
    for pl in order:
        cdir = os.path.join(pkg, pl["component"]); comp = json.load(open(os.path.join(cdir, "component.json"), encoding="utf-8"))
        h = read(os.path.join(cdir, comp["files"]["html"]))
        h = re.sub(r'<(?:img|video|source|audio)\b[^>]*\ssrc="\.\./\.\./([^"]+)"[^>]*>', lighter, h)  # package paths → paths from preview/
        h = h.replace('poster="../../', 'poster="../')
        h = h.replace('href="../../', 'href="../')   # a document of the package (files/…, spec change 55 c)
        for mx in sorted(set(re.findall(r'data-sm-max="(\d+)"', h))):   # items beyond the limit are templates only (spec change 55 a)
            r_ = f'[data-sm-max="{mx}"] > [data-sm-item]:nth-child(n+{int(mx) + 1}){{display:none}}'
            if r_ not in css: css.append(r_)
        h = placement_fill(h, pl, comp)
        h = album_fill(h, pl, comp)
        h = collections_fill(h, pl, comp)
        if "data-pv-rows" in h and PV_LIST_JS not in js_comp:
            js_comp.append(PV_LIST_JS); css.append(".s-hidden{display:none!important}   /* preview: the import adds the CSS of SM Filter */")
        h = fill_menus(h, MENU)
        for integ in sm.get("integrations", []):
            if integ.get("type") == "embed":
                h = re.sub(r'(<div[^>]*data-sm-integration="%s"[^>]*>)(</div>)' % re.escape(integ["name"]), lambda m: m.group(1) + integ["code"] + m.group(2), h)
        if comp["files"].get("css"): css.append(read(os.path.join(cdir, comp["files"]["css"])))
        (head_h if pl["type"] == "header" else foot_h if pl["type"] == "footer" else main_h).append(h)
        if comp["files"].get("js"): js_comp.append(read(os.path.join(cdir, comp["files"]["js"])))
        e = comp.get("effect")
        if e and e["script"] not in effects: effects.append(e["script"])
    t = html.escape
    jsonld = ""
    if meta.get("structured_data"):
        sd = re.sub(r'"media:([^"]+)"', lambda m: json.dumps(media_url("media:" + m.group(1))), json.dumps(meta["structured_data"], ensure_ascii=False))
        jsonld = '\n<script type="application/ld+json">' + sd.replace("</", "<\\/") + "</script>"
    lang = next((x.get("locale") or x["code"] for x in sm["languages"] if x.get("primary")), "en")
    icons = ""
    fav = media.get((meta.get("favicon") or "media:").split(":", 1)[1])
    if fav:
        v = fav.get("variants") or {}
        icons += f'\n<link rel="icon" href="../{v.get("32") or fav.get("file") or ""}" type="image/png" sizes="32x32">' if (v.get("32") or fav.get("file")) else f'\n<link rel="icon" href="{t(fav.get("url", ""))}">'
        if v.get("180"): icons += f'\n<link rel="apple-touch-icon" href="../{v["180"]}">'
    theme = f'\n<meta name="theme-color" content="{t(meta["theme_color"])}">' if meta.get("theme_color") else ""
    fonts = st.get("fonts_source") or {}
    if isinstance(fonts, str): fonts = {"url": fonts}
    font_link = f'\n<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n<link href="{t(fonts["url"])}" rel="stylesheet">' if fonts.get("url") else ""
    out = f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t(meta['title'])}</title>
<!-- PREVIEW – built from import package {sm['client']['slug']} (spec {sm['spec']}, level {sm['level']}) with build_preview.py. Do not edit: change the package and build again. -->
<meta name="description" content="{t(meta['description'])}">
<meta property="og:type" content="website">
<meta property="og:title" content="{t(meta.get('og_title', meta['title']))}">
<meta property="og:description" content="{t(meta.get('og_description', meta['description']))}">
<meta property="og:image" content="{t(media_url(meta['og_image']))}">{icons}{theme}{jsonld}{font_link}
<style>
{chr(10).join(css)}
</style>
</head>
<body>
{chr(10).join(head_h)}
<main id="main">
{chr(10).join(main_h)}
</main>
{chr(10).join(foot_h)}
<script>
{read(os.path.join(pkg, st.get('base_js', 'base.js')))}
</script>
"""
    for j in js_comp: out += "<script>\n" + j + "</script>\n"
    for e in effects: out += f"<script>/* {e} */\n" + read(os.path.join(pkg, e)) + "</script>\n"
    out += "</body>\n</html>\n"
    name = "index.html" if page == "home" else page + ".html"
    os.makedirs(os.path.join(pkg, "preview"), exist_ok=True)
    open(os.path.join(pkg, "preview", name), "w", encoding="utf-8").write(out)
    print(f"preview/{name}: {len(out)//1024} KB, {len(order)} components (layout {len(lay.get('header', []))}+{len(lay.get('footer', []))}), effects: {', '.join(os.path.basename(e) for e in effects) or 'none'}")
    return 0

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--menu":
        print(menu_html(json.load(open(os.path.join(sys.argv[2], "sm-package.json"), encoding="utf-8")))); sys.exit(0)
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ".", sys.argv[2] if len(sys.argv) > 2 else "home"))
