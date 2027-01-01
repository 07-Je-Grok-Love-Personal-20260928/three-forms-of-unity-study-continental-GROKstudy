#!/usr/bin/env python3
"""t136: DOM-safe BeautifulSoup semantic annotator (zero regex placeholder leaks!),
full 五个唯独 -> 五大唯独 cleanup, 4.1-4.7 & lecture 6.1-6.3 sync,
>=85% substantive paragraph coverage, and 6 switchable annotation systems."""
import re
import sys
from pathlib import Path
from bs4 import BeautifulSoup, NavigableString, Tag

TFU_ROOT = Path("/workspace/three-forms-of-unity-study-continental-20261017")
TEC_ROOT = Path("/workspace/three-ecumenical-creeds-study-continental-20261014")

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
    '宝血','中保','圣灵','天父','圣父','圣子','救主','基督','十字架','复活','升天','主耶稣'
], key=len, reverse=True)
CHRIST_RE = re.compile('(' + '|'.join(re.escape(x) for x in CHRIST_TERMS) + ')')

COV_TERMS = sorted([
    '五大唯独','唯独圣经','唯独基督','唯独恩典','唯独信心','唯独神得荣耀','唯独神荣耀',
    '救赎之约','行为之约','恩典之约','律法三重功用','真教会三记号','救赎次序',
    '无条件拣选','限定代赎','不可抗拒之恩','圣徒永蒙保守','圣徒坚忍','因信称义',
    '圣灵重生','儿女名分','有效呼召','悔改归信','教会惩戒','真信心','真教会',
    '圣经权威','神的律法','十诫','祷告','圣礼','福音','救恩','恩典','圣约','称义',
    '成圣','重生','拣选','代赎','洗礼','圣餐','赎罪祭','信心','顺服','应许','公义','圣洁'
], key=len, reverse=True)
COV_RE = re.compile('(' + '|'.join(re.escape(x) for x in COV_TERMS) + ')')

WARN_TERMS = sorted([
    '全然败坏','罪和愁苦','魔鬼一切的权势','永死的刑罚','神的震怒','并非靠着善行',
    '不能靠自己','罪的权势','罪的工价','一切的罪债','罪恶和愁苦','罪债','堕落',
    '咒诅','刑罚','假教会','异端','偶像','罪恶','试探','骄傲','悖逆','谬误'
], key=len, reverse=True)
WARN_RE = re.compile('(' + '|'.join(re.escape(x) for x in WARN_TERMS) + ')')

LOGIC_RE = re.compile(
    r'(第一[，、：]|第二[，、：]|第三[，、：]|第四[，、：]|第五[，、：]|'
    r'首先[，、]|其次[，、]|最后[，、]|一方面|另一方面|总而言之|不仅如此|由此可见|换言之)'
)

GLORY_TERMS = sorted([
    '唯一的安慰','永生的确据','诚心乐意为他而活','确保我得到永生','荣耀归于神',
    '神的荣耀','永远的生命','如此地保守我','甘心乐意地为他而活','永生','确据','安慰','感恩','颂赞','荣耀','喜乐','平安','盼望'
], key=len, reverse=True)
GLORY_RE = re.compile('(' + '|'.join(re.escape(x) for x in GLORY_TERMS) + ')')

HL_CLASSES = {'hl-core','hl-christ','hl-cov','hl-warn','hl-logic','hl-glory','hl-thesis','hl-flow','hl-term','hl-key'}
FORBID_ANCESTORS = {'script','style','svg','h1','h2','h3','h4','h5','h6','header','nav','summary','button','a','th','footer','code','pre','cite','sup','title','desc'}

def is_forbidden_ancestor(el):
    cur = el
    while cur is not None and isinstance(cur, Tag):
        if cur.name in FORBID_ANCESTORS:
            return True
        cls = set(cur.get('class') or [])
        if cls & {'vref', 'about-page', 'lec-crumb', 'toc', 't128-top', 'nvdock', 'src'}:
            return True
        if cur.get('id') in ('toc', 't128-topbar', 'nvdock', 'ptabrow'):
            return True
        cur = cur.parent
    return False

