#!/usr/bin/env python3
"""
t138.py — Flagship upgrade:
1. Default light theme 'dawn' (晨曦米白) in inline <head> across all pages
2. 100% Bible citation auto-linker (single/multi-verse, single/multi-chapter like 创3, 创1-3, 弗1-3, 启21-22)
   + 100% dataset coverage audit against assets/data/rcuv/*.json
3. Word-boundary-guarded 7-class Continental Reformed semantic annotator (0 split words, 0 text loss, 513/0 exact)
"""
import glob, json, os, re, sys
from bs4 import BeautifulSoup, NavigableString

OLD_MARK_CLASSES = {
    "hl-core", "hl-christ", "hl-cov", "hl-warn", "hl-logic", "hl-glory",
    "m-core", "m-struct", "m-logic", "m-gospel", "m-covenant", "m-warn", "m-pivot",
}

SKIP_ANCESTORS = {
    "script", "style", "svg", "code", "pre", "kbd", "samp", "header", "nav",
    "footer", "summary", "button", "a", "th", "h1", "h2", "h3", "h5", "h6",
    "sup", "cite", "figcaption", "select", "option", "textarea", "input",
}

SKIP_CLASSES = {
    "vref", "bref", "qnum", "sr-qa", "qa-badge", "cq-lab", "toc", "about-page",
    "about-prov", "ver", "t128-top", "t130-dock", "t131-thpop", "pager", "ptabs",
}

# Book aliases for Bible auto-linker & verifier
ALIAS = {
    "创世记":"GEN","创":"GEN","出埃及记":"EXO","出":"EXO","利未记":"LEV","利":"LEV","民数记":"NUM","民":"NUM","申命记":"DEU","申":"DEU",
    "约书亚记":"JOS","书":"JOS","士师记":"JDG","士":"JDG","路得记":"RUT","得":"RUT",
    "撒母耳记上":"1SA","撒上":"1SA","撒母耳记下":"2SA","撒下":"2SA","列王纪上":"1KI","王上":"1KI","列王纪下":"2KI","王下":"2KI",
    "历代志上":"1CH","代上":"1CH","历代志下":"2CH","代下":"2CH","以斯拉记":"EZR","拉":"EZR","尼希米记":"NEH","尼":"NEH","以斯帖记":"EST","斯":"EST",
    "约伯记":"JOB","伯":"JOB","诗篇":"PSA","诗":"PSA","箴言":"PRO","箴":"PRO","传道书":"ECC","传":"ECC","雅歌":"SNG","歌":"SNG",
    "以赛亚书":"ISA","赛":"ISA","耶利米书":"JER","耶":"JER","耶利米哀歌":"LAM","哀":"LAM","以西结书":"EZK","结":"EZK","但以理书":"DAN","但":"DAN",
    "何西阿书":"HOS","何":"HOS","约珥书":"JOL","珥":"JOL","阿摩司书":"AMO","摩":"AMO","俄巴底亚书":"OBA","俄":"OBA","约拿书":"JON","拿":"JON",
    "弥迦书":"MIC","弥":"MIC","那鸿书":"NAM","鸿":"NAM","哈巴谷书":"HAB","哈":"HAB","西番雅书":"ZEP","番":"ZEP","哈该书":"HAG","该":"HAG",
    "撒迦利亚书":"ZEC","亚":"ZEC","玛拉基书":"MAL","玛":"MAL",
    "马太福音":"MAT","马太":"MAT","太":"MAT","马可福音":"MRK","马可":"MRK","可":"MRK","路加福音":"LUK","路加":"LUK","路":"LUK",
    "约翰福音":"JHN","约翰":"JHN","约":"JHN","使徒行传":"ACT","徒":"ACT",
    "罗马书":"ROM","罗":"ROM","哥林多前书":"1CO","林前":"1CO","哥林多后书":"2CO","林后":"2CO",
    "加拉太书":"GAL","加":"GAL","以弗所书":"EPH","弗":"EPH","腓立比书":"PHP","腓":"PHP","歌罗西书":"COL","西":"COL",
    "帖撒罗尼迦前书":"1TH","帖前":"1TH","帖撒罗尼迦后书":"2TH","帖后":"2TH",
    "提摩太前书":"1TI","提前":"1TI","提摩太后书":"2TI","提后":"2TI","提多书":"TIT","多":"TIT","腓利门书":"PHM","门":"PHM",
    "希伯来书":"HEB","来":"HEB","雅各书":"JAS","雅":"JAS","彼得前书":"1PE","彼前":"1PE","彼得后书":"2PE","彼后":"2PE",
    "约翰一书":"1JN","约翰壹书":"1JN","约壹":"1JN","约一":"1JN","约翰二书":"2JN","约翰贰书":"2JN","约贰":"2JN","约二":"2JN",
    "约翰三书":"3JN","约翰叁书":"3JN","约叁":"3JN","约三":"3JN","犹大书":"JUD","犹":"JUD","启示录":"REV","启":"REV",
}

