#!/usr/bin/env python3
"""check_migration.py <html> [--md] – sitemanager-import skill, spec sm-package/2.
Checks the 18 SiteManager migration rules (references/migration-rules.md) on a preview page
(preview/index.html built by build_preview.py) or on any finished HTML page.
A CSS background with a design file of the package (media.json type "design", spec change 66) is design, not a content photo (rule 8).
Effects follow the effect contract (rules 15/16: decoration that may disappear; effect recipes may use
their own IntersectionObserver to pause off-screen).
Status per rule: OK / WARNING / FAIL / MANUAL / N/A.  --md = markdown table (for report.md).
Exit code 1 if any rule FAILs."""
import sys, re, os, json
from bs4 import BeautifulSoup

IMG_EXT = r"\.(jpe?g|png|webp|svg|gif)(\?|$)"

def main(path, md=False):
    src = open(path, encoding="utf-8").read(); s = BeautifulSoup(src, "html.parser")
    css = "\n".join(t.get_text() for t in s.find_all("style"))
    js = "\n".join(t.get_text() for t in s.find_all("script") if not t.get("src") and t.get("type") != "application/ld+json")
    R = []
    def r(n, st, txt): R.append((n, st, txt))
    def nm(e): return "[data-sm-comp=" + e["data-sm-comp"] + "]" if e.get("data-sm-comp") else "#" + str(e.get("id"))
    body = s.body
    kids = [k for k in body.find_all(True, recursive=False) if k.name not in ("script", "noscript", "template")]
    mains = s.find_all("main")
    secs = mains[0].find_all("section", recursive=False) if mains else []
    hero = secs[0] if secs else None
    # 1 header
    hs = s.find_all("header", recursive=True); hs = [h for h in hs if not h.find_parent(["main", "article", "section", "footer"])]
    first = kids[0] if kids else None
    skip = first is not None and first.name == "a" and (first.get("href") or "").startswith("#")
    head_ok = len(hs) == 1 and first is not None and (first.name == "header" or (skip and len(kids) > 1 and kids[1].name == "header"))
    has_skip = skip or bool(hs and hs[0].select_one('a[href^="#"]'))
    r(1, "OK" if head_ok else "FAIL", f"{len(hs)} page header(s); first element in body: <{first.name if first else '-'}>; skip link {'present' if has_skip else 'missing'}")
    # 2 main + sections
    # sections are identified by data-sm-comp (no id on the root; anchors via data-sm-anchor)
    bad = [c.name + ("#" + c.get("id") if c.get("id") else "") for c in mains[0].find_all(True, recursive=False) if c.name != "section" or not (c.get("data-sm-comp") or c.get("id"))] if mains else ["no <main>"]
    r(2, "OK" if len(mains) == 1 and not bad else "FAIL", f"{len(mains)} main, {len(secs)} sections (data-sm-comp) directly in main" + (f"; other children: {bad}" if bad else ""))
    # 3 footer
    fs = [f for f in s.find_all("footer") if not f.find_parent(["main", "article", "section", "blockquote", "figure"])]
    r(3, "OK" if len(fs) == 1 else "FAIL", f"{len(fs)} page footer(s)")
    # 4 headings
    h1 = s.find_all("h1"); probl = []
    for sec in secs:
        heads = sec.find_all(re.compile("^h[1-6]$")); h2 = sec.find_all("h2")
        if sec is hero:
            if not heads or heads[0].name != "h1": probl.append(f"{nm(sec)} (hero) does not start with h1")
        elif not heads or heads[0].name != "h2" or len(h2) != 1:
            probl.append(f"{nm(sec)}: first heading {heads[0].name if heads else '-'}, {len(h2)}× h2")
        for h in sec.find_all(["h5", "h6"]): probl.append(f"{nm(sec)}: <{h.name}>")
    in_hero = bool(h1) and hero is not None and h1[0].find_parent("section") is hero
    r(4, "OK" if len(h1) == 1 and in_hero and not probl else "FAIL", f"{len(h1)} h1 ({'in the hero' if in_hero else 'not in the first section'}); every other section starts with one h2" + (f"; {probl}" if probl else ""))
    # 5 same design = same HTML (needs eyes)
    comps = {e.get("data-sm-comp") for e in s.find_all(attrs={"data-sm-comp": True})}
    r(5, "MANUAL", f"{len(secs)} sections, {len(comps)} components (data-sm-comp): check that sections with the same design use the same component/HTML and that a different look has its own structure or modifier class")
    # 6 repeated items
    odd = []
    for rep in s.find_all(attrs={"data-sm-repeater": True}):
        its = rep.find_all(attrs={"data-sm-item": True}, recursive=False)
        groups = {}   # with block types (spec change 45) the items of one type are compared
        for i in its:   # a class that an option switches (data-sm-options without data-sm-option-attr) is a value, not markup
            opts = set(i.get("data-sm-options", "").split("|")) if i.has_attr("data-sm-options") and not i.has_attr("data-sm-option-attr") else set()
            groups.setdefault((i.get("data-sm-item") or "").strip(), set()).add((i.name, " ".join(sorted(c for c in i.get("class", []) if c not in opts))))
        if any(len(g) > 1 for g in groups.values()): odd.append(rep["data-sm-repeater"])
    r(6, "OK" if not odd else "FAIL", f"{len(s.find_all(attrs={'data-sm-repeater': True}))} repeaters with identical siblings; <table> {len(s.find_all('table'))}, <address> {len(s.find_all('address'))}, <blockquote> {len(s.find_all('blockquote'))}, <ul>/<ol> {len(s.find_all(['ul','ol']))}" + (f"; unequal items in: {odd}" if odd else ""))
    # 7 all text in the HTML
    inj = re.findall(r"innerHTML|insertAdjacentHTML|document\.write", js); tc = len(re.findall(r"textContent\s*[:=]", js))
    cv_txt = [c for c in s.find_all("canvas") if c.get_text(strip=True)]
    r(7, "FAIL" if inj or cv_txt else ("WARNING" if tc else "OK"), "all text in the HTML" + (f"; {len(inj)}× innerHTML/insertAdjacentHTML/document.write in JS" if inj else "; no innerHTML") + (f"; {tc}× textContent in JS (allowed only for decoration: aria-hidden or the same text that is already in the HTML – check)" if tc else "") + ("; text inside <canvas>" if cv_txt else ""))
    # 8 images
    p8, w8 = [], []
    imgs = s.find_all("img")
    for i in imgs:
        sname = i.get("src", ""); dec = i.find_parent(attrs={"aria-hidden": "true"}) is not None or i.get("alt") == "" and i.get("role") == "presentation"
        short = sname[-40:]
        js_filled = not sname and i.find_parent(lambda t: t.has_attr("hidden") or t.name == "dialog" or t.has_attr("popover")) is not None
        if js_filled: continue   # spec change 64 c: the hidden <img> of a lightbox has no src; its JS sets it on opening
        if not re.search(IMG_EXT, sname, re.I): p8.append(f"src not jpg/png/webp/svg: {short}")
        if i.get("alt") is None: p8.append(f"alt missing: {short}")
        if not (i.get("width") and i.get("height")): p8.append(f"width/height missing: {short}")
        above = (hero is not None and i.find_parent("section") is hero) or i.find_parent("header") is not None
        if not above and i.get("loading") != "lazy": p8.append(f"loading=lazy missing: {short}")
        if i.get("data-src") or i.get("data-srcset"): p8.append(f"data-src (lazy-load script): {short}")
        w = int(re.sub(r"\D", "", i.get("width") or "0") or 0)
        if not sname.lower().endswith(".svg") and not dec and not i.find_parent(attrs={"data-sm-logo": True}) and "logo" not in (i.get("alt", "").lower()) and w and w < 1200 and i.find_parent("main"):
            w8.append(f"{os.path.basename(sname.split('?')[0])} ({w} px)")
    bgimg = re.findall(r"url\(\s*['\"]?((?!#|data:)[^)'\"]*\.(?:jpe?g|png|webp|avif|gif))", css, re.I)
    mp = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(path))), "media.json")   # a preview inside a package: design files are design, not content (spec change 66)
    if os.path.exists(mp):
        try: dfiles = {m["file"] for m in json.load(open(mp, encoding="utf-8")) if isinstance(m, dict) and m.get("type") == "design" and m.get("file")}
        except Exception: dfiles = set()
        bgimg = [u for u in bgimg if not any(u.endswith(f) for f in dfiles)]
    if bgimg: p8.append(f"content photos as CSS background: {len(bgimg)}")
    r(8, "FAIL" if p8 else ("WARNING" if w8 else "OK"), f"{len(imgs)} <img> checked: alt, width/height, lazy below the fold, no CSS background photos" + (f"; problems: {p8}" if p8 else "") + (f"; narrower than 1200 px (ask the client for a better photo if it is shown large): {', '.join(sorted(set(w8)))}" if w8 else ""))
    # 9 gallery with lightbox
    gal = [a for a in s.find_all("a", href=True) if re.search(IMG_EXT, a["href"], re.I) and a.find("img")]
    p9 = []
    for a in gal:
        big = os.path.splitext(os.path.basename(a["href"].split("?")[0]))[0]; small = os.path.basename(a.find("img").get("src", "").split("?")[0])
        if not small.startswith(big.split("-")[0]): p9.append(f"{small} ↔ {big}")
    r(9, "N/A" if not gal else ("OK" if not p9 else "WARNING"), "no gallery with a lightbox" if not gal else f"{len(gal)} lightbox links <a href=big><img src=small>" + (f"; file names do not match: {p9}" if p9 else ""))
    # 10 logo
    lg = s.select("header [data-sm-logo] img") or s.select("header img")
    r(10, "OK" if lg and re.search(r"\.(svg|png|webp)(\?|$)", lg[0].get("src", ""), re.I) else "FAIL", f"logo in the header: {os.path.basename(lg[0].get('src','').split('?')[0]) if lg else 'not found'} (svg or png); icons may be inline <svg>")
    # 11 tokens
    roots = re.findall(r":root\s*\{([^}]*)\}", css)
    rest = re.sub(r":root\s*\{[^}]*\}", "", css)
    rest = re.sub(r"url\(#[^)]*\)", "", rest)
    hexes = re.findall(r"#[0-9a-fA-F]{3,8}\b(?![-\w])", re.sub(r"[#.][a-zA-Z_][\w-]*\s*[{,:>+~\[]", "", rest))
    rgba = len(re.findall(r"rgba?\(", rest)); nvars = sum(len(re.findall(r"--[\w-]+\s*:", x)) for x in roots)
    r(11, "OK" if roots and not hexes else "WARNING" if roots else "FAIL", f"{nvars} variables in :root; hex colours outside :root: {len(hexes)}" + (f" {sorted(set(hexes))[:8]}" if hexes else "") + f"; {rgba} rgba()/rgb() values outside :root (fine for transparent decoration, otherwise use a token)")
    # 12 fonts
    gf = s.find("link", href=re.compile(r"^https://fonts\.(googleapis|bunny)\.")); ff = re.search(r"@font-face[^}]*woff2", css, re.S)
    bodyfont = re.search(r"(^|[}\s,])body\s*\{[^}]*font(-family)?\s*:", css)
    r(12, "OK" if (gf or ff) and bodyfont else "FAIL", f"fonts via {'Google Fonts (https)' if gf else '@font-face woff2' if ff else 'nothing found'}; body text style on body: {'yes' if bodyfont else 'no'}")
    # 13 buttons: platform buttons .c-btn (spec change 39); the look (variants, :hover, :focus-visible) comes from the platform's global stylesheet
    pb = s.select(".c-btn"); btns = s.select("a.button, a.btn, button") if not pb else pb
    if pb:
        types = sorted({b.get("data-button-type") or "?" for b in pb})
        r(13, "OK" if "?" not in types else "FAIL", f"{len(pb)} platform buttons (.c-btn), data-button-type: {', '.join(types)}; look, hover and focus come from the platform's global stylesheet (stylesheet.json → buttons[])")
    else:
        variants = sorted({c for b in btns for c in b.get("class", []) if c.startswith(("button--", "btn--"))})
        hov = re.search(r"\.(button|btn)[^{]*:hover", css) or re.search(r"button[^{]*:hover", css); foc = ":focus-visible" in css
        r(13, "OK" if (not btns) or (hov and foc) else "FAIL", f"{len(btns)} buttons (a.button / button), variants: {', '.join(variants) or 'base only'}; :hover {'yes' if hov else 'no'}, :focus-visible {'yes' if foc else 'no'}")
    # 14 forms
    forms = s.find_all("form"); p14 = []
    ifr = [i.get("src", "") for i in s.find_all("iframe") if re.search(r"forms?\b|typeform|jotform|hubspot|mailchimp|tally\.so", i.get("src", ""), re.I)]
    for f in forms:
        ctrls = [c for c in f.find_all(["input", "select", "textarea"]) if c.get("type") not in ("hidden", "submit", "button", "reset")]
        for c in ctrls:
            cid = c.get("id"); lab = cid and s.find("label", attrs={"for": cid})
            if not lab and not c.find_parent("label"): p14.append(f"field {c.get('name') or c.name} without <label for>")
            if c.name == "input" and c.get("type", "text") not in ("text", "email", "tel", "number", "date", "url", "checkbox", "radio"): p14.append(f"input type {c.get('type')}")
        subs = f.select('button[type=submit], input[type=submit], button:not([type])')
        if len(subs) != 1: p14.append(f"{len(subs)} submit buttons")
        if not f.has_attr("data-sm-form"): p14.append("<form> without data-sm-form")
        if f.has_attr("action"): p14.append("action attribute (the platform form sends itself)")
        if len([c for c in ctrls if c.get("type") == "email"]) != 1: p14.append("not exactly one e-mail field")
    if ifr: p14.append(f"form of an external service in an iframe: {ifr}")
    r(14, "N/A" if not forms and not ifr else ("OK" if not p14 else "FAIL"), "no form on this page" if not forms and not ifr else f"{len(forms)} form(s)" + (f"; {p14}" if p14 else ": data-sm-form, labels, field types, one e-mail field and one submit button OK") + " (the import replaces the field markup with the platform form, spec change 43)")
    # 15 animations
    io = len(re.findall(r"new IntersectionObserver", js)); rm = "prefers-reduced-motion" in css or "prefers-reduced-motion" in js
    reveal = re.search(r"querySelectorAll\(\s*['\"][^'\"]*\.reveal", js) is not None or ".reveal" not in css
    timer = re.search(r"setTimeout\([^)]*(is-visible|reveal)", js)
    r(15, "OK" if rm and reveal and not timer else "FAIL", f"reveal via one IntersectionObserver in base.js: {'yes' if reveal else 'no'}; prefers-reduced-motion: {'yes' if rm else 'no'}; {io} IntersectionObserver(s) in total (reveal + effects/components that pause off-screen, allowed by the effect contract)" + ("; a timer switches animations on/off: only allowed as a safety net when the script did not load" if timer else ""))
    # 16 heavy effects only as decoration
    bad16 = []
    for c in s.find_all("canvas"):
        sec = c.find_parent(attrs={"data-sm-effect": True})
        if not sec: bad16.append("canvas outside an effect section (data-sm-effect)")
        elif not (c.get("aria-hidden") == "true" or c.find_parent(attrs={"aria-hidden": "true"})): bad16.append(f"canvas without aria-hidden in {nm(sec)}")
    effs = [e["data-sm-effect"] for e in s.find_all(attrs={"data-sm-effect": True})]
    r(16, "OK" if not bad16 else "FAIL", f"{len(s.find_all('canvas'))} canvas; effect sections: {', '.join(effs) or 'none'} (decoration with fallback, never text in canvas)" + (f"; {bad16}" if bad16 else ""))
    # 17 navigation
    nav = s.select("header nav a"); ids = {e.get("id") for e in s.find_all(id=True)} | {e.get("data-sm-anchor") for e in s.find_all(attrs={"data-sm-anchor": True})}
    anch = [a.get("href") for a in nav if (a.get("href") or "").startswith("#") and a.get("href") != "#"]  # "#" = menu label without a page
    dead = [h for h in anch if h[1:] not in ids]
    r(17, "OK" if nav and not dead else "FAIL", f"{len(nav)} menu links: {len(nav) - len(anch)} page URLs, {len(anch)} anchors (one-pager: menu[].anchor)" + (f"; anchors without a matching id on the page: {dead}" if dead else "") + ("" if nav else "; no <nav> links in the header"))
    # 18 meta
    og = s.find("meta", property="og:image"); fav = s.find("link", rel=lambda v: v and "icon" in v)
    p18 = []
    if not s.html.get("lang"): p18.append("html lang")
    if not s.title or not (s.title.string or "").strip(): p18.append("title")
    if not s.find("meta", attrs={"name": "description"}): p18.append("meta description")
    if not og or not og.get("content", "").startswith("http"): p18.append("og:image as an absolute URL (a file from the package only gets a URL after the import)")
    if not fav or not re.search(r"\.(png|ico)$", fav.get("href", "")): p18.append("favicon png/ico")
    r(18, "OK" if not p18 else ("WARNING" if p18 == [p18[0]] and p18[0].startswith("og:image") and og else "FAIL"), f"lang={s.html.get('lang')}, title, description, og:image, favicon" + (f"; missing: {p18}" if p18 else ""))
    cnt = {k: sum(1 for x in R if x[1] == k) for k in ("OK", "WARNING", "FAIL", "MANUAL", "N/A")}
    if md:
        print("| # | Status | Finding |\n|---|---|---|")
        for n, st, t in R: print(f"| {n} | {st} | {t.replace('|', '/')} |")
    else:
        for n, st, t in R: print(f"{n:2d} {st:8s} {t}")
    print(f"\n{cnt['OK']} OK · {cnt['WARNING']} warning · {cnt['FAIL']} fail · {cnt['MANUAL']} manual · {cnt['N/A']} n/a")
    return 1 if cnt["FAIL"] else 0

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    sys.exit(main(sys.argv[1], "--md" in sys.argv))
