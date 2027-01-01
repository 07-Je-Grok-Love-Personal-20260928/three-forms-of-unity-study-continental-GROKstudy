#!/usr/bin/env python3
"""t134: Reproducible build script for TFU (v20261231-39) and TEC (v20261231-42).
1. Ultra-sleek translucent 2-dot & vertical icon-only menu (via assets/t134.css + t134.js)
2. Cross-site sister links at the end of both topbars
3. Clean 3-layer 4-mode semantic memory annotation system (unwraps all old noisy/nested hl-* spans)
4. Universal single/multi-chapter Bible citation linker + missing RCUV 2010 chapter backfill
5. TFU swap Group ④ (专题 4.1-4.7) & Group ⑥ (讲座 6.1-6.3) + new standalone topic pages
6. Version bump & asset injection across all HTML pages of both sites.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

TFU_ROOT = Path("/workspace/three-forms-of-unity-study-continental-20261017")
TEC_ROOT = Path("/workspace/three-ecumenical-creeds-study-continental-20261014")

TFU_URL = "https://07-je-grok-love-personal-20260928.github.io/three-forms-of-unity-study-continental-GROKstudy/"
TEC_URL = "https://07-je-grok-love-personal-20260928.github.io/three-ecumenical-creeds-study-continental-GROKstudy/"

MAX_CHAP = {
    'GEN':50,'EXO':40,'LEV':27,'NUM':36,'DEU':34,'JOS':24,'JDG':21,'RUT':4,'1SA':31,'2SA':24,
    '1KI':22,'2KI':25,'1CH':29,'2CH':36,'EZR':10,'NEH':13,'EST':10,'JOB':42,'PSA':150,'PRO':31,
    'ECC':12,'SNG':8,'ISA':66,'JER':52,'LAM':5,'EZK':48,'DAN':12,'HOS':14,'JOL':3,'AMO':9,
    'OBA':1,'JON':4,'MIC':7,'NAM':3,'HAB':3,'ZEP':3,'HAG':2,'ZEC':14,'MAL':4,
    'MAT':28,'MRK':16,'LUK':24,'JHN':21,'ACT':28,'ROM':16,'1CO':16,'2CO':13,'GAL':6,'EPH':6,
    'PHP':4,'COL':4,'1TH':5,'2TH':3,'1TI':6,'2TI':4,'TIT':3,'PHM':1,'HEB':13,'JAS':5,
    '1PE':5,'2PE':3,'1JN':5,'2JN':1,'3JN':1,'JUD':1,'REV':22
}
SINGLE_CH = {'OBA','PHM','2JN','3JN','JUD'}
BOOK_ORDER = list(MAX_CHAP.keys())
FHL_SHORT = {
    'GEN':'创','EXO':'出','LEV':'利','NUM':'民','DEU':'申','JOS':'书','JDG':'士','RUT':'得',
    '1SA':'撒上','2SA':'撒下','1KI':'王上','2KI':'王下','1CH':'代上','2CH':'代下','EZR':'拉',
    'NEH':'尼','EST':'斯','JOB':'伯','PSA':'诗','PRO':'箴','ECC':'传','SNG':'歌','ISA':'赛',
    'JER':'耶','LAM':'哀','EZK':'结','DAN':'但','HOS':'何','JOL':'珥','AMO':'摩','OBA':'俄',
    'JON':'拿','MIC':'弥','NAM':'鸿','HAB':'哈','ZEP':'番','HAG':'该','ZEC':'亚','MAL':'玛',
    'MAT':'太','MRK':'可','LUK':'路','JHN':'约','ACT':'徒','ROM':'罗','1CO':'林前','2CO':'林后',
    'GAL':'加','EPH':'弗','PHP':'腓','COL':'西','1TH':'帖前','2TH':'帖后','1TI':'提前','2TI':'提后',
    'TIT':'多','PHM':'门','HEB':'来','JAS':'雅','1PE':'彼前','2PE':'彼后','1JN':'约一','2JN':'约二',
    '3JN':'约三','JUD':'犹','REV':'启'
}
ALIAS = {
    '创':'GEN','创世记':'GEN','出':'EXO','出埃及记':'EXO','利':'LEV','利未记':'LEV','民':'NUM','民数记':'NUM','申':'DEU','申命记':'DEU',
    '书':'JOS','约书亚记':'JOS','士':'JDG','士师记':'JDG','得':'RUT','路得记':'RUT',
    '撒上':'1SA','撒母耳记上':'1SA','撒下':'2SA','撒母耳记下':'2SA','王上':'1KI','列王纪上':'1KI','王下':'2KI','列王纪下':'2KI',
    '代上':'1CH','历代志上':'1CH','代下':'2CH','历代志下':'2CH','拉':'EZR','以斯拉记':'EZR','尼':'NEH','尼希米记':'NEH','斯':'EST','以斯帖记':'EST',
    '伯':'JOB','约伯记':'JOB','诗':'PSA','诗篇':'PSA','箴':'PRO','箴言':'PRO','传':'ECC','传道书':'ECC','歌':'SNG','雅歌':'SNG',
    '赛':'ISA','以赛亚书':'ISA','耶':'JER','耶利米书':'JER','哀':'LAM','耶利米哀歌':'LAM','结':'EZK','以西结书':'EZK','但':'DAN','但以理书':'DAN',
    '何':'HOS','何西阿书':'HOS','珥':'JOL','约珥书':'JOL','摩':'AMO','阿摩司书':'AMO','俄':'OBA','俄巴底亚书':'OBA','拿':'JON','约拿书':'JON',
    '弥':'MIC','弥迦书':'MIC','鸿':'NAM','那鸿书':'NAM','哈':'HAB','哈巴谷书':'HAB','番':'ZEP','西番雅书':'ZEP','该':'HAG','哈该书':'HAG',
    '亚':'ZEC','撒迦利亚书':'ZEC','玛':'MAL','玛拉基书':'MAL',
    '太':'MAT','马太':'MAT','马太福音':'MAT','可':'MRK','马可':'MRK','马可福音':'MRK','路':'LUK','路加':'LUK','路加福音':'LUK',
    '约':'JHN','约翰':'JHN','约翰福音':'JHN','徒':'ACT','使徒行传':'ACT',
    '罗':'ROM','罗马书':'ROM','林前':'1CO','哥林多前书':'1CO','林后':'2CO','哥林多后书':'2CO',
    '加':'GAL','加拉太书':'GAL','弗':'EPH','以弗所书':'EPH','腓':'PHP','腓立比书':'PHP','西':'COL','歌罗西书':'COL',
    '帖前':'1TH','帖撒罗尼迦前书':'1TH','帖后':'2TH','帖撒罗尼迦后书':'2TH',
    '提前':'1TI','提摩太前书':'1TI','提后':'2TI','提摩太后书':'2TI','多':'TIT','提多书':'TIT','门':'PHM','腓利门书':'PHM',
    '来':'HEB','希伯来书':'HEB','雅':'JAS','雅各书':'JAS','彼前':'1PE','彼得前书':'1PE','彼后':'2PE','彼得后书':'2PE',
    '约壹':'1JN','约一':'1JN','约翰一书':'1JN','约翰壹书':'1JN','约贰':'2JN','约二':'2JN','约翰二书':'2JN','约翰贰书':'2JN',
    '约叁':'3JN','约三':'3JN','约翰三书':'3JN','约翰叁书':'3JN','犹':'JUD','犹大书':'JUD','启':'REV','启示录':'REV'
}

BK_PAT = '|'.join(sorted(ALIAS.keys(), key=len, reverse=True))
BIBLE_RE = re.compile(
    r'(?<![A-Za-z])'
    r'(?P<bk>' + BK_PAT + r')'
    r'(?P<spec>\d{1,3}(?:[:：]\d{1,3})?(?:[\-－—–~～]\d{1,3}(?:[:：]\d{1,3})?)?'
    r'(?:[、,]\d{1,3}(?:[:：]\d{1,3})?(?:[\-－—–~～]\d{1,3}(?:[:：]\d{1,3})?)?)*)'
    r'(?![年岁日条问点页卷代世纪%万千百十个位次])'
)
VERY_AMBIGUOUS = {'约','可','多','但','何','书','门','来','加','得','拉','传','歌','拿','路'}

def valid_bible_match(text, m):
    bk_txt = m.group('bk')
    spec = m.group('spec')
    bk = ALIAS.get(bk_txt)
    if not bk: return False
    has_colon = (':' in spec or '：' in spec)
    first_num = int(re.match(r'\d+', spec).group(0))
    if bk in SINGLE_CH:
        if has_colon:
            if first_num != 1: return False
        else:
            if first_num < 1 or first_num > 25: return False
    else:
        if first_num < 1 or first_num > MAX_CHAP[bk]: return False
    if not has_colon and bk_txt in VERY_AMBIGUOUS:
        before = text[max(0, m.start()-1):m.start()]
        after = text[m.end():m.end()+1]
        if before not in ('（','(','；',';','、','，',',',' ','[','【') and after not in ('）',')','；',';','、','，',',','章'):
            return False
    if m.start() > 0 and text[m.start()-1] in ('大','第','主','问','条','卷','约'):
        return False
    return True

def link_bible_in_html(html_str):
    m_main = re.search(r'(<main[^>]*>)([\s\S]*?)(</main>)', html_str)
    if not m_main: return html_str
    body = m_main.group(2)
    FORBID = {'script','style','svg','a','button','code','pre','sup','title','desc'}
    stack = []
    tokens = re.split(r'(<[^>]+>)', body)
    out = []
    for tok in tokens:
        if tok.startswith('<'):
            tm = re.match(r'^<\s*(/?)\s*([a-zA-Z0-9]+)', tok)
            if tm:
                closing, tag = tm.group(1) == '/', tm.group(2).lower()
                if closing:
                    if stack and stack[-1][0] == tag: stack.pop()
                elif not tok.endswith('/>') and tag not in ('br','hr','img','input','meta','link','path','circle','rect','line','polygon','polyline'):
                    is_vref = 'vref' in tok or 'about-page' in tok
                    stack.append((tag, tag in FORBID or is_vref))
            out.append(tok)
        else:
            if any(f for _, f in stack) or not tok.strip():
                out.append(tok)
                continue
            def repl(m):
                if not valid_bible_match(tok, m): return m.group(0)
                full = m.group(0)
                return f'<button type="button" class="vref" data-ref="{full}">{full}</button>'
            out.append(BIBLE_RE.sub(repl, tok))
    return html_str[:m_main.start()] + m_main.group(1) + ''.join(out) + m_main.group(3) + html_str[m_main.end():]

FLOW_RE = re.compile(
    r'(第一|第二|第三|第四|不仅|而且|然而|但是|并非|而是|因为|所以|故此|因此|若没有|唯独|总而言之|一方面|另一方面|相反地)'
)
TERM_LIST = sorted([
    '耶稣基督','三位一体','救赎之约','行为之约','恩典之约','无条件拣选','限定代赎','全然败坏',
    '不可抗拒之恩','圣徒坚忍','圣徒永蒙保守','律法三重功用','因信称义','神人二性','基督宝血',
    '圣灵重生','儿女名分','有效呼召','教会惩戒','真教会','赎罪祭','圣经权威','神的主权',
    '神的荣耀','悔改归信','唯独圣经','唯独基督','唯独恩典','唯独信心','唯独神荣耀',
    '中保','宝血','成圣','称义','圣约','拣选','重生','洗礼','圣餐','永生','代赎','罪债'
], key=len, reverse=True)
TERM_RE = re.compile('(' + '|'.join(re.escape(x) for x in TERM_LIST) + ')')
THESIS_KW = re.compile(
    r'(唯一的安慰|身体和灵魂都不属于我自己|属于我信实的救主耶稣基督|完全偿还了我一切的罪债|'
    r'叫万事互相效力|确保我得到永生|唯独因着真信心|白白赐给我|完全的补赎|公义和圣洁|'
    r'真正无罪的人|又是真正的上帝|神人二性|藉着圣灵|罪得赦免|永远的生命|'
    r'荣耀神，并以他为乐|以他为乐|圣经都是神所默示|全部救恩|恩典之约|'
    r'纯正宣讲福音|合宜施行圣礼|施行教会惩戒|不可抗拒|永远保守|无条件拣选)'
)

def strip_old_highlights(html_str):
    pat = re.compile(r'<span class="hl-(?:core|christ|logic|key|thesis|flow|term)">([^<]*(?:<(?!span class="hl-)[^<]*)*?)</span>')
    cur = html_str
    for _ in range(12):
        nxt = pat.sub(r'\1', cur)
        if nxt == cur: break
        cur = nxt
    cur = re.sub(r'\bt134-ann\b', '', cur)
    cur = re.sub(r'class="\s+', 'class="', cur)
    cur = re.sub(r'\s+"', '"', cur)
    return cur

def annotate_segment_list(inner_html):
    FORBID = {'script','style','svg','a','button','code','pre','sup','span'}
    tokens = re.split(r'(<[^>]+>)', inner_html)
    stack = []
    thesis_cnt = 0
    flow_cnt = 0
    term_used = set()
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
                    allow = (tag == 'span' and 'qa-text' in tok) or (tag not in FORBID)
                    stack.append((tag, not allow))
            out.append(tok)
            continue
        if any(f for _, f in stack) or len(tok.strip()) < 4:
            out.append(tok)
            continue
        intervals = []
        def overlaps(a, b):
            return any(not (b <= s or a >= e) for s, e, _ in intervals)
        if thesis_cnt < 1:
            mt = THESIS_KW.search(tok)
            if mt:
                intervals.append((mt.start(), mt.end(), 'hl-thesis'))
                thesis_cnt += 1
            elif len(tok.strip()) >= 18:
                clauses = re.split(r'([，。；：！？])', tok)
                pos = 0
                for c in clauses:
                    cl = c.strip()
                    if 8 <= len(cl) <= 24 and re.search(r'[\u4e00-\u9fff]{6,}', cl) and not cl.startswith(('例如','比如','参','见')):
                        st = tok.find(cl, pos)
                        if st >= 0 and not overlaps(st, st + len(cl)):
                            intervals.append((st, st + len(cl), 'hl-thesis'))
                            thesis_cnt += 1
                            break
                    pos += len(c)
        if flow_cnt < 2:
            for mf in FLOW_RE.finditer(tok):
                if flow_cnt >= 2: break
                if not overlaps(mf.start(), mf.end()):
                    intervals.append((mf.start(), mf.end(), 'hl-flow'))
                    flow_cnt += 1
        if len(term_used) < 3:
            for mr in TERM_RE.finditer(tok):
                if len(term_used) >= 3: break
                w = mr.group(0)
                if w in term_used: continue
                if not overlaps(mr.start(), mr.end()):
                    intervals.append((mr.start(), mr.end(), 'hl-term'))
                    term_used.add(w)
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

def apply_annotations(html_str):
    html_str = strip_old_highlights(html_str)
    m_main = re.search(r'(<main[^>]*>)([\s\S]*?)(</main>)', html_str)
    if not m_main: return html_str
    body = m_main.group(2)
    protected = []
    def save_prot(m):
        protected.append(m.group(0))
        return f"__T134_PROT_{len(protected)-1}__"
    body = re.sub(r'<details[^>]*class="[^"]*about-page[^"]*"[^>]*>[\s\S]*?</details>', save_prot, body)
    body = re.sub(r'<svg[\s\S]*?</svg>', save_prot, body)
    def repl_p(m):
        open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)
        if 't134-noann' in open_tag or 'class="src' in open_tag:
            return m.group(0)
        new_inner, changed = annotate_segment_list(inner)
        if not changed: return m.group(0)
        if 'class="' in open_tag:
            open_tag = re.sub(r'class="([^"]*)"', r'class="\1 t134-ann"', open_tag, count=1)
        else:
            open_tag = open_tag[:-1] + ' class="t134-ann">'
        return open_tag + new_inner + close_tag
    body = re.sub(r'(<p\b[^>]*>)([\s\S]*?)(</p>)', repl_p, body)
    body = re.sub(r'(<h4\b[^>]*class="[^"]*qh[^"]*"[^>]*>)([\s\S]*?)(</h4>)', repl_p, body)
    for i, val in enumerate(protected):
        body = body.replace(f"__T134_PROT_{i}__", val)
    return html_str[:m_main.start()] + m_main.group(1) + body + m_main.group(3) + html_str[m_main.end():]

TFU_TOPICS = [
    ("4.1", "sot-sola.html", "✨", "五大唯独", "唯独圣经·基督·恩典·信心·神荣耀"),
    ("4.2", "topic-covenant.html", "🌈", "圣约神学与圣经神学", "三约架构·历史六约·两约合一"),
    ("4.3", "sot-grace.html", "🤲", "救恩论与救赎次序", "恩典·称义·成圣·九步救赎链"),
    ("4.4", "sot-tulip.html", "🌷", "多特五要点（TULIP）深析", "五要点正统对照·误解澄清"),
    ("4.5", "sot-law.html", "⚖️", "律法与律法三重功用", "律法福音区分·三重功用·十诫精义"),
    ("4.6", "topic-church.html", "⛪", "真教会三记号与圣礼", "宣道·圣礼·惩戒·洗礼与圣餐"),
    ("4.7", "memory.html", "🧠", "记忆地图与综合自测", "口诀·5模导图·翻卡·52周计划"),
]

def build_topic_nav(cur_file):
    links = []
    for num, fn, ico, title, _ in TFU_TOPICS:
        cls = ' class="cur"' if fn == cur_file else ''
        links.append(f'<a href="{fn}"{cls}>{ico} {num} {title}</a>')
    return '<nav class="t134-topic-nav" aria-label="专题快捷切换">' + ''.join(links) + '</nav>'

def build_topic_hub_cards():
    cards = []
    for num, fn, ico, title, desc in TFU_TOPICS:
        cards.append(f'<a class="t134-topic-card" href="{fn}"><span class="tc-num">{num}</span><span class="tc-title">{ico} {title}</span><span class="tc-desc">{desc}</span></a>')
    return '<div class="t134-topic-grid">' + ''.join(cards) + '</div>'

COVENANT_SVG = """<div class="t134-svg-wrap"><svg viewBox="0 0 820 260" role="img" aria-label="欧陆改革宗圣约神学与历史六约脉络图">
  <rect x="8" y="8" width="804" height="244" rx="16" fill="var(--pnl)" stroke="var(--gb)" stroke-width="1.2"/>
  <text x="410" y="34" text-anchor="middle" fill="var(--gold2)" font-size="16" font-weight="800">永恒救赎之约（Pactum Salutis）→ 历史圣约展开</text>
  <rect x="170" y="46" width="480" height="32" rx="10" fill="rgba(224,184,76,0.12)" stroke="var(--gold)" stroke-width="1.2"/>
  <text x="410" y="67" text-anchor="middle" fill="var(--hi)" font-size="13" font-weight="700">圣父拣选 · 圣子作中保代赎 · 圣灵施行恩典（弗1:3-14）</text>
  <line x1="74" y1="142" x2="746" y2="142" stroke="var(--gold)" stroke-width="2" stroke-dasharray="5 5" opacity="0.6"/>
  <g><rect x="24" y="106" width="112" height="72" rx="12" fill="var(--pnl)" stroke="#f28ba8" stroke-width="1.5"/>
    <text x="80" y="130" text-anchor="middle" fill="#f9a8d4" font-size="13" font-weight="800">行为之约</text>
    <text x="80" y="150" text-anchor="middle" fill="var(--tx)" font-size="11">亚当代表全人类</text>
    <text x="80" y="167" text-anchor="middle" fill="var(--mut)" font-size="10.5">创2:16-17</text></g>
  <g><rect x="154" y="106" width="112" height="72" rx="12" fill="var(--pnl)" stroke="#60a5fa" stroke-width="1.5"/>
    <text x="210" y="130" text-anchor="middle" fill="#93c5fd" font-size="13" font-weight="800">原始福音</text>
    <text x="210" y="150" text-anchor="middle" fill="var(--tx)" font-size="11">女人的后裔</text>
    <text x="210" y="167" text-anchor="middle" fill="var(--mut)" font-size="10.5">创3:15</text></g>
  <g><rect x="284" y="106" width="112" height="72" rx="12" fill="var(--pnl)" stroke="#34d399" stroke-width="1.5"/>
    <text x="340" y="130" text-anchor="middle" fill="#6ee7b7" font-size="13" font-weight="800">亚伯拉罕之约</text>
    <text x="340" y="150" text-anchor="middle" fill="var(--tx)" font-size="11">万国得福·割礼印记</text>
    <text x="340" y="167" text-anchor="middle" fill="var(--mut)" font-size="10.5">创17:7·加3:16</text></g>
  <g><rect x="414" y="106" width="112" height="72" rx="12" fill="var(--pnl)" stroke="#fbbf24" stroke-width="1.5"/>
    <text x="470" y="130" text-anchor="middle" fill="#fde68a" font-size="13" font-weight="800">摩西之约</text>
    <text x="470" y="150" text-anchor="middle" fill="var(--tx)" font-size="11">十诫·会幕献祭影儿</text>
    <text x="470" y="167" text-anchor="middle" fill="var(--mut)" font-size="10.5">出19-20·来10:1</text></g>
  <g><rect x="544" y="106" width="112" height="72" rx="12" fill="var(--pnl)" stroke="#a78bfa" stroke-width="1.5"/>
    <text x="600" y="130" text-anchor="middle" fill="#c4b5fd" font-size="13" font-weight="800">大卫之约</text>
    <text x="600" y="150" text-anchor="middle" fill="var(--tx)" font-size="11">永远的国度宝座</text>
    <text x="600" y="167" text-anchor="middle" fill="var(--mut)" font-size="10.5">撒下7:12-16</text></g>
  <g><rect x="674" y="106" width="122" height="72" rx="12" fill="rgba(224,184,76,0.14)" stroke="var(--gold)" stroke-width="2"/>
    <text x="735" y="130" text-anchor="middle" fill="var(--gold2)" font-size="13" font-weight="800">基督新约成全</text>
    <text x="735" y="150" text-anchor="middle" fill="var(--hi)" font-size="11">宝血立约·洗礼圣餐</text>
    <text x="735" y="167" text-anchor="middle" fill="var(--gold2)" font-size="10.5">路22:20·来8:6</text></g>
  <rect x="154" y="196" width="642" height="36" rx="10" fill="rgba(52,211,153,0.1)" stroke="#34d399" stroke-width="1.2"/>
  <text x="475" y="219" text-anchor="middle" fill="var(--hi)" font-size="12.5" font-weight="700">同一个恩典之约（本质合一，施行递进）：旧约借应许与预表，新约借基督实体成全（HC 问19, 74）</text>
