"""build_skill_zip.py – zips skills/sitemanager-import into dist/sitemanager-import-<version>.zip
for uploading in claude.ai (Customize > Skills > Upload). Version is read from .claude-plugin/plugin.json."""
import json, pathlib, zipfile
root = pathlib.Path(__file__).resolve().parent.parent
version = json.loads((root / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))["version"]
skill = root / "skills" / "sitemanager-import"
out = root / "dist" / f"sitemanager-import-{version}.zip"
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(skill.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc":
            z.write(f, pathlib.Path("sitemanager-import") / f.relative_to(skill))
print(out.relative_to(root))
