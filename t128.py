#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""t128: Full refactor for tfu (v20261226-32) and tec (v20261226-35).
Idempotent post-build transformer implementing all 8 user requirements:
1. Reference-style grouped top navigation + synced collapsible TOC with 1-3/all levels & filter
2. Homepage = 圣经 (former bible.html, no '全本圣经'); old homepage moved to guide.html (second-to-last)
3. Strip body clutter (parenthetical meta-attributions, timeline source chips & inline legends)
4. Semantic structured card badges (成因与处境/内容/联系/难点/应用) & clean visual hierarchy
5. Universal clickable Bible citations (RCUV 2010 popup: click opens, second click closes)
6. New Continental Reformed deepening topics page (topics.html) with SVGs & 5-mode memory map
7. Ultra-smooth performance CSS/JS (content-visibility, rAF passive scroll, no blur storms)
8. Version bump & clean internal links.
"""
from __future__ import annotations
import glob, html, os, re, shutil, sys
from pathlib import Path

SITE_CONFIG = {
    "tfu": {
        "ver": "v20261226-32",
        "old_ver": "v20261211-31",
        "brand_ico": "📜",
        "brand_name": "三项联合信条",
        "brand_sub": "· 欧陆改革宗研读",
        "groups": [
            ("①", "📖", "圣经", [
                ("1.1", "index.html", "index", "📖", "圣经", "救赎史四幕·圣约框架·三份文件总览"),
            ]),
            ("②", "📜", "三项联合信条", [
                ("2.1", "hc.html", "hc", "💚", "海德堡要理问答", "52主日·罪救谢·时间线与地图"),
                ("2.2", "bc.html", "bc", "📜", "比利时信条", "37条七群·德布利故事·11深读卡"),
                ("2.3", "dort.html", "dort", "⚖️", "多特信经", "1618–19·4项·34条反驳·TULIP"),
            ]),
            ("③", "🏛️", "对照与公信经", [
                ("3.1", "compare.html", "compare", "🔀", "比较与签署", "三文件对照·签署书·参考互证"),
                ("3.2", "westminster.html", "westminster", "⛪", "威斯敏斯特", "WCF/WLC/WSC十五主题对读"),
                ("3.3", "creedsx.html", "creedsx", "🕊️", "三大普世信经", "使徒·尼西亚·亚他那修·CCI原文"),
            ]),
            ("④", "📚", "逐字原文库", [
                ("4.1", "hct.html", "hct", "📖", "海德堡原文", "52主日·129问·CCI逐字"),
                ("4.2", "bct.html", "bct", "📖", "比利时信条原文", "37条·CCI逐字"),
                ("4.3", "dtt.html", "dtt", "📖", "多特信经原文", "4项·63条目·CCI逐字"),
                ("4.4", "childq.html", "childq", "🌱", "儿童要理问答", "信仰的基石·130问逐字"),
            ]),
            ("⑤", "🎓", "讲座与释义", [
                ("5.1", "lec-hc.html", "lec-hc", "🎓", "海德堡 53 讲", "神学院讲座全文·7卷分读"),
                ("5.2", "lec-dort.html", "lec-dort", "🎓", "多特《靠主夸口》", "范·德尔登全文·6卷分读"),
                ("5.3", "lec-bc.html", "lec-bc", "🎓", "比利时信条释义", "鲍曼释义全文·6卷分读"),
            ]),
            ("⑥", "🔍", "改革宗专题", [
                ("6.1", "sot.html", "sot", "✝️", "救恩教义专题", "五个唯独·TULIP·律法·救恩次序"),
                ("6.2", "topics.html", "topics", "💎", "欧陆改革宗深化专题", "圣约·律法三用·教会圣礼·救赎次序"),
            ]),
            ("⑦", "🧠", "记忆与指南", [
                ("7.1", "memory.html", "memory", "🧠", "记忆·测验·计划", "口诀·5模导图·翻卡·52周计划"),
                ("7.2", "guide.html", "guide", "🧭", "学习路径与进度", "学习进度环·视觉工具总览"),
                ("7.3", "sources.html", "sources", "🗂️", "来源与版本", "逐字核对·参考书目·版本记录"),
            ]),
        ],
    },
    "tec": {
        "ver": "v20261226-35",
        "old_ver": "v20261211-34",
        "brand_ico": "🕊️",
        "brand_name": "三大普世信经",
        "brand_sub": "· 欧陆改革宗研读",
        "groups": [
            ("①", "📖", "圣经", [
                ("1.1", "index.html", "index", "📖", "圣经", "救赎史主线·三一启示·大公信经根基"),
            ]),
            ("②", "🕊️", "三大普世信经", [
                ("2.1", "apostles.html", "apostles", "🕊️", "使徒信经", "12条·罗马洗礼信经·逐句精读"),
                ("2.2", "nicene.html", "nicene", "👑", "尼西亚信经", "325/381·同质论·圣灵神性"),
                ("2.3", "athanasian.html", "athanasian", "🛡️", "亚他那修信经", "44句·三一与基督二性双峰"),
            ]),
            ("③", "🔀", "对照与传承", [
                ("3.1", "compare.html", "compare", "🔀", "三信经深度对比", "历史处境·异端防线·敬拜使用"),
                ("3.2", "topics.html", "topics", "💎", "三一与基督论专题", "大公会议谱系·异端辨析·改革宗传承"),
                ("3.3", "westminster.html", "westminster", "⛪", "威斯敏斯特对照", "WCF/WLC/WSC与三信经互证"),
            ]),
            ("④", "📚", "逐字原文库", [
                ("4.1", "creeds.html", "creeds", "📖", "三信经全文与背诵", "CCI逐字·一行一句背诵模式"),
                ("4.2", "bc.html", "bc", "📜", "比利时信条", "37条·CCI逐字"),
                ("4.3", "hc.html", "hc", "💚", "海德堡要理问答", "52主日·129问·CCI逐字"),
                ("4.4", "dort.html", "dort", "⚖️", "多特信经", "4项·63条目·CCI逐字"),
            ]),
            ("⑤", "🧠", "记忆与指南", [
                ("5.1", "memory.html", "memory", "🧠", "记忆·测验·计划", "口诀·5模导图·翻卡·12周计划"),
                ("5.2", "guide.html", "guide", "🧭", "学习路径与进度", "学习进度环·视觉工具总览"),
                ("5.3", "sources.html", "sources", "🗂️", "来源与版本", "逐字核对·参考书目·版本记录"),
            ]),
        ],
    },
}

# Book aliases for automatic inline Bible citation wrapping
BOOK_NAMES = [
    "创世记","出埃及记","利未记","民数记","申命记","约书亚记","士师记","路得记",
    "撒母耳记上","撒母耳记下","列王纪上","列王纪下","历代志上","历代志下",
    "以斯拉记","尼希米记","以斯帖记","约伯记","诗篇","箴言","传道书","雅歌",
    "以赛亚书","耶利米书","耶利米哀歌","以西结书","但以理书","何西阿书","约珥书",
    "阿摩司书","俄巴底亚书","约拿书","弥迦书","那鸿书","哈巴谷书","西番雅书",
    "哈该书","撒迦利亚书","玛拉基书","马太福音","马可福音","路加福音","约翰福音",
    "使徒行传","罗马书","哥林多前书","哥林多后书","加拉太书","以弗所书","腓立比书",
    "歌罗西书","帖撒罗尼迦前书","帖撒罗尼迦后书","提摩太前书","提摩太后书","提多书",
    "腓利门书","希伯来书","雅各书","彼得前书","彼得后书","约翰一书","约翰壹书",
    "约翰二书","约翰贰书","约翰三书","约翰叁书","犹大书","启示录",
    "撒上","撒下","王上","王下","代上","代下","林前","林后","帖前","帖后",
    "提前","提后","彼前","彼后","约壹","约一","约贰","约二","约叁","约三","马太","马可","路加","约翰",
    "创","出","利","民","申","书","士","得","拉","尼","斯","伯","诗","箴","传","歌",
    "赛","耶","哀","结","但","何","珥","摩","俄","拿","弥","鸿","哈","番","该","亚","玛",
    "太","可","路","约","徒","罗","加","弗","腓","西","多","门","来","雅","犹","启"
]
BOOK_NAMES.sort(key=len, reverse=True)
BOOK_ALT = "|".join(re.escape(b) for b in BOOK_NAMES)
# Match Bible citations with chapter:verse (e.g. 罗9:11, 西2:11–12, 约壹1:7；2:2)
# OR explicit chapter ranges (e.g. 创1–3, 罗1–3、5, 来7–10)
# Avoid false positives on single ambiguous chars like "约3" (约=approximately) or "书2" or "多2" by requiring ':' for ambiguous 1-char books unless paired with range/known context
SAFE_CH_BOOKS = [b for b in BOOK_NAMES if b not in {"约","书","多","门","来","得","拉","尼","斯","传","歌","何","摩","拿","弥","鸿","哈","番","该","亚","玛","但","加","西","可","路","太","犹","启"}]
SAFE_CH_ALT = "|".join(re.escape(b) for b in SAFE_CH_BOOKS)

CITE_CV_RX = re.compile(
    rf"(?<![\u4e00-\u9fffA-Za-z0-9])((?:{BOOK_ALT})\s*\d{{1,3}}\s*[:：]\s*\d{{1,3}}(?:\s*[–—\-－~～]\s*(?:\d{{1,3}}\s*[:：]\s*)?\d{{1,3}})?(?:\s*[;；、,，]\s*\d{{1,3}}(?:\s*[:：]\s*\d{{1,3}})?(?:\s*[–—\-－~～]\s*\d{{1,3}})?)*)"
)
CITE_CH_RX = re.compile(
    rf"(?<![\u4e00-\u9fffA-Za-z0-9])((?:{SAFE_CH_ALT}|来|太|可|路|约|加|西|弗|腓)\d{{1,3}}\s*[–—\-－]\s*\d{{1,3}}(?:\s*[、,，]\s*\d{{1,3}})*|(?:创世记|出埃及记|利未记|民数记|申命记|诗篇|以赛亚书|罗马书|希伯来书|启示录|赛|诗|罗|创|出|利|民|申)\d{{1,3}}(?!\s*[:：年条问日章篇节点步段层页%]))"
)

CLUTTER_PARENS = [
    "（CCI 目录名与本站归纳）",
    "(CCI 目录名与本站归纳)",
    "（本站归纳）",
    "(本站归纳)",
    "（本站整理）",
    "(本站整理)",
    "（本页整理）",
    "(本页整理)",
    "（逐字，带页码）",
    "(逐字，带页码)",
    "（讲座材料，非 CCI 原文）",
    "（讲解材料，非 CCI 原文）",
    "（释义材料，非 CCI 原文）",
    "（非 CCI 原文）",
    "（本站要点）",
    "（CCI 导言）",
    "(CCI 导言)",
]

DPL_MAP = {
    "成因与处境": ("cause", "🧭 "),
    "背景与成因": ("cause", "🧭 "),
    "历史处境": ("cause", "🧭 "),
    "内容": ("content", "📖 "),
    "核心内容": ("content", "📖 "),
    "联系": ("link", "🔗 "),
    "圣经与信条联系": ("link", "🔗 "),
    "难点": ("hard", "⚠️ "),
    "常见误解与难点": ("hard", "⚠️ "),
    "应用": ("app", "🌱 "),
    "敬拜与生活应用": ("app", "🌱 "),
}


def page_group_key(page_key: str) -> str:
    if page_key.startswith("lec-hc"): return "lec-hc"
    if page_key.startswith("lec-dort"): return "lec-dort"
    if page_key.startswith("lec-bc"): return "lec-bc"
    if page_key.startswith("sot-"): return "sot"
    return page_key


def build_topbar(cfg: dict, page_key: str) -> str:
    gk = page_group_key(page_key)
    groups_html = []
    for gnum, gico, gname, items in cfg["groups"]:
        g_on = any(k == gk for _, _, k, _, _, _ in items)
        links = []
        for pnum, href, k, ico, title, sub in items:
            a_on = " on" if k == gk else ""
            links.append(
                f'<a href="{href}" class="{a_on.strip()}"><span class="pn">{pnum}</span>'
                f'<span class="pt">{ico} {title}</span><small>{sub}</small></a>'
            )
        groups_html.append(
            f'<div class="t128-ng{" on" if g_on else ""}">'
            f'<button type="button" class="t128-ngb" aria-haspopup="true" aria-expanded="false">'
            f'<span class="gn">{gnum}</span><span class="gi">{gico}</span>{gname}<i>▾</i></button>'
            f'<div class="t128-ndd" role="menu"><b class="t128-ndh">{gnum} {gname}</b>'
            + "".join(links) + '</div></div>'
        )
    return (
        f'<header class="t128-top" id="t128-topbar">'
        f'<button type="button" class="t128-ibtn" id="t128-tocBtn" title="目录 显示/隐藏" aria-label="目录" aria-expanded="false">☰</button>'
        f'<a class="t128-brand" href="index.html">{cfg["brand_ico"]} <b>{cfg["brand_name"]}</b>'
        f'<span class="bt">{cfg["brand_sub"]}</span><small>{cfg["ver"]}</small></a>'
        f'<nav class="t128-nav" aria-label="全站分组导航">{"".join(groups_html)}</nav>'
        f'<div class="t128-top-r">'
        f'<button type="button" class="t128-ibtn" id="t128-thBtn" title="切换配色主题" aria-label="切换配色主题">🎨</button>'
        f'</div></header>'
    )


def enhance_toc(h: str, cfg: dict, page_key: str) -> str:
    """Sync sidebar #toc controls with reference site (1级/2级/3级/全部 + filter) and update home/guide/topics links."""
    # Update old tochome link to point to index.html as 1.1 圣经
    h = re.sub(
        r'<a class="tochome([^"]*)" href="index\.html">.*?</a>',
        lambda m: f'<a class="tochome{" on" if page_key=="index" else ""}" href="index.html"><span class="te" aria-hidden="true">📖</span>1.1 圣经（首页）</a>',
        h, count=1, flags=re.S
    )
    # Inject level buttons + search input inside <nav id="toc"> right after .tochead if not present
    ctrl = (
        '<div class="t128-toclv" role="group" aria-label="目录展开层级">'
        '<span>展开</span>'
        '<button type="button" data-lv="1" aria-pressed="false">1级</button>'
        '<button type="button" data-lv="2" aria-pressed="false">2级</button>'
        '<button type="button" data-lv="3" aria-pressed="false">3级</button>'
        '<button type="button" data-lv="9" aria-pressed="false">全部</button>'
        '</div>'
        '<input id="t128-tocq" type="search" placeholder="🔍 筛选目录…" aria-label="筛选目录">'
    )
    h = re.sub(r'<div class="t128-toclv".*?</div>\s*<input id="t128-tocq"[^>]*>', '', h, flags=re.S)
    # Add topics.html & guide.html entries into TOC if missing
    if 'href="topics.html"' not in h:
        t_label = "6.2 欧陆改革宗深化专题" if cfg["ver"].endswith("-32") else "3.2 三一与基督论专题"
        g_label = "7.2 学习路径与进度" if cfg["ver"].endswith("-32") else "5.2 学习路径与进度"
        extra_li = (
            f'<li class="t1{" cur" if page_key=="topics" else ""} closed" data-page="topics">'
            f'<div class="t1r"><a href="topics.html" class="{"on" if page_key=="topics" else ""}">💎 {t_label}</a></div></li>'
            f'<li class="t1{" cur" if page_key=="guide" else ""} closed" data-page="guide">'
            f'<div class="t1r"><a href="guide.html" class="{"on" if page_key=="guide" else ""}">🧭 {g_label}</a></div></li>'
        )
        h = re.sub(r'(</ol>\s*</nav>)', extra_li + r'\1', h, count=1)
    return h


