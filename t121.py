"""Pagewide layout updates, reference notes, and five-view module maps."""
import re
from html import escape, unescape

from extra import ic
from mmap5 import _panes
from t119 import _cut_tag

COLORS = ("#5aa9e6", "#65ae94", "#cca252", "#b584cf", "#ce796a")
VIEWS = (
    ("fit", "一屏图块"),
    ("full", "完整标题"),
    ("parts", "内容分组"),
    ("story", "阅读顺序"),
    ("heat", "关键词谱"),
)


def _plain(value):
    value = re.sub(r'<span class="(?:n3?|l3t)"[^>]*>.*?</span>', "", value, flags=re.S)
    value = re.sub(r"<svg\b.*?</svg>", "", value, flags=re.S)
    return " ".join(unescape(re.sub(r"<[^>]+>", "", value)).split())


def _original_notes(page):
    if page.startswith("lec-"):
        return '<p>讲座原文按获授权的原书目录分篇。网页版整理断行及页眉页脚；讲解提要与原书正文分别呈现。加粗、底纹与下划线属于阅读标注。</p>'
    return ""


def _notes(h, page):
    out = []
    a = h.find('<details class="about-page">')
    if a != -1:
        a, b = _cut_tag(h, a, "details")
        if b > a:
            now = h[a:b]
            match = re.search(r'<div class="about-body">(.*)</div>\s*</details>$', now, re.S)
            if match:
                out.append(match[1])
                h = h[:a] + h[b:]
    # Only editorial chrome is moved here; the typeset original runs are untouched.
    if page.startswith("lec-"):
        h = h.replace("讲座原文 · 逐字（仅整理断行与页眉页脚）", "讲座原文")
        h = h.replace("本站整理要点 · 非逐字", "讲解提要")
    note = _original_notes(page)
    if note:
        out.append(note)
    if page == "index":
        h = h.replace("三项联合信条与所有引文<b>逐字取自 CCI《赞美手册》中文版</b>。", "从经文到信条，从信条到教会生活。")
        for long, short in (
            ("中国改革宗圣经学院 53 讲全文逐字＋本站要点（讲座材料，非 CCI 原文）", "中国改革宗圣经学院 53 讲"),
            ("范·德尔登《靠主夸口》全文逐字＋本站要点（讲解材料，非 CCI 原文）", "范·德尔登《靠主夸口》"),
            ("鲍曼《比利时信条》释义全文逐字＋本站要点（释义材料，非 CCI 原文）", "鲍曼《比利时信条》释义"),
            ("海德堡 53 讲、多特《靠主夸口》、比利时信条释义的逐字全文与本站要点；均注明页码，与 CCI 原文分开。", "海德堡 53 讲、多特《靠主夸口》、比利时信条释义。"),
        ):
            h = h.replace(long, short)
    first_leads = {
        "hct": "按主日研读 129 问。先看记忆地图，再从唯一的安慰读到感恩生活。",
        "bct": "按七组研读 37 条信条，从神与启示到基督再来。",
        "dtt": "沿拣选、赎罪、归正与持守研读正论及驳误。",
        "creedsx": "先共读三大信经，再按条背诵、比较与复述。",
    }
    if page in first_leads:
        original_lead = re.search(r'<p class="lead">.*?</p>', h, re.S)
        if original_lead:
            out.append(original_lead[0])
            h = h[:original_lead.start()] + '<p class="lead">' + first_leads[page] + '</p>' + h[original_lead.end():]
    if page == "sources":
        h = h.replace("哪些是、哪些是转述、哪些在 CCI 上没有找到。", "原文、转述与缺项的查核索引。")
    if page == "memory":
        h = h.replace("下图按 CCI 中文原文逐字计数（构建时统计）：", "")
        out.append('<p>关键词频率取自 CCI 中文原文的字面计数。</p>')
    if page == "index":
        out.append('<p>史地阅读来源：<a href="https://www.ub.uni-heidelberg.de/ausstellungen/625jahre2011/exponate/sektion1/03_07.html">海德堡大学图书馆</a> · <a href="https://www.leidenspecialcollectionsblog.nl/articles/the-confession-de-foy-of-the-walloon-churches-in-the-united-provinces-of-15">莱顿大学瓦隆教会档案</a> · <a href="https://www.hofvannederland.nl/collectie/synode-van-dordrecht/">多德雷赫特博物馆</a> · <a href="https://id.rijksmuseum.nl/200495003">荷兰国立博物馆藏版画 RP-P-OB-80.848</a>（公有领域）。</p>')
    if out:
        details = '<details class="about-page"><summary>关于本页 · 来源与说明</summary><div class="about-body">' + "".join(out) + '</div></details>'
        h = h.replace('<footer class="foot"', details + '<footer class="foot"', 1)
    return h


