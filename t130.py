#!/usr/bin/env python3
"""t130: Complete overhaul for TFU (v20261230-34) and TEC (v20261230-37)."""
import re
import sys
from pathlib import Path

SITES = {
    "tfu": {
        "root": Path("/workspace/three-forms-of-unity-study-continental-20261017"),
        "ver": "v20261230-34",
        "old_vers": ["v20261228-33", "v20261226-32", "v20261211-31"],
        "site_name": "三项联合信条 · 欧陆改革宗研读",
        "home_source": "hct.html",
        "home_title": "海德堡要理问答 · 信条",
        "home_toc_label": "🏠 首页 · 信条",
        "verbatim_pages": {"index.html", "hct.html", "bct.html", "dtt.html", "childq.html", "creedsx.html"},
        "intro_ids": ["hc-intro", "bc-intro", "dt-intro", "cr-intro"],
        "subbar": [
            ("index.html", "💚 海德堡要理问答 (129问)"),
            ("bct.html", "📜 比利时信条 (37条)"),
            ("dtt.html", "⚖️ 多特信经 (4项)"),
            ("childq.html", "🌱 儿童要理 (130问)"),
            ("creedsx.html", "🕊️ 三大公信经"),
        ],
        "groups": [
            ("①", "📜", "信条", [
                ("1.1", "index.html", "index", "💚", "海德堡要理问答", "52主日·129问·重点记忆版"),
                ("1.2", "bct.html", "bct", "📜", "比利时信条", "37条·完整原文与背诵"),
                ("1.3", "dtt.html", "dtt", "⚖️", "多特信经", "4项·63条目·完整原文"),
                ("1.4", "childq.html", "childq", "🌱", "儿童要理问答", "信仰的基石·130问"),
                ("1.5", "creedsx.html", "creedsx", "🕊️", "三大公教会信经", "使徒·尼西亚·亚他那修"),
            ]),
            ("②", "📖", "圣经", [
                ("2.1", "bible.html", "bible", "📖", "圣经", "救赎史四幕·圣约框架·全卷总览"),
            ]),
            ("③", "🧭", "解读", [
                ("3.1", "hc.html", "hc", "💚", "海德堡深读", "52主日·罪救谢·时间线与地图"),
                ("3.2", "bc.html", "bc", "📜", "比利时深读", "37条七群·德布利故事·11深读卡"),
                ("3.3", "dort.html", "dort", "⚖️", "多特深读", "1618–19·4项·34条反驳·TULIP"),
            ]),
            ("④", "🎓", "讲座", [
                ("4.1", "lec-hc.html", "lec-hc", "🎓", "海德堡 53 讲", "神学院讲座全文·7卷分读"),
                ("4.2", "lec-bc.html", "lec-bc", "🎓", "比利时信条释义", "鲍曼释义全文·6卷分读"),
                ("4.3", "lec-dort.html", "lec-dort", "🎓", "多特《靠主夸口》", "范·德尔登全文·6卷分读"),
            ]),
            ("⑤", "🔀", "对照", [
                ("5.1", "compare.html", "compare", "🔀", "三份文件比较与签署", "对照·签署书·参考互证"),
                ("5.2", "westminster.html", "westminster", "⛪", "威斯敏斯特对照", "WCF/WLC/WSC十五主题对读"),
            ]),
            ("⑥", "💎", "专题", [
                ("6.1", "sot.html", "sot", "✝️", "救恩教义专题", "五个唯独·TULIP·律法·救恩次序"),
                ("6.2", "topics.html", "topics", "💎", "欧陆改革宗深化专题", "圣约·律法三用·教会圣礼·救赎次序"),
                ("6.3", "memory.html", "memory", "🧠", "记忆地图与自测", "口诀·5模导图·翻卡·52周计划"),
            ]),
            ("⑦", "🗂️", "指南", [
                ("7.1", "guide.html", "guide", "🧭", "学习路径与进度", "学习进度环·视觉工具总览"),
                ("7.2", "sources.html", "sources", "🗂️", "来源与版本说明", "原文核对·参考书目·版本历史"),
            ]),
        ],
    },
    "tec": {
        "root": Path("/workspace/three-ecumenical-creeds-study-continental-20261014"),
        "ver": "v20261230-37",
        "old_vers": ["v20261228-36", "v20261226-35", "v20261211-34"],
        "site_name": "三大公教会信经 · 欧陆改革宗研读",
        "home_source": "creeds.html",
        "home_title": "三大公教会信经 · 信经",
        "home_toc_label": "🏠 首页 · 信经",
        "verbatim_pages": {"index.html", "creeds.html", "hc.html", "bc.html", "dort.html"},
        "intro_ids": ["cr-intro", "hc-intro", "bc-intro", "dt-intro"],
        "subbar": [
            ("#cr-ap", "🕊️ 使徒信经 (12条)"),
            ("#cr-ni", "👑 尼西亚信经 (13节)"),
            ("#cr-at", "🛡️ 亚他那修信经 (44句)"),
        ],
        "groups": [
            ("①", "🕊️", "信经", [
                ("1.1", "index.html", "index", "🕊️", "三大公教会信经", "使徒·尼西亚·亚他那修全文与背诵"),
            ]),
            ("②", "📖", "圣经", [
                ("2.1", "bible.html", "bible", "📖", "圣经", "救赎史主线·三一启示·大公信经根基"),
            ]),
            ("③", "🧭", "解读", [
                ("3.1", "apostles.html", "apostles", "🕊️", "使徒信经深读", "12条·罗马洗礼信经·逐句精读"),
                ("3.2", "nicene.html", "nicene", "👑", "尼西亚信经深读", "325/381·同质论·圣灵神性"),
                ("3.3", "athanasian.html", "athanasian", "🛡️", "亚他那修信经深读", "44句·三一与基督二性双峰"),
            ]),
            ("④", "🔀", "对照", [
                ("4.1", "compare.html", "compare", "🔀", "三信经深度对比", "历史处境·异端防线·敬拜使用"),
                ("4.2", "westminster.html", "westminster", "⛪", "威斯敏斯特对照", "WCF/WLC/WSC与三信经互证"),
                ("4.3", "hc.html", "hc", "💚", "海德堡要理问答", "52主日·129问·重点记忆版"),
                ("4.4", "bc.html", "bc", "📜", "比利时信条", "37条·完整原文"),
                ("4.5", "dort.html", "dort", "⚖️", "多特信经", "4项·63条目·完整原文"),
            ]),
            ("⑤", "💎", "专题", [
                ("5.1", "topics.html", "topics", "💎", "三一与基督论专题", "大公会议谱系·异端辨析·改革宗传承"),
                ("5.2", "memory.html", "memory", "🧠", "记忆地图与自测", "口诀·5模导图·翻卡·12周计划"),
            ]),
            ("⑥", "🗂️", "指南", [
                ("6.1", "guide.html", "guide", "🧭", "学习路径与进度", "学习进度环·视觉工具总览"),
                ("6.2", "sources.html", "sources", "🗂️", "来源与版本说明", "原文核对·参考书目·版本历史"),
            ]),
        ],
    },
}

