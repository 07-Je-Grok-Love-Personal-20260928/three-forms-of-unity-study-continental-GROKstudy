# -*- coding: utf-8 -*-
"""t120: five memory-map views (compact tiles, full titles, structure, storyline, keywords).
Short labels are complete 本站学习用语, never ellipsized. CCI text is not touched."""
import html as H
import re

# Complete short core-theme labels (derived from existing 本站 titles; not CCI).
HC_SHORT = {
    1: "唯一的安慰", 2: "认识困苦", 3: "创造、堕落", 4: "公义与怜悯",
    5: "中保的必要", 6: "这中保是谁", 7: "真信心与信经", 8: "三位一体",
    9: "圣父与创造", 10: "神的护理", 11: "耶稣这名", 12: "基督三职",
    13: "独生子与主", 14: "道成肉身", 15: "受苦与十字架", 16: "死、埋葬",
    17: "复活", 18: "升天", 19: "坐在右边", 20: "圣灵",
    21: "教会与赦罪", 22: "身体复活", 23: "因信称义", 24: "善行与功德",
    25: "圣道与圣礼", 26: "洗礼", 27: "婴儿洗", 28: "圣餐",
    29: "反变质说", 30: "弥撒与界限", 31: "天国的钥匙", 32: "为何仍行善",
    33: "真悔改", 34: "第一诫", 35: "第二诫", 36: "第三诫",
    37: "合乎圣经的起誓", 38: "第四诫", 39: "第五诫", 40: "第六诫",
    41: "第七诫", 42: "第八诫", 43: "第九诫", 44: "第十诫",
    45: "祷告的必要", 46: "我们的父", 47: "第一求", 48: "第二求",
    49: "第三求", 50: "第四求", 51: "第五求", 52: "第六求与阿们",
}

# Storyline bands: factual HC structure already taught on the site.
HC_STORY = [
    ("总纲", "唯一的安慰", 1, 1, "#c9a227"),
    ("困苦", "认识罪与愁苦", 2, 4, "#c45c5c"),
    ("中保", "谁能救我们", 5, 6, "#5b8def"),
    ("信经", "真信心所信", 7, 22, "#5b8def"),
    ("称义", "因信称义与善行", 23, 24, "#5b8def"),
    ("圣礼", "圣道与圣礼", 25, 31, "#5b8def"),
    ("十诫", "感恩中的遵行", 32, 44, "#3fa07a"),
    ("祷告", "主祷文与阿们", 45, 52, "#3fa07a"),
]

BC_SHORT = {
    1: "唯一的神", 2: "两种认识", 3: "圣经", 4: "圣经正典",
    5: "圣经的权威", 6: "正典与次经", 7: "圣经充分", 8: "一体三位",
    9: "三一的依据", 10: "基督是真神", 11: "圣灵是真神", 12: "创造与天使",
    13: "神的护理", 14: "人的堕落", 15: "原罪", 16: "神的拣选",
    17: "拯救堕落之人", 18: "道成肉身", 19: "神人二性", 20: "公义与怜悯",
    21: "大祭司的救赎", 22: "因信称义", 23: "称义", 24: "成圣与善行",
    25: "成全律法", 26: "基督的代求", 27: "圣而公之教会", 28: "加入教会",
    29: "真假教会", 30: "教会的管理", 31: "教会圣职", 32: "规章与纪律",
    33: "圣礼", 34: "圣洗礼", 35: "圣餐", 36: "政府治理", 37: "末日审判",
}

BC_STORY = [
    ("神与启示", 1, 7),
    ("三位一体", 8, 11),
    ("创造与堕落", 12, 15),
    ("拣选与基督", 16, 21),
    ("称义与成圣", 22, 26),
    ("教会与圣礼", 27, 35),
    ("政府与末日", 36, 37),
]


def _esc(s):
    return H.escape(s, quote=True)


def _tile(href, emo, num, title, col, i, kind="fit"):
    cls = "icm-t" + (" icm-fit-t" if kind == "fit" else "")
    return (
        f'<a class="{cls}" href="{_esc(href)}" style="--c:{col};--i:{i}" data-e="{emo}" title="{_esc(str(num)+" "+title)}">'
        f"<b>{num}</b><small>{_esc(title)}</small></a>"
    )


