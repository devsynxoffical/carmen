(() => {
  const d = document, root = d.documentElement;
  const $ = (s, c = d) => c.querySelector(s);
  const $$ = (s, c = d) => Array.from(c.querySelectorAll(s));
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const fine = matchMedia('(hover: hover) and (pointer: fine)').matches;

  root.classList.remove('no-js');
  root.classList.add('js');
  requestAnimationFrame(() => requestAnimationFrame(() => d.body.classList.add('ready')));

  /* ---------- words ---------- */
  const split = (el, cls) => {
    let i = 0;
    const walk = node => Array.from(node.childNodes).forEach(n => {
      if (n.nodeType === 3) {
        const frag = d.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(part => {
          if (!part) return;
          if (/^\s+$/.test(part)) { frag.append(' '); return; }
          const s = d.createElement('span');
          s.className = cls;
          s.style.setProperty('--i', i++);
          s.textContent = part;
          frag.append(s);
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1) walk(n);
    });
    walk(el);
    return i;
  };
  $$('[data-split], [data-words]').forEach(el => split(el, 'w'));
  const scrubs = $$('[data-scrub]').map(el => { split(el, 'sw'); return { el, words: $$('.sw', el) }; });

  /* ---------- entrances ---------- */
  const targets = $$('[data-split], .rise, .reveal');
  const show = el => {
    if (el.classList.contains('in')) return;
    el.classList.add('in');
    if (el.classList.contains('rise')) {
      const delay = parseFloat(getComputedStyle(el).getPropertyValue('--delay')) || 0;
      setTimeout(() => el.classList.add('done'), 1300 + delay * 1000);
    }
  };
  if (reduce || !('IntersectionObserver' in window)) targets.forEach(show);
  else {
    const io = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { show(e.target); io.unobserve(e.target); }
    }), { rootMargin: '0px 0px -6% 0px', threshold: 0 });
    targets.forEach(t => io.observe(t));
    // Safety net: anything on screen that the observer missed is shown anyway.
    const sweep = () => {
      const vh = innerHeight;
      targets.forEach(t => {
        if (t.classList.contains('in')) return;
        const r = t.getBoundingClientRect();
        if (r.top < vh * .97 && r.bottom > 0) show(t);
      });
    };
    let st;
    addEventListener('load', () => setTimeout(sweep, 500));
    addEventListener('scroll', () => { clearTimeout(st); st = setTimeout(sweep, 160); }, { passive: true });
  }
  const whenSeen = (el, fn, margin = '0px') => {
    if (!('IntersectionObserver' in window)) { fn(true); return; }
    new IntersectionObserver(es => es.forEach(e => fn(e.isIntersecting)), { rootMargin: margin }).observe(el);
  };

  /* ---------- hero video: picks the sharpest file the screen and connection can use ---------- */
  const video = $('[data-hero-video]');
  if (video && !reduce) {
    const c = navigator.connection || {};
    const type = c.effectiveType || '';
    const dpr = Math.min(devicePixelRatio || 1, 3);
    const need = Math.max(innerWidth * dpr, innerHeight * dpr * 16 / 9);
    let src = need >= 2300 && innerWidth >= 1000 ? video.dataset.uhd : need >= 1000 ? video.dataset.hd : video.dataset.sd;
    if (type === '3g') src = video.dataset.sd;
    if (c.saveData || /2g/.test(type)) src = '';
    if (src) {
      video.src = src;
      video.addEventListener('playing', () => video.classList.add('playing'), { once: true });
      const play = () => { const p = video.play(); if (p && p.catch) p.catch(() => {}); };
      play();
      whenSeen(video, on => { if (on) play(); else video.pause(); });
    }
  }

  /* ---------- header ---------- */
  const header = $('.site-header'), bar = $('.bar'), menuBtn = $('.menu-btn');
  let lastY = scrollY;
  const setMenu = open => {
    root.classList.toggle('menu-open', open);
    if (menuBtn) menuBtn.setAttribute('aria-expanded', String(open));
  };
  if (menuBtn) menuBtn.addEventListener('click', () => setMenu(!root.classList.contains('menu-open')));
  $$('.mobile-nav a').forEach(a => a.addEventListener('click', () => setMenu(false)));
  addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
  addEventListener('scroll', () => {
    const y = scrollY;
    if (header) header.classList.toggle('hide', y > lastY && y > 480 && !root.classList.contains('menu-open'));
    lastY = y;
  }, { passive: true });

  /* ---------- scroll-driven pieces, one loop ---------- */
  const hero = $('.hero'), expand = $('[data-expand]');
  const pars = $$('[data-par]').map(el => ({ el, amt: parseFloat(el.dataset.par) || 40 }));
  const stacks = $$('[data-stack]').map(s => $$('.scard', s));
  const tracks = $$('.marquee .track').map(el => ({ el, x: 0, half: 0 }));
  const measure = () => tracks.forEach(t => { t.half = t.el.scrollWidth / 2; });
  measure();
  addEventListener('resize', measure);
  addEventListener('load', measure);
  let ep = 0, vel = 0, prevY = scrollY, dir = 1;

  const frame = () => {
    const y = scrollY, vh = innerHeight;
    vel = lerp(vel, y - prevY, .14);
    prevY = y;
    if (Math.abs(vel) > .4) dir = vel > 0 ? 1 : -1;

    if (bar) bar.style.setProperty('--sp', clamp(y / Math.max(1, root.scrollHeight - vh)).toFixed(4));
    if (hero && y < hero.offsetHeight * 1.2) hero.style.setProperty('--hp', clamp(y / hero.offsetHeight).toFixed(4));

    if (expand && !reduce) {
      const r = expand.getBoundingClientRect();
      const target = clamp(-r.top / Math.max(1, r.height - vh));
      ep = Math.abs(target - ep) < .0005 ? target : lerp(ep, target, .13);
      const p = clamp(ep / .78), eased = 1 - Math.pow(1 - p, 2.2);
      expand.style.setProperty('--p', eased.toFixed(4));
      expand.style.setProperty('--q', clamp((ep - .74) / .16).toFixed(4));
    }

    if (!reduce) {
      pars.forEach(o => {
        const r = o.el.getBoundingClientRect();
        if (r.bottom < -80 || r.top > vh + 80) return;
        o.el.style.setProperty('--py', (((r.top + r.height / 2) - vh / 2) / vh * -o.amt).toFixed(2));
      });
      stacks.forEach(cards => cards.forEach((card, i) => {
        const next = cards[i + 1];
        if (!next) return;
        const r = card.getBoundingClientRect(), n = next.getBoundingClientRect();
        card.style.setProperty('--sc', (1 - clamp((r.bottom - n.top) / r.height) * .055).toFixed(4));
      }));
      tracks.forEach(t => {
        if (!t.half) return;
        t.x -= (.55 + Math.abs(vel) * .32) * dir;
        if (t.x <= -t.half) t.x += t.half;
        if (t.x > 0) t.x -= t.half;
        t.el.style.transform = 'translate3d(' + t.x.toFixed(2) + 'px,0,0) skewX(' + clamp(vel * -.12, -7, 7).toFixed(2) + 'deg)';
      });
      scrubs.forEach(s => {
        const r = s.el.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        const prog = clamp((vh * .9 - r.top) / (r.height + vh * .32));
        const n = s.words.length, lead = 7;
        s.words.forEach((w, i) => { w.style.opacity = (.16 + .84 * clamp((prog * (n + lead) - i) / lead)).toFixed(3); });
      });
    }
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);

  /* ---------- count up ---------- */
  $$('[data-count-group]').forEach(group => {
    let done = false;
    whenSeen(group, on => {
      if (!on || done) return;
      done = true;
      $$('[data-count]', group).forEach(el => {
        const end = parseFloat(el.dataset.count), suffix = el.dataset.suffix || '';
        if (reduce) { el.textContent = end + suffix; return; }
        const t0 = performance.now(), dur = 1500;
        const tick = now => {
          const k = clamp((now - t0) / dur);
          el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3))) + suffix;
          if (k < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      });
    }, '0px 0px -12% 0px');
  });

  /* ---------- tabs and the review player: both advance when their progress bar fills ---------- */
  const rotor = (rootEl, pickSel, paneSel, onChange) => {
    const picks = $$(pickSel, rootEl), panes = $$(paneSel, rootEl);
    let i = 0;
    const go = n => {
      i = (n + picks.length) % picks.length;
      picks.forEach((b, k) => { b.classList.toggle('on', k === i); b.setAttribute('aria-selected', String(k === i)); });
      panes.forEach((p, k) => p.classList.toggle('on', k === i));
      if (onChange) onChange(i, picks[i]);
    };
    picks.forEach((b, k) => {
      b.addEventListener('click', () => go(k));
      const fill = $('.bar', b);
      if (fill && !reduce) fill.addEventListener('animationend', () => go(k + 1));
    });
    whenSeen(rootEl, on => rootEl.classList.toggle('live', on), '0px 0px -20% 0px');
    return { go, next: () => go(i + 1), prev: () => go(i - 1) };
  };
  $$('[data-tabs]').forEach(t => rotor(t, '.tab', '.tabpics img'));
  $$('[data-voices]').forEach(v => {
    const count = $('.v-count', v), total = $$('.v-pick', v).length;
    const r = rotor(v, '.v-pick', '.v-slide', (i, pick) => {
      if (count) count.textContent = (i + 1) + ' / ' + total;
      const list = pick.parentElement;
      if (list.scrollWidth > list.clientWidth) list.scrollTo({ left: pick.offsetLeft - list.offsetLeft - 20, behavior: reduce ? 'auto' : 'smooth' });
    });
    const prev = $('[data-prev]', v), next = $('[data-next]', v), stage = $('.v-stage', v);
    if (prev) prev.addEventListener('click', r.prev);
    if (next) next.addEventListener('click', r.next);
    v.addEventListener('keydown', e => {
      if (e.key === 'ArrowRight') r.next();
      if (e.key === 'ArrowLeft') r.prev();
    });
    let sx = null;
    stage.addEventListener('pointerdown', e => { sx = e.clientX; });
    stage.addEventListener('pointerup', e => {
      if (sx === null) return;
      const dx = e.clientX - sx;
      sx = null;
      if (Math.abs(dx) > 48) (dx < 0 ? r.next : r.prev)();
    });
    stage.addEventListener('pointercancel', () => { sx = null; });
  });

  /* ---------- faq ---------- */
  $$('.qa button').forEach(b => b.addEventListener('click', () => {
    const qa = b.parentElement, open = !qa.classList.contains('open');
    $$('.qa.open', qa.parentElement).forEach(o => { o.classList.remove('open'); $('button', o).setAttribute('aria-expanded', 'false'); });
    qa.classList.toggle('open', open);
    b.setAttribute('aria-expanded', String(open));
  }));

  /* ---------- forms ---------- */
  const MAIL = 'HartzellCarmen@gmail.com';
  $$('form[data-mail]').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault();
    const lines = [];
    new FormData(f).forEach((v, k) => { if (String(v).trim()) lines.push(k.charAt(0).toUpperCase() + k.slice(1) + ': ' + v); });
    location.href = 'mailto:' + MAIL + '?subject=' + encodeURIComponent(f.dataset.mail) + '&body=' + encodeURIComponent(lines.join('\n'));
    const ok = $('.form-ok', f.parentElement);
    if (ok) ok.classList.add('show');
  }));
  $$('[data-value-form]').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault();
    const v = ($('input', f).value || '').trim();
    location.href = 'sellers.html' + (v ? '?address=' + encodeURIComponent(v) : '') + '#report';
  }));
  const addr = new URLSearchParams(location.search).get('address');
  if (addr) $$('[data-prefill]').forEach(i => { i.value = addr; });
  const mls = $('[data-mls]');
  if (mls) mls.src = 'https://matrix.canopymls.com/Matrix/public/IDX.aspx?idx=ed693605';
  $$('[data-year]').forEach(el => { el.textContent = new Date().getFullYear(); });

  /* ---------- cursor ---------- */
  if (fine && !reduce) {
    const cur = d.createElement('div');
    cur.className = 'cursor';
    cur.innerHTML = '<span></span>';
    d.body.append(cur);
    const text = cur.firstChild;
    let tx = -100, ty = -100, cx = -100, cy = -100;
    addEventListener('pointermove', e => {
      tx = e.clientX; ty = e.clientY;
      cur.classList.add('on');
      const t = e.target.closest ? e.target.closest('[data-cursor], a, button, input, select, textarea, label') : null;
      const tag = t && t.dataset.cursor;
      const field = t && /^(INPUT|SELECT|TEXTAREA)$/.test(t.tagName);
      cur.classList.toggle('label', !!tag);
      cur.classList.toggle('link', !!t && !tag && !field);
      if (tag && text.textContent !== tag) text.textContent = tag;
      cur.style.visibility = field ? 'hidden' : '';
    }, { passive: true });
    d.addEventListener('pointerleave', () => cur.classList.remove('on'));
    const follow = () => {
      cx = lerp(cx, tx, .2); cy = lerp(cy, ty, .2);
      cur.style.transform = 'translate3d(' + cx.toFixed(1) + 'px,' + cy.toFixed(1) + 'px,0)';
      requestAnimationFrame(follow);
    };
    requestAnimationFrame(follow);
  }
})();