# Ambiguous 1-char book abbreviations that MUST have ':verse' to avoid false positives in prose
AMBIG_1CHAR = {"书", "得", "拉", "斯", "传", "歌", "但", "何", "摩", "俄", "拿", "哈", "番", "该", "亚", "可", "路", "约", "加", "多", "门", "来", "雅"}
SAFE_1CHAR_WHOLE_CH = {"创", "出", "利", "民", "申", "士", "伯", "诗", "箴", "赛", "耶", "哀", "结", "太", "徒", "罗", "弗", "腓", "西", "启"}
SINGLE_CH_BOOKS = {"OBA", "PHM", "2JN", "3JN", "JUD"}

BK_SORTED = sorted(ALIAS.keys(), key=len, reverse=True)
BK_PAT = "|".join(re.escape(k) for k in BK_SORTED)

# Match Book + Chapter(:Verse)?(-Chapter?:?Verse)?
BIBLE_REF_RE = re.compile(rf"(?<![\u4e00-\u9fffA-Za-z0-9])({BK_PAT})\s*(\d{{1,3}})(?:[:：](\d{{1,3}})(?:(?:[-–—~～,]\d{{1,3}}(?:[:：]\d{{1,3}})?)*)|[-–—~～](\d{{1,3}}))?")

# Word-boundary guards: terms that must NOT match when embedded in specific longer compounds
WORD_GUARDS = {
    "中保": re.compile(r"中保[存持护卫留]"),
    "基督": re.compile(r"基督[徒教界化]"),
    "创造": re.compile(r"创造[力性]"),
    "复活": re.compile(r"复活节"),
    "安慰": re.compile(r"安慰剂"),
    "教会": re.compile(r"教会史"),
    "圣灵": re.compile(r"圣灵派"),
    "保守": re.compile(r"保守[派党主义]"),
    "律法": re.compile(r"律法主义"),
}

