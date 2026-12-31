/* t131: sleek top-right theme+highlight popover, remove TOC visited checkmarks, unified highlight state */
(function(){
  'use strict';
  var d = document, de = d.documentElement, b = d.body;
  if (!b) return;

  var THEMES = [
    ['starry','#080f26','深夜星空'],
    ['dawn','#f9f4eb','晨光暖白'],
    ['jade','#03201e','青绿山水'],
    ['grape','#140a26','葡萄紫韵'],
    ['sakura','#fbf1f4','樱花粉'],
    ['ocean','#031a2e','深海蓝'],
    ['amber','#1c1108','秋叶琥珀'],
    ['cloud','#f4f5f7','云端灰白'],
    ['eye','#eaf3e5','护眼绿'],
    ['inkjade','#0b1110','墨玉'],
    ['navy','#0a1020','午夜藏蓝'],
    ['court','#f3ead8','宫廷纸本'],
    ['celadon','#e8f0ea','青瓷'],
    ['wisteria','#efeaf4','紫藤晨雾'],
    ['charcoal','#161314','炭灰玫瑰'],
    ['graphite','#0f1011','墨灰'],
    ['lights','#000000','夜幕'],
    ['dim','#15202b','暗蓝灰'],
    ['paper','#f5f7fa','雅白'],
    ['warm','#fbfbfa','素纸'],
    ['mono','#ffffff','素净']
  ];
  var THEME_MAP = {};
  THEMES.forEach(function(t){ THEME_MAP[t[0]] = t[1]; });

  /* === 1. Strip any visited .done checkmarks in #toc === */
  function cleanTocDone() {
    var toc = d.getElementById('toc');
    if (!toc) return;
    [].forEach.call(toc.querySelectorAll('.done'), function(el) { el.classList.remove('done'); });
  }
  cleanTocDone();
  setTimeout(cleanTocDone, 300);

  /* === 2. Unified Highlight State (syncs hl-off AND mkoff) === */
  var HL_KEY = 'ui.studyhl';
  function getHlOn() {
    try { return localStorage.getItem(HL_KEY) !== '0'; } catch (e) { return true; }
  }
  function setHl(on, save) {
    de.classList.toggle('hl-off', !on);
    de.classList.toggle('mkoff', !on);
    if (save) {
      try {
        localStorage.setItem(HL_KEY, on ? '1' : '0');
        localStorage.setItem('mk.off', on ? '0' : '1');
      } catch (e) {}
    }
    var sw = d.getElementById('t131-hlSwitch');
    if (sw) sw.setAttribute('aria-pressed', on ? 'true' : 'false');
    var st = d.getElementById('t131-hlState');
    if (st) st.textContent = on ? '已开启 · 四色层次记忆' : '已关闭 · 纯净原文阅读';
  }

  /* === 3. Apply Theme === */
  function applyTheme(key, save) {
    if (!THEME_MAP[key]) key = 'starry';
    de.setAttribute('data-theme', key);
    var meta = d.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', THEME_MAP[key]);
    if (save) {
      try {
        localStorage.setItem('ui.theme', key);
        localStorage.setItem('ui.theme.t129', '1');
      } catch (e) {}
    }
    [].forEach.call(d.querySelectorAll('[data-theme-set]'), function(btn) {
      btn.setAttribute('aria-checked', btn.getAttribute('data-theme-set') === key ? 'true' : 'false');
    });
  }

  /* === 4. Build Sleek Top-Right Theme & Highlight Popover === */
  var pop = d.getElementById('t131-thpop');
  if (!pop) {
    pop = d.createElement('div');
    pop.id = 't131-thpop';
    pop.setAttribute('role', 'dialog');
    pop.setAttribute('aria-label', '外观主题与重点笔记');
    var gridHtml = THEMES.map(function(t) {
      return '<button type="button" class="t131-thbtn" role="menuitemradio" data-theme-set="' + t[0] + '" aria-checked="false">' +
        '<span class="sw" style="--sw:' + t[1] + '"></span><span>' + t[2] + '</span></button>';
    }).join('');
    pop.innerHTML =
      '<div class="t131-pop-sec">' +
        '<div class="t131-hl-row">' +
          '<div class="t131-hl-meta"><b>✨ 重点笔记标记</b><small id="t131-hlState">已开启 · 四色层次记忆</small></div>' +
          '<button type="button" class="t131-switch" id="t131-hlSwitch" aria-label="切换重点笔记显示" aria-pressed="true"></button>' +
        '</div>' +
        '<div class="t131-hl-chips">' +
          '<i class="hl-core">核心主旨</i><i class="hl-christ">基督与三一</i><i class="hl-logic">逻辑骨架</i><i class="hl-key">关键教义</i>' +
        '</div>' +
      '</div>' +
      '<div class="t131-pop-title">主题配色（21 套）</div>' +
      '<div class="t131-thgrid" role="menu">' + gridHtml + '</div>';
    b.appendChild(pop);
  }

  function closePop() {
    pop.classList.remove('open');
    var thBtn = d.getElementById('t128-thBtn');
    if (thBtn) thBtn.setAttribute('aria-expanded', 'false');
  }
  function openPop() {
    pop.classList.add('open');
    var thBtn = d.getElementById('t128-thBtn');
    if (thBtn) thBtn.setAttribute('aria-expanded', 'true');
  }

  /* Bind top-right theme button (replace any old listeners from t128/t129) */
  function bindTopThemeBtn() {
    var th = d.getElementById('t128-thBtn');
    if (!th) return;
    var fresh = th.cloneNode(true);
    th.parentNode.replaceChild(fresh, th);
    fresh.setAttribute('aria-expanded', 'false');
    fresh.setAttribute('aria-controls', 't131-thpop');
    fresh.addEventListener('click', function(e) {
      e.preventDefault();
      e.stopPropagation();
      if (pop.classList.contains('open')) closePop();
      else openPop();
    });
  }
  bindTopThemeBtn();
  setTimeout(bindTopThemeBtn, 60);

  pop.addEventListener('click', function(e) {
    e.stopPropagation();
    var sw = e.target.closest && e.target.closest('#t131-hlSwitch');
    if (sw) {
      setHl(de.classList.contains('hl-off'), true);
      return;
    }
    var tb = e.target.closest && e.target.closest('[data-theme-set]');
    if (tb) {
      applyTheme(tb.getAttribute('data-theme-set'), true);
    }
  });

  d.addEventListener('click', function(e) {
    if (!pop.classList.contains('open')) return;
    if (e.target.closest && (e.target.closest('#t131-thpop') || e.target.closest('#t128-thBtn'))) return;
    closePop();
  });
  d.addEventListener('keydown', function(e) {
    if (e.key === 'Escape' && pop.classList.contains('open')) closePop();
  });

  setHl(getHlOn(), false);
  applyTheme(de.getAttribute('data-theme') || 'starry', false);
})();