THEMES = [
    ("starry", "#070d22", "星", "深夜星空"),
    ("dawn", "#f7f1e6", "晨", "晨光暖白"),
    ("jade", "#03201e", "青", "青绿山水"),
    ("grape", "#140a26", "葡", "葡萄紫韵"),
    ("sakura", "#fbf1f4", "樱", "樱花粉"),
    ("ocean", "#031a2e", "海", "深海蓝"),
    ("amber", "#1c1108", "琥", "秋叶琥珀"),
    ("cloud", "#f4f5f7", "云", "云端灰白"),
    ("eye", "#e6f0df", "护", "护眼绿"),
    ("inkjade", "#0b1110", "玉", "墨玉"),
    ("navy", "#0a1020", "蓝", "午夜藏蓝金"),
    ("court", "#f3ead8", "宫", "宫廷纸本"),
    ("celadon", "#e8f0ea", "瓷", "青瓷"),
    ("wisteria", "#efeaf4", "藤", "紫藤晨雾"),
    ("charcoal", "#161314", "炭", "炭灰玫瑰金"),
    ("graphite", "#0f1011", "墨", "墨灰"),
    ("lights", "#000000", "夜", "夜幕"),
    ("dim", "#15202b", "暗", "暗蓝灰"),
    ("paper", "#f0f2f5", "雅", "雅白"),
    ("warm", "#fbfbfa", "纸", "素纸"),
    ("mono", "#ffffff", "净", "素净"),
]