def _tabs(kind, names):
    btns = []
    for i, (key, lab, tip) in enumerate(names):
        sel = "true" if i == 0 else "false"
        on = " on" if i == 0 else ""
        btns.append(
            f'<button type="button" class="mmap-tab{on}" role="tab" data-pane="{key}" '
            f'aria-selected="{sel}" title="{_esc(tip)}">{_esc(lab)}</button>'
        )
    return '<div class="mmap-tabs" role="tablist" aria-label="记忆地图版本">' + "".join(btns) + "</div>"


def _panes(views, prefix=""):
    out = []
    for i, (key, html) in enumerate(views):
        hid = "" if i == 0 else " hidden"
        payload = html if i == 0 else f'<template class="mmap-deferred">{html}</template>'
        a11y = f' id="{prefix}-{key}-pane" aria-labelledby="{prefix}-{key}"' if prefix else ''
        out.append(f'<div class="mmap-pane" data-pane="{key}" role="tabpanel"{a11y}{hid}>{payload}</div>')
    return "".join(out)


def _wrap(kind, title, keyhtml, views, note):
    names = {
        "hc": [
            ("fit", "一屏图块", "52 个短标题图块，尽量一屏看完"),
            ("full", "完整标题", "本站完整主日标题，可换行"),
            ("parts", "三部结构", "总纲 · 困苦 · 拯救 · 感恩"),
            ("story", "圣约脉络", "按要理问答的叙事顺序分组"),
            ("heat", "关键词谱", "每主日一个完整关键词"),
        ],
        "bc": [
            ("fit", "一屏图块", "37 条短标题图块"),
            ("full", "完整标题", "本站完整条目标题，可换行"),
            ("parts", "七群结构", "按比利时信条原有分组"),
            ("story", "教义脉络", "从神与启示到末日"),
            ("heat", "关键词谱", "每条一个完整关键词"),
        ],
        "dort": [
            ("fit", "一屏图块", "各项教义分组图块"),
            ("full", "完整标题", "分组完整标题"),
            ("parts", "四项结构", "多特信经本身的四项（三四项合一）"),
            ("story", "教义脉络", "从拣选到保守"),
            ("heat", "关键词谱", "每组一个完整关键词"),
        ],
        "creeds": [
            ("fit", "一屏图块", "三份信经条目图块"),
            ("full", "完整标题", "完整条目标题，可换行"),
            ("parts", "三经结构", "使徒 · 尼西亚 · 亚他那修"),
            ("story", "信仰脉络", "从创造到永生"),
            ("heat", "关键词谱", "每条一个完整关键词"),
        ],
    }[kind]
    return (
        f'<div class="mmap mmap-{kind} reveal" data-mmap="{kind}">'
        f'<div class="mmap-h"><b>{_esc(title)}</b>{keyhtml}</div>'
        f"{_tabs(kind, names)}"
        f"{_panes(views)}"
        f'<p class="icm-n">{note}</p></div>'
    )


def _key(items):
    return '<span class="icm-k">' + "".join(
        f'<span style="--c:{c}"><i></i>{_esc(k)}</span>' for k, c in items
    ) + "</span>"


