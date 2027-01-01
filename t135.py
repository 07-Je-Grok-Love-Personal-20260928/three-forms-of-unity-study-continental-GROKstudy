#!/usr/bin/env python3
"""t135: Rename 五个唯独 -> 五大唯独, purge redundant topic pills/breadcrumbs/duplicate banners,
sync all page & lecture numbering (6.1-6.3), and apply high-craft 6-tier visual memory annotations."""
import re
import sys
from pathlib import Path

TFU_ROOT = Path("/workspace/three-forms-of-unity-study-continental-20261017")
TEC_ROOT = Path("/workspace/three-ecumenical-creeds-study-continental-20261014")

# === 1. Clean 6-Tier Semantic Memory Annotator (Strictly Body Prose Only) ===
CORE_PATTERNS = re.compile(
    r'(无论生死，都不是属于自己，而是属于我信实的救主耶稣基督|'
    r'身体和灵魂都不属于我自己，而属于我信实的救主耶稣基督|'
    r'身体和灵魂都不属于我自己|属于我信实的救主耶稣基督|'
    r'完全偿还了我一切的罪债|叫万事互相效力，使我得救|'
    r'荣耀神，并以他为乐|唯独因着真信心|白白赐给我|'
    r'真正无罪的人，又是真正的上帝|真正无罪的人|又是真正的上帝|'
    r'完全的补赎、公义和圣洁|纯正宣讲福音|合宜施行圣礼|施行教会惩戒|'
    r'圣经都是神所默示|神在基督里把罪人从罪与死中救出来|'
    r'称义一次完成，成圣持续一生|律法先叫人知罪，把人赶到基督那里|'
    r'旧约圣徒与新约圣徒同属一个恩典之约|'
    r'因着他的恩典，也唯独因着基督的功劳)'
)

CHRIST_TERMS = sorted([
    '信实的救主耶稣基督','救主耶稣基督','耶稣基督','三位一体','神人二性','真神真人',
    '基督的宝血','完全的宝血','基督的义','复活升天','道成肉身','独生子','大祭司',
    '宝血','中保','圣灵','天父','圣父','圣子','救主','基督'
], key=len, reverse=True)
CHRIST_RE = re.compile('(' + '|'.join(re.escape(x) for x in CHRIST_TERMS) + ')')

COV_TERMS = sorted([
    '五大唯独','唯独圣经','唯独基督','唯独恩典','唯独信心','唯独神得荣耀','唯独神荣耀',
    '救赎之约','行为之约','恩典之约','律法三重功用','真教会三记号','救赎次序',
    '无条件拣选','限定代赎','不可抗拒之恩','圣徒永蒙保守','圣徒坚忍','因信称义',
    '圣灵重生','儿女名分','有效呼召','悔改归信','教会惩戒','真信心','真教会',
    '恩典','圣约','称义','成圣','重生','拣选','代赎','洗礼','圣餐','福音','赎罪祭'
], key=len, reverse=True)
COV_RE = re.compile('(' + '|'.join(re.escape(x) for x in COV_TERMS) + ')')

WARN_TERMS = sorted([
    '全然败坏','罪和愁苦','魔鬼一切的权势','永死的刑罚','神的震怒','并非靠着善行',
    '不能靠自己','罪的权势','罪的工价','一切的罪债','罪债','堕落','咒诅','刑罚','假教会','异端'
], key=len, reverse=True)
WARN_RE = re.compile('(' + '|'.join(re.escape(x) for x in WARN_TERMS) + ')')

# Strictly structural/enumerative outline markers — NEVER trivial standalone "而是"/"因为"/"所以"!
LOGIC_RE = re.compile(
    r'(第一[，、：]|第二[，、：]|第三[，、：]|第四[，、：]|第五[，、：]|'
    r'首先[，、]|其次[，、]|最后[，、]|一方面|另一方面|总而言之|不仅如此)'
)

GLORY_TERMS = sorted([
    '唯一的安慰','永生的确据','诚心乐意为他而活','确保我得到永生','荣耀归于神',
    '神的荣耀','永远的生命','如此地保守我','永生','确据','安慰','感恩','颂赞'
], key=len, reverse=True)
GLORY_RE = re.compile('(' + '|'.join(re.escape(x) for x in GLORY_TERMS) + ')')

