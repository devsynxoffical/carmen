(function () {
  var root = document.documentElement;
  root.classList.remove('no-js');
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  var MLS_URL = 'https://matrix.canopymls.com/Matrix/public/IDX.aspx?idx=ed693605';
  var EMAIL = 'HartzellCarmen@gmail.com';
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var clamp = function (v, a, b) { return Math.min(b, Math.max(a, v)); };
  var ease = function (t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };

  /* ---- Split headings into words so they can blur in one by one ---- */
  $$('[data-split]').forEach(function (el) {
    var i = 0;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          var frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(function (part) {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
            var s = document.createElement('span');
            s.className = 'w';
            s.style.setProperty('--i', i++);
            s.textContent = part;
            frag.appendChild(s);
          });
          node.replaceChild(frag, n);
        } else if (n.nodeType === 1) { walk(n); }
      });
    })(el);
  });

  /* ---- Scrubbed statements: each word gets its own span ---- */
  var scrubs = $$('[data-scrub]').map(function (el) {
    var words = el.textContent.trim().split(/\s+/);
    el.textContent = '';
    var spans = words.map(function (w, i) {
      var sp = document.createElement('span');
      sp.className = 'sw';
      sp.textContent = w;
      el.appendChild(sp);
      if (i < words.length - 1) el.appendChild(document.createTextNode(' '));
      return sp;
    });
    if (reduce) spans.forEach(function (sp) { sp.style.opacity = 1; });
    return { el: el, spans: spans };
  });

  /* ---- Appear when scrolled into view ---- */
  var seen = $$('[data-split], .rise, .reveal');
  if ('IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        e.target.classList.add('in');
        io.unobserve(e.target);
        if (e.target.hasAttribute('data-count-group')) $$('[data-count]', e.target).forEach(countUp);
      });
    }, { rootMargin: '0px 0px -10% 0px', threshold: 0.12 });
    seen.forEach(function (el) { io.observe(el); });
    $$('[data-count-group]').forEach(function (el) { io.observe(el); });
  } else {
    seen.forEach(function (el) { el.classList.add('in'); });
  }
  requestAnimationFrame(function () { requestAnimationFrame(function () { root.classList.add('loaded'); }); });

  /* ---- Count up ---- */
  function countUp(el) {
    var end = parseFloat(el.dataset.count), suffix = el.dataset.suffix || '', t0 = null, dur = 1600;
    if (reduce) { el.textContent = end + suffix; return; }
    function step(t) {
      if (!t0) t0 = t;
      var p = clamp((t - t0) / dur, 0, 1);
      el.textContent = Math.round(end * (1 - Math.pow(1 - p, 4))) + suffix;
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }

  /* ---- Scroll-linked motion, smoothed with a small lerp ---- */
  var header = $('.site-header');
  var hero = $('.hero');
  var expand = $('[data-expand]');
  var footer = $('.site-footer');
  var pars = $$('[data-par]');
  var stacks = $$('[data-stack]').map(function (el) { return $$('.scard', el); });
  var lastY = window.scrollY, cur = { p: 0 }, target = { p: 0 }, ticking = false;

  function measure() {
    var y = window.scrollY, vh = window.innerHeight;
    if (header && !root.classList.contains('menu-open')) {
      header.classList.toggle('hide', y > lastY && y > 320);
    }
    lastY = y;
    if (y > 4) root.classList.add('scrolled');
    if (header) header.style.setProperty('--sp', clamp(y / Math.max(1, document.documentElement.scrollHeight - vh), 0, 1).toFixed(4));
    if (!reduce) {
      scrubs.forEach(function (s) {
        var r = s.el.getBoundingClientRect();
        if (r.bottom < -200 || r.top > vh + 200) return;
        var prog = clamp((vh * 0.9 - r.top) / (vh * 0.42), 0, 1), n = s.spans.length;
        s.spans.forEach(function (sp, i) { sp.style.opacity = (0.16 + 0.84 * clamp((prog * (n + 6) - i) / 6, 0, 1)).toFixed(3); });
      });
      stacks.forEach(function (cards) {
        cards.forEach(function (c, i) {
          var next = cards[i + 1];
          if (!next) return;
          var a = c.getBoundingClientRect(), b = next.getBoundingClientRect();
          var covered = clamp(1 - (b.top - a.top) / a.height, 0, 1);
          c.style.setProperty('--sc', (1 - covered * 0.05).toFixed(4));
        });
      });
    }
    if (hero && !reduce) hero.style.setProperty('--hp', clamp(y / hero.offsetHeight, 0, 1).toFixed(4));
    if (expand) {
      var r = expand.getBoundingClientRect();
      target.p = clamp(-r.top / (r.height - vh), 0, 1);
    }
    if (footer && !reduce) {
      var fr = footer.getBoundingClientRect();
      footer.style.setProperty('--fp', clamp((vh - fr.top) / (vh + fr.height), 0, 1).toFixed(4));
    }
    if (!reduce) pars.forEach(function (el) {
      var b = el.getBoundingClientRect();
      if (b.bottom < -100 || b.top > vh + 100) return;
      var prog = (b.top + b.height / 2 - vh / 2) / vh;
      el.style.setProperty('--py', (prog * -parseFloat(el.dataset.par || 40) + b.height * .08).toFixed(1));
    });
  }
  function frame() {
    ticking = false;
    measure();
    if (expand && !reduce) {
      cur.p += (target.p - cur.p) * 0.14;
      if (Math.abs(target.p - cur.p) < 0.0005) cur.p = target.p;
      var grow = ease(clamp((cur.p - 0.06) / 0.62, 0, 1));
      var cap = clamp((cur.p - 0.72) / 0.14, 0, 1);
      expand.style.setProperty('--p', grow.toFixed(4));
      expand.style.setProperty('--q', cap.toFixed(4));
      expand.style.setProperty('--fy', (Math.sin(performance.now() / 1400) * 8).toFixed(2) + 'px');
      if (cur.p !== target.p || (target.p > 0 && target.p < 1)) request();
    }
  }
  function request() { if (!ticking) { ticking = true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll', request, { passive: true });
  window.addEventListener('resize', request);
  request();
  /* keep the floating thumbnails drifting while the section is on screen */
  if (expand && !reduce && 'IntersectionObserver' in window) {
    var live = false;
    new IntersectionObserver(function (e) { live = e[0].isIntersecting; if (live) loop(); }).observe(expand);
    var loop = function () { if (!live) return; request(); setTimeout(function () { requestAnimationFrame(loop); }, 16); };
  }

  /* ---- Trailing cursor dot (desktop pointers only) ---- */
  if (!reduce && window.matchMedia('(hover: hover) and (pointer: fine)').matches) {
    var cur2 = document.createElement('div');
    cur2.className = 'cursor';
    cur2.setAttribute('aria-hidden', 'true');
    cur2.innerHTML = '<i></i>';
    document.body.appendChild(cur2);
    var tag = cur2.firstChild, tx = -100, ty = -100, px = -100, py = -100, moving = false;
    var chase = function () {
      px += (tx - px) * 0.2; py += (ty - py) * 0.2;
      cur2.style.setProperty('--cx', px.toFixed(1) + 'px');
      cur2.style.setProperty('--cy', py.toFixed(1) + 'px');
      if (Math.abs(tx - px) + Math.abs(ty - py) > 0.3) requestAnimationFrame(chase); else moving = false;
    };
    window.addEventListener('mousemove', function (e) {
      var t = e.target.closest ? e.target : null;
      var lab = t && t.closest('[data-cursor]');
      var link = !lab && t && t.closest('a, button, input, select, textarea, label, iframe');
      cur2.classList.add('on');
      cur2.classList.toggle('label', !!lab);
      cur2.classList.toggle('link', !!link);
      tag.textContent = lab ? lab.getAttribute('data-cursor') : '';
      tx = e.clientX + (lab ? 0 : 16); ty = e.clientY + (lab ? 44 : 20);
      if (px < -50) { px = tx; py = ty; }
      if (!moving) { moving = true; requestAnimationFrame(chase); }
    }, { passive: true });
    document.addEventListener('mouseleave', function () { cur2.classList.remove('on'); });
  }

  /* ---- Mobile menu ---- */
  var menuBtn = $('.menu-btn');
  if (menuBtn) {
    menuBtn.addEventListener('click', function () {
      var open = root.classList.toggle('menu-open');
      menuBtn.setAttribute('aria-expanded', String(open));
    });
    $$('.mobile-nav a').forEach(function (a) { a.addEventListener('click', function () { root.classList.remove('menu-open'); }); });
  }

  /* ---- Feature tabs: auto-advance, pause on hover ---- */
  $$('[data-tabs]').forEach(function (box) {
    var tabs = $$('.tab', box), pics = $$('.tabpics img', box), texts = $$('.tabtext p', box);
    var idx = 0, timer = null, DUR = 6000, hovering = false, visible = false;
    function show(i) {
      idx = (i + tabs.length) % tabs.length;
      tabs.forEach(function (t, k) {
        t.classList.remove('on'); void t.offsetWidth;
        if (k === idx) t.classList.add('on');
        t.setAttribute('aria-selected', String(k === idx));
      });
      pics.forEach(function (p, k) { p.classList.toggle('on', k === idx); });
      texts.forEach(function (p, k) { p.classList.toggle('on', k === idx); });
      schedule();
    }
    function schedule() {
      clearTimeout(timer);
      if (reduce || hovering || !visible) return;
      timer = setTimeout(function () { show(idx + 1); }, DUR);
    }
    tabs.forEach(function (t, k) { t.addEventListener('click', function () { show(k); }); });
    box.addEventListener('mouseenter', function () { hovering = true; clearTimeout(timer); });
    box.addEventListener('mouseleave', function () { hovering = false; show(idx); });
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (e) { visible = e[0].isIntersecting; if (visible) show(idx); else clearTimeout(timer); }, { threshold: .3 }).observe(box);
    } else { visible = true; show(0); }
  });

  /* ---- Testimonials slider ---- */
  $$('[data-slider]').forEach(function (box) {
    var slides = $$('.tslide', box), count = $('.tcount', box), idx = 0;
    function go(i, dir) {
      var next = (i + slides.length) % slides.length;
      slides.forEach(function (s) { s.classList.remove('on', 'prev'); });
      slides[idx].classList.toggle('prev', dir > 0);
      slides[next].classList.add('on');
      idx = next;
      if (count) count.textContent = (idx + 1) + ' / ' + slides.length;
    }
    $('[data-prev]', box).addEventListener('click', function () { go(idx - 1, -1); });
    $('[data-next]', box).addEventListener('click', function () { go(idx + 1, 1); });
    var x0 = null;
    box.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    box.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 50) go(idx + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
    });
    go(0, 1);
  });

  /* ---- Town rail: drag with the mouse, or use the arrows ---- */
  $$('[data-rail]').forEach(function (rail) {
    var down = false, x0 = 0, s0 = 0, moved = 0;
    rail.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') return; down = true; moved = 0; x0 = e.clientX; s0 = rail.scrollLeft; });
    window.addEventListener('pointermove', function (e) {
      if (!down) return;
      var dx = e.clientX - x0; moved = Math.max(moved, Math.abs(dx));
      if (moved > 6) rail.classList.add('drag');
      rail.scrollLeft = s0 - dx;
    });
    window.addEventListener('pointerup', function () { if (!down) return; down = false; setTimeout(function () { rail.classList.remove('drag'); }, 0); });
    rail.addEventListener('click', function (e) { if (moved > 6) e.preventDefault(); }, true);
    rail.addEventListener('dragstart', function (e) { e.preventDefault(); });
    var sec = rail.closest('section') || document;
    var step = function (dir) { rail.scrollBy({ left: dir * Math.min(620, rail.clientWidth * 0.8), behavior: reduce ? 'auto' : 'smooth' }); };
    var pv = $('[data-rail-prev]', sec), nx = $('[data-rail-next]', sec);
    if (pv) pv.addEventListener('click', function () { step(-1); });
    if (nx) nx.addEventListener('click', function () { step(1); });
  });

  /* ---- FAQ accordion ---- */
  $$('.qa button').forEach(function (b) {
    b.addEventListener('click', function () {
      var item = b.parentElement, open = !item.classList.contains('open');
      $$('.qa.open', item.parentElement).forEach(function (o) { o.classList.remove('open'); $('button', o).setAttribute('aria-expanded', 'false'); });
      item.classList.toggle('open', open);
      b.setAttribute('aria-expanded', String(open));
    });
  });

  /* ---- Home value forms carry the address to the report form ---- */
  $$('[data-value-form]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = $('input', f).value.trim();
      window.location.href = 'sellers.html' + (q ? '?address=' + encodeURIComponent(q) : '') + '#report';
    });
  });
  var params = new URLSearchParams(window.location.search);
  var addr = $('[name="address"][data-prefill]');
  if (addr && params.get('address')) addr.value = params.get('address');
  var mls = $('[data-mls]');
  if (mls) mls.src = MLS_URL;

  /* ---- Lead forms: no backend connected yet, so they open a prefilled email ---- */
  $$('form[data-mail]').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var lines = [];
      new FormData(f).forEach(function (v, k) {
        if (String(v).trim()) lines.push(k.charAt(0).toUpperCase() + k.slice(1) + ': ' + v);
      });
      window.location.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent(f.dataset.mail || 'Website inquiry') + '&body=' + encodeURIComponent(lines.join('\n'));
      var ok = $('.form-ok', f.parentElement) || $('.form-ok', f);
      if (ok) ok.classList.add('show');
    });
  });

  var y = $('[data-year]');
  if (y) y.textContent = new Date().getFullYear();
})();