</svg></div>"""

CHURCH_SVG = """<div class="t134-svg-wrap"><svg viewBox="0 0 820 250" role="img" aria-label="真教会三记号与两项圣礼关系图">
  <rect x="8" y="8" width="804" height="234" rx="16" fill="var(--pnl)" stroke="var(--gb)" stroke-width="1.2"/>
  <text x="410" y="34" text-anchor="middle" fill="var(--gold2)" font-size="16" font-weight="800">真教会三记号（BC 第29条）与两项圣礼（HC 主日25-31）</text>
  <g><rect x="34" y="54" width="232" height="74" rx="12" fill="rgba(224,184,76,0.1)" stroke="var(--gold)" stroke-width="1.6"/>
    <text x="150" y="80" text-anchor="middle" fill="var(--gold2)" font-size="14" font-weight="800">① 纯正宣讲福音</text>
    <text x="150" y="102" text-anchor="middle" fill="var(--tx)" font-size="12">圣道是信心之母（罗10:17）</text>
    <text x="150" y="119" text-anchor="middle" fill="var(--mut)" font-size="11">以圣经为唯一准绳</text></g>
  <g><rect x="294" y="54" width="232" height="74" rx="12" fill="rgba(96,165,250,0.1)" stroke="#60a5fa" stroke-width="1.6"/>
    <text x="410" y="80" text-anchor="middle" fill="#93c5fd" font-size="14" font-weight="800">② 合宜施行圣礼</text>
    <text x="410" y="102" text-anchor="middle" fill="var(--tx)" font-size="12">可见的圣记号与印记（HC 问66）</text>
    <text x="410" y="119" text-anchor="middle" fill="var(--mut)" font-size="11">仅洗礼与圣餐两项</text></g>
  <g><rect x="554" y="54" width="232" height="74" rx="12" fill="rgba(52,211,153,0.1)" stroke="#34d399" stroke-width="1.6"/>
    <text x="670" y="80" text-anchor="middle" fill="#6ee7b7" font-size="14" font-weight="800">③ 忠心施行教会惩戒</text>
    <text x="670" y="102" text-anchor="middle" fill="var(--tx)" font-size="12">天国钥匙权柄（太18:15-18）</text>
    <text x="670" y="119" text-anchor="middle" fill="var(--mut)" font-size="11">挽回罪人·保守教会圣洁</text></g>
  <line x1="410" y1="128" x2="240" y2="154" stroke="#60a5fa" stroke-width="1.5" opacity="0.65"/>
  <line x1="410" y1="128" x2="580" y2="154" stroke="#60a5fa" stroke-width="1.5" opacity="0.65"/>
  <g><rect x="74" y="154" width="310" height="68" rx="12" fill="var(--pnl)" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="229" y="179" text-anchor="middle" fill="#7dd3fc" font-size="13.5" font-weight="800">💧 洗礼（入约记号 · 替代割礼）</text>
    <text x="229" y="200" text-anchor="middle" fill="var(--tx)" font-size="11.5">印证基督宝血与圣灵洗净 · 含信徒婴孩（西2:11-12）</text></g>
  <g><rect x="436" y="154" width="310" height="68" rx="12" fill="var(--pnl)" stroke="#f59e0b" stroke-width="1.5"/>
    <text x="591" y="179" text-anchor="middle" fill="#fcd34d" font-size="13.5" font-weight="800">🍞 圣餐（养育记号 · 替代逾越节）</text>
    <text x="591" y="200" text-anchor="middle" fill="var(--tx)" font-size="11.5">凭信借圣灵真领受基督身体宝血（林前10:16）</text></g>