def strip_all_hl(html_str):
    pat = re.compile(r'<span class="hl-(?:core|christ|logic|key|thesis|flow|term|cov|warn|glory)">([^<]*(?:<(?!span class="hl-)[^<]*)*?)</span>')
    cur = html_str
    for _ in range(14):
        nxt = pat.sub(r'\1', cur)
        if nxt == cur: break
        cur = nxt
    cur = re.sub(r'\bt13[45]-ann\b', '', cur)
    cur = re.sub(r'class="\s+', 'class="', cur)
    cur = re.sub(r'\s+"', '"', cur)
    return cur

def annotate_prose_inner(inner_html):
    """Apply clean, non-nested 6-tier visual memory annotations to body prose text nodes only.
    Caps per block: max 1 .hl-core, max 2 .hl-logic, max 2 .hl-christ, max 2 .hl-cov, max 1 .hl-warn, max 1 .hl-glory (total <= 6 spans)."""
    FORBID = {'script','style','svg','a','button','code','pre','sup','cite','b','strong','h1','h2','h3','h4','h5','h6'}
    tokens = re.split(r'(<[^>]+>)', inner_html)
    stack = []
    caps = {'core': 0, 'logic': 0, 'christ': 0, 'cov': 0, 'warn': 0, 'glory': 0}
    used_words = set()
    total_spans = 0
    changed = False
    out = []

    for tok in tokens:
        if tok.startswith('<'):
            tm = re.match(r'^<\s*(/?)\s*([a-zA-Z0-9]+)', tok)
            if tm:
                closing, tag = tm.group(1) == '/', tm.group(2).lower()
                if closing:
                    if stack and stack[-1][0] == tag: stack.pop()
                elif not tok.endswith('/>') and tag not in ('br','hr','img'):
                    # Allow inside <span class="qa-text"> or <span class="v">; forbid other spans/links/buttons/headers
                    if tag == 'span':
                        allow = ('qa-text' in tok or 'class="v"' in tok)
                    else:
                        allow = tag not in FORBID
                    stack.append((tag, not allow))
            out.append(tok)
            continue

        if any(f for _, f in stack) or len(tok.strip()) < 5 or total_spans >= 6:
            out.append(tok)
            continue

        intervals = []
        def overlaps(a, b):
            return any(not (b <= s or a >= e) for s, e, _ in intervals)
        def add_iv(s, e, cls, key, word=None):
            nonlocal total_spans
            if total_spans >= 6 or overlaps(s, e): return False
            if word and word in used_words: return False
            intervals.append((s, e, cls))
            caps[key] += 1
            total_spans += 1
            if word: used_words.add(word)
            return True

        # 1. Core Essence (.hl-core) — max 1 per paragraph
        if caps['core'] < 1:
            mc = CORE_PATTERNS.search(tok)
            if mc:
                add_iv(mc.start(), mc.end(), 'hl-core', 'core')

        # 2. Structural Outline (.hl-logic) — max 2
        if caps['logic'] < 4:
            for ml in LOGIC_RE.finditer(tok):
                if caps['logic'] >= 4: break
                add_iv(ml.start(), ml.end(), 'hl-logic', 'logic')

        # 3. Covenant & Grace (.hl-cov) — max 2 distinct
        if caps['cov'] < 2:
            for mv in COV_RE.finditer(tok):
                if caps['cov'] >= 2: break
                add_iv(mv.start(), mv.end(), 'hl-cov', 'cov', mv.group(0))

        # 4. Christ & Trinity (.hl-christ) — max 2 distinct
        if caps['christ'] < 2:
            for mx in CHRIST_RE.finditer(tok):
                if caps['christ'] >= 2: break
                add_iv(mx.start(), mx.end(), 'hl-christ', 'christ', mx.group(0))

        # 5. Sin & Contrast (.hl-warn) — max 1
        if caps['warn'] < 1:
            mw = WARN_RE.search(tok)
            if mw:
                add_iv(mw.start(), mw.end(), 'hl-warn', 'warn', mw.group(0))

        # 6. Comfort & Glory (.hl-glory) — max 1
        if caps['glory'] < 1:
            mg = GLORY_RE.search(tok)
            if mg:
                add_iv(mg.start(), mg.end(), 'hl-glory', 'glory', mg.group(0))

        if not intervals:
            out.append(tok)
            continue

        intervals.sort(key=lambda x: x[0])
        res = []
        last = 0
        for s, e, cls in intervals:
            res.append(tok[last:s])
            res.append(f'<span class="{cls}">{tok[s:e]}</span>')
            last = e
        res.append(tok[last:])
        out.append(''.join(res))
        changed = True

    return ''.join(out), changed

