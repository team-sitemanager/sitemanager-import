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
(per field and repeater sub-field) and the component's block_labels.
Forms (spec change 43/44): a <form data-sm-form="<name>"> becomes one field {"name", "type": "form", "fields": [...], recipient,
subject, submit, success, error, redirect, copy_to_visitor}. Per control (input/select/textarea; radio and checkbox per group):
type, label (<label for>, <legend> or .s-label), required, width (style="--width: 50%"), placeholder, autocomplete, options,
layout (s-flexdir--row = "row"). Settings from attributes on the <form>: data-sm-recipient, data-sm-subject, data-sm-success,
data-sm-error (or data-msg-success/-error on .s-form__msg), data-sm-redirect (a path becomes page:<slug>), data-sm-copy-to-visitor;
submit = the label of the submit button. A text per language already in component.json is kept while its primary-language text
is unchanged; a setting without an attribute keeps its earlier value. A placement keeps its own override object for the form."""
import json, os, sys, re, unicodedata
from bs4 import BeautifulSoup, Tag

INLINE_OK = {"em", "br", "strong", "small", "span", "a"}
INTEG = {}
KEEP = ("label", "help", "row_label")
PRIMARY = [None]
FORM_SETTINGS = (("recipient", "data-sm-recipient"), ("subject", "data-sm-subject"), ("success", "data-sm-success"),
                 ("error", "data-sm-error"), ("redirect", "data-sm-redirect"), ("copy_to_visitor", "data-sm-copy-to-visitor"))
NO_FIELD_INPUT = {"hidden", "submit", "button", "reset", "image"}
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
        if el.find_parent(attrs={"data-sm-form": True}):
            err.append(f"{cid}: field '{el.get('data-sm-field')}' is inside the form – the import replaces the whole <form>, so fields inside it are lost"); continue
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
        if rep.find_parent(attrs={"data-sm-form": True}): err.append(f"{cid}: repeater '{rep['data-sm-repeater']}' is inside the form (lost in the import)"); continue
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
    PRIMARY[0] = next((l["code"] for l in sm.get("languages", []) if l.get("primary")), None)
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
        forms = component_forms(html_, comp.get("fields", []), err, warn, cid)
        comp["fields"] = defs + forms
        json.dump(comp, open(cj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        per[cid] = (comp, vals)
    for f in sorted(os.listdir(os.path.join(pkg, "pages"))):
        pj = os.path.join(pkg, "pages", f); page = json.load(open(pj, encoding="utf-8"))
        for pl in page["components"]:
            cid = pl["component"].split("/")[-1]
            if cid not in per: err.append(f"{f}: component {cid} does not exist"); continue
            if per[cid][0].get("type") in ("header", "footer"): err.append(f"{f}: component {cid} (type {per[cid][0]['type']}) – layout component (sm-package.json → layout), not on a page"); continue
            forms = [d["name"] for d in per[cid][0]["fields"] if d["type"] == "form"]
            old = pl.get("fields") or {}
            pl["fields"] = dict(per[cid][1])
            for n in forms:
                if isinstance(old.get(n), dict): pl["fields"][n] = old[n]   # the page's own override (recipient, subject, ...)
        json.dump(page, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for c, (comp, _) in per.items():
        print(f"{c:10s} {len(comp['fields']):2d} fields: " + ", ".join(d["name"] + ("[]" if d["type"] == "repeater" else f"{{form: {len(d['fields'])}}}" if d["type"] == "form" else "") for d in comp["fields"]))
    for w in warn: print("⚠", w)
    if err: print("ERRORS:"); [print(" -", x) for x in err]; sys.exit(1)
    print("OK")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
