/* t133: remove legacy #toc .tocpages, smooth #tocgrip horizontal drag-resize, live-tinted theme buttons & reading controls */
(function(){
  'use strict';
  var d = document, de = d.documentElement, b = d.body;
  if (!b) return;

  /* === 1. Purge any dynamically injected #toc .tocpages === */
  function killTocPages() {
    [].forEach.call(d.querySelectorAll('#toc .tocpages'), function(el) { el.remove(); });
  }
  killTocPages();
  setTimeout(killTocPages, 200);
  setTimeout(killTocPages, 800);

  /* === 2. Smooth Horizontal Drag-Resize on #tocgrip (Desktop + Mobile) === */
  (function initTocResize() {
    var grip = d.getElementById('tocgrip');
    var toc = d.getElementById('toc');
    if (!grip || !toc) return;
    // Clone to remove any stale legacy listeners
    var fresh = grip.cloneNode(true);
    grip.parentNode.replaceChild(fresh, grip);
    grip = fresh;

    var KD = 't133.tw', KM = 't133.twm';
    function isWide() { return window.innerWidth >= 1100; }
    function clamp(v) {
      if (isWide()) return Math.max(200, Math.min(480, Math.round(v)));
      return Math.max(200, Math.min(Math.round(window.innerWidth * 0.9), Math.round(v)));
    }
    function applyW(v, save) {
      v = clamp(v);
      var prop = isWide() ? '--tw' : '--twm';
      de.style.setProperty(prop, v + 'px');
      if (isWide()) de.style.setProperty('--tw-hold', v + 'px');
      if (save) { try { localStorage.setItem(isWide() ? KD : KM, String(v)); } catch (e) {} }
    }
    // Restore saved widths
    try {
      var sd = +localStorage.getItem(KD);
      if (sd >= 200 && sd <= 480) de.style.setProperty('--tw', sd + 'px');
      var sm = +localStorage.getItem(KM);
      if (sm >= 200 && sm <= window.innerWidth * 0.9) de.style.setProperty('--twm', sm + 'px');
    } catch (e) {}

    var dragging = false, startX = 0, startW = 0, lastW = 0;
    grip.addEventListener('pointerdown', function(e) {
      if (e.button && e.button > 0) return;
      dragging = true;
      startX = e.clientX;
      startW = Math.round(toc.getBoundingClientRect().width);
      lastW = startW;
      b.classList.add('tocdrag');
      try { grip.setPointerCapture(e.pointerId); } catch (err) {}
      e.preventDefault();
    });
    grip.addEventListener('pointermove', function(e) {
      if (!dragging) return;
      lastW = clamp(startW + (e.clientX - startX));
      applyW(lastW, false);
    });
    function endDrag(e) {
      if (!dragging) return;
      dragging = false;
      b.classList.remove('tocdrag');
      applyW(lastW, true);
      try { grip.releasePointerCapture(e.pointerId); } catch (err) {}
    }
    grip.addEventListener('pointerup', endDrag);
    grip.addEventListener('pointercancel', endDrag);
    grip.addEventListener('dblclick', function() {
      applyW(isWide() ? 290 : Math.min(310, Math.round(window.innerWidth * 0.84)), true);
    });
  })();

  /* === 3. Upgrade #t131-thpop with Live-Tinted Theme Buttons + Functional Reading Controls === */
  var THEME_META = [
    ['starry','#080f26','#eaf0fa','#e0b84c','深夜星空'],
    ['dawn','#f9f4eb','#1f2430','#b7791f','晨光暖白'],
    ['jade','#03201e','#e4f5f0','#4fd1c5','青绿山水'],
    ['grape','#140a26','#efe8ff','#b49cff','葡萄紫韵'],
    ['sakura','#fbf1f4','#2d1922','#db2777','樱花粉'],
    ['ocean','#031a2e','#e2f1ff','#38bdf8','深海蓝'],
    ['amber','#1c1108','#faecd8','#f59e0b','秋叶琥珀'],
    ['cloud','#f4f5f7','#1e293b','#475569','云端灰白'],
    ['eye','#eaf3e5','#18291d','#2f855a','护眼绿'],
    ['inkjade','#0b1110','#e6f2ef','#34d399','墨玉'],
    ['navy','#0a1020','#e8eefc','#d4af37','午夜藏蓝'],
    ['court','#f3ead8','#2b2114','#9a6b24','宫廷纸本'],
    ['celadon','#e8f0ea','#1b2d22','#2b7a57','青瓷'],
    ['wisteria','#efeaf4','#271d36','#7c3aed','紫藤晨雾'],
    ['charcoal','#161314','#f3e8ea','#e5989b','炭灰玫瑰'],
    ['graphite','#0f1011','#e8eaed','#9aa0a6','墨灰'],
    ['lights','#000000','#f0f0f0','#facc15','夜幕'],
    ['dim','#15202b','#e7edf4','#38bdf8','暗蓝灰'],
    ['paper','#f5f7fa','#172033','#1d4ed8','雅白'],
    ['warm','#fbfbfa','#22201c','#a16207','素纸'],
    ['mono','#ffffff','#111111','#333333','素净']
  ];
  var TMAP = {};
  THEME_META.forEach(function(t) { TMAP[t[0]] = t; });

  function applyFs(sz, save) {
    if (sz === 'sm' || sz === 'lg') de.setAttribute('data-fs', sz);
    else { sz = 'md'; de.removeAttribute('data-fs'); }
    if (save) { try { localStorage.setItem('ui.fs', sz); } catch (e) {} }
    [].forEach.call(d.querySelectorAll('[data-fs-set]'), function(bt) {
      bt.setAttribute('aria-pressed', bt.getAttribute('data-fs-set') === sz ? 'true' : 'false');
    });
  }
  function applyVivid(on, save) {
    de.classList.toggle('hl-vivid', !!on);
    if (save) { try { localStorage.setItem('ui.hlvivid', on ? '1' : '0'); } catch (e) {} }
    [].forEach.call(d.querySelectorAll('[data-hlstyle]'), function(bt) {
      var isV = bt.getAttribute('data-hlstyle') === 'vivid';
      bt.setAttribute('aria-pressed', isV === !!on ? 'true' : 'false');
    });
  }
  function applyMotion(on, save) {
    de.classList.toggle('no-motion', !on);
    if (save) { try { localStorage.setItem('ui.motion', on ? '1' : '0'); } catch (e) {} }
    [].forEach.call(d.querySelectorAll('[data-motion-set]'), function(bt) {
      var want = bt.getAttribute('data-motion-set') === 'on';
      bt.setAttribute('aria-pressed', want === !!on ? 'true' : 'false');
    });
  }

  function enhanceThemePop() {
    var pop = d.getElementById('t131-thpop');
    if (!pop || pop.getAttribute('data-t133') === '1') return;
    pop.setAttribute('data-t133', '1');

    // Insert rich live-synced reading controls right after highlight section
    var sec = pop.querySelector('.t131-pop-sec');
    if (sec) {
      var ctrl = d.createElement('div');
      ctrl.className = 't133-ctrl-grid';
      ctrl.innerHTML =
        '<div class="t133-ctrl-row">' +
          '<span class="t133-ctrl-lbl">🖍️ 笔记风格</span>' +
          '<span class="t133-seg" role="group" aria-label="笔记风格">' +
            '<button type="button" data-hlstyle="soft" aria-pressed="true">柔和</button>' +
            '<button type="button" data-hlstyle="vivid" aria-pressed="false">醒目</button>' +
          '</span>' +
        '</div>' +
        '<div class="t133-ctrl-row">' +
          '<span class="t133-ctrl-lbl">🔤 阅读字号</span>' +
          '<span class="t133-seg" role="group" aria-label="阅读字号">' +
            '<button type="button" data-fs-set="sm" aria-pressed="false">A-</button>' +
            '<button type="button" data-fs-set="md" aria-pressed="true">标准</button>' +
            '<button type="button" data-fs-set="lg" aria-pressed="false">A+</button>' +
          '</span>' +
        '</div>' +
        '<div class="t133-ctrl-row">' +
          '<span class="t133-ctrl-lbl">✨ 图谱动效</span>' +
          '<span class="t133-seg" role="group" aria-label="图谱动效">' +
            '<button type="button" data-motion-set="on" aria-pressed="true">开</button>' +
            '<button type="button" data-motion-set="off" aria-pressed="false">关</button>' +
          '</span>' +
        '</div>' +
        '<div class="t133-ctrl-row">' +
          '<span class="t133-ctrl-lbl">📂 折叠卡片</span>' +
          '<span class="t133-seg" role="group" aria-label="页面折叠控制">' +
            '<button type="button" data-fold-all="open">全展</button>' +
            '<button type="button" data-fold-all="close">全收</button>' +
          '</span>' +
        '</div>';
      sec.parentNode.insertBefore(ctrl, sec.nextSibling);
    }

    // Apply live theme bg/text/accent colors to all 21 theme buttons
    [].forEach.call(pop.querySelectorAll('.t131-thbtn[data-theme-set]'), function(btn) {
      var k = btn.getAttribute('data-theme-set');
      var m = TMAP[k];
      if (!m) return;
      btn.classList.add('t133-tinted');
      btn.style.setProperty('--tbg', m[1]);
      btn.style.setProperty('--ttx', m[2]);
      btn.style.setProperty('--tacc', m[3]);
    });

    pop.addEventListener('click', function(e) {
      var t = e.target;
      if (!t || !t.closest) return;
      var fsB = t.closest('[data-fs-set]');
      if (fsB) { applyFs(fsB.getAttribute('data-fs-set'), true); return; }
      var stB = t.closest('[data-hlstyle]');
      if (stB) { applyVivid(stB.getAttribute('data-hlstyle') === 'vivid', true); return; }
      var moB = t.closest('[data-motion-set]');
      if (moB) { applyMotion(moB.getAttribute('data-motion-set') === 'on', true); return; }
      var fdB = t.closest('[data-fold-all]');
      if (fdB) {
        var open = fdB.getAttribute('data-fold-all') === 'open';
        [].forEach.call(d.querySelectorAll('#main details:not(.about-page)'), function(dt) { dt.open = open; });
      }
    });

    // Restore persisted reading settings
    try {
      applyFs(localStorage.getItem('ui.fs') || 'md', false);
      applyVivid(localStorage.getItem('ui.hlvivid') === '1', false);
      applyMotion(localStorage.getItem('ui.motion') !== '0', false);
    } catch (e) {}
  }

  enhanceThemePop();
  setTimeout(enhanceThemePop, 120);
})();
