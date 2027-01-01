/* t134: sleek SVG icon-only 2-dot menu, 4-mode memory annotation controls,
   universal single/multi-chapter & multi-source Bible popup (RCUV 2010 / CUV / RCUV+ESV) */
(function () {
  'use strict';
  var d = document, de = d.documentElement, b = d.body;
  if (!b) return;

  /* === 1. Upgrade #nvpop Expanded Buttons to Crisp Minimalist SVG Icons === */
  var ICONS = {
    toc:  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><line x1="4" y1="7" x2="20" y2="7"/><line x1="4" y1="12" x2="15" y2="12"/><line x1="4" y1="17" x2="18" y2="17"/></svg>',
    home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="M3 10.5 12 3l9 7.5"/><path d="M5.5 9.5V20h13V9.5"/></svg>',
    top:  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="5" x2="19" y2="5"/><polyline points="7 13 12 8 17 13"/><line x1="12" y1="8" x2="12" y2="20"/></svg>',
    bot:  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><line x1="5" y1="19" x2="19" y2="19"/><polyline points="7 11 12 16 17 11"/><line x1="12" y1="4" x2="12" y2="16"/></svg>',
    back: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="14 6 8 12 14 18"/><line x1="8" y1="12" x2="20" y2="12"/></svg>',
    fwd:  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><polyline points="10 6 16 12 10 18"/><line x1="4" y1="12" x2="16" y2="12"/></svg>'
  };

  function upgradeNvPop() {
    var nvl = d.getElementById('nvl');
    if (!nvl || nvl.getAttribute('data-t134') === '1') return;
    nvl.setAttribute('data-t134', '1');
    [].forEach.call(nvl.children, function (el) {
      if (el.classList.contains('nv-dock')) return;
      var nv = el.getAttribute('data-nv');
      if (!nv && el.tagName === 'A' && (el.getAttribute('href') || '').indexOf('index.html') >= 0) nv = 'home';
      if (nv && ICONS[nv]) el.innerHTML = ICONS[nv];
    });
  }
  upgradeNvPop();

  /* === 2. 4-Mode Memory Annotation System + 3-Source Bible Switcher in #t131-thpop === */
  var HL_KEY = 'ui.hlmode';
  var BIBLE_KEY = 'ui.bible.src';

  function getHlMode() {
    try {
      var m = localStorage.getItem(HL_KEY);
      if (m === 'off' || m === 'core' || m === 'full' || m === 'focus') return m;
      if (localStorage.getItem('mk.off') === '1') return 'off';
    } catch (e) {}
    return 'full';
  }
  function applyHlMode(mode, save) {
    if (mode !== 'off' && mode !== 'core' && mode !== 'full' && mode !== 'focus') mode = 'full';
    de.setAttribute('data-hlmode', mode);
    de.classList.toggle('mkoff', mode === 'off');
    if (save) {
      try {
        localStorage.setItem(HL_KEY, mode);
        localStorage.setItem('mk.off', mode === 'off' ? '1' : '0');
      } catch (e) {}
    }
    [].forEach.call(d.querySelectorAll('[data-hlmode-set]'), function (bt) {
      bt.setAttribute('aria-pressed', bt.getAttribute('data-hlmode-set') === mode ? 'true' : 'false');
    });
  }

  function getBibleSrc() {
    try {
      var s = localStorage.getItem(BIBLE_KEY);
      if (s === 'rcuv' || s === 'cunps' || s === 'rcuv_esv') return s;
    } catch (e) {}
    return 'rcuv';
  }
  function applyBibleSrc(src, save) {
    if (src !== 'rcuv' && src !== 'cunps' && src !== 'rcuv_esv') src = 'rcuv';
    de.setAttribute('data-biblesrc', src);
    if (save) { try { localStorage.setItem(BIBLE_KEY, src); } catch (e) {} }
    [].forEach.call(d.querySelectorAll('[data-bsrc-set]'), function (bt) {
      var act = bt.getAttribute('data-bsrc-set') === src;
      bt.setAttribute('aria-pressed', act ? 'true' : 'false');
      bt.classList.toggle('act', act);
    });
  }

  applyHlMode(getHlMode(), false);
  applyBibleSrc(getBibleSrc(), false);

  function enhancePanel() {
    var pop = d.getElementById('t131-thpop');
    if (!pop || pop.getAttribute('data-t134') === '1') return;
    var grid = pop.querySelector('.t133-ctrl-grid');
    if (!grid) return;
    pop.setAttribute('data-t134', '1');

    var block = d.createElement('div');
    block.className = 't134-ctrl-stack';
    block.innerHTML =
      '<div class="t134-ctrl-stack">' +
        '<span class="t133-ctrl-lbl">🧠 记忆标记体系</span>' +
        '<div class="t134-ctrl-seg" role="group" aria-label="记忆标记模式">' +
          '<button type="button" data-hlmode-set="off" aria-pressed="false">关闭</button>' +
          '<button type="button" data-hlmode-set="core" aria-pressed="false">精要</button>' +
          '<button type="button" data-hlmode-set="full" aria-pressed="true">完整</button>' +
          '<button type="button" data-hlmode-set="focus" aria-pressed="false">聚焦</button>' +
        '</div>' +
        '<div class="t134-hl-legend">' +
          '<span class="hl-thesis">核心主旨</span>' +
          '<span class="hl-flow">逻辑骨架</span>' +
          '<span class="hl-term">核心教义</span>' +
        '</div>' +
      '</div>' +
      '<div class="t134-ctrl-stack" style="margin-top:6px;">' +
        '<span class="t133-ctrl-lbl">📖 圣经弹窗来源</span>' +
        '<div class="t134-ctrl-seg t134-seg-3" role="group" aria-label="圣经经文来源">' +
          '<button type="button" data-bsrc-set="rcuv" aria-pressed="true">和合本2010</button>' +
          '<button type="button" data-bsrc-set="cunps" aria-pressed="false">和合本CUV</button>' +
          '<button type="button" data-bsrc-set="rcuv_esv" aria-pressed="false">中英ESV</button>' +
        '</div>' +
      '</div>';
    grid.insertBefore(block, grid.firstChild);

    pop.addEventListener('click', function (e) {
      var t = e.target;
      if (!t || !t.closest) return;
      var hm = t.closest('[data-hlmode-set]');
      if (hm) { applyHlMode(hm.getAttribute('data-hlmode-set'), true); return; }
      var bs = t.closest('[data-bsrc-set]');
      if (bs) {
        applyBibleSrc(bs.getAttribute('data-bsrc-set'), true);
        if (curEl && vpop && vpop.classList.contains('open')) openFor(curEl, true);
      }
    });

    applyHlMode(getHlMode(), false);
    applyBibleSrc(getBibleSrc(), false);
  }
  enhancePanel();
  setTimeout(enhancePanel, 180);
  setTimeout(enhancePanel, 500);

  /* === 3. Universal Single/Multi-Chapter & Multi-Source Bible Popup === */
  var BOOKS = [
    'GEN','EXO','LEV','NUM','DEU','JOS','JDG','RUT','1SA','2SA','1KI','2KI','1CH','2CH','EZR','NEH','EST','JOB','PSA','PRO','ECC','SNG',
    'ISA','JER','LAM','EZK','DAN','HOS','JOL','AMO','OBA','JON','MIC','NAM','HAB','ZEP','HAG','ZEC','MAL',
    'MAT','MRK','LUK','JHN','ACT','ROM','1CO','2CO','GAL','EPH','PHP','COL','1TH','2TH','1TI','2TI','TIT','PHM','HEB','JAS','1PE','2PE','1JN','2JN','3JN','JUD','REV'
  ];
  var BNUM = {};
  BOOKS.forEach(function (k, i) { BNUM[k] = i + 1; });
  var SINGLE_CH = { OBA: 1, PHM: 1, '2JN': 1, '3JN': 1, JUD: 1 };
  var BN = {
    GEN:'创世记',EXO:'出埃及记',LEV:'利未记',NUM:'民数记',DEU:'申命记',JOS:'约书亚记',JDG:'士师记',RUT:'路得记',
    '1SA':'撒母耳记上','2SA':'撒母耳记下','1KI':'列王纪上','2KI':'列王纪下','1CH':'历代志上','2CH':'历代志下',
    EZR:'以斯拉记',NEH:'尼希米记',EST:'以斯帖记',JOB:'约伯记',PSA:'诗篇',PRO:'箴言',ECC:'传道书',SNG:'雅歌',
    ISA:'以赛亚书',JER:'耶利米书',LAM:'耶利米哀歌',EZK:'以西结书',DAN:'但以理书',HOS:'何西阿书',JOL:'约珥书',
    AMO:'阿摩司书',OBA:'俄巴底亚书',JON:'约拿书',MIC:'弥迦书',NAM:'那鸿书',HAB:'哈巴谷书',ZEP:'西番雅书',
    HAG:'哈该书',ZEC:'撒迦利亚书',MAL:'玛拉基书',
    MAT:'马太福音',MRK:'马可福音',LUK:'路加福音',JHN:'约翰福音',ACT:'使徒行传',ROM:'罗马书',
    '1CO':'哥林多前书','2CO':'哥林多后书',GAL:'加拉太书',EPH:'以弗所书',PHP:'腓立比书',COL:'歌罗西书',
    '1TH':'帖撒罗尼迦前书','2TH':'帖撒罗尼迦后书','1TI':'提摩太前书','2TI':'提摩太后书',TIT:'提多书',
    PHM:'腓利门书',HEB:'希伯来书',JAS:'雅各书','1PE':'彼得前书','2PE':'彼得后书',
    '1JN':'约翰一书','2JN':'约翰二书','3JN':'约翰三书',JUD:'犹大书',REV:'启示录'
  };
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

  var rcuvCache = {};
  var bollsCache = {};
  var vpop = null, curEl = null, activeTabIdx = 0;

  function esc(s) {
    return String(s || '').replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function stripHtml(s) {
    return String(s || '').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
  }

  function loadRcuvBook(bk) {
    if (!rcuvCache[bk]) {
      rcuvCache[bk] = fetch('assets/data/rcuv/' + bk + '.json?v=t134')
        .then(function (r) { if (!r.ok) throw 0; return r.json(); })
        .then(function (j) { return (j && j.v) ? j.v : j; })
        .catch(function () { return null; });
    }
    return rcuvCache[bk];
  }

  function loadBollsChapter(trans, bk, ch) {
    var key = trans + ':' + bk + ':' + ch;
    if (!bollsCache[key]) {
      var bn = BNUM[bk];
      if (!bn) return Promise.resolve(null);
      var url = 'https://bolls.life/get-chapter/' + trans + '/' + bn + '/' + ch + '/';
      var ctrl = typeof AbortController !== 'undefined' ? new AbortController() : null;
      var timer = ctrl ? setTimeout(function () { try { ctrl.abort(); } catch (e) {} }, 6500) : null;
      bollsCache[key] = fetch(url, ctrl ? { signal: ctrl.signal } : undefined)
        .then(function (r) {
          if (timer) clearTimeout(timer);
          if (!r.ok) throw 0;
          return r.json();
        })
        .then(function (arr) {
          if (!Array.isArray(arr) || !arr.length) return null;
          var map = {};
          arr.forEach(function (it) {
            if (it && it.verse != null) map[String(it.verse)] = stripHtml(it.text);
          });
          return map;
        })
        .catch(function () {
          if (timer) clearTimeout(timer);
          return null;
        });
    }
    return bollsCache[key];
  }

  function getChapterVerses(bk, ch, src) {
    var chStr = String(ch);
    if (src === 'cunps') {
      return loadBollsChapter('CUNPS', bk, ch).then(function (m) {
        if (m && Object.keys(m).length) return { map: m, esv: null, label: '和合本 CUV（在线）' };
        return loadRcuvBook(bk).then(function (rb) {
          var rm = rb && rb[chStr];
          return { map: rm || null, esv: null, label: '和合本修订版 2010（本地兜底）' };
        });
      });
    }
    if (src === 'rcuv_esv') {
      return Promise.all([
        loadRcuvBook(bk).then(function (rb) { return rb && rb[chStr] ? rb[chStr] : null; }),
        loadBollsChapter('ESV', bk, ch)
      ]).then(function (pair) {
        if (pair[0]) {
          return { map: pair[0], esv: pair[1], label: pair[1] ? 'RCUV 2010 + ESV' : '和合本修订版 2010（本地）' };
        }
        return loadBollsChapter('CUNPS', bk, ch).then(function (cm) {
          return { map: cm, esv: pair[1], label: pair[1] ? 'CUV + ESV（在线）' : '和合本 CUV（在线兜底）' };
        });
      });
    }
    return loadRcuvBook(bk).then(function (rb) {
      if (rb && rb[chStr] && Object.keys(rb[chStr]).length) {
        return { map: rb[chStr], esv: null, label: '和合本修订版 2010' };
      }
      return loadBollsChapter('CUNPS', bk, ch).then(function (cm) {
        return { map: cm, esv: null, label: '和合本 CUV（在线补全）' };
      });
    });
  }

  function parseList(raw) {
    var s = String(raw || '')
      .replace(/^[（(【\[「『]+|[）)】\]」』]+$/g, '')
      .replace(/^\d+(?=[\u4e00-\u9fff])/, '')
      .trim();
    var parts = s.split(/[;；、,，]/);
    var out = [], lastBook = null, lastChap = null, lastWasWholeChap = false;
    parts.forEach(function (p) {
      p = p.replace(/\s+/g, '').replace(/：/g, ':').replace(/[－—–~～]/g, '-').replace(/章|节/g, '');
      if (!p) return;
      var m0 = p.match(/^([1-3]?[A-Z]{2,3})\.(\d+)(?:\.(\d+))?(?:-(?:(\d+)\.)?(\d+))?$/);
      if (m0 && BN[m0[1]]) {
        lastBook = m0[1]; lastChap = +m0[2];
        var v1 = m0[3] ? +m0[3] : 0;
        var c2 = lastChap, v2 = v1;
        if (m0[5]) {
          if (v1 === 0 && !m0[4]) { c2 = +m0[5]; v2 = 0; }
          else { c2 = m0[4] ? +m0[4] : lastChap; v2 = +m0[5]; }
        }
        if (SINGLE_CH[lastBook] && v1 === 0 && lastChap > 1) {
          out.push({ b: lastBook, c1: 1, v1: lastChap, c2: 1, v2: c2 > lastChap ? c2 : lastChap });
          lastChap = 1; lastWasWholeChap = false;
        } else {
          out.push({ b: lastBook, c1: lastChap, v1: v1, c2: c2, v2: v2 });
          lastWasWholeChap = (v1 === 0);
        }
        return;
      }
      var m1 = p.match(/^([\u4e00-\u9fff]{1,8})(\d+):(\d+)(?:-(?:(\d+):)?(\d+))?$/);
      if (m1 && ALIAS[m1[1]]) {
        lastBook = ALIAS[m1[1]]; lastChap = +m1[2];
        var vv1 = +m1[3], cc2 = m1[4] ? +m1[4] : lastChap, vv2 = m1[5] ? +m1[5] : vv1;
        out.push({ b: lastBook, c1: lastChap, v1: vv1, c2: cc2, v2: vv2 });
        lastWasWholeChap = false;
        return;
      }
      var m2 = p.match(/^([\u4e00-\u9fff]{1,8})(\d+)(?:-(\d+))?$/);
      if (m2 && ALIAS[m2[1]]) {
        lastBook = ALIAS[m2[1]]; lastChap = +m2[2];
        var endN = m2[3] ? +m2[3] : lastChap;
        if (SINGLE_CH[lastBook] && lastChap > 1) {
          out.push({ b: lastBook, c1: 1, v1: lastChap, c2: 1, v2: endN });
          lastChap = 1; lastWasWholeChap = false;
        } else {
          out.push({ b: lastBook, c1: lastChap, v1: 0, c2: endN, v2: 0 });
          lastWasWholeChap = true;
        }
        return;
      }
      if (lastBook) {
        var m3 = p.match(/^(\d+):(\d+)(?:-(?:(\d+):)?(\d+))?$/);
        if (m3) {
          lastChap = +m3[1];
          out.push({ b: lastBook, c1: lastChap, v1: +m3[2], c2: m3[3] ? +m3[3] : lastChap, v2: m3[4] ? +m3[4] : +m3[2] });
          lastWasWholeChap = false;
          return;
        }
        var m4 = p.match(/^(\d+)(?:-(\d+))?$/);
        if (m4) {
          if (lastWasWholeChap) {
            lastChap = +m4[1];
            out.push({ b: lastBook, c1: lastChap, v1: 0, c2: m4[2] ? +m4[2] : lastChap, v2: 0 });
          } else if (lastChap) {
            out.push({ b: lastBook, c1: lastChap, v1: +m4[1], c2: lastChap, v2: m4[2] ? +m4[2] : +m4[1] });
          }
        }
      }
    });
    return out;
  }

  function expandToSections(items) {
    var secs = [];
    items.forEach(function (it) {
      var cStart = it.c1, cEnd = Math.min(it.c2, it.c1 + 9);
      for (var c = cStart; c <= cEnd; c++) {
        var vs = (c === cStart && it.v1 > 0) ? it.v1 : 1;
        var ve = (it.v1 === 0) ? 999 : ((c === cEnd && it.v2 > 0) ? it.v2 : 999);
        var label = BN[it.b] + ' ' + c + '章' + (it.v1 > 0 ? (':' + vs + (ve < 999 && ve > vs ? '-' + ve : (ve === 999 ? '起' : ''))) : '（全章）');
        secs.push({ b: it.b, c: c, v1: vs, v2: ve, whole: it.v1 === 0, label: label, tabLabel: BN[it.b].slice(0, 2) + c + '章' });
      }
    });
    return secs;
  }

  function ensurePop() {
    if (vpop) return vpop;
    var old = d.getElementById('t128-vpop');
    if (old) old.style.display = 'none';
    vpop = d.createElement('div');
    vpop.id = 't134-vpop';
    vpop.setAttribute('role', 'dialog');
    vpop.setAttribute('aria-label', '圣经经文');
    vpop.innerHTML =
      '<div class="t134-vp-hd">' +
        '<div class="t134-vp-title" id="t134-vp-t"></div>' +
        '<div class="t134-vp-meta">' +
          '<span class="t134-vp-badge" id="t134-vp-b">和合本修订版 2010</span>' +
          '<button type="button" class="t134-vp-x" aria-label="关闭经文弹窗">✕</button>' +
        '</div>' +
      '</div>' +
      '<div class="t134-vp-tabs" id="t134-vp-tabs"></div>' +
      '<div class="t134-vp-bd" id="t134-vp-bd"></div>' +
      '<div class="t134-vp-ft">' +
        '<span>再次点击引用即可关闭</span>' +
        '<span class="t134-vp-sw">' +
          '<button type="button" data-bsrc-set="rcuv">2010</button>' +
          '<button type="button" data-bsrc-set="cunps">CUV</button>' +
          '<button type="button" data-bsrc-set="rcuv_esv">中英</button>' +
        '</span>' +
      '</div>';
    b.appendChild(vpop);
    vpop.querySelector('.t134-vp-x').addEventListener('click', closePop);
    vpop.addEventListener('click', function (e) {
      var sw = e.target && e.target.closest && e.target.closest('[data-bsrc-set]');
      if (sw) {
        applyBibleSrc(sw.getAttribute('data-bsrc-set'), true);
        if (curEl) openFor(curEl, true);
      }
    });
    return vpop;
  }

  function closePop() {
    if (vpop) vpop.classList.remove('open');
    if (curEl) { curEl.classList.remove('vref-active'); curEl = null; }
  }

  function placePop(el) {
    var r = el.getBoundingClientRect();
    var pw = Math.min(460, window.innerWidth - 20);
    var left = Math.max(10, Math.min(r.left, window.innerWidth - pw - 10));
    vpop.style.left = left + 'px';
    var spaceBelow = window.innerHeight - r.bottom - 14;
    if (spaceBelow >= 220 || spaceBelow >= r.top) {
      vpop.style.top = Math.min(window.innerHeight - 160, r.bottom + 8) + 'px';
      vpop.style.bottom = 'auto';
    } else {
      vpop.style.bottom = Math.max(12, window.innerHeight - r.top + 8) + 'px';
      vpop.style.top = 'auto';
    }
  }

  function renderSections(secs, results, tabMode) {
    var tabsEl = d.getElementById('t134-vp-tabs');
    var bdEl = d.getElementById('t134-vp-bd');
    var badgeEl = d.getElementById('t134-vp-b');
    badgeEl.textContent = (results[0] && results[0].label) || '和合本修订版 2010';

    function renderOne(idx) {
      var s = secs[idx], res = results[idx];
      var html = '<div class="t134-vp-sec"><div class="t134-vp-sub">' + esc(s.label) + '</div>';
      if (!res || !res.map) {
        html += '<p class="t134-vp-v">暂无该章经文数据，请切换右上角圣经来源重试。</p></div>';
        return html;
      }
      var keys = Object.keys(res.map).map(Number).filter(function (n) { return !isNaN(n) && n >= s.v1 && n <= s.v2; }).sort(function (a, b) { return a - b; });
      if (!keys.length) keys = Object.keys(res.map).map(Number).filter(function (n) { return !isNaN(n); }).sort(function (a, b) { return a - b; });
      keys.forEach(function (vn) {
        var txt = res.map[String(vn)] || '';
        html += '<p class="t134-vp-v"><span class="t134-vp-vn">' + vn + '</span>' + esc(txt);
        if (res.esv && res.esv[String(vn)]) html += '<span class="t134-vp-esv">' + esc(res.esv[String(vn)]) + '</span>';
        html += '</p>';
      });
      html += '</div>';
      return html;
    }

    if (tabMode) {
      tabsEl.innerHTML = secs.map(function (s, i) {
        return '<button type="button" class="t134-vp-tab' + (i === activeTabIdx ? ' act' : '') + '" data-ti="' + i + '">' + esc(s.tabLabel) + '</button>';
      }).join('');
      bdEl.innerHTML = renderOne(activeTabIdx);
      bdEl.scrollTop = 0;
      tabsEl.onclick = function (e) {
        var tb = e.target && e.target.closest && e.target.closest('.t134-vp-tab');
        if (!tb) return;
        activeTabIdx = +tb.getAttribute('data-ti') || 0;
        [].forEach.call(tabsEl.querySelectorAll('.t134-vp-tab'), function (x, i) { x.classList.toggle('act', i === activeTabIdx); });
        bdEl.innerHTML = renderOne(activeTabIdx);
        bdEl.scrollTop = 0;
      };
    } else {
      tabsEl.innerHTML = '';
      bdEl.innerHTML = secs.map(function (_, i) { return renderOne(i); }).join('');
      bdEl.scrollTop = 0;
    }
  }

  function openFor(el, keepTab) {
    ensurePop();
    var raw = el.getAttribute('data-ref') || el.textContent || '';
    var items = parseList(raw);
    if (!items.length) items = parseList(el.textContent || '');
    if (!items.length) return;
    var secs = expandToSections(items);
    if (!keepTab) activeTabIdx = 0;
    if (activeTabIdx >= secs.length) activeTabIdx = 0;

    if (curEl && curEl !== el) curEl.classList.remove('vref-active');
    curEl = el;
    el.classList.add('vref-active');

    var src = getBibleSrc();
    applyBibleSrc(src, false);
    d.getElementById('t134-vp-t').textContent = (el.textContent || raw).trim();
    d.getElementById('t134-vp-tabs').innerHTML = '';
    d.getElementById('t134-vp-bd').innerHTML = '<p class="t134-vp-v" style="opacity:.7">正在加载经文…</p>';
    vpop.classList.add('open');
    placePop(el);

    var tabMode = secs.length > 1 && secs.some(function (s) { return s.whole; });
    Promise.all(secs.map(function (s) { return getChapterVerses(s.b, s.c, src); })).then(function (results) {
      if (curEl !== el) return;
      renderSections(secs, results, tabMode);
      placePop(el);
    });
  }

  d.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target.closest('.vref') : null;
    if (t) {
      e.preventDefault();
      e.stopImmediatePropagation();
      if (curEl === t && vpop && vpop.classList.contains('open')) closePop();
      else openFor(t, false);
      return;
    }
    if (vpop && vpop.classList.contains('open') && !vpop.contains(e.target)) closePop();
  }, true);

  d.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') closePop();
  });
})();
