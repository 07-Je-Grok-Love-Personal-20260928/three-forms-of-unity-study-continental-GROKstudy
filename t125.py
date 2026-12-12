# -*- coding: utf-8 -*-
"""t125 review fixes."""
from __future__ import annotations
import re

PROVENANCE_EXTRA = [
    '<p class="about-prov">来源标记说明：CCI＝《赞美手册》中文版逐字；本站整理＝学习辅助，不是信条原文。</p>',
    '<p class="about-prov">地图为示意图：按经纬度投影城市位置；海岸线取自 Natural Earth；编号与列表一致。</p>',
    '<p class="about-prov">背诵版操作：点「背诵版」切换一行一句；可用全显 / 首字 / 全遮 / 跟读。</p>',
    '<p class="about-prov">对照滑块：拖动可切换左右文本高亮；便于逐句比较。</p>',
    '<p class="about-prov">记忆地图颜色仅表示主题分组，便于记忆，不是信条原文结构。</p>',
]

# quote chars for howto patterns
_LQ = "\u300c\u201c\""  # 「 “ "
_RQ = "\u300d\u201d\""  # 」 ” "
_RECITE = re.compile("点[" + _LQ + "]背诵版[" + _RQ + "][^。.<]{0,80}[。]?")
_RECITE_SCAN = re.compile("点[" + _LQ + "]背诵版")


def _move_into_about(h, blocks):
    if not blocks:
        return h
    insertion = "".join(blocks)
    mark = '<div class="about-body">'
    i = h.find(mark)
    if i >= 0:
        j = i + len(mark)
        return h[:j] + insertion + h[j:]
    about = (
        '<details class="about-page">'
        "<summary>关于本页 / 来源与说明</summary>"
        f'<div class="about-body">{insertion}</div></details>'
    )
    foot = h.find('<footer class="foot">')
    if foot >= 0:
        return h[:foot] + about + h[foot:]
    if "</main>" in h:
        return h.replace("</main>", about + "</main>", 1)
    return h + about


def _inside_about(h, pos):
    a = h.rfind('class="about-page"', 0, pos)
    if a < 0:
        return False
    end = h.find("</details>", a)
    return end < 0 or end >= pos


def _body_span(h):
    main = h.find("<main")
    if main < 0:
        main = 0
    about = h.find('class="about-page"', main)
    foot = h.find('<footer class="foot">', main)
    cands = [x for x in (about, foot, h.find("</main>", main), len(h)) if x is not None and x >= 0]
    return main, min(cands) if cands else len(h)


def _strip_body_notes(h):
    s, e = _body_span(h)
    body, tail = h[s:e], h[e:]
    about_bits = []

    def add(bit):
        k = re.sub(r"\s+", "", bit)
        if k and not any(re.sub(r"\s+", "", b) == k for b in about_bits):
            about_bits.append(bit)

    for rx in [
        re.compile(r'<p class="[^"]*"[^>]*>\s*来源标记[：:][^<]*</p>', re.I),
        re.compile(r'<small class="[^"]*"[^>]*>\s*来源标记[：:][^<]*</small>', re.I),
    ]:
        if rx.search(body):
            add(PROVENANCE_EXTRA[0])
            body = rx.sub("", body)
    if re.search(r"来源标记[：:]", body):
        add(PROVENANCE_EXTRA[0])
        body = re.sub(r"来源标记[：:][^。<]{0,100}[。]?", "", body)

    def cap_trim(m):
        t = m.group(0)
        if ("按经纬度" in t) or ("Natural Earth" in t) or ("不绘海岸线" in t):
            add(PROVENANCE_EXTRA[1])
            t = re.sub(r"（概念图：[^）]*）", "", t)
            t = re.sub(r"按经纬度投影[^；。]*[；。]?", "", t)
            t = re.sub(r"Natural Earth[^；。]*[；。]?", "", t)
        return t

    body = re.sub(r"<figcaption\b[^>]*>.*?</figcaption>", cap_trim, body, flags=re.S)

    if _RECITE_SCAN.search(body):
        add(PROVENANCE_EXTRA[2])
        body = _RECITE.sub("", body)
    if "拖动滑块" in body:
        add(PROVENANCE_EXTRA[3])
        body = re.sub(r"拖动滑块[：:][^。<]{0,80}[。]?", "", body)

    def mmap_leg(m):
        block = m.group(0)
        if re.search(r"颜色|图例|主题色", block):
            add(PROVENANCE_EXTRA[4])
            block = re.sub(r'<p class="[^"]*(?:leg|hint|note)[^"]*"[^>]*>.*?</p>', "", block, flags=re.S)
            block = re.sub(r'<div class="[^"]*mmap-leg[^"]*"[^>]*>.*?</div>', "", block, flags=re.S)
        return block

    body = re.sub(r'<div class="[^"]*mmap[^"]*"[^>]*>.*?</div>', mmap_leg, body, flags=re.S)
    h2 = h[:s] + body + tail
    if about_bits:
        h2 = _move_into_about(h2, about_bits)
    return h2


