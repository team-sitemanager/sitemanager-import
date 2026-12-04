# Effect contract (level premium)

An effect is decoration on top of a finished section: canvas, WebGL, particle or scroll effects that a CMS cannot edit. The import treats it as a **recipe**: one JS file in `effects/`, loaded with the component that uses it. A `standard` package has no recipes (CSS transitions/animations, `animation-timeline` and the one `.reveal` observer are standard). Add effects only when the design asks for them.

## The contract (every recipe)

1. **Decoration only.** All text is in the HTML of the component (fields). The page is complete when the effect does not run.
2. **One file = one IIFE**, no global names. The recipe finds its own sections: `document.querySelectorAll('[data-sm-effect="<name>"]')` and only works inside each section (elements `canvas.fx-canvas`, `[data-fx="…"]`).
3. **Initialise once**: `if (root.dataset.fxInit) return; root.dataset.fxInit = '1';` – loading the recipe twice is harmless.
4. **Parameters** as data attributes on the section (`data-fx-seed`, `data-fx-color`, …). Adjust parameters, not code.
5. **Start in view, pause out of view**: one IntersectionObserver per section stops `requestAnimationFrame` when it is off-screen.
6. **Lighter on mobile**: fewer particles, device pixel ratio max 1.5 on mobile and 2 on desktop.
7. **Off with `prefers-reduced-motion: reduce`**: the recipe does not start; the fallback shows.
8. **Fallback required**: a poster image, the plain photo or the CSS background of the section. The recipe adds `.fx-live` to the section when it runs; the component CSS swaps fallback → canvas only under `.fx-live`.
9. **Never over running text**: the canvas lies behind the content (`isolation: isolate` on the section, lower `z-index`) or only over a photo, with `pointer-events: none` and `aria-hidden="true"`.
11. **The DOM may not be ready**: the CMS view puts the JS of components in the `<head>` (published: at the end of the body). The import wraps component JS + recipe in a start after `DOMContentLoaded`; a recipe or component JS used outside the import starts itself after `DOMContentLoaded` (`if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();`). Same rule as for Cody.
12. **SVG ids** (`fill="url(#…)"`, `<use href="#…">`) may be used inside a component: the import makes them unique per placement and rewrites `url(#…)` and `href` too. Never select on an id in CSS or JS.
10. **Libraries** only from the SiteManager catalogue, listed per component in `component.json → libraries` (by name). Prefer plain canvas 2D/SVG.

## In the package

```html
<section id="hero" data-sm-comp="hero" data-sm-effect="condensation" data-fx-seed="1407">
  <div class="hero__bg" data-sm-block="background">   <!-- the image and its effect canvas: one block (spec change 50) -->
    <img class="bg" data-fx="source" data-sm-field="image" src="…" alt="…" width="1920" height="1362" fetchpriority="high">
    <canvas class="fx-canvas" aria-hidden="true"></canvas>
  </div>
  <div data-sm-block="content">…</div>
</section>
```

`component.json`:

```json
"effect": { "name": "condensation", "level": "premium", "script": "effects/condensation.js",
            "poster": "media:home/hero-interieur-avond", "fallback": "the sharp photo",
            "parameters": { "data-fx-seed": 1407 } }
```

`sm-package.json → effects` lists every recipe used. `effects/README.md` has a table: recipe, level, component, what it does, fallback, what changes on mobile.

## Recipe template

```js
/*! SiteManager effect recipe: <name> · level premium · v1
 * What: <one sentence>
 * Markup: <section data-sm-effect="<name>"> … <canvas class="fx-canvas" aria-hidden="true"></canvas> … </section>
 * Parameters: data-fx-<x> (default …; mobile …)
 * Fallback: <poster / photo / CSS>
 */
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const mobile = matchMedia('(max-width: 760px)').matches;
  document.querySelectorAll('[data-sm-effect="<name>"]').forEach(root => {
    if (root.dataset.fxInit) return; root.dataset.fxInit = '1';
    const cv = root.querySelector('canvas.fx-canvas'), ctx = cv && cv.getContext && cv.getContext('2d');
    if (!ctx) return;
    let on = false, raf = 0, d = 1;
    const reset = () => { const r = cv.getBoundingClientRect(); d = Math.min(devicePixelRatio || 1, mobile ? 1.5 : 2); cv.width = Math.max(1, r.width * d); cv.height = Math.max(1, r.height * d); };
    const draw = t => { /* draw one frame */ };
    const tick = t => { if (!on) return; draw(t); raf = requestAnimationFrame(tick); };
    reset(); addEventListener('resize', reset, { passive: true });
    new IntersectionObserver(([e]) => { on = e.isIntersecting; cancelAnimationFrame(raf); if (on) { root.classList.add('fx-live'); raf = requestAnimationFrame(tick); } }).observe(root);
  });
})();
```

How the platform loads recipes is still being settled (proposal: added to the JS of the component that uses it). Write recipes so either way works: self-contained, idempotent, no dependency on load order.
