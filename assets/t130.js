/* t130: Bulletproof mobile TOC close/backdrop/auto-hide, 2-dot vertical dock TOC+highlight toggle, study highlight state */
(function(){
  'use strict';
  var d = document, de = d.documentElement, b = d.body;
  if (!b) return;

  function isMobile() { return window.innerWidth < 1100; }

  /* === 1. Study Highlight Toggle (localStorage synced) === */
  var HL_KEY = 'ui.studyhl';
  function getHlOn() {
    try { return localStorage.getItem(HL_KEY) !== '0'; } catch (e) { return true; }
  }
  function applyHl(on, save) {
    de.classList.toggle('hl-off', !on);
    if (save) { try { localStorage.setItem(HL_KEY, on ? '1' : '0'); } catch (e) {} }
    [].forEach.call(d.querySelectorAll('[data-studyhl-toggle]'), function(btn) {
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      btn.textContent = on ? '✨ 重点笔记：已开启' : '✨ 重点笔记：已隐藏';
    });
    var nvHl = d.getElementById('nv-hl-btn');
    if (nvHl) {
      nvHl.setAttribute('aria-pressed', on ? 'true' : 'false');
      var bb = nvHl.querySelector('b');
      if (bb) bb.textContent = on ? '重点开' : '重点关';
    }
  }
  applyHl(getHlOn(), false);

  /* === 2. Mobile & Desktop TOC Backdrop + Guaranteed Close + Auto-Hide === */
  var bg = d.getElementById('t130-toc-bg');
  if (!bg) {
    bg = d.createElement('div');
    bg.id = 't130-toc-bg';
    bg.setAttribute('aria-hidden', 'true');
    b.appendChild(bg);
  }

  function syncTocState() {
    var open = isMobile() ? b.classList.contains('tocopen') : !b.classList.contains('tochide');
    ['t128-tocBtn', 'nv-toc-btn', 'tocx'].forEach(function(id) {
      var el = d.getElementById(id);
      if (el) el.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }
  function closeToc() {
    if (isMobile()) b.classList.remove('tocopen');
    else b.classList.add('tochide');
    syncTocState();
  }
  function toggleToc() {
    if (isMobile()) b.classList.toggle('tocopen');
    else b.classList.toggle('tochide');
    syncTocState();
  }

  /* Ensure close button inside #toc .tochead */
  var toc = d.getElementById('toc');
  if (toc) {
    var head = toc.querySelector('.tochead');
    if (head && !d.getElementById('t130-tocClose')) {
      var cb = d.createElement('button');
      cb.type = 'button';
      cb.id = 't130-tocClose';
      cb.className = 't130-toc-close';
      cb.setAttribute('aria-label', '关闭目录');
      cb.setAttribute('title', '关闭目录');
      cb.textContent = '✕ 关闭';
      head.appendChild(cb);
    }
  }

  /* Re-bind topbar TOC button cleanly (removes any duplicate listeners) */
  var topTocBtn = d.getElementById('t128-tocBtn');
  if (topTocBtn) {
    var fresh = topTocBtn.cloneNode(true);
    topTocBtn.parentNode.replaceChild(fresh, topTocBtn);
    fresh.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      toggleToc();
    });
  }

  /* Backdrop click immediately closes TOC */
  bg.addEventListener('click', function(e) {
    e.preventDefault();
    e.stopPropagation();
    closeToc();
  });

  /* Delegated clicks for TOC close, TOC links auto-hide, 2-dot dock buttons, study highlights */
  d.addEventListener('click', function(e) {
    var t = e.target;
    if (!t || !t.closest) return;

    if (t.closest('#t130-tocClose') || t.closest('#tocx')) {
      e.preventDefault();
      e.stopPropagation();
      closeToc();
      return;
    }

    var hlBtn = t.closest('[data-studyhl-toggle], #nv-hl-btn');
    if (hlBtn) {
      e.preventDefault();
      e.stopPropagation();
      applyHl(de.classList.contains('hl-off'), true);
      return;
    }

    var nvToc = t.closest('#nv-toc-btn, [data-nv="toc"]');
    if (nvToc) {
      e.preventDefault();
      e.stopPropagation();
      var launch = d.getElementById('nvlaunch');
      if (launch) launch.removeAttribute('open');
      toggleToc();
      return;
    }

    /* Auto-hide mobile TOC immediately when clicking ANY link inside #toc */
    var tocLink = t.closest('#toc a[href]');
    if (tocLink && isMobile()) {
      b.classList.remove('tocopen');
      syncTocState();
    }

    /* Close 2-dot launcher when clicking outside */
    var launch2 = d.getElementById('nvlaunch');
    if (launch2 && launch2.hasAttribute('open') && !t.closest('#nvlaunch')) {
      launch2.removeAttribute('open');
      var thm = d.getElementById('thm');
      if (thm) thm.classList.remove('open');
    }
  }, true);

  /* Escape closes mobile TOC and 2-dot launcher */
  d.addEventListener('keydown', function(e) {
    if (e.key !== 'Escape') return;
    if (isMobile() && b.classList.contains('tocopen')) closeToc();
    var launch = d.getElementById('nvlaunch');
    if (launch && launch.hasAttribute('open')) {
      launch.removeAttribute('open');
      var thm = d.getElementById('thm');
      if (thm) thm.classList.remove('open');
    }
  });

  /* Keep aria-expanded synced on resize */
  window.addEventListener('resize', function() {
    if (!isMobile() && b.classList.contains('tocopen')) b.classList.remove('tocopen');
    syncTocState();
  }, { passive: true });

  syncTocState();
})();
