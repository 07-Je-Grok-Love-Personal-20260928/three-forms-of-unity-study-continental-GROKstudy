/* t137: 10 dramatically distinct Continental Reformed semantic annotation systems + pure off mode */
(function () {
  'use strict';
  var d = document, de = d.documentElement;
  var KEY = 'ui.hl.sys137';
  var SYSTEMS = [
    { id: 'aurora',      label: '✨ 晨曦彩韵', sw: ['#f5c444', '#38bdf8', '#34d399'] },
    { id: 'watercolor',  label: '🎨 水彩晕染', sw: ['#fb923c', '#38bdf8', '#4ade80'] },
    { id: 'highlighter', label: '🖍️ 荧光手账', sw: ['#fde047', '#7dd3fc', '#86efac'] },
    { id: 'calligraphy', label: '🖋️ 钢笔精批', sw: ['#eab308', '#3b82f6', '#ec4899'] },
    { id: 'spotlight',   label: '🎯 聚光背诵', sw: ['#fef08a', '#64748b', '#34d399'] },
    { id: 'rubric',      label: '📜 改教朱批', sw: ['#dc2626', '#d4af37', '#16a34a'] },
    { id: 'capsule',     label: '🏷️ 逻辑胶囊', sw: ['#eab308', '#0ea5e9', '#a855f7'] },
    { id: 'editorial',   label: '📰 精装书评', sw: ['#b45309', '#1e40af', '#047857'] },
    { id: 'gemstone',    label: '💎 晶钻流光', sw: ['#facc15', '#6366f1', '#f43f5e'] },
    { id: 'breeze',      label: '🍃 清风微注', sw: ['#eab308', '#60a5fa', '#6ee7b7'] }
  ];
  var VALID = { off: 1 };
  SYSTEMS.forEach(function (s) { VALID[s.id] = 1; });

  function getSys() {
    try {
      var s = localStorage.getItem(KEY);
      if (s && VALID[s]) return s;
      if (localStorage.getItem('mk.off') === '1') return 'off';
    } catch (e) {}
    return 'aurora';
  }

  function applySys(sys, save) {
    if (!VALID[sys]) sys = 'aurora';
    de.setAttribute('data-hl-sys', sys);
    de.setAttribute('data-hlmode', sys === 'off' ? 'off' : 'full');
    de.classList.toggle('mkoff', sys === 'off');
    if (save) {
      try {
        localStorage.setItem(KEY, sys);
        localStorage.setItem('mk.off', sys === 'off' ? '1' : '0');
      } catch (e) {}
    }
    [].forEach.call(d.querySelectorAll('[data-hlsys-set]'), function (bt) {
      bt.setAttribute('aria-pressed', bt.getAttribute('data-hlsys-set') === sys ? 'true' : 'false');
    });
  }

  applySys(getSys(), false);

  function mountSwitcher() {
    var pop = d.getElementById('t131-thpop');
    if (!pop || pop.getAttribute('data-t137') === '1') return;
    var anchor = pop.querySelector('.t136-sys-grid') || pop.querySelector('.t134-ctrl-seg[aria-label="记忆标记模式"]');
    if (!anchor) return;
    pop.setAttribute('data-t137', '1');

    var container = anchor.parentNode;
    [].forEach.call(container.querySelectorAll('.t134-hl-legend,.t136-legend,.t137-legend'), function (n) { n.remove(); });

    var grid = d.createElement('div');
    grid.className = 't137-sys-grid';
    grid.setAttribute('role', 'group');
    grid.setAttribute('aria-label', '十大改革宗语义标记体系切换');
    grid.innerHTML = SYSTEMS.map(function (s) {
      var dots = s.sw.map(function (c) { return '<i style="background:' + c + '"></i>'; }).join('');
      return '<button type="button" class="t137-sys-btn" data-hlsys-set="' + s.id + '" aria-pressed="false">' +
        '<span>' + s.label + '</span><span class="t137-sw" aria-hidden="true">' + dots + '</span></button>';
    }).join('') +
      '<button type="button" class="t137-sys-btn t137-off-btn" data-hlsys-set="off" aria-pressed="false">🚫 纯读关闭（零标记）</button>';
    anchor.replaceWith(grid);

    var leg = d.createElement('div');
    leg.className = 't137-legend';
    leg.innerHTML =
      '<span class="m-core">核心本质</span>' +
      '<span class="m-struct">结构纲目</span>' +
      '<span class="m-logic">逻辑链接</span>' +
      '<span class="m-gospel">恩典应许</span>' +
      '<span class="m-covenant">圣约根基</span>' +
      '<span class="m-warn">罪与警示</span>' +
      '<span class="m-pivot">要点精粹</span>';
    container.appendChild(leg);

    grid.addEventListener('click', function (e) {
      var bt = e.target && e.target.closest && e.target.closest('[data-hlsys-set]');
      if (bt) applySys(bt.getAttribute('data-hlsys-set'), true);
    });
    applySys(getSys(), false);
  }

  mountSwitcher();
  setTimeout(mountSwitcher, 150);
  setTimeout(mountSwitcher, 500);
})();