def bundle_hc(pref, emos, titles, part_of, part_col):
    """titles: n -> (full_title, part_name). emos: n -> emoji."""
    def href(n):
        return f"{pref}{n}"

    def col(n):
        return part_col.get(part_of[n], "#888")

    fit = "".join(_tile(href(n), emos[n], n, HC_SHORT[n], col(n), n, "fit") for n in range(1, 53))
    full = "".join(_tile(href(n), emos[n], n, titles[n][0], col(n), n, "full") for n in range(1, 53))
    # structure bands
    bands = []
    for name, caption, lo, hi, _c in [
        ("总纲", "唯一的安慰", 1, 1, part_col.get("总纲", "#c9a227")),
        ("困苦", "认识罪与愁苦", 2, 4, part_col.get("困苦", "#c45c5c")),
        ("拯救", "信经与圣礼", 5, 31, part_col.get("拯救", "#5b8def")),
        ("感恩", "十诫与主祷文", 32, 52, part_col.get("感恩", "#3fa07a")),
    ]:
        tiles = "".join(_tile(href(n), emos[n], n, HC_SHORT[n], part_col.get(name, col(n)), n, "fit") for n in range(lo, hi + 1))
        bands.append(
            f'<div class="mmap-band" style="--c:{part_col.get(name, "#888")}">'
            f'<h5>{_esc(name)} <small>{_esc(caption)} · 主日 {lo if lo==hi else str(lo)+"–"+str(hi)}</small></h5>'
            f'<div class="icm-g icm-fit">{tiles}</div></div>'
        )
    parts = "".join(bands)
    story = "".join(
        f'<div class="mmap-band" style="--c:{c}">'
        f'<h5>{_esc(name)} <small>{_esc(cap)} · 主日 {lo if lo==hi else str(lo)+"–"+str(hi)}</small></h5>'
        f'<div class="icm-g icm-fit">'
        + "".join(_tile(href(n), emos[n], n, HC_SHORT[n], c, n, "fit") for n in range(lo, hi + 1))
        + "</div></div>"
        for name, cap, lo, hi, c in HC_STORY
    )
    heat = "".join(
        f'<a class="mmap-kw" href="{_esc(href(n))}" style="--c:{col(n)}" title="{_esc(titles[n][0])}">'
        f'<b>{n}</b><span>{_esc(HC_SHORT[n])}</span></a>'
        for n in range(1, 53)
    )
    views = [
        ("fit", f'<div class="icm-g icm-fit">{fit}</div>'),
        ("full", f'<div class="icm-g icm-full">{full}</div>'),
        ("parts", f'<div class="mmap-bands">{parts}</div>'),
        ("story", f'<div class="mmap-bands mmap-story">{story}</div>'),
        ("heat", f'<div class="mmap-kws">{heat}</div>'),
    ]
    key = _key([(k, part_col[k]) for k in ("总纲", "困苦", "拯救", "感恩") if k in part_col])
    note = "五种看法：一屏图块用完整短标题（不截断）；完整标题可换行。结构与脉络按海德堡要理问答本身的部分。图标与标题为本站学习辅助，不是 CCI 原文。"
    return _wrap("hc", "图标记忆地图 · 海德堡 52 主日", key, views, note)


def bundle_bc(pref, emos, titles, groups):
    """groups: list of (_, gname, color, lo, hi, _). titles: n -> (title,...)."""
    col = {n: c for _, _, c, lo, hi, *_ in groups for n in range(lo, hi + 1)}

    def href(n):
        return f"{pref}{n}"

    def lab(n, short=True):
        if short:
            return BC_SHORT.get(n, titles[n][0])
        return titles[n][0]

    fit = "".join(_tile(href(n), emos[n], n, lab(n), col[n], n, "fit") for n in range(1, 38))
    full = "".join(_tile(href(n), emos[n], n, lab(n, False), col[n], n, "full") for n in range(1, 38))
    bands = []
    for _, g, c, lo, hi, *_ in groups:
        tiles = "".join(_tile(href(n), emos[n], n, lab(n), c, n, "fit") for n in range(lo, hi + 1))
        bands.append(
            f'<div class="mmap-band" style="--c:{c}"><h5>{_esc(g)} <small>第 {lo}–{hi} 条</small></h5>'
            f'<div class="icm-g icm-fit">{tiles}</div></div>'
        )
    story = "".join(
        f'<div class="mmap-band" style="--c:{col[lo]}">'
        f'<h5>{_esc(name)} <small>第 {lo}–{hi} 条</small></h5>'
        f'<div class="icm-g icm-fit">'
        + "".join(_tile(href(n), emos[n], n, lab(n), col[n], n, "fit") for n in range(lo, hi + 1))
        + "</div></div>"
        for name, lo, hi in BC_STORY
    )
    heat = "".join(
        f'<a class="mmap-kw" href="{_esc(href(n))}" style="--c:{col[n]}" title="{_esc(lab(n, False))}">'
        f'<b>{n}</b><span>{_esc(lab(n))}</span></a>'
        for n in range(1, 38)
    )
    views = [
        ("fit", f'<div class="icm-g icm-fit">{fit}</div>'),
        ("full", f'<div class="icm-g icm-full">{full}</div>'),
        ("parts", f'<div class="mmap-bands">{"".join(bands)}</div>'),
        ("story", f'<div class="mmap-bands mmap-story">{story}</div>'),
        ("heat", f'<div class="mmap-kws">{heat}</div>'),
    ]
    key = _key([(g, c) for _, g, c, *_ in groups])
    note = "五种看法对应比利时信条本身的条目与常用分组。短标题完整显示，不截断。图标与标题为本站学习辅助，不是 CCI 原文。"
    return _wrap("bc", "图标记忆地图 · 比利时信条 37 条", key, views, note)


