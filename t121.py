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


def _assets(h, page, site):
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


def apply(h, page, site):
    h = _assets(h, page, site)
    try:
        h = _move_intro(h)
        h = _strip_mmap_notes(h)
        h = _wrap_rfx_rows(h)
    except Exception as e:
        print("t121 apply", site, page, type(e).__name__, e)
    return h
