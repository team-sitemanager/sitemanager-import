# Changelog

The major version follows the package spec: skill 2.x writes `sm-package/2`. A new spec version (`sm-package/3`) means a new major version of the skill.

## 2.0.0-beta.1 – 2026-12-01
First version in this repository (was the internal skill `sitemanager-migration` v0.1).
- Renamed to `sitemanager-import`.
- Header and footer are layout components (`sm-package.json → layout`); only for projects on boilerplate v1, or boilerplate v0.5 with page components in the header/footer. No backwards compatibility with linked header/footer components.
- Stylesheet roles (palette, editor, surface, editor_defaults, fonts[].use).
- Internal notes, client examples and evals removed from the public skill (evals live in the private team repository).
