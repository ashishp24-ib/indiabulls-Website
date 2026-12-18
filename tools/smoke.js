/* Interaction smoke test, run by tools/smoke.py inside headless Chrome (gallery with ?smoke=1). Drives the real components and writes JSON into <pre id="smoke-result">. */
(function () {
  var res = [], D = document;
  function ok(name, pass, info) { res.push({ name: name, pass: !!pass, info: pass ? undefined : info }); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function $(s, r) { return (r || D).querySelector(s); }
  async function run() {
    await sleep(1500);
    var fig = $('[data-ds-chart]');
    ok('chart engine started', fig && fig.getAttribute('data-type') === 'line', fig && fig.outerHTML.slice(0, 120));
    var chips = $('#chips .ds-chips');   /* the chips component's own demo: groups further up the gallery sit off screen and glide when first drawn */
    ok('chip glide active', chips && chips.classList.contains('is-glide') && chips.style.getPropertyValue('--gw'), chips && chips.className);
    ok('reveal marked sections', $('div[data-reveal].is-in'), 'no section got is-in');
    // hover
    var plot = $('.ds-price-chart-plot', fig), b = plot.getBoundingClientRect();
    var xp = fig.getAttribute('data-ds-price') && D.querySelector(fig.getAttribute('data-ds-price')), xp0 = xp && xp.textContent;
    plot.dispatchEvent(new PointerEvent('pointermove', { clientX: b.left + b.width * .5, clientY: b.top + 50, bubbles: true }));
    ok('the page price follows the hover', !xp || xp.textContent !== xp0, xp && xp.textContent + ' vs ' + xp0);
    var tip = $('.ds-price-chart-tip', plot), price1 = $('[data-r="price"]', fig).textContent;
    ok('tooltip shows on hover', tip && !tip.hidden && tip.textContent.length > 4, tip && tip.textContent);
    ok('crosshair, dim layer and point show', !$('.ds-price-chart-cross', plot).hidden && !$('.ds-price-chart-dim', plot).hidden && !$('.ds-price-chart-point', plot).hidden);
    plot.dispatchEvent(new PointerEvent('pointerleave', { bubbles: true }));
    ok('the page price is restored after the hover', !xp || xp.textContent === xp0, xp && xp.textContent + ' vs ' + xp0);
    ok('tooltip hides on leave', tip.hidden);
    // keyboard
    plot.focus(); plot.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowLeft', bubbles: true }));
    ok('keyboard moves crosshair', !tip.hidden, 'tip hidden after ArrowLeft');
    plot.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
    ok('Escape clears crosshair', tip.hidden);
    // period switch
    var xBefore = $('.ds-price-chart-x', fig).textContent;
    $('[data-ds-chart-range] [data-value="1M"]', fig).click(); await sleep(200);
    ok('period switch redraws', fig.getAttribute('data-range') === '1M' && $('.ds-price-chart-x', fig).textContent !== xBefore, fig.getAttribute('data-range'));
    ok('period chip pressed', $('[data-ds-chart-range] [data-value="1M"]', fig).getAttribute('aria-pressed') === 'true' && $('[data-ds-chart-range] [data-value="1D"]', fig).getAttribute('aria-pressed') === 'false');
    ok('previous-close line only on 1D', !$('.ds-price-chart-ref', fig));
    // type switch
    $('[data-ds-chart-type] [data-value="candle"]', fig).click(); await sleep(200);
    ok('candle mode draws candles', $('.ds-price-chart-body', fig) && fig.getAttribute('data-type') === 'candle' && $('.ds-price-chart-dots', fig).hidden);
    plot.dispatchEvent(new PointerEvent('pointermove', { clientX: b.left + b.width * .3, clientY: b.top + 40, bubbles: true }));
    var inf2 = $('.ds-price-chart-info', plot); ok('candle hover shows O H L C in the info line, a price line and chip, and the time in the pill', inf2 && !inf2.hidden && /O .* H .* L .* C /.test(inf2.textContent) && !$('.ds-price-chart-hline', plot).hidden && !$('.ds-price-chart-chip', plot).hidden && /\d/.test(tip.textContent) && !/ O /.test(tip.textContent), inf2 && inf2.textContent + ' | ' + tip.textContent);
    $('[data-ds-chart-type] [data-value="line"]', fig).click(); await sleep(100);
    ok('back to line restores dotted fill', !$('.ds-price-chart-dots', fig).hidden && $('.ds-price-chart-line', fig));
    // bar chart
    var fin = D.querySelectorAll('[data-ds-fin]')[0];
    if (fin) {
      var cols = fin.querySelectorAll('.ds-bar-chart-cols>button'), cap0 = $('[data-fin="cap"]', fin).textContent, marg0 = $('[data-fin="margin"]', fin).textContent;
      cols[0].click(); await sleep(60);
      ok('financials selects a year', cols[0].getAttribute('aria-pressed') === 'true' && fin.querySelectorAll('.ds-bar-chart-cols>[aria-pressed="true"]').length === 1 && $('[data-fin="cap"]', fin).textContent !== cap0 && $('[data-fin="margin"]', fin).textContent !== marg0, $('[data-fin="cap"]', fin).textContent);
      var keyP = fin.querySelector('[data-series="pro"]'); keyP.click(); await sleep(60);
      ok('financials key hides profit', fin.classList.contains('is-no-pro') && keyP.getAttribute('aria-pressed') === 'false', fin.className);
      fin.querySelector('[data-series="rev"]').click(); await sleep(60);
      ok('financials keeps one series on', !fin.classList.contains('is-no-rev'), fin.className);
      keyP.click(); await sleep(60);
      var qbtn = fin.querySelector('[data-ds-fin-mode] [data-value="q"]');
      if (qbtn) { qbtn.click(); await sleep(120); ok('financials switches to quarterly', fin.querySelectorAll('.ds-bar-chart-cols>button').length === 8 && /Sep '26/.test($('[data-fin="cap"]', fin).textContent), $('[data-fin="cap"]', fin).textContent); }
    }
    var lk = D.querySelector('[data-ds-linked]');
    if (lk) { var row = lk.querySelectorAll('.ds-legend>li')[1]; row.dispatchEvent(new MouseEvent('mouseenter', { bubbles: false })); ok('legend row lights its arc and the centre', row.classList.contains('is-on') && lk.querySelectorAll('.ds-donut-slice.is-on').length === 1, row.className); row.dispatchEvent(new MouseEvent('mouseleave', { bubbles: false })); }
    if (window.DS && DS.announce) { DS.announce('test'); await sleep(120); var lv = D.querySelector('[aria-live="polite"].ds-sr-only'); ok('live region announces', lv && lv.textContent === 'test', lv && lv.textContent); }
    // tabs
    var tl = $('.ds-tabs[role="tablist"]');
    if (tl) {
      var tabs = tl.querySelectorAll('[role="tab"]');
      ok('tabs glide active', tl.classList.contains('is-glide') && tl.style.getPropertyValue('--gw'), tl.className);
      tabs[1].click(); await sleep(150);
      ok('tab click selects and shows its panel', tabs[1].getAttribute('aria-selected') === 'true' && tabs[0].getAttribute('aria-selected') === 'false' && !D.getElementById(tabs[1].getAttribute('aria-controls')).hidden && D.getElementById(tabs[0].getAttribute('aria-controls')).hidden);
      tabs[1].focus(); tabs[1].dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight', bubbles: true }));
      ok('arrow key moves to next tab', tabs[2].getAttribute('aria-selected') === 'true' && D.activeElement === tabs[2]);
      tabs[2].dispatchEvent(new KeyboardEvent('keydown', { key: 'Home', bubbles: true }));
      ok('Home goes to first tab', tabs[0].getAttribute('aria-selected') === 'true');
    }
    // accordion
    var acc = D.querySelectorAll('details.ds-accordion[name="faq"]');
    if (acc.length > 1) { acc[1].open = true; await sleep(100); ok('accordion with a shared name closes the others', acc[1].open && !acc[0].open); }
    // info marker
    var inf = $('.ds-info');
    if (inf) {
      var ib = $('button', inf), itip = $('.ds-info-tip', inf);
      ok('info tip hidden at rest', getComputedStyle(itip).display === 'none');
      ib.click(); await sleep(300);
      ok('info tap opens the tip', inf.classList.contains('is-open') && ib.getAttribute('aria-expanded') === 'true');
      var ir = itip.getBoundingClientRect();
      ok('info tip stays inside the screen', ir.left >= 0 && ir.right <= D.documentElement.clientWidth, JSON.stringify(ir));
      D.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
      ok('Escape closes the info tip', !inf.classList.contains('is-open') && ib.getAttribute('aria-expanded') === 'false');
    }
    // price tick
    var tk = $('#tick-demo');
    if (tk) {
      var up = $('[data-ds-set="#tick-demo"]'); up.click();
      ok('tick sets the new value and flashes up', tk.textContent === up.getAttribute('data-value') && tk.classList.contains('is-tick-up'), tk.className + ' ' + tk.textContent);
      $('[data-ds-set="#tick-demo"][data-value*="1,344"]').click();
      ok('tick flashes down on a lower value', tk.classList.contains('is-tick-down'), tk.className);
    }
    // back to top: hidden until scrolled one screen
    var tt = $('[data-ds-top]');
    if (tt) {
      ok('back to top hidden at the top', !tt.classList.contains('is-on') && getComputedStyle(tt).visibility === 'hidden');
      var sp = D.createElement('div'); sp.style.height = '20000px'; D.body.appendChild(sp);
      window.scrollTo(0, 15000); window.dispatchEvent(new Event('scroll')); await sleep(200);   /* headless draws no frames, so the scroll event is sent by hand */
      ok('back to top shows after scrolling', tt.classList.contains('is-on'), 'scrollY ' + window.pageYOffset);
      window.scrollTo(0, 0); sp.remove();
    }
    // toast
    if (window.DS && DS.toast) {
      DS.toast('Link copied'); await sleep(250);
      var tt2 = $('.ds-toast'); ok('toast shows the message', tt2 && tt2.classList.contains('is-on') && tt2.textContent === 'Link copied' && tt2.getAttribute('role') === 'status', tt2 && tt2.outerHTML);
    }
    // clamp
    var cl = D.querySelectorAll('.ds-clamp');
    if (cl.length > 1) {
      ok('clamp cuts long text and keeps the button', !cl[0].classList.contains('is-open') && !cl[0].classList.contains('is-short') && $('p', cl[0]).scrollHeight > $('p', cl[0]).clientHeight, 'long text not clamped');
      ok('clamp hides the button when text fits', cl[1].classList.contains('is-short'), cl[1].className);
      var cb = $('button', cl[0]); cb.click();
      ok('Read more opens and flips the label', cl[0].classList.contains('is-open') && cb.getAttribute('aria-expanded') === 'true' && cb.textContent === 'Read less');
      cb.click(); ok('Read less closes again', !cl[0].classList.contains('is-open') && cb.textContent === 'Read more');
    }
    // search results
    var sb = $('.ds-search>input[aria-controls="sr-demo"]');
    if (sb) {
      var sl = $('#sr-demo'); ok('search list closed at rest', sl.hidden && sb.getAttribute('aria-expanded') === 'false');
      sb.focus(); sb.value = 're'; sb.dispatchEvent(new Event('input', { bubbles: true }));
      var vis = sl.querySelectorAll('[role="option"]:not([hidden])');
      ok('typing opens the list and filters rows', !sl.hidden && sb.getAttribute('aria-expanded') === 'true' && vis.length >= 1 && vis.length < 4, vis.length + ' visible');
      sb.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowDown', bubbles: true }));
      ok('arrow down selects a row', vis[0].getAttribute('aria-selected') === 'true' && sb.getAttribute('aria-activedescendant') === vis[0].id);
      sb.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
      ok('Escape closes the list', sl.hidden);
      sb.value = 'xyz'; sb.dispatchEvent(new Event('input', { bubbles: true }));
      ok('no match shows the empty row', !$('[data-ds-empty]', sl).hidden && sl.querySelectorAll('[role="option"]:not([hidden])').length === 0);
      $('.ds-search>button', sb.parentNode).click();
      ok('clear empties the field and closes the list', sb.value === '' && sl.hidden);
    }
    // icon toggle
    var tg = $('.ds-icon-button[aria-pressed]:not([data-ds-theme-toggle])'); if (tg) { var was = tg.getAttribute('aria-pressed'); tg.click(); ok('icon toggle flips aria-pressed', tg.getAttribute('aria-pressed') !== was); tg.click(); }
    // count up
    var cn = $('[data-ds-count]');
    if (cn) { cn.scrollIntoView({ block: 'center' }); window.dispatchEvent(new Event('scroll'));   // the count starts when it scrolls into view
      var want = (cn.getAttribute('data-prefix') || '') + Number(cn.getAttribute('data-ds-count')).toFixed(parseInt(cn.getAttribute('data-dec') || '0', 10)) + (cn.getAttribute('data-suffix') || ''); for (var k = 0; k < 8 && cn.textContent.replace(/,/g, '') !== want; k++) await sleep(500); ok('count-up ends on the real value', cn.textContent.replace(/,/g, '') === want, cn.textContent + ' vs ' + want); }
    // theme
    var th = $('[data-ds-theme-toggle]'), t0 = D.documentElement.getAttribute('data-theme'); th.click(); await sleep(800);
    ok('theme toggle flips theme', D.documentElement.getAttribute('data-theme') !== t0, D.documentElement.getAttribute('data-theme'));
    ok('theme toggle updates label', /Switch to (light|dark) theme/.test(th.getAttribute('aria-label')));
    await sleep(900); ok('theme switch leaves no transition class behind', !D.documentElement.classList.contains('ds-vt-theme'));
    var fig = $('.ds-price-chart.is-in'), em = fig && fig.querySelector('.ds-price-chart-mark--end');
    var rb = fig && fig.querySelector('[data-ds-chart-range] [data-value]:not([aria-pressed="true"])');
    if (rb) { rb.click(); await sleep(60); var sv = fig.querySelector('.ds-price-chart-plot>svg'); var an = sv ? sv.getAnimations().map(function (a) { return a.animationName; }) : []; ok('chart: a period change redraws the line (v1 draw) and the dotted fade wipes in', fig.hasAttribute('data-replay') && an.indexOf('ds-chart-draw') > -1 && fig.querySelector('.ds-price-chart-dots').getAnimations().some(function (a) { return a.animationName === 'ds-chart-wipe'; }), an.join(',')); }
    em = fig && fig.querySelector('.ds-price-chart-mark--end');
    if (em) ok('chart: end dot pops in and its ring pulses', /ds-chart-pop/.test(getComputedStyle(em).animationName) && /ds-chart-live/.test(getComputedStyle(em, '::after').animationName), getComputedStyle(em).animationName + ' / ' + getComputedStyle(em, '::after').animationName);
    var pre = D.createElement('pre'); pre.id = 'smoke-result'; pre.textContent = JSON.stringify(res); D.body.appendChild(pre);
  }
  window.addEventListener('load', function () { run().catch(function (e) { res.push({ name: 'script error', pass: false, info: String(e && e.stack || e) }); var pre = D.createElement('pre'); pre.id = 'smoke-result'; pre.textContent = JSON.stringify(res); D.body.appendChild(pre); }); });
})();
