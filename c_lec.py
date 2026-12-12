# -*- coding: utf-8 -*-
"""讲座／释义页：本站整理要点 + PDF 逐字全文，标明来源与印刷页码，与 CCI 原文分开。"""
import json, re, html as H
from pathlib import Path
from core import *
from c_common import *

DATA = json.load(open("data/lec-outlines.json", encoding="utf-8"))
_VDIR = Path("data/lec-verbatim")
VER = {k: json.loads((_VDIR / f"{k}.json").read_text(encoding="utf-8"))
       for k in ("hc", "dort", "bc") if (_VDIR / f"{k}.json").exists()}

EXTRA = []   # (key, filename, label, icon, html)
CHAIN = {}   # key -> (prev_key|None, next_key|None, hub_key)

def _cid(kind, it):
    """Stable unique section id (Dort/BC both used p{page} and collided)."""
    i = it["id"]
    if kind == "hc":
        return i
    prefix = {"dort": "lecd-", "bc": "lecb-"}[kind]
    return i if i.startswith(prefix) else prefix + i


def _ok(s):
    s = (s or "").strip()
    if not s or len(s) < 8:
        return ""
    if s[-1] not in "。！？；…」』）)":
        if len(s) < 40:
            return ""
        return ""
    return s

def _cite(page):
    return ""

def _compress_point(t, limit=72):
    """Essence-only: keep first complete clause, no invention."""
    t = re.sub(r"\s+", "", t) if False else re.sub(r"[ \t]+", " ", t).strip()
    # drop leading connective fluff for site summary voice
    t = re.sub(r"^(因此|所以|可见|总之|这就是说|换句话说|那么|于是)[，,]?", "", t)
    # cut at first sentence end within limit*1.4
    for sep in ("。", "；", "！", "？"):
        i = t.find(sep)
        if 12 <= i <= limit:
            return t[: i + 1]
    if len(t) <= limit:
        return t if t.endswith(tuple("。！？；…")) else (t + "。" if len(t) > 20 else t)
    # back up to last punctuation before limit
    cut = t[:limit]
    for sep in ("，", "、", " "):
        j = cut.rfind(sep)
        if j >= 20:
            cut = cut[:j]
            break
    return cut.rstrip("，、； ") + "…"


def _site_points(items, n=5):
    """3–5 concise site-written core points from outline scores (no new facts)."""
    scored = []
    seen = set()
    for it in items or []:
        t = _ok(it.get("text", "")) or (it.get("text") or "").strip()
        if len(t) < 10:
            continue
        k = re.sub(r"\s+", "", t)[:28]
        if k in seen:
            continue
        seen.add(k)
        scored.append((it.get("score") or 0, t))
    scored.sort(key=lambda x: (-x[0], len(x[1])))
    out = []
    for _, t in scored:
        c = _compress_point(t)
        if len(c) < 8:
            continue
        ck = re.sub(r"\s+", "", c)[:24]
        if any(ck == re.sub(r"\s+", "", x)[:24] for x in out):
            continue
        out.append(c)
        if len(out) >= n:
            break
    return out


def _pts(items, cls="lec-pts"):
    # legacy path for overview — keep short
    pts = _site_points(items, 4)
    if not pts:
        return ""
    lis = "".join(f"<li>{H.escape(t)}</li>" for t in pts)
    return f'<ul class="{cls}">' + lis + "</ul>"


def _qs(items):
    lis = []
    for it in items:
        t = (it.get("text") or "").strip()
        if len(t) < 4:
            continue
        lis.append(f'<li>{H.escape(t)} {_cite(it.get("page"))}</li>')
    return ('<div class="call app"><b>🧠 记忆提问</b><ol class="lec-q">' + "".join(lis) + "</ol></div>") if lis else ""


def _banner(kind, full=True):
    src = DATA["sources"][kind]
    kind_zh = "全文逐字" if full else "精华整理"
    return (
        f'<div class="lec-banner call note"><b>📚 {src["label"]}</b>'
        f'本页收录用户授权发布的讲座／释义 PDF 的<b>{kind_zh}</b>，并在每章之前附上本站整理的要点。'
        f'这不是信条原文，也不可代替 CCI《赞美手册》中文版。'
        f'来源：{H.escape(src["full"])}。</div>'
    )