HL_RULES = [
    ("hl-core", [
        "身体和灵魂都不属于我自己", "属于我信实的救主耶稣基督", "完全偿还了我一切的罪债",
        "叫万事互相效力，使我得救", "确保我得到永生", "甘心乐意地为他而活",
        "唯一的安慰", "三件事", "唯有", "唯独因着恩典", "唯独藉着信心", "唯独基督",
        "我信上帝，全能的父，创造天地的主", "我信我主耶稣基督，上帝的独生子",
        "我信独一上帝，全能的父", "与父原为一", "与父同质", "三位一体",
        "大公教会", "圣徒相通", "罪得赦免", "身体复活", "永生",
        "真信心", "在神面前称义", "唯独圣经", "绝对无误", "永恒的定旨",
        "不可抗拒的恩典", "圣徒的坚忍", "全然败坏", "无条件的拣选", "限定的代赎",
    ]),
    ("hl-christ", [
        "救主耶稣基督", "耶稣基督", "我主耶稣基督", "上帝的独生子", "神的独生子",
        "神圣的圣灵", "圣灵", "天父", "圣父", "圣子", "中保", "宝血",
        "十字架", "从死里复活", "复活", "升天", "真神", "真人", "恩约",
        "全能的父", "创造天地", "受难", "受死", "埋葬", "宝座",
    ]),
    ("hl-logic", [
        "第一，", "第二，", "第三，", "第四，", "第一", "第二", "第三",
        "首先", "其次", "最后", "不仅", "而且", "因为", "所以", "故此",
        "然而", "但是", "虽然", "既然", "若没有", "的确", "必须",
        "唯一", "唯独", "全然", "完全", "永远",
    ]),
    ("hl-key", [
        "罪恶和愁苦", "魔鬼一切的权势", "罪债", "救赎", "拯救", "感恩",
        "十诫", "律法", "福音", "圣礼", "洗礼", "圣餐", "主祷文", "祷告",
        "称义", "成圣", "重生", "悔改", "顺服", "公义", "怜悯", "拣选",
        "弃绝", "信心", "圣经", "正典", "权威", "真教会", "教会", "荣耀",
        "审判", "永罚", "永福", "良心", "盼望", "爱心",
    ]),
]

ALL_HL_TERMS = []
TERM_TO_CLS = {}
for cls, terms in HL_RULES:
    for t in terms:
        if t not in TERM_TO_CLS:
            TERM_TO_CLS[t] = cls
            ALL_HL_TERMS.append(t)
ALL_HL_TERMS.sort(key=len, reverse=True)
HL_RE = re.compile("|".join(re.escape(t) for t in ALL_HL_TERMS))


def highlight_html_fragment(frag: str) -> str:
    frag = re.sub(r'<span class="hl-(?:core|christ|logic|key)">(.*?)</span>', r'\1', frag)
    tokens = re.split(r'(<[^>]+>)', frag)
    out = []
    skip_depth = 0
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith('<'):
            low = tok.lower()
            if re.match(r'^<(sup|a|button|script|style)\b', low) or ('class="bvr"' in low or "class='bvr'" in low) or 'class="sr-qa"' in low or 'class="qnum"' in low:
                if not tok.endswith('/>'):
                    skip_depth += 1
            elif re.match(r'^</(sup|a|button|script|style|span)\b', low):
                if skip_depth > 0:
                    skip_depth -= 1
            out.append(tok)
        else:
            if skip_depth > 0:
                out.append(tok)
            else:
                out.append(HL_RE.sub(lambda m: f'<span class="{TERM_TO_CLS[m.group(0)]}">{m.group(0)}</span>', tok))
    return "".join(out)


