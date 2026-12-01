/* base.js – sitewide: one IntersectionObserver for .reveal → .is-visible (migration rule 15). Own scope, no globals.
   Starts only when the DOM is ready (the script may be in the head) and also follows .reveal elements that are added later
   (the CMS view puts components into the page after the load and again after every edit) with a MutationObserver on document.body. */
(() => {
  const start = () => {
    document.documentElement.dataset.ready = '1';
    const show = el => el.classList.add('is-visible');
    if (!('IntersectionObserver' in window)) {
      document.querySelectorAll('.reveal').forEach(show);
      if ('MutationObserver' in window) new MutationObserver(() => document.querySelectorAll('.reveal:not(.is-visible)').forEach(show)).observe(document.body, { childList: true, subtree: true });
      return;
    }
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } }), { threshold: .12 });
    const watch = node => {
      if (!node || node.nodeType !== 1) return;
      if (node.matches('.reveal:not(.is-visible)')) io.observe(node);
      node.querySelectorAll('.reveal:not(.is-visible)').forEach(el => io.observe(el));
    };
    watch(document.body);
    if ('MutationObserver' in window) new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(watch))).observe(document.body, { childList: true, subtree: true });
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