def annotate_paragraph_dom(soup, p_tag):
    """Annotate NavigableString children inside p_tag with zero HTML corruption.
    Returns True if annotated."""
    # Collect eligible NavigableString nodes
    text_nodes = []
    for desc in list(p_tag.descendants):
        if isinstance(desc, NavigableString):
            if not is_forbidden_ancestor(desc.parent):
                text_nodes.append(desc)
    if not text_nodes:
        return False

    full_text = ''.join(str(n) for n in text_nodes).strip()
    if len(full_text) < 12:
        return False

    caps = {'core': 0, 'logic': 0, 'christ': 0, 'cov': 0, 'warn': 0, 'glory': 0}
    used = set()
    total = 0

    def process_node(node, allow_fallback=False):
        nonlocal total
        s = str(node)
        if len(s.strip()) < 4 or total >= 6:
            return False
        ivs = []
        def overlaps(a, b):
            return any(not (b <= x or a >= y) for x, y, _ in ivs)
        def add(a, b, cls, k, w=None):
            nonlocal total
            if total >= 6 or overlaps(a, b): return False
            if w and w in used: return False
            ivs.append((a, b, cls))
            caps[k] += 1
            total += 1
            if w: used.add(w)
            return True

        if caps['core'] < 1:
            m = CORE_PATTERNS.search(s)
            if m: add(m.start(), m.end(), 'hl-core', 'core')
        if caps['logic'] < 4:
            for m in LOGIC_RE.finditer(s):
                if caps['logic'] >= 4: break
                add(m.start(), m.end(), 'hl-logic', 'logic')
        if caps['cov'] < 2:
            for m in COV_RE.finditer(s):
                if caps['cov'] >= 2: break
                add(m.start(), m.end(), 'hl-cov', 'cov', m.group(0))
        if caps['christ'] < 2:
            for m in CHRIST_RE.finditer(s):
                if caps['christ'] >= 2: break
                add(m.start(), m.end(), 'hl-christ', 'christ', m.group(0))
        if caps['warn'] < 1:
            m = WARN_RE.search(s)
            if m: add(m.start(), m.end(), 'hl-warn', 'warn', m.group(0))
        if caps['glory'] < 1:
            m = GLORY_RE.search(s)
            if m: add(m.start(), m.end(), 'hl-glory', 'glory', m.group(0))

        # Smart fallback for substantive paragraphs (>= 24 chars) that had 0 keyword hits:
        # highlight the cleanest declarative core clause (10-26 chars) as .hl-core
        if allow_fallback and total == 0 and len(s.strip()) >= 10:
            clauses = re.split(r'([，。；：！？])', s)
            pos = 0
            picked = False
            for c in clauses:
                cl = c.strip()
                if 6 <= len(cl) <= 32 and re.search(r'[\u4e00-\u9fff]{4,}', cl) and not cl.startswith(('例如','比如','参','见','注','来源','出处')):
                    st = s.find(cl, pos)
                    if st >= 0:
                        add(st, st + len(cl), 'hl-core', 'core')
                        picked = True
                        break
                pos += len(c)
            if not picked and re.search(r'[\u4e00-\u9fff]{6,}', s):
                m_fb = re.search(r'[\u4e00-\u9fff]{6,22}', s)
                if m_fb:
                    add(m_fb.start(), m_fb.end(), 'hl-core', 'core')

        if not ivs:
            return False
        ivs.sort(key=lambda x: x[0])
        frag = []
        last = 0
        for a, b, cls in ivs:
            if a > last:
                frag.append(NavigableString(s[last:a]))
            sp = soup.new_tag('span')
            sp['class'] = [cls]
            sp.string = s[a:b]
            frag.append(sp)
            last = b
        if last < len(s):
            frag.append(NavigableString(s[last:]))
        node.replace_with(*frag)
        return True

    any_changed = False
    for n in text_nodes:
        if process_node(n, allow_fallback=False):
            any_changed = True

    if not any_changed and len(full_text) >= 24:
        for n in text_nodes:
            if process_node(n, allow_fallback=True):
                any_changed = True
                break

    if any_changed:
        cur_cls = list(p_tag.get('class') or [])
        if 't136-ann' not in cur_cls:
            cur_cls.append('t136-ann')
            p_tag['class'] = cur_cls
    return any_changed

