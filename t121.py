# -*- coding: utf-8 -*-
"""t121: move intro meta to the about block, full-width layout, inline Q/A, compact chips."""
import re

PROVENANCE = "图标与短标题为本站学习辅助，不是 CCI 原文。"


def _cut_tag(h, start, tag):
    open_t, close_t = f"<{tag}", f"</{tag}>"
    if not h.startswith(open_t, start):
        return start, start
    k = h.find(">", start) + 1
    if k == 0:
        return start, start
    depth = 1
    while k < len(h) and depth:
        nxt_o = h.find(open_t, k)
        nxt_c = h.find(close_t, k)
        if nxt_c < 0:
            return start, start
        if nxt_o >= 0 and nxt_o < nxt_c:
            depth += 1
            k = h.find(">", nxt_o) + 1
            if k == 0:
                return start, start
        else:
            depth -= 1
            k = nxt_c + len(close_t)
    return start, k



_SCROLL_NAIL = (
    '<script data-t121-scroll-nail>(function(){var s=window.scrollTo;window.scrollTo=function(a,b){'
    'var top;if(typeof a==="number"){top=b;s.call(window,{left:a||0,top:b||0,behavior:"auto"})}'
    'else if(a&&typeof a==="object"){top=a.top;var o={};for(var k in a)o[k]=a[k];o.behavior="auto";s.call(window,o)}'
    'else s.call(window,a,b);'
    'if(top===0){try{document.documentElement.scrollTop=0}catch(e){}try{document.body.scrollTop=0}catch(e){}}'
    '};})();</script>'
)

def _early_scroll_nail(h):
    """Patch window.scrollTo before the lazy data-chain loads (t120/t121.js)."""
    if "data-t121-scroll-nail" in h:
        return h
    if "<head>" in h:
        return h.replace("<head>", "<head>" + _SCROLL_NAIL, 1)
    return h


def _assets(h, page, site):
    h = _early_scroll_nail(h)
    if "assets/t120.css" not in h:
        print("t121 MISS t120.css", site, page)
        return h
    if "assets/t121.css" not in h:
        m = re.search(r'<link rel="stylesheet" href="assets/t120\.css\?v=([^"]+)">', h)
        if m:
            ver = m.group(1)
            h = h.replace(
                m.group(0),
                m.group(0) + f'<link rel="stylesheet" href="assets/t121.css?v={ver}.t121">',
                1,
            )
        else:
            print("t121 MISS exact t120 link", site, page)
    if 'data-chain="' in h and ",t121" not in h and h.endswith != "":
        if 't102,t106,t107,t112,t114,t117,t118,t119,t120"' in h:
            h = h.replace(
                't102,t106,t107,t112,t114,t117,t118,t119,t120"',
                't102,t106,t107,t112,t114,t117,t118,t119,t120,t121"',
                1,
            )
        else:
            print("t121 MISS chain", site, page)
    return h


def _main_start(h):
    m = re.search(r"<main\b", h)
    return m.start() if m else 0


def _content_boundary(h, start, end):
    """First mmap / l2 / l3 / lecture body after start, before end."""
    pats = (
        r'<div class="mmap\b',
        r'<section class="l2\b',
        r'<section class="l3\b',
        r'<p class="cq-fulltitle"',
        r'<nav class="cq-grid\b',
    )
    hits = []
    for p in pats:
        m = re.search(p, h[start:end])
        if m:
            hits.append(start + m.start())
    return min(hits) if hits else end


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
        f'<div class="about-body">{insertion}</div>'
        "</details>"
    )
    for mk in ('<nav class="pager"', '<footer class="foot"', "</main>"):
        k = h.find(mk)
        if k >= 0:
            return h[:k] + about + h[k:]
    return h + about


def _inside_about(h, pos):
    a = h.rfind('class="about-page"', 0, pos)
    if a < 0:
        return False
    ds = h.rfind("<details", 0, a)
    if ds < 0:
        return False
    _, de = _cut_tag(h, ds, "details")
    return ds <= pos < de


