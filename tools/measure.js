/* Responsive measure, loaded by a demo page opened with ?measure=1 (tools/responsive.py). Posts to the parent: horizontal overflow of the page,
   elements that run past the screen edge outside a scroll box, and text that is cut off. */
(function () {
  var D = document;
  function desc(el) { return el.tagName.toLowerCase() + (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '') + ((el.textContent || '').trim() ? ' "' + el.textContent.trim().slice(0, 24) + '"' : ''); }
  function inScroller(el) { for (var p = el.parentElement; p && p !== D.body; p = p.parentElement) { var o = getComputedStyle(p); if (/(auto|scroll|hidden|clip)/.test(o.overflowX)) return true; } return false; }
  function run() {
    var vw = D.documentElement.clientWidth, out = [];
    D.querySelectorAll('body *').forEach(function (el) {
      if (el.closest('.ds-sr-only,.ds-skip,script,style,[hidden],.ds-info-tip,.ds-toast,.ds-search-results')) return;
      var cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden' || cs.position === 'fixed') return;
      var r = el.getBoundingClientRect(); if (r.width <= 1 && r.height <= 1) return;   /* nothing, or visually hidden text (1px): not a layout problem */
      if ((r.right > vw + 1 || r.left < -1) && !inScroller(el)) out.push({ k: 'off-screen', el: desc(el), right: Math.round(r.right), vw: vw });
      else if (/(hidden|clip)/.test(cs.overflowX) && el.scrollWidth > el.clientWidth + 1 && cs.textOverflow !== 'ellipsis' && !el.matches('.ds-avatar,.ds-tw,.ds-stage,.ds-chips,.ds-tabs,.ds-secbar-list,.ds-card--flush,.ds-bar-chart,.ds-price-chart-plot')) out.push({ k: 'clipped', el: desc(el), scroll: el.scrollWidth, box: el.clientWidth });
      else if (/^(td|th)$/i.test(el.tagName) && el.closest('table') && getComputedStyle(el.closest('table')).tableLayout === 'fixed' && el.scrollWidth > el.clientWidth + 1) out.push({ k: 'cell-overflow', el: desc(el), scroll: el.scrollWidth, box: el.clientWidth });   /* a fixed-layout column too narrow for its text: the text runs over the next column */
    });
    var over = D.documentElement.scrollWidth > vw + 1;
    parent.postMessage({ ds: 'measure', id: location.pathname.split('/').pop(), vw: vw, pageOverflow: over ? D.documentElement.scrollWidth : 0, issues: out.slice(0, 10) }, '*');
  }
  setTimeout(run, 900);
})();