_HEAD_OK = re.compile(
    r"^(第[一二三四五六七八九十百零0-9]+讲|第[一二三四五六七八九十]+条|主日\s*\d+|"
    r"阅读经文|问答题|思考题|讨论问题|总结|本讲小结|错谬反驳|谬误反驳|"
    r"第[一二三四五]项教义|第一部|第二部|第三部|历史|导论|引言|结语|"
    r"[一二三四五六七八九十]+[、．.]\s*\S{2,24}|[A-D][、．.]\s*\S{2,24})"
)


def _clean_heads(it):
    hs = []
    for h in it.get("headings") or []:
        t = (h.get("text") or "").strip()
        if not t or len(t) > 22 or "。" in t or "？" in t or "?" in t:
            continue
        if t[0] in "，。、；！？）)]”'" or re.match(r"^[了的也同局列人0-9（(]", t):
            continue
        if re.match(r"^[0-9]+[)）．.]", t) or t.startswith(("问答题", "思考题", "讨论问题", "深入思考")):
            continue
        if _HEAD_OK.match(t) or (4 <= len(t) <= 16 and not re.search(r"[，、；？?]", t)):
            hs.append(t)
    # dedupe
    out, seen = [], set()
    for t in hs:
        if t in seen:
            continue
        seen.add(t)
        out.append(t)
    return out[:8]


def _diagram(it, kind):
    """One compact structure SVG per lecture — essence only."""
    aid = H.escape(str(it.get("id") or "x"))
    title = H.escape(_chapter_title(it)[:24])
    heads = _clean_heads(it)[:5]
    if kind == "hc":
        steps = ["愁苦", "拯救", "感恩"]
        colors = ["#c27c7c", "#d4af37", "#81b29a"]
    elif kind == "dort":
        steps = ["神的公义", "恩典拣选", "基督代赎", "信心功效", "圣徒坚忍"]
        colors = ["#5aa9e6", "#d4af37", "#e07a5f", "#81b29a", "#9b8cff"]
    else:
        steps = ["神与启示", "人与罪", "基督", "教会", "末了"]
        colors = ["#5aa9e6", "#c27c7c", "#d4af37", "#81b29a", "#9b8cff"]
    # Prefer lecture-specific heads when available
    if len(heads) >= 3:
        steps = [re.sub(r"^[一二三四五六七八九十0-9]+[、．.\s]+", "", h)[:8] for h in heads[:5]]
        colors = (colors * 3)[: len(steps)]
    n = len(steps)
    w = max(320, n * 70)
    parts = [
        f'<figure class="lec-diagram" aria-label="本讲结构示意">'
        f'<svg viewBox="0 0 {w} 64" width="100%" height="64" role="img">'
    ]
    for i, (lab, col) in enumerate(zip(steps, colors)):
        x = 10 + i * (w - 20) / max(n, 1)
        cw = (w - 30) / max(n, 1) - 8
        parts.append(
            f'<rect x="{x:.1f}" y="14" width="{cw:.1f}" height="36" rx="8" fill="{col}" fill-opacity=".22" stroke="{col}" stroke-width="1.2"/>'
            f'<text x="{x + cw/2:.1f}" y="38" text-anchor="middle" font-size="11" fill="currentColor">{H.escape(lab)}</text>'
        )
        if i < n - 1:
            ax = x + cw + 2
            parts.append(
                f'<path d="M{ax:.1f} 32h6" stroke="{col}" stroke-width="1.5" marker-end="url(#lecArrow-{aid})"/>'
            )
    parts.append(
        f'<defs><marker id="lecArrow-{aid}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        '<path d="M0,0L10,5L0,10z" fill="#8aa0c8"/></marker></defs>'
    )
    parts.append(f'</svg><figcaption>本站结构示意 · {title}</figcaption></figure>')
    return "".join(parts)