def apply_t135_annotations(html_str):
    html_str = strip_all_hl(html_str)
    m_main = re.search(r'(<main[^>]*>)([\s\S]*?)(</main>)', html_str)
    if not m_main: return html_str
    body = m_main.group(2)

    # Protect headers, navs, about-page, SVGs, summaries, captions
    protected = []
    def save_prot(m):
        protected.append(m.group(0))
        return f'__T135_PROT_{len(protected)-1}__'
    for pat in [
        r'<details[^>]*class="[^"]*about-page[^"]*"[^>]*>[\s\S]*?</details>',
        r'<svg[\s\S]*?</svg>',
        r'<header\b[^>]*>[\s\S]*?</header>',
        r'<nav\b[^>]*>[\s\S]*?</nav>',
        r'<summary\b[^>]*>[\s\S]*?</summary>',
    ]:
        body = re.sub(pat, save_prot, body)

    def repl_p(m):
        open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)
        if any(k in open_tag for k in ('lec-crumb', 'src', 't134-noann', 't135-noann')):
            return m.group(0)
        new_inner, changed = annotate_prose_inner(inner)
        if not changed: return m.group(0)
        if 'class="' in open_tag:
            open_tag = re.sub(r'class="([^"]*)"', r'class="\1 t135-ann"', open_tag, count=1)
        else:
            open_tag = open_tag[:-1] + ' class="t135-ann">'
        return open_tag + new_inner + close_tag

    body = re.sub(r'(<p\b[^>]*>)([\s\S]*?)(</p>)', repl_p, body)
    # Also annotate body <li> items inside content lists (not nav/toc)
    body = re.sub(r'(<li\b(?![^>]*class="[^"]*t[123]\b)[^>]*>)([\s\S]*?)(</li>)', repl_p, body)

    for i, val in enumerate(protected):
        body = body.replace(f'__T135_PROT_{i}__', val)

    return html_str[:m_main.start()] + m_main.group(1) + body + m_main.group(3) + html_str[m_main.end():]

