/* Interaction smoke test for the patterns page, run by tools/smoke.py (patterns.html?smoke=patterns). Writes JSON into <pre id="smoke-result">. */
(function () {
  var res = [], D = document;
  function ok(name, pass, info) { res.push({ name: name, pass: !!pass, info: pass ? undefined : info }); }
  function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function $(s, r) { return (r || D).querySelector(s); }
  function top(el) { return el.getBoundingClientRect().top + window.pageYOffset; }
  async function run() {
    await sleep(1200);
    // footer tabs: only the selected list shows once script runs
    ok('footer shows one list at start', !$('#ft-1').hidden && $('#ft-2').hidden && $('#ft-3').hidden);
    $('#ft-t2').click(); await sleep(100);
    ok('footer tab switches the list', $('#ft-1').hidden && !$('#ft-2').hidden && $('#ft-t2').getAttribute('aria-selected') === 'true');
    ok('footer tab row glides', $('.ds-footer-links>.ds-tabs').classList.contains('is-glide'), 'no is-glide');
    // header search
    var sb = $('.ds-header .ds-search>input'); sb.focus(); sb.value = 'nift'; sb.dispatchEvent(new Event('input', { bubbles: true }));
    var vis = $('#sr-hdr').querySelectorAll('[role="option"]:not([hidden])');
    ok('header search filters to one stock', !$('#sr-hdr').hidden && vis.length === 1, vis.length + ' rows');
    sb.value = ''; sb.dispatchEvent(new Event('input', { bubbles: true }));
    ok('header search closes when cleared', $('#sr-hdr').hidden);
    // header menu: a name opens its panel, a second one swaps it, Escape closes it; the menu button opens the full menu
    var mnb = D.querySelectorAll('.ds-header-nav button[aria-controls]'), mp0 = D.getElementById(mnb[0].getAttribute('aria-controls')), mp1 = D.getElementById(mnb[1].getAttribute('aria-controls'));
    mnb[0].click(); ok('header menu name opens its panel', !mp0.hidden && mnb[0].getAttribute('aria-expanded') === 'true', String(mp0.hidden));
    mnb[1].click(); ok('header menu shows one panel at a time', mp0.hidden && !mp1.hidden, mp0.hidden + ' ' + mp1.hidden);
    D.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); ok('Escape closes the header panel', mp1.hidden && mnb[1].getAttribute('aria-expanded') === 'false', String(mp1.hidden));
    var mmb = $('.ds-header-menubtn'), mmn = D.getElementById(mmb.getAttribute('aria-controls'));
    mmb.click(); ok('menu button opens the full menu', !mmn.hidden && mmb.getAttribute('aria-expanded') === 'true', String(mmn.hidden));
    D.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); ok('Escape closes the full menu', mmn.hidden && !D.documentElement.classList.contains('ds-noscroll'), String(mmn.hidden));
    var acc = D.querySelectorAll('.ds-header-acc'); acc[0].open = true; acc[1].open = true;
    ok('full menu keeps one group open at a time', acc[0].open === false && acc[1].open === true, acc[0].open + ' ' + acc[1].open);
    var hd = $('.ds-header'), hsb = $('.ds-header-searchbtn'), hcn = $('.ds-header-cancel');
    mmb.click(); hsb.click(); ok('search button opens the field and closes the menu', hd.classList.contains('is-search') && mmn.hidden && D.activeElement === $('.ds-header .ds-search>input'), hd.className);
    hcn.click(); ok('Cancel closes the search field', !hd.classList.contains('is-search'));
    ok('full menu pins Login and Open account', D.querySelectorAll('.ds-header-menu-foot .ds-button').length === 2);
    // skip link
    var sk = $('.ds-skip'); sk.focus(); ok('skip link comes into view on focus', sk.getBoundingClientRect().top >= 0, String(sk.getBoundingClientRect().top)); sk.blur();
    // section bar: slides in when the page tabs reach the header; scroll spy; page menu; price and change copies (headless draws no frames, so scroll events are sent by hand)
    var spacer = D.createElement('div'); spacer.style.height = '20000px'; D.body.appendChild(spacer);
    var bar = $('.ds-secbar'), pr = $('#sn-price'), tabs = $('#sn-tabs'), mirror = $('[data-ds-mirror]', bar), chgMirror = $('[data-ds-mirror-change]', bar);
    window.scrollTo(0, 0); window.dispatchEvent(new Event('scroll')); await sleep(100);
    ok('section bar hidden while the page tabs are in view', !bar.classList.contains('is-on'));
    window.scrollTo(0, top(tabs) + 200); window.dispatchEvent(new Event('scroll')); await sleep(300);
    ok('section bar shows once the page tabs reach the header', bar.classList.contains('is-on'));
    ok('section bar is fixed and 56 to 60px high', getComputedStyle(bar).position === 'fixed' && bar.offsetHeight >= 56 && bar.offsetHeight <= 61, getComputedStyle(bar).position + ' ' + bar.offsetHeight);
    window.scrollTo(0, top($('#sn-e')) - 120); window.dispatchEvent(new Event('scroll')); await sleep(100);
    var on = bar.querySelectorAll('.ds-secbar-list a[aria-current]');
    ok('scroll spy marks the section in view', on.length === 1 && on[0].getAttribute('href') === '#sn-e' && on[0].classList.contains('is-on'), on.length + ' ' + (on[0] && on[0].getAttribute('href')));
    var pg = $('.ds-secbar-pg', bar), menu = $('.ds-secbar-menu', bar);
    pg.click(); await sleep(50);
    ok('page switcher opens its menu', !menu.hidden && pg.getAttribute('aria-expanded') === 'true' && menu.querySelectorAll('a').length === 4);
    D.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true })); await sleep(50);
    ok('Esc closes the page menu and returns focus', menu.hidden && pg.getAttribute('aria-expanded') === 'false' && D.activeElement === pg);
    pg.click(); await sleep(50); D.body.click(); await sleep(50);
    ok('an outside click closes the page menu', menu.hidden);
    DS.tick(pr, '₹1,348.75'); $('#sn-chg').textContent = '−3.10 (0.23%)'; $('#sn-chg').className = 'ds-change ds-change--down ds-change--plain'; await sleep(100);
    ok('section bar copies the price', mirror.textContent === '₹1,348.75', mirror.textContent);
    ok('section bar copies the change and its colour', chgMirror.textContent === '−3.10 (0.23%)' && chgMirror.classList.contains('ds-change--down') && !chgMirror.classList.contains('ds-change--up'), chgMirror.textContent + ' ' + chgMirror.className);
    window.scrollTo(0, 0); window.dispatchEvent(new Event('scroll')); await sleep(300);
    ok('section bar hides again at the top', !bar.classList.contains('is-on'));
    spacer.remove();
    var pre = D.createElement('pre'); pre.id = 'smoke-result'; pre.textContent = JSON.stringify(res); D.body.appendChild(pre);
  }
  window.addEventListener('load', function () { run().catch(function (e) { res.push({ name: 'script error', pass: false, info: String(e && e.stack || e) }); var pre = D.createElement('pre'); pre.id = 'smoke-result'; pre.textContent = JSON.stringify(res); D.body.appendChild(pre); }); });
})();