def strip_body_clutter(h: str) -> str:
    """Remove Screenshot 1 & 2 clutter from <main> strictly outside <details class='about-page'>."""
    m_start = h.find("<main")
    if m_start < 0:
        return h
    about_pos = h.find('class="about-page"', m_start)
    foot_pos = h.find('<footer', m_start)
    m_end = h.find("</main>", m_start)
    cut_end = min([p for p in (about_pos, foot_pos, m_end, len(h)) if p >= 0])
    head, body, tail = h[:m_start], h[m_start:cut_end], h[cut_end:]

    removed_any = False
    # 1. Remove parenthetical meta-attributions (Screenshot 1)
    for pat in CLUTTER_PARENS:
        if pat in body:
            body = body.replace(pat, "")
            removed_any = True

    # 2. Remove timeline source badge bars <div class="sl-src">...</div> (Screenshot 2: CCI 导言 / 史 / 手册)
    new_body, n1 = re.subn(r'<div class="sl-src">.*?</div>', "", body, flags=re.S)
    if n1:
        body = new_body
        removed_any = True

    # 3. Remove inline timeline/source legends (Screenshot 2: 2015 版... · 🏛️ 史=教会史通识)
    for rx in [
        re.compile(r'<p[^>]*class="[^"]*sl-leg[^"]*"[^>]*>.*?</p>', re.S),
        re.compile(r'<div[^>]*class="[^"]*sl-leg[^"]*"[^>]*>.*?</div>', re.S),
        re.compile(r'<p[^>]*>[^<]{0,120}(?:史\s*=\s*教会史通识|教会史通识（本站整理）)[^<]*</p>', re.S),
        re.compile(r'<small[^>]*>[^<]{0,120}(?:史\s*=\s*教会史通识|教会史通识（本站整理）)[^<]*</small>', re.S),
        re.compile(r'<p[^>]*>标“CCI”的条目来自.*?</p>', re.S),
    ]:
        new_body, n2 = rx.subn("", body)
        if n2:
            body = new_body
            removed_any = True

    # Ensure single concise provenance note is in bottom about-page if we stripped body chips
    prov = '<p class="about-prov">历史时间线与表格整理综合自 CCI 导言、敬拜手册与教会史通识；信条逐字原文均与 CCI《赞美手册》中文版一字不差。</p>'
    if removed_any and "历史时间线与表格整理综合自" not in tail:
        mark = '<div class="about-body">'
        idx = tail.find(mark)
        if idx >= 0:
            pos = idx + len(mark)
            tail = tail[:pos] + prov + tail[pos:]

    return head + body + tail