# === 2. Clean Topic Pages (4.1-4.7) & Sync Lecture Sub-Pages (6.1-6.3) ===
def clean_tfu_page(fn, h):
    # Global rename 五个唯独 -> 五大唯独
    h = h.replace('五个唯独', '五大唯独')

    # Delete redundant .t134-topic-nav / .t134-subbar pill strip on all topic pages
    h = re.sub(r'<nav class="t134-topic-nav"[^>]*>[\s\S]*?</nav>', '', h)
    h = re.sub(r'<nav class="t134-subbar"[^>]*>[\s\S]*?</nav>', '', h)

    # Delete stale 返回 6.1 救恩教义专题 breadcrumbs on sot-*.html
    if fn in ('sot-sola.html', 'sot-grace.html', 'sot-ordo.html', 'sot-tulip.html', 'sot-law.html'):
        h = re.sub(r'<p class="lec-crumb[^"]*">[\s\S]*?</p>', '', h)

    # Remove duplicate inner headers on 4.1-4.6
    if fn == 'sot-sola.html':
        h = re.sub(r'<h3><span class="te" aria-hidden="true">🔹</span>五大唯独</h3>', '', h, count=1)
    elif fn == 'topic-covenant.html':
        # Replace stale 专题一 / 💎 ④ 欧陆改革宗深化专题总览 header with clean lead paragraph
        h = re.sub(
            r'<header class="l1h">[\s\S]*?<p class="lead[^"]*">([\s\S]*?)</p>[\s\S]*?</header>',
            r'<p class="t135-lead">\1</p>',
            h, count=1
        )
    elif fn in ('sot-grace.html', 'sot-ordo.html'):
        h = re.sub(r'<h3><span class="te" aria-hidden="true">🤲</span>救恩·恩典·称义·成圣·果子</h3>', '', h, count=1)
        h = re.sub(r'<div class="kick">专题[一二三四]</div>', '', h)
    elif fn == 'sot-tulip.html':
        h = re.sub(r'<h3><span class="te" aria-hidden="true">🔹</span>救恩五要点与辨惑</h3>', '', h, count=1)
    elif fn == 'sot-law.html':
        h = re.sub(r'<h3><span class="te" aria-hidden="true">📜</span>什么是律法</h3>', '', h, count=1)
        h = re.sub(r'<div class="kick">专题[一二三四]</div>', '', h)
    elif fn == 'topic-church.html':
        h = re.sub(
            r'<header class="l1h">[\s\S]*?<p class="lead[^"]*">([\s\S]*?)</p>[\s\S]*?</header>',
            r'<p class="t135-lead">\1</p>',
            h, count=1
        )
    elif fn == 'topics.html':
        h = re.sub(r'<div class="kick">专题[一二三四]</div>', '', h)

    # Sync legacy lecture sub-page headings & breadcrumbs (十三 -> 6.1, 十四 -> 6.2, 十五 -> 6.3)
    if fn.startswith('lec-hc-'):
        h = re.sub(r'<title>十三[、\s]*', '<title>6.1 ', h)
        h = re.sub(r'(<h1[^>]*>)十三[、\s]*', r'\g<1>6.1 ', h)
        h = re.sub(r'返回十三[、\s]*[^<]*', '返回 6.1 海德堡讲座', h)
    elif fn.startswith('lec-dort-'):
        h = re.sub(r'<title>十四[、\s]*', '<title>6.2 ', h)
        h = re.sub(r'(<h1[^>]*>)十四[、\s]*', r'\g<1>6.2 ', h)
        h = re.sub(r'返回十四[、\s]*[^<]*', '返回 6.2 多特信经学习', h)
    elif fn.startswith('lec-bc-'):
        h = re.sub(r'<title>十五[、\s]*', '<title>6.3 ', h)
        h = re.sub(r'(<h1[^>]*>)十五[、\s]*', r'\g<1>6.3 ', h)
        h = re.sub(r'返回十五[、\s]*[^<]*', '返回 6.3 比利时信条释义', h)

    # Clean any stale 6.1 救恩教义专题 / 6.2 欧陆改革宗深化专题 text references
    h = h.replace('6.1 救恩教义专题', '④ 专题')
    h = h.replace('6.2 欧陆改革宗深化专题', '④ 专题').replace('欧陆改革宗深化专题总览', '欧陆改革宗专题总览')
    return h

def clean_tec_page(fn, h):
    h = h.replace('五个唯独', '五大唯独')
    if fn == 'topics.html':
        h = re.sub(r'<div class="kick">专题[一二三四]</div>', '', h)
    return h

def inject_t135_and_ver(h, old_vers, new_ver):
    for ov in old_vers:
        h = h.replace(ov, new_ver)
    h = re.sub(r'<link[^>]+href="assets/t135\.css[^"]*"[^>]*>', '', h)
    h = re.sub(r'<script[^>]+src="assets/t135\.js[^"]*"[^>]*></script>', '', h)
    h = h.replace('</head>', f'<link rel="stylesheet" href="assets/t135.css?v={new_ver}"></head>', 1)
    h = h.replace('</body>', f'<script defer src="assets/t135.js?v={new_ver}"><\/script></body>', 1)
    return h

def run_site(site):
    if site == "tfu":
        root = TFU_ROOT
        old_vers = ["v20261231-39", "v20261231-38"]
        new_ver = "v20261231-40"
    else:
        root = TEC_ROOT
        old_vers = ["v20261231-42", "v20261231-41"]
        new_ver = "v20261231-43"

    files = sorted(root.glob("*.html"))
    for hf in files:
        h = hf.read_text("utf-8")
        h = clean_tfu_page(hf.name, h) if site == "tfu" else clean_tec_page(hf.name, h)
        h = apply_t135_annotations(h)
        h = inject_t135_and_ver(h, old_vers, new_ver)
        hf.write_text(h, "utf-8")
    print(f"[{site}] Processed {len(files)} HTML files -> {new_ver}")

if __name__ == "__main__":
    for s in (sys.argv[1:] or ["tfu", "tec"]):
        run_site(s)
