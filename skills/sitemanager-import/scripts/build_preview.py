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
Run as `build_preview.py --menu <package>` to print that markup (to paste into component.html)."""
import json, os, sys, re, html, glob, unicodedata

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
    colour, also on hover). Font and focus come from the same item (the platform's style AI sets them in the real project)."""
    light, dark, rules = [], [], []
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
               (f"font:{b['font']};" if b.get("font") else "") + (f"padding:{b['padding']};" if b.get("padding") else "") + (f"border-radius:{b['radius']};" if b.get("radius") else "")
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

def platform_css(sm, st):
    """Preview-only stand-in for the platform's global stylesheet classes of the boilerplate version in sm-package.json → platform_classes."""
    ver = sm.get("platform_classes")
    p = os.path.join(SKILL_DIR, "assets", f"platform-preview-v{ver}.css")
    if not (isinstance(ver, str) and os.path.exists(p)):
        print(f"note: no preview stand-in for platform_classes {ver!r}; the platform classes are unstyled in the preview"); return ""
    return read(p) + "\n" + buttons_css(st)

def main(pkg, page="home"):
    J = lambda *p: json.load(open(os.path.join(pkg, *p), encoding="utf-8"))
    sm, st, media = J("sm-package.json"), J("stylesheet.json"), {m["id"]: m for m in J("media.json")}
    entry = next((p for p in sm["pages"] if p["slug"] == page), None)
    if not entry or entry.get("status") != "built": print(f"page {page} is not a built page in sm-package.json"); return 1
    pag = J(entry.get("file", f"pages/{page}.json"))
    meta = dict(entry.get("meta") or {}); meta.update(pag.get("meta") or {})  # pages/<slug>.json wins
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
    MENU = menu_html(sm)
    css, head_h, main_h, foot_h, js_comp, effects = [root_css(st), platform_css(sm, st), container_css(st), read(os.path.join(pkg, st.get("base_css", "base.css")))], [], [], [], [], []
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