def build_topbar(cfg, fname: str) -> str:
    page_stem = fname[:-5]
    nav_parts = []
    for gnum, gico, gname, items in cfg["groups"]:
        group_active = False
        dd_items = []
        for pnum, href, stem, pico, pname, pdesc in items:
            is_cur = (href == fname)
            if fname == "hct.html" and href == "index.html" and cfg["home_source"] == "hct.html":
                is_cur = True
            if fname == "creeds.html" and href == "index.html" and cfg["home_source"] == "creeds.html":
                is_cur = True
            if page_stem.startswith("lec-") and href.startswith("lec-"):
                if page_stem.startswith(href[:-5]):
                    is_cur = True
            if page_stem.startswith("sot-") and href == "sot.html":
                is_cur = True
            if is_cur:
                group_active = True
            cls = "on" if is_cur else ""
            dd_items.append(
                f'<a href="{href}" class="{cls}"><span class="pn">{pnum}</span>'
                f'<span class="pt">{pico} {pname}</span><small>{pdesc}</small></a>'
            )
        gcls = "t128-ng on" if group_active else "t128-ng"
        nav_parts.append(
            f'<div class="{gcls}">'
            f'<button type="button" class="t128-ngb" aria-haspopup="true" aria-expanded="false">'
            f'<span class="gn">{gnum}</span><span class="gi">{gico}</span>{gname}<i>▾</i></button>'
            f'<div class="t128-ndd" role="menu"><b class="t128-ndh">{gnum} {gname}</b>{"".join(dd_items)}</div>'
            f'</div>'
        )
    return (
        '<header class="t128-top" id="t128-topbar">'
        '<button type="button" class="t128-ibtn" id="t128-tocBtn" title="目录 显示/隐藏" aria-label="目录" aria-expanded="false">☰</button>'
        f'<nav class="t128-nav" aria-label="全站分组导航">{"".join(nav_parts)}</nav>'
        '<div class="t128-top-r">'
        '<button type="button" class="t128-ibtn" id="t128-thBtn" title="选择主题配色" aria-label="选择主题配色" aria-haspopup="true">🎨</button>'
        '</div></header>'
    )


def build_nvpop() -> str:
    theme_btns = "".join(
        f'<button type="button" role="menuitemradio" data-theme-set="{k}" style="--sw:{sw}"><i>{ic}</i>{lb}</button>'
        for k, sw, ic, lb in THEMES
    )
    return (
        '<div class="nvlaunch-pop" id="nvpop" role="group" aria-label="快捷操作">'
        '<div id="navc">'
        '<div class="nv-l" id="nvl">'
        '<button type="button" data-nv="toc" id="nv-toc-btn" aria-label="显示或隐藏目录" title="目录"><span>☰</span><b>目录</b></button>'
        '<button type="button" data-nv="studyhl" id="nv-hl-btn" aria-pressed="true" aria-label="重点笔记显隐" title="重点笔记"><span>✨</span><b>重点开</b></button>'
        '<div class="nv-dock"><div id="thm">'
        '<button id="thmb" class="fab2" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="thmm" title="切换主题配色" aria-label="切换主题配色"><span>🎨</span><b>主题</b></button>'
        f'<div id="thmm" role="menu" aria-label="主题配色">{theme_btns}</div>'
        '</div></div>'
        '<a href="index.html" aria-label="回到首页" title="首页"><span>🏠</span><b>首页</b></a>'
        '<a href="#top" data-nv="top" aria-label="回到页面顶部" title="顶部"><span>⤒</span><b>顶部</b></a>'
        '<a href="#bot" data-nv="bot" aria-label="到页面底部" title="底部"><span>⤓</span><b>底部</b></a>'
        '<button type="button" data-nv="back" aria-label="后退" title="后退"><span>←</span><b>后退</b></button>'
        '<button type="button" data-nv="fwd" aria-label="前进" title="前进"><span>→</span><b>前进</b></button>'
        '</div></div></div>'
    )