def _summary(it, kind="hc"):
    """Refined site key-points, clearly labelled as not verbatim."""
    body = '<div class="lec-sum"><p class="lec-sum-label"><b>本站整理要点</b>（非逐字 · 欧陆改革宗正统要旨）</p>'
    body += _diagram(it, kind)
    hs = _clean_heads(it)
    if hs:
        ol = "".join(f"<li>{H.escape(t)}</li>" for t in hs)
        body += f'<div class="lec-struct"><b>结构大纲</b><ol>{ol}</ol></div>'
    pts = _site_points(it.get("points") or it.get("overview") or [], 5)
    if len(pts) < 3:
        pts = _site_points((it.get("overview") or []) + (it.get("points") or []), 5)
    if pts:
        body += "<p class='lec-k'>✨ 本站要点（3–5）</p><ul class='lec-pts'>" + "".join(
            f"<li>{H.escape(t)}</li>" for t in pts[:5]
        ) + "</ul>"
    body += _qs(it.get("questions") or [])
    body += "</div>"
    return body

def _fn_refs(text):
    """Mark in-text footnote callouts like '败坏。1他' without changing the characters."""
    def repl(m):
        return f'{m.group(1)}<sup class="lec-fnr">{m.group(2)}</sup>{m.group(3)}'
    return re.sub(r'([。，、；：”」）])(\d{1,2})([\u4e00-\u9fffA-Za-z“「（])', repl, text)

def _verbatim(ch):
    out = ['<div class="lec-verbatim">',
           '<div class="lec-flag src">讲座原文 · 逐字（仅整理断行与页眉页脚）</div>']
    for b in ch.get("blocks") or []:
        typ, text, page = b.get("type"), b.get("text") or "", b.get("page")
        if typ == "pg":
            aid=H.escape(str(ch.get("aid") or ch["id"]))
            out.append(f'<span id="{aid}-p{page}" hidden></span>')
            continue
        # join hard PDF line-breaks: no leftover newlines inside a block
        text = "".join(ln.strip() for ln in text.splitlines())
        esc = _fn_refs(H.escape(text))
        if typ == "h":
            out.append(f'<h5>{esc}</h5>')
        elif typ == "q":
            out.append(f'<blockquote class="lec-q">{esc}</blockquote>')
        elif typ == "li":
            out.append(f'<ul><li>{esc}</li></ul>')
        elif typ == "fn":
            out.append(f'<p class="lec-fn">📝 {esc}</p>')
        else:
            # merge mid-sentence continuation into the previous <p>
            if out and out[-1].startswith("<p>") and out[-1].endswith("</p>"):
                prev = out[-1][3:-4]
                end = prev.rstrip()[-1:] if prev.rstrip() else "。"
                if end not in "。！？；…」』）":
                    joiner = "" if (prev and esc and (ord(prev[-1])>127 or ord(esc[0])>127)) else " "
                    out[-1] = f"<p>{prev}{joiner}{esc}</p>"
                    continue
            out.append(f'<p>{esc}</p>')
    src = (ch.get("source") or "").strip()
    if src:
        out.append(f'<p class="lec-src">出处：{H.escape(src)}。</p>')
    out.append("</div>")
    return "".join(out)

def _chapter_title(it):
    title = it["title"]
    if it.get("lecture"):
        title = f'第{it["lecture"]}讲　{title}'
    return title

def _sec_full(it, ch, icon="book", kind="hc"):
    rng = (f'第 {it["page_start"]}–{it["page_end"]} 页'
           if it["page_start"] != it["page_end"] else f'第 {it["page_start"]} 页')
    body = _summary(it, kind) + _verbatim(ch)
    return L3(_cid(kind, it), _chapter_title(it), body, icon=icon)

def _book_toc(kind, groups, items, vmap, files):
    """In-page multi-level expandable TOC."""
    out = ['<nav class="lec-toc" aria-label="本书目录">']
    for gid, gtitle, pred, ico, filename in groups:
        kids = [it for it in items if pred(it)]
        out.append(f'<details open><summary>{H.escape(gtitle)}</summary><ol>')
        for it in kids:
            href = f'{filename}#{_cid(kind, it)}'
            out.append(f'<li><a href="{href}">{H.escape(_chapter_title(it))}</a>')
            heads = [h for h in it.get("headings") or [] if h.get("text") and len(h["text"]) < 28 and "。" not in h["text"]]
            if heads:
                out.append("<ol>")
                for h in heads[:8]:
                    out.append(f'<li>{H.escape(h["text"])}</li>')
                out.append("</ol>")
            out.append("</li>")
        out.append("</ol></details>")
    out.append("</nav>")
    return "".join(out)