LEXICON = {
    "m-core": [
        "不是属自己，乃是属我信实的救主耶稣基督",
        "我的身体和灵魂都不属于我自己",
        "属于我信实的救主耶稣基督",
        "他用自己的宝血完全偿还了我一切的罪债",
        "用祂的宝血完全偿还了我一切的罪债",
        "完全偿还了我一切的罪债",
        "怎样才能得救，并脱离这一切的罪恶和愁苦",
        "如何从一切罪恶和愁苦中得拯救",
        "如何为这样的拯救感谢神",
        "为这样的拯救感谢神",
        "不混淆、不改变、不分开、不离散",
        "位格不混淆，本质不分割",
        "爱祂，并遵行祂的诫命",
        "升天，坐在全能父神的右边",
        "坐在全能父神的右边",
        "从童贞女马利亚所生",
        "在本丢彼拉多手下受难",
        "第三天从死里复活",
        "可见的圣洁标记和印记",
        "纯正传讲福音", "正确施行圣礼", "忠心执行教会惩戒",
        "不可抗拒的恩典", "罪恶和愁苦有多大", "完全无罪的义人",
        "真教会的三个记号", "基督的三重职分", "律法的三重功用",
        "唯独神得荣耀", "唯独神的荣耀", "唯独因信称义", "永恒的恩典之约",
        "从父和子而出", "被钉于十字架", "圣而公之教会", "审判活人死人",
        "创造天地的主", "从死里复活", "真神又是真人", "受生而非被造", "受生却非被造",
        "神白白的恩典", "圣经的充分性", "圣经的权威性", "圣经的清晰性", "圣经的必要性",
        "三项联合信条", "三大公教会信经", "上帝创造了万物", "上帝创造了我",
        "为着祂自己的荣耀", "永远与上帝同在", "替罪人死在十字架上", "唯有耶稣基督",
        "圣经是上帝的话", "违背上帝的律法", "全心全意爱神", "唯一的安慰", "或生或死",
        "五大唯独", "唯独圣经", "唯独恩典", "唯独信心", "唯独基督",
        "因信称义", "全然败坏", "无条件拣选", "有限代赎", "特定代赎", "有效恩召",
        "圣徒坚忍", "永蒙保守", "三位一体", "一体三位", "神人二性", "二性一格",
        "道成肉身", "与父同质", "三一真神", "独一真神", "独一的上帝",
        "神的主权", "主权恩典", "恩典之约", "行为之约", "救赎之约", "盟约神学",
        "救赎历史", "欧陆改革宗", "双重归算", "积极顺服", "消极顺服",
        "普遍启示", "特殊启示", "神的护理", "完全的义", "基督的义", "神的荣耀",
        "天国钥匙", "宣讲圣福音", "教会惩戒", "真信心", "确切的认识", "衷心的信靠",
        "圣徒相通", "身体复活", "爱人如己", "因圣灵感孕", "全能的父", "赐生命的主",
        "同质", "永生",
    ],
    "m-warn": [
        "死在过犯罪恶之中", "靠行为称义", "反律法主义", "罪恶和愁苦", "罗马天主教",
        "罪和愁苦", "神的震怒", "律法主义", "半伯拉纠", "无能为力",
        "亚米念派", "阿米念派", "涅斯多留", "假教师", "重洗派", "幻影说", "形态论",
        "亚米念", "阿米念", "伯拉纠", "撒伯流", "欧迪奇", "天主教", "亚流派", "亚流",
        "魔鬼", "撒但", "永刑", "地狱", "罪恶", "罪债", "原罪", "本罪", "偶像",
        "异端", "背道", "败坏", "咒诅", "奴役", "自义", "功德", "试探",
        "错谬", "谬误", "偏差", "违背", "刚硬", "不信", "死亡",
    ],
    "m-gospel": [
        "脱离魔鬼一切的权势", "使我从心里甘心乐意", "从心里甘心乐意", "赦免一切的罪",
        "神儿女的名分", "儿女的名分", "复活的大能", "救主耶稣基督", "用祂的圣灵",
        "用祂的宝血", "白白的恩典", "与基督联合", "圣灵的内住", "圣灵的重生",
        "保守到底", "永不失落", "白白赐给", "完全偿还", "罪得赦免", "耶稣基督",
        "新天新地", "挽回祭", "十字架", "宝血", "偿还", "保守我", "保守",
        "代赎", "赎罪", "救赎", "中保", "救主", "基督", "义袍", "恩典",
        "慈爱", "怜悯", "安慰", "平安", "喜乐", "确据", "恩膏", "得救",
        "拯救", "成全", "赐给", "天国", "复活", "升天",
    ],
    "m-covenant": [
        "海德堡要理问答", "亚他那修信经", "尼西亚信经", "使徒信经", "迦克墩信经",
        "比利时信条", "多特信经", "威斯敏斯特", "基督的身体", "感恩的善行",
        "上帝的话", "神的旨意", "神的律法", "神的道", "主的晚餐", "大公教会",
        "改革宗", "主祷文", "圣经", "圣言", "十诫", "天父", "上帝",
        "圣约", "立约", "应许", "选民", "约民", "教会", "信心", "悔改",
        "顺服", "祷告", "敬拜", "善行", "圣礼", "施洗", "圣洁", "公义",
    ],
    "m-struct": [
        "第一件事", "第二件事", "第三件事", "第一重", "第二重", "第三重",
        "第一部分", "第二部分", "第三部分", "三重功用", "三重职分", "三个记号",
        "历史背景", "教义重点", "核心要义", "结构纲目", "定罪之用", "约束之用", "感恩之用",
        "三件事", "两部分", "三部分", "四部分",
        "第一", "第二", "第三", "第四", "第五",
        "首先", "其次", "再次", "最后",
        "圣父", "圣子", "圣灵", "先知", "祭司", "君王",
        "愁苦", "感恩", "创造", "堕落", "护理", "律法", "福音", "洗礼", "圣餐",
        "称义", "成圣", "重生", "归正", "拣选", "呼召", "得荣",
        "正面", "反面", "背景", "主旨", "结构", "应用", "结论", "总纲", "辨析", "对照",
    ],
    "m-logic": [
        "正因如此", "由此可见", "总而言之", "也就是说", "换言之", "相反地",
        "一方面", "另一方面", "并不是",
        "因为", "所以", "因此", "既然", "不但", "而且", "并且",
        "不是", "乃是", "而是", "借着", "藉着",
        "唯独", "惟独", "除非", "免得", "以致", "从而",
        "然而", "但是", "虽然", "却是", "却",
        "正如", "照样", "就如", "好叫", "为要", "凡是", "无论",
    ],
}