def extract_balanced_section(html_str: str, sec_id: str):
    m = re.search(rf'<section\b[^>]*\bid="{re.escape(sec_id)}"[^>]*>', html_str)
    if not m:
        return None
    start = m.start()
    pos = m.end()
    depth = 1
    for tm in re.finditer(r'</?section\b[^>]*>', html_str[pos:]):
        tag = tm.group(0)
        if tag.startswith('</'):
            depth -= 1
            if depth == 0:
                end = pos + tm.end()
                return (start, end, html_str[start:end])
        else:
            depth += 1
    return None


def move_intro_to_bottom(html_str: str, intro_ids: list) -> str:
    for iid in intro_ids:
        found = extract_balanced_section(html_str, iid)
        if not found:
            continue
        start, end, block = found
        without = html_str[:start] + html_str[end:]
        ins_m = re.search(r'</section>\s*(?=<footer|<div class="about-page"|</main>)', without)
        if not ins_m:
            ins_m = re.search(r'</main>', without)
        if ins_m:
            idx = ins_m.start()
            html_str = without[:idx] + block + without[idx:]
    return html_str


def strip_inline_source_markers(html_str: str, fname: str) -> str:
    if fname == "sources.html":
        return html_str
    split_m = re.search(r'(<footer\b[^>]*>[\s\S]*$)', html_str)
    if split_m:
        body_part = html_str[:split_m.start()]
        foot_part = html_str[split_m.start():]
    else:
        body_part = html_str
        foot_part = ""

    patterns = [
        r'（CCI\s*原文[^）]*）',
        r'\(CCI\s*原文[^)]*\)',
        r'（CCI\s*逐字[^）]*）',
        r'\(CCI\s*逐字[^)]*\)',
        r'（CCI\s*2015[^）]*）',
        r'（CCI\s*中文[^）]*）',
        r'（CCI\s*导言[^）]*）',
        r'（逐字原文[^）]*）',
        r'（本站整理[^）]*）',
        r'（原文逐字[^）]*）',
        r'·\s*CCI\s*逐字',
        r'·\s*CCI\s*原文',
    ]
    for pat in patterns:
        body_part = re.sub(pat, '', body_part)
    return body_part + foot_part


def clean_verbatim_page(html_str: str, cfg: dict, fname: str) -> str:
    html_str = move_intro_to_bottom(html_str, cfg["intro_ids"])
    html_str = re.sub(r'<span class="qa-badge[^"]*"[^>]*>[QA]</span>', '', html_str)
    html_str = re.sub(r'<span class="n3?">\d+(?:\.\d+)*</span>', '', html_str)
    html_str = re.sub(
        r'(<h1 class="page-h1">)(?:[一二三四五六七八九十]+|\d+)[、.\s]+',
        r'\1',
        html_str,
    )
    html_str = re.sub(
        r'(<h2>(?:<span class="te"[^>]*>[^<]*</span>)?)(?:[一二三四五六七八九十]+|\d+)[、.\s]+',
        r'\1',
        html_str,
    )

    html_str = re.sub(r'<div class="t130-subbar"[\s\S]*?</div>', '', html_str)
    html_str = re.sub(r'<div class="t130-hlbar"[\s\S]*?</div>', '', html_str)

    # For TEC non-creeds verbatim pages (hc/bc/dort), link back to creeds/index cleanly
    if cfg["home_source"] == "creeds.html" and fname not in ("index.html", "creeds.html"):
        sub_items = [
            ("index.html", "🕊️ 三大公教会信经"),
            ("hc.html", "💚 海德堡要理问答"),
            ("bc.html", "📜 比利时信条"),
            ("dort.html", "⚖️ 多特信经"),
        ]
    else:
        sub_items = cfg["subbar"]

    sub_links = []
    for href, label in sub_items:
        is_on = (href == fname) or (fname == "hct.html" and href == "index.html") or (fname in ("index.html", "creeds.html") and href == "#cr-ap")
        sub_links.append(f'<a href="{href}" class="{"on" if is_on else ""}">{label}</a>')
    subbar_html = f'<div class="t130-subbar" role="navigation" aria-label="核心原文快速切换">{"".join(sub_links)}</div>'

    hlbar_html = (
        '<div class="t130-hlbar" role="region" aria-label="重点笔记控制">'
        '<button type="button" class="t130-hl-btn" data-studyhl-toggle aria-pressed="true">✨ 重点笔记：已开启</button>'
        '<span class="t130-hl-leg">'
        '<i class="hl-core">核心主旨</i>'
        '<i class="hl-christ">基督与三一</i>'
        '<i class="hl-logic">逻辑骨架</i>'
        '<i class="hl-key">关键教义</i>'
        '</span></div>'
    )

    html_str = re.sub(
        r'(<header class="l1h[^>]*>[\s\S]*?</header>)',
        r'\1' + subbar_html + hlbar_html,
        html_str,
        count=1,
    )

    html_str = re.sub(
        r'(<span class="qa-text">)([\s\S]*?)(</span>)',
        lambda m: m.group(1) + highlight_html_fragment(m.group(2)) + m.group(3),
        html_str,
    )
    html_str = re.sub(
        r'(<p class="(?:ex|rc-t|cq-q|cq-a)[^"]*">)([\s\S]*?)(</p>)',
        lambda m: m.group(1) + highlight_html_fragment(m.group(2)) + m.group(3),
        html_str,
    )
    return html_str