def _collapse_refx(h):
    def wrap(m):
        block = m.group(0)
        if "refx-gate" in block or "about-page" in block:
            return block
        if block.lstrip().startswith("<details"):
            return block.replace(" open", "", 1) if " open" in block[:100] else block
        title = "参考站互证（点击展开）"
        if "CCI" in block and "没有" in block:
            title = "CCI 上没有的部分（点击展开）"
        return f'<details class="refx-gate"><summary>参考站 · {title}</summary>{block}</details>'

    h = re.sub(
        r'<section\b[^>]*>\s*<h[34][^>]*>[^<]*(?:参考站互证|CCI\s*上没有)[^<]*</h[34]>.*?</section>',
        wrap,
        h,
        flags=re.S,
    )

    def close_open_ref(m):
        tag = m.group(0)
        if ("参考" in tag) or ("互证" in tag) or ("CCI" in tag) or ("rsrc" in tag):
            return tag.replace(" open", "", 1)
        return tag

    h = re.sub(r"<details[^>]*(?:rfx|refx|rsrc)[^>]*open[^>]*>", close_open_ref, h)
    return h


def _childq_notes(h, page):
    if page != "childq":
        return h
    notes = []

    def repl(m):
        raw = re.sub(r"<[^>]+>", "", m.group(0))
        raw = re.sub(r"\s+", " ", raw).strip()
        notes.append(f'<p class="about-prov">{raw}</p>')
        if "救恩教义" in raw or "sot-ordo" in m.group(0):
            return '<span class="chip refchip" title="对照救恩教义专题">救恩次序</span>'
        return '<span class="chip refchip" title="对照海德堡相关主日">HC</span>'

    h2, n = re.subn(
        r'<p class="cq-site"><b>本站注</b>[\s\S]*?</p>',
        repl,
        h,
    )
    if notes:
        h2 = _move_into_about(h2, notes)
    return h2

def _skip_and_h1(h, page, site):
    if 'class="skip-main"' not in h:
        skip = '<a class="skip-main" href="#main">跳到正文</a>'
        h = re.sub(r"<body([^>]*)>", r"<body\1>" + skip, h, count=1)
    if page in ("index", "home"):
        return h
    if re.search(r"<h1\b", h):
        return h
    m = re.search(r"<title>([^<]+)</title>", h)
    title = (m.group(1) if m else page).split("·")[0].strip()
    title = re.sub(r"\s*v20\d+.*$", "", title).strip()
    h1v = f'<h1 class="page-h1">{title}</h1>'
    if '<main id="main">' in h:
        h = h.replace('<main id="main">', '<main id="main">' + h1v, 1)
    elif "<main" in h:
        h = re.sub(r"(<main[^>]*>)", r"\1" + h1v, h, count=1)
    return h


