#!/usr/bin/env python3
"""expected_result.py <package> – sitemanager-import skill, spec sm-package/2.
Derives from the package what must be in the SiteManager project after a successful import (markdown
checklist), so an import test can be ticked off without reading the package itself.
Save it as the test plan, e.g. python3 expected_result.py <package> > tests/<client-slug>-import.md"""
import json, os, re, sys
from bs4 import BeautifulSoup

def rich(ds, pre=""):
    """Rich text fields with their editor (spec change 48)."""
    for d in ds:
        if d["type"] == "richtext": yield f"{pre}{d['name']} ({d.get('editor', 'project editor')})"
        if d["type"] == "repeater":
            for x in d.get("fields") or []: yield from rich([x], pre + d["name"] + ".")
            for b in d.get("blocks") or []: yield from rich(b["fields"], pre + d["name"] + ".")

def main(pkg):
    J = lambda *p: json.load(open(os.path.join(pkg, *p), encoding="utf-8"))
    sm, st, media = J("sm-package.json"), J("stylesheet.json"), J("media.json")
    prim = next((l["code"] for l in sm["languages"] if l.get("primary")), None)
    def tx(v): return v.get(prim) or next(iter(v.values()), "") if isinstance(v, dict) else (v or "")
    o = []; w = o.append
    w(f"## Expected result after the import – {sm['client']['name']} (`{sm['spec']}`, level {sm['level']})\n")
    w("### Languages")
    w("- [ ] " + ", ".join(f"{l['name']} (`{l['code']}`, {l['locale']}, folder `/{l['folder']}/`{', primary' if l.get('primary') else ''})" for l in sm["languages"]))
    w("\n### Pages and menu")
    for p in sm["pages"]:
        kind = "built (components)" if p["status"] == "built" else ("collection page (not imported yet)" if p.get("type") == "collection" else "empty page (placeholder)")
        w(f"- [ ] page **{tx(p['title'])}** `{'/' if p['slug'] == 'home' else '/' + p['slug']}` – {kind}" + (f", redirect from {p['old_url']}" if p.get("old_url") else "") + (", in the menu" if p.get("menu") else ", not in the menu"))
    def item(m):
        s = tx(m["label"])
        if m.get("url"): s += f" (external: {m['url']})" if m.get("external") else f" (url: {m['url']})"
        if m.get("anchor"): s += f" (anchor #{m['anchor']}, same window)"
        if m.get("children"): s += " [submenu: " + ", ".join(item(c) for c in m["children"]) + "]"
        return s
    w("- [ ] menu in this order: " + " · ".join(item(m) for m in sm["menu"]))
    w("\n### SEO per page (`pages[].meta`)\n\n| Page | Title | Description | OG image | Structured data |\n|---|---|---|---|---|")
    for p in sm["pages"]:
        m = p.get("meta", {}); sd = m.get("structured_data")
        sdt = ", ".join(x.get("@type", "?") for x in (sd if isinstance(sd, list) else [sd])) if sd else "–"
        title = tx(m.get('title', '–')).replace('|', '\\|')
        w(f"| {p['slug']} | {title} | {len(tx(m.get('description', '')))} characters | `{m.get('og_image', '–')}` | {sdt} |")
    w("\n### Stylesheet")
    hexc = [k for k in st["colors"] if re.fullmatch(r"#[0-9a-fA-F]{6}", str(k.get("value", "")))]
    pal = [f"{k['palette']} = {k['token']} {k['value']}" for k in hexc if k.get("palette")]
    edt = {t for v in (st.get("editor_defaults") or {}).values() if isinstance(v, dict) for t in v.values()}
    fam_v = {str(k["value"]).lower() for k in hexc if k.get("palette")}; sw = []
    for k in hexc:
        v = str(k["value"]).lower()
        if k.get("palette") or v in ("#ffffff", "#000000") or v in fam_v: continue
        if not pal and not (k.get("editor") or k.get("surface") or k["token"] in edt): continue
        fam_v.add(v); sw.append(f"--color-swatch-{k['token'].lstrip('-')} {k['value']}")
    if pal: w("- [ ] colour scales of the Color Palette (palette roles, shade 500 = the colour): " + ", ".join(pal))
    if sw: w(f"- [ ] {len(sw)} swatches of the Color Palette (exact, no shades): " + ", ".join(sw))
    if not pal: w("- [ ] no palette roles: the platform AI sets the colour scales")
    sf = [f"{k['surface']} band = {k['token']}" for k in st["colors"] if k.get("surface")]
    if sf: w("- [ ] surfaces (darkest/lightest shades of primary and secondary set exactly): " + ", ".join(sf))
    ed = [f"{k['token']} ({'/'.join(k['editor'] if isinstance(k['editor'], list) else [k['editor']])})" for k in st["colors"] if k.get("editor")]
    if ed: w("- [ ] text-editor colours: " + ", ".join(ed))
    if st.get("editor_defaults"): w("- [ ] text-editor defaults: " + "; ".join(f"{env}: text {v.get('text')}, background {v.get('background')}" for env, v in st["editor_defaults"].items()))
    uses = [f"{f['use']} = {f['family']}" for f in st["fonts"] if f.get("use")]
    if uses: w("- [ ] font roles: " + ", ".join(uses))
    w("- [ ] fonts: " + ", ".join(f"{f['family']} {f.get('weights', '')}" for f in st["fonts"]) + (f" ({st['fonts_source'].get('type', 'source')})" if isinstance(st.get("fonts_source"), dict) else ""))
    ct = st.get("container")
    if isinstance(ct, dict) and ct.get("width") and ct.get("gutter"):
        w(f"- [ ] container (spec change 54): `--container-width` = {ct['width']} + 2 × {ct['gutter']}, `--container-gutter` = {ct['gutter']}"
          + "".join(f", {k.split('_')[1]} {ct[k]}" for k in ("gutter_tablet", "gutter_mobile") if ct.get(k)) + "; sections as wide as in the preview")
    w(f"- [ ] `{st.get('base_css')}` and `{st.get('base_js')}` sitewide (reveal works: sections with `.reveal` appear)")
    w("\n### Media (import step D)")
    site = sm.get("site") or {}
    def mid(v): return v[6:] if isinstance(v, str) and v.startswith("media:") else None
    logo = mid(site.get("logo")) or next((m["id"] for m in media if any(str(u).startswith("site:logo") for u in m.get("used_in", []))), None)
    fav = mid(site.get("favicon")) or next((m["id"] for m in media if any(str(u).startswith("sitewide/favicon") for u in m.get("used_in", []))), None)
    byid = {m["id"]: m for m in media}
    src = "`sm-package.json → site`" if site else "fallback `used_in` (no `site` in sm-package.json)"
    w(f"- [ ] {len(media)} media items in {len(sm['albums'])} albums, 0 refused (no \"Needs attention\"); a second import adds 0")
    for a in sm["albums"]:
        items = [m for m in media if m["album"] == a["slug"]]
        w(f"- [ ] album **{a['name']}** (`{a['slug']}`): {len(items)} items")
    w("\n| Media id | Type | From | Size | SEO name | Used in |\n|---|---|---|---|---|---|")
    for m in media:
        frm = f"package `{m['file']}`" if m.get("file") else "url"
        if m.get("source_url"): frm += " (downloaded from the old site)" if m.get("type") == "file" else " (made smaller from the original url)"
        size = f"{m.get('width')}×{m.get('height')}" if m.get("width") and m.get("height") else "?"
        w(f"| `{m['id']}` | {m['type']} | {frm} | {size} | {m.get('seo_name', '–')} | {'; '.join(map(str, m.get('used_in') or [])) or '– (album only)'} |")
    w("")
    if logo: w(f"- [ ] site logo = `{logo}` ({src}) → Website Settings logo and `[:swlogo:]` in the header" + (f"; {byid[logo].get('width')}×{byid[logo].get('height')} px, {byid[logo].get('format')}" if logo in byid else ""))
    else: w("- [ ] site logo: ? (no site.logo and no used_in site:logo)")
    if site.get("theme"): w(f"- [ ] site.theme = `{site['theme']}`: boilerplate v1 → colour mode of the site (Design > Appearance); boilerplate v0.5 → only a message in the import (components keep their own data-theme)")
    if fav: w(f"- [ ] favicon = `{fav}` ({src})" + (f", variants {', '.join(byid[fav].get('variants', {}))}" if fav in byid and byid[fav].get("variants") else ""))
    other = [m["id"] for m in media if m["album"] == "logos" and m["id"] not in (logo, fav)]
    if other: w(f"- [ ] other logo items are ordinary images in the album (not the site logo): {', '.join(f'`{x}`' for x in other)}")
    if media:
        w(f"- [ ] alt/SEO name per image taken over (sample: `{media[0]['id']}` → alt \"{tx(media[0].get('alt'))}\", name `{media[0].get('seo_name')}`)")
    sd = [r for p in sm["pages"] for r in __import__("re").findall(r'"media:([^"]+)"', json.dumps((p.get("meta") or {}).get("structured_data") or {}))]
    if sd: w(f"- [ ] structured data: `media:` becomes `https://<website domain>/swfiles/files/<file>` (domain default `{sm['client'].get('domain')}`): {', '.join(sorted(set(sd)))}")
    gen = [m["id"] for m in media if m.get("origin") == "generated"]
    if gen: w(f"- [ ] generated images recognisable (description/name): {', '.join(gen)}")
    for v in [m for m in media if m["type"] == "video"]: w(f"- [ ] video `{v['id']}` with poster `{v.get('poster')}`")
    lay = sm.get("layout") or {}
    w("\n### Layout (header/footer as page components in the layout)")
    for area in ("header", "footer"):
        for cid in lay.get(area, []):
            cj = os.path.join(pkg, "components", cid, "component.json")
            c = json.load(open(cj, encoding="utf-8")) if os.path.exists(cj) else {"name": cid, "fields": []}
            w(f"- [ ] {area} area: **{c.get('name')}** (`{cid}`) as a page component in the layout on every page (not a linked component on the pages), {len(c.get('fields', []))} fields with the defaults" + ("; lies over the hero (over_hero)" if c.get("over_hero") else "") + ("; embed: " + ", ".join(c["integrations"]) if c.get("integrations") else "") + ("; rich text: " + ", ".join(dict.fromkeys(rich(c.get("fields", [])))) if list(rich(c.get("fields", []))) else ""))
    w("- [ ] the layout keeps the template's own layout components that are not in the package (cookie banner, modals)")
    w("\n### AI instructions (db_pagecomp.ai_descr, for Maya and the wireframe builder)")
    for cj in sorted(__import__("glob").glob(os.path.join(pkg, "components", "*", "component.json"))):
        c = json.load(open(cj, encoding="utf-8")); v = c.get("ai_instructions")
        if c.get("type") in ("header", "footer"): st = "`do_not_use` (header/footer: always, set by the import)"
        elif v == "do_not_use": st = "`do_not_use` (from the package: never placed by the AI)"
        elif isinstance(v, str) and v.strip():
            first = next((l.strip() for l in v.splitlines()[1:] if l.strip()), "") if v.lstrip().lower().startswith("purpose:") and not v.split("\n")[0].split(":", 1)[1].strip() else v.split("\n")[0].split(":", 1)[-1].strip()
            st = f"from the package, without AI ({len(v.split())} words; Purpose: \"{first[:90]}{'…' if len(first) > 90 else ''}\")"
        else: st = "missing in the package → Cody writes them (AI) in the step Checks and report"
        w(f"- [ ] **{c.get('name')}** (`{c['id']}`): {st}")
    w("\n### Components per page")
    for p in sm["pages"]:
        if p["status"] != "built": continue
        pag = J(p["file"]); m = dict(p.get("meta") or {}); m.update(pag.get("meta") or {})
        w(f"**{tx(p['title'])}** – title \"{tx(m.get('title'))}\", og:image = `{m.get('og_image')}`\n")
        w("| # | Component | Type | Blocks | Fields (repeaters: rows) | Effect | Note |\n|---|---|---|---|---|---|---|")
        for i, pl in enumerate(pag["components"], 1):
            cdir = os.path.join(pkg, pl["component"]); c = json.load(open(os.path.join(cdir, "component.json"), encoding="utf-8"))
            soup = BeautifulSoup(open(os.path.join(cdir, "component.html"), encoding="utf-8").read(), "html.parser")
            root = soup.find(True); blocks = [k.get("data-sm-block") for k in root.find_all(attrs={"data-sm-block": True})]
            vals = pl.get("fields") or {d["name"]: d.get("default") for d in c["fields"]}
            def rows(d):
                v = vals.get(d["name"]) or []
                if "blocks" in d: return f"{d['name']}[{len(v)}: {', '.join(r.get('_block', '?') for r in v)}]"
                return f"{d['name']}[{len(v)}]"
            fd = [rows(d) if d["type"] == "repeater" else d["name"] for d in c["fields"]]
            e = c.get("effect"); note = []
            if c.get("over_hero"): note.append("lies over the hero (over_hero)")
            if c.get("integrations"): note.append("embed: " + ", ".join(c["integrations"]))
            if c.get("libraries"): note.append("libraries: " + ", ".join(c["libraries"]))
            if root.get("data-sm-anchor"): note.append(f"anchor #{root['data-sm-anchor']}")
            if root.has_attr("data-sm-hero"): note.append("hero (data-sm-hero)")
            if root.get("data-sm-layer"): note.append(f"layer {root['data-sm-layer']}")
            th = ([f"root {root['data-theme']}"] if root.has_attr("data-theme") else []) + [f"{'.'.join(e.get('class', [])) or e.name} {e['data-theme']}" for e in root.find_all(attrs={"data-theme": True})]
            if th: note.append("data-theme: " + ", ".join(th))
            lab = sum(1 for d in c["fields"] if d.get("label"))
            if lab: note.append(f"{lab}/{len(c['fields'])} fields with a label")
            lists = [d["name"] for d in c["fields"] if d["type"] == "repeater" and "blocks" in d]
            if lists: note.append("content as a list of blocks (one repeater block per type, rows in this order; the client can add, move and remove them): " + ", ".join(lists))
            rt = list(dict.fromkeys(rich(c["fields"])))
            if rt: note.append("rich text with its text editor, links work (spec change 48): " + ", ".join(rt))
            if root.find(attrs={"data-sm-logo": True}): note.append("logo = [:swlogo:]")
            if root.find(attrs={"data-sm-menu": True}): note.append("menu = [:swmenu:]")
            if root.find(attrs={"data-sm-languages": True}): note.append("languages = [:swlangmenu:]")
            w(f"| {i} | {c['name']} (`{c['id']}`) | {c['type']} | {', '.join(blocks)} | {len(c['fields'])}: {', '.join(fd)} | " + (f"{e['name']} (fallback: {e.get('fallback') or e.get('poster')})" if e else "–") + f" | {'; '.join(note) or '–'} |")
        w("")
    forms = []
    for p in sm["pages"]:
        if p["status"] != "built": continue
        for pl in J(p["file"])["components"]:
            c = json.load(open(os.path.join(pkg, pl["component"], "component.json"), encoding="utf-8"))
            for d in c.get("fields", []):
                if d.get("type") == "form": forms.append((p, c, d, (pl.get("fields") or {}).get(d["name"]) or {}))
    if forms:
        w("### Forms (spec change 43: the form of the platform, built without AI)")
        for p, c, d, ov in forms:
            g = lambda k: ov.get(k, d.get(k))
            fl = ov.get("fields") or d.get("fields") or []
            fs = ", ".join(f"{tx(x.get('label'))} ({x.get('type')}{', required' if x.get('required') else ''}{', ' + str(x['width']) + '%' if x.get('width') else ''}" + (f": {' / '.join(tx(o) for o in x.get('options', []))}" if x.get("options") else "") + ")" for x in fl)
            w(f"- [ ] page **{tx(p['title'])}**, component **{c.get('name')}** (`{c['id']}`), form `{d['name']}`: Form fields has {len(fl)} rows in this order: {fs}")
            rec = g("recipient")
            w(f"- [ ] Form actions: Mail to **{rec}** (from the package)" if rec else "- [ ] Form actions: Mail to the address of the brand information, otherwise the user who imported (not in the package: Checks and report shows it under Forms)")
            extra = ['subject "' + tx(g('subject')) + '"' if g("subject") else "", 'button "' + tx(g('submit')) + '"' if g("submit") else "", f"thank-you page {g('redirect')}" if g("redirect") else "", "copy to the visitor" if g("copy_to_visitor") else ""]
            if any(extra): w("- [ ] " + ", ".join(x for x in extra if x))
            w("- [ ] the published page sends the form (sendmail.php answers `done`), the message after sending appears" + ((': "' + tx(g('success')) + '"') if g("success") else ""))
        w("")
    w("### Integrations")
    for i in sm["integrations"]:
        w(f"- [ ] **{i['name']}** ({i.get('purpose', '')}): " + (f"embed in `{i.get('field', i.get('placement'))}`, code unchanged" if i["type"] == "embed" else f"link {i.get('url')}" + (f" in {', '.join(i.get('used_in', []))}" if i.get("used_in") else "")))
    if not sm["integrations"]: w("- none")
    return "\n".join(o)

if __name__ == "__main__":
    print(main(sys.argv[1] if len(sys.argv) > 1 else "."))
