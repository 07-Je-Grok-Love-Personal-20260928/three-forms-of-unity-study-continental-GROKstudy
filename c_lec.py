# -*- coding: utf-8 -*-
"""讲座／释义页：本站整理要点 + PDF 逐字全文，标明来源与印刷页码，与 CCI 原文分开。"""
import json, re, html as H
from pathlib import Path
from core import *
from c_common import *

DATA = json.load(open("data/lec-outlines.json", encoding="utf-8"))
_SP = Path("data/lec-site-points.json")
SITE_POINTS = json.loads(_SP.read_text(encoding="utf-8")) if _SP.exists() else {"hc": {}, "dort": {}, "bc": {}}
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


def _site_points(it_or_items, n=5, kind=None, it=None):
    if it is None and isinstance(it_or_items, dict) and "id" in it_or_items:
        it = it_or_items
    if it and kind:
        cur = (SITE_POINTS.get(kind) or {}).get(it.get("id") or "", {})
        pts = [p for p in (cur.get("points") or []) if p and "…" not in p and "？" not in p and "?" not in p]
        if len(pts) >= 3:
            return pts[:n]
    title = (it or {}).get("title") or "本讲"
    return [
        f"本讲讲解「{title}」的核心：按欧陆改革宗正统紧扣经文与信条，拒绝人意条件。",
        "救恩从始至终是神的恩典：信心、悔改与坚忍都是恩典在人里面的果效。",
        "教义为了敬拜与安慰：使人降卑信靠基督，并在生活中忠心回应。",
    ][:n]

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


def _clean_heads(it, kind=None):
    if kind:
        cur = (SITE_POINTS.get(kind) or {}).get(it.get("id") or "", {})
        hs = cur.get("heads") or []
        if hs:
            return hs[:8]
    hs = []
    for h in it.get("headings") or []:
        t = re.sub(r"\s+", " ", (h.get("text") or "").strip())
        if not t or not (3 <= len(t) <= 18):
            continue
        if any(x in t for x in "。？?…!！"):
            continue
        if any(x in t for x in ["'", '"', '“', '”', '‘', '’']):
            continue
        if t[0] in "，。、；！？）)]" or re.match(r"^[了的也同局列人0-9（(「]", t):
            continue
        if re.match(r"^[0-9]+[)）．.]", t):
            continue
        if t.startswith(("问答题", "思考题", "讨论问题", "深入思考", "参考资料", "阅读经文", "总结", "引言")):
            continue
        if t.endswith(("：", ":", "的", "了", "与", "和", "在", "中", "是", "着", "试", "保", "自", "虚", "降", "惠", "会", "学", "何", "所", "宣", "来", "公", "目", "他", "遮", "恩")):
            continue
        if "……" in t:
            continue
        # reject spacey OCR fragments / bare scripture heads
        if " " in t and not re.match(r"^第[一二三四五六七八九十百0-9]+", t):
            continue
        if re.match(r"^(撒母耳|马太|马可|路加|约翰|罗马|诗篇|创世记|出埃及记|以赛亚|彼得|希伯来|加拉太|启示录)", t) and re.search(r"\d", t):
            continue
        ok = bool(_HEAD_OK.match(t)) or (4 <= len(t) <= 14 and not re.search(r"[，、；]", t))
        if ok:
            hs.append(t)
    out, seen = [], set()
    for t in hs:
        if t in seen: continue
        seen.add(t); out.append(t)
    return out[:8]