def _move_intro(h):
    """Move page kicker, intro lead, and legend/stat cards into the about block."""
    main = _main_start(h)
    collected = []

    # First l1h in main (page title header).
    m = re.search(r"<header\b[^>]*class=\"[^\"]*\bl1h\b", h[main:])
    if m:
        hs = main + m.start()
        _, he = _cut_tag(h, hs, "header")
        if he > hs:
            inner = h[hs:he]
            # extract kick, then lead, from this header only
            def take_from_header(html, pattern, tag):
                chunks = []
                out = html
                guard = 0
                while guard < 8:
                    guard += 1
                    mm = re.search(pattern, out)
                    if not mm:
                        break
                    s, e = _cut_tag(out, mm.start(), tag)
                    if e <= s:
                        break
                    chunks.append(out[s:e])
                    out = out[:s] + out[e:]
                return out, chunks

            new_inner, kicks = take_from_header(
                inner, r'<div\b[^>]*class="[^"]*\bkick\b', "div"
            )
            new_inner, leads = take_from_header(
                new_inner, r'<p\b[^>]*class="[^"]*\blead\b', "p"
            )
            collected.extend(kicks)
            collected.extend(leads)
            if new_inner != inner:
                h = h[:hs] + new_inner + h[he:]
                he = hs + len(new_inner)

    # Loose lead before the first real section (lecture / sot pages).
    main = _main_start(h)
    bound = _content_boundary(h, main, h.find("</main>") if "</main>" in h else len(h))
    guard = 0
    pos = main
    while guard < 8:
        guard += 1
        mm = re.search(r'<p\b[^>]*class="[^"]*\blead\b', h[pos:bound])
        if not mm:
            break
        s = pos + mm.start()
        if _inside_about(h, s):
            pos = s + 1
            continue
        a, b = _cut_tag(h, s, "p")
        if b <= a:
            break
        collected.append(h[a:b])
        h = h[:a] + h[b:]
        bound -= (b - a)

    # Intro glance / stat cards (.pagecore) between the hero and the first section/map.
    main = _main_start(h)
    bound = _content_boundary(h, main, h.find("</main>") if "</main>" in h else len(h))
    guard = 0
    pos = main
    while guard < 8:
        guard += 1
        mm = re.search(r'<div\b[^>]*class="[^"]*\bpagecore\b', h[pos:bound])
        if not mm:
            break
        s = pos + mm.start()
        if _inside_about(h, s):
            pos = s + 1
            continue
        a, b = _cut_tag(h, s, "div")
        if b <= a:
            break
        collected.append(h[a:b])
        h = h[:a] + h[b:]
        bound -= (b - a)

    # Legend / stat cards (.qac) between the hero and the first section/map.
    main = _main_start(h)
    bound = _content_boundary(h, main, h.find("</main>") if "</main>" in h else len(h))
    guard = 0
    pos = main
    while guard < 8:
        guard += 1
        mm = re.search(r'<div\b[^>]*class="[^"]*\bqac\b', h[pos:bound])
        if not mm:
            break
        s = pos + mm.start()
        if _inside_about(h, s):
            pos = s + 1
            continue
        a, b = _cut_tag(h, s, "div")
        if b <= a:
            break
        collected.append(h[a:b])
        h = h[:a] + h[b:]
        bound -= (b - a)

    # Compact the top tools bar (keep it, just a class hook; CSS shrinks it).
    h = re.sub(
        r'(<div class="pgtools")(\s+role="toolbar")',
        r'<div class="pgtools pgtools-mini"\2',
        h,
        count=4,
    )

    return _move_into_about(h, collected)


def _strip_mmap_notes(h):
    """Remove the explanatory note under memory maps; keep a short line in about."""
    moved = False

    def repl_mmap(m):
        nonlocal moved
        block = m.group(0)
        new, n = re.subn(r'<p class="icm-n">[\s\S]*?</p>', "", block, count=1)
        if n:
            moved = True
        return new

    h = re.sub(
        r'<div class="mmap\b[^"]*"[^>]*>[\s\S]*?</div>\s*(?:<p class="icm-n">[\s\S]*?</p>)?',
        # fallback: walk with cutter instead of a greedy regex
        lambda m: m.group(0),
        h,
    )

    # Precise: for each .mmap div, cut the tag and drop trailing p.icm-n inside it.
    out = []
    i = 0
    while True:
        m = re.search(r'<div\b[^>]*class="[^"]*\bmmap\b', h[i:])
        if not m:
            out.append(h[i:])
            break
        s = i + m.start()
        out.append(h[i:s])
        a, b = _cut_tag(h, s, "div")
        if b <= a:
            out.append(h[s:])
            break
        block = h[a:b]
        new, n = re.subn(r'<p class="icm-n">[\s\S]*?</p>', "", block)
        if n:
            moved = True
            block = new
        out.append(block)
        i = b
    h = "".join(out)

    if moved and PROVENANCE not in h:
        h = _move_into_about(h, [f'<p class="about-prov">{PROVENANCE}</p>'])
    elif moved:
        # still add a short line if the long note is gone and the short one is missing
        # (PROVENANCE may appear only inside a removed note — already checked on new h)
        pass
    return h