def bundle_dort(href_fn, sub):
    """sub: DORT_SUB dict section -> list of (tag, title, hook, lo, hi).
    href_fn(key, lo=None) must return an existing in-page or cross-page anchor."""
    heads = [
        ("section1", "第一项", "父的拣选", "#c9a227"),
        ("section2", "第二项", "子的救赎", "#c45c5c"),
        ("section3-4", "第三、四项", "灵的归正", "#5b8def"),
        ("section5", "第五项", "圣徒的保守", "#3fa07a"),
    ]
    items = []
    i = 0
    for key, hname, hcap, c in heads:
        for tag, title, hook, lo, hi in sub[key]:
            i += 1
            items.append(dict(n=i, tag=tag, title=title, hook=hook, lo=lo, hi=hi,
                              head=hname, cap=hcap, col=c, key=key))
    fit, full, heat = [], [], []
    for idx, it in enumerate(items, 1):
        href = href_fn(it["key"], it["lo"])
        short = it["title"]
        fit.append(_tile(href, "🌷", it["tag"], short, it["col"], idx, "fit"))
        full.append(_tile(href, "🌷", it["tag"], f"{it['title']}：{it['hook']}", it["col"], idx, "full"))
        heat.append(
            f'<a class="mmap-kw" href="{_esc(href)}" style="--c:{it["col"]}" title="{_esc(it["hook"])}">'
            f'<b>{_esc(it["tag"])}</b><span>{_esc(short)}</span></a>'
        )
    bands, story_b = [], []
    for key, hname, hcap, c in heads:
        group = [it for it in items if it["key"] == key]
        tiles = "".join(
            _tile(href_fn(it["key"], it["lo"]), "🌷", it["tag"], it["title"], c, i, "fit")
            for i, it in enumerate(group, 1)
        )
        block = (
            f'<div class="mmap-band" style="--c:{c}"><h5>{_esc(hname)} <small>{_esc(hcap)}</small></h5>'
            f'<div class="icm-g icm-fit">{tiles}</div></div>'
        )
        bands.append(block)
        story_b.append(block)
    views = [
        ("fit", f'<div class="icm-g icm-fit">{"".join(fit)}</div>'),
        ("full", f'<div class="icm-g icm-full">{"".join(full)}</div>'),
        ("parts", f'<div class="mmap-bands">{"".join(bands)}</div>'),
        ("story", f'<div class="mmap-bands mmap-story">{"".join(story_b)}</div>'),
        ("heat", f'<div class="mmap-kws">{"".join(heat)}</div>'),
    ]
    keyhtml = _key([(f"{h} · {c}", col) for _, h, c, col in heads])
    note = "按多特信经本身的四项（第三、四项合一）分组。TULIP 是后来英语世界的口诀，不是多特原有结构。标题为本站学习辅助，不是 CCI 原文。"
    return _wrap("dort", "图标记忆地图 · 多特信经", keyhtml, views, note)