def _register_groups(kind, hub, hub_num, groups, items, icon_default, vmap):
    """Build one file per group, register EXTRA/CHAIN, return (group_cards_html)."""
    # map id -> chapter verbatim
    vchap = {c["id"]: c for c in vmap.get("chapters", [])}
    file_keys = []
    cards = []
    saved_f, saved_c2 = CUR["f"], CUR["c2"]
    for gid, gtitle, pred, ico, filename in groups:
        kids = [it for it in items if pred(it)]
        if not kids:
            continue
        key = filename.replace(".html", "")
        CUR["f"] = filename
        def _ch(it):
            ch = dict(vchap.get(it["id"], {"id": it["id"], "blocks": [],
                       "page_start": it["page_start"], "page_end": it["page_end"],
                       "source": it.get("source") or ""}))
            ch["aid"] = _cid(kind, it)
            return ch
        chunk = "".join(_sec_full(it, _ch(it), ico, kind=kind)
                        for it in kids)
        body = L2(gid, "", gtitle, chunk)
        # slim header for the chapter file (no second L1 — stays under the hub TOC)
        first, last = kids[0], kids[-1]
        lead = f'本册分组：{gtitle}。'
        html = (f'<p class="lec-crumb"><a href="{hub}.html">返回{hub_num}、目录</a> · {H.escape(gtitle)}</p>'
                f'<p class="lead">{lead}</p>' + body)
        EXTRA.append((key, filename, f'{hub_num} {gtitle}', ico, html))
        file_keys.append(key)
        nch = len(kids)
        cards.append((ico, gtitle,
                      f'{nch} 章',
                      filename))
    CUR["f"], CUR["c2"] = saved_f, saved_c2
    for i, key in enumerate(file_keys):
        prev = file_keys[i-1] if i else None
        nxt = file_keys[i+1] if i+1 < len(file_keys) else None
        CHAIN[key] = (prev, nxt, hub)
    # group cards on the hub
    grid = '<div class="grid g3">' + "".join(
        f'<a class="card vcard" href="{href}" style="--c:#d4af37"><div class="ct"><span>{ic(ico,"ic")}</span>{H.escape(title)}</div><p>{H.escape(desc)}</p></a>'
        for ico, title, desc, href in cards
    ) + "</div>"
    return grid

def _hub(kind, l1_id, num, title, ico, lead, groups, items, extra_intro=""):
    vmap = VER[kind]
    files = [g[4] for g in groups]
    b = _banner(kind, full=True)
    b += extra_intro
    b += '<p class="lec-k">本书目录</p>'
    b += _book_toc(kind, groups, items, vmap, files)
    b += '<p class="lec-k">分组阅读</p>'
    b += _register_groups(kind, l1_id, num, groups, items, ico, vmap)
    return L1(l1_id, num, title, ico, lead, b)

# ---------- grouping ----------
def _hc_lecture_in(it, names):
    return it.get("lecture") in names

