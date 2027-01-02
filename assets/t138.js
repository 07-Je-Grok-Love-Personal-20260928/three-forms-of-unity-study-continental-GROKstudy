/* t138: Unified 3-tab top-right Settings Center (21 themes / 12 systems x 12 palettes / reading aids + 5 Bible sources),
   universal single/multi-chapter Bible popup engine, dawn light default, 60fps passive rAF scroll */
(function () {
  'use strict';
  var d = document, de = d.documentElement;

  /* ==========================================================================
     1. STATE & CONSTANTS
     ========================================================================== */
  var THEMES = [
    ['dawn','#f9f4eb','#2c2214','晨曦米白'],
    ['paper','#f5f7fa','#1e293b','雅白纸本'],
    ['court','#f3ead8','#2c2112','宫廷羊皮'],
    ['warm','#fbfbfa','#26221b','素纸暖白'],
    ['eye','#eaf3e5','#173320','护眼青绿'],
    ['celadon','#e8f0ea','#14332a','青瓷雅白'],
    ['sakura','#fbf1f4','#3d1c27','樱花粉白'],
    ['wisteria','#efeaf4','#2a1f3d','紫藤晨雾'],
    ['cloud','#f4f5f7','#1e293b','云端灰白'],
    ['mono','#ffffff','#111827','极简素净'],
    ['starry','#080f26','#e8ecf6','深夜星空'],
    ['navy','#0a1020','#e2e8f0','午夜藏蓝'],
    ['jade','#03201e','#d1fae5','青绿山水'],
    ['ocean','#031a2e','#dbeafe','深海幽蓝'],
    ['grape','#140a26','#f3e8ff','葡萄紫韵'],
    ['amber','#1c1108','#fef3c7','秋叶琥珀'],
    ['inkjade','#0b1110','#d1fae5','墨玉深青'],
    ['charcoal','#161314','#f5d0d6','炭灰玫瑰'],
    ['graphite','#0f1011','#e5e7eb','石墨深灰'],
    ['dim','#15202b','#e2e8f0','暗蓝夜读'],
    ['lights','#000000','#f1f5f9','纯黑夜幕']
  ];
  var THEME_BG = {};
  THEMES.forEach(function (t) { THEME_BG[t[0]] = t[1]; });

  var SYSTEMS = [
    { id: 'aurora',      label: '✨ 晨曦彩韵' },
    { id: 'watercolor',  label: '🎨 水彩晕染' },
    { id: 'highlighter', label: '🖍️ 荧光手账' },
    { id: 'calligraphy', label: '🖋️ 钢笔精批' },
    { id: 'spotlight',   label: '🎯 聚光背诵' },
    { id: 'rubric',      label: '📜 改教朱批' },
    { id: 'capsule',     label: '🏷️ 逻辑胶囊' },
    { id: 'editorial',   label: '📰 精装书评' },
    { id: 'gemstone',    label: '💎 晶钻流光' },
    { id: 'breeze',      label: '🍃 清风微注' },
    { id: 'sermon',      label: '🏛️ 讲台大纲' },
    { id: 'blocks',      label: '🧱 色块记忆' }
  ];

  var PALETTES = [
    { id: 'classic',   label: '晨曦琉璃', sw: ['#854d0e','#0369a1','#047857'] },
    { id: 'parchment', label: '羊皮朱砂', sw: ['#991b1b','#854d0e','#166534'] },
    { id: 'forest',    label: '翡翠松烟', sw: ['#065f46','#3f6212','#854d0e'] },
    { id: 'ocean',     label: '海天靛蓝', sw: ['#1e3a8a','#0e7490','#3730a3'] },
    { id: 'morandi',   label: '樱雾莫兰迪', sw: ['#7c3f34','#2d5575','#296146'] },
    { id: 'amber',     label: '琥珀暖金', sw: ['#92400e','#9a3412','#166534'] },
    { id: 'violet',    label: '极光紫韵', sw: ['#581c87','#4c1d95','#86198f'] },
    { id: 'celadon',   label: '青瓷雅韵', sw: ['#115e59','#065f46','#0c4a6e'] },
    { id: 'berry',     label: '玫瑰浆果', sw: ['#9d174d','#be123c','#6b21a8'] },
    { id: 'contrast',  label: '高对比速背', sw: ['#713f12','#075985','#9f1239'] },
    { id: 'mint',      label: '森林薄荷', sw: ['#047857','#0f766e','#0369a1'] },
    { id: 'coral',     label: '珊瑚霞光', sw: ['#9a3412','#be123c','#047857'] }
  ];

  var BIBLE_SOURCES = [
    { id: 'rcuv_local',   label: '① 和合本修订版 2010（内置离线·极速）', short: '和合本修订版 2010' },
    { id: 'cuv_local',    label: '② 和合本 CUV（内置离线镜像）', short: '和合本 CUV（离线）' },
    { id: 'bolls_cuv',    label: '③ Bolls 在线圣经（和合本实时源）', short: 'Bolls 和合本（在线）' },
    { id: 'getbible_cus', label: '④ GetBible 在线圣经（简体镜像）', short: 'GetBible 简体（在线）' },
    { id: 'bilingual',    label: '⑤ 中英对照（和合本2010 + WEB英文）', short: '中英对照 RCUV+WEB' }
  ];

  function lsGet(k, fb) { try { var v = localStorage.getItem(k); return v !== null ? v : fb; } catch (e) { return fb; } }
  function lsSet(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }

  function applyTheme(t, save) {
    if (!THEME_BG[t]) t = 'dawn';
    de.setAttribute('data-theme', t);
    var m = d.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute('content', THEME_BG[t]);
    if (save) { lsSet('ui.theme', t); lsSet('ui.theme.t138', '1'); }
    syncPressed('[data-th-set]', t);
  }
  function applySys(sys, save) {
    var ok = sys === 'off' || SYSTEMS.some(function (s) { return s.id === sys; });
    if (!ok) sys = 'aurora';
    de.setAttribute('data-hl-sys', sys);
    de.setAttribute('data-hlmode', sys === 'off' ? 'off' : 'full');
    if (save) lsSet('ui.hl.sys138', sys);
    syncPressed('[data-hlsys-set]', sys);
  }
  function applyPal(pal, save) {
    var ok = PALETTES.some(function (p) { return p.id === pal; });
    if (!ok) pal = 'classic';
    de.setAttribute('data-hlpal', pal);
    if (save) lsSet('ui.hl.pal138', pal);
    syncPressed('[data-hlpal-set]', pal);
  }
  function applyFs(fs, save) {
    var v = Math.max(85, Math.min(130, parseInt(fs, 10) || 100));
    de.style.fontSize = (v === 100 ? '' : (v + '%'));
    if (save) lsSet('ui.fs138', String(v));
    var lab = d.getElementById('t138-fs-val');
    if (lab) lab.textContent = v + '%';
  }
  function applyLh(lh, save) {
    var map = { compact: '1.62', comfy: '1.84', airy: '2.08' };
    if (!map[lh]) lh = 'comfy';
    de.style.setProperty('--t138-lh', map[lh]);
    if (save) lsSet('ui.lh138', lh);
    syncPressed('[data-lh-set]', lh);
  }
  function applyLs(ls, save) {
    var map = { std: '0em', wide: '0.04em' };
    if (!map[ls]) ls = 'std';
    de.style.setProperty('--t138-ls', map[ls]);
    if (save) lsSet('ui.ls138', ls);
    syncPressed('[data-ls-set]', ls);
  }
  function applyFlag(attr, key, val, save) {
    val = (val === 'on' || val === 'off') ? val : 'off';
    de.setAttribute(attr, val);
    if (save) lsSet(key, val);
    syncPressed('[data-flag="' + attr + '"]', val);
  }
  function applyBsrc(src, save) {
    var ok = BIBLE_SOURCES.some(function (s) { return s.id === src; });
    if (!ok) src = 'rcuv_local';
    if (save) lsSet('ui.bsrc138', src);
    syncPressed('[data-bsrc-set]', src);
  }
  function getBsrc() {
    var s = lsGet('ui.bsrc138', 'rcuv_local');
    return BIBLE_SOURCES.some(function (x) { return x.id === s; }) ? s : 'rcuv_local';
  }
  function syncPressed(sel, val) {
    [].forEach.call(d.querySelectorAll(sel), function (el) {
      var k = el.getAttribute('data-core-set') || el.getAttribute('data-th-set') || el.getAttribute('data-hlsys-set') || el.getAttribute('data-hlpal-set') || el.getAttribute('data-lh-set') || el.getAttribute('data-ls-set') || el.getAttribute('data-bsrc-set') || el.getAttribute('data-val');
      el.setAttribute('aria-pressed', k === val ? 'true' : 'false');
    });
  }

  // Initial state apply (default theme = dawn!)
  var initTheme = lsGet('ui.theme', '');
  if (!lsGet('ui.theme.t138', '')) {
    if (!initTheme || initTheme === 'starry' || initTheme === 'night') initTheme = 'dawn';
    lsSet('ui.theme.t138', '1');
    lsSet('ui.theme', initTheme);
  }
  applyTheme(initTheme || 'dawn', false);
  applySys(lsGet('ui.hl.sys138', 'aurora'), false);
  applyPal(lsGet('ui.hl.pal138', 'classic'), false);
  applyFs(lsGet('ui.fs138', '100'), false);
  applyLh(lsGet('ui.lh138', 'comfy'), false);
  applyLs(lsGet('ui.ls138', 'std'), false);
  applyFlag('data-focus', 'ui.focus138', lsGet('ui.focus138', 'off'), false);
  applyFlag('data-motion', 'ui.motion138', lsGet('ui.motion138', 'on'), false);
  applyFlag('data-prog', 'ui.prog138', lsGet('ui.prog138', 'on'), false);

  /* ==========================================================================
     2. UNIFIED TOP-RIGHT 3-TAB SETTINGS CENTER (#t131-thpop)
     ========================================================================== */
  function buildSettingsCenter() {
    var pop = d.getElementById('t131-thpop');
    if (!pop || pop.getAttribute('data-t138') === '1') return;
    pop.setAttribute('data-t138', '1');

    var thBtn = d.getElementById('t128-thBtn');
    if (thBtn) {
      thBtn.setAttribute('title', '设置中心（主题·标记·阅读·圣经源）');
      thBtn.setAttribute('aria-label', '设置中心');
    }

    var themeHtml = '<div class="t138-sec-hd"><span>主题配色（21 套，默认晨曦米白）</span></div><div class="t138-grid2">' +
      THEMES.map(function (t) {
        return '<button type="button" class="t138-th-btn" data-th-set="' + t[0] + '" aria-pressed="false" style="background:' + t[1] + ';color:' + t[2] + '">' +
          '<span class="t138-th-dot" style="background:' + t[2] + '"></span><span>' + t[3] + '</span></button>';
      }).join('') + '</div>';

    var sysHtml = '<div class="t138-sec-hd"><span>标记系统（12 套 + 纯读关闭）</span></div><div class="t138-grid2">' +
      SYSTEMS.map(function (s) {
        return '<button type="button" class="t138-btn" data-hlsys-set="' + s.id + '" aria-pressed="false"><span>' + s.label + '</span></button>';
      }).join('') +
      '<button type="button" class="t138-btn full" data-hlsys-set="off" aria-pressed="false">🚫 纯读关闭（零标记）</button></div>';

    var palHtml = '<div class="t138-sec-hd"><span>标记配色（12 套 WCAG AA 方案）</span></div><div class="t138-grid2">' +
      PALETTES.map(function (p) {
        var dots = p.sw.map(function (c) { return '<i style="background:' + c + '"></i>'; }).join('');
        return '<button type="button" class="t138-btn" data-hlpal-set="' + p.id + '" aria-pressed="false"><span>' + p.label + '</span><span class="t138-sw">' + dots + '</span></button>';
      }).join('') + '</div>' +
      '<div class="t138-legend"><span class="m-core">核心本质</span><span class="m-struct">结构纲目</span><span class="m-logic">逻辑链接</span><span class="m-gospel">恩典应许</span><span class="m-covenant">圣约根基</span><span class="m-warn">罪与警示</span><span class="m-pivot">要点精粹</span></div>';

    var readHtml =
      '<div class="t138-row"><span>阅读字号</span><span class="t138-seg">' +
        '<button type="button" data-fs-delta="-5">A-</button>' +
        '<button type="button" id="t138-fs-val" data-fs-reset="100">100%</button>' +
        '<button type="button" data-fs-delta="5">A+</button></span></div>' +
      '<div class="t138-row"><span>正文行距</span><span class="t138-seg">' +
        '<button type="button" data-lh-set="compact">紧凑</button>' +
        '<button type="button" data-lh-set="comfy">舒适</button>' +
        '<button type="button" data-lh-set="airy">宽松</button></span></div>' +
      '<div class="t138-row"><span>正文字距</span><span class="t138-seg">' +
        '<button type="button" data-ls-set="std">标准</button>' +
        '<button type="button" data-ls-set="wide">舒展</button></span></div>' +
      '<div class="t138-row"><span>专注弱化</span><span class="t138-seg">' +
        '<button type="button" data-flag="data-focus" data-val="on">开</button>' +
        '<button type="button" data-flag="data-focus" data-val="off">关</button></span></div>' +
      '<div class="t138-row"><span>页面动效</span><span class="t138-seg">' +
        '<button type="button" data-flag="data-motion" data-val="on">开</button>' +
        '<button type="button" data-flag="data-motion" data-val="off">关</button></span></div>' +
      '<div class="t138-row"><span>阅读进度条</span><span class="t138-seg">' +
        '<button type="button" data-flag="data-prog" data-val="on">开</button>' +
        '<button type="button" data-flag="data-prog" data-val="off">关</button></span></div>' +
      '<div class="t138-row"><span>只看核心</span><span class="t138-seg">' +
        '<button type="button" data-core-set="on">开</button>' +
        '<button type="button" data-core-set="off">关</button></span></div>' +
      '<div class="t138-row"><span>辅助与折叠</span><span class="t138-seg">' +
        '<button type="button" data-det="open">展开全部辅助</button>' +
        '<button type="button" data-det="close">收起全部辅助</button></span></div>' +
      '<div class="t138-sec-hd"><span>📖 圣经经文弹窗数据源（5 源切换）</span></div>' +
      '<div class="t138-src-list">' +
        BIBLE_SOURCES.map(function (s) {
          return '<button type="button" class="t138-btn full" style="justify-content:flex-start" data-bsrc-set="' + s.id + '" aria-pressed="false">' + s.label + '</button>';
        }).join('') +
      '</div>' +
      '<div style="margin-top:8px"><button type="button" class="t138-btn full" data-reset-all="1">↺ 一键恢复默认设置</button></div>';

    pop.innerHTML =
      '<div class="t138-tabs" role="tablist" aria-label="设置中心分类">' +
        '<button type="button" class="t138-tab" role="tab" data-tab="theme" aria-selected="true">🎨 主题</button>' +
        '<button type="button" class="t138-tab" role="tab" data-tab="mark" aria-selected="false">✨ 标记</button>' +
        '<button type="button" class="t138-tab" role="tab" data-tab="read" aria-selected="false">📖 阅读</button>' +
      '</div>' +
      '<div class="t138-pane act" data-pane="theme">' + themeHtml + '</div>' +
      '<div class="t138-pane" data-pane="mark">' + sysHtml + palHtml + '</div>' +
      '<div class="t138-pane" data-pane="read">' + readHtml + '</div>';

    pop.addEventListener('click', function (e) {
      var t = e.target && e.target.closest ? e.target.closest('button') : null;
      if (!t) return;
      if (t.hasAttribute('data-tab')) {
        var tab = t.getAttribute('data-tab');
        [].forEach.call(pop.querySelectorAll('.t138-tab'), function (b) { b.setAttribute('aria-selected', b.getAttribute('data-tab') === tab ? 'true' : 'false'); });
        [].forEach.call(pop.querySelectorAll('.t138-pane'), function (p) { p.classList.toggle('act', p.getAttribute('data-pane') === tab); });
        return;
      }
      if (t.hasAttribute('data-th-set')) { applyTheme(t.getAttribute('data-th-set'), true); return; }
      if (t.hasAttribute('data-hlsys-set')) { applySys(t.getAttribute('data-hlsys-set'), true); return; }
      if (t.hasAttribute('data-hlpal-set')) { applyPal(t.getAttribute('data-hlpal-set'), true); return; }
      if (t.hasAttribute('data-lh-set')) { applyLh(t.getAttribute('data-lh-set'), true); return; }
      if (t.hasAttribute('data-ls-set')) { applyLs(t.getAttribute('data-ls-set'), true); return; }
      if (t.hasAttribute('data-bsrc-set')) { applyBsrc(t.getAttribute('data-bsrc-set'), true); return; }
      if (t.hasAttribute('data-fs-delta')) { applyFs((parseInt(lsGet('ui.fs138', '100'), 10) || 100) + parseInt(t.getAttribute('data-fs-delta'), 10), true); return; }
      if (t.hasAttribute('data-fs-reset')) { applyFs(100, true); return; }
      if (t.hasAttribute('data-flag')) {
        var attr = t.getAttribute('data-flag');
        var kmap = { 'data-focus': 'ui.focus138', 'data-motion': 'ui.motion138', 'data-prog': 'ui.prog138' };
        applyFlag(attr, kmap[attr], t.getAttribute('data-val'), true);
        return;
      }
      if (t.hasAttribute('data-core-set')) {
        var coreOn = t.getAttribute('data-core-set') === 'on';
        de.classList.toggle('coreonly', coreOn);
        lsSet('ui.core', coreOn ? '1' : '0');
        syncPressed('[data-core-set]', coreOn ? 'on' : 'off');
        return;
      }
      if (t.hasAttribute('data-det')) {
        var open = t.getAttribute('data-det') === 'open';
        [].forEach.call(d.querySelectorAll('#main details'), function (dt) { dt.open = open; });
        [].forEach.call(d.querySelectorAll('#main .sec-aux, #main .aux, #main .deep'), function (ax) { ax.classList.toggle('open', open); });
        return;
      }
      if (t.hasAttribute('data-reset-all')) {
        applyTheme('dawn', true); applySys('aurora', true); applyPal('classic', true);
        applyFs(100, true); applyLh('comfy', true); applyLs('std', true);
        applyFlag('data-focus', 'ui.focus138', 'off', true);
        applyFlag('data-motion', 'ui.motion138', 'on', true);
        applyFlag('data-prog', 'ui.prog138', 'on', true);
        applyBsrc('rcuv_local', true);
        de.classList.remove('coreonly'); lsSet('ui.core', '0'); syncPressed('[data-core-set]', 'off');
      }
    });

    // Sync initial button states
    applyTheme(de.getAttribute('data-theme') || 'dawn', false);
    applySys(de.getAttribute('data-hl-sys') || 'aurora', false);
    applyPal(de.getAttribute('data-hlpal') || 'classic', false);
    applyFs(lsGet('ui.fs138', '100'), false);
    applyLh(lsGet('ui.lh138', 'comfy'), false);
    applyLs(lsGet('ui.ls138', 'std'), false);
    applyFlag('data-focus', 'ui.focus138', lsGet('ui.focus138', 'off'), false);
    applyFlag('data-motion', 'ui.motion138', lsGet('ui.motion138', 'on'), false);
    applyFlag('data-prog', 'ui.prog138', lsGet('ui.prog138', 'on'), false);
    applyBsrc(getBsrc(), false);
    var initCore = lsGet('ui.core', '0') === '1';
    de.classList.toggle('coreonly', initCore);
    syncPressed('[data-core-set]', initCore ? 'on' : 'off');
  }

  buildSettingsCenter();
  setTimeout(buildSettingsCenter, 180);
  setTimeout(buildSettingsCenter, 550);

  /* ==========================================================================
     3. UNIVERSAL 5-SOURCE BIBLE POPUP ENGINE (SINGLE/MULTI-VERSE & CHAPTER)
     ========================================================================== */
  var BOOKS = [
    ['GEN',1,'创世记','Genesis'],['EXO',2,'出埃及记','Exodus'],['LEV',3,'利未记','Leviticus'],
    ['NUM',4,'民数记','Numbers'],['DEU',5,'申命记','Deuteronomy'],['JOS',6,'约书亚记','Joshua'],
    ['JDG',7,'士师记','Judges'],['RUT',8,'路得记','Ruth'],['1SA',9,'撒母耳记上','1+Samuel'],
    ['2SA',10,'撒母耳记下','2+Samuel'],['1KI',11,'列王纪上','1+Kings'],['2KI',12,'列王纪下','2+Kings'],
    ['1CH',13,'历代志上','1+Chronicles'],['2CH',14,'历代志下','2+Chronicles'],['EZR',15,'以斯拉记','Ezra'],
    ['NEH',16,'尼希米记','Nehemiah'],['EST',17,'以斯帖记','Esther'],['JOB',18,'约伯记','Job'],
    ['PSA',19,'诗篇','Psalms'],['PRO',20,'箴言','Proverbs'],['ECC',21,'传道书','Ecclesiastes'],
    ['SNG',22,'雅歌','Song+of+Solomon'],['ISA',23,'以赛亚书','Isaiah'],['JER',24,'耶利米书','Jeremiah'],
    ['LAM',25,'耶利米哀歌','Lamentations'],['EZK',26,'以西结书','Ezekiel'],['DAN',27,'但以理书','Daniel'],
    ['HOS',28,'何西阿书','Hosea'],['JOL',29,'约珥书','Joel'],['AMO',30,'阿摩司书','Amos'],
    ['OBA',31,'俄巴底亚书','Obadiah'],['JON',32,'约拿书','Jonah'],['MIC',33,'弥迦书','Micah'],
    ['NAM',34,'那鸿书','Nahum'],['HAB',35,'哈巴谷书','Habakkuk'],['ZEP',36,'西番雅书','Zephaniah'],
    ['HAG',37,'哈该书','Haggai'],['ZEC',38,'撒迦利亚书','Zechariah'],['MAL',39,'玛拉基书','Malachi'],
    ['MAT',40,'马太福音','Matthew'],['MRK',41,'马可福音','Mark'],['LUK',42,'路加福音','Luke'],
    ['JHN',43,'约翰福音','John'],['ACT',44,'使徒行传','Acts'],['ROM',45,'罗马书','Romans'],
    ['1CO',46,'哥林多前书','1+Corinthians'],['2CO',47,'哥林多后书','2+Corinthians'],['GAL',48,'加拉太书','Galatians'],
    ['EPH',49,'以弗所书','Ephesians'],['PHP',50,'腓立比书','Philippians'],['COL',51,'歌罗西书','Colossians'],
    ['1TH',52,'帖撒罗尼迦前书','1+Thessalonians'],['2TH',53,'帖撒罗尼迦后书','2+Thessalonians'],
    ['1TI',54,'提摩太前书','1+Timothy'],['2TI',55,'提摩太后书','2+Timothy'],['TIT',56,'提多书','Titus'],
    ['PHM',57,'腓利门书','Philemon'],['HEB',58,'希伯来书','Hebrews'],['JAS',59,'雅各书','James'],
    ['1PE',60,'彼得前书','1+Peter'],['2PE',61,'彼得后书','2+Peter'],['1JN',62,'约翰一书','1+John'],
    ['2JN',63,'约翰二书','2+John'],['3JN',64,'约翰三书','3+John'],['JUD',65,'犹大书','Jude'],['REV',66,'启示录','Revelation']
  ];
  var BNUM = {}, BNAME = {}, BENG = {};
  BOOKS.forEach(function (x) { BNUM[x[0]] = x[1]; BNAME[x[0]] = x[2]; BENG[x[0]] = x[3]; });
  var SINGLE_CH = { OBA: 1, PHM: 1, '2JN': 1, '3JN': 1, JUD: 1 };
  var ALIAS = {
    '创':'GEN','创世记':'GEN','出':'EXO','出埃及记':'EXO','利':'LEV','利未记':'LEV','民':'NUM','民数记':'NUM','申':'DEU','申命记':'DEU',
    '书':'JOS','约书亚记':'JOS','士':'JDG','士师记':'JDG','得':'RUT','路得记':'RUT',
    '撒上':'1SA','撒母耳记上':'1SA','撒下':'2SA','撒母耳记下':'2SA','王上':'1KI','列王纪上':'1KI','王下':'2KI','列王纪下':'2KI',
    '代上':'1CH','历代志上':'1CH','代下':'2CH','历代志下':'2CH','拉':'EZR','以斯拉记':'EZR','尼':'NEH','尼希米记':'NEH','斯':'EST','以斯帖记':'EST',
    '伯':'JOB','约伯记':'JOB','诗':'PSA','诗篇':'PSA','箴':'PRO','箴言':'PRO','传':'ECC','传道书':'ECC','歌':'SNG','雅歌':'SNG',
    '赛':'ISA','以赛亚书':'ISA','耶':'JER','耶利米书':'JER','哀':'LAM','耶利米哀歌':'LAM','结':'EZK','以西结书':'EZK','但':'DAN','但以理书':'DAN',
    '何':'HOS','何西阿书':'HOS','珥':'JOL','约珥书':'JOL','摩':'AMO','阿摩司书':'AMO','俄':'OBA','俄巴底亚书':'OBA','拿':'JON','约拿书':'JON',
    '弥':'MIC','弥迦书':'MIC','鸿':'NAM','那鸿书':'NAM','哈':'HAB','哈巴谷书':'HAB','番':'ZEP','西番雅书':'ZEP','该':'HAG','哈该书':'HAG',
    '亚':'ZEC','撒迦利亚书':'ZEC','玛':'MAL','玛拉基书':'MAL',
    '太':'MAT','马太':'MAT','马太福音':'MAT','可':'MRK','马可':'MRK','马可福音':'MRK','路':'LUK','路加':'LUK','路加福音':'LUK',
    '约':'JHN','约翰':'JHN','约翰福音':'JHN','徒':'ACT','使徒行传':'ACT',
    '罗':'ROM','罗马书':'ROM','林前':'1CO','哥林多前书':'1CO','林后':'2CO','哥林多后书':'2CO',
    '加':'GAL','加拉太书':'GAL','弗':'EPH','以弗所书':'EPH','腓':'PHP','腓立比书':'PHP','西':'COL','歌罗西书':'COL',
    '帖前':'1TH','帖撒罗尼迦前书':'1TH','帖后':'2TH','帖撒罗尼迦后书':'2TH',
    '提前':'1TI','提摩太前书':'1TI','提后':'2TI','提摩太后书':'2TI','多':'TIT','提多书':'TIT','门':'PHM','腓利门书':'PHM',
    '来':'HEB','希伯来书':'HEB','雅':'JAS','雅各书':'JAS','彼前':'1PE','彼得前书':'1PE','彼后':'2PE','彼得后书':'2PE',
    '约壹':'1JN','约一':'1JN','约翰一书':'1JN','约翰壹书':'1JN','约贰':'2JN','约二':'2JN','约翰二书':'2JN','约翰贰书':'2JN',
    '约叁':'3JN','约三':'3JN','约翰三书':'3JN','约翰叁书':'3JN','犹':'JUD','犹大书':'JUD','启':'REV','启示录':'REV'
  };
  var ALIAS_KEYS = Object.keys(ALIAS).sort(function (a, b) { return b.length - a.length; });
  var BK_RE_STR = ALIAS_KEYS.map(function (k) { return k.replace(/[.*+?^$()|[]\]/g, '\$&'); }).join('|');
  var RE_CV = new RegExp('^(' + BK_RE_STR + ')(\\d+):(\\d+)(?:-(?:(\\d+):)?(\\d+))?$');
  var RE_CH = new RegExp('^(' + BK_RE_STR + ')(\\d+)(?:-(\\d+))?$');

  function parseRefs(raw) {
    var s = String(raw || '').replace(/[（()）【】[]]/g, '').replace(/[：]/g, ':').replace(/[–—~～至]/g, '-').replace(/s+/g, '');
    var parts = s.split(/[;；、,，]+/).filter(Boolean);
    var out = [], lastBk = null, lastCh = 0, lastWhole = false;
    parts.forEach(function (p) {
      p = p.replace(/^\d+(?=[\u4e00-\u9fff])/, '');
      var m = p.match(RE_CV);
      if (m) {
        lastBk = ALIAS[m[1]]; lastCh = +m[2]; lastWhole = false;
        out.push({ b: lastBk, c1: lastCh, v1: +m[3], c2: m[4] ? +m[4] : lastCh, v2: m[5] ? +m[5] : +m[3] });
        return;
      }
      var m2 = p.match(RE_CH);
      if (m2) {
        lastBk = ALIAS[m2[1]]; lastCh = +m2[2];
        var endN = m2[3] ? +m2[3] : lastCh;
        if (SINGLE_CH[lastBk] && lastCh > 1) {
          out.push({ b: lastBk, c1: 1, v1: lastCh, c2: 1, v2: endN });
          lastCh = 1; lastWhole = false;
        } else {
          out.push({ b: lastBk, c1: lastCh, v1: 0, c2: endN, v2: 0 });
          lastWhole = true;
        }
        return;
      }
      if (lastBk) {
        var m3 = p.match(/^(d+):(d+)(?:-(?:(d+):)?(d+))?$/);
        if (m3) {
          lastCh = +m3[1]; lastWhole = false;
          out.push({ b: lastBk, c1: lastCh, v1: +m3[2], c2: m3[3] ? +m3[3] : lastCh, v2: m3[4] ? +m3[4] : +m3[2] });
          return;
        }
        var m4 = p.match(/^(d+)(?:-(d+))?$/);
        if (m4) {
          if (lastWhole) {
            lastCh = +m4[1];
            out.push({ b: lastBk, c1: lastCh, v1: 0, c2: m4[2] ? +m4[2] : lastCh, v2: 0 });
          } else if (lastCh) {
            out.push({ b: lastBk, c1: lastCh, v1: +m4[1], c2: lastCh, v2: m4[2] ? +m4[2] : +m4[1] });
          }
        }
      }
    });
    return out;
  }

  function expandSections(items) {
    var secs = [];
    items.forEach(function (it) {
      var c1 = it.c1, c2 = Math.min(it.c2, it.c1 + 8);
      for (var c = c1; c <= c2; c++) {
        var vs = (c === c1 && it.v1 > 0) ? it.v1 : 1;
        var ve = (it.v1 === 0) ? 999 : ((c === c2 && it.v2 > 0) ? it.v2 : 999);
        var lbl = BNAME[it.b] + ' 第' + c + '章' + (it.v1 > 0 ? (' :' + vs + (ve < 999 && ve > vs ? '-' + ve : (ve === 999 ? '起' : ''))) : '（全章）');
        secs.push({ b: it.b, c: c, v1: vs, v2: ve, label: lbl, tab: BNAME[it.b].slice(0, 2) + c + '章' });
      }
    });
    return secs;
  }

  var localCache = {}, netCache = {};
  function fetchJsonTimeout(url, ms) {
    var ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    var tm = ctrl ? setTimeout(function () { try { ctrl.abort(); } catch (e) {} }, ms || 5500) : null;
    return fetch(url, ctrl ? { signal: ctrl.signal } : undefined)
      .then(function (r) { if (tm) clearTimeout(tm); if (!r.ok) throw 0; return r.json(); })
      .catch(function () { if (tm) clearTimeout(tm); return null; });
  }
  function loadLocal(dir, bk) {
    var key = dir + ':' + bk;
    if (!localCache[key]) {
      localCache[key] = fetch('assets/data/' + dir + '/' + bk + '.json?v=t138')
        .then(function (r) { if (!r.ok) throw 0; return r.json(); })
        .then(function (j) { return (j && j.v) ? j.v : j; })
        .catch(function () { return null; });
    }
    return localCache[key];
  }
  function loadChapter(bk, ch, src) {
    var cs = String(ch);
    function fallbackRcuv(note) {
      return loadLocal('rcuv', bk).then(function (v) {
        return { map: v && v[cs] ? v[cs] : null, en: null, label: note || '和合本修订版 2010' };
      });
    }
    if (src === 'rcuv_local') return fallbackRcuv('和合本修订版 2010');
    if (src === 'cuv_local') {
      return loadLocal('cuv', bk).then(function (v) {
        if (v && v[cs]) return { map: v[cs], en: null, label: '和合本 CUV（离线）' };
        return fallbackRcuv('和合本修订版 2010（回退）');
      });
    }
    if (src === 'bolls_cuv') {
      var k = 'bolls:' + bk + ':' + cs;
      if (!netCache[k]) {
        netCache[k] = fetchJsonTimeout('https://bolls.life/get-text/CUV/' + BNUM[bk] + '/' + cs + '/', 5500).then(function (arr) {
          if (!Array.isArray(arr) || !arr.length) return null;
          var m = {};
          arr.forEach(function (x) { if (x && x.verse != null) m[String(x.verse)] = String(x.text || '').replace(/<[^>]+>/g, '').trim(); });
          return m;
        });
      }
      return netCache[k].then(function (m) {
        if (m && Object.keys(m).length) return { map: m, en: null, label: 'Bolls 和合本（在线）' };
        return fallbackRcuv('和合本 2010（离线回退）');
      });
    }
    if (src === 'getbible_cus') {
      var k2 = 'gb:' + bk + ':' + cs;
      if (!netCache[k2]) {
        netCache[k2] = fetchJsonTimeout('https://api.getbible.net/v2/cus/' + BNUM[bk] + '/' + cs + '.json', 5500).then(function (j) {
          if (!j || !Array.isArray(j.verses)) return null;
          var m = {};
          j.verses.forEach(function (x) { if (x && x.verse != null) m[String(x.verse)] = String(x.text || '').trim(); });
          return m;
        });
      }
      return netCache[k2].then(function (m) {
        if (m && Object.keys(m).length) return { map: m, en: null, label: 'GetBible 简体（在线）' };
        return fallbackRcuv('和合本 2010（离线回退）');
      });
    }
    if (src === 'bilingual') {
      var k3 = 'web:' + bk + ':' + cs;
      if (!netCache[k3]) {
        netCache[k3] = fetchJsonTimeout('https://bible-api.com/' + BENG[bk] + '+' + cs + '?translation=web', 5500).then(function (j) {
          if (!j || !Array.isArray(j.verses)) return null;
          var m = {};
          j.verses.forEach(function (x) { if (x && x.verse != null) m[String(x.verse)] = String(x.text || '').replace(/s+/g, ' ').trim(); });
          return m;
        });
      }
      return Promise.all([loadLocal('rcuv', bk), netCache[k3]]).then(function (pair) {
        var zh = pair[0] && pair[0][cs] ? pair[0][cs] : null;
        return { map: zh, en: pair[1], label: pair[1] ? '中英对照 RCUV+WEB' : '和合本修订版 2010' };
      });
    }
    return fallbackRcuv('和合本修订版 2010');
  }

  function esc(s) { return String(s || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  var vpop = null, curRefEl = null;
  function closeVpop() {
    if (vpop) vpop.classList.remove('open');
    curRefEl = null;
  }
  function ensureVpop() {
    if (vpop) return vpop;
    var old1 = d.getElementById('t134-vpop'); if (old1) old1.style.display = 'none';
    var old2 = d.getElementById('t128-vpop'); if (old2) old2.style.display = 'none';
    vpop = d.createElement('div');
    vpop.id = 't138-vpop';
    vpop.setAttribute('role', 'dialog');
    vpop.setAttribute('aria-label', '圣经经文弹窗');
    vpop.innerHTML =
      '<div class="t138-vp-hd">' +
        '<div class="t138-vp-title" id="t138-vp-t"></div>' +
        '<div class="t138-vp-meta"><span class="t138-vp-badge" id="t138-vp-b"></span><button type="button" class="t138-vp-x" aria-label="关闭经文弹窗">✕</button></div>' +
      '</div>' +
      '<div class="t138-vp-tabs" id="t138-vp-tabs"></div>' +
      '<div class="t138-vp-bd" id="t138-vp-bd"></div>';
    d.body.appendChild(vpop);
    vpop.querySelector('.t138-vp-x').addEventListener('click', closeVpop);
    return vpop;
  }

  function positionVpop(el) {
    var r = el.getBoundingClientRect();
    var vw = window.innerWidth, vh = window.innerHeight;
    var pw = Math.min(460, vw - 20);
    var left = Math.max(10, Math.min(r.left, vw - pw - 10));
    var below = vh - r.bottom - 14;
    var top = below >= 240 ? (r.bottom + 8) : Math.max(58, r.top - Math.min(420, vh * 0.65) - 8);
    vpop.style.left = left + 'px';
    vpop.style.top = top + 'px';
  }

  function openVpop(el) {
    if (curRefEl === el && vpop && vpop.classList.contains('open')) {
      closeVpop();
      return;
    }
    var raw = el.getAttribute('data-ref') || el.textContent || '';
    var items = parseRefs(raw);
    if (!items.length) return;
    var secs = expandSections(items);
    ensureVpop();
    curRefEl = el;
    d.getElementById('t138-vp-t').textContent = raw.trim();
    var src = getBsrc();
    var srcMeta = BIBLE_SOURCES.filter(function (x) { return x.id === src; })[0];
    d.getElementById('t138-vp-b').textContent = srcMeta ? srcMeta.short : '和合本修订版 2010';
    d.getElementById('t138-vp-tabs').innerHTML = '';
    d.getElementById('t138-vp-bd').innerHTML = '<p class="t138-vp-v" style="opacity:.7">正在加载经文…</p>';
    vpop.classList.add('open');
    positionVpop(el);

    Promise.all(secs.map(function (s) { return loadChapter(s.b, s.c, src); })).then(function (results) {
      if (curRefEl !== el) return;
      if (results[0] && results[0].label) d.getElementById('t138-vp-b').textContent = results[0].label;
      var bd = d.getElementById('t138-vp-bd');
      var tabs = d.getElementById('t138-vp-tabs');
      function renderIdx(i) {
        var s = secs[i], res = results[i];
        var h = '<div class="t138-vp-sub">' + esc(s.label) + '</div>';
        if (!res || !res.map) return h + '<p class="t138-vp-v">暂无该章经文，请在右上角设置中心切换圣经数据源。</p>';
        var keys = Object.keys(res.map).map(Number).filter(function (n) { return !isNaN(n) && n >= s.v1 && n <= s.v2; }).sort(function (a, b) { return a - b; });
        if (!keys.length) keys = Object.keys(res.map).map(Number).filter(function (n) { return !isNaN(n); }).sort(function (a, b) { return a - b; });
        keys.forEach(function (vn) {
          h += '<p class="t138-vp-v"><span class="t138-vp-vn">' + vn + '</span>' + esc(res.map[String(vn)] || '');
          if (res.en && res.en[String(vn)]) h += '<span class="t138-vp-en">' + esc(res.en[String(vn)]) + '</span>';
          h += '</p>';
        });
        return h;
      }
      if (secs.length > 1) {
        var active = 0;
        tabs.innerHTML = secs.map(function (s, i) {
          return '<button type="button" class="t138-vp-tab' + (i === 0 ? ' act' : '') + '" data-ti="' + i + '">' + esc(s.tab) + '</button>';
        }).join('');
        bd.innerHTML = renderIdx(0);
        bd.scrollTop = 0;
        tabs.onclick = function (ev) {
          var tb = ev.target && ev.target.closest && ev.target.closest('.t138-vp-tab');
          if (!tb) return;
          active = +tb.getAttribute('data-ti') || 0;
          [].forEach.call(tabs.querySelectorAll('.t138-vp-tab'), function (x, i) { x.classList.toggle('act', i === active); });
          bd.innerHTML = renderIdx(active);
          bd.scrollTop = 0;
        };
      } else {
        tabs.innerHTML = '';
        bd.innerHTML = renderIdx(0);
        bd.scrollTop = 0;
      }
    });
  }

  // Capture-phase click handler so t138 cleanly owns BOTH .bref and .vref clicks
  window.addEventListener('click', function (e) {
    var ref = e.target && e.target.closest ? e.target.closest('.bref, .vref') : null;
    if (ref) {
      e.preventDefault();
      e.stopImmediatePropagation();
      openVpop(ref);
      return;
    }
    if (vpop && vpop.classList.contains('open') && !(e.target && vpop.contains(e.target))) {
      closeVpop();
    }
  }, true);

  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closeVpop();
  });

  /* ==========================================================================
     4. 60FPS PASSIVE rAF READING PROGRESS BAR
     ========================================================================== */
  var prog = d.getElementById('prog');
  if (prog) {
    var ticking = false;
    window.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var sh = de.scrollHeight - window.innerHeight;
        var pct = sh > 0 ? Math.min(100, Math.max(0, (window.scrollY / sh) * 100)) : 0;
        prog.style.width = pct.toFixed(1) + '%';
        ticking = false;
      });
    }, { passive: true });
  }
})();
