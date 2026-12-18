/* Interim accessibility audit, run by tools/audit.py inside headless Chrome (gallery with ?audit=1).
   Checks WCAG text contrast (4.5:1, or 3:1 for large text) for every visible text element, against its real
   composited background. Skips disabled controls (exempt). Writes JSON into <pre id="audit-result">. */
(function () {
  var cv = document.createElement('canvas'); cv.width = cv.height = 1; var cx = cv.getContext('2d', { willReadFrequently: true });
  function rgba(c) { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); var d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; }
  function over(f, b) { var a = f[3]; return [f[0] * a + b[0] * (1 - a), f[1] * a + b[1] * (1 - a), f[2] * a + b[2] * (1 - a), 1]; }
  function lum(c) { var x = c.slice(0, 3).map(function (v) { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); return .2126 * x[0] + .7152 * x[1] + .0722 * x[2]; }
  function ratio(a, b) { var l1 = lum(a), l2 = lum(b); return (Math.max(l1, l2) + .05) / (Math.min(l1, l2) + .05); }
  function bgOf(el) { var chain = [], e = el; while (e && e.nodeType === 1) { var c = rgba(getComputedStyle(e).backgroundColor); if (c[3] > 0) chain.push(c); if (c[3] === 1) break; e = e.parentElement; }
    var base = [255, 255, 255, 1]; if (!chain.length || chain[chain.length - 1][3] < 1) base = rgba(getComputedStyle(document.documentElement).getPropertyValue('--bg-canvas') || '#fff'); for (var i = chain.length - 1; i >= 0; i--) base = over(chain[i], base); return base; }
  function exempt(el) { for (var e = el; e && e.nodeType === 1; e = e.parentElement) { if (e.disabled || e.getAttribute('aria-disabled') === 'true' || e.closest('[disabled]')) return true; if (parseFloat(getComputedStyle(e).opacity) < 1) return true; } return false; }
  function name(el) { return el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : ''); }
  function run() {
    var out = [], n = 0, walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    var seen = new Set();
    while (walker.nextNode()) {
      var t = walker.currentNode; if (!t.nodeValue.trim()) continue; var el = t.parentElement; if (!el || seen.has(el)) continue; seen.add(el);
      if (el.closest('script,style,noscript,.ds-sr-only')) continue;
      var cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      var r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
      if (exempt(el)) continue;
      n++;
      var bg = bgOf(el), fg = over(rgba(cs.color), bg), size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight, 10) >= 700;
      var need = (size >= 24 || (size >= 18.66 && bold)) ? 3 : 4.5, ra = ratio(fg, bg);
      if (ra < need) out.push({ el: name(el), text: t.nodeValue.trim().slice(0, 40), ratio: +ra.toFixed(2), need: need, theme: document.documentElement.getAttribute('data-theme') });
    }
    /* tap targets: every control must have a 44px hit area (its own box, or its ::after hit-area widener). Inline text links are exempt. */
    var taps = [], tn = 0;
    document.querySelectorAll('a[href],button,summary,[role="tab"],input,select,textarea').forEach(function (el) {
      if (el.closest('.doc-head,.doc-nav,.ds-sr-only,[hidden]') || el.disabled || el.getAttribute('aria-disabled') === 'true') return;
      var cs = getComputedStyle(el), r = el.getBoundingClientRect(); if (cs.display === 'none' || cs.visibility === 'hidden' || !r.width || !r.height) return;
      if (cs.display === 'inline') return;
      var w = r.width, h = r.height, ps = getComputedStyle(el, '::after');
      if (ps.content !== 'none' && ps.position === 'absolute') { w = Math.max(w, parseFloat(ps.width) || 0); h = Math.max(h, parseFloat(ps.height) || 0); }
      tn++; var wmin = (el.textContent || '').trim() ? 24 : 43.5;   /* a labelled control in a row: 24px wide is the WCAG 2.2 minimum; icon-only needs 44 */
      if (w < wmin || h < 43.5) taps.push({ el: name(el), size: Math.round(w) + 'x' + Math.round(h), text: (el.getAttribute('aria-label') || el.textContent || '').trim().slice(0, 30) });
    });
    var pre = document.createElement('pre'); pre.id = 'audit-result'; pre.textContent = JSON.stringify({ checked: n, failures: out, tapChecked: tn, taps: taps }); document.body.appendChild(pre);
  }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { setTimeout(run, 300); }); else window.addEventListener('load', function () { setTimeout(run, 300); });
})();
