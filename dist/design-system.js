/* Design system v2: the one shared script. Progressive enhancement only: every page reads and works without it.
   Add <script>document.documentElement.classList.add('ds-js')</script> in <head> (so reveal states apply before first paint) and load this file at the end of <body>.
   Modules: header menu · hero slides · selection (chips, toggles) · panel switch · financials chart · linked donut and legend · live region · chip glide · reveal on scroll + count-up · theme toggle (view transition) · price chart engine.
   Reduced motion: no animation, final values straight away. Events: 'ds:change' {value} from a chips group, tabs or the financials chart; 'ds:hover' {price, change, time} from a price chart. */
(function () {
  'use strict';
  var D = document, R = D.documentElement;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches;
  R.classList.add('ds-js');
  function $(s, r) { return (r || D).querySelector(s); }
  function $$(s, r) { return [].slice.call((r || D).querySelectorAll(s)); }
  function emit(el, name, detail) { el.dispatchEvent(new CustomEvent(name, { bubbles: true, detail: detail })); }
  function nf(n, d) { return Number(n).toLocaleString('en-IN', { minimumFractionDigits: d, maximumFractionDigits: d }); }
  var MINUS = '−';

  /* ---------- selection: chips and bar-chart columns are single-select; icon buttons with aria-pressed toggle ---------- */
  D.addEventListener('click', function (e) {
    var b = e.target.closest('.ds-chips>button');
    if (b) {
      if (b.disabled || b.getAttribute('aria-pressed') === 'true') return;
      $$(':scope>button', b.parentNode).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      emit(b.parentNode, 'ds:change', { value: b.getAttribute('data-value') || b.textContent.trim(), button: b });
      return;
    }
    var t = e.target.closest('.ds-icon-button[aria-pressed]');
    if (t && !t.disabled) { var on = t.getAttribute('aria-pressed') !== 'true'; t.setAttribute('aria-pressed', String(on)); emit(t, 'ds:change', { value: on }); }
  });

  /* ---------- chip glide: the raised pill slides to the newly selected chip ---------- */
  function glide(c) {
    var s = $('[aria-pressed="true"],[aria-current="true"],[aria-selected="true"],[aria-current="page"]', c);
    if (!s || !s.offsetWidth) return;
    c.style.setProperty('--gx', s.offsetLeft + 'px'); c.style.setProperty('--gw', s.offsetWidth + 'px');
    if (!c.classList.contains('is-glide')) requestAnimationFrame(function () { c.classList.add('is-glide'); });
  }
  function initChips() {
    $$('.ds-chips,.ds-tabs').forEach(function (c) {
      glide(c);
      if (window.MutationObserver) new MutationObserver(function () { glide(c); }).observe(c, { attributes: true, subtree: true, attributeFilter: ['aria-pressed', 'aria-current', 'aria-selected'] });
      if (window.ResizeObserver) new ResizeObserver(function () { glide(c); }).observe(c);
    });
    if (D.fonts && D.fonts.ready) D.fonts.ready.then(function () { $$('.ds-chips,.ds-tabs').forEach(glide); });
  }

  /* ---------- tabs: button tabs switch panels (aria-controls); arrow keys move; link tabs are plain links ---------- */
  function selectTab(tab, focus, quiet) {
    var bar = tab.parentNode;
    $$('[role="tab"]', bar).forEach(function (t) {
      var on = t === tab, id = t.getAttribute('aria-controls'), panel = id && D.getElementById(id);
      t.setAttribute('aria-selected', String(on)); t.tabIndex = on ? 0 : -1;
      if (panel) panel.hidden = !on;
    });
    if (focus) tab.focus();
    var hp = D.getElementById(tab.getAttribute('aria-controls') || ''), hh = hp && hp.getAttribute('data-hash');
    if (hh && !quiet && history.replaceState) history.replaceState(null, '', '#' + hh);   /* a panel with data-hash names itself in the address, so the link opens it again */
    emit(bar, 'ds:change', { value: tab.getAttribute('data-value') || tab.textContent.trim() });
  }
  D.addEventListener('click', function (e) { var t = e.target.closest('.ds-tabs>[role="tab"]'); if (t && !t.disabled) selectTab(t, false); });
  D.addEventListener('keydown', function (e) {
    var t = e.target.closest && e.target.closest('.ds-tabs>[role="tab"]'); if (!t) return;
    var all = $$('[role="tab"]:not([disabled])', t.parentNode), i = all.indexOf(t), n = -1;
    if (e.key === 'ArrowRight') n = (i + 1) % all.length; else if (e.key === 'ArrowLeft') n = (i - 1 + all.length) % all.length; else if (e.key === 'Home') n = 0; else if (e.key === 'End') n = all.length - 1;
    if (n > -1) { e.preventDefault(); selectTab(all[n], true); }
  });

  /* ---------- panel switch: a chips group with data-ds-switch shows the panel each chip controls (aria-controls); the markup prints every panel, so no-script readers get the latest one and the chips stay hidden ---------- */
  D.addEventListener('ds:change', function (e) {
    var g = e.target.closest && e.target.closest('[data-ds-switch]'); if (!g) return;
    $$('[aria-controls]', g).forEach(function (b) { var p = D.getElementById(b.getAttribute('aria-controls')); if (p) p.hidden = b.getAttribute('aria-pressed') !== 'true'; });
    window.dispatchEvent(new Event('resize'));   /* a panel that was hidden has no size yet: let reveal-on-scroll and charts measure it */
  });
  function initSwitch() { $$('[data-ds-switch]').forEach(function (g) { $$('[aria-controls]', g).forEach(function (b) { var p = D.getElementById(b.getAttribute('aria-controls')); if (p) p.hidden = b.getAttribute('aria-pressed') !== 'true'; }); }); }

  /* ---------- linked donut and legend: hover or focus on a legend row or an arc lights both and shows that share in the middle ---------- */
  function initLinked() {
    $$('[data-ds-linked]').forEach(function (root) {
      var rows = $$('.ds-legend>li', root), arcs = $$('.ds-donut-slice', root), d = $('.ds-donut', root), lb = $('.ds-donut-label b', d), ls = $('.ds-donut-label span', d);
      if (!rows.length || !d || !lb) return;
      var db = lb.textContent, dn = ls.textContent;
      function on(k) {
        rows.forEach(function (r, i) { r.classList.toggle('is-on', i === k); }); arcs.forEach(function (a, i) { a.classList.toggle('is-on', i === k); });
        d.classList.toggle('has-focus', k > -1);
        if (k > -1) { lb.textContent = (parseFloat($('.ds-legend-value', rows[k]).textContent) || 0).toFixed(1) + '%'; ls.textContent = $('.ds-legend-name', rows[k]).textContent; } else { lb.textContent = db; ls.textContent = dn; }
      }
      rows.forEach(function (r, i) { r.tabIndex = 0; r.addEventListener('mouseenter', function () { on(i); }); r.addEventListener('focus', function () { on(i); }); r.addEventListener('mouseleave', function () { on(-1); }); r.addEventListener('blur', function () { on(-1); }); });
      arcs.forEach(function (a, i) { a.addEventListener('mouseenter', function () { on(i); }); a.addEventListener('mouseleave', function () { on(-1); }); });
    });
  }

  /* ---------- financials chart: [data-ds-fin] holds a JSON block {"y": {l, rev, profit}, "q": {...}}; Annual / Quarterly chips, two toggle keys, a selectable column, net margin.
     It redraws the structure the server prints (tools/render.py fin_chart). Growth is against the previous year (annual) or the same quarter a year ago (quarterly). ---------- */
  function fin(root) {
    var J; try { J = JSON.parse($('script[data-fin-data]', root).textContent); } catch (e) { return; }
    var mode = 'y', sel = J.y.l.length - 1, off = { rev: false, pro: !!$('.ds-bar-chart-key--pro[aria-disabled="true"]', root), ast: false }, plot = $('.ds-bar-chart-plot', root), grid = $('.ds-bar-chart-grid', plot), cols = $('.ds-bar-chart-cols', plot);
    function money(v) { return v < 0 ? MINUS + money(-v) : '₹' + (v >= 1e5 ? (v / 1e5).toFixed(2) + 'L Cr' : nf(v, 0) + ' Cr'); }
    function axis(v) { return v === 0 ? '0' : v < 1e3 ? String(+v.toFixed(2)) : v >= 1e5 ? (+(v / 1e5).toFixed(2)) + 'L' : (+(v / 1e3).toFixed(2)) + 'k'; }
    function nice(mx) { var raw = mx / 4, p = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10)), f = raw / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * p; }
    function gr(a, k) { var lag = mode === 'q' ? 4 : 1; return k >= lag && a[k - lag] > 0 && a[k] > 0 ? (a[k] / a[k - lag] - 1) * 100 : null; }   /* no growth across a loss */
    function pill(v, name) { return v === null ? '' : '<em class="ds-change ds-change--' + (v >= 0 ? 'up' : 'down') + '" data-fin="' + name + '">' + (v >= 0 ? '+' : MINUS) + Math.abs(v).toFixed(2) + '%</em>'; }
    function readout() {
      var d = J[mode], k = sel;
      $('[data-fin="cap"]', root).innerHTML = '<b>' + d.l[k] + '</b> · Consolidated · ₹ Cr, L = lakh Cr';
      $('[data-fin="rev"]', root).textContent = money(d.rev[k]); $('[data-fin="pro"]', root).textContent = money(d.profit[k]);
      var lag = mode === 'q' ? 4 : 1, m = d.profit[k] / d.rev[k] * 100, mp = k >= lag ? m - d.profit[k - lag] / d.rev[k - lag] * 100 : null;
      $('[data-fin="margin"]', root).textContent = (m < 0 ? MINUS : '') + Math.abs(m).toFixed(1) + '%';
      var mo = $('[data-fin="marg"]', root), mh = mp === null ? '' : '<em class="ds-change ds-change--' + (mp >= 0 ? 'up' : 'down') + '" data-fin="marg">' + (mp >= 0 ? '+' : MINUS) + Math.abs(mp).toFixed(1) + ' pts</em>';
      if (mo) { if (mh) mo.outerHTML = mh; else mo.parentNode.removeChild(mo); } else if (mh) $('[data-fin="margin"]', root).insertAdjacentHTML('afterend', mh);   /* net margin change in percentage points */
      if (d.assets) $('[data-fin="ast"]', root).textContent = money(d.assets[k]);
      [['revg', gr(d.rev, k), 'rev'], ['prog', gr(d.profit, k), 'pro']].concat(d.assets ? [['astg', gr(d.assets, k), 'ast']] : []).forEach(function (x) {
        var old = $('[data-fin="' + x[0] + '"]', root), h = pill(x[1], x[0]);
        if (old) { if (h) old.outerHTML = h; else old.parentNode.removeChild(old); } else if (h) $('[data-fin="' + x[2] + '"]', root).insertAdjacentHTML('afterend', h);
      });
      $$('button', cols).forEach(function (b, i) { b.setAttribute('aria-pressed', String(i === k)); });
    }
    function draw() {
      var d = J[mode], vals = (off.rev ? [] : d.rev).concat(off.pro ? [] : d.profit, off.ast || !d.assets ? [] : d.assets);
      var mx = Math.max.apply(null, [0].concat(vals)), mn = Math.min.apply(null, [0].concat(vals)), st = nice(mx || -mn);   /* a loss hangs below the zero line, so the axis runs both ways */
      var dn = mn >= 0 ? 0 : -mn <= st / 2 ? 0.5 : Math.ceil(-mn / st), up = mn < 0 ? Math.ceil(mx / st) : 4, all = up + dn, z = dn / all, html = '', n;
      var ticks = dn === 0.5 ? [-0.5] : []; for (n = dn === 0.5 ? 0 : -dn; n <= up; n++) ticks.push(n);   /* a small loss takes half a step below zero */
      ticks.forEach(function (n) { html += '<span style="--i:' + ((n + dn) * 4 / all) + '"' + (n === 0 && dn ? ' class="is-zero"' : '') + '>' + (n < 0 ? MINUS : '') + axis(Math.abs(n) * st) + '</span>'; });
      grid.innerHTML = html; cols.style.setProperty('--z', z.toFixed(4));
      var bs = $$('button', cols);
      if (bs.length !== d.l.length) {
        cols.innerHTML = d.l.map(function () { return '<button type="button" aria-pressed="false"><i></i><i class="ds-bar-chart-pro"></i>' + (d.assets ? '<i class="ds-bar-chart-ast"></i>' : '') + '<span></span></button>'; }).join(''); bs = $$('button', cols);
      }
      bs.forEach(function (b, k) {
        var h = Math.abs(d.profit[k]) / (all * st), pi = $('.ds-bar-chart-pro', b);
        b.style.setProperty('--r', (d.rev[k] / (all * st)).toFixed(4)); b.style.setProperty('--p', h.toFixed(4));
        if (d.assets) b.style.setProperty('--a', (d.assets[k] / (all * st)).toFixed(4));
        pi.classList.toggle('is-neg', d.profit[k] < 0); if (d.profit[k] < 0) pi.style.setProperty('--b', (z - h).toFixed(4)); else pi.style.removeProperty('--b');
        b.setAttribute('aria-label', d.l[k] + ': revenue ' + nf(d.rev[k], 0) + ' crore, profit ' + nf(d.profit[k], 0) + ' crore' + (d.assets ? ', total assets ' + nf(d.assets[k], 0) + ' crore' : '')); $('span', b).textContent = d.l[k];
      });
      readout();
    }
    root.addEventListener('click', function (e) {
      var c = e.target.closest('.ds-bar-chart-cols>button'), key = e.target.closest('.ds-bar-chart-key');
      if (c) { sel = $$('button', cols).indexOf(c); readout(); emit(root, 'ds:change', { value: J[mode].l[sel], button: c }); }
      else if (key) {
        if (key.getAttribute('aria-disabled') === 'true') return;   /* a series with a loss year has no bars to show */
        var n = key.getAttribute('data-series'), others = ['rev', 'pro'].concat(J.y.assets ? ['ast'] : []).filter(function (x) { return x !== n; });
        if (!off[n] && others.every(function (x) { return off[x]; })) return;   /* one series always stays on */
        off[n] = !off[n]; key.setAttribute('aria-pressed', String(!off[n])); root.classList.toggle('is-no-' + n, off[n]); draw();
      }
    });
    root.addEventListener('ds:change', function (e) {
      var g = e.target.closest && e.target.closest('[data-ds-fin-mode]'); if (!g || !J.q) return;
      mode = e.detail.value === 'q' ? 'q' : 'y'; sel = J[mode].l.length - 1; draw(); var card = root.closest('[data-reveal]'); if (card && !reduce) { card.classList.remove('is-in'); void card.offsetWidth; card.classList.add('is-in'); }
      $$('[data-ds-fin-only]').forEach(function (n) { n.hidden = n.getAttribute('data-ds-fin-only') !== mode; });
    });
  }

  /* ---------- live region: DS.announce("Reliance 1,346.20, up 0.50") tells screen readers about a price change, at most once every 10 seconds (a ticking price must not talk all day).
     An element with data-ds-announce="Reliance price" that DS.tick changes is announced the same way. ---------- */
  var liveEl, liveAt = 0;
  function announce(msg) {
    var now = Date.now(); if (now - liveAt < 10000) return; liveAt = now;
    if (!liveEl) { liveEl = D.createElement('div'); liveEl.className = 'ds-sr-only'; liveEl.setAttribute('aria-live', 'polite'); liveEl.setAttribute('aria-atomic', 'true'); D.body.appendChild(liveEl); }
    liveEl.textContent = ''; setTimeout(function () { liveEl.textContent = msg; }, 60);
  }
  window.DS = window.DS || {}; window.DS.announce = announce;

  /* ---------- calendar: <div data-ds-cal> with day links [data-ds-cal-day] and a scrolling list of .ds-event[data-day] cards: a click on a day link or on a card picks that day (is-on on both) and scrolls the list to its card. Every card stays visible, so no-script readers and crawlers get all of them. ---------- */
  function initCal() {
    $$('[data-ds-cal]').forEach(function (box) {
      var days = $$('[data-ds-cal-day]', box), items = $$('.ds-event[data-day]', box), list = $('.ds-cal-days', box);
      function pick(d, scroll) {
        items.forEach(function (e) { var on = e.getAttribute('data-day') === d; e.classList.toggle('is-on', on); if (on && scroll && list) list.scrollTop = e.offsetTop; });
        days.forEach(function (a) { var on = a.getAttribute('data-ds-cal-day') === d; a.classList.toggle('is-on', on); if (on) a.setAttribute('aria-current', 'date'); else a.removeAttribute('aria-current'); });
      }
      days.forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); pick(a.getAttribute('data-ds-cal-day'), true); }); });
      items.forEach(function (e) { e.addEventListener('click', function (ev) { if (!ev.target.closest('a')) pick(e.getAttribute('data-day'), false); }); });
    });
  }

  /* ---------- see more: <div class="ds-card"> with a table whose rows beyond data-ds-more="4" start hidden; the card-foot button (data-ds-more-btn) shows the rest and then reads "See less" and folds them again.
     Every row is printed, so crawlers and no-script readers get all of them; without script the button is hidden by CSS. ---------- */
  function initMore() {
    $$('[data-ds-more]').forEach(function (box) {
      var n = parseInt(box.getAttribute('data-ds-more'), 10) || 4, rows = $$('tbody tr, .ds-events>li, .ds-legend>li', box), btn = $('[data-ds-more-btn]', box);
      if (!btn || rows.length <= n) { if (btn) btn.hidden = true; return; }
      rows.slice(n).forEach(function (r) { r.hidden = true; });
      var label = btn.textContent; btn.setAttribute('aria-expanded', 'false');
      btn.addEventListener('click', function () {
        var open = box.hasAttribute('data-ds-more-open');
        rows.forEach(function (r, i) { r.hidden = open && i >= n; });
        if (open) { box.removeAttribute('data-ds-more-open'); if (box.getBoundingClientRect().top < 0) box.scrollIntoView({ block: 'nearest' }); } else box.setAttribute('data-ds-more-open', '');
        btn.textContent = open ? label : 'See less'; btn.setAttribute('aria-expanded', open ? 'false' : 'true');
      });
    });
  }

  /* ---------- exchange switch: <button data-ds-cycle="RELIANCE · NSE|RELIANCE · BSE"> swaps its label; [data-ds-mirror] copies follow ---------- */
  D.addEventListener('click', function (e) {
    var b = e.target.closest('[data-ds-cycle]'); if (!b) return;
    var opts = b.getAttribute('data-ds-cycle').split('|'), t = b.firstChild, cur = (t && t.nodeValue || '').trim(), i = opts.indexOf(cur);
    if (t && t.nodeType === 3) t.nodeValue = opts[(i + 1) % opts.length];
    $$('[data-ds-cycle-mirror]').forEach(function (m) { m.textContent = opts[(i + 1) % opts.length]; });
  });

  /* ---------- reveal on scroll + count-up ---------- */
  function count(n, delay) {
    var to = parseFloat(n.getAttribute('data-ds-count')), dec = parseInt(n.getAttribute('data-dec') || '0', 10);
    var pre = n.getAttribute('data-prefix') || '', suf = n.getAttribute('data-suffix') || '';
    var fmt = function (v) { return pre + nf(v, dec) + suf; };
    if (isNaN(to) || reduce) { if (!isNaN(to)) n.textContent = fmt(to); return; }
    var dur = 700, done = false, t0;
    function step() {   /* driven by elapsed time, so a stalled frame loop cannot freeze the number */
      if (done) return;
      var k = Math.min(1, (performance.now() - t0) / dur), e = 1 - Math.pow(1 - k, 3);
      if (k < 1) { n.textContent = fmt(to * e); requestAnimationFrame(step); } else { done = true; n.textContent = fmt(to); }
    }
    function tick() { step(); if (!done) setTimeout(tick, 60); }
    setTimeout(function () { t0 = performance.now(); requestAnimationFrame(step); tick(); }, delay || 0);
  }
  function reveal(el) {
    if (el.classList.contains('is-in')) return;
    el.classList.add('is-in');
    $$('[data-ds-count]', el).forEach(function (n, i) { count(n, Math.min(i * 28, 520)); });
    if (el.hasAttribute('data-ds-count')) count(el, 0);
  }
  function initReveal() {
    var els = $$('[data-reveal],[data-ds-count]').filter(function (n) { return !n.closest('[data-reveal]') || n.hasAttribute('data-reveal'); });
    if (reduce) { els.forEach(reveal); return; }
    $$('[data-ds-count]').forEach(function (n) { if (n.closest('[data-reveal]')) n.textContent = (n.getAttribute('data-prefix') || '') + nf(0, parseInt(n.getAttribute('data-dec') || '0', 10)) + (n.getAttribute('data-suffix') || ''); });
    /* a plain position check on load, scroll and resize (one pass per frame): more dependable than an observer alone */
    var pending = els.slice(), queued = false;
    function check() {
      queued = false; var vh = window.innerHeight || R.clientHeight;
      pending = pending.filter(function (e) { var r = e.getBoundingClientRect(); if (!r.width && !r.height) return true; if (r.top < vh * .94 && r.bottom > 0) { reveal(e); return false; } return true; });
      if (!pending.length) { window.removeEventListener('scroll', sched); window.removeEventListener('resize', sched); }
    }
    function sched() { if (!queued) { queued = true; requestAnimationFrame(check); setTimeout(function () { if (queued) check(); }, 120); } }
    window.addEventListener('scroll', sched, { passive: true }); window.addEventListener('resize', sched);
    check(); window.addEventListener('load', check);
  }

  /* The logo has a version for each background (the word SECURITIES is dark on light, white on dark). */
  function logos(t) { $$('img[data-ds-logo]').forEach(function (i) { var u = i.src.replace(/ib_logo_(light|dark)bg/, 'ib_logo_' + (t === 'dark' ? 'dark' : 'light') + 'bg'); if (i.src !== u) i.src = u; }); }
  /* ---------- theme toggle with a view transition ----------
     The new theme spreads in a circle from the theme button over the whole page, so nothing changes out of step (as on the old pages).
     Instant where view transitions or motion are off. */
  function setTheme(t, from) {
    function apply() {
      R.setAttribute('data-theme', t); logos(t);
      try { localStorage.setItem('ds-theme', t); } catch (e) { /* private mode */ }
      $$('[data-ds-theme-toggle]').forEach(function (b) { b.setAttribute('aria-pressed', String(t === 'dark')); b.setAttribute('aria-label', t === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'); });
    }
    var done = false; function once() { if (!done) { done = true; apply(); return Promise.race([Promise.all($$('img[data-ds-logo]').map(function (i) { return i.decode ? i.decode().catch(function () {}) : null; })), new Promise(function (ok) { setTimeout(ok, 150); })]); } }
    if (D.startViewTransition && !reduce) {
      var r = from ? from.getBoundingClientRect() : { left: innerWidth / 2, top: 0, width: 0, height: 0 };
      var x = r.left + r.width / 2, y = r.top + r.height / 2, rad = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      R.classList.add('ds-vt-theme');
      var vt = D.startViewTransition(once);
      if (vt.ready) vt.ready.then(function () { R.animate({ clipPath: ['circle(0px at ' + x + 'px ' + y + 'px)', 'circle(' + rad + 'px at ' + x + 'px ' + y + 'px)'] }, { duration: 600, easing: 'cubic-bezier(.65,0,.35,1)', pseudoElement: '::view-transition-new(root)' }); }, function () {});
      var end = function () { R.classList.remove('ds-vt-theme'); };
      ['finished'].forEach(function (k) { if (vt[k] && vt[k].then) vt[k].then(end, end); });
      ['ready', 'updateCallbackDone'].forEach(function (k) { if (vt[k] && vt[k].catch) vt[k].catch(function () {}); });
      setTimeout(once, 500);   /* if the browser never reaches a frame, the theme still changes */
      setTimeout(end, 1500);   /* and the class never outlives the transition */
    }
    else once();
  }
  D.addEventListener('click', function (e) { var b = e.target.closest('[data-ds-theme-toggle]'); if (b) setTheme(R.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', b); });
  function syncTheme() { var t = R.getAttribute('data-theme') || 'light'; logos(t); $$('[data-ds-theme-toggle]').forEach(function (b) { b.setAttribute('aria-pressed', String(t === 'dark')); b.setAttribute('aria-label', t === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'); }); }

  /* ---------- price chart engine ----------
     Markup: <figure class="ds-price-chart" data-ds-chart> with a JSON block {"prev": number|null, "ranges": {"1D": [[time,o,h,l,c], ...], ...}},
     [data-r="price|change|time"] readouts, .ds-price-chart-plot, .ds-price-chart-x, optional [data-ds-chart-range] and [data-ds-chart-type] chips groups.
     It redraws the same structure the server prints, so the first paint and the enhanced chart match. */
  function chart(fig) {
    var J; try { J = JSON.parse($('script[type="application/json"]', fig).textContent); } catch (e) { return; }
    var plot = $('.ds-price-chart-plot', fig), xl = $('.ds-price-chart-x', fig), svg = $('svg', plot), dots = $('.ds-price-chart-dots', plot);
    var rd = { price: $('[data-r="price"]', fig), change: $('[data-r="change"]', fig), time: $('[data-r="time"]', fig) };
    var CUR = fig.hasAttribute('data-cur') ? fig.getAttribute('data-cur') : '\u20b9';   /* the unit before a price: rupee by default, none for an index (data-cur="") */
    var ranges = J.ranges, range = fig.getAttribute('data-range') || Object.keys(ranges)[0], type = 'line', prev = J.prev, rows, view, base, idx = -1;
    /* hover layers, as on the old pages: the part of the chart after the pointer is dimmed, a crosshair (a faint band behind a candle), a point in the up or down
       colour that stands in for the end dot, a time pill at the bottom; candles also get a price line, a price chip on the right edge and an O H L C line. */
    var dim = D.createElement('div'), cross = D.createElement('div'), pt = D.createElement('div'), tip = D.createElement('div'), hl = D.createElement('div'), chip = D.createElement('div'), info = D.createElement('div');
    dim.className = 'ds-price-chart-dim'; cross.className = 'ds-price-chart-cross'; pt.className = 'ds-price-chart-point'; tip.className = 'ds-price-chart-tip';
    hl.className = 'ds-price-chart-hline'; chip.className = 'ds-price-chart-chip'; info.className = 'ds-price-chart-info';
    var layers = [dim, cross, hl, pt, chip, info, tip];
    layers.forEach(function (n) { n.hidden = true; n.setAttribute('aria-hidden', 'true'); plot.appendChild(n); });
    /* a page that shows the price above the chart names those elements, and the readout follows the pointer there too (the old pages' header) */
    var ext = { price: fig.getAttribute('data-ds-price') && D.querySelector(fig.getAttribute('data-ds-price')), change: fig.getAttribute('data-ds-change') && D.querySelector(fig.getAttribute('data-ds-change')) }, ext0 = null;
    plot.tabIndex = 0;

    function agg(r, n) { if (r.length <= n) return r; var out = [], size = r.length / n; for (var i = 0; i < n; i++) { var a = Math.floor(i * size), b = Math.max(a + 1, Math.floor((i + 1) * size)), s = r.slice(a, b), h = -Infinity, l = Infinity; s.forEach(function (x) { if (x[2] > h) h = x[2]; if (x[3] < l) l = x[3]; }); out.push([i === n - 1 ? s[s.length - 1][0] : s[0][0], s[0][1], h, l, s[s.length - 1][4]]); } return out; }
    /* up to n round price values inside [lo, hi], for the axis ticks and gridlines */
    function niceTicks(lo, hi, n) {
      var span = hi - lo; if (!(span > 0)) return [];
      var raw = span / (n + 1), mag = Math.pow(10, Math.floor(Math.log(raw) / Math.LN10)), f = raw / mag, step = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * mag, out = [];
      for (var v = Math.ceil(lo / step) * step; v <= hi + 1e-9 && out.length < n + 1; v += step) if (v > lo + span * .12 && v < hi - span * .12) out.push(Math.round(v * 100) / 100);
      return out.slice(0, n);
    }
    function tm(t) { var h = +t.slice(11, 13), m = t.slice(14, 16); return (h % 12 || 12) + ':' + m + ' ' + (h < 12 ? 'AM' : 'PM'); }
    var MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
    function dt(t) { return t.slice(8, 10) + ' ' + MON[+t.slice(5, 7) - 1]; }
    function dty(t) { return MON[+t.slice(5, 7) - 1] + " '" + t.slice(2, 4); }
    function lab(t) { return range === '1D' ? tm(t) : (range === '3Y' || range === '5Y' || range === 'ALL' || range === '1Y') ? dty(t) : dt(t); }
    function sign(v) { return (v >= 0 ? '+' : MINUS) + nf(Math.abs(v), 2); }
    function setRead(price, t) {
      var d = price - base, p = d / base * 100;
      if (rd.price) rd.price.textContent = CUR + nf(price, 2);
      if (rd.change) { rd.change.textContent = sign(d) + ' (' + sign(p) + '%)'; rd.change.classList.toggle('ds-change--up', d >= 0); rd.change.classList.toggle('ds-change--down', d < 0); }
      if (rd.time) rd.time.textContent = t;
      if (idx >= 0) {
        if (!ext0) ext0 = { price: ext.price && ext.price.textContent, change: ext.change && ext.change.textContent, up: ext.change && ext.change.classList.contains('ds-change--up') };
        if (ext.price) ext.price.textContent = CUR + nf(price, 2);
        if (ext.change) { ext.change.textContent = sign(d) + ' (' + sign(p) + '%)'; ext.change.classList.toggle('ds-change--up', d >= 0); ext.change.classList.toggle('ds-change--down', d < 0); }
      } else if (ext0) {
        if (ext.price) ext.price.textContent = ext0.price;
        if (ext.change) { ext.change.textContent = ext0.change; ext.change.classList.toggle('ds-change--up', ext0.up); ext.change.classList.toggle('ds-change--down', !ext0.up); }
        ext0 = null;
      }
      return { price: price, change: d, percent: p, time: t };
    }
    function draw(replay) {
      rows = ranges[range]; if (!rows || !rows.length) return;
      view = agg(rows, type === 'candle' ? 48 : 160);
      var n = view.length, last = view[n - 1][4], hasRef = range === '1D' && prev != null;
      base = hasRef ? prev : view[0][1];
      var hi = -Infinity, lo = Infinity; view.forEach(function (r) { if (r[2] > hi) hi = r[2]; if (r[3] < lo) lo = r[3]; });
      var top = hasRef ? Math.max(hi, prev) : hi, bot = hasRef ? Math.min(lo, prev) : lo, span = (top - bot) || 1;
      var Y = function (v) { return 12 + (top - v) / span * 76; };
      var day = range === '1D';   /* 1D runs on the session clock, 9:15 to 15:30, so a part-day line stops where the trading stopped */
      function mins(t) { return +t.slice(11, 13) * 60 + +t.slice(14, 16); }
      var X = function (i) { if (day) return Math.max(0, Math.min(100, (mins(view[i][0]) - 555) / 375 * 100)); return type === 'candle' ? (i + .5) / n * 100 : (n === 1 ? 50 : i / (n - 1) * 100); };
      var s = '';
      var ticks = niceTicks(bot, top, 2);
      ticks.forEach(function (v) { s += '<line class="ds-price-chart-grid" x1="0" x2="100" y1="' + Y(v).toFixed(2) + '" y2="' + Y(v).toFixed(2) + '"/>'; });
      if (hasRef) s += '<line class="ds-price-chart-ref" x1="0" x2="100" y1="' + Y(prev).toFixed(2) + '" y2="' + Y(prev).toFixed(2) + '"/>';
      if (type === 'line') {
        var P = view.map(function (r, i) { return [X(i), Y(r[4])]; });
        if (day && hasRef && (P[0][0] > .5 || Math.abs(view[0][4] - prev) > .005)) P.unshift([0, Y(prev)]);   /* the day's line starts on the previous close (a gap open draws the step), as on the old pages */
        s += '<polyline class="ds-price-chart-line" points="' + P.map(function (q) { return q[0].toFixed(2) + ',' + q[1].toFixed(2); }).join(' ') + '"/>';
        dots.style.setProperty('--area', 'polygon(' + P[0][0].toFixed(2) + '% 100%,' + P.map(function (q) { return q[0].toFixed(2) + '% ' + q[1].toFixed(2) + '%'; }).join(',') + ',' + P[P.length - 1][0].toFixed(2) + '% 100%)'); dots.hidden = false;
      } else {
        var w = 100 / n * .5; dots.hidden = true;
        view.forEach(function (r, i) { var d = r[4] >= r[1] ? '' : '--down', cx = X(i), y1 = Y(Math.max(r[1], r[4])), y2 = Y(Math.min(r[1], r[4]));
          s += '<line class="ds-price-chart-wick ds-price-chart-wick' + d + '" style="--d:' + Math.min(i * 7, 700) + 'ms" x1="' + cx.toFixed(2) + '" x2="' + cx.toFixed(2) + '" y1="' + Y(r[2]).toFixed(2) + '" y2="' + Y(r[3]).toFixed(2) + '"/><rect class="ds-price-chart-body ds-price-chart-body' + d + '" style="--d:' + Math.min(i * 7, 700) + 'ms" x="' + (cx - w / 2).toFixed(2) + '" y="' + y1.toFixed(2) + '" width="' + w.toFixed(2) + '" height="' + Math.max(y2 - y1, .6).toFixed(2) + '"/>'; });
      }
      svg.innerHTML = s; svg.classList.toggle('is-candle', type === 'candle');
      $$('.ds-price-chart-tag, .ds-price-chart-tick, .ds-price-chart-mark', plot).forEach(function (t) { t.parentNode.removeChild(t); });
      var ih = 0, il = 0; view.forEach(function (r, i) { if (r[2] > view[ih][2]) ih = i; if (r[3] < view[il][3]) il = i; });
      function mark(cls, x, y) { var m = D.createElement('span'); m.className = 'ds-price-chart-mark' + (cls ? ' ds-price-chart-mark--' + cls : ''); m.style.setProperty('--x', x.toFixed(2) + '%'); m.style.setProperty('--y', y.toFixed(2) + '%'); plot.appendChild(m); }
      function tag(cls, html, x, y) { var t = D.createElement('span'); t.className = 'ds-price-chart-tag ds-price-chart-tag--' + cls; t.innerHTML = html; if (x != null) t.style.setProperty('--x', x.toFixed(1) + '%'); t.style.setProperty('--y', y.toFixed(1) + '%'); plot.appendChild(t); }
      tag('high', 'High <b>' + CUR + nf(hi, 2) + '</b>', X(ih), Y(hi)); tag('low', 'Low <b>' + CUR + nf(lo, 2) + '</b>', X(il), Y(lo));
      mark('', X(ih), Y(hi)); mark('', X(il), Y(lo));
      if (type === 'line') mark('end', X(n - 1), Y(last));
      ticks.forEach(function (v) { if (hasRef && Math.abs(Y(v) - Y(prev)) < 12) return; var t = D.createElement('span'); t.className = 'ds-price-chart-tick'; t.textContent = nf(v, 0); t.style.setProperty('--y', Y(v).toFixed(1) + '%'); plot.appendChild(t); });
      if (hasRef) tag('ref', 'Prev close <b>' + nf(prev, 2) + '</b>', null, Y(prev));
      xl.classList.toggle('ds-price-chart-x--day', day);
      if (day) xl.innerHTML = ['9:15 AM', '10:45 AM', '12:15 PM', '1:45 PM', '3:30 PM'].map(function (t, k) { return '<span style="--x:' + [0, 24, 48, 72, 100][k] + '%">' + t + '</span>'; }).join('');
      else xl.innerHTML = '<span>' + lab(view[0][0]) + '</span><span>' + lab(view[Math.floor(n / 2)][0]) + '</span><span>' + lab(view[n - 1][0]) + '</span>';
      fig.classList.toggle('ds-price-chart--down', last < base);
      fig.setAttribute('data-range', range); fig.setAttribute('data-type', type);
      plot.setAttribute('aria-label', 'Price, ' + range + ', ' + (type === 'candle' ? 'candles' : 'line') + ': first ' + nf(view[0][1], 2) + ', high ' + nf(hi, 2) + ', low ' + nf(lo, 2) + ', last ' + nf(last, 2));
      plot.setAttribute('role', 'img');
      hide(); setRead(last, range);
      plot._geo = { X: X, Y: Y };
      if (replay && !reduce) { fig.setAttribute('data-replay', ''); fig.classList.remove('is-in'); void fig.offsetWidth; fig.classList.add('is-in'); }
    }
    function hide() { layers.forEach(function (n) { n.hidden = true; }); fig.classList.remove('is-hover'); idx = -1; if (view) setRead(view[view.length - 1][4], range); }
    function show(i) {
      if (!view || !view.length || isNaN(i)) return;
      var n = view.length; i = Math.max(0, Math.min(n - 1, i)); idx = i;
      var r = view[i], g = plot._geo, x = g.X(i), y = g.Y(r[4]), cd = type === 'candle', up = r[4] >= base;
      var when = range === '1D' ? tm(r[0]) : dt(r[0]) + ' ' + r[0].slice(0, 4);
      function at2(el, vars) { for (var k in vars) el.style.setProperty(k, vars[k]); el.hidden = false; }
      fig.classList.add('is-hover');
      cross.classList.toggle('ds-price-chart-cross--band', cd); cross.style.setProperty('--bw', (100 / n * .5).toFixed(2));
      at2(cross, { '--x': x.toFixed(2) + '%' });
      if (!cd) { at2(dim, { '--x': x.toFixed(2) + '%' }); pt.classList.toggle('ds-price-chart-point--down', !up); at2(pt, { '--x': x.toFixed(2) + '%', '--y': y.toFixed(2) + '%' }); hl.hidden = chip.hidden = info.hidden = true; }
      else {
        dim.hidden = pt.hidden = true; at2(hl, { '--y': y.toFixed(2) + '%' });
        chip.textContent = nf(r[4], 2); at2(chip, { '--y': y.toFixed(2) + '%' });
        info.innerHTML = '<span>O <b>' + nf(r[1], 2) + '</b></span> <span>H <b>' + nf(r[2], 2) + '</b></span> <span>L <b>' + nf(r[3], 2) + '</b></span> <span>C <b>' + nf(r[4], 2) + '</b></span>'; info.hidden = false;
      }
      tip.textContent = when; at2(tip, { '--x': x.toFixed(2) + '%' });
      emit(fig, 'ds:hover', setRead(r[4], when));
    }
    function at(e) { var b = plot.getBoundingClientRect(); if (!b.width) return 0; var f = (e.clientX - b.left) / b.width, n = view.length; if (range === '1D') { var best = 0, bd = 1e9; for (var k = 0; k < n; k++) { var dd = Math.abs(plot._geo.X(k) / 100 - f); if (dd < bd) { bd = dd; best = k; } } return best; } return type === 'candle' ? Math.floor(f * n) : Math.round(f * (n - 1)); }
    plot.addEventListener('pointermove', function (e) { show(at(e)); });
    plot.addEventListener('pointerdown', function (e) { show(at(e)); });
    plot.addEventListener('pointerleave', hide);
    plot.addEventListener('blur', hide);
    plot.addEventListener('keydown', function (e) {
      var k = e.key; if (k !== 'ArrowLeft' && k !== 'ArrowRight' && k !== 'Home' && k !== 'End' && k !== 'Escape') return;
      e.preventDefault(); if (k === 'Escape') return hide();
      show(k === 'Home' ? 0 : k === 'End' ? view.length - 1 : (idx < 0 ? view.length - 1 : idx) + (k === 'ArrowRight' ? 1 : -1));
    });
    var orig = null;   /* a page can rescale the whole series (gold: another purity or weight): fire ds:scale on the chart with the factor against the series as printed */
    fig.addEventListener('ds:scale', function (e) {
      var f = Number(e.detail); if (!(f > 0)) return;
      if (!orig) orig = JSON.parse(JSON.stringify(ranges));
      Object.keys(orig).forEach(function (k) { ranges[k] = orig[k].map(function (r) { return [r[0], r[1] * f, r[2] * f, r[3] * f, r[4] * f]; }); });
      draw(true);
    });
    fig.addEventListener('ds:change', function (e) {
      var g = e.target, v = e.detail && e.detail.value;
      if (g.hasAttribute('data-ds-chart-range') && ranges[v]) { range = v; draw(true); }
      else if (g.hasAttribute('data-ds-chart-type') && (v === 'line' || v === 'candle')) { type = v; draw(true); }
    });
    draw(false);
  }

  /* ---------- info marker: hover and keyboard focus work in CSS; a tap toggles .is-open; the tip is kept inside the screen ---------- */
  function placeTip(box) {
    var tip = $('.ds-info-tip', box); if (!tip) return;
    box.removeAttribute('data-pos'); tip.style.removeProperty('--tx');
    tip.style.display = 'block';   /* a closed tip is display:none: show it for a moment to measure where it would land */
    var r = tip.getBoundingClientRect(), vw = D.documentElement.clientWidth, dx = 0;
    tip.style.removeProperty('display');
    if (r.left < 8) dx = 8 - r.left; else if (r.right > vw - 8) dx = vw - 8 - r.right;
    if (dx) tip.style.setProperty('--tx', Math.round(dx) + 'px');
    if (r.top < 8) box.setAttribute('data-pos', 'below');
  }
  function closeTips(except) { $$('.ds-info.is-open').forEach(function (b) { if (b !== except) b.classList.remove('is-open'); }); }
  D.addEventListener('click', function (e) {
    var btn = e.target.closest('.ds-info>button'), box = btn && btn.parentNode;
    closeTips(box);
    if (box) { var on = !box.classList.contains('is-open'); if (on) placeTip(box); box.classList.toggle('is-open', on); btn.setAttribute('aria-expanded', String(on)); }
  });
  D.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closeTips(); $$('.ds-info>button[aria-expanded="true"]').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); }); } });
  D.addEventListener('mouseover', function (e) { var b = e.target.closest('.ds-info'); if (b) placeTip(b); });
  D.addEventListener('focusin', function (e) { var b = e.target.closest && e.target.closest('.ds-info'); if (b) placeTip(b); });
  D.addEventListener('focusin', function (e) { var b = e.target.closest('.ds-info'); if (b) placeTip(b); });

  /* ---------- price tick: a changed number flashes up or down once. DS.tick(el, "1,346.20") or a button with data-ds-set="#id" data-value="..." ---------- */
  function num(t) { var n = parseFloat(String(t).replace(/[^0-9.\-]/g, '')); return isNaN(n) ? null : n; }
  function tick(el, text) {
    var a = num(el.textContent), b = num(text); el.textContent = text;
    if (a === null || b === null || a === b) return;
    el.classList.remove('is-tick-up', 'is-tick-down'); void el.offsetWidth;
    el.classList.add(b > a ? 'is-tick-up' : 'is-tick-down');
    emit(el, 'ds:tick', { from: a, to: b });
    var lab = el.getAttribute('data-ds-announce'); if (lab && window.DS.announce) window.DS.announce(lab + ' ' + text + ', ' + (b > a ? 'up' : 'down') + ' ' + nf(Math.abs(b - a), 2));
  }
  window.DS = window.DS || {}; window.DS.tick = tick;
  D.addEventListener('animationend', function (e) { if (e.target.classList) e.target.classList.remove('is-tick-up', 'is-tick-down'); });
  D.addEventListener('click', function (e) {
    var s = e.target.closest('[data-ds-set]'), t = s && D.querySelector(s.getAttribute('data-ds-set'));
    if (t) tick(t, s.getAttribute('data-value'));
  });

  /* ---------- back to top: shows after the page is scrolled one screen ---------- */
  function initTop() {
    var b = $('[data-ds-top]'); if (!b) return;
    function upd() { b.classList.toggle('is-on', (window.pageYOffset || D.documentElement.scrollTop) > window.innerHeight); }
    window.addEventListener('scroll', upd, { passive: true }); upd();
  }

  /* ---------- toast: DS.toast("Link copied"); [data-ds-copy] copies the page address (or its value) and says so ---------- */
  var toastEl, toastT;
  function toast(msg) {
    if (!toastEl) { toastEl = D.createElement('div'); toastEl.className = 'ds-toast'; toastEl.setAttribute('role', 'status'); D.body.appendChild(toastEl); }
    clearTimeout(toastT); toastEl.classList.remove('is-on'); toastEl.textContent = '';
    setTimeout(function () { toastEl.textContent = msg; toastEl.classList.add('is-on'); }, 60);   /* text set after the region exists, so screen readers announce it */
    toastT = setTimeout(function () { toastEl.classList.remove('is-on'); }, 3200);
  }
  window.DS.toast = toast;
  function copyText(t) {
    if (navigator.clipboard && navigator.clipboard.writeText) return navigator.clipboard.writeText(t);
    return new Promise(function (ok, no) { var a = D.createElement('textarea'); a.value = t; a.setAttribute('readonly', ''); a.style.position = 'fixed'; a.style.opacity = '0'; D.body.appendChild(a); a.select(); var r = false; try { r = D.execCommand('copy'); } catch (e) {} a.remove(); r ? ok() : no(); });
  }
  D.addEventListener('click', function (e) {
    var b = e.target.closest('[data-ds-copy]'); if (!b) return;
    var u = b.getAttribute('data-ds-copy') || location.href;
    if (b.hasAttribute('data-ds-share') && navigator.share) { navigator.share({ title: D.title, url: u }).catch(function () {}); return; }   /* Share button: the device's share sheet; where there is none, the link is copied */
    copyText(u).then(function () { toast(b.getAttribute('data-toast') || 'Link copied'); }, function () { toast("Couldn't copy the link"); });
  });

  /* ---------- clamp: "Read more" opens a 3-line paragraph; the button hides when the text already fits ---------- */
  function measureClamp(c) { var p = $('p', c); if (!p || c.classList.contains('is-open')) return; c.classList.toggle('is-short', p.scrollHeight <= p.clientHeight + 1); }
  function initClamp() {
    $$('.ds-clamp').forEach(function (c) {
      measureClamp(c);
      if (window.ResizeObserver) new ResizeObserver(function () { measureClamp(c); }).observe(c);
    });
    if (D.fonts && D.fonts.ready) D.fonts.ready.then(function () { $$('.ds-clamp').forEach(measureClamp); });
  }
  D.addEventListener('click', function (e) {
    var b = e.target.closest('.ds-clamp>button'); if (!b) return;
    var c = b.parentNode, on = !c.classList.contains('is-open');
    c.classList.toggle('is-open', on); b.setAttribute('aria-expanded', String(on)); b.textContent = on ? (b.getAttribute('data-less') || 'Read less') : (b.getAttribute('data-more') || 'Read more');
  });

  /* ---------- search results: arrows, Enter, Escape, clear, "/" and Cmd/Ctrl+K. Add data-ds-filter on the list to filter its rows by what is typed; otherwise fill the list yourself on "ds:search" ---------- */
  var sid = 0;
  function sparts(box) { return { input: $('input', box), list: $('.ds-search-results', box) }; }
  function sopts(list) { return $$('[role="option"]:not([hidden])', list); }
  function sopen(box, on) { var s = sparts(box); if (!s.list) return; s.list.hidden = !on; s.input.setAttribute('aria-expanded', String(on)); if (!on) sactive(box, -1); }
  function sactive(box, i) {
    var s = sparts(box), o = sopts(s.list);
    $$('[role="option"]', s.list).forEach(function (x) { x.setAttribute('aria-selected', 'false'); });
    if (o[i]) { o[i].setAttribute('aria-selected', 'true'); s.input.setAttribute('aria-activedescendant', o[i].id); o[i].scrollIntoView({ block: 'nearest' }); } else s.input.removeAttribute('aria-activedescendant');
  }
  function sfilter(box) {
    var s = sparts(box), q = s.input.value.trim().toLowerCase(), any = 0, empty = $('[data-ds-empty]', s.list);
    if (s.list.hasAttribute('data-ds-filter')) {
      $$('[role="option"]', s.list).forEach(function (li) { var show = !q || li.textContent.toLowerCase().indexOf(q) > -1; li.hidden = !show; if (show) any++; });
      if (empty) empty.hidden = !(q && !any);
    }
    sopen(box, !!q); sactive(box, -1);
    emit(box, 'ds:search', { query: s.input.value.trim() });
  }
  function initSearch() {
    $$('.ds-search-results [role="option"]').forEach(function (li) { if (!li.id) li.id = 'ds-opt-' + (++sid); });
    $$('.ds-search>input').forEach(function (inp) { inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-autocomplete', 'list'); if (inp.parentNode.querySelector('.ds-search-results')) inp.setAttribute('aria-expanded', 'false'); });
  }
  D.addEventListener('input', function (e) { var inp = e.target.closest && e.target.closest('.ds-search>input'); if (inp && inp.parentNode.querySelector('.ds-search-results')) sfilter(inp.parentNode); });
  D.addEventListener('click', function (e) {
    var cl = e.target.closest('.ds-search>button');
    if (cl) { var box = cl.parentNode, inp = $('input', box); inp.value = ''; inp.focus(); if ($('.ds-search-results', box)) sfilter(box); return; }
    $$('.ds-search').forEach(function (b) { if (!b.contains(e.target) && $('.ds-search-results', b)) sopen(b, false); });
  });
  D.addEventListener('keydown', function (e) {
    var inp = e.target.closest && e.target.closest('.ds-search>input');
    if (inp && inp.parentNode.querySelector('.ds-search-results')) {
      var box = inp.parentNode, s = sparts(box), o = sopts(s.list), cur = o.findIndex(function (x) { return x.getAttribute('aria-selected') === 'true'; });
      if (e.key === 'ArrowDown') { e.preventDefault(); if (s.list.hidden && inp.value.trim()) sopen(box, true); sactive(box, o.length ? (cur + 1) % o.length : -1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); sactive(box, o.length ? (cur - 1 + o.length) % o.length : -1); }
      else if (e.key === 'Enter' && cur > -1) { e.preventDefault(); var a = $('a', o[cur]); if (a) a.click(); }
      else if (e.key === 'Escape' && !s.list.hidden) { e.preventDefault(); sopen(box, false); }
      return;
    }
    var typing = e.target.matches && e.target.matches('input,textarea,select,[contenteditable]');
    if ((e.key === '/' && !typing && !e.metaKey && !e.ctrlKey) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k')) { var f = $('.ds-search>input'); if (f) { e.preventDefault(); f.focus(); } }
  });

  /* ---------- tab panels: hide the panels that are not selected (the markup shows all of them, so no-script readers and crawlers get every list) ---------- */
  function initTabPanels() {
    $$('.ds-tabs[role="tablist"]').forEach(function (bar) {
      $$('[role="tab"]', bar).forEach(function (t) { var id = t.getAttribute('aria-controls'), p = id && D.getElementById(id); if (p) p.hidden = t.getAttribute('aria-selected') !== 'true'; });
      var want = location.hash.slice(1);
      if (want) $$('[role="tab"]', bar).forEach(function (t) { var p = D.getElementById(t.getAttribute('aria-controls') || ''); if (p && p.getAttribute('data-hash') === want) selectTab(t, false, true); });
    });
  }

  /* ---------- price mirror: [data-ds-mirror="#price"] always shows the text of #price (mini price, bottom bar) ---------- */
  function initMirror() {
    $$('[data-ds-mirror]').forEach(function (m) {
      var src = D.querySelector(m.getAttribute('data-ds-mirror')); if (!src) return;
      function copy() { m.textContent = src.textContent; }
      copy(); if (window.MutationObserver) new MutationObserver(copy).observe(src, { childList: true, characterData: true, subtree: true });
    });
  }

  /* ---------- section bar: slides in under the header once the watched element (the page tabs) reaches it. Marks the section in view and keeps it centred in the row,
     shows arrows when the row overflows, runs the page switcher menu, and copies the price and change from the page ---------- */
  function initSecbar() {
    $$('.ds-secbar').forEach(function (bar) {
      var watch = bar.getAttribute('data-ds-watch') && D.querySelector(bar.getAttribute('data-ds-watch'));
      var list = $('.ds-secbar-list', bar), arrows = $$('.ds-secbar-arrow', bar), pg = $('.ds-secbar-pg', bar), menu = $('.ds-secbar-menu', bar);
      if (!list) {   /* a bar of page tabs (the market lists): no section list, so only the slide-in */
        var show = function () { if (watch) bar.classList.toggle('is-on', watch.getBoundingClientRect().top <= (parseFloat(getComputedStyle(bar).top) || 0)); };
        window.addEventListener('scroll', show, { passive: true }); window.addEventListener('resize', show); show(); bar.__upd = show;
        return;
      }
      var links = $$('a[href^="#"]', list).filter(function (a) { return a.getAttribute('href').length > 1 && D.getElementById(a.getAttribute('href').slice(1)); });
      var cur = -1;
      function edges() {
        var l = list.scrollLeft > 4, r = list.scrollLeft + list.clientWidth < list.scrollWidth - 4;
        list.classList.toggle('fl', l); list.classList.toggle('fr', r);
        arrows.forEach(function (b) { b.hidden = b.getAttribute('data-dir') === '-1' ? !l : !r; });
      }
      function upd() {
        var top = parseFloat(getComputedStyle(bar).top) || 0, y = top + bar.offsetHeight + 40;
        if (watch) bar.classList.toggle('is-on', watch.getBoundingClientRect().top <= top);
        var a = 0; links.forEach(function (l, i) { if (D.getElementById(l.getAttribute('href').slice(1)).getBoundingClientRect().top <= y) a = i; });
        if (a !== cur && links.length) {
          cur = a;
          links.forEach(function (l, i) { l.classList.toggle('is-on', i === a); if (i === a) l.setAttribute('aria-current', 'true'); else l.removeAttribute('aria-current'); });
          var l = links[a];
          if (list.scrollWidth > list.clientWidth) list.scrollTo({ left: l.offsetLeft - list.clientWidth / 2 + l.offsetWidth / 2, behavior: reduce ? 'auto' : 'smooth' });
        }
        edges();
      }
      arrows.forEach(function (b) { b.addEventListener('click', function () { list.scrollBy({ left: +b.getAttribute('data-dir') * list.clientWidth * .6, behavior: reduce ? 'auto' : 'smooth' }); }); });
      list.addEventListener('scroll', edges, { passive: true });
      window.addEventListener('scroll', upd, { passive: true }); window.addEventListener('resize', upd);
      if (pg && menu) {
        var shut = function () { menu.hidden = true; pg.setAttribute('aria-expanded', 'false'); };
        pg.addEventListener('click', function (e) { e.stopPropagation(); var o = menu.hidden; menu.hidden = !o; pg.setAttribute('aria-expanded', String(o)); });
        D.addEventListener('click', function (e) { if (!menu.hidden && !menu.contains(e.target)) shut(); });
        D.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !menu.hidden) { shut(); pg.focus(); } });
      }
      /* the change next to the price: text and up/down colour follow the page's own */
      var chg = $('.ds-secbar-id>.ds-change', bar), src = chg && D.querySelector(chg.getAttribute('data-ds-mirror-change'));
      if (src) {
        var cp = function () { chg.textContent = src.textContent; chg.className = src.className.replace(/ds-change--plain/, '').trim() + ' ds-change--plain'; };
        cp(); if (window.MutationObserver) new MutationObserver(cp).observe(src, { childList: true, characterData: true, subtree: true, attributes: true });
      }
      upd(); bar.__upd = upd;
    });
  }


  /* a scrolling pill list opens with the current page's pill in view */
  $$('.ds-link-list--scroll>[aria-current]').forEach(function (a) { var n = a.parentNode, d = a.getBoundingClientRect().right - n.getBoundingClientRect().right; if (d > 0) n.scrollLeft += d + 24; });

  /* ---------- chip filter: <div class="ds-chips" data-ds-chipfilter="#list"> chips with data-value; rows in #list carry data-filter="value" (or "a b"); "all" shows everything.
     A [data-ds-filter-group] with no visible row hides; [data-ds-empty] shows when nothing matches. A <select data-ds-chipfilter> does the same with its chosen value ---------- */
  function chipFilter(g, v) {
    var box = D.querySelector(g.getAttribute('data-ds-chipfilter')); if (!box) return;
    var n = 0;
    $$('[data-filter]', box).forEach(function (r) { var show = v === 'all' || (' ' + r.getAttribute('data-filter') + ' ').indexOf(' ' + v + ' ') > -1; r.hidden = !show; if (show) n++; });
    $$('[data-ds-filter-group]', box).forEach(function (grp) { grp.hidden = !$('[data-filter]:not([hidden])', grp); });
    var em = $('[data-ds-empty]', box.parentNode); if (em) em.hidden = n > 0;
  }
  D.addEventListener('ds:change', function (e) {
    var g = e.target.closest && e.target.closest('[data-ds-chipfilter]'); if (!g) return;
    var on = $('[aria-pressed="true"]', g); chipFilter(g, on && on.getAttribute('data-value') || 'all');
  });
  D.addEventListener('change', function (e) { if (e.target.matches && e.target.matches('select[data-ds-chipfilter]')) chipFilter(e.target, e.target.value); });

  /* ---------- sortable table: <table data-ds-sort>; header cells th[aria-sort] hold a button[data-key]; rows carry data-<key> values. A number column sorts high to low on the
     first click, a text column (names) A to Z; a second click flips it. In a See more card that is still closed, the first rows after the sort are the ones shown ---------- */
  D.addEventListener('click', function (e) {
    var b = e.target.closest('th[aria-sort]>button[data-key]'); if (!b) return;
    var t = b.closest('table'), th = b.parentNode, k = b.getAttribute('data-key'), body = $('tbody', t), rows = $$('tr', body), cur = th.getAttribute('aria-sort');
    var txt = rows.length && isNaN(parseFloat(rows[0].getAttribute('data-' + k))), asc = txt ? cur !== 'ascending' : cur === 'descending';
    $$('th[aria-sort]', t).forEach(function (h) { h.setAttribute('aria-sort', 'none'); });
    th.setAttribute('aria-sort', asc ? 'ascending' : 'descending');
    rows.sort(function (a, c) { var x = a.getAttribute('data-' + k), y = c.getAttribute('data-' + k), d = txt ? x.localeCompare(y) : parseFloat(x) - parseFloat(y); return asc ? d : -d; }).forEach(function (r) { body.appendChild(r); });
    var mb = t.closest('[data-ds-more]');
    if (mb && !mb.hasAttribute('data-ds-more-open') && $('[data-ds-more-btn]', mb) && !$('[data-ds-more-btn]', mb).hidden) { var n = parseInt(mb.getAttribute('data-ds-more'), 10) || 4; rows.forEach(function (r, i) { r.hidden = i >= n; }); }
  });

  /* ---------- row links: in <table data-ds-rowlink> a click anywhere on a row opens the row's first link (the name), as a tap on a list row does in the app.
     The name stays a real link for keyboards, screen readers and crawlers; a click on another link or button in the row does its own job ---------- */
  D.addEventListener('click', function (e) {
    var tr = e.target.closest && e.target.closest('table[data-ds-rowlink] tbody tr'); if (!tr || e.target.closest('a,button') || (window.getSelection && String(window.getSelection()))) return;
    var a = $('a[href]', tr); if (!a) return;
    if (e.metaKey || e.ctrlKey) window.open(a.href, '_blank', 'noopener'); else location.href = a.href;
  });

  /* ---------- collapsible rows: [data-ds-collapse] hides its [data-far] rows until the button [data-ds-expand-btn] is pressed (data-more / data-less hold its two labels) ---------- */
  function initCollapse() {
    $$('[data-ds-collapse]').forEach(function (box) {
      var btn = $('[data-ds-expand-btn]', box.parentNode); if (!btn) return;
      box.setAttribute('data-collapsed', ''); btn.setAttribute('aria-expanded', 'false');
      btn.addEventListener('click', function () {
        var open = box.hasAttribute('data-collapsed');
        if (open) box.removeAttribute('data-collapsed'); else box.setAttribute('data-collapsed', '');
        btn.setAttribute('aria-expanded', String(open)); btn.firstChild.nodeValue = btn.getAttribute(open ? 'data-less' : 'data-more');
      });
    });
  }

  /* ---------- chip rows wider than their box fade at the edge that still has chips (classes fl / fr, as on the section bar) ---------- */
  function initChipFade() {
    $$('.ds-chips, .ds-tabs').forEach(function (c) {
      function edges() { var w = c.scrollWidth > c.clientWidth + 2; c.classList.toggle('fl', w && c.scrollLeft > 4); c.classList.toggle('fr', w && c.scrollLeft + c.clientWidth < c.scrollWidth - 4); }
      c.addEventListener('scroll', edges, { passive: true }); window.addEventListener('resize', edges); edges();
    });
  }
  /* ---------- globe (component globe): world markets on a canvas globe, orthographic, no library. Data in its <script type="application/json">:
     { dots:[lat*10, lon*10, ...], mk:[{la, lo, up, rg, city, lead, n, pc, ct, v, ch, o, h, l, pv}], start:[lat, lon], sel, reg:{region:[lat, lon]} }.
     Flat look: a faint disc and hairline rim, land dots that dim toward the edge and on today's night side (real sun position; markets there are closed).
     Markers grow with the size of the move; the selected market gets a label and a dashed arc to India (the "global cue"). Drag turns it (touch turns sideways
     only, so the page still scrolls) with a short glide; a tap selects a market; [data-ds-globe-chips] names the region chips that filter it, and the
     region rows press those chips; a table row tr[data-globe="n"] selects market n. Turns slowly only while on screen; still under reduced motion. ---------- */
  function globe(box) {
    var cv = $('canvas', box), G; try { G = JSON.parse($('script[type="application/json"]', box).textContent); } catch (e) { return; }
    if (!cv || !cv.getContext) return;
    var MK = G.mk, ctx = cv.getContext('2d'), dpr = Math.min(2, window.devicePixelRatio || 1), rad = Math.PI / 180, HOME = [19.08, 72.88];
    var W = 0, Rr = 0, lat0 = G.start[0], lon0 = G.start[1], tLat = null, tLon = null, sel = G.sel, hov = -1, reg = 'all';
    var col = {}, dark = false, run = false, vis = false, last = 0, idle = 0, drag = null, vel = 0, intro = reduce ? -1 : 0, fam = 'sans-serif';
    var chips = box.getAttribute('data-ds-globe-chips') && D.querySelector(box.getAttribute('data-ds-globe-chips')), regs = $$('.ds-globe-regions>button', box);
    var F = {}; $$('[data-g]', box).forEach(function (n) { F[n.getAttribute('data-g')] = n; });
    function vec(la, lo) { la *= rad; lo *= rad; return [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)]; }
    var N = G.dots.length / 2, DX = new Float32Array(N), DY = new Float32Array(N), DZ = new Float32Array(N), DL = new Float32Array(N), i, j;
    for (i = 0; i < N; i++) { var v = vec(G.dots[2 * i] / 10, G.dots[2 * i + 1] / 10); DX[i] = v[0]; DY[i] = v[1]; DZ[i] = v[2]; }
    MK.forEach(function (m) { m.u = vec(m.la, m.lo); m.r = 3.5 + Math.min(3, Math.abs(parseFloat(m.pc.replace(MINUS, '-'))) * 1.3); });
    var HV = vec(HOME[0], HOME[1]);
    function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
    function wrap(d) { return ((d % 360) + 540) % 360 - 180; }
    function daylight() {   /* subsolar point from the date and UTC time, to about a degree */
      var d = new Date(), y0 = Date.UTC(d.getUTCFullYear(), 0, 0), n = (Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - y0) / 864e5;
      var s = vec(-23.44 * Math.cos(2 * Math.PI / 365 * (n + 10)), (12 - d.getUTCHours() - d.getUTCMinutes() / 60) * 15);
      for (i = 0; i < N; i++) DL[i] = .3 + .7 * clamp((DX[i] * s[0] + DY[i] * s[1] + DZ[i] * s[2] + .1) / .3, 0, 1);
      MK.forEach(function (m) { m.day = m.u[0] * s[0] + m.u[1] * s[1] + m.u[2] * s[2] > 0; });
    }
    var probe = D.createElement('canvas').getContext('2d');
    function rgb(c) { probe.fillStyle = '#888'; probe.fillStyle = c; var h = probe.fillStyle; if (h[0] === '#') return [parseInt(h.substr(1, 2), 16), parseInt(h.substr(3, 2), 16), parseInt(h.substr(5, 2), 16)]; var m = h.match(/[\d.]+/g); return m ? m.slice(0, 3).map(Number) : [136, 136, 136]; }
    function rgba(c, a) { return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + a + ')'; }
    function colors() {   /* the theme's tokens, read again when the theme changes */
      var c = getComputedStyle(box);
      ['--text-primary', '--bg-surface', '--change-up', '--change-down', '--bg-brand-default'].forEach(function (k) { col[k] = rgb(c.getPropertyValue(k).trim() || '#888'); });
      var b = col['--bg-surface']; dark = (b[0] * 299 + b[1] * 587 + b[2] * 114) / 1000 < 128; fam = c.fontFamily || fam;
    }
    function size() { var w = Math.round(cv.clientWidth); if (!w) return false; if (w !== W) { W = w; cv.width = Math.round(w * dpr); cv.height = Math.round(w * dpr); } Rr = W / 2 - 12; return true; }
    var cl, sl, ca, sa;
    function setRot() { cl = Math.cos(lon0 * rad); sl = Math.sin(lon0 * rad); ca = Math.cos(lat0 * rad); sa = Math.sin(lat0 * rad); }
    function rot(x, y, z) { var x1 = x * cl + y * sl, y1 = -x * sl + y * cl; return [x1 * ca + z * sa, y1, -x1 * sa + z * ca]; }   /* [depth, right, up] */
    function scr(q, k, h) { h = h || 1; return [W / 2 + k * Rr * h * q[1], W / 2 - k * Rr * h * q[2]]; }
    function pill(x, y, w, h) { ctx.beginPath(); if (ctx.roundRect) ctx.roundRect(x, y, w, h, h / 2); else ctx.rect(x, y, w, h); }
    function draw(t) {
      if (!W) return;
      setRot(); var c = W / 2, k = 1, al = 1, q, p;
      if (intro > 0) { var e = clamp((t - intro) / 900, 0, 1); e = 1 - Math.pow(1 - e, 3); k = .9 + .1 * e; al = e; if (e >= 1) intro = -1; }
      var r = Rr * k;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, W); ctx.globalAlpha = al;
      ctx.beginPath(); ctx.arc(c, c, r, 0, 7); ctx.fillStyle = rgba(col['--text-primary'], dark ? .025 : .02); ctx.fill();
      var B = [new Path2D(), new Path2D(), new Path2D(), new Path2D(), new Path2D(), new Path2D()];
      for (i = 0; i < N; i++) {
        q = rot(DX[i], DY[i], DZ[i]); if (q[0] <= 0) continue; p = scr(q, k);
        var b = clamp(Math.floor((.45 + .55 * q[0]) * DL[i] * 6), 0, 5), s = 1 + .4 * q[0];
        B[b].moveTo(p[0] + s, p[1]); B[b].arc(p[0], p[1], s, 0, 7);
      }
      for (j = 0; j < 6; j++) { ctx.fillStyle = rgba(col['--text-primary'], (dark ? .08 : .1) + j * (dark ? .07 : .075)); ctx.fill(B[j]); }
      ctx.beginPath(); ctx.arc(c, c, r, 0, 7); ctx.strokeStyle = rgba(col['--text-primary'], dark ? .08 : .1); ctx.lineWidth = 1; ctx.stroke();
      var ph = reduce ? 0 : (t % 2400) / 2400, S = MK[sel];
      if (S && S.ct.indexOf('India') !== 0) {   /* the global cue: an arc from the selected market to India */
        var a0 = S.u, a1 = HV, om = Math.acos(clamp(a0[0] * a1[0] + a0[1] * a1[1] + a0[2] * a1[2], -1, 1)), so = Math.sin(om) || 1, pts = [];
        for (var u = 0; u <= 1.0001; u += 1 / 48) { var f0 = Math.sin((1 - u) * om) / so, f1 = Math.sin(u * om) / so, hh = 1 + .22 * Math.sin(Math.PI * u) * Math.min(1, om / 1.2);
          q = rot(a0[0] * f0 + a1[0] * f1, a0[1] * f0 + a1[1] * f1, a0[2] * f0 + a1[2] * f1); p = scr(q, k, hh); pts.push([p[0], p[1], q[0] > 0 || hh * Math.sqrt(q[1] * q[1] + q[2] * q[2]) > 1]); }
        var cc = S.up ? col['--change-up'] : col['--change-down'];
        ctx.lineWidth = 1.6; ctx.setLineDash([5, 5]); ctx.lineDashOffset = reduce ? 0 : -t / 30; ctx.strokeStyle = rgba(cc, .85); ctx.beginPath();
        pts.forEach(function (z, n) { if (!z[2]) return; (n && pts[n - 1][2]) ? ctx.lineTo(z[0], z[1]) : ctx.moveTo(z[0], z[1]); }); ctx.stroke(); ctx.setLineDash([]);
        q = rot(HV[0], HV[1], HV[2]); if (q[0] > .05) { p = scr(q, k); ctx.beginPath(); ctx.arc(p[0], p[1], 3, 0, 7); ctx.fillStyle = rgba(col['--bg-brand-default'], 1); ctx.fill(); ctx.beginPath(); ctx.arc(p[0], p[1], 6, 0, 7); ctx.strokeStyle = rgba(col['--bg-brand-default'], .5); ctx.lineWidth = 1; ctx.stroke(); }
      }
      MK.forEach(function (m, n) {   /* one marker per city; the selected one draws on top */
        q = rot(m.u[0], m.u[1], m.u[2]); m.p = scr(q, k); m.d = q[0]; if (q[0] <= .06) return;
        if (!m.lead && n !== sel) return;
        var on = reg === 'all' || m.rg === reg, cc = m.up ? col['--change-up'] : col['--change-down'], rr = m.r + (n === sel ? 2 : n === hov ? 1.5 : 0), x = m.p[0], y = m.p[1], dep = .45 + .55 * q[0];
        if (on && !reduce) { ctx.globalAlpha = al * (1 - ph) * .35 * dep; ctx.beginPath(); ctx.arc(x, y, rr + ph * 10, 0, 7); ctx.strokeStyle = rgba(cc, 1); ctx.lineWidth = 1; ctx.stroke(); }
        ctx.globalAlpha = al * (on ? dep : .2);
        ctx.beginPath(); ctx.arc(x, y, rr, 0, 7); ctx.fillStyle = rgba(cc, 1); ctx.fill();
        ctx.lineWidth = n === sel ? 2.5 : 1.5; ctx.strokeStyle = n === sel ? rgba(col['--text-primary'], 1) : rgba(col['--bg-surface'], 1); ctx.stroke();
      });
      ctx.globalAlpha = al;
      var placed = [], order = [sel, hov];   /* labels: selected, hovered, then the chosen region's markets; never overlapping */
      if (reg !== 'all') MK.forEach(function (m, n) { if (m.rg === reg) order.push(n); });
      order.forEach(function (n, z) {
        if (n < 0 || order.indexOf(n) !== z) return; var m = MK[n]; if (!m.p || m.d <= .12) return; var strong = z < 2;
        ctx.font = (strong ? '600 12px ' : '500 11px ') + fam; ctx.textBaseline = 'middle';
        var a = ctx.measureText(m.n).width, bw = ctx.measureText(m.pc).width, w = a + bw + (strong ? 28 : 24), h = strong ? 26 : 22, x = clamp(m.p[0] - w / 2, 2, W - w - 2);
        var spots = [m.p[1] - m.r - h - 8, m.p[1] + m.r + 8], y = null;
        spots.some(function (yy) { if (yy < 2 || yy + h > W - 2) return false; var hit = placed.some(function (b) { return x < b[0] + b[2] + 4 && x + w + 4 > b[0] && yy < b[1] + b[3] + 4 && yy + h + 4 > b[1]; }); if (!hit) { y = yy; return true; } return false; });
        if (y == null) return; placed.push([x, y, w, h]);
        pill(x, y, w, h); ctx.fillStyle = rgba(col['--bg-surface'], 1); ctx.fill();
        ctx.strokeStyle = rgba(col['--text-primary'], dark ? .16 : .14); ctx.lineWidth = 1; ctx.stroke();
        ctx.fillStyle = rgba(col['--text-primary'], 1); ctx.fillText(m.n, x + 10, y + h / 2); ctx.fillStyle = rgba(m.up ? col['--change-up'] : col['--change-down'], 1); ctx.fillText(m.pc, x + 16 + a, y + h / 2);
      });
      ctx.globalAlpha = 1;
    }
    function frame(t) {
      if (!run) return; var dt = Math.min(64, t - (last || t)); last = t;
      if (intro === 0) intro = t;
      if (tLon != null) { var e = 1 - Math.pow(.002, dt / 900), dl = wrap(tLon - lon0); lon0 += dl * e; lat0 += (tLat - lat0) * e; if (Math.abs(dl) < .05 && Math.abs(tLat - lat0) < .05) { lon0 = tLon; lat0 = tLat; tLon = tLat = null; } }
      else if (vel && !drag) { lon0 = wrap(lon0 - vel * dt); vel *= Math.pow(.93, dt / 16); if (Math.abs(vel) < .002) vel = 0; }
      else if (!reduce && !drag && t > idle) lon0 = wrap(lon0 - dt * .004);
      draw(t);
      if (reduce && tLon == null && !drag && !vel) { run = false; return; }   /* reduced motion: draws on demand only */
      requestAnimationFrame(frame);
    }
    function start() { if (!size()) return; if (run) return; if (!vis && !reduce) { draw(performance.now()); return; } run = true; last = 0; requestAnimationFrame(frame); }
    function fly(la, lo) { tLat = clamp(la * .75, -30, 40); tLon = lo; vel = 0; if (reduce) { lat0 = tLat; lon0 = tLon; tLat = tLon = null; } start(); }
    function select(n, go) {
      if (n < 0 || n >= MK.length) return; sel = n; var m = MK[n];
      if (F.ct) F.ct.textContent = m.ct + (m.day === false ? ' · night now' : '');
      ['n', 'v', 'o', 'h', 'l', 'pv'].forEach(function (k) { if (F[k]) F[k].textContent = m[k]; });
      if (F.ch) { F.ch.textContent = m.ch; F.ch.classList.toggle('ds-change--up', !!m.up); F.ch.classList.toggle('ds-change--down', !m.up); }
      $$('tr[data-globe]').forEach(function (r) { r.classList.toggle('is-selected', +r.getAttribute('data-globe') === n); });
      if (go) fly(m.la, m.lo); else start();
    }
    function setReg(v) {
      reg = v; regs.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-value') === v)); });
      var c = G.reg[reg];
      if (reg !== 'all' && MK[sel] && MK[sel].rg !== reg) { for (var n = 0; n < MK.length; n++) if (MK[n].rg === reg) { select(n, false); break; } }
      if (c) fly(c[0], c[1]); else start();
    }
    function hit(x, y) {
      var best = -1, bd = 20 * 20;
      MK.forEach(function (m, n) { var p = m.p; if (!p || m.d <= .06 || !(reg === 'all' || m.rg === reg)) return; var d = (p[0] - x) * (p[0] - x) + (p[1] - y) * (p[1] - y); if (d < bd - 1) { bd = d; best = n; } });
      if (best >= 0 && MK[sel] && MK[best].city === MK[sel].city) {   /* the same city again: its next market */
        var same = MK.map(function (m, n) { return n; }).filter(function (n) { return MK[n].city === MK[sel].city && (reg === 'all' || MK[n].rg === reg); });
        best = same[(same.indexOf(sel) + 1) % same.length];
      }
      return best;
    }
    function xy(e) { var r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    cv.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY, la: lat0, lo: lon0, m: 0, touch: e.pointerType !== 'mouse', px: e.clientX, pt: performance.now() }; tLat = tLon = null; vel = 0; });
    cv.addEventListener('pointermove', function (e) {
      if (drag) {
        var dx = e.clientX - drag.x, dy = e.clientY - drag.y, now = performance.now(), k = 100 / Rr; drag.m = Math.max(drag.m, Math.abs(dx) + Math.abs(dy));
        if (drag.m > 4) { if (!drag.cap && cv.setPointerCapture) { try { cv.setPointerCapture(e.pointerId); } catch (x) {} drag.cap = 1; }
          lon0 = wrap(drag.lo - dx * k); if (!drag.touch) lat0 = clamp(drag.la + dy * k, -60, 60);
          if (now > drag.pt) { drag.v = (e.clientX - drag.px) * k / (now - drag.pt); drag.px = e.clientX; drag.pt = now; }
          idle = now + 3000; start(); }
        return;
      }
      var p = xy(e), n = hit(p[0], p[1]); if (n !== hov) { hov = n; cv.style.cursor = n >= 0 ? 'pointer' : ''; if (!run) draw(performance.now()); }
    });
    function end(e) {
      if (!drag) return; var tap = drag.m < 6, v = drag.v || 0; drag = null; idle = performance.now() + 3000;
      if (tap && e.type === 'pointerup') { var p = xy(e), n = hit(p[0], p[1]); if (n >= 0) select(n, false); }
      else if (!reduce) vel = clamp(v, -.35, .35);
      start();
    }
    cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
    cv.addEventListener('pointerleave', function () { if (hov >= 0) { hov = -1; cv.style.cursor = ''; if (!run) draw(performance.now()); } });
    if (chips) D.addEventListener('ds:change', function (e) { if (e.target === chips) setReg(String(e.detail && e.detail.value || 'all')); });
    regs.forEach(function (b) { b.addEventListener('click', function () {
      var v = b.getAttribute('aria-pressed') === 'true' ? 'all' : b.getAttribute('data-value'), c = chips && $('[data-value="' + v + '"]', chips);
      if (c) c.click(); else setReg(v);
    }); });
    D.addEventListener('click', function (e) {
      var tr = e.target.closest && e.target.closest('tr[data-globe]'); if (!tr || e.target.closest('a,button')) return; select(+tr.getAttribute('data-globe'), true);
      var r = cv.getBoundingClientRect(); if (r.top < 0 || r.bottom > innerHeight) cv.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'center' });
    });
    colors(); daylight(); setInterval(daylight, 60000);
    if (!reduce) { lon0 = G.start[1] + 70; tLon = G.start[1]; tLat = G.start[0]; }   /* spins in on first view */
    if (window.MutationObserver) new MutationObserver(function () { colors(); if (!run) draw(performance.now()); }).observe(R, { attributes: true, attributeFilter: ['data-theme'] });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { vis = en[0].isIntersecting; if (vis) start(); else run = false; }).observe(cv); else { vis = true; start(); }
    if ('ResizeObserver' in window) new ResizeObserver(function () { if (size()) draw(performance.now()); }).observe(cv);
    D.addEventListener('visibilitychange', function () { if (D.hidden) run = false; else if (vis) start(); });
    select(sel, false);
  }

  /* ---------- slides: [data-ds-slides] holds .ds-hero-cap lines, .ds-hero-dots buttons and .ds-hero-shot screens, the same number of each. The one in view carries data-on (the bar: aria-current).
     It turns every 5 seconds; a pointer or focus on it, a hidden tab or a screen scrolled out of view holds it; with reduced motion it never turns by itself. A bar shows its screen. ---------- */
  function initSlides() {
    $$('[data-ds-slides]').forEach(function (box) {
      var caps = $$('.ds-hero-cap', box), shots = $$('.ds-hero-shot', box), dots = $$('.ds-hero-dots>button', box), n = Math.min(caps.length, shots.length, dots.length), i = 0, held = false, seen = true, t;
      if (n < 2) return;
      function set(el, on, attr, val) { if (on) el.setAttribute(attr, val); else el.toggleAttribute(attr, false); }
      function show(k) {
        i = (k + n) % n;
        for (var j = 0; j < n; j++) { set(caps[j], j === i, 'data-on', ''); set(shots[j], j === i, 'data-on', ''); set(dots[j], j === i, 'aria-current', 'true'); }
      }
      function play() { clearInterval(t); if (!reduce && !held && seen && !D.hidden) t = setInterval(function () { show(i + 1); }, 5000); }
      dots.forEach(function (b, k) { b.addEventListener('click', function () { show(k); play(); }); });
      box.addEventListener('pointerenter', function () { held = true; play(); }); box.addEventListener('pointerleave', function () { held = false; play(); });
      box.addEventListener('focusin', function () { held = true; play(); }); box.addEventListener('focusout', function () { held = false; play(); });
      D.addEventListener('visibilitychange', play);
      if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { seen = en[0].isIntersecting; play(); }).observe(box);
      play();
    });
  }

  /* ---------- header menu: a [aria-controls] button in .ds-header-nav opens its panel (one at a time); .ds-header-menubtn opens the full menu on phone and tablet.
     A click outside or Escape closes them (Escape returns focus to the button); the page does not scroll behind the full menu. ---------- */
  function initMega() {
    var hdr = $('.ds-header'); if (!hdr) return;
    var btns = $$('.ds-header-nav button[aria-controls]', hdr), mb = $('.ds-header-menubtn', hdr), menu = mb && D.getElementById(mb.getAttribute('aria-controls'));
    function shut(b) { b.setAttribute('aria-expanded', 'false'); var p = D.getElementById(b.getAttribute('aria-controls')); if (p) p.hidden = true; }
    function closeAll(except) { btns.forEach(function (b) { if (b !== except) shut(b); }); }
    function setMenu(open) { if (!mb || !menu) return; menu.hidden = !open; mb.setAttribute('aria-expanded', String(open)); mb.setAttribute('aria-label', open ? 'Close menu' : 'Open menu'); R.classList.toggle('ds-noscroll', open); }
    btns.forEach(function (b) { b.addEventListener('click', function () {
      var open = b.getAttribute('aria-expanded') !== 'true'; closeAll(b); b.setAttribute('aria-expanded', String(open)); var p = D.getElementById(b.getAttribute('aria-controls')); if (p) p.hidden = !open;
    }); });
    if (mb) mb.addEventListener('click', function () { setMenu(mb.getAttribute('aria-expanded') !== 'true'); });
    var sb = $('.ds-header-searchbtn', hdr), cb = $('.ds-header-cancel', hdr), si = $('.ds-search>input', hdr);
    function setSearch(on) { hdr.classList.toggle('is-search', on); if (on) { setMenu(false); if (si) si.focus(); } else if (si && si.value) { si.value = ''; si.dispatchEvent(new Event('input', { bubbles: true })); } }
    if (sb) sb.addEventListener('click', function () { setSearch(true); });
    if (cb) cb.addEventListener('click', function () { setSearch(false); });
    D.addEventListener('click', function (e) { if (!e.target.closest('.ds-header')) { closeAll(); setMenu(false); } });
    D.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape') return;
      if (hdr.classList.contains('is-search') && !(si && !$('.ds-search-results', hdr).hidden)) { setSearch(false); if (sb) sb.focus(); return; }
      var open = btns.filter(function (b) { return b.getAttribute('aria-expanded') === 'true'; })[0];
      if (open) { closeAll(); open.focus(); } else if (mb && mb.getAttribute('aria-expanded') === 'true') { setMenu(false); mb.focus(); }
    });
    if (window.matchMedia) matchMedia('(min-width:1201px)').addEventListener('change', function (m) { if (m.matches) setMenu(false); else closeAll(); });
  }

  /* ---------- rates: a quote that follows purity and weight chips, small calculators, quick-pick chips and a select that goes to a page.
     <script type="application/json" data-ds-rates>{"rates":{"24":12775,...},"prev":{...},"per":{"10":"per 10 grams"},"names":{"24":"24K · 99.9% pure"}}</script> holds the numbers.
     [data-ds-quote] holds selects or chips groups [data-ds-quote-pick="karat|grams"] (a select's value, or buttons with data-value) and the outputs [data-q="price|change|per"] (and an optional [data-q="sym"]); a chart inside gets ds:scale.
     [data-ds-calc="cost|budget|loan"] holds inputs [data-in="name"] and outputs [data-o="name"]. [data-ds-preset="#id"] chips set that input. select[data-ds-go] opens its value. ---------- */
  function rupee(n) { return '₹' + nf(n, 0); }   /* calculator results and tables: whole rupees; the quote itself keeps paise like a stock price */
  function rates() { var j = $('script[data-ds-rates]'); try { return JSON.parse(j.textContent); } catch (e) { return null; } }
  function initQuote() {
    var J = rates(); if (!J) return;
    var U = J.unit === undefined ? 'K' : J.unit;   /* what follows the purity: 24K for gold, 999 for silver (unit "") */
    $$('[data-ds-quote]').forEach(function (box) {
      var kg = $('[data-ds-quote-pick="karat"]', box), gr = $('[data-ds-quote-pick="grams"]', box); if (!kg || !gr) return;
      var pick = function (g) { if (g.tagName === 'SELECT') return g.value; var b = $('[aria-pressed="true"]', g); return b && b.getAttribute('data-value'); };   /* a select or a chips group */
      var out = function (k) { return $('[data-q="' + k + '"]', box); }, base = J.rates[pick(kg)] * pick(gr);
      function run() {
        var k = pick(kg), g = +pick(gr), r = J.rates[k], t = r * g, d = (r - J.prev[k]) * g, p = (r / J.prev[k] - 1) * 100, c = out('change');
        out('price').textContent = '₹' + nf(t, 2);
        c.textContent = (d >= 0 ? '+' : MINUS) + nf(Math.abs(d), 2) + ' (' + nf(Math.abs(p), 2) + '%)'; c.classList.toggle('ds-change--up', d >= 0); c.classList.toggle('ds-change--down', d < 0);
        out('per').textContent = k + U + ' · ' + J.per[g]; var sy = out('sym'); if (sy) sy.textContent = J.names[k];   /* the per line names the purity; a symbol line is optional */
        $$('[data-ds-chart]', box).forEach(function (f) { emit(f, 'ds:scale', t / base); });
      }
      function sync(src) {   /* two pickers for one choice (chips on web, a select on a phone) stay in step */
        var v = pick(src), n = src.getAttribute('data-ds-quote-pick');
        $$('[data-ds-quote-pick="' + n + '"]', box).forEach(function (o) { if (o === src) return; if (o.tagName === 'SELECT') o.value = v; else $$('[data-value]', o).forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-value') === v)); }); });
      }
      box.addEventListener('ds:change', function (e) { if (e.target.hasAttribute('data-ds-quote-pick')) { sync(e.target); run(); } });
      box.addEventListener('change', function (e) { if (e.target.matches && e.target.matches('select[data-ds-quote-pick]')) { sync(e.target); run(); } });
    });
  }
  function initCalc() {
    var J = rates(), U = J && J.unit !== undefined ? J.unit : 'K', REF = J && J.ref || '24';   /* REF: the purity the ETF column is priced at (gold 24, silver 999) */
    $$('[data-ds-calc]').forEach(function (c) {
      var kind = c.getAttribute('data-ds-calc');
      var num = function (n, dflt, lo) { var e = $('[data-in="' + n + '"]', c), v = e ? parseFloat(e.value) : NaN; return Math.max(lo, isNaN(v) ? dflt : v); };
      var put = function (n, t) { $$('[data-o="' + n + '"]', c).forEach(function (e) { e.textContent = t; }); };
      var sel = function (n) { var e = $('[data-in="' + n + '"]', c); return e ? e.value : ''; };
      function run() {
        if (!J) return;
        if (kind === 'cost') {
          var gc = $('[data-in="gst"] [aria-pressed="true"]', c), gOn = !gc || gc.getAttribute('data-value') !== '0';   /* GST chips: include (1) or leave out (0) */
          var g = num('grams', 10, 1), k = sel('karat'), mk = num('making', 14, 0), base = J.rates[k] * g, mka = base * mk / 100, gst = gOn ? (base + mka) * J.gst : 0, hm = J.hallmark, tp = base + mka + gst + hm;
          var eb = J.rates[REF] * g, fee = eb * J.etf_fee, te = eb + fee;
          put('head-phys', k + U + ', ' + g + ' g'); put('head-etf', g + ' g of ' + REF + U);
          put('base-phys', rupee(base)); put('base-etf', rupee(eb)); put('making-label', 'Making and wastage (' + mk + '%)'); put('making-phys', '+ ' + rupee(mka));
          put('gst-phys', gOn ? '+ ' + rupee(gst) : 'Left out'); put('fee-etf', '+ ' + rupee(fee)); put('hall-phys', '+ ' + rupee(hm)); put('total-phys', rupee(tp)); put('total-etf', rupee(te));
          put('save', rupee(Math.max(0, tp - te))); put('save-g', g + ' g');
          var parts = [base, mka, gst, hm], arcs = $$('.ds-donut-slice', c), bars = $$('.ds-legend .ds-bar', c), off = 0;   /* where the money goes: arcs, bars and shares of the bill */
          parts.forEach(function (v, i) { var s = v / tp * 100; if (arcs[i]) { arcs[i].style.setProperty('--s', s.toFixed(2)); arcs[i].style.setProperty('--o', off.toFixed(2)); } if (bars[i]) bars[i].style.setProperty('--v', s.toFixed(2) + '%'); off += s;
            $$('[data-o="pct-' + i + '"]', c).forEach(function (e) { e.textContent = s.toFixed(e.closest('.ds-donut-label') ? 1 : 2) + '%'; }); });
        } else if (kind === 'budget') {
          var b = num('budget', 100000, 500), r = J.rates[sel('karat')];
          put('grams', nf(b / r, 3) + ' g'); put('grams-gst', nf(b / (r * (1 + J.gst)), 3) + ' g'); put('rate', rupee(r) + ' per gram');
        } else if (kind === 'loan') {
          var lg = num('grams', 25, 1), lt = num('ltv', 75, 1), v = J.rates['22'] * lg;
          put('value', rupee(v)); put('loan', rupee(v * lt / 100)); put('rate', rupee(J.rates['22']) + ' per gram'); put('ltv', 'Loan at ' + lt + '% of value');
        }
      }
      c.addEventListener('input', run); c.addEventListener('change', run); c.addEventListener('ds:change', run);
    });
    D.addEventListener('input', function (e) {   // typing a value that matches a quick-pick chip presses it; anything else leaves none pressed
      var id = e.target.id, g = id && $('[data-ds-preset="#' + id + '"]'); if (!g) return;
      $$(':scope>button', g).forEach(function (b) { b.setAttribute('aria-pressed', String(parseFloat(b.getAttribute('data-value')) === parseFloat(e.target.value))); });
    });
    D.addEventListener('ds:change', function (e) {
      var g = e.target; if (!g.hasAttribute || !g.hasAttribute('data-ds-preset')) return;
      var inp = $(g.getAttribute('data-ds-preset')); if (!inp) return;
      inp.value = e.detail.value; inp.dispatchEvent(new Event('input', { bubbles: true }));
    });
    D.addEventListener('change', function (e) { var s = e.target.closest && e.target.closest('select[data-ds-go]'); if (s && s.value) window.location.href = s.value; });
  }

  /* ---------- calculator (components/calculator): sliders with a typed value, a headline, a donut with two parts, a column per year and a year table. The arithmetic is the page generator's
     (src/calc_engine.py) repeated here; tools/calcverify.py drives both with the same inputs and compares what they print. The page's own spec (JSON) holds the wording ---------- */
  function r2(v) {   /* ₹ with paise, Indian grouping, minus as −: the same text as the page's own markup */
    var s = Math.abs(v).toFixed(2), q = s.split('.');
    return (v < 0 && +s !== 0 ? MINUS : '') + '₹' + nf(+q[0], 0) + '.' + q[1];
  }
  function dec(v, d) { var a = Math.abs(v).toFixed(d); return (v < 0 && +a !== 0 ? MINUS : '') + a; }
  function initCalculator() {
    var FM = { inr: rupee, pct: function (v) { return String(+Number(v).toFixed(2)) + '%'; }, yr: function (v) { return v + (v === 1 ? ' year' : ' years'); }, age: function (v) { return String(Math.floor(v)); },
      num: function (v) { return nf(Math.floor(v + 0.5), 0); }, days: function (v) { return v === 1 ? '1 day' : Math.floor(v) + ' days'; }, inr2: r2 };
    var fill = function (t, w) { return t.replace(/\{(\w+)\}/g, function (m, k) { return w[k] === undefined ? '' : w[k]; }); };
    var rnd = function (x) { return Math.floor(x + 0.5); };
    var span = function (m) { var y = Math.floor(m / 12), o = m % 12, p = []; if (y) p.push(y + (y === 1 ? ' year' : ' years')); if (o) p.push(o + (o === 1 ? ' month' : ' months')); return p.join(' ') || 'under a month'; };
    var solve = function (f, lo, hi) { for (var q = 0; q < 200; q++) { var mid = (lo + hi) / 2; if (f(mid) < 0) lo = mid; else hi = mid; } return (lo + hi) / 2; };   /* bisection, 200 halvings, as the page's Python */
    var fvsip = function (A, i, n) { return Math.abs(i) < 1e-12 ? A * n : A * (Math.pow(1 + i, n) - 1) / i * (1 + i); };
    var sr = function (x) { var a = rnd(Math.abs(x)); return (x < 0 && a !== 0 ? MINUS : '') + rupee(Math.abs(x)); };   /* whole rupees, a loss with a minus sign */
    var sp = function (x) { return dec(x, 2) + '%'; };
    function spl(la, a, lb, b, f) { return a < 0 || b < 0 || a + b <= 0 ? null : [[la, f(a), a], [lb, f(b), b]]; }   /* the two parts of a whole for the composition bar: [label, text, amount] each, or null */
    FM.sinr = sr; FM.spct = sp; FM.ym = function (m) { return m >= 720 ? '60+ years' : span(m); };
    var accum = function (sip, i, n) { var bal = 0, inv = 0, rows = []; for (var m = 1; m <= n * 12; m++) { inv += sip; bal = (bal + sip) * (1 + i); if (m % 12 === 0) rows.push([m / 12, inv, bal - inv, bal, inv, bal - inv]); } return rows; };   /* a SIP at the start of each month */
    var erfcc = function (x) {   /* complementary error function (Numerical Recipes), as in the page's Python */
      var z = Math.abs(x), t = 1 / (1 + 0.5 * z), r = t * Math.exp(-z * z - 1.26551223 + t * (1.00002368 + t * (0.37409196 + t * (0.09678418 + t * (-0.18628806 + t * (0.27886807 + t * (-1.13520398 + t * (1.48851587 + t * (-0.82215223 + t * 0.17087277)))))))));
      return x >= 0 ? r : 2 - r;
    };
    var ncdf = function (x) { return 0.5 * erfcc(-x / Math.sqrt(2)); };
    var emiOf = function (P, i, n) { return i === 0 ? P / n : P * i * Math.pow(1 + i, n) / (Math.pow(1 + i, n) - 1); };
    var slab = function (t, sl) { var tax = 0, lo = 0; sl.forEach(function (b) { if (t > lo) tax += (Math.min(t, b[0]) - lo) * b[1]; lo = b[0]; }); return tax; };
    var NEW_SLABS = [[400000, 0], [800000, .05], [1200000, .10], [1600000, .15], [2000000, .20], [2400000, .25], [1e18, .30]];
    var OLD_SLABS = { u60: [[250000, 0], [500000, .05], [1000000, .20], [1e18, .30]], s60: [[300000, 0], [500000, .05], [1000000, .20], [1e18, .30]], s80: [[500000, 0], [1000000, .20], [1e18, .30]] };
    var SUR = [[5e6, .10], [1e7, .15], [2e7, .25], [5e7, .37]];   /* surcharge on the tax above each limit of taxable income (the new regime stops at 25%) */
    var totalTax = function (t, sl, rebateTo, rebate, cap) {   /* tax with the rebate, the surcharge and its marginal relief, and 4% cess */
      var tax = slab(t, sl);
      if (t <= rebateTo) tax = Math.max(tax - rebate, 0); else if (rebateTo === 1200000) tax = Math.min(tax, t - rebateTo);
      var rate = function (x) { var r = 0; SUR.forEach(function (b) { if (x > b[0] && b[1] <= cap) r = b[1]; }); return r; };
      var sur = tax * rate(t);
      SUR.forEach(function (b) { if (t > b[0] && b[1] <= cap) { var at = slab(b[0], sl); at += at * rate(b[0]); if (tax + sur > at + (t - b[0])) sur = Math.max(at + (t - b[0]) - tax, 0); } });
      return (tax + sur) * 1.04;
    };
    var surch = function (net, spec, total, specInc, sl, cap, vt) {   /* the surcharge on the tax on ordinary income, on the equity gains (whose surcharge stops at 15%) and on digital assets income (full rate), with marginal relief at each limit */
      var rate = function (x) { var r = 0; SUR.forEach(function (b) { if (x > b[0] && b[1] <= cap) r = b[1]; }); return r; }, r = rate(total), sur = (net + vt) * r + spec * Math.min(r, .15);
      SUR.forEach(function (b) { if (total > b[0] && b[1] <= cap) { var rl = rate(b[0]), at = slab(Math.max(b[0] - specInc, 0), sl) * (1 + rl) + vt * (1 + rl) + spec * (1 + Math.min(rl, .15)); if (net + vt + spec + sur > at + (total - b[0])) sur = Math.max(at + (total - b[0]) - net - vt - spec, 0); } });
      return sur;
    };
    var regime = function (t, st, lt, vda, sl, ex, rTo, rAmt, cap) {   /* one regime: tax on ordinary income t, on equity gains (20% short-term, 12.5% long-term above 1,25,000, no rebate) and on digital assets income (a flat 30%), unused basic exemption set against the gains */
      var ltx = Math.max(lt - 125000, 0), gtot = st + ltx, short = Math.max(ex - t, 0), a = Math.min(st, short), stT = st - a, ltT = Math.max(ltx - (short - a), 0),
          stax = slab(t, sl), spec = stT * .20 + ltT * .125, vt = vda * .30, total = t + gtot + vda, reb = 0;
      if (total <= rTo) reb = Math.min(stax, rAmt); else if (rTo === 1200000 && gtot === 0 && vda === 0) reb = Math.max(stax - (total - rTo), 0);
      var net = stax - reb, sur = surch(net, spec, total, gtot + vda, sl, cap, vt), cess = (net + vt + spec + sur) * .04;
      return { t: t, tt: total, stax: stax, reb: reb, gx: spec + vt, spec: spec, sur: sur, cess: cess, tot: net + vt + spec + sur + cess };
    };
    var T = {   /* the calculators with a breakdown instead of a donut and a chart: head, tool rows (label, value), x */
      gst: function (v) {
        var A = v.amt, r = v.rate / 100, add = v.mode === 'add', net = add ? A : A / (1 + r), tot = add ? A * (1 + r) : A, g = tot - net;
        return { head: add ? tot : net, parts: null, sum: null, rows: null, x: { hl: add ? 'Amount including GST' : 'Amount before GST', out: !add, gst: r2(g), half: r2(g / 2), net: r2(net), tot: r2(tot) },
                 split: spl('Price before GST', net, 'GST', g, r2), tool: [['Amount before GST', r2(net)], ['CGST (central)', r2(g / 2)], ['SGST or UTGST (state or territory)', r2(g / 2)], ['Total GST', r2(g)], ['Amount including GST', r2(tot)]] };
      },
      hra: function (v) {
        var S = v.sal * 12, H = v.hra * 12, Rn = v.rent * 12, p = v.city === 'metro' ? 0.5 : 0.4, a = H, b = Math.max(Rn - 0.1 * S, 0), c = p * S, ex = Math.min(a, b, c);
        return { head: ex, parts: null, sum: null, rows: null, x: { hl: 'Tax-exempt HRA in a year', mex: rupee(ex / 12), taxable: rupee(H - ex), pct: p === 0.5 ? '50%' : '40%' },
                 split: spl('Exempt HRA', ex, 'Taxable HRA', H - ex, rupee), tool: [['HRA you receive', rupee(a)], ['Rent paid minus 10% of salary', rupee(b)], [p === 0.5 ? '50% of salary' : '40% of salary', rupee(c)], ['Exempt HRA (the least of the three)', rupee(ex)], ['Taxable HRA', rupee(H - ex)]] };
      },
      avg: function (v) {
        var q1 = v.q1, p1 = v.p1, q2 = v.q2, p2 = v.p2, tq = q1 + q2, inv = q1 * p1 + q2 * p2, avg = inv / tq, ch = avg - p1;
        return { head: avg, parts: null, sum: null, rows: null, x: { hl: 'New average price', chg: r2(Math.abs(ch)), dir: ch < 0 ? 'lower' : ch > 0 ? 'higher' : 'the same' },
                 tool: [['Shares you hold now', FM.num(q1)], ['Invested so far', rupee(q1 * p1)], ['Cost of this purchase', rupee(q2 * p2)], ['Total shares', FM.num(tq)], ['Total invested', rupee(inv)],
                        ['Change in your average price', (ch < 0 ? MINUS : '') + r2(Math.abs(ch)) + ' (' + dec(ch / p1 * 100, 2) + '%)']] };
      },
      greeks: function (v) {
        var S = v.spot, K_ = v.strike, Y = v.days / 365, sg = v.vol / 100, r = v.rate / 100, call = v.opt === 'call', rt = sg * Math.sqrt(Y), d1 = (Math.log(S / K_) + (r + sg * sg / 2) * Y) / rt, d2 = d1 - rt,
            pdf = Math.exp(-d1 * d1 / 2) / Math.sqrt(2 * Math.PI), disc = K_ * Math.exp(-r * Y), price, delta, theta, rho, intr;
        if (call) { price = S * ncdf(d1) - disc * ncdf(d2); delta = ncdf(d1); theta = (-S * pdf * sg / (2 * Math.sqrt(Y)) - r * disc * ncdf(d2)) / 365; rho = Y * disc * ncdf(d2) / 100; intr = Math.max(S - K_, 0); }
        else { price = disc * ncdf(-d2) - S * ncdf(-d1); delta = ncdf(d1) - 1; theta = (-S * pdf * sg / (2 * Math.sqrt(Y)) + r * disc * ncdf(-d2)) / 365; rho = -Y * disc * ncdf(-d2) / 100; intr = Math.max(K_ - S, 0); }
        var gamma = pdf / (S * rt), vega = S * pdf * Math.sqrt(Y) / 100;
        return { head: price, parts: null, sum: null, rows: null, x: { hl: 'Option price (premium)', side: call ? 'call' : 'put', delta: dec(delta, 4), move: r2(Math.abs(delta)) },
                 split: spl('Intrinsic value', intr, 'Time value', price - intr, r2), tool: [['Delta', dec(delta, 4)], ['Gamma', dec(gamma, 6)], ['Theta (a day)', r2(theta)], ['Vega (per 1% in volatility)', r2(vega)], ['Rho (per 1% in the rate)', r2(rho)], ['Intrinsic value', r2(intr)], ['Time value', r2(price - intr)]] };
      },
      gratuity: function (v) {
        var S = v.sal, n = Math.floor(v.yrs), d = v.cov === 'act' ? 26 : 30, per = S * 15 / d, tot = per * n;
        return { head: tot, parts: null, sum: null, rows: null, x: { hl: 'Gratuity you could receive', per: rupee(per), days: String(d) },
                 tool: [['Last drawn salary (basic + DA)', rupee(S)], ['Years of service counted', String(n)], ['Gratuity for each year', rupee(per)], ['Total gratuity', rupee(tot)]] };
      },
      flat: function (v) {
        var P = v.amt, f = v.rate / 100, yrs = Math.floor(v.yrs), n = yrs * 12, ti = P * f * yrs, emi = (P + ti) / n, lo = 0, hi = 1;
        for (var q = 0; q < 100; q++) { var mid = (lo + hi) / 2; if (emiOf(P, mid, n) < emi) lo = mid; else hi = mid; }
        var red = (lo + hi) / 2 * 12 * 100, same = emiOf(P, f / 12, n) * n - P;
        return { head: red, parts: null, sum: null, rows: null, x: { hl: 'Equivalent reducing rate', emi: rupee(emi), int: rupee(ti), extra: rupee(ti - same) },
                 tool: [['Flat rate you were quoted', FM.pct(f * 100)], ['Monthly EMI', rupee(emi)], ['Total interest', rupee(ti)], ['Total payment', rupee(P + ti)], ['Interest at the same rate on a reducing balance', rupee(same)]] };
      },
      tax: function (v) {
        var sal = v.who === 'sal', ag = v.age, senior = ag !== 'u60', inc = v.inc, bas = v.basic, hp = v.rent * 0.7 - v.hlo, extra = Math.min(Math.max(-hp, 0), 200000 - Math.min(v.hl, 200000)),
            base = inc + v.oth + v.sav, grossN = base + Math.max(hp, 0), grossO = base + Math.max(hp, 0) - extra,
            d = Math.min(v.d80c, 150000) + Math.min(v.nps1b, 50000) + Math.min(v.med, senior ? 50000 : 25000) + Math.min(v.medp, v.par === 's60' ? 50000 : 25000) + Math.min(v.hl, 200000) + v.edu + v.hra + v.ded + Math.min(v.sav, senior ? 50000 : 10000),
            sdn = sal ? Math.min(75000, inc) : 0, sdo = sal ? Math.min(50000, inc) : 0,
            n = regime(Math.max(grossN - sdn - Math.min(v.empnps, 0.14 * bas), 0), v.stcg, v.ltcg, v.vda, NEW_SLABS, 400000, 1200000, 60000, .25),
            o = regime(Math.max(grossO - sdo - Math.min(v.empnps, 0.10 * bas) - d, 0), v.stcg, v.ltcg, v.vda, OLD_SLABS[ag], { u60: 250000, s60: 300000, s80: 500000 }[ag], 500000, 12500, .37),
            nb = n.tot <= o.tot, best = Math.min(n.tot, o.tot), diff = Math.abs(n.tot - o.tot), tiN = grossN + v.stcg + v.ltcg + v.vda, tiO = grossO + v.stcg + v.ltcg + v.vda, allinc = nb ? tiN : tiO, paid = v.paid, bal = best - paid,
            ptxt = paid <= 0 ? '' : bal === 0 ? ' The ' + rupee(paid) + ' already paid covers it.' : bal > 0 ? ' After the ' + rupee(paid) + ' already paid you still owe ' + rupee(bal) + '.' : ' After the ' + rupee(paid) + ' already paid you are due a refund of ' + rupee(-bal) + '.',
            blk = function (ti, r) { return [['Total income', rupee(ti)], ['Deductions and exemptions', rupee(ti - r.tt)], ['Taxable income', rupee(r.tt)], ['Tax at slab rates', rupee(r.stax)], ['Rebate', sr(-r.reb)],
                                             ['Tax on gains and digital assets', rupee(r.gx)], ['Surcharge', rupee(r.sur)], ['Health and education cess', rupee(r.cess)], ['Total tax', rupee(r.tot)]]; };
        var mx = Math.max(n.tot, o.tot), same = rupee(n.tot) === rupee(o.tot),
            cap = function (mine, other) { return same ? 'Same tax' : mine < other ? 'Saves ' + rupee(diff) : rupee(diff) + ' more'; },
            bars = function (ti, r) { return [100, (ti - r.tt) / ti * 100, r.tt / ti * 100]; };   /* total income, deductions and exemptions, taxable income: each as a share of the total income */
        return { head: best, parts: null, sum: null, rows: null, pane: nb ? 0 : 1, viz: { cmp: [[rupee(n.tot), cap(n.tot, o.tot), mx ? n.tot / mx * 100 : 0], [rupee(o.tot), cap(o.tot, n.tot), mx ? o.tot / mx * 100 : 0]], bars: [bars(tiN, n), bars(tiO, o)] }, x: { hl: 'Your tax under the ' + (nb ? 'new' : 'old') + ' regime', tn: rupee(n.tot), to: rupee(o.tot), better: nb ? 'new' : 'old', diff: rupee(diff), ptxt: ptxt, ded: rupee(d) },
                 split: null,
                 tool: [['Better regime', nb ? 'New regime' : 'Old regime'], ['Tax saved by the better regime', rupee(diff)]].concat(blk(tiN, n), blk(tiO, o), [['Tax already paid (TDS and advance tax)', rupee(paid)],
                        [bal >= 0 ? 'Tax still to pay' : 'Refund due', rupee(Math.abs(bal))], ['Share of your income paid as tax', dec(best / allinc * 100, 2) + '%'], ['Tax a month, better regime', rupee(best / 12)]]) };
      },
      roi: function (v) {
        var I = v.amt, F = v.fin, n = Math.floor(v.yrs), roi = (F - I) / I * 100, cagr = (Math.pow(F / I, 1 / n) - 1) * 100;
        return { head: roi, parts: null, sum: null, rows: null, x: { hl: 'Return on investment', gl: F >= I ? 'gain' : 'loss', pabs: rupee(Math.abs(F - I)), cagr: sp(cagr) },
                 split: F >= I ? spl('Amount invested', I, 'Gain', F - I, rupee) : spl('Value left', F, 'Loss', I - F, rupee), loss: F < I, tool: [['Amount invested', rupee(I)], ['Final value', rupee(F)], ['Profit or loss', sr(F - I)], ['Return on investment (ROI)', sp(roi)], ['Annualised return (CAGR)', sp(cagr)]] };
      },
      mfret: function (v) {
        var A = v.amt, n = Math.floor(v.yrs), V = v.val, inv, ann, hl, what;
        if (v.mode === 'sip') { inv = A * 12 * n; var N = 12 * n, i = solve(function (x) { return fvsip(A, x, N) - V; }, -0.5, 1); ann = (Math.pow(1 + i, 12) - 1) * 100; hl = 'Annualised return (XIRR)'; what = 'a monthly SIP of'; }
        else { inv = A; ann = (Math.pow(V / A, 1 / n) - 1) * 100; hl = 'Annualised return (CAGR)'; what = 'a one-time investment of'; }
        var ab = (V - inv) / inv * 100;
        return { head: ann, parts: null, sum: null, rows: null, x: { hl: hl, what: what, inv: rupee(inv), gain: sr(V - inv), ab: sp(ab) },
                 split: V >= inv ? spl('Amount invested', inv, 'Gain', V - inv, rupee) : spl('Value left', V, 'Loss', inv - V, rupee), loss: V < inv, tool: [['Amount invested', rupee(inv)], ['Current value', rupee(V)], ['Gain or loss', sr(V - inv)], ['Absolute return', sp(ab)], [hl, sp(ann)]] };
      },
      xirr: function (v) {
        var A1 = v.a1, A2 = v.a2, T_ = Math.floor(v.days), V = v.val, d2 = Math.min(Math.floor(v.d2), T_ - 1),
            r = solve(function (x) { return A1 * Math.pow(1 + x, T_ / 365) + A2 * Math.pow(1 + x, (T_ - d2) / 365) - V; }, -0.999, 50), inv = A1 + A2, ab = (V - inv) / inv * 100;
        return { head: r * 100, parts: null, sum: null, rows: null, x: { hl: 'Annualised return (XIRR)', d2: FM.days(d2), inv: rupee(inv), gain: sr(V - inv), ab: sp(ab) },
                 split: V >= inv ? spl('Total invested', inv, 'Gain', V - inv, rupee) : spl('Value left', V, 'Loss', inv - V, rupee), loss: V < inv, tool: [['Total invested', rupee(inv)], ['Value at the end', rupee(V)], ['Gain or loss', sr(V - inv)], ['Absolute return', sp(ab)], ['Annualised return (XIRR)', sp(r * 100)], ['Period', FM.days(T_)]] };
      },
      irr: function (v) {
        var O = v.out, C = v.cf, n = Math.floor(v.yrs), S = v.exit, h = v.hur / 100,
            pv = function (r) { return (Math.abs(r) < 1e-12 ? C * n : C * (1 - Math.pow(1 + r, -n)) / r) + S / Math.pow(1 + r, n); },
            r = solve(function (x) { return O - pv(x); }, -0.99, 10), npv = pv(h) - O, pay = C > 0 && C * n >= O ? dec(O / C, 1) + ' years' : 'Not within the period';
        return { head: r * 100, parts: null, sum: null, rows: null, x: { hl: 'Internal rate of return (IRR)', back: rupee(C * n + S), npv: sr(npv), pay: pay },
                 split: C * n + S >= O ? spl('Money you put in', O, 'Gain', C * n + S - O, rupee) : spl('Cash back', C * n + S, 'Shortfall', O - C * n - S, rupee), loss: C * n + S < O, tool: [['Money you put in', rupee(O)], ['Cash you get each year', rupee(C)], ['Value at the end', rupee(S)], ['Total cash back', rupee(C * n + S)], ['Internal rate of return (IRR)', sp(r * 100)],
                        ['Net present value at ' + FM.pct(h * 100), sr(npv)], ['Payback period', pay]] };
      },
      fv: function (v) {
        var P = v.pv, M = v.add, r = v.rate / 100, n = Math.floor(v.yrs), m = parseInt(v.comp, 10), g = Math.pow(1 + r / m, m * n), im = Math.pow(1 + r / m, m / 12) - 1,
            fv = P * g + (Math.abs(im) < 1e-12 ? M * 12 * n : M * (Math.pow(1 + im, 12 * n) - 1) / im), put = P + M * 12 * n;
        return { head: fv, parts: null, sum: null, rows: null, x: { hl: 'Future value', put: rupee(put), growth: rupee(fv - put), cn: { 1: 'yearly', 4: 'quarterly', 12: 'monthly' }[m] },
                 split: spl('Total you put in', put, 'Growth', fv - put, rupee), tool: [['Starting amount', rupee(P)], ['Added every month', rupee(M)], ['Total you put in', rupee(put)], ['Growth', rupee(fv - put)], ['Future value', rupee(fv)]] };
      },
      elss: function (v) {
        var A = v.amt, sl = parseInt(v.slab, 10), r = v.rate / 100, n = Math.floor(v.yrs), claim = Math.min(A, 150000), save = claim * sl / 100 * 1.04, corpus = A * (Math.pow(1 + r, n) - 1) / r * (1 + r), put = A * n;
        return { head: save, parts: null, sum: null, rows: null, x: { hl: 'Tax saved in a year', corpus: rupee(corpus), saved: rupee(save * n), claim: rupee(claim), sl: sl + '%' },
                 split: spl('Total invested', put, 'Growth', corpus - put, rupee), tool: [['You invest in a year', rupee(A)], ['Deduction you can claim', rupee(claim)], ['Tax saved in a year (with cess)', rupee(save)], ['Tax saved over ' + FM.yr(n), rupee(save * n)],
                        ['Total invested', rupee(put)], ['Value after ' + FM.yr(n), rupee(corpus)]] };
      },
      salary: function (v) {
        var C = v.ctc, b = parseInt(v.basic, 10) / 100, nw = v.reg === 'new', basic = C * b, epf = 0.12 * (v.pf === 'full' ? basic : Math.min(basic, 180000)), gross = C - epf, PT = 2400,
            tax = nw ? totalTax(Math.max(gross - 75000, 0), NEW_SLABS, 1200000, 60000, 0.25) : totalTax(Math.max(gross - 50000 - (Math.min(epf, 150000) + PT), 0), OLD_SLABS.u60, 500000, 12500, 0.37), net = gross - epf - PT - tax;
        return { head: net / 12, parts: null, sum: null, rows: null, x: { hl: 'Monthly in-hand salary', yr: rupee(net), tax: rupee(tax), mtax: rupee(tax / 12), rg: nw ? 'new' : 'old' },
                 split: spl('In hand', net, 'PF, tax and deductions', C - net, rupee), tool: [['Annual CTC', rupee(C)], ['Gross salary (CTC less employer PF)', rupee(gross)], ['Your PF contribution', rupee(epf)], ['Professional tax (assumed)', rupee(PT)], ['Income tax (with cess)', rupee(tax)], ['In hand in a year', rupee(net)]] };
      },
      tds: function (v) {
        var A = v.amt, rt = v.rate, eff = v.pan === 'yes' ? rt : Math.max(rt, 20), t = A * eff / 100;
        return { head: t, parts: null, sum: null, rows: null, x: { hl: 'TDS to deduct', eff: FM.pct(eff), net: r2(A - t), pan: v.pan === 'yes' ? '' : ' With no PAN the higher rate of 20% applies.' },
                 split: spl('You receive', A - t, 'TDS', t, r2), tool: [['Payment', r2(A)], ['TDS rate applied', FM.pct(eff)], ['TDS to deduct', r2(t)], ['Amount received after TDS', r2(A - t)]] };
      },
      mtf: function (v) {
        var own = v.own, lev = parseInt(v.lev, 10), r = v.rate / 100, d = Math.floor(v.days), mv = v.move / 100, pos = own * lev, fund = pos - own, intr = fund * r * d / 365, gross = pos * mv, net = gross - intr;
        return { head: net, parts: null, sum: null, rows: null, x: { hl: 'Profit or loss after interest', pos: rupee(pos), intr: rupee(intr), ret: sp(net / own * 100) },
                 split: spl('Your own funds', own, 'Funded by the broker', fund, rupee), loss: net < 0, tool: [['Your own funds', rupee(own)], ['Position you can take', rupee(pos)], ['Funded by the broker', rupee(fund)], ['Interest for ' + FM.days(d), rupee(intr)],
                        ['Rise needed just to cover interest', sp(intr / pos * 100)], ['Profit or loss before charges', sr(gross)], ['Profit or loss after interest', sr(net)],
                        ['Return on your own funds', sp(net / own * 100)], ['A fall of about this much uses up your funds', FM.pct(100 / lev)]] };
      },
      fire: function (v) {
        var a = Math.floor(v.age), ex = v.exp, c0 = v.bal, ms = v.sav, ret = v.ret / 100, inf = v.infl / 100, wr = v.wr / 100, im = Math.pow(1 + ret, 1 / 12) - 1,
            tgt = function (k) { return ex * 12 * Math.pow(1 + inf, k / 12) / wr; }, c = c0, hit = null;
        if (c >= tgt(0)) hit = 0;
        else { for (var k = 1; k <= 720; k++) { c = (c + ms) * (1 + im); if (c >= tgt(k)) { hit = k; break; } } }
        var mo = hit === null ? 720 : hit, when = hit === null ? '60+ years' : span(mo);
        return { head: mo, parts: null, sum: null, rows: null, x: { hl: 'Time to financial independence', out: hit === null, when: when, now: rupee(ex * 12 / wr), then: rupee(tgt(mo)), agetxt: hit === null ? '' : ' (age ' + (a + Math.floor(mo / 12)) + ')' },
                 tool: [['Your target in today’s money', rupee(ex * 12 / wr)], ['The target when you get there', hit === null ? 'Not within 60 years' : rupee(tgt(mo))], ['Time to get there', when],
                        ['Your age then', hit === null ? 'Not within 60 years' : String(a + Math.floor(mo / 12))], ['Savings today', rupee(c0)], ['You save every month', rupee(ms)]] };
      },
      scss: function (v) {
        var P = v.amt, r = v.rate / 100, yrs = parseInt(v.term, 10), q = P * r / 4, tot = q * 4 * yrs;
        return { head: q, parts: null, sum: null, rows: null, x: { hl: 'Interest paid every quarter', year: rupee(q * 4), tot: rupee(tot), yrs: FM.yr(yrs) },
                 split: spl('Your deposit', P, 'Interest over ' + FM.yr(yrs), tot, rupee), tool: [['Your deposit', rupee(P)], ['Interest paid every quarter', rupee(q)], ['Interest in a year', rupee(q * 4)], ['Interest over ' + FM.yr(yrs), rupee(tot)], ['Deposit back plus interest', rupee(P + tot)]] };
      },
      mis: function (v) {
        var P = v.amt, r = v.rate / 100, m = P * r / 12;
        return { head: m, parts: null, sum: null, rows: null, x: { hl: 'Monthly income', year: rupee(m * 12), tot: rupee(m * 60) },
                 split: spl('Your deposit', P, 'Income over 5 years', m * 60, rupee), tool: [['Your deposit', rupee(P)], ['Income every month', rupee(m)], ['Income in a year', rupee(m * 12)], ['Income over 5 years', rupee(m * 60)], ['Deposit back plus income', rupee(P + m * 60)]] };
      },
      brokerage: function (v) {
        var BR = { eqd: [0.1, 0.1, 0.00307, 0.015, 10], eqi: [0, 0.025, 0.00307, 0.003, 10], fut: [0, 0.05, 0.00183, 0.002, 10], opt: [0, 0.15, 0.03553, 0.003, 10], cfut: [0, 0, 0.0004, 0.0001, 10], copt: [0, 0, 0.0331, 0.0001, 10], mfut: [0, 0.01, 0.0021, 0.002, 5], mopt: [0, 0.05, 0.0418, 0.003, 5] },
            SEGN = { eqd: 'equity delivery', eqi: 'equity intraday', fut: 'futures', opt: 'options', cfut: 'currency futures', copt: 'currency options', mfut: 'commodity futures', mopt: 'commodity options' },
            q = Math.floor(v.qty), g = BR[v.seg], bv = q * v.buy, sv = q * v.sell, t = bv + sv, brok = Math.min(11, 0.025 * bv) + Math.min(11, 0.025 * sv), stt = bv * g[0] / 100 + sv * g[1] / 100,
            txn = t * g[2] / 100, sebi = t * g[4] / 1e7, gst = 0.18 * (brok + txn + sebi), stamp = bv * g[3] / 100, dp = v.seg === 'eqd' ? 20 * 1.18 : 0,
            total = brok + stt + txn + sebi + gst + stamp + dp, gross = sv - bv, net = gross - total;
        return { head: net, parts: null, sum: null, rows: null, x: { hl: 'Profit or loss after all charges', sn: SEGN[v.seg], q: FM.num(q), total: r2(total), gross: r2(gross) },
                 split: gross > 0 && net > 0 ? spl('Profit kept', net, 'Charges', total, r2) : null, loss: net < 0, tool: [['Turnover (buy plus sell)', r2(t)], ['Brokerage', r2(brok)], ['STT / CTT', r2(stt)], ['Exchange transaction charges', r2(txn)], ['GST', r2(gst)], ['SEBI charges', r2(sebi)], ['Stamp duty', r2(stamp)],
                        ['DP charge on the sale', r2(dp)], ['Total charges', r2(total)], ['Profit or loss before charges', r2(gross)], ['Break-even move for each unit', r2(total / q)]] };
      },
      margin: function (v) {
        var buy = v.mode === 'buy', q = Math.floor(v.lot) * Math.floor(v.lots), cv = v.price * q, mg = buy ? cv : cv * v.mp / 100, lev = cv / mg;
        return { head: mg, parts: null, sum: null, rows: null,
                 x: { hl: buy ? 'Premium to pay' : 'Margin required', q: FM.num(q), cv: r2(cv), lev: dec(lev, 2) + 'x', one: r2(cv * 0.01), line: buy ? 'Buying an option costs the full premium and nothing more up front: ' : 'The margin for this position is about ' },
                 split: spl('Your margin', mg, 'Rest of the contract value', cv - mg, r2), tool: [['Quantity', FM.num(q)], [buy ? 'Premium value' : 'Contract value', r2(cv)], [buy ? 'Premium to pay' : 'Margin required', r2(mg)], ['Leverage', dec(lev, 2) + 'x'], ['Gain or loss on a 1% move', r2(cv * 0.01)],
                        ['Margin as a share of the value', FM.pct(mg / cv * 100)]] };
      },
      optval: function (v) {
        var S = v.spot, K_ = v.strike, Y = v.days / 365, sg = v.vol / 100, r = v.rate / 100, call = v.opt === 'call', rt = sg * Math.sqrt(Y), d1 = (Math.log(S / K_) + (r + sg * sg / 2) * Y) / rt, d2 = d1 - rt,
            disc = K_ * Math.exp(-r * Y), price, intr, itm, be;
        if (call) { price = S * ncdf(d1) - disc * ncdf(d2); intr = Math.max(S - K_, 0); itm = ncdf(d2); be = K_ + price; }
        else { price = disc * ncdf(-d2) - S * ncdf(-d1); intr = Math.max(K_ - S, 0); itm = ncdf(-d2); be = K_ - price; }
        var tv = price - intr, mny = intr > 0 ? 'In the money' : S === K_ ? 'At the money' : 'Out of the money';
        return { head: price, parts: null, sum: null, rows: null, x: { hl: 'Option price (premium)', side: call ? 'call' : 'put', intr: r2(intr), tv: r2(tv), be: r2(be), prob: FM.pct(itm * 100), mny: mny },
                 split: spl('Intrinsic value', intr, 'Time value', tv, r2),
                 tool: [['Option price (premium)', r2(price)], ['Intrinsic value', r2(intr)], ['Time value', r2(tv)], ['Break-even at expiry', r2(be)],
                        ['Model chance of finishing in the money', FM.pct(itm * 100)], ['Moneyness', mny], ['Premium as a share of the spot price', FM.pct(price / S * 100)]] };
      },
      possize: function (v) {
        var cap = v.cap, rk = v.risk, en = v.entry, st = v.stop, rr = v.rr, lg = v.dir === 'long', rm = cap * rk / 100, dist = Math.max(Math.abs(en - st), 0.05), q = Math.floor(rm / dist + 1e-9),
            pos = q * en, loss = q * dist, tgt = Math.max(lg ? en + rr * dist : en - rr * dist, 0), rew = q * Math.abs(tgt - en), ok = lg ? st < en : st > en;
        return { head: q, parts: null, sum: null, rows: null,
                 x: { hl: 'Units you can take', out: !ok, rm: r2(rm), dist: r2(dist), pos: r2(pos), loss: r2(loss), rew: r2(rew), tgt: r2(tgt), dirw: lg ? 'buy' : 'sell', wd: lg ? 'below' : 'above',
                      over: pos > cap ? ' That is more than your capital, so it needs margin or a smaller risk.' : '' },
                 split: spl('Loss at the stop', loss, 'Profit at the target', rew, r2),
                 tool: [['Money at risk', r2(rm)], ['Risk per unit (entry to stop)', r2(dist)], ['Units you can take', FM.num(q)], ['Position value', r2(pos)], ['Position as a share of your capital', FM.pct(pos / cap * 100)],
                        ['Target price', r2(tgt)], ['Loss if the stop is hit', r2(loss)], ['Profit at the target', r2(rew)]] };
      }
    };
    var K = {
      simple: function (v) {
        var P = v.amt, r = v.rate / 100, n = Math.floor(v.yrs), rows = [];
        for (var y = 1; y <= n; y++) rows.push([y, P, P * r * y, P + P * r * y, P, P * r * y]);
        return { head: rows[n - 1][3], parts: [P, rows[n - 1][2]], sum: null, rows: rows, x: {} };
      },
      goal: function (v) {
        var n = Math.floor(v.yrs), F = v.amt * Math.pow(1 + v.infl / 100, n), i = Math.pow(1 + v.rate / 100, 1 / 12) - 1, sip = F / ((Math.pow(1 + i, n * 12) - 1) / i * (1 + i)), rows = accum(sip, i, n);
        return { head: sip, parts: [rows[n - 1][1], rows[n - 1][2]], sum: F, rows: rows, x: {} };
      },
      retire: function (v) {   /* the plan runs to age 85 and the corpus earns 7% after retirement */
        var a = Math.floor(v.age), R = Math.floor(v.ret), f = v.infl / 100, n = Math.max(R - a, 1), N = Math.max(85 - R, 1), e = v.amt * Math.pow(1 + f, n) * 12, g = 1.07 / (1 + f) - 1,
            corpus = Math.abs(g) < 1e-9 ? e * N : e * (1 - Math.pow(1 + g, -N)) / g * (1 + g), i = Math.pow(1 + v.rate / 100, 1 / 12) - 1, sip = corpus / ((Math.pow(1 + i, n * 12) - 1) / i * (1 + i)), rows = accum(sip, i, n);
        return { head: corpus, parts: [rows[n - 1][1], rows[n - 1][2]], sum: sip, rows: rows, x: { mexp: rupee(e / 12), span: String(N) } };
      },
      infl: function (v) {
        var P = v.amt, r = v.rate / 100, n = Math.floor(v.yrs), rows = [];
        for (var y = 1; y <= n; y++) { var t = P * Math.pow(1 + r, y); rows.push([y, P, t - P, t, P, t - P]); }
        return { head: rows[n - 1][3], parts: [P, rows[n - 1][2]], sum: P / Math.pow(1 + r, n), rows: rows, x: {} };
      },
      epf: function (v) {   /* the employer's 12% less 8.33% of a wage up to 15,000 (the pension scheme); interest on each month's closing balance, added at the year end */
        var a = Math.floor(v.age), R = Math.floor(v.ret), n = Math.max(R - a, 1), r = v.rate / 100, bal = 0, inv = 0, rows = [];
        for (var y = 0; y < n; y++) {
          var sal = v.sal * Math.pow(1 + v.inc / 100, y), c = 0.12 * sal + (0.12 * sal - 0.0833 * Math.min(sal, 15000)), run = bal, it = 0;
          for (var m = 0; m < 12; m++) { run += c; it += run * r / 12; }
          inv += c * 12; bal = run + it; rows.push([y + 1, inv, bal - inv, bal, inv, bal - inv]);
        }
        return { head: bal, parts: [inv, bal - inv], sum: null, rows: rows, x: {} };
      },
      nps: function (v) {   /* contributions run to age 60 */
        var n = Math.max(60 - Math.floor(v.age), 1), i = Math.pow(1 + v.rate / 100, 1 / 12) - 1, rows = accum(v.amt, i, n), corpus = rows[n - 1][3], p = v.ann / 100;
        return { head: corpus, parts: [rows[n - 1][1], rows[n - 1][2]], sum: corpus * p * v.arate / 100 / 12, rows: rows, x: { lump: rupee(corpus * (1 - p)), annc: rupee(corpus * p) } };
      },
      ssy: function (v) {
        var r = v.rate / 100, bal = 0, inv = 0, rows = [];
        for (var y = 1; y <= 21; y++) { if (y <= 15) { inv += v.amt; bal += v.amt; } bal *= 1 + r; rows.push([y, inv, bal - inv, bal, inv, bal - inv]); }
        return { head: bal, parts: [inv, bal - inv], sum: null, rows: rows, x: { mat: String(Math.floor(v.age) + 21) } };
      },
      grow: function (v) {   /* SIP and step-up SIP: instalment at the start of the month, monthly rate (1 + r)^(1/12) - 1 */
        var P = v.amt, s = (v.step || 0) / 100, i = Math.pow(1 + v.rate / 100, 1 / 12) - 1, n = Math.floor(v.yrs), bal = 0, inv = 0, rows = [];
        for (var m = 1; m <= n * 12; m++) { var c = P * Math.pow(1 + s, Math.floor((m - 1) / 12)); inv += c; bal = (bal + c) * (1 + i); if (m % 12 === 0) rows.push([m / 12, inv, bal - inv, bal, inv, bal - inv]); }
        return { head: bal, parts: [inv, bal - inv], sum: null, rows: rows, x: {} };
      },
      lumpsum: function (v) {
        var P = v.amt, r = v.rate / 100, n = Math.floor(v.yrs), rows = [];
        for (var y = 1; y <= n; y++) { var t = P * Math.pow(1 + r, y); rows.push([y, P, t - P, t, P, t - P]); }
        return { head: rows[n - 1][3], parts: [P, rows[n - 1][3] - P], sum: null, rows: rows, x: {} };
      },
      fd: function (v) {
        var P = v.amt, r = v.rate / 100, n = Math.floor(v.yrs), rows = [];
        for (var y = 1; y <= n; y++) { var t = P * Math.pow(1 + r / 4, 4 * y); rows.push([y, P, t - P, t, P, t - P]); }
        return { head: rows[n - 1][3], parts: [P, rows[n - 1][3] - P], sum: null, rows: rows, x: {} };
      },
      rd: function (v) {
        var D = v.amt, g = Math.pow(1 + v.rate / 400, 1 / 3), n = Math.floor(v.yrs), bal = 0, inv = 0, rows = [];
        for (var m = 1; m <= n * 12; m++) { inv += D; bal = (bal + D) * g; if (m % 12 === 0) rows.push([m / 12, inv, bal - inv, bal, inv, bal - inv]); }
        return { head: bal, parts: [inv, bal - inv], sum: null, rows: rows, x: {} };
      },
      ppf: function (v) {
        var D = v.amt, r = v.rate / 100, n = Math.floor(v.yrs), bal = 0, inv = 0, rows = [];
        for (var y = 1; y <= n; y++) { inv += D; bal = (bal + D) * (1 + r); rows.push([y, inv, bal - inv, bal, inv, bal - inv]); }
        return { head: bal, parts: [inv, bal - inv], sum: null, rows: rows, x: {} };
      },
      swp: function (v) {
        var C = v.amt, W = v.w, i = Math.pow(1 + v.rate / 100, 1 / 12) - 1, n = Math.floor(v.yrs), bal = C, wd = 0, out = 0, rows = [];
        for (var m = 1; m <= n * 12; m++) { bal *= 1 + i; var w = Math.min(W, bal); bal -= w; wd += w; if (bal < 0.005 && !out) out = m; if (m % 12 === 0) rows.push([m / 12, wd, bal + wd - C, bal, wd, bal]); }
        return { head: bal, parts: [wd, bal], sum: C, rows: rows, x: { lasts: span(out), out: !!out } };
      },
      emi: function (v) {
        var P = v.amt, r = v.rate / 1200, N = Math.floor(v.yrs) * 12, e = r === 0 ? P / N : P * r * Math.pow(1 + r, N) / (Math.pow(1 + r, N) - 1), bal = P, ps = 0, ins = 0, rows = [];
        for (var m = 1; m <= N; m++) { var it = bal * r, pr = e - it; bal -= pr; ps += pr; ins += it; if (m % 12 === 0) { rows.push([m / 12, ps, ins, Math.max(bal, 0), ps, ins]); ps = ins = 0; } }
        return { head: e, parts: [P, e * N - P], sum: e * N, rows: rows, x: {} };
      },
      cagr: function (v) {
        var I = v.amt, F = v.fin, n = Math.floor(v.yrs), c = Math.pow(F / I, 1 / n) - 1, rows = [];
        for (var y = 1; y <= n; y++) { var t = I * Math.pow(1 + c, y); rows.push([y, I, Math.abs(t - I), t, Math.min(I, t), Math.abs(t - I)]); }
        return { head: c * 100, parts: [Math.min(I, F), Math.abs(F - I)], sum: F, rows: rows, x: { gain: F - I, out: F < I, loss: F < I } };
      }
    };
    for (var tk in T) K[tk] = T[tk];
    var hint = function (v) { var x, u; if (v >= 1e7) { x = v / 1e7; u = 'crore'; } else if (v >= 1e5) { x = v / 1e5; u = 'lakh'; } else if (v >= 1e3) { x = v / 1e3; u = 'thousand'; } else return ''; return '₹' + String(+x.toFixed(2)) + ' ' + u; };   /* an amount in words under its box */
    var t2 = function (x) { return String(+x.toFixed(2)); };
    var cr = function (v) { var c = v / 1e7; return c >= 1e5 ? t2(c / 1e5) + 'L Cr' : c >= 1e3 ? String(Math.round(c)).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + 'Cr' : t2(c) + 'Cr'; };   /* 4.26Cr, 16,700Cr, 1.67L Cr */
    var compact = function (v) { v = rnd(v); return '₹' + (v >= 1e7 ? cr(v) : v >= 1e5 ? t2(v / 1e5) + 'L' : v >= 1e3 ? t2(v / 1e3) + 'K' : v); };   /* ₹56.01L: the chart's key values */
    var axisL = function (v) { return v === 0 ? '0' : v >= 1e7 ? cr(v) : v >= 1e5 ? t2(v / 1e5) + 'L' : v >= 1e3 ? t2(v / 1e3) + 'K' : t2(v); };
    var nice = function (mx) { var raw = (mx > 0 ? mx : 1) / 4, p = Math.pow(10, Math.floor(Math.log10(raw))), f = raw / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * p; };   /* the financials chart's axis step */
    var chartIdx = function (n) { var st = Math.ceil(n / 8), o = []; for (var k = 0; k < n; k++) if ((k + 1) % st === 0 || k === n - 1) o.push(k); return o; };   /* never more than eight columns */
    var MILES = [1e5, 5e5, 1e6, 2.5e6, 5e6, 1e7, 2.5e7, 5e7, 1e8];
    $$('[data-ds-calculator]').forEach(function (c) {
      var js = $('script[data-ds-calc-spec]', c), spec; try { spec = JSON.parse(js.textContent); } catch (e) { return; }
      var put = function (n, t) { $$('[data-o="' + n + '"]', c).forEach(function (e) { e.textContent = t; }); };
      var copy = function (o, p) { var r = {}, k; for (k in o) r[k] = o[k]; for (k in p) r[k] = p[k]; return r; };
      function insights(res, w) {   /* a SIP's "what if" cards: a yearly step-up, waiting, the time to a milestone, today's money */
        var v = res.v, head = res.head, su = K.grow(copy(v, { step: 10 })).head, d = Math.max(1, rnd(v.yrs / 3)), wv = d >= v.yrs ? 0 : K.grow(copy(v, { yrs: v.yrs - d })).head, ms = 0, i;
        for (i = 0; i < MILES.length; i++) if (MILES[i] <= head) ms = MILES[i];
        if (!ms) ms = MILES[0];
        var q = Math.pow(1 + v.rate / 100, 1 / 12) - 1, bal = 0, m = 0;
        while (bal < ms && m < 1200) { m++; bal = (bal + v.amt) * (1 + q); }
        var x = copy(w, { su: rupee(su), su_pct: '+' + rnd((su / head - 1) * 100) + '%', wd: yrNum(d), w_val: rupee(wv), w_loss: rupee(head - wv), ms: ms < 1e7 ? '₹' + String(ms / 1e5) + ' lakh' : '₹' + String(ms / 1e7) + ' crore', ms_t: m >= 1200 ? 'Over 100 years' : span(m), real: rupee(head / Math.pow(1.06, v.yrs)) });
        var putI = function (n, t) { $$('[data-o="' + n + '"]').forEach(function (e) { e.textContent = t; }); };   /* the cards sit outside the calculator's card */
        spec.ins.forEach(function (t, k) { putI('i-l-' + k, fill(t.l, x)); putI('i-v-' + k, fill(t.v, x)); putI('i-n-' + k, fill(t.n, x)); });
      }
      function yrNum(n) { return n + (n === 1 ? ' year' : ' years'); }
      var seg = {};   /* the chips of a choice (data-seg): the value of the pressed one */
      $$('.ds-chips[data-seg]', c).forEach(function (g) { var b = $('[aria-pressed="true"]', g) || $('button', g); seg[g.getAttribute('data-seg')] = b.getAttribute('data-value'); });
      var paneUser = false;   /* a card with tabs for its workings (income tax: the new and the old regime) opens on the better one until the visitor picks */
      function setPane(i) {
        $$('[data-tabs]>button', c).forEach(function (x, k) { x.setAttribute('aria-pressed', k === i ? 'true' : 'false'); });
        $$('[data-pane-body]', c).forEach(function (p) { p.hidden = +p.getAttribute('data-pane-body') !== i; });
      }
      c.addEventListener('click', function (e) {
        var t = e.target.closest('[data-tabs]>button'); if (!t) return;
        paneUser = true; setPane(+t.getAttribute('data-pane'));
      });
      c.addEventListener('click', function (e) {
        var b = e.target.closest('.ds-chips[data-seg]>button'); if (!b) return;
        seg[b.parentNode.getAttribute('data-seg')] = b.getAttribute('data-value'); run();
      });
      function value(i) {
        if (i.t === 'seg') return seg[i.k];
        var n = $('[data-in="' + i.k + '"]', c), x = parseFloat(n.value);
        return Math.min(i.max, Math.max(i.min, isNaN(x) ? i.val : x));
      }
      var cn = $('.ds-bar-chart', c), cg = cn && $('.ds-bar-chart-grid', cn), cl = cn && $('.ds-bar-chart-cols', cn), off = { a: false, b: false }, cd = null, sel = 0;
      function paintChart() {   /* the financials chart: paired bars on a zero baseline, a right-hand axis, the year picked in the keys */
        var rows = cd.rows, idx = cd.idx, mx = 0, top, st, r;
        idx.forEach(function (k) { if (!off.a) mx = Math.max(mx, rows[k][4]); if (!off.b) mx = Math.max(mx, rows[k][5]); });
        top = nice(mx) * 4; st = top / 4;
        var al = [0, 1, 2, 3, 4].map(function (q) { return axisL(q * st); });
        cg.innerHTML = al.map(function (t, q) { return '<span style="--i:' + q + '">' + t + '</span>'; }).join('');
        cl.parentNode.style.setProperty('--axis', 'calc(var(--space-1) * ' + Math.max(10, Math.ceil((Math.max.apply(null, al.map(function (t) { return t.length; })) * 6.8 + 8) / 4)) + ')');   /* the axis column grows for 20,000Cr */
        if (cl.children.length !== idx.length) cl.innerHTML = idx.map(function () { return '<button type="button" aria-pressed="false"><i></i><i class="ds-bar-chart-pro"></i><span></span></button>'; }).join('');
        $$('button', cl).forEach(function (b, j) {
          var q = rows[idx[j]];
          b.setAttribute('aria-pressed', String(j === sel));
          b.setAttribute('aria-label', 'Year ' + q[0] + ': ' + nm[0] + ' ' + rupee(q[4]) + ', ' + nm[1] + ' ' + rupee(q[5]));
          b.style.setProperty('--r', (q[4] / top).toFixed(4)); b.style.setProperty('--p', (q[5] / top).toFixed(4)); $('span', b).textContent = 'Yr ' + q[0];
        });
        r = rows[idx[sel]];
        $('[data-o="cap"]', c).innerHTML = '<b>Year ' + r[0] + '</b> · ₹, K = thousand, L = lakh, Cr = crore';
        put('k-a', compact(r[4])); put('k-b', compact(r[5])); put('k-t', compact(r[spec.k3[1]]));
      }
      if (cn) cn.addEventListener('click', function (e) {
        var b = e.target.closest('.ds-bar-chart-cols>button'), key = e.target.closest('.ds-bar-chart-key');
        if (b) { sel = $$('button', cl).indexOf(b); paintChart(); }
        else if (key) {
          var n = key.getAttribute('data-series'), o = n === 'a' ? 'b' : 'a';
          if (!off[n] && off[o]) return;   /* one series always stays on */
          off[n] = !off[n]; key.setAttribute('aria-pressed', String(!off[n])); cn.classList.toggle('is-no-' + (n === 'a' ? 'rev' : 'pro'), off[n]); paintChart();
        }
      });
      var nm = spec.names;
      function run() {
        var v = {}; spec.inputs.forEach(function (i) { v[i.k] = value(i); });
        var res = K[spec.kind](v), w = {}, a = res.parts ? res.parts[0] : 0, b = res.parts ? res.parts[1] : 0, t = a + b, sb = t ? b / t * 100 : 0, sa = 100 - sb;
        res.v = v;
        var lo = spec.lo && res.x.loss ? spec.lo : null; nm = lo ? lo.names : spec.names;   /* a loss (a final value below the initial one): its own words, and orange */
        if (res.parts) { c.classList.toggle('is-loss', !!lo); put('n-0', nm[0]); put('n-1', nm[1]); put('dn', lo ? lo.dn : spec.dn); put('th-2', (lo ? lo.cols : spec.cols)[2]); put('kn-a', (lo ? lo.kn : spec.kn)[0]); put('kn-b', (lo ? lo.kn : spec.kn)[1]); }
        spec.inputs.forEach(function (i) { if (i.t === 'seg') return; w[i.k] = FM[i.f](v[i.k]); if (i.f === 'inr') put('hint-' + i.k, hint(v[i.k])); });
        w.head = FM[spec.hf](res.head); w.a = rupee(a); w.b = rupee(b); w.tot = rupee(t); w.sum = res.sum == null ? '' : rupee(res.sum);
        for (var k in res.x) w[k] = res.x[k];
        put('head-label', fill(spec.head, w)); put('head', w.head); put('sentence', fill(spec.alt && res.x.out ? spec.alt : spec.sentence, w));
        put('v-0', w.a); put('v-1', w.b); put('share', sb.toFixed(1) + '%'); put('sum', w.sum);
        if (res.tool) {
          res.tool.forEach(function (r, j) { put('tl-' + j, r[0]); put('t-' + j, r[1]); });
          if (res.pane != null && !paneUser) setPane(res.pane);
          if (res.viz) {   /* a comparison (income tax): each option's total with its note and bar, the best one marked, and the bars of each option's workings */
            res.viz.cmp.forEach(function (q, k) { var o = $('.ds-calculator-opt[data-pane="' + k + '"]', c); put('cv-' + k, q[0]); put('cc-' + k, q[1]); o.classList.toggle('is-best', res.pane === k); $('.ds-bar>i', o).style.setProperty('--v', q[2].toFixed(2) + '%'); });
            res.viz.bars.forEach(function (b, k) { b.forEach(function (p, j) { $('[data-bar="' + k + '-' + j + '"]>i', c).style.setProperty('--v', p.toFixed(2) + '%'); }); });
          }
          c.classList.toggle('is-loss', !!res.loss);   /* a profit or a loss: the answer and the second part turn orange */
          var sbx = $('[data-split]', c), sq = res.split;   /* the composition bar: the two parts of the whole, or hidden when this calculator has none for these inputs */
          if (sbx) {
            sbx.hidden = !sq;
            if (sq) {
              var pa = sq[0][2] / (sq[0][2] + sq[1][2]) * 100, sbi = $$('.ds-bar>i', sbx);
              put('sn-0', sq[0][0]); put('sv-0', sq[0][1]); put('sn-1', sq[1][0]); put('sv-1', sq[1][1]);
              sbi[0].style.setProperty('--v', pa.toFixed(2) + '%'); sbi[1].style.setProperty('--v', (100 - pa).toFixed(2) + '%');
              $('.ds-bar', sbx).setAttribute('aria-label', sq[0][0] + ' ' + sq[0][1] + ', ' + sq[1][0] + ' ' + sq[1][1]);
            } else { put('sn-0', ''); put('sv-0', ''); put('sn-1', ''); put('sv-1', ''); }
          }
        }
        var arcs = $$('.ds-donut-slice', c), bars = $$('.ds-legend .ds-bar', c);
        if (arcs[0]) { arcs[0].style.setProperty('--s', sa.toFixed(2)); arcs[0].style.setProperty('--o', '0.00'); }
        if (arcs[1]) { arcs[1].style.setProperty('--s', sb.toFixed(2)); arcs[1].style.setProperty('--o', sa.toFixed(2)); }
        if (bars[0]) bars[0].style.setProperty('--v', sa.toFixed(2) + '%'); if (bars[1]) bars[1].style.setProperty('--v', sb.toFixed(2) + '%');
        var dn = $('.ds-donut', c); if (dn) dn.setAttribute('aria-label', nm[0] + ' ' + w.a + ', ' + nm[1] + ' ' + w.b);
        if (cn) { cd = { rows: res.rows, idx: chartIdx(res.rows.length) }; sel = cd.idx.length - 1; paintChart(); }
        var tb = $('[data-o="rows"]', c);
        if (tb) tb.innerHTML = res.rows.map(function (r) { return '<tr><th scope="row">' + r[0] + '</th>' + [1, 2, 3].map(function (k) { return '<td><span class="ds-web-only">' + rupee(r[k]) + '</span><span class="ds-phone-only">' + compact(r[k]) + '</span></td>'; }).join('') + '</tr>'; }).join('');
        paintAll();
        if (spec.ins) insights(res, w);
      }
      var allBtn = $('[data-ds-calc-all]', c), allOn = false;   /* a table of more than 12 years shows the first ten and the last until "Show all" */
      function paintAll() {
        var tb = $('[data-o="rows"]', c); if (!tb || !allBtn) return;
        var n = tb.rows.length; allBtn.hidden = n <= 12; tb.classList.toggle('is-cut', n > 12 && !allOn);
        allBtn.textContent = allOn ? 'Show fewer years' : 'Show all ' + n + ' years'; allBtn.setAttribute('aria-expanded', allOn ? 'true' : 'false');
      }
      if (allBtn) allBtn.addEventListener('click', function () { allOn = !allOn; paintAll(); });
      var sliders = $$('.ds-slider', c).map(function (sl) {
        var n = $('input[type="number"]', sl), r = $('input[type="range"]', sl) || { style: { setProperty: function () {} }, addEventListener: function () {}, setAttribute: function () {}, min: 0, max: 1, value: 0, defaultValue: 0 }, lg = r.hasAttribute && r.hasAttribute('data-log'), lo = +n.min, hi = +n.max;   /* a typed field has no track: the stand-in keeps the same code path */
        /* data-log: the range holds a position from 0 to 1000 along a log scale, so a start of ₹1 lakh in a range of ₹1,000 to ₹1 crore is not jammed at the left end; the typed box holds the rupees, to two significant figures */
        var toPos = function (x) { x = Math.min(hi, Math.max(lo, x)); return lg ? Math.round(Math.log(x / lo) / Math.log(hi / lo) * 1000) : x; };
        var fromPos = function (q) { if (!lg) return q; var x = lo * Math.pow(hi / lo, q / 1000), m = Math.pow(10, Math.floor(Math.log10(x)) - 1); return Math.min(hi, Math.max(lo, Math.round(x / m) * m)); };
        var paint = function () { var a = +r.min, z = +r.max, x = Math.min(z, Math.max(a, +r.value)); r.style.setProperty('--p', ((x - a) / (z - a) * 100).toFixed(2) + '%'); if (lg) r.setAttribute('aria-valuetext', n.value); };
        n.addEventListener('focus', function () { setTimeout(function () { n.select(); }, 0); });   /* a tap on the box selects its number, so typing replaces it */
        n.addEventListener('keydown', function (e) { if (e.key === 'Enter') n.blur(); });   /* Enter closes the phone keyboard and shows the answer */
        r.addEventListener('input', function () { n.value = fromPos(+r.value); paint(); run(); });
        n.addEventListener('input', function () { var x = parseFloat(n.value); if (!isNaN(x)) { r.value = toPos(x); paint(); } run(); });
        n.addEventListener('change', function () { var x = parseFloat(n.value); x = isNaN(x) ? +n.defaultValue : Math.min(hi, Math.max(lo, x)); n.value = x; r.value = toPos(x); paint(); run(); });
        paint();
        return { n: n, r: r, paint: paint };
      });
      var rs = $('[data-ds-calc-reset]', c);   /* Reset: every input back to the page's starting value */
      if (rs) rs.addEventListener('click', function () { paneUser = false; sliders.forEach(function (s) { s.n.value = s.n.defaultValue; s.r.value = s.r.defaultValue; s.paint(); }); spec.inputs.forEach(function (i) { if (i.t === 'seg' && seg[i.k] !== i.val) $('.ds-chips[data-seg="' + i.k + '"] [data-value="' + i.val + '"]', c).click(); }); run(); });
      run();
    });
  }

  function initTabScroll() {   /* a row of page tabs wider than the screen opens with the current tab in view (a phone on the 4th or 5th tab) */
    $$('.ds-tabs').forEach(function (t) { var c = $('[aria-current="page"]', t); if (c && t.scrollWidth > t.clientWidth + 2) t.scrollLeft = Math.max(0, c.offsetLeft - (t.clientWidth - c.offsetWidth) / 2); });
  }
  /* ---------- dots: a field of dots behind a block; with a mouse the dots near the pointer swell and move aside. Drawn only while the pointer moves over the block, so a still page costs nothing.
     Without script, on a touch screen or with reduced motion the CSS pattern stays (components/dots) ---------- */
  function initDots() {
    var M = window.matchMedia;
    if (!M || !M('(pointer: fine)').matches || M('(prefers-reduced-motion: reduce)').matches) return;
    $$('canvas[data-ds-dots]').forEach(function (cv) {
      var ctx = cv.getContext('2d'), host = cv.parentElement, GAP = 12, LR = 160, ZOOM = 2.4, PUSH = 6;
      var dpr = Math.min(window.devicePixelRatio || 1, 2), w = 0, h = 0, dots = [], px = -1e4, py = -1e4, tx = -1e4, ty = -1e4, raf = 0, shown = true, color = '';
      function hash(a, b) { var n = 43758.5453 * Math.sin(127.1 * a + 311.7 * b); return n - Math.floor(n); }
      function draw() {
        ctx.clearRect(0, 0, w, h); ctx.fillStyle = color; ctx.beginPath();
        for (var i = 0; i < dots.length; i++) {
          var d = dots[i], x = d[0], y = d[1], r = d[2], dx = x - px, dy = y - py, dist = Math.sqrt(dx * dx + dy * dy);
          if (dist < LR) { var k = 1 - dist / LR; x += dx / (dist || 1) * k * k * PUSH; y += dy / (dist || 1) * k * k * PUSH; r *= 1 + k * (ZOOM - 1); }
          ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, 6.2832);
        }
        ctx.fill();
      }
      function size() {
        var b = cv.getBoundingClientRect(); w = b.width; h = b.height; if (!w || !h) return;
        cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        dots = []; for (var y = GAP / 2, j = 0; y < h; y += GAP, j++) for (var x = GAP / 2, i = 0; x < w; x += GAP, i++) dots.push([x, y, 1 - hash(i, j) * 0.4]);
        color = getComputedStyle(cv).color; cv.classList.add('is-on'); draw();
      }
      function frame() {
        raf = 0;
        if (tx < -999) { px = tx; py = ty; draw(); return; }   /* the pointer left: drop the lens */
        px += (tx - px) * 0.18; py += (ty - py) * 0.18; draw();
        if (Math.abs(tx - px) > 0.5 || Math.abs(ty - py) > 0.5) raf = requestAnimationFrame(frame);
      }
      function wake() { if (!raf && shown && !D.hidden) raf = requestAnimationFrame(frame); }
      D.addEventListener('pointermove', function (e) {
        if (e.pointerType !== 'mouse' || !shown) return;
        var b = cv.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top, inside = x >= 0 && x <= b.width && y >= 0 && y <= b.height;
        if (inside) { if (px < -999) { px = x; py = y; } tx = x; ty = y; wake(); } else if (tx > -999) { tx = ty = -1e4; wake(); }
      }, { passive: true });
      if (window.IntersectionObserver) new IntersectionObserver(function (en) { shown = en[0].isIntersecting; }).observe(host);
      if (window.ResizeObserver) new ResizeObserver(size).observe(cv); else window.addEventListener('resize', size);
      if (window.MutationObserver) new MutationObserver(function () { color = getComputedStyle(cv).color; draw(); }).observe(R, { attributes: true, attributeFilter: ['data-theme'] });
      size();
    });
  }

  /* ---------- past returns calculator: <div class="ds-card ds-returns" data-ds-returns> with a JSON block {"amounts": {mode: [default, min, max, step, label]}, "factors": {mode: {years: value per rupee put in}}}.
     Chips [data-r="mode"] and [data-r="years"], a ds-slider, outputs [data-o]; table rows carry data-y. ---------- */
  function initReturns() {
    $$('[data-ds-returns]').forEach(function (c) {
      var J; try { J = JSON.parse($('script[type="application/json"]', c).textContent); } catch (e) { return; }
      var num = $('input[type="number"]', c), rng = $('input[type="range"]', c), mode = 'sip', years = $('[data-r="years"] [aria-pressed="true"]', c).getAttribute('data-value'), kept = {};
      var rs = function (v) { return '\u20b9' + Math.round(v).toLocaleString('en-IN'); };
      var one = function (n, t) { var e = $('[data-o="' + n + '"]', c); if (e) e.textContent = t; };
      var tone = function (e, f) { var p = (f - 1) * 100; e.textContent = (p < 0 ? '\u2212' : '+') + Math.abs(p).toFixed(2) + '%'; e.classList.toggle('ds-change--up', p >= 0); e.classList.toggle('ds-change--down', p < 0); };
      function draw(amt) {
        var put = function (y) { return mode === 'sip' ? amt * 12 * y : amt; }, a = +rng.min, z = +rng.max;
        rng.value = amt; rng.style.setProperty('--p', ((Math.min(z, Math.max(a, amt)) - a) / (z - a) * 100).toFixed(2) + '%');
        one('invested', rs(put(+years))); one('value', rs(put(+years) * J.factors[mode][years])); tone($('[data-o="change"]', c), J.factors[mode][years]);
        var cols = $$('.ds-column[data-s]', c), vals = cols.map(function (li) { var k = li.getAttribute('data-s'), f = (k === 'fund' ? J.factors : J.against[k])[mode][years]; return [put(+years), put(+years) * f, f]; });
        var most = Math.max.apply(null, vals.map(function (v) { return Math.max(v[0], v[1]); }));
        $$('.ds-returns-cta a', c).forEach(function (a, i) { var on = (i === 0) === (mode === 'sip'); a.classList.toggle('ds-button--primary', on); a.classList.toggle('ds-button--secondary', !on); });
        var key = $('[data-o="losskey"]', c); if (key) key.hidden = !vals.some(function (v) { return v[1] < v[0]; });
        cols.forEach(function (li, i) {
          var v = vals[i], bar = $('.ds-column-bar', li), hi = Math.max(v[0], v[1]);
          li.classList.toggle('is-loss', v[1] < v[0]); $('b', li).textContent = v[1] < 1e7 ? rs(v[1]) : '\u20b9' + (v[1] / 1e7).toFixed(2) + ' Cr';
          bar.style.setProperty('--r', (hi / most).toFixed(3)); $('i', bar).style.setProperty('--in', (Math.min(v[0], v[1]) / hi).toFixed(3));
          tone($('small', li), v[2]);
        });
        var top = Math.max.apply(null, Object.keys(J.factors[mode]).map(function (y) { return put(+y) * Math.max(1, J.factors[mode][y]); }));
        $$('tbody tr', c).forEach(function (tr) { var y = tr.getAttribute('data-y'), f = J.factors[mode][y]; tr.classList.toggle('is-on', y === years); $('[data-o="put"]', tr).textContent = rs(put(+y)); $('[data-o="worth"]', tr).textContent = rs(put(+y) * f); tone($('[data-o="pct"]', tr), f); var b = $('.ds-returns-bar', tr); b.classList.toggle('is-loss', f < 1); b.children[0].style.setProperty('--w', (put(+y) / top).toFixed(3)); b.children[1].style.setProperty('--w', (put(+y) * f / top).toFixed(3)); });
      }
      var clamp = function (v) { var s = J.amounts[mode]; return Math.min(s[2], Math.max(s[1], v || s[0])); };
      rng.addEventListener('input', function () { num.value = rng.value; draw(+rng.value); });
      num.addEventListener('input', function () { if (+num.value >= J.amounts[mode][1]) draw(clamp(+num.value)); });
      num.addEventListener('change', function () { num.value = clamp(+num.value); draw(+num.value); });
      c.addEventListener('ds:change', function (e) {
        var g = e.target.getAttribute('data-r'); if (!g) return;
        var v = e.detail.value;
        if (g === 'years') years = v;
        else {
          kept[mode] = clamp(+num.value); mode = v; var s = J.amounts[mode];
          rng.min = num.min = s[1]; rng.max = num.max = s[2]; rng.step = s[3]; num.value = kept[mode] || s[0];
          one('label', s[4]); rng.setAttribute('aria-label', s[4] + ', slider'); one('min', rs(s[1])); one('max', rs(s[2]));
        }
        draw(clamp(+num.value));
      });
    });
  }

  /* ---------- compare similar funds: <div class="ds-compare" data-ds-compare>, boxes input[data-f], a [data-compare] button and a second table whose cells carry the same data-f. ---------- */
  function initCompare() {
    $$('[data-ds-compare]').forEach(function (c) {
      var btn = $('[data-compare]', c), side = document.getElementById(btn.getAttribute('aria-controls'));
      function draw() {
        var on = $$('input[data-f]', c).filter(function (i) { return i.checked; }).map(function (i) { return i.getAttribute('data-f'); });
        $$('[data-f]', side).forEach(function (e) { e.hidden = on.indexOf(e.getAttribute('data-f')) < 0; });
        btn.disabled = on.length < 2;
        if (on.length < 2) { side.hidden = true; btn.setAttribute('aria-expanded', 'false'); }
        btn.textContent = on.length < 2 ? 'Choose one more fund' : 'Compare ' + on.length + ' funds';
      }
      c.addEventListener('change', draw);
      btn.addEventListener('click', function () { side.hidden = !side.hidden; btn.setAttribute('aria-expanded', String(!side.hidden)); });
      draw();
    });
  }

  function init() { initTabScroll(); syncTheme(); initChips(); initChipFade(); initReveal(); initTop(); initClamp(); initSearch(); initTabPanels(); initSwitch(); initMore(); initCal(); initCollapse(); initLinked(); initMirror(); initSlides(); initMega(); initQuote(); initCalc(); initCalculator(); initReturns(); initCompare(); initSecbar(); initDots(); $$('[data-ds-fin]').forEach(fin); $$('[data-ds-chart]').forEach(chart); $$('[data-ds-globe]').forEach(globe); }
  if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', init); else init();
})();
