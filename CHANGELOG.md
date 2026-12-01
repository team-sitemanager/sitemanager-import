# Changelog

## 2.0.0-beta.2 – 2026-12-01
- Custom swatches in the Color Palette: only a colour with `palette` becomes a colour scale (family, max 10); every other `#RRGGBB` colour becomes a swatch `--color-swatch-<token>` (exact, no shades, max 20; without palette roles only the `editor`/`editor_defaults`/`surface` colours). Text-editor colours are always exact. `references/spec-summary.md`, `fields-and-markers.md`, `checklist.md`, `SKILL.md` (step 4, things that go wrong).
- `color` fields may take a token of `colors[]` (`--red-deep` or `var(--red-deep)`): the import links the field to the colour scale (shade 500) or swatch, so it follows the palette; a `#RRGGBB` stays a fixed colour.
- `check_package.py`: warning above 20 swatches (after merging equal values; white/black are fixed text-editor colours), above 10 palette roles, and for a token the import renames (ending with a palette setting such as `-h`, `-s`, `-l`, `-lightness` → `-c`; characters outside a-z/0-9/-); error for a `color` field (default or placement) with a token that is not in `colors[]`; warning for a `color` field with a hex that equals a token. The summary line counts colour scales and swatches.
- `expected_result.py`: the Stylesheet section lists the colour scales and the swatches.
- `expected_result.py`: a `|` in a page title no longer breaks the SEO table of the test plan.

The major version follows the package spec: skill 2.x writes `sm-package/2`. A new spec version (`sm-package/3`) means a new major version of the skill.

## 2.0.0-beta.1 – 2026-12-01
First version in this repository (was the internal skill `sitemanager-migration` v0.1).
- Renamed to `sitemanager-import`.
- Header and footer are layout components (`sm-package.json → layout`); only for projects on boilerplate v1, or boilerplate v0.5 with page components in the header/footer. No backwards compatibility with linked header/footer components.
- Stylesheet roles (palette, editor, surface, editor_defaults, fonts[].use).
- Internal notes, client examples and evals removed from the public skill (evals live in the private team repository).