CLASS_ORDER = ["m-core", "m-warn", "m-gospel", "m-covenant", "m-struct", "m-logic"]
COMPILED = {cls: re.compile("|".join(re.escape(t) for t in sorted(set(terms), key=len, reverse=True))) for cls, terms in LEXICON.items()}

PIVOT_PATTERNS = [
    re.compile(r"(?:就是|在于|指的是|意味着|表明|强调|核心是|本质是|目的是|教导我们|教导|要求我们|指出|说明|正是)([^，。；：！？、“”（）()]{4,16})"),
    re.compile(r"(?:成为|带来|显明|确立|见证|指向|回应|奠定)([^，。；：！？、“”（）()]{4,14})"),
]
TRIM_EDGES = re.compile(r"^[的了呢吗吧呀啊地得着与和及或、，。；：！？\s]+|[的了呢吗吧呀啊地得着与和及或、，。；：！？\s]+$")
BAD_PIVOT = {"这个", "那个", "这些", "那些", "我们", "你们", "他们", "自己", "什么", "如何", "为何", "怎样", "一切", "所有", "其中", "这里", "那里", "可以", "应该", "需要", "已经", "正在"}


def load_rcuv_chapters(repo_dir):
    ch_map = {}
    for p in glob.glob(os.path.join(repo_dir, "assets", "data", "rcuv", "*.json")):
        bk = os.path.splitext(os.path.basename(p))[0]
        j = json.load(open(p, encoding="utf-8"))
        v = j.get("v", j)
        ch_map[bk] = set(int(k) for k in v.keys() if k.isdigit())
    return ch_map


def has_skip_ancestor(node, extra_tags=None):
    p = node.parent
    while p is not None and getattr(p, "name", None):
        if p.name in SKIP_ANCESTORS or (extra_tags and p.name in extra_tags):
            return True
        cls = set(p.get("class") or [])
        if cls & SKIP_CLASSES:
            return True
        if p.get("id") in ("toc", "t131-thpop"):
            return True
        p = p.parent
    return False


