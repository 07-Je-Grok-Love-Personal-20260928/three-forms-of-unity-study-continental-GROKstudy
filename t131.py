#!/usr/bin/env python3
"""t131: Synchronize all TOC/page numbering, remove TOC checkmarks, icon-only 2-dot TOC,
top-right SVG theme+highlight popover, remove childq Q/A & HC tags, expand bible.html to 4 H2s,
remove double bullets, and extend refined highlights across all pages."""
import re
import sys
from pathlib import Path

SVG_THEME_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="12" cy="12" r="9"/>'
    '<path d="M12 3a9 9 0 0 0 0 18z" fill="currentColor" opacity="0.22"/>'
    '<circle cx="9.2" cy="9.5" r="1.1" fill="currentColor" stroke="none"/>'
    '<circle cx="14.8" cy="9.5" r="1.1" fill="currentColor" stroke="none"/>'
    '<circle cx="15.2" cy="14.2" r="1.1" fill="currentColor" stroke="none"/>'
    '</svg>'
)

SITES = {
    "tfu": {
        "root": Path("/workspace/three-forms-of-unity-study-continental-20261017"),
        "ver": "v20261231-35",
        "old_vers": ["v20261230-34", "v20261228-33", "v20261226-32"],
        "site_name": "三项联合信条 · 欧陆改革宗研读",
        "creed_word": "三项联合信条",
        "page_titles": {
            "index.html": ("1.1 海德堡要理问答", "💚"),
            "hct.html": ("1.1 海德堡要理问答", "💚"),
            "bct.html": ("1.2 比利时信条", "📜"),
            "dtt.html": ("1.3 多特信经", "⚖️"),
            "childq.html": ("1.4 儿童要理问答", "🌱"),
            "creedsx.html": ("1.5 三大公教会信经", "🕊️"),
            "bible.html": ("2.1 圣经", "📖"),
            "hc.html": ("3.1 海德堡深读", "💚"),
            "bc.html": ("3.2 比利时深读", "📜"),
            "dort.html": ("3.3 多特深读", "⚖️"),
            "lec-hc.html": ("4.1 海德堡讲座", "🎓"),
            "lec-dort.html": ("4.2 多特信经学习", "🎓"),
            "lec-bc.html": ("4.3 比利时信条释义", "🎓"),
            "compare.html": ("5.1 比较与签署", "🔀"),
            "westminster.html": ("5.2 威斯敏斯特对照", "⛪"),
            "sot.html": ("6.1 救恩教义专题", "✝️"),
            "topics.html": ("6.2 欧陆改革宗深化专题", "💎"),
            "memory.html": ("6.3 记忆地图与自测", "🧠"),
            "guide.html": ("7.1 学习路径与进度", "🧭"),
            "sources.html": ("7.2 来源与版本说明", "🗂️"),
        },
        "toc_order": [
            ("hct", "index.html#hct", "💚", "1.1 海德堡要理问答"),
            ("bct", "bct.html#bct", "📜", "1.2 比利时信条"),
            ("dtt", "dtt.html#dtt", "⚖️", "1.3 多特信经"),
            ("childq", "childq.html#childq", "🌱", "1.4 儿童要理问答"),
            ("creedsx", "creedsx.html#creedsx", "🕊️", "1.5 三大公教会信经"),
            ("bible", "bible.html#bible", "📖", "2.1 圣经"),
            ("hc", "hc.html#hc", "💚", "3.1 海德堡深读"),
            ("bc", "bc.html#bc", "📜", "3.2 比利时深读"),
            ("dort", "dort.html#dort", "⚖️", "3.3 多特深读"),
            ("lec-hc", "lec-hc.html#lec-hc", "🎓", "4.1 海德堡讲座"),
            ("lec-dort", "lec-dort.html#lec-dort", "🎓", "4.2 多特信经学习"),
            ("lec-bc", "lec-bc.html#lec-bc", "🎓", "4.3 比利时信条释义"),
            ("compare", "compare.html#compare", "🔀", "5.1 比较与签署"),
            ("westminster", "westminster.html#westminster", "⛪", "5.2 威斯敏斯特对照"),
            ("sot", "sot.html#sot", "✝️", "6.1 救恩教义专题"),
            ("topics", "topics.html#tp-cov", "💎", "6.2 欧陆改革宗深化专题"),
            ("memory", "memory.html#memory", "🧠", "6.3 记忆地图与自测"),
            ("guide", "guide.html", "🧭", "7.1 学习路径与进度"),
            ("sources", "sources.html#sources", "🗂️", "7.2 来源与版本说明"),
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
                ("2.1", "bible.html#bi-redemption", "bible", "🌍", "救赎历史主线", "创造·堕落·救赎·成全四幕剧"),
                ("2.2", "bible.html#bi-unity", "bible", "✝️", "旧约与新约的合一", "应许与成全·基督为中心"),
                ("2.3", "bible.html#bi-sola", "bible", "📜", "圣经与信条的关系", "唯独圣经·最高权威与次要规范"),
                ("2.4", "bible.html#bi-index", "bible", "🗂️", "核心经卷与教义索引", "改革宗核心经文对照查考"),
            ]),
            ("③", "🧭", "解读", [
                ("3.1", "hc.html", "hc", "💚", "海德堡深读", "52主日·罪救谢·时间线与地图"),
                ("3.2", "bc.html", "bc", "📜", "比利时深读", "37条七群·德布利故事·11深读卡"),
                ("3.3", "dort.html", "dort", "⚖️", "多特深读", "1618–19·4项·34条反驳·TULIP"),
            ]),
            ("④", "🎓", "讲座", [
                ("4.1", "lec-hc.html", "lec-hc", "🎓", "海德堡 53 讲", "神学院讲座全文·7卷分读"),
                ("4.2", "lec-dort.html", "lec-dort", "🎓", "多特《靠主夸口》", "范·德尔登全文·6卷分读"),
                ("4.3", "lec-bc.html", "lec-bc", "🎓", "比利时信条释义", "鲍曼释义全文·6卷分读"),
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
        "ver": "v20261231-38",
        "old_vers": ["v20261230-37", "v20261228-36", "v20261226-35"],
        "site_name": "三大公教会信经 · 欧陆改革宗研读",
        "creed_word": "三大公教会信经",
        "page_titles": {
            "index.html": ("1.1 三大公教会信经", "🕊️"),
            "creeds.html": ("1.1 三大公教会信经", "🕊️"),
            "bible.html": ("2.1 圣经", "📖"),
            "apostles.html": ("3.1 使徒信经深读", "🕊️"),
            "nicene.html": ("3.2 尼西亚信经深读", "👑"),
            "athanasian.html": ("3.3 亚他那修信经深读", "🛡️"),
            "compare.html": ("4.1 三大信经深度对比", "🔀"),
            "westminster.html": ("4.2 威斯敏斯特对照", "⛪"),
            "hc.html": ("4.3 海德堡要理问答", "💚"),
            "bc.html": ("4.4 比利时信条", "📜"),
            "dort.html": ("4.5 多特信经", "⚖️"),
            "topics.html": ("5.1 三一与基督论专题", "💎"),
            "memory.html": ("5.2 记忆地图与自测", "🧠"),
            "guide.html": ("6.1 学习路径与进度", "🧭"),
            "sources.html": ("6.2 来源与版本说明", "🗂️"),
        },
        "toc_order": [
            ("creeds", "index.html#creeds", "🕊️", "1.1 三大公教会信经"),
            ("bible", "bible.html#bible", "📖", "2.1 圣经"),
            ("apostles", "apostles.html#apostles", "🕊️", "3.1 使徒信经深读"),
            ("nicene", "nicene.html#nicene", "👑", "3.2 尼西亚信经深读"),
            ("athanasian", "athanasian.html#athanasian", "🛡️", "3.3 亚他那修信经深读"),
            ("compare", "compare.html#compare", "🔀", "4.1 三大信经深度对比"),
            ("westminster", "westminster.html#westminster", "⛪", "4.2 威斯敏斯特对照"),
            ("hc", "hc.html#hc", "💚", "4.3 海德堡要理问答"),
            ("bc", "bc.html#bc", "📜", "4.4 比利时信条"),
            ("dort", "dort.html#dort", "⚖️", "4.5 多特信经"),
            ("topics", "topics.html#tp-councils", "💎", "5.1 三一与基督论专题"),
            ("memory", "memory.html#memory", "🧠", "5.2 记忆地图与自测"),
            ("guide", "guide.html", "🧭", "6.1 学习路径与进度"),
            ("sources", "sources.html#sources", "🗂️", "6.2 来源与版本说明"),
        ],
        "groups": [
            ("①", "🕊️", "信经", [
                ("1.1", "index.html", "index", "🕊️", "三大公教会信经", "使徒·尼西亚·亚他那修全文与背诵"),
            ]),
            ("②", "📖", "圣经", [
                ("2.1", "bible.html#bi-redemption", "bible", "🌍", "救赎历史主线", "创造·堕落·救赎·成全四幕剧"),
                ("2.2", "bible.html#bi-unity", "bible", "✝️", "旧约与新约的合一", "应许与成全·基督为中心"),
                ("2.3", "bible.html#bi-sola", "bible", "📜", "圣经与信经的关系", "唯独圣经·最高权威与次要规范"),
                ("2.4", "bible.html#bi-index", "bible", "🗂️", "核心经卷与教义索引", "三一与基督论核心经文查考"),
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
    ("starry", "#080f26", "星", "深夜星空"),
    ("dawn", "#f9f4eb", "晨", "晨光暖白"),
    ("jade", "#03201e", "青", "青绿山水"),
    ("grape", "#140a26", "葡", "葡萄紫韵"),
    ("sakura", "#fbf1f4", "樱", "樱花粉"),
    ("ocean", "#031a2e", "海", "深海蓝"),
    ("amber", "#1c1108", "琥", "秋叶琥珀"),
    ("cloud", "#f4f5f7", "云", "云端灰白"),
    ("eye", "#eaf3e5", "护", "护眼绿"),
    ("inkjade", "#0b1110", "玉", "墨玉"),
    ("navy", "#0a1020", "蓝", "午夜藏蓝金"),
    ("court", "#f3ead8", "宫", "宫廷纸本"),
    ("celadon", "#e8f0ea", "瓷", "青瓷"),
    ("wisteria", "#efeaf4", "藤", "紫藤晨雾"),
    ("charcoal", "#161314", "炭", "炭灰玫瑰金"),
    ("graphite", "#0f1011", "墨", "墨灰"),
    ("lights", "#000000", "夜", "夜幕"),
    ("dim", "#15202b", "暗", "暗蓝灰"),
    ("paper", "#f5f7fa", "雅", "雅白"),
    ("warm", "#fbfbfa", "纸", "素纸"),
    ("mono", "#ffffff", "净", "素净"),
]

HL_RULES = [
    ("hl-core", [
        "身体和灵魂都不属于我自己", "属于我信实的救主耶稣基督", "完全偿还了我一切的罪债",
        "叫万事互相效力，使我得救", "确保我得到永生", "甘心乐意地为他而活",
        "唯一的安慰", "三件事", "唯有", "唯独因着恩典", "唯独藉着信心", "唯独基督",
        "唯独圣经", "唯独神得荣耀", "五个唯独", "恩典之约", "行为之约", "救赎之约",
        "我信上帝，全能的父，创造天地的主", "我信我主耶稣基督，上帝的独生子",
        "我信独一上帝，全能的父", "与父原为一", "与父同质", "三位一体",
        "大公教会", "圣徒相通", "罪得赦免", "身体复活", "永生",
        "真信心", "在神面前称义", "绝对无误", "永恒的定旨",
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
            if re.match(r'^<(sup|a|button|script|style|code|pre|svg)\b', low) or ('class="bvr"' in low or "class='bvr'" in low) or 'mk-ref' in low or 'class="sr-qa"' in low or 'class="qnum"' in low:
                if not tok.endswith('/>'):
                    skip_depth += 1
            elif re.match(r'^</(sup|a|button|script|style|code|pre|svg|span)\b', low):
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
            base_href = href.split('#')[0]
            is_cur = (base_href == fname)
            if fname == "hct.html" and base_href == "index.html" and cfg["creed_word"] == "三项联合信条":
                is_cur = True
            if fname == "creeds.html" and base_href == "index.html" and cfg["creed_word"] == "三大公教会信经":
                is_cur = True
            if page_stem.startswith("lec-") and base_href.startswith("lec-"):
                if page_stem.startswith(base_href[:-5]):
                    is_cur = True
            if page_stem.startswith("sot-") and base_href == "sot.html":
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
        f'<button type="button" class="t128-ibtn" id="t128-thBtn" title="主题配色与重点笔记" aria-label="主题配色与重点笔记" aria-haspopup="true" aria-expanded="false">{SVG_THEME_ICON}</button>'
        '</div></header>'
    )


def build_nvpop() -> str:
    """Vertical 2-dot dock: icon-only TOC button, NO highlight toggle (moved to top-right theme popover)."""
    theme_btns = "".join(
        f'<button type="button" role="menuitemradio" data-theme-set="{k}" style="--sw:{sw}"><i>{ic}</i>{lb}</button>'
        for k, sw, ic, lb in THEMES
    )
    return (
        '<div class="nvlaunch-pop" id="nvpop" role="group" aria-label="快捷操作">'
        '<div id="navc">'
        '<div class="nv-l" id="nvl">'
        '<button type="button" data-nv="toc" id="nv-toc-btn" aria-label="显示或隐藏目录" title="目录"><span>☰</span></button>'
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


def bible_four_h2_sections(creed_word: str) -> str:
    """4 crisp, orthodox Continental Reformed secondary headings (H2) with RCUV 2010 citations."""
    return f'''<div class="t131-bible-core" id="t131-bible-core">
<section class="l2 reveal card" id="bi-redemption">
  <h2 class="t131-bh2">🌍 2.1 救赎历史主线：创造、堕落、救赎与成全</h2>
  <p>圣经并非零散的道德箴言集，而是独一真神在历史中藉着圣约推进的<strong>救赎启示</strong>：从太初创造的荣耀、亚当在行为之约中的堕落，到基督在恩典之约中的道成肉身与代赎，直至新天新地的终末成全（<span class="bvr" data-r="创1:1">创1:1</span>；<span class="bvr" data-r="创3:15">创3:15</span>；<span class="bvr" data-r="弗1:9-10">弗1:9-10</span>；<span class="bvr" data-r="启21:1-5">启21:1-5</span>）。</p>
  <table class="cmp"><thead><tr><th>救赎四幕</th><th>核心事件</th><th>圣约焦点</th><th>关键经文</th></tr></thead><tbody>
    <tr><td><b>第一幕：创造</b></td><td>三一真神从无造有，按自己形像造人</td><td>行为之约：顺服得永生</td><td><span class="bvr" data-r="创1:26-28">创1:26-28</span>；<span class="bvr" data-r="诗33:6">诗33:6</span></td></tr>
    <tr><td><b>第二幕：堕落</b></td><td>人类背约陷入罪恶、愁苦与死亡</td><td>原福音应许女人的后裔伤蛇头</td><td><span class="bvr" data-r="创3:15">创3:15</span>；<span class="bvr" data-r="罗5:12">罗5:12</span></td></tr>
    <tr><td><b>第三幕：救赎</b></td><td>圣子成为中保，宝血赎罪并赐下圣灵</td><td>恩典之约在基督里全然成就</td><td><span class="bvr" data-r="加4:4-5">加4:4-5</span>；<span class="bvr" data-r="林后5:21">林后5:21</span></td></tr>
    <tr><td><b>第四幕：成全</b></td><td>基督再来审判活人死人，更新万有</td><td>神与人永远同住，唯独神得荣耀</td><td><span class="bvr" data-r="林前15:24-28">林前15:24-28</span>；<span class="bvr" data-r="启21:3-4">启21:3-4</span></td></tr>
  </tbody></table>
</section>

<section class="l2 reveal card" id="bi-unity">
  <h2 class="t131-bh2">✝️ 2.2 旧约与新约的合一：应许与成全、预表与实体</h2>
  <p>欧陆改革宗坚信旧约与新约在实质上同属<strong>一个恩典之约</strong>：旧约藉着应许、献祭、割礼与逾越节预表基督，新约则由基督本人成全并藉洗礼与圣餐施行印证（<span class="bvr" data-r="路24:27">路24:27</span>；<span class="bvr" data-r="林后1:20">林后1:20</span>；<span class="bvr" data-r="来10:1">来10:1</span>；<span class="bvr" data-r="西2:11-12">西2:11-12</span>）。</p>
  <ul>
    <li><strong>一个救主</strong>：旧约圣徒仰望将要来的弥赛亚称义，新约圣徒信靠已经降生受死复活的耶稣基督称义（<span class="bvr" data-r="罗4:3">罗4:3</span>；<span class="bvr" data-r="约8:56">约8:56</span>）。</li>
    <li><strong>一脉圣约</strong>：从亚当、挪亚、亚伯拉罕、摩西、大卫到新约，神「我要作你们的神，你们要作我的子民」的应许一贯到底（<span class="bvr" data-r="创17:7">创17:7</span>；<span class="bvr" data-r="耶31:31-34">耶31:31-34</span>；<span class="bvr" data-r="来8:6">来8:6</span>）。</li>
    <li><strong>一个神的子民</strong>：新约教会并非取代旧约以色列的新计划，而是被接在同一棵橄榄树上的真后裔（<span class="bvr" data-r="罗11:17">罗11:17</span>；<span class="bvr" data-r="加3:29">加3:29</span>）。</li>
  </ul>
</section>

<section class="l2 reveal card" id="bi-sola">
  <h2 class="t131-bh2">📜 2.3 圣经与{creed_word}的关系：唯独圣经与次要规范</h2>
  <p>改革宗教会严守<strong>唯独圣经（Sola Scriptura）</strong>：圣经六十六卷是神所默示、绝对无误、全备自足的<strong>规范性的规范（norma normans）</strong>；而{creed_word}则是教会聆听圣经后忠实回应的<strong>被规范的规范（norma normata）</strong>（<span class="bvr" data-r="提后3:16-17">提后3:16-17</span>；<span class="bvr" data-r="彼后1:20-21">彼后1:20-21</span>；<span class="bvr" data-r="犹1:3">犹1:3</span>）。</p>
  <ul>
    <li><strong>最高权威唯属圣经</strong>：一切教会传统、会议决议与个人领受都必须受圣经检验，不可凌驾于圣经之上（<span class="bvr" data-r="赛8:20">赛8:20</span>；<span class="bvr" data-r="徒17:11">徒17:11</span>）。</li>
    <li><strong>信条不是取代圣经，而是守卫圣经</strong>：面对历代异端曲解经文，信条与信经以精准的圣经神学总结整本圣经的教导，帮助信徒快速掌握真道全貌（<span class="bvr" data-r="提后1:13-14">提后1:13-14</span>）。</li>
  </ul>
</section>

<section class="l2 reveal card" id="bi-index">
  <h2 class="t131-bh2">🗂️ 2.4 核心经卷与改革宗教义索引</h2>
  <p>研读圣经时，可将关键经卷与核心教义对应记忆，便于在读经、背诵信条与护教时随时互证：</p>
  <table class="cmp"><thead><tr><th>核心教义</th><th>代表经卷</th><th>必背核心经文（点击直看和合本修订版 2010）</th></tr></thead><tbody>
    <tr><td><b>三一真神与创造</b></td><td>创世记 · 诗篇 · 约翰福音</td><td><span class="bvr" data-r="申6:4">申6:4</span>；<span class="bvr" data-r="太28:19">太28:19</span>；<span class="bvr" data-r="约1:1-3">约1:1-3</span></td></tr>
    <tr><td><b>罪恶、律法与全然败坏</b></td><td>罗马书 1–3 章 · 以弗所书 2 章</td><td><span class="bvr" data-r="罗3:10-12">罗3:10-12</span>；<span class="bvr" data-r="弗2:1-3">弗2:1-3</span></td></tr>
    <tr><td><b>恩典拣选与唯独因信称义</b></td><td>罗马书 3–9 章 · 加拉太书 · 以弗所书 1–2 章</td><td><span class="bvr" data-r="罗9:11-16">罗9:11-16</span>；<span class="bvr" data-r="弗2:8-9">弗2:8-9</span>；<span class="bvr" data-r="加2:16">加2:16</span></td></tr>
    <tr><td><b>基督中保、教会与圣礼</b></td><td>希伯来书 · 哥林多前书 · 歌罗西书</td><td><span class="bvr" data-r="来7:25">来7:25</span>；<span class="bvr" data-r="林前11:23-26">林前11:23-26</span>；<span class="bvr" data-r="提前2:5">提前2:5</span></td></tr>
    <tr><td><b>圣徒坚忍与感恩生活</b></td><td>罗马书 8 &amp; 12 章 · 约翰福音 10 章</td><td><span class="bvr" data-r="约10:27-29">约10:27-29</span>；<span class="bvr" data-r="罗8:28-39">罗8:28-39</span>；<span class="bvr" data-r="罗12:1-2">罗12:1-2</span></td></tr>
  </tbody></table>
</section>
</div>'''


def split_top_t1_items(ol_inner: str) -> dict:
    """Extract top-level <li class="t1..." data-page="KEY">...</li> items keyed by data-page."""
    items = {}
    pos = 0
    while True:
        m = re.search(r'<li\b[^>]*class="[^"]*\bt1\b[^"]*"[^>]*data-page="([^"]+)"[^>]*>', ol_inner[pos:])
        if not m:
            break
        key = m.group(1)
        start = pos + m.start()
        scan = pos + m.end()
        depth = 1
        for tm in re.finditer(r'</?li\b[^>]*>', ol_inner[scan:]):
            tag = tm.group(0)
            if tag.startswith('</'):
                depth -= 1
                if depth == 0:
                    end = scan + tm.end()
                    items[key] = ol_inner[start:end]
                    pos = end
                    break
            else:
                depth += 1
        else:
            break
    return items


def rebuild_toc(html_str: str, cfg: dict, fname: str) -> str:
    """Reorder & rename all #toc t1 items cleanly, remove checkmarks, sync bible 4 H2s."""
    m = re.search(r'(<nav id="toc"[^>]*>[\s\S]*?<ol>)([\s\S]*)(</ol>\s*</nav>)', html_str)
    if not m:
        return html_str
    prefix, ol_inner, suffix = m.group(1), m.group(2), m.group(3)
    existing = split_top_t1_items(ol_inner)

    # Determine active data-page key for current file
    stem = fname[:-5]
    if fname == "index.html":
        cur_key = "hct" if cfg["creed_word"] == "三项联合信条" else "creeds"
    elif stem.startswith("lec-hc"):
        cur_key = "lec-hc"
    elif stem.startswith("lec-bc"):
        cur_key = "lec-bc"
    elif stem.startswith("lec-dort"):
        cur_key = "lec-dort"
    elif stem.startswith("sot"):
        cur_key = "sot"
    else:
        cur_key = stem

    bible_sub_ol = (
        '<ol>'
        '<li class="t2"><a href="bible.html#bi-redemption" data-e="🌍">2.1 救赎历史主线</a></li>'
        '<li class="t2"><a href="bible.html#bi-unity" data-e="✝️">2.2 旧约与新约的合一</a></li>'
        '<li class="t2"><a href="bible.html#bi-sola" data-e="📜">2.3 圣经与信条／信经</a></li>'
        '<li class="t2"><a href="bible.html#bi-index" data-e="🗂️">2.4 核心经卷与教义索引</a></li>'
        '</ol>'
    )

    rebuilt = []
    for key, href, ico, label in cfg["toc_order"]:
        is_cur = (key == cur_key)
        raw_li = existing.get(key)
        if key == "bible":
            cls = "t1 cur" if is_cur else "t1 closed"
            exp = "true" if is_cur else "false"
            li_html = (
                f'<li class="{cls}" data-page="bible"><div class="t1r">'
                f'<a href="{href}" data-e="{ico}">{label}</a>'
                f'<button class="tg" type="button" aria-label="展开或收起" aria-expanded="{exp}">▾</button>'
                f'</div>{bible_sub_ol}</li>'
            )
            rebuilt.append(li_html)
            continue

        if raw_li:
            # Update outer li class cur/closed
            li_html = re.sub(
                r'^<li\b[^>]*>',
                f'<li class="{"t1 cur" if is_cur else "t1 closed"}" data-page="{key}">',
                raw_li,
                count=1,
            )
            # Update t1r anchor href, icon, and clean title
            li_html = re.sub(
                r'(<div class="t1r"><a\b[^>]*>)[\s\S]*?(</a>)',
                f'<div class="t1r"><a href="{href}" data-e="{ico}">{label}\\2',
                li_html,
                count=1,
            )
            # Strip any stale numeric prefixes (e.g. 7.2.1, 13.1, 16.2) & （CCI） inside sublinks
            li_html = re.sub(r'(<li class="t[23][^"]*"[^>]*>(?:<div class="t2r">)?<a\b[^>]*>)\d+(?:\.\d+)+\s+', r'\1', li_html)
            li_html = re.sub(r'（CCI[^）]*）|\(CCI[^)]*\)', '', li_html)
            # Strip any .done class
            li_html = re.sub(r'\bdone\b', '', li_html)
            rebuilt.append(li_html)
        else:
            cls = "t1 cur" if is_cur else "t1 closed"
            rebuilt.append(
                f'<li class="{cls}" data-page="{key}"><div class="t1r">'
                f'<a href="{href}" data-e="{ico}">{label}</a></div></li>'
            )

    new_toc = prefix + "".join(rebuilt) + suffix
    return html_str[:m.start()] + new_toc + html_str[m.end():]


def process_site(key: str):
    cfg = SITES[key]
    root: Path = cfg["root"]
    ver = cfg["ver"]
    print(f"=== t131 Processing {key.upper()} ({ver}) ===")

    for path in sorted(root.glob("*.html")):
        fname = path.name
        h = path.read_text(encoding="utf-8")

        # 1. Bump version query strings & footer version
        for ov in cfg["old_vers"]:
            h = h.replace(ov, ver)

        # 2. Link t131.css and t131.js (idempotent)
        h = re.sub(r'<link rel="stylesheet" href="assets/t131\.css[^"]*">', '', h)
        h = re.sub(r'<script src="assets/t131\.js[^"]*"[^>]*></script>', '', h)
        h = h.replace('</head>', f'<link rel="stylesheet" href="assets/t131.css?v={ver}"></head>', 1)
        h = h.replace('</body>', f'<script src="assets/t131.js?v={ver}" defer></script></body>', 1)

        # 3. Rebuild topbar with sleek SVG theme button & updated 4-item ② 圣经 dropdown
        topbar = build_topbar(cfg, fname)
        h = re.sub(r'<header class="t128-top" id="t128-topbar">[\s\S]*?</header>', topbar, h, count=1)

        # 4. Rebuild bottom-right 2-dot dock (icon-only TOC button, NO highlight toggle)
        nvpop_new = build_nvpop()
        h = re.sub(r'<div class="nvlaunch-pop" id="nvpop"[\s\S]*?</div>\s*(?=</details>)', nvpop_new, h, count=1)

        # 5. Rebuild & reorder sidebar #toc with clean updated numbering and zero checkmarks
        h = rebuild_toc(h, cfg, fname)

        # 6. Synchronize page h1 and main section l1h h2 title (strip stale 一、..十五、, 16、, 17、)
        if fname in cfg["page_titles"]:
            new_title, ico = cfg["page_titles"][fname]
            h = re.sub(r'<h1 class="page-h1">[^<]*</h1>', f'<h1 class="page-h1">{new_title}</h1>', h, count=1)
            h = re.sub(
                r'(<header class="l1h[^>]*>[\s\S]*?<h2>)(?:<span class="te"[^>]*>[^<]*</span>)?[^<]*(</h2>)',
                rf'\1<span class="te" aria-hidden="true">{ico}</span>{new_title}\2',
                h,
                count=1,
            )
            h = re.sub(r'<title>[^<]*</title>', f'<title>{new_title}</title>', h, count=1)

        # Strip stale numeric span.n / span.n3 across ALL pages so headings look clean & consistent
        h = re.sub(r'<span class="n3?">\d+(?:\.\d+)*</span>', '', h)

        # 7. Remove ALL remaining Q/A badges & inline HC/BC/Dort/CCI source chips (Screenshot 2)
        h = re.sub(r'<span class="cq-lab"[^>]*>[QA]</span>', '', h)
        h = re.sub(r'<span class="qa-badge[^"]*"[^>]*>[QA]</span>', '', h)
        h = re.sub(r'<span class="chip refchip"[^>]*>[^<]*</span>', '', h)
        if fname != "sources.html":
            split_m = re.search(r'(<footer\b[^>]*>[\s\S]*$)', h)
            b_part = h[:split_m.start()] if split_m else h
            f_part = h[split_m.start():] if split_m else ""
            b_part = re.sub(r'（CCI[^）]*）|\(CCI[^)]*\)', '', b_part)
            b_part = b_part.replace("全本圣经", "整本圣经")
            h = b_part + f_part

        # Add clean bottom provenance note on childq.html
        if fname == "childq.html" and 't131-cq-note' not in h:
            note = '<p class="t131-cq-note" style="font-size:12.5px;opacity:.78;margin-top:16px">注：本页《儿童要理问答（信仰的基石）》130 问与海德堡要理问答及圣经经文相呼应，所有经文均可点击查看和合本修订版 2010。</p>'
            h = h.replace('</footer>', note + '</footer>', 1)

        # 8. Eliminate double bullets (• ·) inside <li> across ALL pages (Screenshot 3)
        h = re.sub(r'(<li\b[^>]*>)\s*[·•・▪●]\s*', r'\1', h)

        # 9. Expand bible.html to 4 clear secondary H2 sections
        if fname == "bible.html":
            h = re.sub(r'<div class="t131-bible-core" id="t131-bible-core">[\s\S]*?</div>\s*', '', h)
            sec4 = bible_four_h2_sections(cfg["creed_word"])
            h = re.sub(
                r'(<header class="l1h[^>]*>[\s\S]*?</header>)',
                r'\1' + sec4,
                h,
                count=1,
            )

        # 10. Extend refined memory highlights to ALL content pages (paragraphs & list items inside <main>)
        # Split <main> so we never touch head/toc/scripts/footer
        mm = re.search(r'(<main\b[^>]*>)([\s\S]*)(</main>)', h)
        if mm and fname not in ("sources.html", "guide.html"):
            m_open, m_body, m_close = mm.group(1), mm.group(2), mm.group(3)
            # Highlight inside <p ...>...</p> and <li ...>...</li> (skipping existing spans safely)
            m_body = re.sub(
                r'(<(?:p|li)\b[^>]*>)([\s\S]*?)(</(?:p|li)>)',
                lambda m: m.group(1) + highlight_html_fragment(m.group(2)) + m.group(3),
                m_body,
            )
            h = h[:mm.start()] + m_open + m_body + m_close + h[mm.end():]

        path.write_text(h, encoding="utf-8")

    print(f"  Completed {key.upper()} ({len(list(root.glob('*.html')))} pages).")


if __name__ == "__main__":
    for target in (sys.argv[1:] or ["tfu", "tec"]):
        process_site(target)