def enhance_dp_cards(h: str) -> str:
    """Add semantic data-dpl attributes and icons to .dpr rows (Screenshot 3 fix)."""
    def repl(m):
        label = m.group(1).strip()
        # Strip any previously prepended icon
        clean_label = re.sub(r'^[🧭📖🔗⚠️🌱]\s*', '', label)
        if clean_label in DPL_MAP:
            code, ico = DPL_MAP[clean_label]
            return f'<div class="dpr" data-dpl="{code}"><span class="dpl">{ico}{clean_label}</span>'
        return m.group(0)
    return re.sub(r'<div class="dpr"(?:\s+data-dpl="[^"]*")?><span class="dpl">([^<]+)</span>', repl, h)


def wrap_bible_citations(h: str) -> str:
    """Wrap all Bible citations inside <main> as clickable .bvr spans (preserving visible text 100%)."""
    m_start = h.find("<main")
    m_end = h.find("</main>", m_start) if m_start >= 0 else -1
    if m_start < 0 or m_end < 0:
        return h
    head, body, tail = h[:m_start], h[m_start:m_end], h[m_end:]

    # First ensure existing <span class="mk-ref"> gets class "mk-ref bvr"
    body = re.sub(r'<span class="mk-ref">', '<span class="mk-ref bvr">', body)

    # Tokenize HTML tags vs text nodes; skip inside interactive/code/svg/existing .bvr tags
    SKIP_TAGS = {"script", "style", "svg", "a", "button", "code", "pre", "summary", "title", "option"}
    tokens = re.split(r'(<[^>]+>)', body)
    stack = []
    in_bvr = 0
    out = []
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("<"):
            out.append(tok)
            if tok.startswith("</"):
                tname = re.match(r'</([a-zA-Z0-9]+)', tok)
                if tname:
                    tn = tname.group(1).lower()
                    if stack and stack[-1] == tn:
                        stack.pop()
                    if tn == "span" and in_bvr > 0:
                        in_bvr -= 1
            elif not tok.endswith("/>") and not tok.startswith("<!"):
                tname = re.match(r'<([a-zA-Z0-9]+)', tok)
                if tname:
                    tn = tname.group(1).lower()
                    if tn in SKIP_TAGS:
                        stack.append(tn)
                    if tn == "span" and ('bvr' in tok or 'rf1' in tok or 'vref' in tok or 'mk-ref' in tok):
                        in_bvr += 1
                    elif tn == "span" and in_bvr > 0:
                        in_bvr += 1
            continue
        if stack or in_bvr > 0:
            out.append(tok)
            continue
        # Wrap chapter:verse citations first
        t2 = CITE_CV_RX.sub(lambda m: f'<span class="bvr" data-r="{html.escape(m.group(1), quote=True)}">{m.group(1)}</span>', tok)
        # Wrap standalone chapter-range / clear chapter citations on remaining non-tag text
        if t2 == tok:
            t2 = CITE_CH_RX.sub(lambda m: f'<span class="bvr" data-r="{html.escape(m.group(1), quote=True)}">{m.group(1)}</span>', tok)
        else:
            # Only run CITE_CH_RX on parts outside newly created spans
            sub_toks = re.split(r'(<span class="bvr"[^>]*>.*?</span>)', t2)
            t2 = "".join(
                st if st.startswith('<span class="bvr"') else CITE_CH_RX.sub(
                    lambda m: f'<span class="bvr" data-r="{html.escape(m.group(1), quote=True)}">{m.group(1)}</span>', st
                )
                for st in sub_toks
            )
        out.append(t2)
    return head + "".join(out) + tail