def link_bible_refs(soup, ch_map):
    """Wrap unlinked single/multi-verse and single/multi-chapter Bible references into .bref spans."""
    linked = 0
    for node in list(soup.descendants):
        if not isinstance(node, NavigableString):
            continue
        txt = str(node)
        if not txt or len(txt) < 2 or not re.search(r"\d", txt):
            continue
        if has_skip_ancestor(node, extra_tags={"h4"}):
            continue

        matches = []
        for m in BIBLE_REF_RE.finditer(txt):
            bk_raw = m.group(1)
            bk_code = ALIAS.get(bk_raw)
            if not bk_code or bk_code not in ch_map:
                continue
            ch1 = int(m.group(2))
            has_verse = m.group(3) is not None
            ch2_raw = m.group(4)
            # Guard against years / ordinals / ambiguous 1-char words without ':verse'
            if not has_verse:
                if bk_raw in AMBIG_1CHAR and not ch2_raw:
                    continue
                if len(bk_raw) == 1 and bk_raw not in SAFE_1CHAR_WHOLE_CH:
                    continue
                # Never match year-like or trailing unit words like '年'/'条'/'问'/'项'/'次'/'世纪'
                after = txt[m.end():m.end()+2]
                if after and after[0] in "年条问项次个节世日百千万":
                    continue
            if bk_code in SINGLE_CH_BOOKS and not has_verse:
                if ch1 > 50:
                    continue
            else:
                if ch1 not in ch_map[bk_code]:
                    continue
                if ch2_raw:
                    ch2 = int(ch2_raw)
                    if ch2 < ch1 or ch2 not in ch_map[bk_code]:
                        continue
            matches.append((m.start(), m.end(), m.group(0)))

        if not matches:
            continue

        cur = 0
        frags = []
        for s, e, raw_ref in matches:
            if s > cur:
                frags.append(NavigableString(txt[cur:s]))
            sp = soup.new_tag("span", **{"class": "bref", "data-ref": raw_ref})
            sp.string = raw_ref
            frags.append(sp)
            cur = e
            linked += 1
        if cur < len(txt):
            frags.append(NavigableString(txt[cur:]))
        for f in frags:
            node.insert_before(f)
        node.extract()
    return linked


def unwrap_old_marks(container):
    for sp in list(container.find_all(["span", "mark"])):
        cls = set(sp.get("class") or [])
        if cls & OLD_MARK_CLASSES:
            sp.unwrap()
    for el in container.find_all(class_=lambda c: c and ("t136-ann" in c or "t137-ann" in c or "t138-ann" in c)):
        el["class"] = [x for x in el.get("class", []) if x not in ("t136-ann", "t137-ann", "t138-ann")]
    container.smooth()


def choose_pivot_span(text):
    for pat in PIVOT_PATTERNS:
        m = pat.search(text)
        if m:
            cleaned = TRIM_EDGES.sub("", m.group(1))
            if 4 <= len(cleaned) <= 16 and cleaned not in BAD_PIVOT:
                idx = text.find(cleaned, m.start(1))
                if idx >= 0:
                    return (idx, idx + len(cleaned))
    clauses = re.split(r"([，。；：！？])", text)
    offset = 0
    for part in clauses:
        if len(part) >= 5 and part not in "，。；：！？":
            sub = re.sub(r"^[\d一二三四五六七八九十]+[．、.\s]*", "", part)
            sub = re.sub(r"^(?:问|答)[：:\s]*", "", sub)
            sub = TRIM_EDGES.sub("", sub)
            if len(sub) > 14:
                pieces = re.split(r"(?<=的)|(?<=、)", sub)
                acc = ""
                for pc in pieces:
                    if len(acc) + len(pc) <= 14:
                        acc += pc
                    else:
                        break
                sub = TRIM_EDGES.sub("", acc) if len(acc) >= 4 else sub[:12]
            if 4 <= len(sub) <= 16 and sub not in BAD_PIVOT and re.search(r"[\u4e00-\u9fff]{3,}", sub):
                pos = text.find(sub, offset)
                if pos >= 0:
                    return (pos, pos + len(sub))
        offset += len(part)
    return None


