/* The documentation site's script: preview width and theme relay for the demo frames, menu filter, remembered theme. No library. */
(function () {
  var D = document, frames = [].slice.call(D.querySelectorAll('.dg-frame iframe'));
  var width = 1280, heights = {};

  /* the demo page tells us how tall it is; we size the frame to the chosen width and scale it down if the column is narrower */
  function fit() {
    frames.forEach(function (f) {
      var stage = f.closest('.dg-stage'), room = stage.clientWidth, h = heights[f.getAttribute('data-id')] || 320;
      var k = Math.min(1, room / width);
      f.style.width = width + 'px'; f.style.height = h + 'px';
      var box = f.parentNode; box.style.width = width + 'px'; box.style.marginLeft = (-width / 2) + 'px'; box.style.transform = k < 1 ? 'scale(' + k + ')' : '';
      stage.style.height = Math.round(h * k) + 'px';
    });
  }
  window.addEventListener('message', function (e) {
    var d = e.data; if (!d || d.ds !== 'h') return;
    heights[d.id] = d.h; fit();
  });
  window.addEventListener('resize', fit);

  /* preview width */
  var bar = D.querySelector('[data-dg-size]');
  if (bar) {
    var start = 360;   /* mobile first: the phone layout is the one to see first */
    [].forEach.call(bar.querySelectorAll('button'), function (b) { b.setAttribute('aria-pressed', String(Number(b.getAttribute('data-w')) === start)); });
    width = start; fit();
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      [].forEach.call(bar.querySelectorAll('button'), function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      width = Number(b.getAttribute('data-w')); fit();
    });
  }

  /* theme: the page's theme is relayed to the frames, and remembered */
  function theme() { return D.documentElement.getAttribute('data-theme') || 'light'; }
  function send() { frames.forEach(function (f) { try { f.contentWindow.postMessage({ ds: 'theme', theme: theme() }, '*'); } catch (e) {} }); }
  frames.forEach(function (f) { f.addEventListener('load', send); });
  if (window.MutationObserver) new MutationObserver(function () { send(); try { localStorage.setItem('dg-theme', theme()); } catch (e) {} }).observe(D.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  /* menu: on phones it starts closed; the box filters the links */
  var side = D.querySelector('.dg-side');
  if (side && window.innerWidth < 1025) side.removeAttribute('open');
  var q = D.getElementById('dg-filter');
  if (q) {
    q.addEventListener('input', function () {
      var t = q.value.trim().toLowerCase();
      [].forEach.call(D.querySelectorAll('.dg-nav a'), function (a) { a.style.display = !t || a.textContent.toLowerCase().indexOf(t) > -1 ? '' : 'none'; });
    });
    D.addEventListener('keydown', function (e) { if (e.key === '/' && !/input|textarea/i.test(e.target.tagName)) { e.preventDefault(); if (side) side.setAttribute('open', ''); q.focus(); } });
  }
})();
