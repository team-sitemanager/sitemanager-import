# The 18 SiteManager migration rules

A page that follows these rules can be taken over by the platform one to one. They apply to the design **before** it is split into components, and `check_migration.py` checks them on `preview/index.html` (status OK / WARNING / FAIL / MANUAL / N/A). Keep the design; change only structure, images and scripts to meet them. Exceptions for effects come from the effect contract (rules 15–16).

## Structure

1. **One `<header>`** with everything above the content: announcement bar, logo, navigation, button. Nothing between `<body>` and `<header>` except a skip link (`<a class="skip" href="#main">`, may also sit inside the header).
2. **One `<main>`.** Every visual band (each block with its own background or layout) is one `<section>` with an `id`, directly in `<main>`. Nothing between two sections: a divider or decoration lives inside a section.
3. **One `<footer>`** with everything below the content.
4. **Headings**: exactly one `<h1>` (in the hero = the first section), every other section starts with one `<h2>`, parts inside a section (cards, people, columns) use `<h3>`. No headings for decoration; an eyebrow above a heading is a `<p>`.
5. **Same design = same HTML**: sections that look the same use exactly the same HTML and classes (in the package: one component, several placements); a section that looks different has its own structure or a modifier class (`section--dark`) with its own background on the section itself. *(MANUAL)*
6. **Repeated items** (cards, team members, reviews) are siblings with the same tag and class (`<article class="card">`). A price list is a `<ul>` with `<li>`, opening hours a `<table>`, a quote a `<blockquote>`, an address an `<address>`.

## Content and images

7. **All text is in the HTML**: no text filled in by JavaScript, no text in an image, no text in a canvas. (`textContent` for pure decoration that is `aria-hidden` or repeats text already in the HTML → WARNING to check.)
8. **Every photo is an `<img>`** with `src` to a jpg, png or webp (at least 1200 px wide for large images), a descriptive `alt` in the site's language, `width`/`height` and `loading="lazy"` (except in the header and the hero). No content photos as CSS backgrounds: a background photo is an `<img>` with `object-fit: cover`. No `data-src` / lazy-load scripts. (Narrower than 1200 px → WARNING: ask the client for a better photo.)
9. **A gallery with a lightbox**: `<a href="photo-large.jpg"><img src="photo-small.jpg" alt="…"></a>`, the small version's file name starting like the large one.
10. **The logo is an `<img>`** (svg or png) in the header; icons may be inline `<svg>`.

## Style

11. **Colours, fonts, radius and shadows as CSS variables in `:root`** and used everywhere through those variables. (rgba() for transparent decoration is tolerated.)
12. **Fonts via Google Fonts over https or self-hosted** (`@font-face` with woff2); body text is one clear style on `body`/`p`.
13. **Buttons** are the platform's `.c-btn` (`<a class="c-btn" data-button-type="primary|secondary|text">` in `ul.c-btn-group > li.c-btn-item`, label in `span.c-btn__label`; `references/platform-classes/`). Hover and focus come from the platform's global stylesheet (`stylesheet.json → buttons[]`), so a component never styles them. No own button class (never `btn`: Bootstrap 4 in the CMS view).

## Form

14. **A real `<form data-sm-form="<name>">`** in a block (not in a repeater or an inline element, one per component) with a `<label for>` per field (a `<legend>` for a radio/checkbox group) and an `<input>` of type text, email, tel, number, date or url, a `<select>`, a `<textarea>`, radio buttons or checkboxes; **exactly one e-mail field**; one submit button (`button.c-btn[type=submit]`). The import replaces the field markup with the platform form, so the form is styled only through the platform's form classes (`.s-form`, `.s-field__wrapper`, `.s-input`, `.s-label` …; `references/platform-classes/`) and an own class on the `<form>`. No `action`, no own submit JavaScript (the platform form sends itself), no form of an external service in an iframe. The recipient, subject and messages are attributes on the `<form>` (`data-sm-recipient` …, `fields-and-markers.md#forms`).

## Animation

15. **Only CSS transitions and animations**, started by **one** IntersectionObserver that adds a class (`.reveal` → `.is-visible`, in `base.js`), with `prefers-reduced-motion`. No timer that switches animations off before the page has loaded: a safety net only for when the script did not load (the script sets `document.documentElement.dataset.ready = "1"`; CSS `html:not([data-ready]) .reveal` shows everything). Effect recipes may use their own IntersectionObserver to pause off-screen.
16. **Canvas, WebGL or heavy JS libraries are not rebuilt by the platform**: use them only as decoration that may disappear — in a section with `data-sm-effect`, `aria-hidden`, with a fallback (see `effect-contract.md`).

## Navigation and meta

17. **A multi-page site uses real pages with real URLs** in the menu; a one-pager uses anchors to the `id`s of the sections (`menu[].anchor` + `data-sm-anchor`). Anchors must point to an existing id.
18. `<html lang="…">`, `<title>`, meta description, **`og:image` as an absolute URL** of at least 1200 × 630 px, a **favicon** as png or ico (32 px or more; an svg may be added).

At the end, list per rule what was changed to meet it (in `report.md`).