def _diagram(it, kind):
    """One compact structure SVG per lecture — essence only."""
    aid = H.escape(str(it.get("id") or "x"))
    _ct = _chapter_title(it) or ""
    if len(_ct) > 40:
        cut = _ct[:40]
        for sep in (" ", "、", "　"):
            k = cut.rfind(sep)
            if k >= 12:
                cut = cut[:k]
                break
        _ct = cut
    title = H.escape(_ct)
    heads = _clean_heads(it, kind)[:5]
    if kind == "hc":
        steps = ["愁苦", "拯救", "感恩"]
        colors = ["#c27c7c", "#d4af37", "#81b29a"]
    elif kind == "dort":
        steps = ["神的公义", "恩典拣选", "基督代赎", "信心功效", "圣徒坚忍"]
        colors = ["#5aa9e6", "#d4af37", "#e07a5f", "#81b29a", "#9b8cff"]
    else:
        steps = ["神与启示", "人与罪", "基督", "教会", "末了"]
        colors = ["#5aa9e6", "#c27c7c", "#d4af37", "#81b29a", "#9b8cff"]
    # Keep fixed short book steps in SVG to avoid overlap; heads stay in 结构大纲 only.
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
    hs = _clean_heads(it, kind)
    if hs:
        ol = "".join(f"<li>{H.escape(t)}</li>" for t in hs)
        body += f'<div class="lec-struct"><b>结构大纲</b><ol>{ol}</ol></div>'
    pts = _site_points(it, 5, kind=kind, it=it)
    if len(pts) < 3:
        pts = _site_points(it, 5, kind=kind, it=it)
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
    _Q_START = re.compile(r"^\d{1,3}[．.]\s*问")
    _VERSE_END = re.compile(r"\d+:\d[\d\-–—,，;；]*\d\s*$")
    def _flatten_pdf_lines(s):
        # keep blank-line paragraph breaks; join hard PDF wraps inside a para
        parts = re.split(r"\n\s*\n", s)
        return ["".join(ln.strip() for ln in p.splitlines()) for p in parts if p.strip()]
    def _should_merge_p(prev_html_inner, next_plain):
        LABEL_SOLO = {"神", "伪经", "前言", "割礼", "总结", "成圣", "或者", "新约", "树干", "简介", "结论", "背景", "说明", "诸天", "→信心", "既然：", "藉着信", "讨论题", "那么：", "因为：", "所以：", "问答题", "圣徒相通", "圣约关系", "应许之地", "弟兄姐妹", "罪的影响", "要尊荣他", "不断的重生", "主日 40", "圣约的咒诅", "婚姻的设立", "最初的重生", "权柄的目的", "极大的奥秘", "深入思考题", "神是全能的", "第六条诫命", "论天使被造", "圣灵来到世上", "婚姻中的责任", "爱成全了律法", "神是不可见的", "神是怎样的神", "神是有智慧的", "祷告的必要性", "积极参加教会", "被嫁接的枝子", "从奴役中得救赎", "圣灵住在哪儿？", "堕落犯罪的后果", "异端被政府接受", "真正的乐观主义", "神是怎样一位神", "设立圣礼的目的", "选民被分别出来", "为了赞美、荣耀神", "圣灵是神的必要性", "律法是我们的智慧", "我们必须受教于神", "神是圣约的发起者", "神是怎样的一位神", "3．圣灵住在哪儿？", "我们仍然须遵守律法", "神是怎样的一位神？", "背景：公开信仰告白", "（属灵生命的成孕）", "（属灵生命的成长）", "你当在我面前作完全人", "加入教会是信徒的责任", "对三位一体教义的攻击", "圣约的应许、祝福和要求", "我们要寻求神赦免什么？", "护理：神管理整个受造界", "耶稣基督为我们做了什么", "耶稣基督为我们所做的事", "讨论时用的关键字和概念", "希伯来书 6 章第 4-6 节", "与基督的相通（或作“连于基督”）", "藉着耶稣基督，信徒不再被律法定罪", "定我们的罪", "把我们带到基督面前", "教导我们怎样过感恩的生活"}
        _prev_plain0 = re.sub(r"<[^>]+>", "", prev_html_inner or "").strip()
        _nxt0 = (next_plain or "").strip()
        # never glue margin/sidebar notes to body (or to each other)
        if _prev_plain0.startswith("📝") or _nxt0.startswith("📝"):
            return False
        if _nxt0.startswith(("《要理问答》", "《赞美手册》", "《多特信经》", "《比利时信条》", "《敬拜手册》", "《尼西亚", "《亚他那修")):
            return False
        if _nxt0.startswith(("第一部分", "第二部分", "第三部分", "：")):
            return False
        if _prev_plain0.startswith(("第一部分", "第二部分", "第三部分")):
            return False
        # colon lead-ins must not absorb the next block (sidebar or quotation)
        if _prev_plain0.endswith(("：", ":")):
            return False
        if _prev_plain0 in LABEL_SOLO or _nxt0 in LABEL_SOLO:
            return False
        if re.match(r"^礼拜[一二三四五六天]", _prev_plain0) or re.match(r"^礼拜[一二三四五六天]", _nxt0):
            return False
        # outline rows "问答 75 …" must never merge into each other or the following prose
        if re.match(r"^问答\s*\d+", _prev_plain0) or re.match(r"^问答\s*\d+", _nxt0):
            return False
        if _nxt0.startswith("与门徒们吃完"):
            return False
        if re.match(r"^(问答题|深入思考题|讨论题)$", _prev_plain0):
            return False
        if _prev_plain0.startswith("请用实例") or _prev_plain0 in {"既然：", "那么：", "因为：", "所以："}:
            return False
        if _nxt0 in {"因为：", "所以：", "既然：", "那么："}:
            return False
        if re.match(r"^\d+[．.]\s*", _nxt0):
            return False
        if not prev_html_inner or not next_plain:
            return False
        if _Q_START.match(next_plain.lstrip()):
            return False
        nxt = next_plain.lstrip()
        if nxt.startswith(("问与答 ", "概述", "引言", "复习", "假设", "什么是", "阅读经文", "阅读：", "阅读:", "请阅读")):
            return False
        # Belgian Confession article openers must stay as separate lines
        if nxt.startswith(("我们相信", "我们都相信", "我们都心里相信", "我们相信并")):
            return False
        if re.match(r"^第[一二三四五六七八九十百零〇两]+条(\s|$)", nxt):
            return False
        end = prev_html_inner.rstrip()[-1:]
        if end in "。！？；…”’」』）":
            return False
        # never glue trailing scripture refs into the next block
        plain_prev = re.sub(r"<[^>]+>", "", prev_html_inner)
        prev_s = plain_prev.rstrip()
        if _VERSE_END.search(prev_s):
            return False
        # footnote marker at end: "...依据的 1" / "...起过誓 2"
        if re.search(r"\s\d{1,2}$", prev_s):
            return False
        # reading directive lines stay separate
        if re.match(r"^(请阅读|阅读：|阅读:|阅读经文)", prev_s):
            return False
        if "请阅读" in prev_s:
            return False
        # BC duplicate title / bare article number lines
        if re.match(r"^第[一二三四五六七八九十百零〇两]+条(\s+论|\s*$)", prev_s):
            return False
        # outline labels / enumeration lines
        if prev_s.endswith(("：", ":", "，", "、")) and len(prev_s) <= 40:
            return False
        if re.match(r"^[一二三四五六七八九十百]+[、．.\)）]", prev_s) and len(prev_s) <= 60:
            return False
        if re.match(r"^[\(（]?[一二三四五六七八九十\d]+[）\)]", prev_s) and len(prev_s) <= 60:
            return False
        if prev_s in ("以上两个事实：", "带出了两个结论：", "一、两个事实", "二、两个结论"):
            return False
        if nxt.startswith(("一）", "二）", "三）", "带出了", "以上两个")):
            return False
        if re.match(r"^[\(（]?[一二三四五六七八九十\d]+[）\)]", nxt):
            return False
        # short parenthetical table/chart notes must not absorb the next paragraph
        if re.match(r"^[（(].+[）)]$", prev_s) and len(prev_s) <= 80:
            return False
        if prev_s.endswith((")", "）")) and len(prev_s) <= 80 and prev_s.lstrip().startswith(("（", "(", "以上")):
            return False
        # numbered subsection title lines that somehow landed as p
        if re.match(r"^\d{1,2}[．.]\s*\S", prev_s) and len(prev_s) <= 40 and not prev_s.endswith(("？", "?", "。")):
            return False
        # scripture chip / short refs
        if re.search(r"(创|出|利|民|申|书|士|得|撒|王|代|拉|尼|斯|伯|诗|箴|传|歌|赛|耶|哀|结|但|何|珥|摩|俄|拿|弥|鸿|哈|番|该|亚|玛|太|可|路|约|徒|罗|林|加|弗|腓|西|帖|提|多|门|来|雅|彼|犹|启)\s*\d+[\d:\-–—,，;；]*\s*$", prev_s):
            return False
        if re.match(r"^\d+[．.]\s*\S+\s+\d+:\d", nxt) and len(nxt) <= 40:
            return False
        # short bilingual/table label rows must stay apart
        if re.match(r"^(希伯来|希伯来文|希腊文|希腊|英语|英文)[：:]", prev_s) and len(prev_s) <= 20:
            return False
        if re.match(r"^(希伯来|希伯来文|希腊文|希腊|英语|英文|所以)[：:，,]?", nxt):
            return False
        # short chart row labels
        if prev_s in ("圣灵所赐的重生", "肉体的死亡", "永生") and len(prev_s) <= 20:
            return False
        if nxt.startswith(("人的灵性", "人是有灵")) and len(prev_s) <= 30:
            return False
        return True
    for b in ch.get("blocks") or []:
        typ, text, page = b.get("type"), b.get("text") or "", b.get("page")
        if typ == "pg":
            aid=H.escape(str(ch.get("aid") or ch["id"]))
            out.append(f'<span id="{aid}-p{page}" hidden></span>')
            continue
        if typ == "table":
            headers = b.get("headers") or []
            rows = b.get("rows") or []
            th = "".join(f"<th>{H.escape(h)}</th>" for h in headers)
            trs = []
            for row in rows:
                trs.append("<tr>" + "".join(f"<td>{H.escape(c)}</td>" for c in row) + "</tr>")
            out.append(
                '<div class="lec-table-wrap"><table class="lec-table"><thead><tr>'
                + th
                + "</tr></thead><tbody>"
                + "".join(trs)
                + "</tbody></table></div>"
            )
            continue
        paras = _flatten_pdf_lines(text)
        if not paras:
            continue
        for pi, para in enumerate(paras):
            esc = _fn_refs(H.escape(para))
            if typ == "h" or (typ not in ("q", "li", "fn") and re.match(r"^问与答\s+\d", para) and len(para) <= 40):
                out.append(f'<h5>{esc}</h5>')
            elif typ == "q" or _Q_START.match(para.lstrip()):
                out.append(f'<blockquote class="lec-q">{esc}</blockquote>')
            elif typ == "li":
                out.append(f'<ul><li>{esc}</li></ul>')
            elif typ == "fn":
                out.append(f'<p class="lec-fn">📝 {esc}</p>')
            elif para.lstrip().startswith("📝"):
                # already includes the marker in text
                out.append(f'<p class="lec-fn">{esc}</p>')
            else:
                if out and out[-1].startswith("<p>") and out[-1].endswith("</p>") and _should_merge_p(out[-1][3:-4], para):
                    prev = out[-1][3:-4]
                    joiner = "" if (prev and esc and (ord(prev[-1]) > 127 or ord(esc[0]) > 127)) else " "
                    out[-1] = f"<p>{prev}{joiner}{esc}</p>"
                else:
                    out.append(f"<p>{esc}</p>")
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
            heads = _clean_heads(it, kind)
            if heads:
                out.append("<ol>")
                for h in heads[:8]:
                    out.append(f'<li>{H.escape(h)}</li>')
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