def update_toc_html(html_str: str, cfg: dict, fname: str) -> str:
    m = re.search(r'<nav id="toc"[^>]*>[\s\S]*?</nav>', html_str)
    if not m:
        return html_str
    toc = m.group(0)

    if 'id="t130-tocClose"' not in toc:
        toc = re.sub(
            r'(<div class="tochead">[\s\S]*?)(</div>)',
            r'\1<button type="button" class="t130-toc-close" id="t130-tocClose" aria-label="关闭目录" title="关闭目录">✕ 关闭</button>\2',
            toc,
            count=1,
        )

    toc = re.sub(
        r'(<a class="tochome" href="index\.html">)[\s\S]*?(</a>)',
        rf'\1{cfg["home_toc_label"]}\2',
        toc,
        count=1,
    )

    toc = re.sub(r'href="index\.html(#[^"]*)?"([^>]*>[^<]*圣经)', r'href="bible.html\1"\2', toc)

    for vp in ("hct.html", "bct.html", "dtt.html", "creeds.html", "creedsx.html", "childq.html", "hc.html", "bc.html", "dort.html"):
        toc = re.sub(
            rf'(href="{re.escape(vp)}#[^"]*"[^>]*>)\d+(?:\.\d+)+\s+',
            r'\1',
            toc,
        )

    for iid in cfg["intro_ids"]:
        im = re.search(rf'<li class="t2"><a href="[^"]*#{re.escape(iid)}"[^>]*>[^<]*</a></li>', toc)
        if im:
            item_html = im.group(0)
            after = toc[im.end():]
            ol_close = after.find('</ol>')
            if ol_close > 0:
                toc = toc[:im.start()] + after[:ol_close] + item_html + after[ol_close:]

    return html_str[:m.start()] + toc + html_str[m.end():]