def _module_links(body, page):
    if page == "index":
        return [("#field-lab", "历史地理与圣约读法")] + [(href, _plain(title)) for href, title in re.findall(r'<a class="step" href="([^"]+)"[^>]*>.*?<b>(.*?)</b>', body, re.S)]
    # Chapter hubs have a native book index. Its destinations are more useful than the cover.
    if re.fullmatch(r'lec-(hc|dort|bc)|sot', page):
        section = re.search(r'<nav class="lec-toc".*?</nav>', body, re.S)
        if section:
            links = re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', section[0], re.S)
            result = [(url, _plain(label)) for url, label in links if url and _plain(label)]
            if result:
                return list(dict.fromkeys(result))
        if page == "sot":
            return [
                ("sot-sola.html", "五个唯独"), ("sot-tulip.html", "救恩五要点"),
                ("sot-law.html", "律法与福音"), ("sot-ordo.html", "称义、成圣与果子"),
            ]
    section_level = "l3" if page.startswith("lec-") else "l2"
    entries = re.findall(r'<section class="' + section_level + r'\b[^"]*" id="([^"]+)">\s*<h[234]\b[^>]*>(.*?)</h[234]>', body, re.S)
    result = [("#" + ident, _plain(title)) for ident, title in entries if _plain(title)]
    return list(dict.fromkeys(result))


def _subject(title):
    for key, name, icon, terms in (
        (0, "根基与启示", "book", r"圣经|正典|启示|权威|神学|纲要|导读|前言|介绍|来源"),
        (1, "圣约与救恩", "cross", r"圣约|创造|基督|救赎|称义|恩典|保守|赎罪|圣灵|律法|福音|拣选|归正|堕落|败坏"),
        (2, "历史与认信", "scroll", r"历史|信经|信条|多特|海德堡|威斯敏斯特|比较|制度|文化|时代"),
        (3, "教会与敬拜", "church", r"教会|职分|祷告|敬拜|洗礼|圣餐|圣礼|诫命|纪律"),
    ):
        if re.search(terms, title):
            return key, name, icon
    return 4, "操练与应用", "heart"


def _module_map(entries, page):
    if not entries:
        return ""
    prefix = "module-map-" + page
    tiles, list_items, story, keywords, groups = [], [], [], [], {}
    for number, (href, title) in enumerate(entries,1):
        key, subject, symbol = _subject(title)
        color = COLORS[key]
        graphic = ic(symbol, "ic sm")
        short = re.sub(r"^第[一二三四五六七八九十百0-9]+(?:条|讲|章|部分)[\s·：:　]*", "", title)
        short = short or title
        tile = f'<a class="icm-t icm-fit-t mod-tile" href="{escape(href)}" style="--c:{color}">{graphic}<b>{number}</b><small>{escape(short)}</small></a>'
        tiles.append(tile)
        list_items.append(f'<li><a href="{escape(href)}">{graphic}<span>{escape(title)}</span></a></li>')
        story.append(f'<li><a href="{escape(href)}"><b>{number}</b>{graphic}<span>{escape(short)}</span></a></li>')
        keywords.append(f'<a class="mmap-kw" style="--c:{color}" href="{escape(href)}">{graphic}<span>{escape(short)}</span></a>')
        groups.setdefault((key,subject), []).append(tile)
    fit = '<div class="icm-g icm-fit mod-grid">' + ''.join(tiles) + '</div>'
    full = '<ol class="mod-full">' + ''.join(list_items) + '</ol>'
    parts = '<div class="mod-groups">' + ''.join(
        f'<section class="mod-band" style="--c:{COLORS[key]}"><h4>{escape(subject)}</h4><div class="icm-g icm-fit mod-grid">{"".join(items)}</div></section>'
        for (key,subject),items in sorted(groups.items())
    ) + '</div>'
    journey = '<ol class="mod-story">' + ''.join(story) + '</ol>'
    terms = '<div class="mmap-kws">' + ''.join(keywords) + '</div>'
    tabs = ''.join(
        f'<button class="mmap-tab{" on" if i==0 else ""}" type="button" role="tab" id="{prefix}-{name}" aria-controls="{prefix}-{name}-pane" data-pane="{name}" aria-selected="{str(i==0).lower()}">{label}</button>'
        for i,(name,label) in enumerate(VIEWS)
    )
    views = _panes(zip((key for key,_ in VIEWS),(fit,full,parts,journey,terms)), prefix)
    return (f'<div id="{prefix}" class="mmap module-map" data-mmap="module"><div class="mmap-h">{ic("map","ic sm")}<b>本页记忆地图</b></div>'
            f'<div class="mmap-tabs" role="tablist" aria-label="记忆地图模式">{tabs}</div>{views}</div>')