def bundle_creeds(ap_pref, ni_pref, at_pref, ap_emos, ni_emos, at_emos, ap_t, ni_t, at_g):
    def tiles(pref, emos, titles, col, kind):
        out = []
        for n, t in titles.items():
            title = t[0] if isinstance(t, (list, tuple)) else t
            short = title if len(title) <= 8 else title
            lab = short if kind == "fit" else title
            out.append(_tile(f"{pref}{n}", emos[n], n, lab, col, n, kind))
        return "".join(out)

    def kws(pref, titles, col):
        out = []
        for n, t in titles.items():
            title = t[0] if isinstance(t, (list, tuple)) else t
            out.append(
                f'<a class="mmap-kw" href="{_esc(pref+str(n))}" style="--c:{col}" title="{_esc(title)}">'
                f'<b>{n}</b><span>{_esc(title)}</span></a>'
            )
        return "".join(out)

    # AT groups: key -> (title, start, end) or similar
    def at_tiles(kind):
        out = []
        for i, (k, v) in enumerate(at_g.items(), 1):
            if isinstance(v, (list, tuple)):
                title = v[0]
                num = f"{v[1]}–{v[2]}" if len(v) > 2 and v[1] != v[2] else (v[1] if len(v) > 1 else k)
            else:
                title, num = v, k
            emo = at_emos.get(k, "🛡️")
            lab = title if kind == "full" or len(title) <= 10 else title
            out.append(_tile(f"{at_pref}{k}", emo, num, lab, "#81b29a", i, kind))
        return "".join(out)

    fit = (
        f'<h5 class="icm-s">🕊️ 使徒信经</h5><div class="icm-g icm-fit">{tiles(ap_pref, ap_emos, ap_t, "#5aa9e6", "fit")}</div>'
        f'<h5 class="icm-s">👑 尼西亚信经</h5><div class="icm-g icm-fit">{tiles(ni_pref, ni_emos, ni_t, "#d4af37", "fit")}</div>'
        f'<h5 class="icm-s">🛡️ 亚他那修信经</h5><div class="icm-g icm-fit">{at_tiles("fit")}</div>'
    )
    full = (
        f'<h5 class="icm-s">🕊️ 使徒信经</h5><div class="icm-g icm-full">{tiles(ap_pref, ap_emos, ap_t, "#5aa9e6", "full")}</div>'
        f'<h5 class="icm-s">👑 尼西亚信经</h5><div class="icm-g icm-full">{tiles(ni_pref, ni_emos, ni_t, "#d4af37", "full")}</div>'
        f'<h5 class="icm-s">🛡️ 亚他那修信经</h5><div class="icm-g icm-full">{at_tiles("full")}</div>'
    )
    parts = (
        f'<div class="mmap-bands">'
        f'<div class="mmap-band" style="--c:#5aa9e6"><h5>使徒信经 <small>洗礼的信经 · 12 条</small></h5><div class="icm-g icm-fit">{tiles(ap_pref, ap_emos, ap_t, "#5aa9e6", "fit")}</div></div>'
        f'<div class="mmap-band" style="--c:#d4af37"><h5>尼西亚信经 <small>会议的信经 · 13 节</small></h5><div class="icm-g icm-fit">{tiles(ni_pref, ni_emos, ni_t, "#d4af37", "fit")}</div></div>'
        f'<div class="mmap-band" style="--c:#81b29a"><h5>亚他那修信经 <small>教学的信经</small></h5><div class="icm-g icm-fit">{at_tiles("fit")}</div></div>'
        f"</div>"
    )
    # Apostles' creed storyline is the creed's own order.
    story = (
        f'<div class="mmap-bands mmap-story"><div class="mmap-band" style="--c:#5aa9e6">'
        f"<h5>使徒信经的叙事顺序 <small>从创造到永生</small></h5>"
        f'<div class="icm-g icm-fit">{tiles(ap_pref, ap_emos, ap_t, "#5aa9e6", "fit")}</div></div></div>'
    )
    heat = (
        f'<div class="mmap-kws">{kws(ap_pref, ap_t, "#5aa9e6")}{kws(ni_pref, ni_t, "#d4af37")}</div>'
    )
    views = [
        ("fit", fit),
        ("full", full),
        ("parts", parts),
        ("story", story),
        ("heat", heat),
    ]
    key = _key([("使徒 12 条", "#5aa9e6"), ("尼西亚 13 节", "#d4af37"), ("亚他那修", "#81b29a")])
    note = "三份大公信经的条目图。短标题完整显示，不截断。图标与标题为本站学习辅助，不是 CCI 原文。"
    return _wrap("creeds", "图标记忆地图 · 三大信经", key, views, note)


# ---------- HTML upgrade (used from t120.apply) ----------
_ICM_RE = re.compile(r'<div class="icm reveal">.*?</div>\s*(?=<div class="icm |<section |<p class="core1"|$)', re.S)


