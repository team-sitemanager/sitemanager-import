# SiteManager import skill

A skill for Claude that turns a finished website design or an existing site into a **SiteManager import package** (spec `sm-package/2`): one zip that the SiteManager import turns into a working project – languages, pages and menu, SEO per page, stylesheet, media albums, code components with editable fields, contact forms, integrations and optional effects.

The skill does not design the website. It takes a finished design (HTML/CSS/JS or an existing site) plus the facts about the client, and delivers a valid package, a preview built from the package, the checks, a zip and a test plan.

## Install

**Claude Code / Cowork (plugin)**

```
/plugin marketplace add team-sitemanager/sitemanager-import
/plugin install sitemanager-import@sitemanager-import
```

**claude.ai (upload)**: download `sitemanager-import-<version>.zip` from the releases and upload it in *Customize > Skills*. Code execution must be enabled.

The scripts need Python 3 with `beautifulsoup4` (`node` for the JS syntax check). Without Python (e.g. Claude Design) the skill uses its manual checklist.

## Contents

| Path | What |
|---|---|
| `skills/sitemanager-import/SKILL.md` | the workflow |
| `skills/sitemanager-import/references/` | spec summary, fields and markers, effect contract, the 18 migration rules, naming rule, manual checklist |
| `skills/sitemanager-import/scripts/` | `extract_fields`, `build_preview`, `check_package`, `check_migration`, `make_zip`, `expected_result`, `rebase_rem` |
| `skills/sitemanager-import/assets/base.js` | the sitewide reveal observer |

## Versions

Skill 2.x writes spec `sm-package/2`. See `CHANGELOG.md`.

## Release (maintainers)

1. Change the skill, update `version` in `.claude-plugin/plugin.json` **and** `.claude-plugin/marketplace.json`, add a line to `CHANGELOG.md`.
2. `python3 tools/build_skill_zip.py` → `dist/sitemanager-import-<version>.zip`.
3. Commit, tag `v<version>`, push, attach the zip to the GitHub release.

## License

Apache License 2.0 – see `LICENSE`.
