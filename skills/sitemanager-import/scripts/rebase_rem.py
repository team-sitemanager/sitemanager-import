#!/usr/bin/env python3
"""rebase_rem.py <package> [--body-px N] [--dry-run] – sitemanager-import skill, spec sm-package/2 (spec change 52).

The platform puts the body text size of the design on the root (html, --font-size--base = stylesheet.json → scale.body.size_px),
so 1rem in a package must be the body text of the design. A package whose rem values were written on a 16 px root while the body
text is another size (scale.body 1.0625rem or 17px) is rewritten here:
- every rem value in base.css, components/*/component.css, the style attributes of components/*/component.html and the strings of
  stylesheet.json is multiplied by 16 / <body px> (rounded to 3 decimals), so every size stays the same in px;
- rem/em inside @media and @container conditions is NOT changed (a media query reads the browser's 16 px, never the html font size);
- the body text becomes 1rem: scale.body (size or the font shorthand) and body { font-size } in base.css; scale.body.size_px = <body px>;
- a font-size on html or :root in base.css is reported (the platform sets it).
px, em, %, vw and ch stay as they are. component.js is only scanned (a rem value in JS is reported, not changed).
The body px is read from scale.body (size_px, size or the font shorthand: 17px, 1.0625rem); --body-px overrides it."""
import json, os, re, sys, glob

NUM = r"(-?\d*\.?\d+)"
REM_RE = re.compile(NUM + r"rem\b")
COND_RE = re.compile(r"@(media|container|custom-media)\b[^{;]*", re.I)

def fmt(x):
    s = f"{x:.3f}".rstrip("0").rstrip(".")
    if s.startswith("0."): s = s[1:]
    elif s.startswith("-0."): s = "-" + s[2:]
    return s or "0"

def scale_rem(text, f, protect_conditions=True):
    """Multiply every rem value in text by f; leave @media/@container conditions alone."""
    spans = [m.span() for m in COND_RE.finditer(text)] if protect_conditions else []
    def rep(m):
        if any(a <= m.start() < b for a, b in spans): return m.group(0)
        return fmt(float(m.group(1)) * f) + "rem"
    return REM_RE.sub(rep, text)

def body_size(body):
    """(number, unit) of the body text in scale.body: 'size', else the size in the font shorthand ('400 17px/1.6 var(--x)')."""
    if not isinstance(body, dict): return None
    m = re.fullmatch(r"\s*" + NUM + r"(px|rem)\s*", str(body.get("size") or ""))
    if not m: m = re.search(r"(?:^|\s)" + NUM + r"(px|rem)(?=\s*/|\s|$)", str(body.get("font") or ""))
    return (float(m.group(1)), m.group(2)) if m else None

def body_px_of(body):
    """The body text size in px: a px size, a rem size × 16, or size_px when the size is already 1rem."""
    bs = body_size(body)
    if bs and bs[1] == "rem" and bs[0] == 1:
        return (body.get("size_px"), "size_px") if isinstance(body.get("size_px"), (int, float)) else (None, None)
    if bs: return (bs[0] if bs[1] == "px" else bs[0] * 16), ("size" if body.get("size") else "font")
    return None, None

def set_body_1rem(body, px):
    if "size" in body: body["size"] = "1rem"
    if "font" in body: body["font"] = re.sub(NUM + r"(px|rem)(?=\s*(/|$|\s))", "1rem", str(body["font"]), count=1)
    if "size" not in body and "font" not in body: body["size"] = "1rem"
    body["size_px"] = int(px) if float(px).is_integer() else px

def walk(v, f, n):
    if isinstance(v, str):
        new = scale_rem(v, f); n[0] += new != v; return new
    if isinstance(v, list): return [walk(x, f, n) for x in v]
    if isinstance(v, dict): return {k: walk(x, f, n) for k, x in v.items()}
    return v

def main(pkg, body_px=None, dry=False):
    stp = os.path.join(pkg, "stylesheet.json")
    st = json.load(open(stp, encoding="utf-8"))
    body = st.get("scale", {}).get("body")
    px, src = body_px_of(body)
    if body_px: px, src = body_px, "--body-px"
    if not px: print("✗ no body size in stylesheet.json → scale.body (size_px, size or font); pass --body-px N"); return 1
    if src == "size_px" and not body_px: print(f"✓ scale.body is already 1rem (size_px {px}); nothing to rebase"); return 0
    f = 16 / px
    print(f"body text {fmt(px)} px (from {src}) → 1rem; rem values × 16/{fmt(px)} = {f:.5f}")
    changes = []
    # stylesheet.json: every string except the scale.body size itself
    n = [0]
    for k in list(st.keys()):
        if k in ("base_css", "base_js", "fonts_source", "colors", "fonts"): continue
        st[k] = walk(st[k], f, n)
    set_body_1rem(st["scale"]["body"], px)
    changes.append(f"stylesheet.json: {n[0]} values + scale.body = 1rem, size_px {fmt(px)}")
    files = [os.path.join(pkg, st.get("base_css", "base.css"))] + sorted(glob.glob(os.path.join(pkg, "components", "*", "component.css")))
    out = {}
    for p in files:
        if not os.path.exists(p): continue
        t = open(p, encoding="utf-8").read()
        new = scale_rem(t, f)
        if p.endswith(st.get("base_css", "base.css")):
            # body { font-size } → 1rem (the body text); report a font-size on html/:root
            new = re.sub(r"(\bbody\s*\{[^}]*?font-size\s*:\s*)[^;}]+", r"\g<1>1rem", new, count=1)
            new = re.sub(r"(\bbody\s*\{[^}]*?\bfont\s*:\s*(?:[\w-]+\s+)*?)" + NUM + r"(px|rem)(?=\s*/)", r"\g<1>1rem", new, count=1)
            if re.search(r"(^|[}\s,])(html|:root)\s*\{[^}]*font(-size)?\s*:", new): print(f"⚠ {os.path.relpath(p, pkg)}: font-size on html/:root – remove it, the platform sets the root size (scale.body.size_px)")
        k = len(REM_RE.findall(t))
        if new != t: out[p] = new; changes.append(f"{os.path.relpath(p, pkg)}: {k} rem values")
    for p in sorted(glob.glob(os.path.join(pkg, "components", "*", "component.html"))):
        t = open(p, encoding="utf-8").read()
        new = re.sub(r'(style="[^"]*")', lambda m: scale_rem(m.group(1), f, False), t)
        if new != t: out[p] = new; changes.append(f"{os.path.relpath(p, pkg)}: rem in style attributes")
    for p in sorted(glob.glob(os.path.join(pkg, "components", "*", "component.js"))):
        if REM_RE.search(open(p, encoding="utf-8").read()): print(f"⚠ {os.path.relpath(p, pkg)}: rem in JS – check by hand (× {f:.5f})")
    for c in changes: print("✓ " + c)
    if dry: print("(dry run: nothing written)"); return 0
    for p, t in out.items(): open(p, "w", encoding="utf-8", newline="\n").write(t)
    with open(stp, "w", encoding="utf-8", newline="\n") as fh: json.dump(st, fh, ensure_ascii=False, indent=2)
    print("done – run extract_fields.py (if values hold rem), build_preview.py and check_package.py again")
    return 0

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0].startswith("-"): print(__doc__); sys.exit(2)
    bp = float(a[a.index("--body-px") + 1]) if "--body-px" in a else None
    sys.exit(main(a[0], bp, "--dry-run" in a))