</svg></div>"""

def extract_section(html_str, sec_id):
    m = re.search(rf'<section[^>]*id="{re.escape(sec_id)}"[^>]*>[\s\S]*?</section>', html_str)
    return m.group(0) if m else ''

def build_tfu_new_topic_pages():
    topics_html = (TFU_ROOT / "topics.html").read_text("utf-8")
    ordo_html = (TFU_ROOT / "sot-ordo.html").read_text("utf-8")
    law_html = (TFU_ROOT / "sot-law.html").read_text("utf-8")
    sec_cov = extract_section(topics_html, "tp-cov")
    sec_law = extract_section(topics_html, "tp-law")
    sec_church = extract_section(topics_html, "tp-church")
    sec_ordo = extract_section(topics_html, "tp-ordo")
    m_shell = re.search(r'^([\s\S]*?<main[^>]*>)([\s\S]*?)(</main>[\s\S]*)$', topics_html)
    shell_pre, _, shell_post = m_shell.group(1), m_shell.group(2), m_shell.group(3)
    about_m = re.search(r'<details[^>]*class="[^"]*about-page[^"]*"[^>]*>[\s\S]*?</details>', topics_html)
    about_block = about_m.group(0) if about_m else ''
    def make_page(filename, page_title, desc, body_html):
        pre = re.sub(r'<title>[^<]*</title>', f'<title>{page_title}</title>', shell_pre, count=1)
        pre = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', pre, count=1)
        full = pre + f'<header class="pg-hd"><h1>{page_title}</h1></header>' + build_topic_nav(filename) + body_html + about_block + '<div id="bot"></div>' + shell_post
        (TFU_ROOT / filename).write_text(full, "utf-8")

    cov_extra = (
        '<section id="cov-three" class="sec"><h2>三约核心架构对照（欧陆改革宗正统圣约神学）</h2>'
        '<p>欧陆改革宗神学以圣约为贯通全本圣经的脊椎：永恒中的<strong>救赎之约</strong>奠定根基，创造中的<strong>行为之约</strong>显明人的责任与堕落，堕落后的<strong>恩典之约</strong>从创3:15直到新天新地，唯独在耶稣基督里成全一切应许（路24:27；林后1:20）。</p>'
        + COVENANT_SVG +
        '<div class="tw"><table class="tbl"><thead><tr><th>圣约名称</th><th>立约双方</th><th>中保与代表</th><th>条件与应许</th><th>核心经文与信条</th></tr></thead><tbody>'
        '<tr><td><strong>救赎之约</strong><br><small>Pactum Salutis</small></td><td>永恒三一真神内部（圣父、圣子、圣灵）</td><td>圣子甘愿作选民的保证与中保</td><td>圣子道成肉身顺服至死；圣父赐选民与荣耀，圣灵施行救恩</td><td>诗2:7-8；约17:1-6；弗1:3-14；多特一章7条</td></tr>'
        '<tr><td><strong>行为之约</strong><br><small>Foedus Operum</small></td><td>创造主神与全人类元首亚当</td><td>亚当（无中保，直接立约）</td><td>完全顺服得永生；违背必死（亚当违约，罪与死临到众人）</td><td>创2:16-17；何6:7；罗5:12-19；HC 问6-9</td></tr>'
        '<tr><td><strong>恩典之约</strong><br><small>Foedus Gratiae</small></td><td>施恩的神与在基督里的选民及其后裔</td><td>唯独耶稣基督（神人二性中保）</td><td>基督替守行为之约并承担刑罚；人唯独凭信心领受白白救恩</td><td>创3:15；创17:7；耶31:31-34；来8:6；HC 问19, 74；BC 第17条</td></tr>'
        '</tbody></table></div></section>'
        '<section id="cov-unity" class="sec"><h2>旧约与新约的本质合一与施行递进</h2>'
        '<p>改革宗与时代论的核心分野在于：旧约圣徒与新约圣徒<strong>同属一个恩典之约</strong>，同靠一位救主耶稣基督，同因信称义（罗4:1-16；加3:6-9）。旧约藉着预表、献祭、割礼与逾越节指向将要来的基督；新约藉着基督已成的救赎、洗礼与圣餐，将更丰盛的圣灵与普世万民的恩典显明出来（西2:11-17；来10:1-14）。</p></section>'
    )
    make_page("topic-covenant.html", "4.2 圣约神学与圣经神学", "欧陆改革宗圣约神学：救赎之约、行为之约、恩典之约、历史六约脉络与两约合一。", (sec_cov or "") + cov_extra)

    church_extra = (
        '<section id="ch-sacraments" class="sec"><h2>真教会三记号与两项圣礼精义</h2>'
        '<p>比利时信条第27–35条与海德堡要理问答主日25–31将教会论与圣礼论紧密相连：教会不是人的社团，而是基督藉圣道与圣灵从创世以来直到末世所召聚、保护并保守的选民群体（HC 问54；弗5:25-27）。</p>'
        + CHURCH_SVG +
        '<div class="tw"><table class="tbl"><thead><tr><th>比较维度</th><th>💧 洗礼（HC 主日26–27 · BC 34）</th><th>🍞 圣餐（HC 主日28–30 · BC 35）</th></tr></thead><tbody>'
        '<tr><td><strong>旧约对应</strong></td><td>割礼（创17:7-14；西2:11-12）</td><td>逾越节羔羊（出12；林前5:7）</td></tr>'
        '<tr><td><strong>可见记号</strong></td><td>奉父子圣灵的名用水施洗（太28:19）</td><td>擘开的饼与倒出的杯（林前11:23-26）</td></tr>'
        '<tr><td><strong>属灵实体</strong></td><td>基督的宝血洗净罪债，圣灵重生并更新我们</td><td>基督被钉的身体与流出的宝血，喂养信徒灵魂直到永生</td></tr>'
        '<tr><td><strong>受领对象</strong></td><td>认信的成人及其圣约婴孩（徒2:39；林前7:14）</td><td>已认信、能省察自己并凭信领受的圣约成员（林前11:28）</td></tr>'
        '<tr><td><strong>改革宗辨析</strong></td><td>拒绝“洗礼自动重生”与“拒绝婴儿洗”；水本身不洗罪，乃印证圣约应许</td><td>拒绝天主教变质说、路德宗同质说与纯纪念说：基督借圣灵真实属灵同在</td></tr>'
        '</tbody></table></div></section>'
    )
    make_page("topic-church.html", "4.6 真教会三记号与圣礼", "欧陆改革宗真教会三记号（宣道、圣礼、惩戒）与洗礼、圣餐正统神学精义。", (sec_church or "") + church_extra)

    grace_html = re.sub(r'<title>[^<]*</title>', '<title>4.3 救恩论与救赎次序</title>', ordo_html, count=1)
    grace_html = re.sub(r'<h1[^>]*>.*?</h1>', '<h1>4.3 救恩论与救赎次序</h1>', grace_html, count=1, flags=re.S)
    if sec_ordo and 'id="tp-ordo"' not in grace_html:
        grace_html = re.sub(r'(<details[^>]*class="[^"]*about-page)', lambda m: sec_ordo + m.group(1), grace_html, count=1)
    grace_html = re.sub(r'<nav class="t134-topic-nav"[^>]*>.*?</nav>', '', grace_html, flags=re.S)
    grace_html = re.sub(r'(</h1>(?:\s*</header>)?)', lambda m: m.group(1) + build_topic_nav("sot-grace.html"), grace_html, count=1)
    (TFU_ROOT / "sot-grace.html").write_text(grace_html, "utf-8")

    ordo_sync = re.sub(r'<title>[^<]*</title>', '<title>4.3 救恩论与救赎次序</title>', ordo_html, count=1)
    ordo_sync = re.sub(r'<h1[^>]*>.*?</h1>', '<h1>4.3 救恩论与救赎次序</h1>', ordo_sync, count=1, flags=re.S)
    ordo_sync = re.sub(r'<nav class="t134-topic-nav"[^>]*>.*?</nav>', '', ordo_sync, flags=re.S)
    ordo_sync = re.sub(r'(</h1>(?:\s*</header>)?)', lambda m: m.group(1) + build_topic_nav("sot-grace.html"), ordo_sync, count=1)
    (TFU_ROOT / "sot-ordo.html").write_text(ordo_sync, "utf-8")

    if sec_law and 'id="tp-law"' not in law_html:
        law_html = re.sub(r'(<details[^>]*class="[^"]*about-page)', lambda m: sec_law + m.group(1), law_html, count=1)
    law_html = re.sub(r'<title>[^<]*</title>', '<title>4.5 律法与律法三重功用</title>', law_html, count=1)
    law_html = re.sub(r'<h1[^>]*>.*?</h1>', '<h1>4.5 律法与律法三重功用</h1>', law_html, count=1, flags=re.S)
    law_html = re.sub(r'<nav class="t134-topic-nav"[^>]*>.*?</nav>', '', law_html, flags=re.S)
    law_html = re.sub(r'(</h1>(?:\s*</header>)?)', lambda m: m.group(1) + build_topic_nav("sot-law.html"), law_html, count=1)
    (TFU_ROOT / "sot-law.html").write_text(law_html, "utf-8")

    for fn, new_t in [("sot-sola.html", "4.1 五大唯独"), ("sot-tulip.html", "4.4 多特五要点（TULIP）深析"), ("memory.html", "4.7 记忆地图与综合自测")]:
        p = TFU_ROOT / fn
        h = p.read_text("utf-8")
        h = re.sub(r'<title>[^<]*</title>', f'<title>{new_t}</title>', h, count=1)
        h = re.sub(r'<h1[^>]*>.*?</h1>', f'<h1>{new_t}</h1>', h, count=1, flags=re.S)
        h = re.sub(r'6\.3\s*记忆地图与自测', '4.7 记忆地图与综合自测', h)
        if fn != "memory.html":
            h = re.sub(r'<nav class="t134-topic-nav"[^>]*>.*?</nav>', '', h, flags=re.S)
            h = re.sub(r'(</h1>(?:\s*</header>)?)', lambda m: m.group(1) + build_topic_nav(fn), h, count=1)
        p.write_text(h, "utf-8")

    hub_cards = build_topic_hub_cards()
    for fn, hub_title in [("sot.html", "④ 欧陆改革宗核心专题总览"), ("topics.html", "④ 欧陆改革宗深化专题总览")]:
        p = TFU_ROOT / fn
        h = p.read_text("utf-8")
        h = re.sub(r'<title>[^<]*</title>', f'<title>{hub_title}</title>', h, count=1)
        h = re.sub(r'<h1[^>]*>.*?</h1>', f'<h1>{hub_title}</h1>', h, count=1, flags=re.S)
        h = re.sub(r'6\.[12]\s*(?:救恩教义专题|欧陆改革宗深化专题)', hub_title, h)
        h = re.sub(r'<div class="t134-topic-grid">.*?</div>', '', h, flags=re.S)
        h = re.sub(r'(</h1>(?:\s*</header>)?)', lambda m: m.group(1) + hub_cards, h, count=1)
        p.write_text(h, "utf-8")

def build_tfu_topbar(cur_file):
    groups = [
        ("①", "📜", "信条", [
            ("1.1", "index.html", "💚 海德堡要理问答", "52主日·129问逐字原文"),
            ("1.2", "bct.html", "📜 比利时信条", "37条逐字原文"),
            ("1.3", "dtt.html", "⚖️ 多特信经", "五项教义·驳斥谬误逐字原文"),
            ("1.4", "childq.html", "🌱 儿童要理问答", "150问简明问答"),
            ("1.5", "creedsx.html", "🕊️ 三大公教会信经", "使徒·尼西亚·亚他那修信经"),
        ]),
        ("②", "📖", "圣经", [
            ("2.1", "bible.html#bible", "📜 救赎历史主线", "创世记至启示录主轴"),
            ("2.2", "bible.html#bi-redemption", "🔗 旧约与新约合一", "应许与成全·两约对照"),
            ("2.3", "bible.html#bi-unity", "⚖️ 圣经与信条关系", "唯独圣经·规范与被规范"),
            ("2.4", "bible.html#bi-sola", "🗂️ 核心经卷教义索引", "66卷要义与经文索引"),
        ]),
        ("③", "🔍", "解读", [
            ("3.1", "hc.html", "💚 海德堡深读", "愁苦·拯救·感恩三部曲"),
            ("3.2", "bc.html", "📜 比利时深读", "系统神学37条脉络"),
            ("3.3", "dort.html", "⚖️ 多特深读", "TULIP五点历史与教义"),
        ]),
        ("④", "💎", "专题", [(num, fn, f"{ico} {title}", desc) for num, fn, ico, title, desc in TFU_TOPICS]),
        ("⑤", "🔀", "对照", [
            ("5.1", "compare.html", "🔀 比较与签署", "三信条结构与历史签署"),
            ("5.2", "westminster.html", "⛪ 威斯敏斯特对照", "欧陆与长老会准则对照"),
        ]),
        ("⑥", "🎓", "讲座", [
            ("6.1", "lec-hc.html", "🎓 海德堡讲座", "海德堡要理问答系统讲座"),
            ("6.2", "lec-dort.html", "🎓 多特信经学习", "多特信经逐条学习讲座"),
            ("6.3", "lec-bc.html", "🎓 比利时信条释义", "比利时信条37条释义"),
        ]),
        ("⑦", "🗂️", "指南", [
            ("7.1", "guide.html", "🧭 学习路径与进度", "学习进度环·视觉工具总览"),
            ("7.2", "sources.html", "🗂️ 来源与版本说明", "原文核对·参考书目·版本历史"),
        ]),
    ]
    parts = []
    for gn, gi, gname, items in groups:
        is_act = any(fn.split("#")[0] == cur_file for _, fn, _, _ in items)
        if gn == "⑥" and cur_file.startswith("lec-"): is_act = True
        if gn == "④" and cur_file in ("sot.html", "topics.html", "sot-ordo.html"): is_act = True
        act_cls = " act" if is_act else ""
        links = []
        for pn, href, pt, sm in items:
            la = "cur" if (href.split("#")[0] == cur_file and "#" not in href) else ""
            links.append(f'<a href="{href}" class="{la}"><span class="pn">{pn}</span><span class="pt">{pt}</span><small>{sm}</small></a>')
        parts.append(f'<div class="t128-ng{act_cls}"><button type="button" class="t128-ngb" aria-haspopup="true" aria-expanded="false"><span class="gn">{gn}</span><span class="gi">{gi}</span>{gname}<i>▾</i></button><div class="t128-ndd" role="menu"><b class="t128-ndh">{gn} {gname}</b>' + "".join(links) + '</div></div>')
    sister = f'<a class="t134-sister-link" href="{TEC_URL}" target="_blank" rel="noopener" title="前往三大公教会信经学习站">🕊️ 公信经<span class="t134-ext" aria-hidden="true">↗</span></a>'
    return '<nav class="t128-nav" aria-label="主导航分组">' + "".join(parts) + sister + '</nav>'

def update_tfu_toc(html_str, cur_file=""):
    m_toc = re.search(r'(<nav[^>]*id="toc"[^>]*>)([\s\S]*?)(</nav>)', html_str)
    if not m_toc: return html_str
    toc = m_toc.group(2)
    m_ol = re.search(r'(<ol\b[^>]*>)([\s\S]*)(</ol>)', toc)
    if not m_ol: return html_str
    ol_open, ol_body, ol_close = m_ol.group(1), m_ol.group(2), m_ol.group(3)
    items = []
    pos = 0
    while True:
        m_li = re.search(r'<li class="t1\b[^>]*>', ol_body[pos:])
        if not m_li: break
        start = pos + m_li.start()
        depth = 0
        for tm in re.finditer(r'<li\b|</li>', ol_body[start:]):
            if tm.group(0).startswith('<li'): depth += 1
            else:
                depth -= 1
                if depth == 0:
                    end = start + tm.end()
                    items.append(ol_body[start:end])
                    pos = end
                    break
        else:
            break
    if not items: return html_str
    by_page = {}
    for it in items:
        mp = re.search(r'data-page="([^"]+)"', it)
        if mp: by_page[mp.group(1)] = it
    def ren(it, old_s, new_s):
        return it.replace(old_s, new_s) if it else ''
    lec_hc = ren(by_page.get('lec-hc', ''), '4.1 海德堡讲座', '6.1 海德堡讲座')
    lec_dort = ren(by_page.get('lec-dort', ''), '4.2 多特信经学习', '6.2 多特信经学习')
    lec_bc = ren(by_page.get('lec-bc', ''), '4.3 比利时信条释义', '6.3 比利时信条释义')
    mem_it = ren(by_page.get('memory', ''), '6.3 记忆地图与自测', '4.7 记忆地图与综合自测')
    topic_items = []
    for num, fn, ico, title, _ in TFU_TOPICS[:6]:
        pg = fn.replace('.html', '')
        cur_c = ' cur' if fn == cur_file else ''
        topic_items.append(f'<li class="t1{cur_c}" data-page="{pg}"><div class="t1r"><a href="{fn}" data-e="{ico}">{num} {title}</a></div></li>')
    if mem_it:
        topic_items.append(mem_it)
    ordered_keys_pre = ['hct', 'bct', 'dtt', 'childq', 'creedsx', 'bible', 'hc', 'bc', 'dort']
    ordered_keys_mid = ['compare', 'westminster']
    ordered_keys_end = ['guide', 'sources']
    new_items = []
    for k in ordered_keys_pre:
        if k in by_page: new_items.append(by_page[k])
    new_items.extend(topic_items)
    for k in ordered_keys_mid:
        if k in by_page: new_items.append(by_page[k])
    for x in (lec_hc, lec_dort, lec_bc):
        if x: new_items.append(x)
    for k in ordered_keys_end:
        if k in by_page: new_items.append(by_page[k])
    new_toc = toc[:m_ol.start()] + ol_open + ''.join(new_items) + ol_close + toc[m_ol.end():]
    return html_str[:m_toc.start()] + m_toc.group(1) + new_toc + m_toc.group(3) + html_str[m_toc.end():]

def update_tfu_lec_headings(fn, html_str):
    if fn.startswith('lec-hc'): html_str = html_str.replace('4.1 海德堡讲座', '6.1 海德堡讲座')
    elif fn.startswith('lec-dort'): html_str = html_str.replace('4.2 多特信经学习', '6.2 多特信经学习')
    elif fn.startswith('lec-bc'): html_str = html_str.replace('4.3 比利时信条释义', '6.3 比利时信条释义')
    return html_str

def add_tec_sister_link(html_str):
    sister = f'<a class="t134-sister-link" href="{TFU_URL}" target="_blank" rel="noopener" title="前往三大联合信条学习站">📜 联合信条<span class="t134-ext" aria-hidden="true">↗</span></a>'
    html_str = re.sub(r'<a class="t134-sister-link"[^>]*>.*?</a>', '', html_str)
    html_str = re.sub(r'(<nav class="t128-nav"[^>]*>[\s\S]*?)(</nav>)', lambda m: m.group(1) + sister + m.group(2), html_str, count=1)
    return html_str

def inject_assets_and_version(html_str, old_vers, new_ver):
    for ov in old_vers:
        html_str = html_str.replace(ov, new_ver)
    html_str = re.sub(r'<link[^>]+href="assets/t134\.css[^"]*"[^>]*>', '', html_str)
    html_str = re.sub(r'<script[^>]+src="assets/t134\.js[^"]*"[^>]*></script>', '', html_str)
    html_str = html_str.replace('</head>', f'<link rel="stylesheet" href="assets/t134.css?v={new_ver}"></head>', 1)
    html_str = html_str.replace('</body>', f'<script defer src="assets/t134.js?v={new_ver}"></script></body>', 1)
    return html_str

def collect_and_backfill_rcuv(roots):
    needed = set()
    for root in roots:
        for hf in sorted(root.glob("*.html")):
            h = hf.read_text("utf-8")
            for raw in re.findall(r'data-ref="([^"]+)"', h):
                raw_c = re.sub(r'^[（(\[【]+|[）)\]】]+$', '', raw)
                raw_c = re.sub(r'^\d+(?=[\u4e00-\u9fff])', '', raw_c)
                last_bk = None
                for part in re.split(r'[;；、,，]', raw_c):
                    p = re.sub(r'\s+', '', part).replace('：', ':')
                    p = re.sub(r'[－—–~～]', '-', p)
                    m0 = re.match(r'^([1-3]?[A-Z]{2,3})\.(\d+)(?:-(\d+))?', p)
                    if m0 and m0.group(1) in MAX_CHAP:
                        bk = m0.group(1); c1 = int(m0.group(2))
                        c2 = int(m0.group(3)) if (m0.group(3) and '.' not in p[m0.end(2):]) else c1
                        last_bk = bk
                        if bk in SINGLE_CH: needed.add((bk, 1))
                        else:
                            for c in range(c1, min(c2, c1+9, MAX_CHAP[bk])+1):
                                if c >= 1: needed.add((bk, c))
                        continue
                    m1 = re.match(r'^([\u4e00-\u9fff]{1,8})(\d+)(?:[:](?:\d+))?(?:-(\d+))?', p)
                    if m1 and m1.group(1) in ALIAS:
                        bk = ALIAS[m1.group(1)]; c1 = int(m1.group(2))
                        c2 = int(m1.group(3)) if (m1.group(3) and ':' not in p) else c1
                        last_bk = bk
                        if bk in SINGLE_CH: needed.add((bk, 1))
                        else:
                            for c in range(c1, min(c2, c1+9, MAX_CHAP[bk])+1):
                                if 1 <= c <= MAX_CHAP[bk]: needed.add((bk, c))
                        continue
                    if last_bk and ':' not in p:
                        m2 = re.match(r'^(\d+)(?:-(\d+))?$', p)
                        if m2 and last_bk not in SINGLE_CH:
                            c1 = int(m2.group(1)); c2 = int(m2.group(2)) if m2.group(2) else c1
                            for c in range(c1, min(c2, c1+9, MAX_CHAP[last_bk])+1):
                                if 1 <= c <= MAX_CHAP[last_bk]: needed.add((last_bk, c))
    missing = []
    cache = {}
    for bk in MAX_CHAP:
        jf = TFU_ROOT / "assets/data/rcuv" / f"{bk}.json"
        cache[bk] = json.loads(jf.read_text("utf-8")) if jf.exists() else {"v": {}}
    for bk, ch in sorted(needed):
        if str(ch) not in cache[bk].get("v", {}):
            missing.append((bk, ch))
    print(f"RCUV audit: {len(needed)} cited chapters total, {len(missing)} missing locally.")
    fetched = 0
    for bk, ch in missing:
        verses = None
        try:
            q = urllib.parse.urlencode({'chineses': FHL_SHORT[bk], 'chap': ch, 'version': 'rcuv', 'gb': 1})
            req = urllib.request.Request('https://bible.fhl.net/json/qb.php?' + q, headers={'User-Agent': 'Mozilla/5.0'})
            d = json.loads(urllib.request.urlopen(req, timeout=15).read())
            if d.get('status') == 'success' and d.get('record'):
                verses = {str(r['sec']): str(r['bible_text']).strip() for r in d['record'] if r.get('sec')}
        except Exception:
            verses = None
        if not verses:
            try:
                bnum = BOOK_ORDER.index(bk) + 1
                req = urllib.request.Request(f'https://bolls.life/get-chapter/CUNPS/{bnum}/{ch}/', headers={'User-Agent': 'Mozilla/5.0'})
                arr = json.loads(urllib.request.urlopen(req, timeout=15).read())
                if isinstance(arr, list) and arr:
                    verses = {str(it['verse']): re.sub(r'<[^>]+>', '', str(it['text'])).strip() for it in arr}
            except Exception:
                verses = None
        if verses:
            cache[bk].setdefault("v", {})[str(ch)] = verses
            fetched += 1
            time.sleep(0.1)
        else:
            print(f"  WARN: could not fetch {bk} {ch}")
    if fetched > 0:
        for bk in {b for b, _ in missing}:
            data_str = json.dumps(cache[bk], ensure_ascii=False, separators=(',', ':'))
            for root in roots:
                (root / "assets/data/rcuv" / f"{bk}.json").write_text(data_str, "utf-8")
        print(f"Backfilled {fetched}/{len(missing)} missing chapters into both TFU and TEC.")

def process_site(site):
    if site == "tfu":
        root = TFU_ROOT
        old_vers = ["v20261231-38", "v20261231-37", "v20261231-36"]
        new_ver = "v20261231-39"
        build_tfu_new_topic_pages()
    else:
        root = TEC_ROOT
        old_vers = ["v20261231-41", "v20261231-40", "v20261231-39"]
        new_ver = "v20261231-42"
    html_files = sorted(root.glob("*.html"))
    for hf in html_files:
        h = hf.read_text("utf-8")
        if site == "tfu":
            new_nav = build_tfu_topbar(hf.name)
            h = re.sub(r'<nav class="t128-nav"[^>]*>[\s\S]*?</nav>', lambda _: new_nav, h, count=1)
            h = update_tfu_toc(h, hf.name)
            h = update_tfu_lec_headings(hf.name, h)
        else:
            h = add_tec_sister_link(h)
        h = link_bible_in_html(h)
        h = apply_annotations(h)
        h = inject_assets_and_version(h, old_vers, new_ver)
        hf.write_text(h, "utf-8")
    print(f"[{site}] Processed {len(html_files)} HTML files -> {new_ver}")

if __name__ == "__main__":
    targets = sys.argv[1:] or ["tfu", "tec"]
    for t in targets:
        process_site(t)
    collect_and_backfill_rcuv([TFU_ROOT, TEC_ROOT])