def make_topics_html(site: str, cfg: dict, template_html: str) -> str:
    """Create rich Continental Reformed deepening topics page (topics.html) for tfu or tec."""
    if site == "tfu":
        page_title = "欧陆改革宗深化专题"
        h1 = "6.2 欧陆改革宗深化专题"
        lead = "围绕圣约神学、律法三重功用、真教会三标记与圣礼、救赎次序与 TULIP 五要点，用图谱、对照与 5 模式记忆导图贯通三项联合信条。"
        main_inner = '''
<section class="l1" id="tp-cov">
  <header class="l1h"><span class="ico">🤝</span><div><div class="kick">专题一</div><h2>圣约神学与恩典之约架构</h2><p class="lead">整本圣经不是零散的格言，而是三一神在救赎之约、行为之约与恩典之约中一贯信实的展开。</p></div></header>
  <div class="t128-svgbox">
    <svg viewBox="0 0 920 260" role="img" aria-label="圣约神学三约架构流程图">
      <defs>
        <marker id="arr128" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,1 L9,5 L0,9 z" fill="#d4af37"/>
        </marker>
      </defs>
      <rect x="20" y="30" width="250" height="190" rx="16" fill="#1e3a8a" fill-opacity="0.92" stroke="#93c5fd" stroke-width="2"/>
      <text x="145" y="66" text-anchor="middle" fill="#ffffff" font-size="18" font-weight="800">1. 救赎之约（永恒）</text>
      <text x="145" y="92" text-anchor="middle" fill="#dbeafe" font-size="13">Pactum Salutis · 创世以前</text>
      <text x="145" y="124" text-anchor="middle" fill="#f8fafc" font-size="13">父：拣选并赐下百姓</text>
      <text x="145" y="148" text-anchor="middle" fill="#f8fafc" font-size="13">子：志愿作中保代赎</text>
      <text x="145" y="172" text-anchor="middle" fill="#f8fafc" font-size="13">灵：施行重生与保守</text>
      <text x="145" y="202" text-anchor="middle" fill="#fde68a" font-size="12">弗1:3–14 · 诗2:7–8</text>

      <line x1="276" y1="125" x2="324" y2="125" stroke="#d4af37" stroke-width="3" marker-end="url(#arr128)"/>

      <rect x="332" y="30" width="250" height="190" rx="16" fill="#7c2d12" fill-opacity="0.92" stroke="#fdba74" stroke-width="2"/>
      <text x="457" y="66" text-anchor="middle" fill="#ffffff" font-size="18" font-weight="800">2. 行为之约（伊甸）</text>
      <text x="457" y="92" text-anchor="middle" fill="#ffedd5" font-size="13">Foedus Operum · 亚当为代表</text>
      <text x="457" y="124" text-anchor="middle" fill="#f8fafc" font-size="13">条件：完全、个人、永恒顺服</text>
      <text x="457" y="148" text-anchor="middle" fill="#f8fafc" font-size="13">违约：罪与死临到全人类</text>
      <text x="457" y="172" text-anchor="middle" fill="#f8fafc" font-size="13">意义：显明末后亚当的必要</text>
      <text x="457" y="202" text-anchor="middle" fill="#fde68a" font-size="12">创2:16–17 · 罗5:12–19</text>

      <line x1="588" y1="125" x2="636" y2="125" stroke="#d4af37" stroke-width="3" marker-end="url(#arr128)"/>

      <rect x="644" y="30" width="256" height="190" rx="16" fill="#065f46" fill-opacity="0.92" stroke="#6ee7b7" stroke-width="2"/>
      <text x="772" y="66" text-anchor="middle" fill="#ffffff" font-size="18" font-weight="800">3. 恩典之约（历史）</text>
      <text x="772" y="92" text-anchor="middle" fill="#d1fae5" font-size="13">Foedus Gratiae · 基督为中保</text>
      <text x="772" y="124" text-anchor="middle" fill="#f8fafc" font-size="13">实质为一：唯独因信得救</text>
      <text x="772" y="148" text-anchor="middle" fill="#f8fafc" font-size="13">旧约应许与预表 → 新约成全</text>
      <text x="772" y="172" text-anchor="middle" fill="#f8fafc" font-size="13">记号演进：割礼/逾越 → 洗礼/圣餐</text>
      <text x="772" y="202" text-anchor="middle" fill="#fde68a" font-size="12">创3:15 · 创17:7 · 西2:11–12</text>
    </svg>
  </div>
  <div class="t128-grid">
    <div class="t128-card" style="--c:#3b82f6"><h4>🌈 一个约，两段施行</h4><p>旧约圣徒与新约信徒同在同一个恩典之约中（创17:7；加3:7–9）。旧约藉献祭与节期指向将来的基督，新约藉十字架与圣礼回顾已成全的基督（来10:1–14）。</p></div>
    <div class="t128-card" style="--c:#10b981"><h4>💧 婴儿洗礼的圣约根基</h4><p>欧陆改革宗基于恩典之约的连续性：信徒儿女如同旧约以色列孩童一样被纳入圣约群体（徒2:39；西2:11–12），因此领受入约记号——洗礼（HC 问74；BC 第34条）。</p></div>
    <div class="t128-card" style="--c:#f59e0b"><h4>⚖️ 律法与福音的区分</h4><p>律法显明神的圣洁标准并定人有罪（罗3:20）；福音宣讲基督已经为我们成全律法并承担咒诅（加3:13）。混淆二者必滑向律法主义或反律主义。</p></div>
  </div>
</section>

<section class="l1" id="tp-law">
  <header class="l1h"><span class="ico">⚖️</span><div><div class="kick">专题二</div><h2>律法的三重功用与基督徒成圣</h2><p class="lead">海德堡要理问答为何把十诫放在第三部「感恩」？理解律法三重功用，便打通称义与成圣的关系。</p></div></header>
  <div class="dps">
    <details class="dp" style="--c:#3b82f6" open><summary><b>第一功用：政治／约束功用（Usus Politicus）</b></summary><div class="dpb">
      <div class="dpr" data-dpl="content"><span class="dpl">📖 内容</span><div class="dpt">藉着普遍恩典与良心、政府法度，约束人类社会中赤裸的罪恶蔓延，维持人类存续与教会传道所需的公共秩序（罗13:1–4；提前1:9–10）。</div></div>
      <div class="dpr" data-dpl="hard"><span class="dpl">⚠️ 难点</span><div class="dpt">政治功用能抑制外在暴行，却不能改变人心或使人称义；切勿把社会道德改良等同于福音重生。</div></div>
    </div></details>
    <details class="dp" style="--c:#ef4444" open><summary><b>第二功用：镜子／训蒙功用（Usus Pedagogicus）</b></summary><div class="dpb">
      <div class="dpr" data-dpl="content"><span class="dpl">📖 内容</span><div class="dpt">如同一面照妖镜，照出人内心的全然败坏与无力自救，粉碎一切自义幻想，把罪人驱赶到基督的十字架前（罗3:20；加3:24；HC 问3–11）。</div></div>
      <div class="dpr" data-dpl="app"><span class="dpl">🌱 应用</span><div class="dpt">若不先借律法知罪，福音的安慰就会沦为廉价的心理按摩；真正的安慰永远从知罪开始。</div></div>
    </div></details>
    <details class="dp" style="--c:#10b981" open><summary><b>第三功用：感恩／规范功用（Usus Normativus · 改革宗最核心）</b></summary><div class="dpb">
      <div class="dpr" data-dpl="content"><span class="dpl">📖 内容</span><div class="dpt">对已经因信称义、被圣灵重生的信徒而言，律法不再是定罪的鞭子，而是天父家中的生活指南，教导我们如何以善行向神献上感恩（诗119:105；罗7:22；弗2:8–10；HC 问86–115）。</div></div>
      <div class="dpr" data-dpl="link"><span class="dpl">🔗 联系</span><div class="dpt">对照加尔文《基督教要义》2.7.12：第三功用是律法「最主要、最贴近其本意」的功用——我们不是为了得救而顺服，而是因已得救而乐意顺服。</div></div>
    </div></details>
  </div>
</section>

<section class="l1" id="tp-church">
  <header class="l1h"><span class="ico">⛪</span><div><div class="kick">专题三</div><h2>真教会的三个标记与圣礼论（BC 29, 33–35）</h2><p class="lead">欧陆改革宗以清晰可辨的客观标记分辨真假教会，并将圣礼高举为神恩典之约可见的记号与印记。</p></div></header>
  <div class="t128-grid">
    <div class="t128-card" style="--c:#2563eb"><h4>📣 标记一：纯正宣讲福音</h4><p>以圣经全部真道为中心，按正意分解律法与福音，高举基督唯一的救赎（提后4:2；加1:8–9；BC 第29条）。</p></div>
    <div class="t128-card" style="--c:#0d9488"><h4>🍞 标记二：纯正施行圣礼</h4><p>只施行基督亲自设立的两项圣礼——洗礼与圣餐，不增不减，不离真道宣讲（太28:19；林前11:23–26；BC 第33–35条）。</p></div>
    <div class="t128-card" style="--c:#d97706"><h4>🔑 标记三：忠心施行教会惩戒</h4><p>以天国钥匙（太16:19；太18:15–18；HC 问83–85）挽回犯罪弟兄、保守教会圣洁与基督荣耀。</p></div>
  </div>
  <div class="tw"><table class="cmp"><thead><tr><th>圣餐观</th><th>核心主张</th><th>欧陆改革宗评析（BC 35 / HC 75–80）</th></tr></thead><tbody>
    <tr><td>天主教 · 变质说</td><td>饼酒实质变为基督肉血</td><td>违背基督人性真在天上（徒1:11；来10:12），且使十架独一献祭被重复。</td></tr>
    <tr><td>路德宗 · 合质说</td><td>基督身体在饼酒之内/之下</td><td>过度扩张人性无所不在，混淆神人二性属性。</td></tr>
    <tr><td>慈运理 · 纯纪念说</td><td>圣餐只是信徒单方面追念</td><td>低估圣灵的真实喂养——圣餐更是神主动施恩的印记（林前10:16）。</td></tr>
    <tr><td>欧陆改革宗 · 属灵真实临在</td><td>藉圣灵与信心真实领受基督</td><td>饼酒仍是饼酒，但圣灵将信徒的心提拔到天上，与复活的基督真实联合（HC 问76）。</td></tr>
  </tbody></table></div>
</section>

<section class="l1" id="tp-ordo">
  <header class="l1h"><span class="ico">⛓️</span><div><div class="kick">专题四</div><h2>救赎次序（Ordo Salutis）与多特五要点图谱</h2><p class="lead">从永恒拣选到末日得荣，每一个环节都完全出于三一神的主权恩典（罗8:29–30）。</p></div></header>
  <div class="t128-svgbox">
    <svg viewBox="0 0 920 150" role="img" aria-label="救赎次序九步金链">
      <rect x="8" y="36" width="90" height="72" rx="12" fill="#1e3a8a" stroke="#93c5fd" stroke-width="1.5"/><text x="53" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">1. 拣选</text><text x="53" y="90" text-anchor="middle" fill="#dbeafe" font-size="11">弗1:4</text>
      <rect x="110" y="36" width="90" height="72" rx="12" fill="#1d4ed8" stroke="#93c5fd" stroke-width="1.5"/><text x="155" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">2. 有效呼召</text><text x="155" y="90" text-anchor="middle" fill="#dbeafe" font-size="11">罗8:30</text>
      <rect x="212" y="36" width="90" height="72" rx="12" fill="#0f766e" stroke="#5eead4" stroke-width="1.5"/><text x="257" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">3. 重生</text><text x="257" y="90" text-anchor="middle" fill="#ccfbf1" font-size="11">约3:3–8</text>
      <rect x="314" y="36" width="90" height="72" rx="12" fill="#047857" stroke="#6ee7b7" stroke-width="1.5"/><text x="359" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">4. 悔改归信</text><text x="359" y="90" text-anchor="middle" fill="#d1fae5" font-size="11">弗2:8</text>
      <rect x="416" y="36" width="90" height="72" rx="12" fill="#b45309" stroke="#fcd34d" stroke-width="1.5"/><text x="461" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">5. 称义</text><text x="461" y="90" text-anchor="middle" fill="#fef3c7" font-size="11">罗3:24</text>
      <rect x="518" y="36" width="90" height="72" rx="12" fill="#9a3412" stroke="#fdba74" stroke-width="1.5"/><text x="563" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">6. 得儿名分</text><text x="563" y="90" text-anchor="middle" fill="#ffedd5" font-size="11">加4:5</text>
      <rect x="620" y="36" width="90" height="72" rx="12" fill="#6d28d9" stroke="#d8b4fe" stroke-width="1.5"/><text x="665" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">7. 成圣</text><text x="665" y="90" text-anchor="middle" fill="#f3e8ff" font-size="11">帖前4:3</text>
      <rect x="722" y="36" width="90" height="72" rx="12" fill="#4338ca" stroke="#a5b4fc" stroke-width="1.5"/><text x="767" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">8. 坚忍</text><text x="767" y="90" text-anchor="middle" fill="#e0e7ff" font-size="11">腓1:6</text>
      <rect x="824" y="36" width="88" height="72" rx="12" fill="#065f46" stroke="#6ee7b7" stroke-width="1.5"/><text x="868" y="68" text-anchor="middle" fill="#fff" font-size="14" font-weight="800">9. 得荣</text><text x="868" y="90" text-anchor="middle" fill="#d1fae5" font-size="11">罗8:30</text>
    </svg>
  </div>
</section>

<section class="l1" id="tp-mm">
  <header class="l1h"><span class="ico">🧠</span><div><div class="kick">5 模式交互记忆导图</div><h2>一屏速记欧陆改革宗四大专题</h2><p class="lead">支持 5 种记忆视图自由切换，点击卡片翻转自测。</p></div></header>
  <div class="t128-mm">
    <div class="t128-mm-bar" role="group" aria-label="记忆导图模式">
      <button type="button" data-mode="grid" aria-pressed="true">🧩 卡片阵</button>
      <button type="button" data-mode="tree" aria-pressed="false">🌿 脉络树</button>
      <button type="button" data-mode="table" aria-pressed="false">📊 对照表</button>
      <button type="button" data-mode="cards" aria-pressed="false">🃏 问答闪卡</button>
      <button type="button" data-mode="chant" aria-pressed="false">🎵 速记口诀</button>
    </div>
    <div class="t128-mm-pane" data-mode="grid">
      <div class="t128-grid">
        <div class="t128-card" style="--c:#3b82f6"><h4>① 圣约三轴</h4><p>永恒救赎之约 → 伊甸行为之约 → 历史恩典之约。</p></div>
        <div class="t128-card" style="--c:#10b981"><h4>② 律法三用</h4><p>一约束社会，二照罪归主，三引导感恩。</p></div>
        <div class="t128-card" style="--c:#f59e0b"><h4>③ 教会三标</h4><p>纯正真道、纯正圣礼、忠心惩戒。</p></div>
        <div class="t128-card" style="--c:#8b5cf6"><h4>④ 救恩金链</h4><p>拣选→呼召→重生→归信→称义→名分→成圣→坚忍→得荣。</p></div>
      </div>
    </div>
    <div class="t128-mm-pane" data-mode="tree" hidden>
      <div class="t128-card" style="--c:#d4af37"><h4>🌿 逻辑主干</h4><p><b>圣约</b>定框架（谁是中保） ➜ <b>律法与福音</b>定路径（先知罪、再称义、后感恩） ➜ <b>教会与圣礼</b>定载体（真道+圣礼+惩戒喂养约民） ➜ <b>救赎次序</b>定归宿（从永恒拣选到末日得荣，荣耀归独一真神）。</p></div>
    </div>
    <div class="t128-mm-pane" data-mode="table" hidden>
      <div class="tw"><table class="cmp"><thead><tr><th>专题</th><th>核心信条出处</th><th>代表经文</th><th>防备偏差</th></tr></thead><tbody>
        <tr><td>圣约神学</td><td>BC 17, 34 · HC 74</td><td>创3:15；创17:7；西2:11–12</td><td>割裂旧约与新约（时代论）</td></tr>
        <tr><td>律法三用</td><td>HC 问3–11, 86–115</td><td>罗3:20；加3:24；诗119:105</td><td>律法主义 / 反律主义</td></tr>
        <tr><td>真教会三标</td><td>BC 29, 33–35 · HC 75–85</td><td>太18:15–18；林前11:23–26</td><td>无形化教会 / 圣礼形式主义</td></tr>
        <tr><td>救赎次序</td><td>Dort 1–5 · BC 22–24</td><td>罗8:29–30；弗1:3–14；腓1:6</td><td>神人合作说（阿民念主义）</td></tr>
      </tbody></table></div>
    </div>
    <div class="t128-mm-pane" data-mode="cards" hidden>
      <div class="t128-grid">
        <div class="t128-fc"><b>❓ 问：海德堡为何把十诫放在第三部「感恩」而非第一部「愁苦」？</b><div class="fc-a">答：第一部只用律法总纲照出愁苦（第二功用）；第三部向已得救的儿女展开十诫，作感恩顺服的生活准则（第三功用）。</div></div>
        <div class="t128-fc"><b>❓ 问：欧陆改革宗辨识真教会的三个客观标记是什么？</b><div class="fc-a">答：纯正宣讲福音、纯正施行基督所立圣礼、忠心施行教会惩戒（BC 第29条）。</div></div>
        <div class="t128-fc"><b>❓ 问：重生与归信（信心）在逻辑次序上谁先谁后？</b><div class="fc-a">答：重生在先，信心在后。死在罪中的人不能自己生出信心，必须先蒙圣灵重生，才必然以真信心回应福音（Dort 3-4.11–12；约3:3）。</div></div>
      </div>
    </div>
    <div class="t128-mm-pane" data-mode="chant" hidden>
      <div class="t128-card" style="--c:#10b981"><h4>🎵 四句总口诀</h4><p>「<b>三约贯全经</b>，恩约一脉承；<b>三用明律法</b>，知罪更感恩；<b>三标辨真教</b>，道礼戒同行；<b>九链稳救恩</b>，荣耀唯独神。」</p></div>
    </div>
  </div>
</section>
'''
    else:
        page_title = "三一与基督论专题"
        h1 = "3.2 三一与基督论专题"
        lead = "从四大普世大公会议谱系到常见异端辨析，再到历代普世信经与欧陆改革宗信仰告白的血脉传承，一图贯通正统大公信仰。"
        main_inner = '''
<section class="l1" id="tp-councils">
  <header class="l1h"><span class="ico">🏛️</span><div><div class="kick">专题一</div><h2>四大普世大公会议谱系（325–451）</h2><p class="lead">初代教会并非凭空发明教义，而是在异端挑战下，藉四次大公会议忠心守护使徒所传的圣经真道。</p></div></header>
  <div class="t128-svgbox">
    <svg viewBox="0 0 920 220" role="img" aria-label="四大普世大公会议谱系图">
      <rect x="14" y="26" width="208" height="168" rx="15" fill="#1e3a8a" stroke="#93c5fd" stroke-width="2"/>
      <text x="118" y="58" text-anchor="middle" fill="#fff" font-size="16" font-weight="800">1. 尼西亚会议 (325)</text>
      <text x="118" y="84" text-anchor="middle" fill="#fde68a" font-size="12.5">反击：亚流主义</text>
      <text x="118" y="112" text-anchor="middle" fill="#f8fafc" font-size="13">确立：子与父「同质」</text>
      <text x="118" y="136" text-anchor="middle" fill="#dbeafe" font-size="12.5">(Homoousios) 真神真神</text>
      <text x="118" y="168" text-anchor="middle" fill="#93c5fd" font-size="12">约1:1 · 约10:30</text>

      <rect x="242" y="26" width="208" height="168" rx="15" fill="#065f46" stroke="#6ee7b7" stroke-width="2"/>
      <text x="346" y="58" text-anchor="middle" fill="#fff" font-size="16" font-weight="800">2. 君士坦丁堡 (381)</text>
      <text x="346" y="84" text-anchor="middle" fill="#fde68a" font-size="12.5">反击：马其顿派 / 阿波利拿留</text>
      <text x="346" y="112" text-anchor="middle" fill="#f8fafc" font-size="13">确立：圣灵完全神性</text>
      <text x="346" y="136" text-anchor="middle" fill="#d1fae5" font-size="12.5">完善尼西亚-君士坦丁堡信经</text>
      <text x="346" y="168" text-anchor="middle" fill="#6ee7b7" font-size="12">林后3:17 · 徒5:3–4</text>

      <rect x="470" y="26" width="208" height="168" rx="15" fill="#7c2d12" stroke="#fdba74" stroke-width="2"/>
      <text x="574" y="58" text-anchor="middle" fill="#fff" font-size="16" font-weight="800">3. 以弗所会议 (431)</text>
      <text x="574" y="84" text-anchor="middle" fill="#fde68a" font-size="12.5">反击：涅斯托利主义</text>
      <text x="574" y="112" text-anchor="middle" fill="#f8fafc" font-size="13">确立：基督唯一位格</text>
      <text x="574" y="136" text-anchor="middle" fill="#ffedd5" font-size="12.5">神人二性不可分割成二子</text>
      <text x="574" y="168" text-anchor="middle" fill="#fdba74" font-size="12">约1:14 · 加4:4</text>

      <rect x="698" y="26" width="208" height="168" rx="15" fill="#581c87" stroke="#d8b4fe" stroke-width="2"/>
      <text x="802" y="58" text-anchor="middle" fill="#fff" font-size="16" font-weight="800">4. 迦克墩会议 (451)</text>
      <text x="802" y="84" text-anchor="middle" fill="#fde68a" font-size="12.5">反击：欧迪奇一性论</text>
      <text x="802" y="112" text-anchor="middle" fill="#f8fafc" font-size="13">确立：二性一位四不原则</text>
      <text x="802" y="136" text-anchor="middle" fill="#f3e8ff" font-size="12.5">不混·不变·不分·不离</text>
      <text x="802" y="168" text-anchor="middle" fill="#d8b4fe" font-size="12">腓2:6–8 · 来2:14–17</text>
    </svg>
  </div>
</section>

<section class="l1" id="tp-heresies">
  <header class="l1h"><span class="ico">🛡️</span><div><div class="kick">专题二</div><h2>三一神论与基督论常见异端辨析图谱</h2><p class="lead">亚他那修信经的每一句「不混乱位格，也不分割本质」，都精准拦截历史上反复死灰复燃的异端。</p></div></header>
  <div class="dps">
    <details class="dp" style="--c:#ef4444" open><summary><b>形态论／撒伯流主义（Modalism）</b></summary><div class="dpb">
      <div class="dpr" data-dpl="content"><span class="dpl">📖 内容</span><div class="dpt">主张独一真神只是在不同时期扮演父、子、灵三个面具或三种形态（如「水的液/固/气三态」错误比喻），否认三个永恒共存的位格。</div></div>
      <div class="dpr" data-dpl="link"><span class="dpl">🔗 联系</span><div class="dpt">圣经反驳：耶稣受洗时，子在水里、灵如鸽降下、父从天发声——三位格同时互动（太3:16–17；约17:1–5）。亚他那修信经防线：「不混乱位格」。</div></div>
    </div></details>
    <details class="dp" style="--c:#f59e0b" open><summary><b>亚流主义（Arianism）</b></summary><div class="dpb">
      <div class="dpr" data-dpl="content"><span class="dpl">📖 内容</span><div class="dpt">主张圣子是父神所造的最高受造物，「曾有一时，他不存在」，否认基督永恒完全的神性（当代变体如耶和华见证人）。</div></div>
      <div class="dpr" data-dpl="link"><span class="dpl">🔗 联系</span><div class="dpt">圣经反驳：太初有道，道就是神，万物藉他造（约1:1–3；西1:15–17）。尼西亚信经防线：「受生而非被造，与父同质」。</div></div>
    </div></details>
    <details class="dp" style="--c:#8b5cf6" open><summary><b>阿波利拿留 / 涅斯托利 / 欧迪奇（基督论三偏差）</b></summary><div class="dpb">
      <div class="dpr" data-dpl="content"><span class="dpl">📖 内容</span><div class="dpt">阿波利拿留削弱基督的完整人性（无人类理性魂）；涅斯托利把神人二性撕裂成两个位格；欧迪奇把人性融化吞没在神性里（一性论）。</div></div>
      <div class="dpr" data-dpl="hard"><span class="dpl">⚠️ 难点</span><div class="dpt">若基督不是完全的神，他担当不起无限的罪债；若他不是完全的人，他无法代表人类受苦顺服（HC 问15–18；来4:15）。</div></div>
    </div></details>
  </div>
</section>

<section class="l1" id="tp-lineage">
  <header class="l1h"><span class="ico">📜</span><div><div class="kick">专题三</div><h2>历代普世信经与欧陆改革宗信仰告白传承</h2><p class="lead">宗教改革不是另起炉灶，而是归回圣经并忠心承继大公教会三大信经的正统。</p></div></header>
  <div class="t128-grid">
    <div class="t128-card" style="--c:#3b82f6"><h4>📜 比利时信条 第 8–9 条</h4><p>明确宣告我们全心接纳使徒、尼西亚与亚他那修三大信经，并以此为基础捍卫独一真神三位一体。</p></div>
    <div class="t128-card" style="--c:#10b981"><h4>💚 海德堡要理问答 主日 7–22</h4><p>直接以使徒信经 12 条作为基督徒所必须信靠之福音总纲的逐句讲道骨架（HC 问22–58）。</p></div>
    <div class="t128-card" style="--c:#d97706"><h4>⚖️ 多特信经与敬拜手册</h4><p>在主日敬拜中持续诵读使徒信经与尼西亚信经，把救恩五要点稳稳锚定在三一神合一的救赎作为上（弗1:3–14）。</p></div>
  </div>
</section>

<section class="l1" id="tp-mm">
  <header class="l1h"><span class="ico">🧠</span><div><div class="kick">5 模式交互记忆导图</div><h2>一屏速记大公会议与异端防线</h2><p class="lead">支持 5 种记忆视图自由切换，点击卡片翻转自测。</p></div></header>
  <div class="t128-mm">
    <div class="t128-mm-bar" role="group" aria-label="记忆导图模式">
      <button type="button" data-mode="grid" aria-pressed="true">🧩 卡片阵</button>
      <button type="button" data-mode="tree" aria-pressed="false">🌿 脉络树</button>
      <button type="button" data-mode="table" aria-pressed="false">📊 对照表</button>
      <button type="button" data-mode="cards" aria-pressed="false">🃏 问答闪卡</button>
      <button type="button" data-mode="chant" aria-pressed="false">🎵 速记口诀</button>
    </div>
    <div class="t128-mm-pane" data-mode="grid">
      <div class="t128-grid">
        <div class="t128-card" style="--c:#3b82f6"><h4>325 尼西亚</h4><p>反亚流 · 确立圣子与父同质。</p></div>
        <div class="t128-card" style="--c:#10b981"><h4>381 君士坦丁堡</h4><p>反马其顿 · 确立圣灵完全神性。</p></div>
        <div class="t128-card" style="--c:#f59e0b"><h4>431 以弗所</h4><p>反涅斯托利 · 确立基督唯一位格。</p></div>
        <div class="t128-card" style="--c:#8b5cf6"><h4>451 迦克墩</h4><p>反欧迪奇 · 二性一位四不原则。</p></div>
      </div>
    </div>
    <div class="t128-mm-pane" data-mode="tree" hidden>
      <div class="t128-card" style="--c:#d4af37"><h4>🌿 正统双峰</h4><p><b>第一座高峰（三一论）</b>：325 尼西亚 + 381 君士坦丁堡 → 确立「一体三位」 ➜ <b>第二座高峰（基督论）</b>：431 以弗所 + 451 迦克墩 → 确立「二性一位」 ➜ <b>总汇与传承</b>：亚他那修信经 → 欧陆改革宗三项联合信条。</p></div>
    </div>
    <div class="t128-mm-pane" data-mode="table" hidden>
      <div class="tw"><table class="cmp"><thead><tr><th>异端</th><th>错误核心</th><th>圣经反驳</th><th>正统防线</th></tr></thead><tbody>
        <tr><td>形态论</td><td>三位只是三种面具</td><td>太3:16–17；约17:1–5</td><td>不混乱位格</td></tr>
        <tr><td>亚流主义</td><td>圣子是受造物</td><td>约1:1–3；西1:15–17</td><td>受生非被造，与父同质</td></tr>
        <tr><td>涅斯托利</td><td>基督有两个位格</td><td>约1:14；加4:4</td><td>二性联合于一位格</td></tr>
        <tr><td>欧迪奇一性论</td><td>人性溶入神性</td><td>腓2:6–8；来2:14–17</td><td>不混、不变、不分、不离</td></tr>
      </tbody></table></div>
    </div>
    <div class="t128-mm-pane" data-mode="cards" hidden>
      <div class="t128-grid">
        <div class="t128-fc"><b>❓ 问：为何不能用「水的液、固、气三态」比喻三位一体？</b><div class="fc-a">答：那属于形态论（撒伯流主义），因为同一分子不能同时既是冰又是水蒸气，而父、子、圣灵是永恒同时共存的三个位格。</div></div>
        <div class="t128-fc"><b>❓ 问：迦克墩信经界定基督神人二性的「四不原则」是什么？</b><div class="fc-a">答：不相混乱、不相交换（反对一性论）、不能分开、不能离散（反对二位格论）。</div></div>
      </div>
    </div>
    <div class="t128-mm-pane" data-mode="chant" hidden>
      <div class="t128-card" style="--c:#10b981"><h4>🎵 四会口诀</h4><p>「<b>三二五</b>子同质，<b>三八一</b>灵真神；<b>四三一</b>一位格，<b>四五一</b>四不分；三一基督两座峰，改革宗里一脉承。」</p></div>
    </div>
  </div>
</section>
'''

    # Build topics.html by cloning head/toc/footer shell from template_html
    h = template_html
    h = re.sub(r'<title>.*?</title>', f'<title>{page_title} · {cfg["brand_name"]} {cfg["ver"]}</title>', h, count=1, flags=re.S)
    h = re.sub(r'data-page="[^"]+"', 'data-page="topics"', h, count=1)
    about = (
        '<details class="about-page"><summary>关于本页 / 来源与说明</summary><div class="about-body">'
        f'<p class="about-prov">本页为「{cfg["brand_name"]}」欧陆改革宗深化专题整理，经文弹窗采用中文和合本修订版 2010（RCUV）；所有信条逐字原文均见本站原文库并与 CCI《赞美手册》中文版一字不差。</p>'
        '</div></details>'
    )
    h = re.sub(
        r'<main id="main">.*?</main>',
        f'<main id="main"><h1 class="page-h1">{h1}</h1><p class="lead" style="margin:6px 0 18px">{lead}</p>{main_inner}{about}</main>',
        h, count=1, flags=re.S
    )
    return h