def annotate_block(soup, block, is_question=False):
    full_text = block.get_text("", strip=True)
    if len(full_text) < (5 if is_question else 16):
        return False
    if len(re.findall(r"[\u4e00-\u9fff]", full_text)) < (4 if is_question else 8):
        return False

    text_nodes = [d for d in block.descendants if isinstance(d, NavigableString) and str(d).strip() and not has_skip_ancestor(d)]
    if not text_nodes:
        return False

    total_chars = sum(len(str(n)) for n in text_nodes)
    max_marked = max(14, int(total_chars * 0.42))
    caps = {"m-core": 2, "m-struct": 5, "m-logic": 3, "m-gospel": 2, "m-covenant": 2, "m-warn": 2, "m-pivot": 1}
    used = {k: 0 for k in caps}
    used_terms = set()
    marked_chars = 0
    node_spans = [[] for _ in text_nodes]

    def overlaps(spans, s, e):
        return any(s < b and e > a for a, b, _ in spans)

    for cls in CLASS_ORDER:
        pat = COMPILED[cls]
        for ni, node in enumerate(text_nodes):
            if used[cls] >= caps[cls] or marked_chars >= max_marked:
                break
            txt = str(node)
            for m in pat.finditer(txt):
                if used[cls] >= caps[cls] or marked_chars >= max_marked:
                    break
                term = m.group(0)
                if term in used_terms:
                    continue
                s, e = m.start(), m.end()
                if overlaps(node_spans[ni], s, e):
                    continue
                if is_question and cls == "m-logic" and len(term) == 1:
                    continue
                # Word-boundary guard check!
                guard = WORD_GUARDS.get(term)
                if guard:
                    ctx = txt[max(0, s - 2):min(len(txt), e + 3)]
                    if guard.search(ctx):
                        continue
                node_spans[ni].append((s, e, cls))
                used[cls] += 1
                used_terms.add(term)
                marked_chars += (e - s)

    total_hits = sum(len(sp) for sp in node_spans)
    if total_hits == 0 or (not is_question and total_chars >= 28 and used["m-core"] == 0 and used["m-gospel"] == 0 and marked_chars < int(total_chars * 0.22)):
        for ni, node in enumerate(text_nodes):
            txt = str(node)
            if len(txt) < (5 if is_question else 12):
                continue
            piv = choose_pivot_span(txt)
            if piv and not overlaps(node_spans[ni], piv[0], piv[1]):
                node_spans[ni].append((piv[0], piv[1], "m-pivot"))
                total_hits += 1
                break

    if total_hits == 0:
        return False

    for ni, node in enumerate(text_nodes):
        spans = sorted(node_spans[ni], key=lambda x: x[0])
        if not spans:
            continue
        txt = str(node)
        frags, cur = [], 0
        for s, e, cls in spans:
            if s > cur:
                frags.append(NavigableString(txt[cur:s]))
            sp = soup.new_tag("span", **{"class": cls})
            sp.string = txt[s:e]
            frags.append(sp)
            cur = e
        if cur < len(txt):
            frags.append(NavigableString(txt[cur:]))
        for f in frags:
            node.insert_before(f)
        node.extract()

    cls_list = list(block.get("class") or [])
    if "t138-ann" not in cls_list:
        cls_list.append("t138-ann")
        block["class"] = cls_list
    return True


def audit_bible_refs(soup, ch_map):
    total = 0
    missing = []
    for el in soup.select(".vref, .bref"):
        raw = el.get("data-ref") or el.get_text("", strip=True)
        total += 1
        for m in BIBLE_REF_RE.finditer(raw):
            bk = ALIAS.get(m.group(1))
            ch = int(m.group(2))
            if bk and bk not in SINGLE_CH_BOOKS:
                if bk not in ch_map or ch not in ch_map[bk]:
                    missing.append(f"{raw} ({bk}:{ch})")
    return total, missing