def process_site(key: str):
    cfg = SITES[key]
    root: Path = cfg["root"]
    ver = cfg["ver"]
    print(f"=== Processing {key.upper()} ({ver}) at {root} ===")

    idx_path = root / "index.html"
    bib_path = root / "bible.html"
    home_src = root / cfg["home_source"]

    if bib_path.stat().st_size < 5000:
        bib_html = idx_path.read_text(encoding="utf-8")
        bib_html = re.sub(r'data-page="index"', 'data-page="bible"', bib_html)
        bib_html = re.sub(r'<title>[^<]*</title>', '<title>圣经</title>', bib_html, count=1)
        bib_path.write_text(bib_html, encoding="utf-8")
        print(f"  Moved old index.html -> bible.html ({len(bib_html)} bytes)")

    home_html = home_src.read_text(encoding="utf-8")
    home_html = re.sub(r'data-page="[^"]+"', 'data-page="index"', home_html, count=1)
    home_html = re.sub(r'<title>[^<]*</title>', f'<title>{cfg["home_title"]}</title>', home_html, count=1)
    idx_path.write_text(home_html, encoding="utf-8")
    print(f"  Set index.html <- {cfg['home_source']} ({len(home_html)} bytes)")

    html_files = sorted(root.glob("*.html"))
    for path in html_files:
        fname = path.name
        h = path.read_text(encoding="utf-8")

        for ov in cfg["old_vers"]:
            h = h.replace(f"?v={ov}", f"?v={ver}")
        h = re.sub(r'(<title>[^<]*?)\s*(?:·\s*(?:三项联合信条|三大公教会信经|三大普世信经|欧陆改革宗深读|欧陆改革宗研读))*\s*v20\d{6}-\d+(</title>)', r'\1\2', h)
        h = re.sub(r'(<title>[^<]*?)\s+v20\d{6}-\d+(</title>)', r'\1\2', h)

        h = re.sub(r'<link rel="stylesheet" href="assets/t130\.css[^"]*">', '', h)
        h = re.sub(r'<script src="assets/t130\.js[^"]*"[^>]*></script>', '', h)
        h = h.replace('</head>', f'<link rel="stylesheet" href="assets/t130.css?v={ver}"></head>', 1)
        h = h.replace('</body>', f'<script src="assets/t130.js?v={ver}" defer></script></body>', 1)

        h = re.sub(r'<header class="t128-top" id="t128-topbar">[\s\S]*?</header>', '', h)
        topbar = build_topbar(cfg, fname)
        h = re.sub(r'(<nav id="toc"[^>]*>[\s\S]*?</nav>)', lambda m: m.group(1) + topbar, h, count=1)

        h = re.sub(r'(t128-has-top(?:\s+t128-has-top)+)', 't128-has-top', h)
        if not re.search(r'<body[^>]*t128-has-top', h):
            h = re.sub(r'<body([^>]*)class="([^"]*)"', r'<body\1class="\2 t128-has-top"', h, count=1)

        nvpop_new = build_nvpop()
        h = re.sub(
            r'<div class="nvlaunch-pop" id="nvpop"[\s\S]*?</div>\s*(?=</details>)',
            nvpop_new,
            h,
            count=1,
        )

        if fname == "topics.html" and 'id="bot"' not in h:
            h = re.sub(r'<footer\b', '<footer id="bot"', h, count=1)
            if 'id="bot"' not in h:
                h = h.replace('</main>', '<div id="bot"></div></main>', 1)

        h = update_toc_html(h, cfg, fname)
        h = re.sub(r'href="index\.html(#(?:bi-|bible-|bible\b)[^"]*)"', r'href="bible.html\1"', h)
        h = re.sub(r'href="index\.html(#[^"]*)?"([^>]*>(?:<[^>]+>)*\s*(?:1\.1\s*)?(?:📖\s*)?圣经)', r'href="bible.html\1"\2', h)
        h = re.sub(r'href="index\.html(#bible[^"]*|#bi-[^"]*)"', r'href="bible.html\1"', h)
        h = strip_inline_source_markers(h, fname)

        if fname in cfg["verbatim_pages"]:
            h = clean_verbatim_page(h, cfg, fname)

        if fname == "sources.html":
            h = re.sub(r'<div class="t130-ver-card"[\s\S]*?</div>\s*', '', h)
            ver_card = (
                f'<div class="t130-ver-card card" style="margin:12px 0;padding:14px 16px;border-left:4px solid var(--gold,#d4af37)">'
                f'<strong>📌 站点与版本说明</strong><br>'
                f'本站主题：<b>{cfg["site_name"]}</b>　｜　当前版本：<code>{ver}</code><br>'
                f'核心信条与信经逐字原文均核对自 CCI（ccifellowship.org），圣经弹窗经文采用中文和合本修订版 2010（RCUV 2010）。'
                f'</div>'
            )
            h = re.sub(r'(<header class="l1h[^>]*>[\s\S]*?</header>)', r'\1' + ver_card, h, count=1)

        for ov in cfg["old_vers"]:
            h = h.replace(ov, ver)

        path.write_text(h, encoding="utf-8")

    print(f"  Updated {len(html_files)} HTML pages in {key.upper()}.")


if __name__ == "__main__":
    targets = sys.argv[1:] or ["tfu", "tec"]
    for t in targets:
        process_site(t)
