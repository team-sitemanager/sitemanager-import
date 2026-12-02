#!/usr/bin/env python3
"""extract_fields.py <package> – sitemanager-import skill, spec sm-package/2.
Reads the fields from components/<id>/component.html (data-sm-field, data-sm-repeater/data-sm-item),
writes them into component.json ("fields" with type and default) and fills "fields" of every
placement in pages/*.json with the same values (header/footer are layout components: content = default). Images become media: references
(src looked up in media.json by url or file). One source of truth: the HTML.
Run it again after every change to a component.html (it overwrites "fields" and placement values).
Types: embed (data-sm-integration), option (data-sm-options), color (data-sm-color), album (data-sm-album),
video/audio, icon (svg), image (img), link (a: href), repeater, richtext (div with blocks),
text (the rest; inline <em>/<br>/<strong>/<small>/<span>/<a>; a div without block children is text too).
Internal link values (paths such as /, /diensten/banden, /contact#form) become page:<slug>[#anchor];
the href in component.html stays a path so the preview works.
Buttons (spec change 39) are two fields: <name>_link on the <a class="c-btn"> (link) and <name>_text on its <span class="c-btn__label"> (text);
a button without them, or with other names, is reported. Kept from an earlier run: label, help, row_label
(per field and repeater sub-field) and the component's block_labels."""
import json, os, sys, re, unicodedata
from bs4 import BeautifulSoup, Tag

INLINE_OK = {"em", "br", "strong", "small", "span", "a"}
INTEG = {}
KEEP = ("label", "help", "row_label")
PAGES = {}   # internal path -> page slug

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

def to_page(v, warn, where):
    if not isinstance(v, str) or not v.startswith("/") or v.startswith("//"): return v
    path, _, frag = v.partition("#"); path = path.rstrip("/") or "/"
    if path in PAGES: return f"page:{PAGES[path]}" + (f"#{frag}" if frag else "")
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

def inner(el): return "".join(str(c) for c in el.contents).strip()

def field_of(el, idx, err, cid):
    if el.has_attr("data-sm-integration"):
        n = el["data-sm-integration"]
        if n not in INTEG: err.append(f"{cid}: integration {n} is not in sm-package.json → integrations"); return "embed", ""
        return "embed", INTEG[n]
    if el.has_attr("data-sm-options"):
        opts = el["data-sm-options"].split("|"); cls = el.get("class", [])
        return "option", next((o for o in opts if o in cls), opts[0])
    if el.has_attr("data-sm-color"): return "color", el["data-sm-color"]
    if el.has_attr("data-sm-album"): return "album", el["data-sm-album"]
    if el.name in ("video", "audio"):
        ref = src_to_media(el.get("src", "") or (el.find("source") or {}).get("src", ""), idx)
        if not ref: err.append(f"{cid}: {el.name} without a media item in media.json")
        return el.name, ref
    if el.name == "svg": return "icon", str(el)
    if el.name == "img":
        ref = src_to_media(el.get("src", ""), idx)
        if not ref: err.append(f"{cid}: image without a media item in media.json: {el.get('src')}")
        return "image", ref
    if el.name == "a": return "link", el.get("href", "")
    blocks = [c for c in el.children if isinstance(c, Tag) and c.name in ("p", "ul", "ol", "h3", "h4", "blockquote")]
    if blocks or el.get("data-sm-type") == "richtext": return "richtext", inner(el)
    for t in el.find_all(True):
        if t.name not in INLINE_OK: err.append(f"{cid}: field '{el.get('data-sm-field')}' contains <{t.name}> (text allows inline tags only; use a div for rich text)")
    return "text", inner(el)

def fields_in(scope, idx, err, cid, include_self=False):
    out = {}
    cand = ([scope] if include_self and scope.has_attr("data-sm-field") else []) + scope.find_all(attrs={"data-sm-field": True})
    for el in cand:
        if el is not scope:
            p = el.parent; skip = False
            while p is not None and p is not scope:
                if p.has_attr("data-sm-repeater") or p.has_attr("data-sm-item"): skip = True; break
                p = p.parent
            if skip: continue
        n = el["data-sm-field"]; t, v = field_of(el, idx, err, cid)
        if n in out:
            if out[n] != (t, v): err.append(f"{cid}: field '{n}' occurs more than once with a different value")
            continue
        out[n] = (t, v)
    return out

def component_fields(html, idx, err, cid):
    root = BeautifulSoup(html, "html.parser").find(True)
    defs, vals = [], {}
    for n, (t, v) in fields_in(root, idx, err, cid).items():
        defs.append({"name": n, "type": t}); vals[n] = v
    for rep in root.find_all(attrs={"data-sm-repeater": True}):
        n = rep["data-sm-repeater"]; items = rep.find_all(attrs={"data-sm-item": True}, recursive=False) or rep.find_all(attrs={"data-sm-item": True})
        sub, rows = {}, []
        for it in items:
            vs = fields_in(it, idx, err, cid, include_self=True)
            for k, (t, _) in vs.items(): sub.setdefault(k, t)
            rows.append({k: v for k, (t, v) in vs.items()})
        d = {"name": n, "type": "repeater", "fields": [{"name": k, "type": t} for k, t in sub.items()]}
        if rep.has_attr("data-sm-max"): d["max"] = int(rep["data-sm-max"])
        defs.append(d); vals[n] = rows
    return defs, vals