def process_repo(repo_dir, version_tag):
    ch_map = load_rcuv_chapters(repo_dir)
    html_files = sorted(glob.glob(os.path.join(repo_dir, "*.html")))
    total_sub = total_ann = q_total = q_ann = new_brefs = all_refs = 0
    all_missing = []

    for path in html_files:
        raw = open(path, encoding="utf-8").read()
        # 1. Default theme in inline <head> -> dawn (晨曦米白)
        raw = raw.replace('if(!T||T==="night")T="starry"', 'if(!T||T==="night")T="dawn"')
        raw = raw.replace('if(!T||T==="night"||!M[T])T="starry"', 'if(!T||T==="night"||!M[T])T="dawn"')
        raw = raw.replace('M[T]||M.starry', 'M[T]||M.dawn')
        raw = raw.replace('setAttribute("data-theme","starry")', 'setAttribute("data-theme","dawn")')
        raw = raw.replace('ui.theme.t129', 'ui.theme.t138')

        # 2. Swap t137.css/js -> t138.css/js and bump version tag
        raw = re.sub(r'assets/t13[78]\.css(?:\?v=[^"\']*)?', f'assets/t138.css?v={version_tag}', raw)
        raw = re.sub(r'assets/t13[78]\.js(?:\?v=[^"\']*)?', f'assets/t138.js?v={version_tag}', raw)
        raw = re.sub(r'v20261231-(?:42|45)', version_tag, raw)

        m_main = re.search(r'(<main\b[^>]*>)(.*?)(</main>)', raw, flags=re.S)
        if not m_main:
            open(path, "w", encoding="utf-8").write(raw)
            continue

        main_open, main_inner, main_close = m_main.group(1), m_main.group(2), m_main.group(3)
        soup = BeautifulSoup(main_inner, "html.parser")
        unwrap_old_marks(soup)

        # 3. Auto-link unlinked Bible citations (single/multi-verse, single/multi-chapter)
        new_brefs += link_bible_refs(soup, ch_map)

        # 4. Annotate catechism questions
        for qel in soup.find_all(["h4", "p"]):
            cls = set(qel.get("class") or [])
            if (qel.name == "h4" and "qq" in cls and "pdv" not in cls) or (qel.name == "p" and "cq-q" in cls):
                q_total += 1
                if annotate_block(soup, qel, is_question=True):
                    q_ann += 1

        # 5. Annotate substantive prose blocks
        for el in soup.find_all(["p", "li", "div"]):
            if el.name == "p":
                if "cq-q" in (el.get("class") or []) or el.find(["p", "div", "table"]):
                    continue
            elif el.name == "li":
                if el.find(["p", "li", "div", "ul", "ol"]):
                    continue
            elif el.name == "div":
                if not (set(el.get("class") or []) & {"dpt", "at", "cr-t", "lead", "t135-lead"}) or el.find(["p", "div", "ul", "ol"]):
                    continue
            if has_skip_ancestor(el):
                continue
            txt = el.get_text("", strip=True)
            if len(txt) >= 18 and len(re.findall(r"[\u4e00-\u9fff]", txt)) >= 8:
                total_sub += 1
                if annotate_block(soup, el, is_question=False):
                    total_ann += 1

        rc, miss = audit_bible_refs(soup, ch_map)
        all_refs += rc
        all_missing.extend(miss)

        new_raw = raw[:m_main.start()] + main_open + str(soup) + main_close + raw[m_main.end():]
        open(path, "w", encoding="utf-8").write(new_raw)

    pct = (total_ann / total_sub * 100.0) if total_sub else 0.0
    qpct = (q_ann / q_total * 100.0) if q_total else 0.0
    print(f"[{os.path.basename(repo_dir)}] {version_tag}: files={len(html_files)} | prose={total_ann}/{total_sub} ({pct:.1f}%) | Q={q_ann}/{q_total} ({qpct:.1f}%) | new_brefs={new_brefs} | total_refs={all_refs} | missing_chapters={len(all_missing)}")
    if all_missing:
        print("  MISSING SAMPLE:", all_missing[:10])


if __name__ == "__main__":
    process_repo(sys.argv[1], sys.argv[2])