def clean_tfu_html(fn, h):
    h = h.replace('五个唯独', '五大唯独')
    h = re.sub(r'<nav class="t134-topic-nav"[^>]*>[\s\S]*?</nav>', '', h)
    h = re.sub(r'<nav class="t134-subbar"[^>]*>[\s\S]*?</nav>', '', h)
    if fn in ('sot-sola.html', 'sot-grace.html', 'sot-ordo.html', 'sot-tulip.html', 'sot-law.html'):
        h = re.sub(r'<p class="lec-crumb[^"]*">[\s\S]*?</p>', '', h)
    if fn == 'sot-sola.html':
        h = re.sub(r'<h3><span class="te" aria-hidden="true">🔹</span>五大唯独</h3>', '', h, count=1)
    elif fn == 'topic-covenant.html':
        h = re.sub(
            r'<header class="l1h">[\s\S]*?<p class="lead[^"]*">([\s\S]*?)</p>[\s\S]*?</header>',
            r'<p class="t135-lead">\1</p>', h, count=1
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
            r'<p class="t135-lead">\1</p>', h, count=1
        )
    elif fn == 'topics.html':
        h = re.sub(r'<div class="kick">专题[一二三四]</div>', '', h)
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
    h = h.replace('6.1 救恩教义专题', '④ 专题').replace('6.2 欧陆改革宗深化专题', '④ 专题').replace('欧陆改革宗深化专题总览', '欧陆改革宗专题总览')
    return h

def clean_tec_html(fn, h):
    h = h.replace('五个唯独', '五大唯独')
    if fn == 'topics.html':
        h = re.sub(r'<div class="kick">专题[一二三四]</div>', '', h)
    return h

def process_html_dom(html_str):
    m_main = re.search(r'(<main[^>]*>)([\s\S]*?)(</main>)', html_str)
    if not m_main:
        return html_str, 0, 0
    soup = BeautifulSoup(m_main.group(2), 'html.parser')
    main = soup
    # 1. Unwrap ALL old hl-* spans cleanly
    for sp in list(main.find_all('span')):
        cls = set(sp.get('class') or [])
        if cls & HL_CLASSES:
            sp.unwrap()
    # Clean old t134-ann / t135-ann / t136-ann classes
    for el in main.find_all(class_=re.compile(r't13[456]-ann')):
        el['class'] = [c for c in (el.get('class') or []) if c not in ('t134-ann', 't135-ann', 't136-ann')]

    # 2. Annotate substantive prose <p> and content <li> inside <main>
    sub_total = 0
    sub_ann = 0
    for tag in main.find_all(['p', 'li']):
        if is_forbidden_ancestor(tag):
            continue
        cls = set(tag.get('class') or [])
        if tag.name == 'li' and (cls & {'t1', 't2', 't3'}):
            continue
        txt = tag.get_text('', strip=True)
        is_sub = len(txt) >= 24
        if is_sub:
            sub_total += 1
        did = annotate_paragraph_dom(soup, tag)
        if is_sub and did:
            sub_ann += 1
    return html_str[:m_main.start()] + m_main.group(1) + str(soup) + m_main.group(3) + html_str[m_main.end():], sub_total, sub_ann

def inject_assets_and_ver(h, old_vers, new_ver):
    for ov in old_vers:
        h = h.replace(ov, new_ver)
    h = re.sub(r'<link[^>]+href="assets/t13[56]\.css[^"]*"[^>]*>', '', h)
    h = re.sub(r'<script[^>]+src="assets/t13[56]\.js[^"]*"[^>]*></script>', '', h)
    h = h.replace('</head>', f'<link rel="stylesheet" href="assets/t136.css?v={new_ver}"></head>', 1)
    h = h.replace('</body>', f'<script defer src="assets/t136.js?v={new_ver}"></script></body>', 1)
    return h

def run_site(site):
    if site == "tfu":
        root = TFU_ROOT
        old_vers = ["v20261231-40", "v20261231-39", "v20261231-38"]
        new_ver = "v20261231-41"
    else:
        root = TEC_ROOT
        old_vers = ["v20261231-43", "v20261231-42", "v20261231-41"]
        new_ver = "v20261231-44"

    files = sorted(root.glob("*.html"))
    tot_sub, tot_ann = 0, 0
    for hf in files:
        h = hf.read_text("utf-8")
        h = clean_tfu_html(hf.name, h) if site == "tfu" else clean_tec_html(hf.name, h)
        h, st, sa = process_html_dom(h)
        h = h.replace('五个唯独', '五大唯独')
        tot_sub += st
        tot_ann += sa
        h = inject_assets_and_ver(h, old_vers, new_ver)
        hf.write_text(h, "utf-8")
    pct = (100.0 * tot_ann / tot_sub) if tot_sub else 0.0
    print(f"[{site}] Processed {len(files)} HTML files -> {new_ver} | substantive prose coverage: {tot_ann}/{tot_sub} ({pct:.1f}%)")

if __name__ == "__main__":
    for s in (sys.argv[1:] or ["tfu", "tec"]):
        run_site(s)