def part_lec_hc():
    items = DATA["hc"]
    groups = [
        ("lech-intro", "介绍", lambda it: it.get("lecture") in {"一", "二"}, "book", "lec-hc-intro.html"),
        ("lech-m1", "第一部　愁苦（主日 1–4）", lambda it: it.get("lecture") in {"三", "四", "五", "六"}, "alert", "lec-hc-m1.html"),
        ("lech-m2a", "第二部　得救（上）（主日 5–25）", lambda it: it.get("lecture") in {
            "七", "八", "九", "十", "十一", "十二", "十三", "十四", "十五", "十六", "十七", "十八", "十九"}, "heart", "lec-hc-m2a.html"),
        ("lech-cov", "圣约（上／下）", lambda it: it.get("lecture") in {"二十", "二十一"}, "link", "lec-hc-cov.html"),
        ("lech-m2b", "第二部　得救（下）（主日 26–31）", lambda it: it.get("lecture") in {
            "二十二", "二十三", "二十四", "二十五", "二十六"}, "heart", "lec-hc-m2b.html"),
        ("lech-m3a", "第三部　感恩（上）（主日 32–38）", lambda it: it.get("lecture") in {
            "二十七", "二十八", "二十九", "三十", "三十一", "三十二", "三十三", "三十四", "三十五", "三十六"}, "flame", "lec-hc-m3a.html"),
        ("lech-m3b", "第三部　感恩（下）（主日 39–52）", lambda it: it.get("lecture") in {
            "三十七", "三十八", "三十九", "四十", "四十一", "四十二", "四十三", "四十四", "四十五", "四十六",
            "四十七", "四十八", "四十九", "五十", "五十一", "五十二", "五十三"}, "flame", "lec-hc-m3b.html"),
    ]
    intro = flow([
        ("介绍", "为何需要要理问答", "#d4af37"),
        ("愁苦", "主日 1–4　知罪", "#e07a5f"),
        ("得救", "主日 5–31　中保·信心·圣礼", "#5aa9e6"),
        ("圣约", "约与洗礼的连接", "#a78bfa"),
        ("感恩", "主日 32–52　律法与主祷文", "#81b29a"),
    ])
    intro += key("抓住一条线：<b>用神所规定的方法敬拜神</b>，而不是按自己的方法；要理问答是教会用圣经教义牧养人的工具，不能代替圣经，却帮助人记住圣经的核心。对照 CCI 原文见" + '<a href="hct.html">第七部分</a>。')
    intro += note("本页目录覆盖全部 53 讲（52 主日，另加「圣约」上下两讲）。每讲先给出本站整理要点，再给出讲座逐字原文。")
    intro += app('回到深读页：<a href="hc.html">二、海德堡要理问答深读</a> · 原文：<a href="hct.html">七、HC 原文</a>。')
    return _hub("hc", "lec-hc", "十三", "海德堡要理问答讲座", "heart",
                "中国改革宗圣经学院 53 讲：按愁苦—得救—感恩排列。",
                groups, items, intro)

def _dort_group(it):
    p = it["page_start"]
    if it["id"] == "hist" or p < 13:
        return "hist"
    if p < 85:
        return "h1"
    if p < 123:
        return "h2"
    if p < 211:
        return "h34"
    if it["id"] == "sum" or p >= 291:
        return "sum"
    return "h5"

def part_lec_dort():
    items = DATA["dort"]
    groups = [
        ("lecd-hist-g", "历史回顾：从伯拉纠到多特大会", lambda it: _dort_group(it) == "hist", "clock", "lec-dort-hist.html"),
        ("lecd-h1", "第一项　论神的拣选与弃绝", lambda it: _dort_group(it) == "h1", "scale", "lec-dort-h1.html"),
        ("lecd-h2", "第二项　论基督的死和人藉此而得的救赎", lambda it: _dort_group(it) == "h2", "heart", "lec-dort-h2.html"),
        ("lecd-h34", "第三、四项　论人的败坏、向神归正及其方法", lambda it: _dort_group(it) == "h34", "alert", "lec-dort-h34.html"),
        ("lecd-h5", "第五项　真信徒能持守信仰", lambda it: _dort_group(it) == "h5", "shield", "lec-dort-h5.html"),
        ("lecd-sum-g", "总结", lambda it: _dort_group(it) == "sum", "flame", "lec-dort-sum.html"),
    ]
    intro = flow([
        ("历史", "阿米念与抗辩书", "#e07a5f"),
        ("拣选", "第一项", "#d4af37"),
        ("救赎", "第二项", "#5aa9e6"),
        ("归正", "第三、四项", "#e07a5f"),
        ("保守", "第五项", "#81b29a"),
    ])
    intro += key("记忆口诀仍是后来的 TULIP，但本讲座按信经本身的顺序讲解：<b>父的拣选、子的救赎、灵的归正、三一神的保守</b>。对照 CCI 原文见" + '<a href="dtt.html">第九部分</a>。')
    intro += note("作者亚瑟·范·德尔登。每条先给出本站整理要点，再给出讲座逐字原文；信经正文仍以 CCI 逐字文本为准。")
    intro += app('回到深读页：<a href="dort.html">四、多特信经深读</a> · 原文：<a href="dtt.html">九、Dort 原文</a>。')
    return _hub("dort", "lec-dort", "十四", "靠主夸口：多特信经学习", "scale",
                "亚瑟·范·德尔登《靠主夸口》：按五项教义排列。",
                groups, items, intro)