def _add_maps(h,page):
    start = h.find('<main id="main">')
    end = h.find('<nav class="pager"', start)
    if start == -1 or end == -1:
        return h
    body = h[start:end]
    if len(re.findall(r'\bdata-mmap="', body)):
        return h
    content = _module_map(_module_links(body,page),page)
    if not content:
        return h
    if page == "index":
        where = h.find('</header>', start)
        where += len('</header>') if where >= 0 else 0
    else:
        if '<header class="l1h' in body:
            where = h.find('</header>', start) + len('</header>')
        else:
            heading = re.search(r'<section class="l2\b[^>]*>\s*<h3\b[^>]*>.*?</h3>', body, re.S)
            where = start + heading.end() if heading else -1
    if where < start or where >= end:
        return h
    return h[:where]+content+h[where:]


def _history():
    events = (
        ("scroll", "1561 · 图尔奈", "认信使教会可辨认",
         "南尼德兰的法语改革宗面对迫害。共同告白让分散会众说明所信，也让当局可以按文献判断其信仰。",
         "bc.html#bcd-map", "读比利时信条的结构"),
        ("book", "1563 · 海德堡", "教理使信仰可传授",
         "普法尔茨的选侯、大学与教会协作。海德堡把罪苦、拯救与感恩写成问答，使同一教导进入学校、家庭和讲台。",
         "hc.html#hcd-geo", "看海德堡地理"),
        ("church", "1580 · 安特卫普", "跨语言群体共同认信",
         "瓦隆教会总会采纳德布利的告白。南方讲法语的信徒迁入北方后仍按本族语言敬拜，共同文本帮助分散教会维系认信及牧职责任。",
         "bc.html#bcd-tl", "读传播时间线"),
        ("scale", "1618–1619 · 多德雷赫特", "争议进入共同判断",
         "十二年休战期间，联省共和国既面对政治分歧，也面对教义争议。国际总会回应抗辩；把拣选、赎罪、归正和持守放回福音宣讲中。",
         "dort.html#dd-tulip", "对照五项争论"),
    )
    tiles = "".join(
        f'<details class="field-step"><summary>{ic(icon,"ic sm")}<span><small>{escape(place)}</small><b>{escape(title)}</b></span></summary>'
        f'<p>{escape(text)}</p><a href="{href}">{escape(link)} →</a></details>'
        for icon,place,title,text,href,link in events
    )
    return ('<section class="field-lab" id="field-lab"><h2>信条怎样进入一地的教会生活</h2>'
            '<p>沿图尔奈、海德堡、安特卫普、多德雷赫特，追踪认信、教理、迁徙与共同辨明。</p>'
            '<div class="field-grid">' + tiles + '</div><div class="field-archive">'
            '<figure><img src="assets/dort-engraving.webp" width="900" height="473" loading="lazy" decoding="async" alt="多特大会会场版画"><figcaption>后世所绘多特大会会场，约 1696–1700。</figcaption></figure>'
            '<article><h3>圣约阅读的三个问题</h3><ol><li><b>谁立应许</b> · 创世记 17 章以神主动立约开始。</li><li><b>谁成全应许</b> · 希伯来书 8 章把新约的中保与基督连在一起。</li><li><b>怎样领受</b> · 使徒行传 2:38–39 把应许、悔改、洗礼与圣灵置于同一福音呼召。</li></ol>'
            '<p>对照海德堡 65–74 问、比利时信条 33–35 条和多特第三／四项第 17 条。记住应许、记号、信心和圣灵各自所指。</p></article></div>'
            '<details class="field-video"><summary>播放 32 秒 · 三地认信路线</summary>'
            '<video controls playsinline preload="none" poster="assets/route-poster.jpg" width="960" height="540" aria-label="图尔奈、海德堡与多德雷赫特的三地历史路线"><source src="assets/route.mp4" type="video/mp4"></video>'
            '<p>图尔奈公开认信，海德堡共同教导，多德雷赫特辨明福音与恩典。</p></details></section>')


def apply(h,page,site):
    if site != "tfu":
        return h
    h = _notes(h,page)
    h = _add_maps(h,page)
    if page == "index":
        h = h.replace('<section class="l2 reveal" id="idx-vis">', _history() + '<section class="l2 reveal" id="idx-vis">', 1)
    h = h.replace('</head>', '<link rel="stylesheet" href="assets/t121.css?v=20261201-29"></head>', 1)
    h = h.replace('</body>', '<script src="assets/t121.js?v=20261201-29" defer></script></body>', 1)
    return h
