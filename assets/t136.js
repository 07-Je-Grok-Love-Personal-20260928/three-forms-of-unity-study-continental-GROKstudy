/* t136: 6 dramatically distinct one-click visual memory annotation systems + pure off mode */
(function () {
  'use strict';
  var d = document, de = d.documentElement;
  var KEY = 'ui.hl.sys';
  var VALID = { glass: 1, marker: 1, ink: 1, focus: 1, pill: 1, rubric: 1, off: 1 };

  function getSys() {
    try {
      var s = localStorage.getItem(KEY);
      if (s && VALID[s]) return s;
      if (localStorage.getItem('mk.off') === '1') return 'off';
    } catch (e) {}
    return 'glass';
  }

  function applySys(sys, save) {
    if (!VALID[sys]) sys = 'glass';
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
    if (!pop || pop.getAttribute('data-t136') === '1') return;
    var oldSeg = pop.querySelector('.t134-ctrl-seg[aria-label="记忆标记模式"]');
    if (!oldSeg) return;
    pop.setAttribute('data-t136', '1');

    var container = oldSeg.parentNode;
    var oldLeg = container.querySelector('.t134-hl-legend');
    if (oldLeg) oldLeg.remove();

    var grid = d.createElement('div');
    grid.className = 't136-sys-grid';
    grid.setAttribute('role', 'group');
    grid.setAttribute('aria-label', '六大记忆标记体系切换');
    grid.innerHTML =
      '<button type="button" class="t136-sys-btn" data-hlsys-set="glass" aria-pressed="true">🌟 琉璃彩韵</button>' +
      '<button type="button" class="t136-sys-btn" data-hlsys-set="marker" aria-pressed="false">🖍️ 荧光手账</button>' +
      '<button type="button" class="t136-sys-btn" data-hlsys-set="ink" aria-pressed="false">🖋️ 钢笔精批</button>' +
      '<button type="button" class="t136-sys-btn" data-hlsys-set="focus" aria-pressed="false">🎯 聚光背诵</button>' +
      '<button type="button" class="t136-sys-btn" data-hlsys-set="pill" aria-pressed="false">🏷️ 徽章逻辑</button>' +
      '<button type="button" class="t136-sys-btn" data-hlsys-set="rubric" aria-pressed="false">📜 古典朱批</button>' +
      '<button type="button" class="t136-sys-btn t136-off-btn" data-hlsys-set="off" aria-pressed="false">🚫 纯读关闭（零标记）</button>';
    oldSeg.replaceWith(grid);

    var leg = d.createElement('div');
    leg.className = 't136-legend';
    leg.innerHTML =
      '<span class="hl-core">核心金句</span>' +
      '<span class="hl-christ">基督三一</span>' +
      '<span class="hl-cov">圣约恩典</span>' +
      '<span class="hl-warn">罪与辨析</span>' +
      '<span class="hl-logic">逻辑骨架</span>' +
      '<span class="hl-glory">安慰确据</span>';
    container.appendChild(leg);

    grid.addEventListener('click', function (e) {
      var bt = e.target && e.target.closest && e.target.closest('[data-hlsys-set]');
      if (bt) applySys(bt.getAttribute('data-hlsys-set'), true);
    });
    applySys(getSys(), false);
  }

  mountSwitcher();
  setTimeout(mountSwitcher, 200);
  setTimeout(mountSwitcher, 600);
})();