def _bc_group(it):
    p = it["page_start"]
    title = it["title"]
    if p < 11:
        return "intro"
    order = [
        ("第一条", "god"), ("第二条", "god"), ("第三条", "god"), ("第四条", "god"),
        ("第五条", "god"), ("第六条", "god"), ("第七条", "god"), ("第八", "god"),
        ("第十条", "god"), ("第十一条", "god"),
        ("第十二条", "creat"), ("第十三条", "creat"), ("第十四条", "creat"),
        ("第十五条", "creat"),
        ("第十六条", "christ"), ("第十七条", "christ"), ("第十八条", "christ"),
        ("第十九条", "christ"), ("第二十条", "christ"), ("第二十一条", "christ"),
        ("第二十二条", "christ"), ("第二十三条", "christ"), ("第二十四条", "christ"),
        ("第二十五条", "christ"), ("第二十六条", "christ"),
        ("第二十七条", "church"), ("第二十八条", "church"), ("第二十九条", "church"),
        ("第三十条", "church"), ("第三十一条", "church"), ("第三十二条", "church"),
        ("第三十三条", "end"), ("第三十四条", "end"), ("第三十五条", "end"),
        ("第三十六条", "end"), ("第三十七条", "end"),
    ]
    for pref, g in order:
        if title.startswith(pref):
            return g
    return "end"

def part_lec_bc():
    items = DATA["bc"]
    groups = [
        ("lecb-intro", "为何学习，以及历史背景", lambda it: _bc_group(it) == "intro", "clock", "lec-bc-intro.html"),
        ("lecb-god", "论神与启示（第 1–11 条）", lambda it: _bc_group(it) == "god", "book", "lec-bc-god.html"),
        ("lecb-creat", "创造、护理、人的堕落（第 12–15 条）", lambda it: _bc_group(it) == "creat", "map", "lec-bc-creat.html"),
        ("lecb-christ", "基督与救恩（第 16–26 条）", lambda it: _bc_group(it) == "christ", "heart", "lec-bc-christ.html"),
        ("lecb-church", "教会与治理（第 27–32 条）", lambda it: _bc_group(it) == "church", "church", "lec-bc-church.html"),
        ("lecb-end", "圣礼、政府与末日（第 33–37 条）", lambda it: _bc_group(it) == "end", "flame", "lec-bc-end.html"),
    ]
    intro = flow([
        ("神与启示", "1–11", "#5aa9e6"),
        ("创造与堕落", "12–15", "#81b29a"),
        ("基督与救恩", "16–26", "#d4af37"),
        ("教会", "27–32", "#e07a5f"),
        ("圣礼与末事", "33–37", "#6bb8d6"),
    ])
    intro += key("德布利写信条，是要在逼迫中向国王与世人表明：改革宗信徒是<b>按圣经告白信仰的守法子民</b>，不是叛乱者。对照 CCI 原文见" + '<a href="bct.html">第八部分</a>。')
    intro += note("作者克莱伦斯·鲍曼。37 条及两篇导论均收录逐字全文；每章先给出本站整理要点，再给出释义原文。")
    intro += app('回到深读页：<a href="bc.html">三、比利时信条深读</a> · 原文：<a href="bct.html">八、BC 原文</a>。')
    return _hub("bc", "lec-bc", "十五", "比利时信条释义", "scroll",
                "克莱伦斯·鲍曼《比利时信条》释义：按 37 条排列。",
                groups, items, intro)