def _page_h1_css(h):
    if "page-h1" in h and "data-t125-h1css" not in h:
        css = (
            '<style data-t125-h1css>.page-h1{position:absolute!important;width:1px!important;'
            'height:1px!important;padding:0!important;margin:-1px!important;overflow:hidden!important;'
            'clip:rect(0,0,0,0)!important;white-space:nowrap!important;border:0!important}</style>'
        )
        h = h.replace("</head>", css + "</head>", 1)
    return h



def _assets(h, page, site):
    if "assets/t121.css" in h and "assets/t125.css" not in h:
        m = re.search(r'<link rel="stylesheet" href="assets/t121\.css\?v=([^"]+)">', h)
        if m:
            ver = m.group(1)
            h = h.replace(
                m.group(0),
                m.group(0) + f'<link rel="stylesheet" href="assets/t125.css?v={ver}.t125">',
                1,
            )
        else:
            h = h.replace("</head>", '<link rel="stylesheet" href="assets/t125.css?v=t125"></head>', 1)
    if 'data-chain="' in h and ",t125" not in h:
        h = h.replace(
            't102,t106,t107,t112,t114,t117,t118,t119,t120,t121"',
            't102,t106,t107,t112,t114,t117,t118,t119,t120,t121,t125"',
            1,
        )
    if "assets/t125.js" not in h and "data-chain=" not in h:
        h = h.replace("</body>", '<script src="assets/t125.js?v=t125" defer></script></body>', 1)
    return h


def scan_body_notes(h, page=""):
    try:
        import t121
        hits = t121.scan_body_notes(h, page)
    except Exception:
        hits = []
    s, e = _body_span(h)
    body = h[s:e]
    extra_pats = [
        ("source_mark", re.compile(r"来源标记[：:]")),
        ("map_method", re.compile(r"按经纬度投影")),
        ("howto_recite", _RECITE_SCAN),
        ("howto_slider", re.compile(r"拖动滑块")),
        ("benzhu", re.compile(r"本站注[：:]")),
    ]
    for kind, rx in extra_pats:
        for m in rx.finditer(body):
            if _inside_about(h, s + m.start()):
                continue
            hits.append({"page": page, "kind": kind, "excerpt": body[m.start():m.start()+60].replace("\n", " ")})
    return hits




def _clamp_svg(h):
    """Force every SVG (and map images) to fluid width so phone QA sees no fixed overflow."""
    def svg_repl(m):
        tag = m.group(0)
        tag = re.sub(r'\s(?:width|height)="[^"]*"', '', tag)
        if 'preserveAspectRatio' not in tag:
            tag = tag.replace('<svg', '<svg preserveAspectRatio="xMidYMid meet"', 1)
        return tag.replace('<svg', '<svg width="100%"', 1)
    h = re.sub(r'<svg\b[^>]*>', svg_repl, h)
    def img_repl(m):
        tag = m.group(0)
        if 'width=' in tag:
            tag = re.sub(r'\swidth="[^"]*"', ' width="100%"', tag)
        else:
            tag = tag.replace('<img', '<img width="100%"', 1)
        return tag
    return re.sub(r'<img\b[^>]*class="[^"]*(?:geo|map|chart)[^"]*"[^>]*>', img_repl, h, flags=re.I)

def apply(h, page, site):
    try:
        h = _assets(h, page, site)
        h = _clamp_svg(h)
        h = _strip_body_notes(h)
        h = _collapse_refx(h)
        h = _childq_notes(h, page)
        h = _skip_and_h1(h, page, site)
        h = _page_h1_css(h)
        try:
            import t125_content as _c
            h = _c.inject_content(h, page, site)
        except Exception as e:
            print("t125 content", site, page, type(e).__name__, e)
    except Exception as e:
        print("t125 apply", site, page, type(e).__name__, e)
    return h