def button_notes(html, cid, warn):
    """Platform buttons (spec change 39): <a class="c-btn" data-sm-field="<name>_link"> with <span class="c-btn__label" data-sm-field="<name>_text">."""
    for a in BeautifulSoup(html, "html.parser").find_all(class_="c-btn"):
        if a.name == "button" and (a.get("type") == "submit" or a.has_attr("data-form-submit")): continue
        lab = a.find(class_="c-btn__label"); fn = a.get("data-sm-field")
        shown = (lab or a).get_text(strip=True)[:30]
        if a.name == "a" and not fn and not a.find_parent(attrs={"data-sm-field": True}) and not a.find_parent(attrs={"data-sm-menu": True}):
            warn.append(f"{cid}: button '{shown}' has no fields – put data-sm-field=\"<name>_link\" on the a.c-btn and data-sm-field=\"<name>_text\" on its span.c-btn__label")
        elif fn and not fn.endswith("_link"): warn.append(f"{cid}: button link field '{fn}' – name it <name>_link")
        elif fn and (lab is None or lab.get("data-sm-field") != fn[:-5] + "_text"): warn.append(f"{cid}: button '{fn}' lacks span.c-btn__label with data-sm-field=\"{fn[:-5]}_text\"")
        if lab is not None and lab.has_attr("data-sm-field") and not lab["data-sm-field"].endswith("_text"): warn.append(f"{cid}: button label field '{lab['data-sm-field']}' – name it <name>_text")

def keep_meta(new, old):
    """Copy label/help/row_label of the earlier component.json (also for repeater sub-fields)."""
    o = {d["name"]: d for d in old}
    for d in new:
        if d["name"] not in o: continue
        for k in KEEP:
            if k in o[d["name"]]: d[k] = o[d["name"]][k]
        if d["type"] == "repeater":
            os_ = {x["name"]: x for x in o[d["name"]].get("fields", [])}
            for sd in d["fields"]:
                for k in KEEP:
                    if k in os_.get(sd["name"], {}): sd[k] = os_[sd["name"]][k]

def link_values(defs, vals, warn, where):
    for d in defs:
        v = vals.get(d["name"])
        if d["type"] == "link": vals[d["name"]] = to_page(v, warn, f"{where}.{d['name']}")
        elif d["type"] == "repeater" and isinstance(v, list):
            links = [s["name"] for s in d["fields"] if s["type"] == "link"]
            for i, row in enumerate(v):
                for k in links:
                    if k in row: row[k] = to_page(row[k], warn, f"{where}.{d['name']}[{i}].{k}")

def main(pkg):
    idx = media_index(pkg); err = []; per = {}; warn = []
    sm = json.load(open(os.path.join(pkg, "sm-package.json"), encoding="utf-8"))
    PAGES.clear(); PAGES.update(page_paths(sm))
    INTEG.update({i["name"]: i.get("code", "") for i in sm.get("integrations", []) if i.get("type") == "embed"})
    for cid in sorted(os.listdir(os.path.join(pkg, "components"))):
        cdir = os.path.join(pkg, "components", cid); cj = os.path.join(cdir, "component.json")
        if not os.path.exists(cj): continue
        comp = json.load(open(cj, encoding="utf-8"))
        html_ = open(os.path.join(cdir, "component.html"), encoding="utf-8").read()
        button_notes(html_, cid, warn)
        defs, vals = component_fields(html_, idx, err, cid)
        keep_meta(defs, comp.get("fields", []))
        link_values(defs, vals, warn, cid)
        alb = comp.get("albums", {})
        for d in defs:
            if d["type"] == "image" and d["name"] in alb: d["album"] = alb[d["name"]]
            if d["type"] == "repeater":
                for s in d["fields"]:
                    if s["type"] == "image" and d["name"] + "." + s["name"] in alb: s["album"] = alb[d["name"] + "." + s["name"]]
            d["default"] = vals[d["name"]]
        comp["fields"] = defs
        json.dump(comp, open(cj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        per[cid] = (comp, vals)
    for f in sorted(os.listdir(os.path.join(pkg, "pages"))):
        pj = os.path.join(pkg, "pages", f); page = json.load(open(pj, encoding="utf-8"))
        for pl in page["components"]:
            cid = pl["component"].split("/")[-1]
            if cid not in per: err.append(f"{f}: component {cid} does not exist"); continue
            if per[cid][0].get("type") in ("header", "footer"): err.append(f"{f}: component {cid} (type {per[cid][0]['type']}) – layout component (sm-package.json → layout), not on a page"); continue
            pl["fields"] = per[cid][1]
        json.dump(page, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for c, (comp, _) in per.items():
        print(f"{c:10s} {len(comp['fields']):2d} fields: " + ", ".join(d["name"] + ("[]" if d["type"] == "repeater" else "") for d in comp["fields"]))
    for w in warn: print("⚠", w)
    if err: print("ERRORS:"); [print(" -", x) for x in err]; sys.exit(1)
    print("OK")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