def _wrap_rfx_rows(h):
    """Group adjacent 经文参考 / 原文页 chips onto one row."""

    def repl(m):
        block = m.group(0)
        # already wrapped
        return f'<div class="rfx-row">{block.strip()}</div>'

    return re.sub(
        r'(?:<details class="rfx\b[^"]*"[^>]*>[\s\S]*?</details>\s*){1,}',
        repl,
        h,
    )


# Parentheticals / how-to lines that must not remain in the body.
_META_PARENS = (
    "（本站分组，不是 CCI 的目录）",
    "（本站对照，不是 CCI 的目录）",
    "（本站读法，不是 CCI 的目录）",
    "（本站的分组）",
)
# Entire short paragraphs that are only UI / how-to / click hints.
_HOWTO_EXACT = {
    "点链接跳到原文库。",
    "点区域看对应句。",
    "← 左右滑动看全部柱子 →",
    "← 左右滑动看全部站点 →",
}

# Required lecture/confession provenance (one copy goes to about).
_LEC_FLAG_ABOUT = (
    '<p class="about-prov">本页「整理要点」为本站整理，非逐字；'
    "「讲座原文」为逐字摘录（仅整理断行与页眉页脚）。</p>"
)
_GROUP_ABOUT = (
    '<p class="about-prov">图中或表中的分组、对照与着色分群为本站学习整理，不是 CCI 原文目录。</p>'
)


def _body_span(h):
    """Return (start, end) of main body before the about block or footer."""
    main = _main_start(h)
    about = h.find('class="about-page"', main)
    foot = h.find("<footer", main)
    cands = [x for x in (about, foot, h.find("</main>", main), len(h)) if x >= 0]
    return main, min(cands) if cands else len(h)