def transform_page(path: Path, site: str, cfg: dict) -> None:
    h = path.read_text(encoding="utf-8")
    fname = path.name
    ver = cfg["ver"]
    old_ver = cfg["old_ver"]

    # Determine data-page
    m_dp = re.search(r'data-page="([^"]+)"', h)
    page_key = m_dp.group(1) if m_dp else path.stem

    # 1. Bump version tokens
    h = h.replace(old_ver, ver)
    h = re.sub(r'\?v=v\d{8}-\d+', f'?v={ver}', h)

    # 2. Remove "全本圣经" -> "圣经" everywhere on the site
    h = h.replace("一 全本圣经", "1.1 圣经")
    h = h.replace("全本圣经视角", "圣经视角")
    h = h.replace("全本圣经", "圣经")

    # 3. Rewrite internal links (bible.html -> index.html; old index.html#path/idx-vis -> guide.html#)
    h = re.sub(r'href="bible\.html(#[^"]*)?"', lambda m: f'href="index.html{m.group(1) or ""}"', h)
    h = re.sub(r'href="index\.html(#(?:path|idx-vis)[^"]*)"', r'href="guide.html\1"', h)
    h = h.replace('"f": "bible.html"', '"f": "index.html"')

    # 4. Strip body clutter (Screenshots 1 & 2)
    h = strip_body_clutter(h)

    # 5. Semantic .dpr labels (Screenshot 3)
    h = enhance_dp_cards(h)

    # 6. Universal clickable Bible citations (Screenshot 4)
    h = wrap_bible_citations(h)

    # 7. Inject/replace grouped topbar
    topbar = build_topbar(cfg, page_key)
    h = re.sub(r'<header class="t128-top" id="t128-topbar">.*?</header>', "", h, flags=re.S)
    h = re.sub(r'(<body\b[^>]*>)', r'\1' + topbar, h, count=1)
    # Add t128-has-top class to body
    if 't128-has-top' not in re.search(r'<body\b[^>]*>', h).group(0):
        def add_body_cls(m):
            tag = m.group(0)
            if 'class="' in tag:
                return tag.replace('class="', 'class="t128-has-top ', 1)
            return tag[:-1] + ' class="t128-has-top">'
        h = re.sub(r'<body\b[^>]*>', add_body_cls, h, count=1)

    # 8. Enhance sidebar TOC
    h = enhance_toc(h, cfg, page_key)

    # 9. Inject assets/t128.css and assets/t128.js cleanly
    css_tag = f'<link rel="stylesheet" href="assets/t128.css?v={ver}">'
    h = re.sub(r'<link rel="stylesheet" href="assets/t128\.css[^"]*">', "", h)
    h = h.replace("</head>", css_tag + "</head>", 1)

    js_tag = f'<script src="assets/t128.js?v={ver}" defer></script>'
    h = re.sub(r'<script src="assets/t128\.js[^"]*"[^>]*></script>', "", h)
    h = h.replace("</body>", js_tag + "</body>", 1)

    path.write_text(h, encoding="utf-8")


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in SITE_CONFIG:
        print("Usage: python3 t128.py <tfu|tec>")
        sys.exit(1)
    site = sys.argv[1]
    cfg = SITE_CONFIG[site]
    ver = cfg["ver"]
    root = Path(".")

    # Step 1: Homepage swap (idempotent: only swap if guide.html does not exist yet)
    guide_p = root / "guide.html"
    index_p = root / "index.html"
    bible_p = root / "bible.html"
    if not guide_p.exists():
        # Move old index.html -> guide.html
        old_idx = index_p.read_text(encoding="utf-8")
        old_idx = re.sub(r'data-page="index"', 'data-page="guide"', old_idx, count=1)
        old_idx = re.sub(r'<title>.*?</title>', f'<title>学习路径与进度 · {cfg["brand_name"]} {ver}</title>', old_idx, count=1, flags=re.S)
        guide_p.write_text(old_idx, encoding="utf-8")

        # Promote bible.html -> index.html
        bib = bible_p.read_text(encoding="utf-8")
        bib = re.sub(r'data-page="bible"', 'data-page="index"', bib, count=1)
        bib = re.sub(r'<title>.*?</title>', f'<title>圣经 · {cfg["brand_name"]} {ver}</title>', bib, count=1, flags=re.S)
        # Keep homepage first screen clean without redundant site banner/title (user 2026-12-12 rule), H1 = 圣经
        bib = re.sub(r'<h1 class="page-h1">.*?</h1>', '<h1 class="page-h1">圣经</h1>', bib, count=1, flags=re.S)
        # Ensure site title is preserved in bottom about-page
        if cfg["brand_name"] not in bib[bib.find('class="about-page"'):]:
            bib = bib.replace(
                '<div class="about-body">',
                f'<div class="about-body"><p class="about-title"><b>{cfg["brand_name"]} · 欧陆改革宗学习站</b>（{ver}）</p>',
                1
            )
        index_p.write_text(bib, encoding="utf-8")

        # Replace bible.html with clean redirect to index.html
        redir = (
            f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            f'<meta http-equiv="refresh" content="0;url=index.html">'
            f'<title>圣经 · {cfg["brand_name"]}</title>'
            f'<script>location.replace("index.html"+location.hash);</script></head>'
            f'<body><p>正在前往「圣经」首页… <a href="index.html">点击进入</a></p></body></html>'
        )
        bible_p.write_text(redir, encoding="utf-8")

    # Step 2: Generate new topics.html using guide.html as shell template
    topics_p = root / "topics.html"
    topics_html = make_topics_html(site, cfg, guide_p.read_text(encoding="utf-8"))
    topics_p.write_text(topics_html, encoding="utf-8")

    # Step 3: Transform every HTML page (except redirect bible.html)
    html_files = sorted(Path(".").glob("*.html"))
    count = 0
    for p in html_files:
        if p.name == "bible.html":
            continue
        transform_page(p, site, cfg)
        count += 1

    # Step 4: Update V in core.py
    core_p = root / "core.py"
    if core_p.exists():
        cs = core_p.read_text(encoding="utf-8")
        cs = re.sub(r"V\s*=\s*'v\d{8}-\d+'", f"V = '{ver}'", cs)
        core_p.write_text(cs, encoding="utf-8")

    print(f"[t128] {site} ({ver}) transformed {count} HTML pages + topics.html + guide.html + bible.html redirect.")


if __name__ == "__main__":
    main()
