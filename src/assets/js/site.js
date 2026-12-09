/* drlamprinaki.gr — χωρίς βιβλιοθήκες. Ό,τι υπάρχει εδώ είναι βελτίωση: το site διαβάζεται και χωρίς JS. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* κεφαλίδα + μπάρα κλήσης στο κινητό */
  var top = $('[data-top]'), callbar = $('.callbar');
  function onScroll() {
    var y = scrollY;
    if (top) top.toggleAttribute('data-stuck', y > 40);
    if (callbar) callbar.toggleAttribute('data-show', y > 500);
  }
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* παράθυρα: μενού, αναζήτηση, μεγέθυνση */
  function openDialog(d) { if (d && !d.open) d.showModal(); }
  $$('dialog').forEach(function (d) {
    d.addEventListener('click', function (ev) {
      if (ev.target === d || ev.target.closest('[data-close]')) d.close();
    });
  });
  var menu = $('[data-menu]');
  $$('[data-menu-open]').forEach(function (b) { b.addEventListener('click', function () { openDialog(menu); }); });

  /* αναζήτηση: φορτώνει το ευρετήριο στο πρώτο άνοιγμα, αγνοεί τόνους */
  var search = $('[data-search]'), input = $('[data-search-input]'), results = $('[data-search-results]'),
      hint = $('[data-search-hint]'), index = null;
  function fold(s) { return s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/ς/g, 'σ'); }
  function openSearch() {
    openDialog(search);
    input.focus();
    if (!index) {
      fetch('/search-index.json').then(function (r) { return r.json(); }).then(function (d) {
        index = d.map(function (x) { x.f = fold(x.t + ' ' + x.k + ' ' + x.d); x.ft = fold(x.t); return x; });
        render();
      }).catch(function () { hint.textContent = 'Η αναζήτηση δεν φόρτωσε. Δοκιμάστε ξανά σε λίγο.'; });
    }
  }
  function render() {
    if (!index) return;
    var q = fold(input.value.trim()), words = q.split(/\s+/).filter(Boolean);
    results.textContent = '';
    if (!words.length) { hint.hidden = false; hint.textContent = 'Γράψτε π.χ. «βλεφαροπλαστική», «botox», «Χαλάνδρι».'; return; }
    var hits = index.filter(function (x) { return words.every(function (w) { return x.f.indexOf(w) > -1; }); })
      .sort(function (a, b) { return (b.ft.indexOf(words[0]) > -1) - (a.ft.indexOf(words[0]) > -1); }).slice(0, 12);
    hint.hidden = hits.length > 0;
    if (!hits.length) hint.textContent = 'Δεν βρέθηκε κάτι. Δοκιμάστε άλλη λέξη ή καλέστε στο ιατρείο.';
    hits.forEach(function (x) {
      var li = document.createElement('li'), a = document.createElement('a');
      a.href = x.u;
      var b = document.createElement('b'), i = document.createElement('i'), s = document.createElement('small');
      b.textContent = x.t; i.textContent = x.k; s.textContent = x.d;
      a.append(b, i, s); li.append(a); results.append(li);
    });
  }
  if (search) {
    $$('[data-search-open]').forEach(function (b) { b.addEventListener('click', openSearch); });
    input.addEventListener('input', render);
    addEventListener('keydown', function (ev) {
      if ((ev.metaKey || ev.ctrlKey) && ev.key.toLowerCase() === 'k') { ev.preventDefault(); openSearch(); }
      if (ev.key === '/' && !/input|textarea/i.test(document.activeElement.tagName)) { ev.preventDefault(); openSearch(); }
    });
    input.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter') { var first = $('a', results); if (first) { ev.preventDefault(); location.href = first.href; } }
      if (ev.key === 'ArrowDown') { var f = $('a', results); if (f) { ev.preventDefault(); f.focus(); } }
    });
    results.addEventListener('keydown', function (ev) {
      var links = $$('a', results), i = links.indexOf(document.activeElement);
      if (ev.key === 'ArrowDown' && links[i + 1]) { ev.preventDefault(); links[i + 1].focus(); }
      if (ev.key === 'ArrowUp') { ev.preventDefault(); (links[i - 1] || input).focus(); }
    });
  }

  /* μεγέθυνση φωτογραφιών */
  var zoom = $('[data-zoom-box]');
  if (zoom) document.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-zoom]');
    if (!a) return;
    ev.preventDefault();
    var im = $('img', zoom), inner = $('img', a);
    im.src = a.href; im.alt = inner ? inner.alt : '';
    openDialog(zoom);
  });
  $$('[data-unveil]').forEach(function (b) {
    b.addEventListener('click', function () { b.closest('.veiled').classList.remove('veiled'); });
  });

  /* καρτέλες */
  $$('[data-tabs]').forEach(function (root) {
    var tabs = $$('[role="tab"]', root);
    $$('.ex-list', root).forEach(function (ul) { $$('li', ul).forEach(function (li, i) { li.style.setProperty('--i', i); }); });
    function select(t, focus) {
      tabs.forEach(function (x) {
        var on = x === t;
        x.setAttribute('aria-selected', on);
        x.tabIndex = on ? 0 : -1;
        document.getElementById(x.getAttribute('aria-controls')).hidden = !on;
      });
      if (focus) t.focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(t); });
      t.addEventListener('keydown', function (ev) {
        if (ev.key === 'ArrowRight') select(tabs[(i + 1) % tabs.length], true);
        if (ev.key === 'ArrowLeft') select(tabs[(i - 1 + tabs.length) % tabs.length], true);
      });
    });
  });

  /* βίντεο: ένα τη φορά */
  // βελάκια της σειράς βίντεο
  var row = $('[data-reel-row]');
  if (row) {
    var steps = $$('[data-reel-step]');
    var sync = function () {
      var max = row.scrollWidth - row.clientWidth - 2;
      steps.forEach(function (b) { b.disabled = b.dataset.reelStep < 0 ? row.scrollLeft <= 2 : row.scrollLeft >= max; });
      if (max <= 0) steps.forEach(function (b) { b.hidden = true; });
    };
    steps.forEach(function (b) {
      b.addEventListener('click', function () {
        var card = $('.reel', row);
        row.scrollBy({ left: b.dataset.reelStep * (card ? card.offsetWidth + 24 : row.clientWidth * .8), behavior: 'smooth' });
      });
    });
    row.addEventListener('scroll', sync, { passive: true });
    window.addEventListener('resize', sync);
    sync();
  }
  $$('.reel').forEach(function (reel) {
    var v = $('video', reel), b = $('.reel-play', reel);
    if (!v || !b) return;
    v.controls = false;
    b.addEventListener('click', function () {
      $$('.reel video').forEach(function (o) { if (o !== v) o.pause(); });
      v.controls = true;
      v.play();
    });
    v.addEventListener('play', function () { reel.setAttribute('data-playing', ''); });
    v.addEventListener('ended', function () { reel.removeAttribute('data-playing'); v.controls = false; v.load(); });
  });
  var ambient = $('[data-ambient]');
  if (ambient && !calm && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) ambient.play().catch(function () {}); else ambient.pause(); });
    }, { threshold: .25 }).observe(ambient);
  }

  /* χάρτης: φορτώνει μόνο αν ζητηθεί */
  $$('[data-map]').forEach(function (box) {
    var btn = $('.map-load', box);
    if (btn) btn.addEventListener('click', function () {
      var f = document.createElement('iframe');
      f.src = box.getAttribute('data-map'); f.title = 'Χάρτης: το ιατρείο στο Νέο Ψυχικό'; f.loading = 'lazy';
      f.referrerPolicy = 'no-referrer-when-downgrade';
      box.append(f); btn.remove();
    });
  });

  /* σελίδα υπηρεσίας: γραμμή προόδου και ενεργή ενότητα στα περιεχόμενα */
  var body = $('.svc-main');
  if (body) {
    var bar = document.createElement('div');
    bar.className = 'read-line'; bar.setAttribute('aria-hidden', 'true');
    document.body.append(bar);
    var links = $$('.toc a[href^="#"]');
    var targets = links.map(function (a) { return document.getElementById(a.hash.slice(1)); });
    var tick = false;
    var update = function () {
      tick = false;
      var r = body.getBoundingClientRect(), total = r.height - innerHeight * .6;
      bar.style.setProperty('--read', Math.max(0, Math.min(1, -r.top / total + .02)).toFixed(3));
      var cur = 0;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top < innerHeight * .35) cur = i; });
      links.forEach(function (a, i) { if (i === cur) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    };
    addEventListener('scroll', function () { if (!tick) { tick = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }

  /* hero: το πορτρέτο γέρνει ελαφρά προς τον δείκτη */
  var tilt = $('[data-tilt]');
  if (tilt && !calm && matchMedia('(hover: hover)').matches) {
    var host = tilt.closest('.hero');
    host.addEventListener('pointermove', function (ev) {
      var r = tilt.getBoundingClientRect();
      var x = (ev.clientX - r.left - r.width / 2) / r.width, y = (ev.clientY - r.top - r.height / 2) / r.height;
      tilt.style.transform = 'perspective(1200px) rotateY(' + (x * 3).toFixed(2) + 'deg) rotateX(' + (-y * 2).toFixed(2) + 'deg)';
    });
    host.addEventListener('pointerleave', function () { tilt.style.transition = 'transform .8s cubic-bezier(.2,.7,.1,1)'; tilt.style.transform = ''; });
    host.addEventListener('pointerenter', function () { tilt.style.transition = 'transform .15s linear'; });
  }
})();