def _strip_meta_notes(h):
    """Delete UI/how-to/legend notes from the body; move required provenance to about.

    Returns (html, stats).
    """
    stats = {
        "lec_flag": 0,
        "shint": 0,
        "bcn": 0,
        "icm_n": 0,
        "howto_p": 0,
        "parens": 0,
        "rtool_hint": 0,
        "local_hint": 0,
        "call_moved": 0,
        "other": 0,
    }
    about_bits = []

    def add_about(block):
        key = re.sub(r"\s+", "", block)
        if key and not any(re.sub(r"\s+", "", b) == key for b in about_bits):
            about_bits.append(block)

    # 1) lecture provenance flags — delete in body, keep one about line.
    had_flag = False

    def take_flags(html):
        nonlocal had_flag
        out = []
        i = 0
        n = 0
        while True:
            m = re.search(r'<div\b[^>]*class="[^"]*\blec-flag\b', html[i:])
            if not m:
                out.append(html[i:])
                break
            s = i + m.start()
            out.append(html[i:s])
            a, b = _cut_tag(html, s, "div")
            if b <= a:
                out.append(html[s:])
                break
            had_flag = True
            n += 1
            i = b
        return "".join(out), n

    h, n = take_flags(h)
    stats["lec_flag"] = n
    if had_flag:
        add_about(_LEC_FLAG_ABOUT)

    # 2) class-based how-to / leftover mmap notes in the body only
    def take_class(html, cls, tag="p"):
        bs, be = _body_span(html)
        body, tail = html[bs:be], html[be:]
        out = []
        i = 0
        n = 0
        texts = []
        while True:
            m = re.search(rf'<{tag}\b[^>]*class="[^"]*\b{cls}\b', body[i:])
            if not m:
                out.append(body[i:])
                break
            s = i + m.start()
            out.append(body[i:s])
            a, b = _cut_tag(body, s, tag)
            if b <= a:
                out.append(body[s:])
                break
            n += 1
            texts.append(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", body[a:b])).strip())
            i = b
        return html[:bs] + "".join(out) + tail, n, texts

    h, n, _ = take_class(h, "shint", "p")
    stats["shint"] = n
    h, n, bcn_txt = take_class(h, "bcn", "p")
    stats["bcn"] = n
    if bcn_txt:
        add_about(_GROUP_ABOUT)
    h, n, _ = take_class(h, "icm-n", "p")
    stats["icm_n"] = n

    # 3) rtool / memory how-to snippets (keep the actual controls)
    def sub_body(html, pat, repl):
        bs, be = _body_span(html)
        new, n = re.subn(pat, repl, html[bs:be])
        return html[:bs] + new + html[be:], n

    h, n = sub_body(
        h,
        r'<span class="sp"></span><small>点任一行可单独揭示；无 JavaScript 时全部显示。</small>',
        "",
    )
    stats["rtool_hint"] = n
    h, n = sub_body(h, r"<small>勾选只存于本机。</small>", "")
    stats["local_hint"] = n

    # 4) parentheticals
    bs, be = _body_span(h)
    body = h[bs:be]
    parens_n = 0
    for s in _META_PARENS:
        c = body.count(s)
        if c:
            body = body.replace(s, "")
            parens_n += c
    # leftover "（本站分组）" already covered; also "（本站已把…这是本站的分组）" if still present
    body, c2 = re.subn(r"（本站已把 CCI 的 37 条按内容着色分群，这是本站的分组）", "", body)
    parens_n += c2
    # title-like suffix 七群（本站分组）
    body, c3 = re.subn(r"（本站分组）", "", body)
    parens_n += c3
    stats["parens"] = parens_n
    if parens_n:
        add_about(_GROUP_ABOUT)
    h = h[:bs] + body + h[be:]

    # 5) move the bible/compare "分组是本站的归纳，不是 CCI 的目录" callouts
    bs, be = _body_span(h)
    body = h[bs:be]
    moved_calls = []
    out = []
    i = 0
    while True:
        m = re.search(r'<div\b[^>]*class="[^"]*\bcall\b[^"]*\bhard\b', body[i:])
        if not m:
            out.append(body[i:])
            break
        s = i + m.start()
        a, b = _cut_tag(body, s, "div")
        if b <= a:
            out.append(body[i:])
            break
        block = body[a:b]
        if "不是 CCI 的目录" in block or "分组是本站的归纳" in block:
            out.append(body[i:s])
            moved_calls.append(block)
            i = b
        else:
            out.append(body[i:b])
            i = b
    if moved_calls:
        stats["call_moved"] = len(moved_calls)
        for b in moved_calls:
            add_about(b)
        add_about(_GROUP_ABOUT)
        body = "".join(out)
        h = h[:bs] + body + h[be:]

    # 6) exact how-to paragraphs
    bs, be = _body_span(h)
    body = h[bs:be]
    out = []
    i = 0
    howto_n = 0
    while True:
        m = re.search(r"<p\b[^>]*>", body[i:])
        if not m:
            out.append(body[i:])
            break
        s = i + m.start()
        a, b = _cut_tag(body, s, "p")
        if b <= a:
            out.append(body[s:] if s >= i else body[i:])
            break
        raw = body[a:b]
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", raw)).strip()
        if plain in _HOWTO_EXACT or re.fullmatch(r"点链接跳到原文库。?", plain) or re.fullmatch(r"点区域看对应句。?", plain):
            out.append(body[i:s])
            howto_n += 1
            i = b
            continue
        # click-hint-only captions (short, start with 点)
        if (
            8 <= len(plain) <= 40
            and plain.startswith("点")
            and any(k in plain for k in ("跳到", "跳转", "看对应", "可勾选", "可单独"))
            and "CCI" not in plain
        ):
            out.append(body[i:s])
            howto_n += 1
            i = b
            continue
        out.append(body[i:b])
        i = b
    stats["howto_p"] = howto_n
    h = h[:bs] + "".join(out) + h[be:]

    # 7) strip remaining "点开看驳斥" type UI asides in otherwise-real sentences
    bs, be = _body_span(h)
    body = h[bs:be]
    body, c = re.subn(r"（点开看驳斥）", "", body)
    stats["other"] += c
    # may be wrapped in <b>…</b>
    body, c = re.subn(
        r"(?:<b>)?本站从错谬反驳页面分条列出，不是 CCI 的目录，文字取自原文(?:</b>)。?",
        "文字取自 CCI 原文。",
        body,
    )
    if c:
        stats["other"] += c
        add_about(_GROUP_ABOUT)
    h = h[:bs] + body + h[be:]

    # compare-page click captions that also carry a scope note — move whole short p
    bs, be = _body_span(h)
    body = h[bs:be]
    out = []
    i = 0
    extra = 0
    while True:
        m = re.search(r"<p\b[^>]*>", body[i:])
        if not m:
            out.append(body[i:])
            break
        s = i + m.start()
        a, b = _cut_tag(body, s, "p")
        if b <= a:
            out.append(body[i:])
            break
        raw = body[a:b]
        plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", raw)).strip()
        if (
            "点圆圈中的数字" in plain
            or "点任一徽章跳转" in plain
            or (plain.startswith("十四个主题一张表") and "不是 CCI 的目录" in plain)
            or ("点标题跳到" in plain and "勾选" in plain and len(plain) < 80)
        ):
            out.append(body[i:s])
            add_about(raw)
            extra += 1
            i = b
            continue
        out.append(body[i:b])
        i = b
    stats["howto_p"] += extra
    h = h[:bs] + "".join(out) + h[be:]

    if about_bits:
        h = _move_into_about(h, about_bits)
    return h, stats


# QA: remaining note-like blocks in the body (must be 0).
_SCAN_CLASSES = ("lec-flag", "icm-n", "shint", "bcn", "cq-hint")
_SCAN_PHRASES = (
    "左右滑动看全部",
    "点任一方块",
    "点任一行可单独揭示",
    "勾选只存于本机",
    "本站整理要点 · 非逐字",
    "讲座原文 · 逐字（仅整理",
    "五种看法",
    "本站学习辅助，不是 CCI",
    "本站分组，不是 CCI 的目录",
    "本站对照，不是 CCI 的目录",
    "本站读法，不是 CCI 的目录",
    "分组是本站的归纳，不是 CCI 的目录",
    "不是 CCI 的目录",
    "背诵法：",
    "点链接跳到原文库",
    "点区域看对应句",
)


def scan_body_notes(h, page=""):
    """Return a list of {cls|phrase, excerpt} still in the body (not about)."""
    hits = []
    bs, be = _body_span(h)
    body = h[bs:be]
    # ignore scripts
    body = re.sub(r"<script[\s\S]*?</script>", "", body)
    for cls in _SCAN_CLASSES:
        for m in re.finditer(rf'<([a-z0-9]+)([^>]*\bclass="[^"]*\b{cls}\b[^>]*)>', body, re.I):
            tag = m.group(1).lower()
            # nav.bcn is the BC group map itself, not a note
            if cls == "bcn" and tag in ("nav", "ol", "ul"):
                continue
            s, e = _cut_tag(body, m.start(), tag)
            excerpt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", body[s:e] if e > s else m.group(0))).strip()
            hits.append({"page": page, "kind": "class:" + cls, "excerpt": excerpt[:120]})
    for ph in _SCAN_PHRASES:
        start = 0
        while True:
            i = body.find(ph, start)
            if i < 0:
                break
            excerpt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", body[max(0, i - 20) : i + 60])).strip()
            hits.append({"page": page, "kind": "phrase:" + ph, "excerpt": excerpt[:120]})
            start = i + len(ph)
    return hits


def apply(h, page, site):
    h = _assets(h, page, site)
    try:
        h = _move_intro(h)
        h = _strip_mmap_notes(h)
        h, _st = _strip_meta_notes(h)
        h = _wrap_rfx_rows(h)
        if _st and any(_st.values()):
            try:
                import json
                from pathlib import Path as _P
                with _P("/tmp/t122-strip-counts.jsonl").open("a") as f:
                    f.write(json.dumps({"site": site, "page": page, **_st}, ensure_ascii=False) + "\n")
            except Exception:
                pass
    except Exception as e:
        print("t121 apply", site, page, type(e).__name__, e)
    return h
