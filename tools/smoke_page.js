/* Page smoke test, run by tools/smoke.py inside headless Chrome on a test copy of each built page (?smoke=1). Drives the page as a visitor would; writes JSON into <pre id="smoke-result">. */
(function () {
  var res = [], D = document;
  function ok(name, pass, info) { res.push({ name: 'page: ' + name, pass: !!pass, info: pass ? undefined : info }); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function $(s, r) { return (r || D).querySelector(s); }
  function $$(s, r) { return [].slice.call((r || D).querySelectorAll(s)); }
  async function run() {
    await sleep(1500);
    ok('one h1', $$('h1').length === 1, $$('h1').length);
    ok('every section has an h2', $$('main>section:not(#top)').every(function (s) { return $('h2', s); }));
    var ldj; try { ldj = JSON.parse($('script[type="application/ld+json"]').textContent); } catch (e) { ldj = null; }
    ok('JSON-LD parses', !!ldj);
    var ld = ldj && ldj['@graph'].filter(function (n) { return n['@type'] === 'FAQPage'; })[0], faq = $$('#faq details');
    ok('FAQ in the markup matches the JSON-LD (or neither exists)', ld ? faq.length === ld.mainEntity.length && faq.every(function (d, i) { return $('summary', d).textContent.trim() === ld.mainEntity[i].name && $('p', d).textContent.trim() === ld.mainEntity[i].acceptedAnswer.text; }) : faq.length === 0, faq.length);
    var ptl = $$('#pagetabs a');
    if (ptl.length) ok('page tabs link every page of the family and mark this one', ptl.length >= 2 && $$('#pagetabs a[aria-current="page"]').length === 1, ptl.length);
    var visible = function (sel, root) { return $$(sel, root).filter(function (r) { return !r.hidden; }); };
    if ($('#shareholding')) {
    // shareholding quarter chips switch panels
    var sw = $('[data-ds-switch]'), bs = $$('button', sw), p0 = D.getElementById(bs[0].getAttribute('aria-controls')), p1 = D.getElementById(bs[1].getAttribute('aria-controls'));
    ok('shareholding shows only the latest quarter at first', !p0.hidden && p1.hidden);
    bs[1].click(); await sleep(80);
    ok('quarter chip switches the panel', p0.hidden && !p1.hidden, 'p0 ' + p0.hidden + ' p1 ' + p1.hidden);
    bs[0].click();
    // See more
    var more = $$('[data-ds-more]'); 
    ok('tables hide rows beyond the first four', more.every(function (b) { return $$('tbody tr', b).filter(function (r) { return !r.hidden; }).length === 4; }), more.length);
    var mb = $('[data-ds-more-btn]', more[0]); mb.click(); await sleep(50);
    ok('See more shows every row and the button reads See less', $$('tbody tr', more[0]).every(function (r) { return !r.hidden; }) && !mb.hidden && /See less/.test(mb.textContent) && mb.getAttribute('aria-expanded') === 'true');
    mb.click(); await sleep(50);
    ok('See less folds the table back to its first rows', $$('tbody tr', more[0]).filter(function (r) { return !r.hidden; }).length === 4 && !/See less/.test(mb.textContent) && mb.getAttribute('aria-expanded') === 'false');
    mb.click(); await sleep(50);
    // financials: yearly only; a year click moves the readout; net margin shows its change from the year before
    ok('financials is yearly only (no period switch)', !$('#financials [data-ds-fin-mode]'));
    var fb = $$('#financials .ds-bar-chart-cols>button'); fb[0].click(); await sleep(60);
    ok('a year click moves the readout to that year', /FY22/.test($('#financials [data-fin="cap"]').textContent) && fb[0].getAttribute('aria-pressed') === 'true' && !$('#financials [data-fin="marg"]'));
    fb[fb.length - 1].click(); await sleep(60);
    ok('net margin shows its change from the year before', !!$('#financials [data-fin="marg"]'));
    }
    // chart periods incl. the derived 6M and 5Y
    var fig = $('[data-ds-chart]'), rng = fig && $('[data-ds-chart-range]', fig);
    if (fig && rng && $('[data-value="6M"]', rng)) for (var k of ['6M', '5Y', '1D'].filter(function (x) { return $('[data-value="' + x + '"]', rng); })) { var b = $('[data-value="' + k + '"]', rng); b.click(); await sleep(150); ok('chart period ' + k + ' draws', fig.getAttribute('data-range') === k && $('.ds-price-chart-line', fig), fig.getAttribute('data-range')); }
    // gold rate page: purity and weight chips drive the quote and the chart, the calculators answer, quick picks set their input, the city list is real links
    var gq = $('[data-ds-quote]');
    if (gq) {
      var gR = JSON.parse($('[data-ds-rates]').textContent).rates, gpr = $('[data-q="price"]', gq), gp0 = gpr.textContent, ghi = $('.ds-price-chart-tag--high b', gq), gh0 = ghi && ghi.textContent, num = function (s) { return s.replace(/,/g, ''); };
      var qs = function (n, v) { var e = $('[data-ds-quote-pick="' + n + '"]', gq); if (e.tagName === 'SELECT') { e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); } else $('[data-value="' + v + '"]', e).click(); };
      var gJ = JSON.parse($('[data-ds-rates]').textContent), gU = gJ.unit === undefined ? 'K' : gJ.unit, gk0 = gJ.ref || '24', gk1 = Object.keys(gR).filter(function (k) { return k !== gk0; })[0];   /* gold: 24K and 22K; silver: 999 and 925 */
      qs('karat', gk1); await sleep(120);
      ok('gold: picking another purity changes the price and the per line names it', gpr.textContent !== gp0 && $('[data-q="per"]', gq).textContent.indexOf(gk1 + gU + ' · ') === 0, gpr.textContent + ' ' + $('[data-q="per"]', gq).textContent);
      qs('grams', '100'); await sleep(150);
      ok('gold: 22K for 100 g is the 22K rate times 100, and the unit follows', Math.abs(num(gpr.textContent).slice(1) - gR[gk1] * 100) < .01 && /100 grams/.test($('[data-q="per"]', gq).textContent), gpr.textContent + ' ' + $('[data-q="per"]', gq).textContent);
      ghi = $('.ds-price-chart-tag--high b', gq);   /* the chart redraws its tags, so look the node up again */
      ok('gold: the chart is rescaled to the choice', !!ghi && ghi.textContent !== gh0, gh0 + ' vs ' + (ghi && ghi.textContent));
      var grn = $$('[data-ds-chart-range] [data-value]', gq).map(function (b) { return b.getAttribute('data-value'); });
      ok('gold: the chart offers 10D, 1M, 3M, 6M, 1Y, 3Y and 5Y', grn.join() === '10D,1M,3M,6M,1Y,3Y,5Y', grn.join());
      for (var gk of grn) { $('[data-ds-chart-range] [data-value="' + gk + '"]', gq).click(); await sleep(150); ok('gold: chart period ' + gk + ' draws', gq.querySelector('[data-ds-chart]').getAttribute('data-range') === gk && $('.ds-price-chart-line', gq), gk); }
      var gi = function (id, v) { var e = D.getElementById(id); e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); };
      if ($('[data-ds-calc="cost"]')) {   /* the calculators live on the Calculator tab */
      gi('cost-grams', '100'); await sleep(60);
      ok('gold: the cost calculator prices 100 g of 24K and adds GST on top', num($('[data-o="base-phys"]').textContent) === '₹' + Math.round(gR[gk0] * 100) && num($('[data-o="total-phys"]').textContent) !== num($('[data-o="base-phys"]').textContent) && /100 g/.test($('[data-o="head-phys"]').textContent), $('[data-o="base-phys"]').textContent + ' ' + $('[data-o="head-phys"]').textContent);
      var gpv = $$('[data-ds-preset="#cost-grams"] [aria-pressed="false"]')[0].getAttribute('data-value'); $('[data-ds-preset="#cost-grams"] [data-value="' + gpv + '"]').click(); await sleep(60);
      ok('gold: a quick-pick chip sets its input and the result follows', D.getElementById('cost-grams').value === gpv && num($('[data-o="base-phys"]').textContent) === '₹' + Math.round(gR[gk0] * +gpv), D.getElementById('cost-grams').value + ' ' + $('[data-o="base-phys"]').textContent);
      gi('cost-grams', '7'); ok('gold: typing a value no chip holds leaves every chip unpressed', $$('[data-ds-preset="#cost-grams"] [aria-pressed="true"]').length === 0);
      var gt0 = num($('[data-o="total-phys"]').textContent); $('[data-in="gst"] [data-value="0"]').click(); await sleep(60);
      ok('gold: leaving GST out lowers the total and says so', num($('[data-o="total-phys"]').textContent) !== gt0 && $('[data-o="gst-phys"]').textContent === 'Left out', $('[data-o="gst-phys"]').textContent);
      $('[data-in="gst"] [data-value="1"]').click(); await sleep(60);
      }
      if ($('[data-ds-chipfilter="#ten-day"]')) {   /* Price history: per 10 grams or per gram */
      var tcs = $$('[data-ds-chipfilter="#ten-day"] [data-value]').map(function (b) { return b.getAttribute('data-value'); }), tc1 = tcs[tcs.length - 1];
      $('[data-ds-chipfilter="#ten-day"] [data-value="' + tc1 + '"]').click(); await sleep(60);
      var tv = $$('#ten-day tbody tr').filter(function (r) { return !r.hidden; });
      ok('gold: the 10-day table switches to per gram', tv.length === 10 && tv.every(function (r) { return r.getAttribute('data-filter') === tc1; }), tv.length + '');
      $('[data-ds-chipfilter="#ten-day"] [data-value="' + tcs[0] + '"]').click(); await sleep(60);
      }
      if ($('[data-ds-calc="cost"]')) {
      gi('bud-amt', String(gR[gk0] * 10)); await sleep(60);
      ok('gold: rupees to grams (the price of 10 g is 10 g)', $('[data-ds-calc="budget"] [data-o="grams"]').textContent === '10.000 g', $('[data-ds-calc="budget"] [data-o="grams"]').textContent);
      if ($('[data-ds-calc="loan"]')) {   /* gold only: a silver page has no loan */
      gi('loan-ltv', '80'); D.getElementById('loan-ltv').dispatchEvent(new Event('change', { bubbles: true })); await sleep(60);
      ok('gold: the loan value is the 22K value times the loan-to-value ratio', num($('[data-ds-calc="loan"] [data-o="loan"]').textContent) === '₹' + Math.round(gR['22'] * 25 * .8) && /80%/.test($('[data-ds-calc="loan"] [data-o="ltv"]').textContent), $('[data-ds-calc="loan"] [data-o="loan"]').textContent);
      }
      }
      var gc = $('select[data-ds-go]'), gco = gc ? $$('option', gc) : [];
      var gcr = gco.filter(function (o) { return o.value; });   /* a state or India page shows 'Choose a city' first */
      ok('gold: the city list holds real page links and marks this city', gcr.length >= 10 && gcr.every(function (o) { return /^\/(gold|silver)-rates\/(gold|silver)-rate-today-in-/.test(o.value); }) && (gc.value ? D.querySelector('link[rel="canonical"]').href.indexOf(gc.value + '/') > -1 || D.querySelector('link[rel="canonical"]').href.slice(-gc.value.length) === gc.value : gc.selectedOptions[0].disabled), gco.length);
    }
    // exchange label cycles and the bottom bar follows
    var ex = $('[data-ds-cycle]');
    if (ex) { ex.click(); await sleep(50);
    ok('exchange switch cycles the label', /BSE/.test(ex.textContent) && /BSE/.test($('[data-ds-cycle-mirror]').textContent), ex.textContent);
    ex.click(); }
    // accordion: one FAQ open at a time
    var d = $$('#faq details'); if (d.length > 1) { d[1].open = true; await sleep(80); ok('only one FAQ open at a time', $$('#faq details[open]').length === 1, $$('#faq details[open]').length); }
    // ---- the four sibling pages
    if ($('#tech-summary')) {
      var tb = $$('#tech-summary [data-ds-switch] button'), t0 = D.getElementById(tb[0].getAttribute('aria-controls')), t3 = D.getElementById(tb[3].getAttribute('aria-controls'));
      ok('technicals: shows the 1D meters first', !t3.hidden && t0.hidden && $('.ds-gauge', t3) && $$('.ds-meter', t3).length === 2);
      tb[0].click(); await sleep(80);
      ok('technicals: a timeframe chip switches the gauge and meters', !t0.hidden && t3.hidden);
      var pb = $$('#pivots [data-ds-switch] button'); pb[1].click(); await sleep(80);
      ok('technicals: a pivot method chip switches the table', !D.getElementById(pb[1].getAttribute('aria-controls')).hidden && D.getElementById(pb[0].getAttribute('aria-controls')).hidden);
      if ($('#vol')) ok('technicals: delivery columns are drawn', $$('#vol .ds-column').length === 5);
    }
    if ($('#events-list')) {
      var ec = $$('#events-list [data-ds-chipfilter] button'), allr = $$('#evlist .ds-event').length, dv = ec.filter(function (b) { return b.getAttribute('data-value') === 'dividends'; })[0];
      ok('events: rows are printed', allr > 3, allr);
      dv.click(); await sleep(80);
      ok('events: the Dividends chip hides other event types', $$('#evlist .ds-event').filter(function (r) { return !r.hidden; }).every(function (r) { return /dividends/.test(r.getAttribute('data-filter')); }) && $$('#evlist .ds-event').some(function (r) { return r.hidden; }));
      ok('events: a year with no match hides its heading', $$('[data-ds-filter-group]').every(function (g) { return g.hidden === !$('.ds-event:not([hidden])', g); }));
      ec[0].click(); await sleep(80);
      ok('events: All shows every event again', $$('#evlist .ds-event').every(function (r) { return !r.hidden; }));
      ok('events: dividend columns are drawn', $$('#dividends .ds-column').length >= 3);
    }
    if ($('#news-list')) ok('news: headlines are printed', $$('.ds-news>li').length >= 3);
    if ($('#chain')) {
      var ch = $('#chain .ds-chain'), far = $$('tr[data-far]', ch), fb = $('[data-ds-expand-btn]', ch);
      ok('f&o: strikes far from the price start hidden', far.length > 0 && far.every(function (r) { return r.offsetParent === null; }));
      fb.click(); await sleep(60);
      ok('f&o: Show all strikes shows them', far.every(function (r) { return r.offsetParent !== null; }) && fb.getAttribute('aria-expanded') === 'true');
      fb.click(); await sleep(60);
      ok('f&o: Show fewer strikes hides them again', far.every(function (r) { return r.offsetParent === null; }));
      var tbd = $('#top-opts tbody'), ob = $('#top-opts th button[data-key="o"]'); ob.click(); await sleep(60);
      var oiv = $$('tr', tbd).map(function (r) { return parseFloat(r.getAttribute('data-o')); });
      ok('f&o: sorting by OI puts the largest first', oiv.every(function (v, i) { return i === 0 || oiv[i - 1] >= v; }) && ob.parentNode.getAttribute('aria-sort') === 'descending');
      ob.click(); await sleep(60);
      oiv = $$('tr', tbd).map(function (r) { return parseFloat(r.getAttribute('data-o')); });
      ok('f&o: a second click flips the order', oiv.every(function (v, i) { return i === 0 || oiv[i - 1] <= v; }));
      $$('#top-options .ds-chips button').filter(function (b) { return b.getAttribute('data-value') === 'put'; })[0].click(); await sleep(60);
      ok('f&o: the Put chip hides calls', $$('tr[data-filter="call"]', tbd).every(function (r) { return r.hidden; }) && $$('tr[data-filter="put"]', tbd).every(function (r) { return !r.hidden; }));
    }
    // section bar: appears under the header once the element it watches (the page tabs, or the first section on a plain bar) has scrolled away; sections and page menu match this page
    var sbar = $('.ds-secbar'), watch = sbar && D.querySelector(sbar.getAttribute('data-ds-watch')), plain = sbar && sbar.classList.contains('ds-secbar--plain');
    var pages = sbar && !$('.ds-secbar-list', sbar) && $('.ds-link-list', sbar);   /* a bar of links to sibling pages (the market lists) in place of this page's sections */
    if (sbar) {
    if (pages) ok('section bar (page links): at least two links, all to pages, and one marks this page', $$('a', pages).length >= 2 && $$('a', pages).every(function (a) { return a.getAttribute('href').charAt(0) !== '#'; }) && $$('a[aria-current="page"]', pages).length === 1);
    else ok('section bar: one link per section, all pointing at real sections', $$('.ds-secbar-list a').length >= 2 && $$('.ds-secbar-list a').every(function (a) { return D.getElementById(a.getAttribute('href').slice(1)); }));
    if (plain) ok('section bar (plain): no page menu, and it watches an element on the page', !$('.ds-secbar-pg', sbar) && !!watch);
    else ok('section bar: page menu lists the same pages as the page tabs and marks this one', $$('.ds-secbar-menu a').length === ptl.length && $$('.ds-secbar-menu a[aria-current="page"]').length === 1 && $('.ds-secbar-pg').textContent.trim() === $('#pagetabs [aria-current="page"]').textContent.trim());
    ok('section bar: hidden at the top of the page', !sbar.classList.contains('is-on'));
    window.scrollTo(0, watch.getBoundingClientRect().top + window.pageYOffset + 300); window.dispatchEvent(new Event('scroll')); await sleep(300);
    var reached = watch.getBoundingClientRect().top <= parseFloat(getComputedStyle(sbar).top);   /* a short page may not scroll far enough to take the watched element under the header */
    ok('section bar: shows once the watched element scrolls away (stays hidden if it never does)', reached ? (sbar.classList.contains('is-on') && getComputedStyle(sbar).position === 'fixed') : !sbar.classList.contains('is-on'));
    if (!pages) ok('section bar: marks one section',$$('.ds-secbar-list a[aria-current]').length === 1);
    window.scrollTo(0, 0); window.dispatchEvent(new Event('scroll')); await sleep(300);
    }
    // past returns: a new amount and the one-time mode change the answer
    var ret = $('[data-ds-returns]');
    if (ret) ok('past returns: the table of periods starts closed, under two invest buttons', !$('details', ret).open && $$('.ds-returns-cta a', ret).length === 2);
    if (ret) { $('[data-r="mode"] [data-value="once"]', ret).click(); await sleep(100); ok('past returns: one-time makes its own button the green one', $$('.ds-returns-cta a', ret)[1].classList.contains('ds-button--primary')); $('[data-r="mode"] [data-value="sip"]', ret).click(); await sleep(100); }
    if (ret) {
      var rv = function () { return $('[data-o="value"]', ret).textContent; }, rr = $('input[type="range"]', ret), v0 = rv();
      rr.value = 10000; rr.dispatchEvent(new Event('input', { bubbles: true }));
      ok('past returns: the slider changes the value and the invested amount', rv() !== v0 && $('[data-o="invested"]', ret).textContent === '\u20b93,60,000');
      var cols = $$('.ds-column b', ret).map(function (b) { return b.textContent; });
      var series = Object.keys(JSON.parse($('script[type="application/json"]', ret).textContent).against).length + 1;
      ok('past returns: the chart follows the amount and shows the fund beside each comparison', series > 1 && cols.length === series && cols[0] === rv());
      $('[data-r="mode"] [data-value="once"]', ret).click(); await sleep(100);
      ok('past returns: one-time takes its own amount', $('[data-o="invested"]', ret).textContent === '\u20b950,000');
      $('[data-r="mode"] [data-value="sip"]', ret).click(); await sleep(100);
      ok('past returns: back to SIP keeps the amount', $('[data-o="invested"]', ret).textContent === '\u20b93,60,000');
    }
    // compare similar funds: the button opens the chosen funds side by side; one fund alone cannot be compared
    var cmp = $('[data-ds-compare]');
    if (cmp) {
      var cb = $('[data-compare]', cmp), side = document.getElementById(cb.getAttribute('aria-controls')), box = $$('input[data-f]', cmp)[1];
      cb.click(); await sleep(100);
      ok('compare: the chosen funds show side by side', !side.hidden && cb.getAttribute('aria-expanded') === 'true');
      box.click(); await sleep(100);
      ok('compare: with one fund the button is off and the table closes', cb.disabled && side.hidden);
      box.click(); cb.click(); await sleep(100);
    }
    // a long split folds: See more shows the rest of the list
    var fold = $('[data-ds-more]:has(.ds-legend-card)');
    if (fold) {
      var hid = function () { return $$('.ds-legend>li', fold).filter(function (li) { return getComputedStyle(li).display === 'none'; }).length; }, was = hid();
      $('[data-ds-more-btn]', fold).click(); await sleep(100);
      ok('long split: See more shows every row', was > 0 && hid() === 0);
      $('[data-ds-more-btn]', fold).click(); await sleep(100);
    }
    // price mirror
    if ($('#price')) ok('bottom bar copies the price', $('.ds-bottom-bar [data-ds-mirror]').textContent === $('#price').textContent);
    // ---- indices: All indices (filter, sort, row links, Indian / Global tabs, globe) and Other indices on an index page
    if ($('#in-rows')) {
      var irows = function () { return $$('#in-rows tbody tr'); }, ich = $$('[data-ds-chipfilter="#in-rows"] button');
      ok('indices: every row is printed with a link to its index', irows().length >= 10 && irows().every(function (r) { return $('a[href^="/indices/"]', r); }), irows().length);
      ich.filter(function (b) { return b.getAttribute('data-value') === 'bse'; })[0].click(); await sleep(80);
      ok('indices: the BSE chip shows only BSE indices', irows().filter(function (r) { return !r.hidden; }).every(function (r) { return (' ' + r.getAttribute('data-filter') + ' ').indexOf(' bse ') > -1; }) && irows().some(function (r) { return r.hidden; }));
      ich[0].click(); await sleep(80);
      ok('indices: All shows every index again', irows().every(function (r) { return !r.hidden; }));
      var nb = $('#in-rows th button[data-key="n"]'); nb.click(); await sleep(60);
      var nm = irows().map(function (r) { return r.getAttribute('data-n'); });
      ok('indices: sorting by name goes A to Z first', nm.every(function (v, i) { return i === 0 || nm[i - 1].localeCompare(v) <= 0; }) && nb.parentNode.getAttribute('aria-sort') === 'ascending');
      var vb = $('#in-rows th button[data-key="p"]'); vb.click(); await sleep(60);
      var vv = irows().map(function (r) { return parseFloat(r.getAttribute('data-p')); });
      ok('indices: sorting by value puts the largest first', vv.every(function (v, i) { return i === 0 || vv[i - 1] >= v; }));
      $('#tab-gl').click(); await sleep(120);
      ok('indices: the Global tab shows the global panel and names it in the address', !$('#p-gl').hidden && $('#p-in').hidden && location.hash === '#global');
      var cvs = $('[data-ds-globe] canvas');
      ok('indices: the globe canvas is sized', cvs && cvs.width > 0 && cvs.clientWidth > 0);
      var gr = $$('#gl-rows tbody tr')[0]; $('td', gr).click(); await sleep(120);
      ok('indices: a global row selects its market beside the globe', $('[data-g="n"]').textContent === gr.getAttribute('data-n') && gr.classList.contains('is-selected'), $('[data-g="n"]').textContent);
      $$('#gl-chips button').filter(function (b) { return b.getAttribute('data-value') === 'europe'; })[0].click(); await sleep(120);
      ok('indices: a region chip filters the table and presses its region row', $$('#gl-rows tbody tr').filter(function (r) { return !r.hidden; }).every(function (r) { return r.getAttribute('data-filter') === 'europe'; }) && $('.ds-globe-regions [data-value="europe"]').getAttribute('aria-pressed') === 'true');
      $('#tab-in').click(); await sleep(60); history.replaceState(null, '', location.pathname + location.search);
    }
    if ($('#peers [data-ds-rowlink]')) {
      var pv = $('#peers th button[data-key="p"]'); pv.click(); await sleep(60);
      var shown = $$('#peers tbody tr').filter(function (r) { return !r.hidden; }), pp = $$('#peers tbody tr').map(function (r) { return parseFloat(r.getAttribute('data-p')); });
      ok('other indices: a sort keeps See more closed on the first four of the new order', shown.length === 4 && shown[0] === $('#peers tbody tr') && pp.every(function (v, i) { return i === 0 || pp[i - 1] >= v; }));
    }
    if ($('[data-ds-calculator]')) {   /* calculator pages: the sliders, the typed values, the answer, the columns and the table */
      var cc = $('[data-ds-calculator]'), ch = $('[data-o="head"]', cc), ch0 = ch.textContent, crg = $('.ds-slider input[type="range"]', cc), cnm = $('.ds-slider input[type="number"]', cc), nlo = +cnm.min, nhi = +cnm.max, clg = crg.hasAttribute('data-log'), clo = +crg.min, chi = +crg.max, cev = function (e, t) { e.dispatchEvent(new Event(t, { bubbles: true })); };
      if (!$('[data-o="bars"]', cc)) {   /* a breakdown card: use the first slider that moves the headline (the flat rate does not depend on the amount) */
        var drv = $$('.ds-slider', cc).filter(function (sl) { var r = $('input[type="range"]', sl); if (!r) return false; r.value = +r.min + (+r.max - +r.min) * .8; cev(r, 'input'); var mv = ch.textContent !== ch0; $('[data-ds-calc-reset]', cc).click(); return mv; })[0];
        if (drv) { crg = $('input[type="range"]', drv); cnm = $('input[type="number"]', drv); nlo = +cnm.min; nhi = +cnm.max; clg = crg.hasAttribute('data-log'); clo = +crg.min; chi = +crg.max; }
      }
      var ci0 = $('[data-o="i-v-0"]'), ci00 = ci0 && ci0.textContent;
      crg.value = clo + (chi - clo) * .8; cev(crg, 'input'); await sleep(60);
      ok('calculator: moving a slider updates the typed value, the answer and the filled track', (clg ? +cnm.value > nlo && +cnm.value <= nhi : cnm.value === crg.value) && ch.textContent !== ch0 && /^[\d.]+%$/.test(crg.style.getPropertyValue('--p')) && parseFloat(crg.style.getPropertyValue('--p')) > 70, cnm.value + ' ' + crg.value + ' ' + ch.textContent + ' ' + crg.style.getPropertyValue('--p'));
      if (ci0) ok('calculator: the "what if" cards follow the inputs', ci0.textContent !== ci00, ci00 + ' ' + ci0.textContent);
      cnm.value = nlo; cev(cnm, 'input'); await sleep(60);
      ok('calculator: typing a value moves the slider', +crg.value === clo && ch.textContent !== ch0, crg.value);
      cnm.value = nhi * 5; cev(cnm, 'input'); cev(cnm, 'change'); await sleep(60);
      ok('calculator: a typed value above the range is brought to the end of the range', +cnm.value === nhi && +crg.value === chi, cnm.value + ' of ' + nhi);
      var ctool = !$('[data-o="bars"]', cc);   /* a breakdown calculator (GST, HRA, tax...) has a list of figures, no chart, table or donut */
      if (ctool) {
        var tls = $$('[data-o^="t-"]', cc), sg = $('[data-seg]', cc), tt0 = tls.map(function (e) { return e.textContent; }).join('|');
        ok('calculator: a breakdown card lists its figures and every one has a value', tls.length >= 3 && tls.every(function (e) { return e.textContent.trim() !== ''; }) && $$('[data-o^="tl-"]', cc).length === tls.length, tls.length);
        if (sg) { var sb = $$('button', sg).filter(function (b) { return b.getAttribute('aria-pressed') !== 'true'; })[0]; sb.click(); await sleep(60);
          ok('calculator: choosing another option moves the press and changes the figures', sb.getAttribute('aria-pressed') === 'true' && $$('button[aria-pressed="true"]', sg).length === 1 && tls.map(function (e) { return e.textContent; }).join('|') !== tt0, tt0); }
      }
      if (!ctool) {
      var cy = $('[data-in="yrs"]', cc), cyr = cy ? +cy.value : $$('[data-o="rows"] tr', cc).length;   /* a page with no time input (retirement, EPF, NPS, Sukanya Samriddhi) counts its rows */
      var cbs = $$('[data-o="bars"] button', cc), ncol = Math.ceil(cyr / Math.ceil(cyr / 8));
      ok('calculator: the year chart draws the years it can (never more than eight columns) and the table a row for every year', cbs.length === ncol && ncol <= 8 && $$('[data-o="rows"] tr', cc).length === cyr, cyr + ' years, ' + cbs.length + ' columns');
      var kt0 = $('[data-o="k-t"]', cc).textContent, cap0 = $('[data-o="cap"]', cc).textContent, cpk = cbs[0].getAttribute('aria-pressed') === 'true' ? cbs[cbs.length - 1] : cbs[0], cot = cbs[0] === cpk ? cbs[cbs.length - 1] : cbs[0]; cpk.click(); await sleep(40);   /* a column that is not the one lit already */
      ok('calculator: picking a column lights it and writes its year and figures in the keys', cbs.length < 2 || (cpk.getAttribute('aria-pressed') === 'true' && cot.getAttribute('aria-pressed') === 'false' && $('[data-o="cap"]', cc).textContent !== cap0 && $('[data-o="k-t"]', cc).textContent !== kt0), cap0 + ' / ' + $('[data-o="cap"]', cc).textContent);
      var ka = $('.ds-bar-chart-key[data-series="a"]', cc), kb = $('.ds-bar-chart-key[data-series="b"]', cc); kb.click(); ka.click(); await sleep(40);
      ok('calculator: a key turns its bars off and one series always stays on', kb.getAttribute('aria-pressed') === 'false' && ka.getAttribute('aria-pressed') === 'true' && $('.ds-bar-chart', cc).classList.contains('is-no-pro'), kb.getAttribute('aria-pressed') + ' ' + ka.getAttribute('aria-pressed')); kb.click();
      var carc = $$('.ds-donut-slice', cc).map(function (a) { return +a.style.getPropertyValue('--s'); });
      ok('calculator: the donut shows the two parts, which add to 100', carc.length === 2 && Math.abs(carc[0] + carc[1] - 100) < .05, carc.join());
      }
      cnm.value = '';cev(cnm, 'change'); await sleep(60);
      ok('calculator: an emptied box returns to the starting value', cnm.value !== '' && +cnm.value === +cnm.defaultValue, cnm.value);
      var chint = $('[data-o="hint-' + cnm.getAttribute('data-in') + '"]', cc);   /* only an amount box has its words */
      if (chint) { cnm.value = 2500000; cev(cnm, 'input'); await sleep(60); ok('calculator: an amount is also written in words under its box', /^₹[\d.]+ (thousand|lakh|crore)$/.test($('[data-o="hint-' + cnm.getAttribute('data-in') + '"]', cc) ? $('[data-o="hint-' + cnm.getAttribute('data-in') + '"]', cc).textContent : ''), chint.textContent); }
      var crs = $('[data-ds-calc-reset]', cc); cnm.value = nlo; cev(cnm, 'input'); await sleep(60); var chm = ch.textContent; crs.click(); await sleep(60);
      ok('calculator: Reset brings every input and the answer back to the starting values', ch.textContent === ch0 && +cnm.value === +cnm.defaultValue && chm !== ch0, ch0 + ' / ' + ch.textContent);
    }
    var pre = D.createElement('pre'); pre.id = 'smoke-result'; pre.textContent = JSON.stringify(res); D.body.appendChild(pre);
  }
  window.addEventListener('load', function () { run().catch(function (e) { res.push({ name: 'page: script error', pass: false, info: String(e && e.stack || e) }); var pre = D.createElement('pre'); pre.id = 'smoke-result'; pre.textContent = JSON.stringify(res); D.body.appendChild(pre); }); });
})();
