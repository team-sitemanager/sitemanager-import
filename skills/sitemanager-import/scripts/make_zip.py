#!/usr/bin/env python3
"""make_zip.py <package> [outdir] – sitemanager-import skill, spec sm-package/2.
Builds the zip to upload as a source: sm-package.json sits in the root of the zip (no wrapping folder).
Refuses before zipping: files outside the whitelist (.jsonl only in collections/), hidden files, symlinks, paths with '..',
a package larger than 100 MB, and a package for which check_package.py reports errors.
Name: <client-slug>_sm<spec>_<YYYY-MM-DD>_<HHMM>.zip (unique per delivery; default outdir = the package's parent).
After zipping: reads the zip again and compares every file (CRC) with the original."""
import json, os, sys, zipfile, subprocess, datetime, zlib

WHITELIST = {".json", ".html", ".css", ".js", ".md", ".txt", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".mp4",
             ".mp3", ".pdf", ".docx", ".xlsx", ".pptx",   # audio and documents
             ".jsonl",                                     # items of a collection, only in collections/ (spec change 56)
             ".avif"}                                      # design files (spec change 66)
MAX = 100 * 1024 * 1024
HERE = os.path.dirname(os.path.abspath(__file__))

def main(pkg, outdir=None):
    pkg = os.path.abspath(pkg); errors, entries, total = [], [], 0
    for root, dirs, files in os.walk(pkg):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        for f in sorted(files):
            p = os.path.join(root, f); rel = os.path.relpath(p, pkg).replace(os.sep, "/")
            if f.startswith("."): errors.append(f"hidden file: {rel}"); continue
            if os.path.islink(p): errors.append(f"symlink: {rel}"); continue
            if ".." in rel.split("/") or rel.startswith("/"): errors.append(f"path: {rel}"); continue
            if os.path.splitext(f)[1].lower() not in WHITELIST: errors.append(f"file type not allowed: {rel}"); continue
            if f.lower().endswith(".jsonl") and not rel.startswith("collections/"): errors.append(f".jsonl only in collections/: {rel}"); continue
            entries.append((p, rel)); total += os.path.getsize(p)
    if total > MAX: errors.append(f"package {total/1e6:.1f} MB > 100 MB")
    if not os.path.exists(os.path.join(pkg, "sm-package.json")): errors.append("sm-package.json is missing in the root")
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_package.py"), pkg], capture_output=True, text=True)
    if r.returncode: errors.append("check_package.py reports errors:\n" + r.stdout[-1500:])
    if errors:
        print("REFUSED:"); [print(" -", x) for x in errors]; return 1
    sm = json.load(open(os.path.join(pkg, "sm-package.json"), encoding="utf-8"))
    spec = sm["spec"].split("/")[-1]; now = datetime.datetime.now()
    name = f"{sm['client']['slug']}_sm{spec}_{now:%Y-%m-%d_%H%M}.zip"
    outdir = os.path.abspath(outdir or os.path.dirname(pkg)); target = os.path.join(outdir, name)
    if os.path.exists(target): print("already exists:", target); return 1
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p, rel in entries: z.write(p, rel)
    # round trip: read again and compare
    with zipfile.ZipFile(target) as z:
        bad = z.testzip(); names = {i.filename: i for i in z.infolist()}
        if bad: print("CRC error in", bad); return 1
        for p, rel in entries:
            crc = zlib.crc32(open(p, "rb").read()) & 0xffffffff
            if rel not in names or names[rel].CRC != crc: print("difference:", rel); return 1
    print(f"OK {target}\n   {len(entries)} files, {total/1e6:.2f} MB unpacked, {os.path.getsize(target)/1e6:.2f} MB zip, CRC checked")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None))