def enhance(h, page, site):
    """Replace legacy single-grid .icm blocks with 5-view bundles; add Dort maps where missing."""
    try:
        import t87
        from c_titles import HC52, PART_COL, BC37, BC_GROUPS, DORT_SUB
    except Exception:
        return h

    def hc_pref_from_old(block):
        m = re.search(r'href="([^"]+?)1"', block)
        if not m:
            return "#ld" if site == "tfu" else "#ld"
        href = m.group(1)
        # href may be "hc.html#hd-ld1" or "#ld1"
        if href.endswith("ld"):
            return href
        # strip trailing number already excluded
        return href

    built = []

    def hc_bundle(pref):
        titles = HC52
        part_of = {n: titles[n][1] for n in range(1, 53)}
        return bundle_hc(pref, t87.HC, titles, part_of, PART_COL)

    def bc_bundle(pref):
        return bundle_bc(pref, t87.BC, BC37, BC_GROUPS)

    def creeds_bundle(ap, ni, at):
        import creedlib as CL
        return bundle_creeds(ap, ni, at, t87.AP, t87.NI, t87.AT, CL.AP_TITLES, CL.NI_TITLES, CL.AT_GROUPS)

    def classify(block):
        if "52 主日" in block or "海德堡 52" in block:
            m = re.search(r'<a class="icm-t" href="([^"]+?)1"', block) or re.search(r'href="([^"]+?)1"', block)
            pref = m.group(1) if m else ("hc.html#hd-ld" if page == "memory" and site == "tfu" else "#ld")
            return hc_bundle(pref)
        if "比利时信条 37" in block or "比利时信条" in block and "icm-t" in block:
            m = re.search(r'href="([^"]+?)1"', block)
            pref = m.group(1) if m else "#bc-"
            return bc_bundle(pref)
        if "三大信经" in block or "使徒信经" in block and "尼西亚" in block:
            # prefixes from first tiles of each section
            hrefs = re.findall(r'<a class="icm-t" href="([^"]+)"', block)
            ap = ni = at = None
            if hrefs:
                # group by prefix pattern
                ap = re.sub(r'\d+$', '', hrefs[0])
                # find a ni and at
                for u in hrefs:
                    if "ni" in u or "nicene" in u:
                        ni = re.sub(r'\d+$', '', u)
                    if "at" in u or "athan" in u:
                        at = re.sub(r'[A-Z]$', '', u) if re.search(r'[A-Z]$', u) else re.sub(r'\d+$', '', u)
            if site == "tec":
                ap = ap or "apostles.html#apx-"
                ni = ni or "nicene.html#nix-"
                at = at or "athanasian.html#atx-"
            else:
                ap = ap or ( "#ap-a" if page != "memory" else "creedsx.html#ap-a")
                ni = ni or ( "#ni-a" if page != "memory" else "creedsx.html#ni-a")
                at = at or ( "#at-g" if page != "memory" else "creedsx.html#at-g")
            return creeds_bundle(ap, ni, at)
        return None

    def repl(m):
        block = m.group(0)
        if 'class="mmap ' in block:
            return block
        up = classify(block)
        return up if up else block

    # replace each standalone .icm reveal that is a memory map (not qac)
    h2, n = re.subn(
        r'<div class="icm reveal">.*?</p></div>',
        repl,
        h,
        flags=re.S,
    )
    if n:
        h = h2

    # Resolve Dort anchors against real ids on this page (or the canons page).
    _DORT_HEAD = {
        "section1": ["dt-section1", "mm-dtsection1", "dd-h1", "dl-1", "dort-section1-1"],
        "section2": ["dt-section2", "mm-dtsection2", "dd-h2", "dl-2", "dort-section2-1"],
        "section3-4": ["dt-section3-4", "mm-dtsection3-4", "dd-h3-4", "dl-34", "dort-section3-4-1"],
        "section5": ["dt-section5", "mm-dtsection5", "dd-h5", "dl-5", "dort-section5-1"],
    }

    def dort_href_fn(html, page, site):
        ids = set(re.findall(r'\bid="([^"]+)"', html))
        def href_fn(key, lo=None):
            cands = []
            if lo is not None:
                cands += [f"dort-{key}-{lo}", f"{key}-{lo}"]
            cands += _DORT_HEAD[key]
            for c in cands:
                if c in ids:
                    return f"#{c}"
            frag = f"dort-{key}-{lo}" if lo is not None else f"dt-{key}"
            if site == "tfu":
                return f"#{frag}" if page == "dtt" else f"dtt.html#{frag}"
            return f"#{frag}" if page == "dort" else f"dort.html#{frag}"
        return href_fn

    # Insert or refresh Dort maps on relevant pages
    want_dort = page in ("dort", "dtt", "memory", "lec-dort") or (site == "tec" and page == "dort")
    if want_dort:
        blk = bundle_dort(dort_href_fn(h, page, site), DORT_SUB)
        if 'data-mmap="dort"' in h:
            h2, n = re.subn(
                r'<div class="mmap[^"]*" data-mmap="dort">.*?</p></div>',
                blk,
                h,
                count=1,
                flags=re.S,
            )
            h = h2 if n else h
        else:
            k = h.find('<section class="l2', h.find("<main") if "<main" in h else 0)
            if k > 0:
                h = h[:k] + blk + h[k:]
            else:
                h = h.replace("</main>", blk + "</main>", 1)
    h = re.sub(r'<div class="mmap-pane hidden"', '<div class="mmap-pane" hidden', h)
    return h
