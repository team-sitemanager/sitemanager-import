#!/usr/bin/env python3
"""make_llms_txt.py <package> [--from <llms.txt of Memory>] [--write] – sitemanager-import skill, spec sm-package/2 (spec change 68).
Builds llms.txt for the root of the package (format of llmstxt.org), with every link to the NEW URL of the page on the live domain
(client.domain + the new slugs: /<main item>/<slug> for a submenu page, the language folder on a multilingual site, /<collection page>/<item slug>
for a detail page).
  without --from: generated from the package (H1 = client.name, blockquote = description of the home page, a section with the pages in menu
                  order, a section per collection with detail pages, other languages, '## Optional' = pages outside the menu); source "generated".
  --from <file>:  takes over the llms.txt of Memory (MCP tool get_current_llms_txt, or the download) and rewrites its links: an old URL
                  (pages[].old_url, items' old_url, an unchanged path) becomes the new URL, a link to a page that no longer exists is dropped
                  (a list line) or becomes plain text; source "memory".
  --write:        writes <package>/llms.txt and sm-package.json → "llms": {"file": "llms.txt", "source": …}; without it: prints the result.
Also used by check_package.py (llms_checks)."""
import json, os, re, sys, unicodedata
from urllib.parse import urlsplit, unquote

MAX_BYTES = 1024 * 1024
PAGES_TITLE = {"nl": "Pagina's", "fr": "Pages", "en": "Pages", "de": "Seiten", "es": "Páginas", "it": "Pagine", "pt": "Páginas"}
LINK_RE = re.compile(r"\[((?:[^\[\]\\]|\\.)*)\]\(\s*<?([^()\s<>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
AUTO_RE = re.compile(r"<(https?://[^>\s]+)>")

def slugify(t):
    t = unicodedata.normalize("NFKD", str(t)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")

def norm_path(p):
    p = unquote(p or "/").split("#")[0].split("?")[0]
    if not p.startswith("/"): p = "/" + p
    p = re.sub(r"/{2,}", "/", p)
    return p.rstrip("/").lower() or "/"

def host_of(u):
    h = (urlsplit(u).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h

def tx(v, code, primary):
    if isinstance(v, dict): return v.get(code) or v.get(primary) or next(iter(v.values()), "")
    return v or ""

def load_items(pkg, slug):
    p = os.path.join(pkg, "collections", f"{slug}.jsonl"); out = []
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line:
                try: out.append(json.loads(line))
                except Exception: pass
    return out

def site_map(pkg, sm):
    """The new URLs of the site. Returns dict with: domain, hosts (own), old_hosts, primary, multi,
    urls: path -> {kind, code, page|item, title, description} (every accepted path),
    canon: list of (code, path, entry) in a useful order (the URLs the generator writes),
    old: old path -> new path (primary language), flat: /<slug> of a submenu page -> /<main>/<slug>."""
    domain = host_of("https://" + (sm.get("client", {}).get("domain") or "").strip().strip("/"))
    langs = sm.get("languages") or []
    primary = next((l.get("code") for l in langs if l.get("primary")), (langs[0].get("code") if langs else "nl"))
    multi = len(langs) > 1
    folder = {l.get("code"): (l.get("folder") or l.get("code")) for l in langs}
    pages = {p.get("slug"): p for p in sm.get("pages") or [] if isinstance(p, dict)}
    home = (sm.get("pages") or [{}])[0].get("slug")
    parent = {}   # page slug -> main item (dict)
    def walk(items):
        for m in items or []:
            for ch in m.get("children") or []:
                if "page" in ch: parent[ch["page"]] = m
    walk(sm.get("menu"))
    def page_slug(slug, code):
        p = pages.get(slug, {})
        return (p.get("slugs") or {}).get(code) if code != primary and (p.get("slugs") or {}).get(code) else slug
    def main_slug(m, code):
        if m.get("page"): return page_slug(m["page"], code)
        return slugify(tx(m.get("label"), code, primary))
    def page_path(slug, code):
        if slug == home: rel = ""
        elif slug in parent: rel = main_slug(parent[slug], code) + "/" + page_slug(slug, code)
        else: rel = page_slug(slug, code)
        return rel
    def prefixes(code):
        if not multi: return [""]
        return [folder[code] + "/", ""] if code == primary else [folder[code] + "/"]
    urls, canon, old, flat = {}, [], {}, {}
    def add(code, rel, entry, canonical=True):
        for i, pre in enumerate(prefixes(code)):
            path = norm_path("/" + pre + rel)
            urls.setdefault(path, dict(entry, code=code))
            if i == 0 and canonical: canon.append((code, path, urls[path]))
    codes = [primary] + [l.get("code") for l in langs if l.get("code") != primary]
    old_hosts = set()
    for code in codes:
        for slug, p in pages.items():
            meta = p.get("meta") or {}
            e = {"kind": "page", "page": slug, "title": tx(p.get("title"), code, primary), "description": tx(meta.get("description"), code, primary)}
            add(code, page_path(slug, code), e)
            if slug == home: add(code, page_slug(slug, code), e, canonical=False)
        for col in sm.get("collections") or []:
            if not isinstance(col, dict) or col.get("detail_pages") is False or col.get("page") not in pages: continue
            base = page_path(col["page"], code)
            for it in load_items(pkg, col.get("slug")):
                if it.get("published") is False: continue
                if not (col.get("detail") or it.get("detail")): continue
                s = tx(it.get("slug"), code, primary) or slugify(tx(it.get("title"), code, primary))
                seo = it.get("seo") or {}
                add(code, (base + "/" if base else "") + s, {"kind": "item", "collection": col.get("slug"), "item": it.get("key"),
                    "title": tx(it.get("title"), code, primary), "description": tx(seo.get("description"), code, primary)})
    # flat URL of a submenu page (warning) and the old URLs (primary language)
    for slug in parent:
        f = norm_path("/" + prefixes(primary)[0] + page_slug(slug, primary)); n = norm_path("/" + prefixes(primary)[0] + page_path(slug, primary))
        if f not in urls: flat[f] = n
    for slug, p in pages.items():
        if isinstance(p.get("old_url"), str) and p["old_url"].strip():
            old[norm_path(urlsplit(p["old_url"]).path)] = norm_path("/" + prefixes(primary)[0] + page_path(slug, primary))
            if host_of(p["old_url"]) != domain: old_hosts.add(host_of(p["old_url"]))
    for col in sm.get("collections") or []:
        if not isinstance(col, dict) or col.get("page") not in pages: continue
        base = page_path(col["page"], primary)
        for it in load_items(pkg, col.get("slug")):
            if not isinstance(it.get("old_url"), str) or not it["old_url"].strip(): continue
            s = tx(it.get("slug"), primary, primary) or slugify(tx(it.get("title"), primary, primary))
            new = norm_path("/" + prefixes(primary)[0] + ((base + "/" if base else "") + s))
            old[norm_path(urlsplit(it["old_url"]).path)] = new if new in urls else norm_path("/" + prefixes(primary)[0] + base)
            if host_of(it["old_url"]) != domain: old_hosts.add(host_of(it["old_url"]))
    src = (sm.get("source") or {}).get("url")
    if src and host_of(src) != domain: old_hosts.add(host_of(src))
    old_hosts.discard("")
    return {"domain": domain, "primary": primary, "multi": multi, "urls": urls, "canon": canon, "old": old, "flat": flat,
            "old_hosts": old_hosts, "home": home, "parent": parent, "pages": pages, "codes": codes, "langs": langs}

def full(m, path): return "https://" + m["domain"] + (path if path != "/" else "/")

def esc(t): return re.sub(r"([\[\]])", r"\\\1", re.sub(r"\s+", " ", str(t)).strip())

def one_line(t, n=300):
    t = re.sub(r"<[^>]+>", "", re.sub(r"\s+", " ", str(t or ""))).strip()
    return t if len(t) <= n else t[:n - 1].rsplit(" ", 1)[0] + "…"

def generate(pkg, sm):
    m = site_map(pkg, sm); P = m["primary"]
    by = {(c, e.get("kind"), e.get("page") or (e.get("collection"), e.get("item"))): (path, e) for c, path, e in m["canon"]}
    def line(code, key):
        path, e = by[(code,) + key]
        d = one_line(e.get("description"))
        return f"- [{esc(e.get('title') or path)}]({full(m, path)})" + (f": {d}" if d else "")
    name = sm["client"]["name"]
    home = m["pages"].get(m["home"], {})
    summary = one_line(tx((home.get("meta") or {}).get("description"), P, P)) or name
    out = [f"# {name}", "", f"> {summary}", ""]
    in_menu = []
    def walk(items):
        for it in items or []:
            if it.get("page") in m["pages"] and it["page"] not in in_menu: in_menu.append(it["page"])
            walk(it.get("children"))
    walk(sm.get("menu"))
    if m["home"] in m["pages"] and m["home"] not in in_menu: in_menu.insert(0, m["home"])
    built_rest = [s for s in m["pages"] if s not in in_menu and m["pages"][s].get("status") != "placeholder"]
    out += [f"## {PAGES_TITLE.get(P, 'Pages')}", ""] + [line(P, ("page", s)) for s in in_menu + built_rest] + [""]
    for col in sm.get("collections") or []:
        keys = [k for k in by if k[0] == P and k[1] == "item" and k[2][0] == col.get("slug")]
        if keys:
            out += [f"## {tx(col.get('name'), P, P) or col.get('slug')}", ""] + [line(P, k[1:]) for k in keys] + [""]
    for code in m["codes"][1:]:
        lname = next((l.get("name") for l in m["langs"] if l.get("code") == code), code)
        out += [f"## {lname}", ""] + [line(code, ("page", s)) for s in in_menu] + [""]
    rest = [s for s in m["pages"] if s not in in_menu]
    opt = [s for s in rest if s not in built_rest]
    if opt: out += ["## Optional", ""] + [line(P, ("page", s)) for s in opt] + [""]
    return "\n".join(out).rstrip() + "\n", []

def resolve(m, url):
    """-> (kind, new_url_or_None, note). kind: ok | external | other | old | flat | unknown | relative"""
    u = url.strip()
    if re.match(r"^(mailto|tel):", u, re.I): return "other", u, ""
    if u.startswith("#"): return "other", u, "anchor"
    rel = False
    if u.startswith("//"): u = "https:" + u
    if not re.match(r"^https?://", u, re.I):
        if not u.startswith("/"): return "relative", None, "relative link without a domain"
        rel = True; u = "https://" + m["domain"] + u
    h = host_of(u)
    if h != m["domain"] and h not in m["old_hosts"]: return "external", url, ""
    path = norm_path(urlsplit(u).path)
    frag = ("#" + urlsplit(u).fragment) if urlsplit(u).fragment else ""
    if h == m["domain"] and path in m["urls"]: return ("relative" if rel else "ok"), full(m, path) + frag, ""
    if path in m["old"]: return "old", full(m, m["old"][path]) + frag, ""
    if h == m["domain"] and path in m["flat"]: return "flat", full(m, m["flat"][path]) + frag, ""
    if path == "/" : return "old", full(m, "/"), ""
    return "unknown", None, ""

def from_memory(pkg, sm, text):
    m = site_map(pkg, sm); notes = []; out = []
    for ln in text.replace("\r\n", "\n").replace("\r", "\n").lstrip("﻿").split("\n"):
        drop = False
        def sub(mo):
            nonlocal drop
            label, url = mo.group(1), mo.group(2)
            k, new, _ = resolve(m, url)
            if k in ("ok", "external", "other"): return f"[{label}]({new})"
            if new: notes.append(f"{url} → {new}"); return f"[{label}]({new})"
            notes.append(f"{url}: not a page of the new site – dropped")
            if re.match(r"^\s*[-*+]\s*\[", ln) and ln.count("](") == 1: drop = True
            return label
        nl = LINK_RE.sub(sub, ln)
        if not drop: out.append(nl)
    t = re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"
    return t, notes

def write_manifest(pkg, source):
    p = os.path.join(pkg, "sm-package.json"); raw = open(p, encoding="utf-8").read(); sm = json.loads(raw)
    new = {}
    for k, v in sm.items():
        if k == "llms": continue
        new[k] = v
        if k == "menu": new["llms"] = {"file": "llms.txt", "source": source}
    if "llms" not in new: new["llms"] = {"file": "llms.txt", "source": source}
    open(p, "w", encoding="utf-8", newline="\n").write(json.dumps(new, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else ""))

# ---- check (used by check_package.py) ----
def llms_checks(pkg, sm, F, W, ok):
    path = os.path.join(pkg, "llms.txt"); meta = sm.get("llms")
    if meta is not None:
        if not isinstance(meta, dict): F.append("sm-package.json → llms must be an object {\"file\": \"llms.txt\", \"source\": \"memory\" | \"generated\"} (spec change 68)"); meta = {}
        if meta.get("file") != "llms.txt": F.append(f"sm-package.json → llms.file must be \"llms.txt\" (the file in the root; now {meta.get('file')!r})")
        if meta.get("source") not in ("memory", "generated"): F.append(f"sm-package.json → llms.source must be memory or generated (now {meta.get('source')!r})")
        if not os.path.exists(path): F.append("sm-package.json → llms, but llms.txt is missing in the root of the package"); return
    others = [os.path.relpath(os.path.join(r, n), pkg).replace(os.sep, "/") for r, _, fs in os.walk(pkg) for n in fs
              if n.lower() == "llms.txt" and os.path.join(r, n) != path]
    for o in others: W.append(f"{o}: the import only reads llms.txt in the root of the package (spec change 68)")
    if not os.path.exists(path):
        W.append("no llms.txt in the package – the import only reports it (the site gets none, or keeps the one of Memory with the links of the old site); make one with make_llms_txt.py (spec change 68)")
        return
    if meta is None: W.append("llms.txt in the root, but sm-package.json has no \"llms\": {\"file\": \"llms.txt\", \"source\": …} (spec change 68)")
    b = open(path, "rb").read()
    if len(b) > MAX_BYTES: F.append(f"llms.txt: {len(b)} bytes > 1 MB (Extra Files refuses it)")
    if b.startswith(b"\xef\xbb\xbf"): W.append("llms.txt starts with a BOM (the import removes it; write UTF-8 without BOM)"); b = b[3:]
    try: t = b.decode("utf-8")
    except UnicodeDecodeError as e: F.append(f"llms.txt is not UTF-8 ({e})"); return
    if re.search(r"<\?|<script", t, re.I): F.append("llms.txt contains '<?' or '<script' (Extra Files refuses it)")
    lines = [l for l in t.split("\n")]
    first = next((l for l in lines if l.strip()), "")
    if not re.match(r"^# \S", first): F.append("llms.txt: the first line must be the H1 '# <name>' (llmstxt.org)")
    elif first[2:].strip() != (sm.get("client") or {}).get("name", "").strip(): W.append(f"llms.txt: H1 '{first[2:].strip()}' is not client.name '{(sm.get('client') or {}).get('name')}'")
    if not any(l.startswith(">") for l in lines): W.append("llms.txt: no blockquote ('> short summary') under the H1 (llmstxt.org)")
    m = site_map(pkg, sm); n = 0; bad = 0
    links = [(mo.group(2)) for mo in LINK_RE.finditer(t)] + [mo.group(1) for mo in AUTO_RE.finditer(t)]
    for url in links:
        n += 1; k, new, note = resolve(m, url)
        if k == "old": F.append(f"llms.txt: {url} is a URL of the old site – use {new} (spec change 68 c)"); bad += 1
        elif k == "unknown": F.append(f"llms.txt: {url} is not a page of the package (old or removed page?) – link to a new URL or leave the line out"); bad += 1
        elif k == "flat": W.append(f"llms.txt: {url} – a submenu page has the URL {new}")
        elif k == "relative": W.append(f"llms.txt: {url} – {note or 'relative link'}; write the full URL on https://{m['domain']}/" + (f" ({new})" if new else ""))
        elif k == "ok" and url.lower().startswith("http://"): W.append(f"llms.txt: {url} – use https://")
    if not links: W.append("llms.txt has no links to the pages of the site")
    ok.append(f"llms.txt: {len(b)} bytes, {n} links checked ({bad} to the old site or a missing page), source {(meta or {}).get('source', '?')}")

def main(argv):
    if not argv or argv[0].startswith("-"): print(__doc__); return 2
    pkg = argv[0]; src = None; write = "--write" in argv
    if "--from" in argv:
        i = argv.index("--from"); src = argv[i + 1] if i + 1 < len(argv) else None
        if not src: print("--from needs a file"); return 2
    sm = json.load(open(os.path.join(pkg, "sm-package.json"), encoding="utf-8"))
    if not (sm.get("client") or {}).get("domain"): print("client.domain is missing: the links need the live domain"); return 1
    if src: text, notes = from_memory(pkg, sm, open(src, encoding="utf-8-sig").read()); source = "memory"
    else: text, notes = generate(pkg, sm); source = "generated"
    for x in notes: print("·", x)
    if len(text.encode("utf-8")) > MAX_BYTES: print("larger than 1 MB: shorten it"); return 1
    if not write: print(text); return 0
    open(os.path.join(pkg, "llms.txt"), "w", encoding="utf-8", newline="\n").write(text)
    write_manifest(pkg, source)
    print(f"OK llms.txt ({len(text.encode('utf-8'))} bytes, source {source}) + sm-package.json → llms")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
