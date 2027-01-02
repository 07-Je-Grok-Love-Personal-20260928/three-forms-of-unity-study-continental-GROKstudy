#!/usr/bin/env python3
"""
t139.py — Fix learning path maps (guide.html), remove redundant lecture top blocks (lec-hc/lec-dort/lec-bc),
remove ALL inline body control bars (.pgtools) across all 61 HTML files, and sync stale section numbers.
"""
import glob, os, re, sys
from bs4 import BeautifulSoup, NavigableString

TFU_STEPS = [
    ("hc-txt",    "index.html",          "1.1", "1.1 海德堡要理问答",        "52 主日 · 129 问 CCI 逐字原文与注释"),
    ("bc-txt",    "bct.html",            "1.2", "1.2 比利时信条",            "37 条 CCI 逐字原文与结构纲目"),
    ("dort-txt",  "dtt.html",            "1.3", "1.3 多特信经",              "四项教义 · 63 项 CCI 逐字原文"),
    ("childq",    "childq.html",         "1.4", "1.4 儿童要理问答",          "130 问家庭与主日学要理问答"),
    ("creedsx",   "creedsx.html",        "1.5", "1.5 三大公教会信经",        "使徒、尼西亚、亚他那修信经 CCI 逐字"),
    ("bible",     "bible.html",          "2.1", "2.1–2.4 圣经与救恩史",      "四幕救恩史、三约框架、救赎历史全览"),
    ("hc",        "hc.html",             "3.1", "3.1 海德堡要理问答深读",    "背景、三部分结构、52 主日精义与应用"),
    ("bc",        "bc.html",             "3.2", "3.2 比利时信条深读",        "1561 历史脉络、37 条逐条深度解读"),
    ("dort",      "dort.html",           "3.3", "3.3 多特信经深读",          "1618–19 历史、五要点正面与驳谬精读"),
    ("sot-sola",  "sot-sola.html",       "4.1", "4.1 五大唯独",              "唯独圣经·恩典·信心·基督·神得荣耀"),
    ("covenant",  "topic-covenant.html", "4.2", "4.2 圣约神学与圣经神学",    "救赎之约、行为之约、恩典之约脉络"),
    ("sot-grace", "sot-grace.html",      "4.3", "4.3 救恩论与救赎次序",      "呼召、重生、归正、称义、成圣、得荣"),
    ("sot-tulip", "sot-tulip.html",      "4.4", "4.4 多特五要点（TULIP）深析","恩典五要点圣经根基与常见误解辨析"),
    ("sot-law",   "sot-law.html",        "4.5", "4.5 律法与律法三重功用",    "定罪、约束、感恩之用与律法福音分辨"),
    ("church",    "topic-church.html",   "4.6", "4.6 真教会三记号与圣礼",    "纯正传道、正确圣礼、忠心惩戒"),
    ("memory",    "memory.html",         "4.7", "4.7 记忆地图与综合自测",    "口诀、导图、记忆翻卡与综合自测"),
    ("compare",   "compare.html",        "5.1", "5.1 比较与签署",            "三信条对照表、交叉脉络与教会签署"),
    ("westminster","westminster.html",   "5.2", "5.2 威斯敏斯特标准对照",    "欧陆改革宗与长老会改革宗信条互证"),
    ("lec-hc",    "lec-hc.html",         "6.1", "6.1 海德堡讲座",            "53 讲系统课程：愁苦—得救—圣约—感恩"),
    ("lec-dort",  "lec-dort.html",       "6.2", "6.2 多特信经学习",          "多特大会历史与五要点逐讲精解"),
    ("lec-bc",    "lec-bc.html",         "6.3", "6.3 比利时信条释义",        "37 条系统神学释义与牧养应用"),
    ("guide",     "guide.html",          "7.1", "7.1 学习路径与进度",        "全站学习路线图与个人阅读进度追踪"),
    ("sources",   "sources.html",        "7.2", "7.2 来源与版本说明",        "CCI 原文核验说明、参考书目与版本记录"),
]

TEC_STEPS = [
    ("creeds",      "index.html",       "1.1", "1.1 三大公教会信经",      "使徒、尼西亚、亚他那修信经 CCI 逐字原文"),
    ("bible",       "bible.html",       "2.1", "2.1–2.4 圣经与救恩史",    "四幕救恩史、三约框架与三一基督论根基"),
    ("apostles",    "apostles.html",    "3.1", "3.1 使徒信经深读",        "12 条逐句解读、历史时间线与地图"),
    ("nicene",      "nicene.html",      "3.2", "3.2 尼西亚信经深读",      "325/381 会议、与父同质与圣灵论精析"),
    ("athanasian",  "athanasian.html",  "3.3", "3.3 亚他那修信经深读",    "42 点三一与神人二性正统边界"),
    ("compare",     "compare.html",     "4.1", "4.1 三大信经深度对比",    "异同对照表、三圈重叠图与交叉脉络"),
    ("westminster", "westminster.html", "4.2", "4.2 威斯敏斯特对照",      "WCF / WLC / WSC 与三大信经互证"),
    ("hc",          "hc.html",          "4.3", "4.3 海德堡要理问答",      "129 问 · 52 主日 CCI 逐字全文"),
    ("bc",          "bc.html",          "4.4", "4.4 比利时信条",          "37 条 CCI 逐字全文"),
    ("dort",        "dort.html",        "4.5", "4.5 多特信经",            "四项教义 · 63 项 CCI 逐字全文"),
    ("topics",      "topics.html",      "5.1", "5.1 三一与基督论专题",    "正统三一论、二性一格与古代异端辨析"),
    ("memory",      "memory.html",      "5.2", "5.2 记忆地图与自测",      "三经口诀、记忆导图、翻卡与自测"),
    ("guide",       "guide.html",       "6.1", "6.1 学习路径与进度",      "全站学习路线图与个人阅读进度追踪"),
    ("sources",     "sources.html",     "6.2", "6.2 来源与版本说明",      "CCI 原文核验说明、参考书目与版本记录"),
]

# Stale numbering replacements (applied ONLY to non-verbatim UI/guide/pager/prose outside verbatim CCI blocks)
STALE_MAP_TFU = [
    ("第七部分", "1.1 海德堡要理问答"),
    ("第八部分", "1.2 比利时信条"),
    ("第九部分", "1.3 多特信经"),
    ("第十三部分", "6.1 海德堡讲座"),
    ("第十四部分", "6.2 多特信经学习"),
    ("第十五部分", "6.3 比利时信条释义"),
    ("二、海德堡要理问答深读", "3.1 海德堡要理问答深读"),
    ("三、比利时信条深读", "3.2 比利时信条深读"),
    ("四、多特信经深读", "3.3 多特信经深读"),
    ("五、比较与签署", "5.1 比较与签署"),
    ("六、威斯敏斯特", "5.2 威斯敏斯特标准对照"),
    ("七、HC 原文", "1.1 海德堡要理问答"),
    ("八、BC 原文", "1.2 比利时信条"),
    ("九、Dort 原文", "1.3 多特信经"),
    ("十、三大信经", "1.5 三大公教会信经"),
    ("十一、记忆自测", "4.7 记忆地图与综合自测"),
    ("十二、来源", "7.2 来源与版本说明"),
    ("十三、HC讲座", "6.1 海德堡讲座"),
    ("十四、Dort学习", "6.2 多特信经学习"),
    ("十五、BC释义", "6.3 比利时信条释义"),
    ("十六、救恩教义", "4.1–4.6 改革宗核心专题"),
    ("十七、儿童要理", "1.4 儿童要理问答"),
    ("十二 来源", "7.2 来源与版本说明"),
    ("十三 HC讲座", "6.1 海德堡讲座"),
    ("十四 Dort学习", "6.2 多特信经学习"),
    ("十五 BC释义", "6.3 比利时信条释义"),
    ("十六 救恩教义", "4.1–4.6 改革宗核心专题"),
    ("十七 儿童要理", "1.4 儿童要理问答"),
    ("七 HC 原文", "1.1 海德堡要理问答"),
    ("八 BC 原文", "1.2 比利时信条"),
    ("九 Dort 原文", "1.3 多特信经"),
    ("十 三大信经", "1.5 三大公教会信经"),
    ("十一 记忆自测", "4.7 记忆地图与综合自测"),
    ("五 比较与签署", "5.1 比较与签署"),
    ("六 威斯敏斯特", "5.2 威斯敏斯特标准对照"),
    ("二 海德堡", "3.1 海德堡深读"),
    ("三 比利时信条", "3.2 比利时深读"),
    ("四 多特信经", "3.3 多特深读"),
]

STALE_MAP_TEC = [
    ("二 使徒信经", "3.1 使徒信经深读"),
    ("三 尼西亚信经", "3.2 尼西亚信经深读"),
    ("四 亚他那修信经", "3.3 亚他那修信经深读"),
    ("五 比较", "4.1 三大信经深度对比"),
    ("六 威斯敏斯特", "4.2 威斯敏斯特对照"),
    ("七 信经全文", "1.1 三大公教会信经"),
    ("八 比利时信条", "4.4 比利时信条"),
    ("九 海德堡", "4.3 海德堡要理问答"),
    ("十 多特信经", "4.5 多特信经"),
    ("十一 记忆自测", "5.2 记忆地图与自测"),
    ("十二 来源", "6.2 来源与版本说明"),
]

STEP_ICON = '<svg aria-hidden="true" class="ic big" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>'


def rebuild_guide_steps(soup, steps_data):
    path_sec = soup.find(id="path")
    if not path_sec:
        return 0
    steps_div = path_sec.find("div", class_="steps")
    if not steps_div:
        return 0
    steps_div.clear()
    for idx, (pg_key, href, sno, title, desc) in enumerate(steps_data):
        a = soup.new_tag("a", **{"class": "step", "data-pg": pg_key, "href": href, "style": f"--i:{idx}"})
        s_no = soup.new_tag("span", **{"class": "sno"})
        s_no.string = sno
        s_ic = BeautifulSoup(f'<span class="si">{STEP_ICON}</span>', "html.parser").span
        s_t = soup.new_tag("span", **{"class": "st"})
        s_t.string = title
        s_d = soup.new_tag("span", **{"class": "sd"})
        s_d.string = desc
        s_p = soup.new_tag("span", **{"class": "sp"})
        s_p.string = "未读"
        a.append(s_no); a.append(s_ic); a.append(s_t); a.append(s_d); a.append(s_p)
        steps_div.append(a)
    return len(steps_data)


def clean_lecture_top_block(soup, sec_id):
    sec = soup.find("section", id=sec_id)
    if not sec:
        return 0
    removed = 0
    for ch in list(sec.find_all(recursive=False)):
        cls = set(ch.get("class") or [])
        if ch.name == "p" and "lec-k" in cls:
            break  # Stop right at 本书目录!
        if ch.name == "div" and (cls & {"pgtools", "flow", "call"}):
            ch.decompose()
            removed += 1
    return removed


def sync_stale_text(soup, mapping):
    changed = 0
    # Only update inside safe non-verbatim containers: nav.pager, div.ptabrow, details.about-page, div.call, section#path
    targets = soup.select("nav.pager, div.ptabrow, details.about-page, div.call, section#path")
    for container in targets:
        for node in list(container.descendants):
            if not isinstance(node, NavigableString):
                continue
            s = str(node)
            ns = s
            for old, new in mapping:
                if old in ns:
                    ns = ns.replace(old, new)
            if ns != s:
                node.replace_with(NavigableString(ns))
                changed += 1
    return changed


def process_repo(repo_dir, version_tag, is_tfu):
    html_files = sorted(glob.glob(os.path.join(repo_dir, "*.html")))
    pgtools_removed = 0
    lec_blocks_removed = 0
    guide_cards = 0
    stale_fixed = 0

    for path in html_files:
        fname = os.path.basename(path)
        raw = open(path, encoding="utf-8").read()
        raw = re.sub(r'v20270101-(?:43|46)', version_tag, raw)

        m_main = re.search(r'(<main\b[^>]*>)(.*?)(</main>)', raw, flags=re.S)
        if not m_main:
            open(path, "w", encoding="utf-8").write(raw)
            continue

        main_open, main_inner, main_close = m_main.group(1), m_main.group(2), m_main.group(3)
        soup = BeautifulSoup(main_inner, "html.parser")

        # 1. Rebuild guide.html Learning Path Map
        if fname == "guide.html":
            guide_cards = rebuild_guide_steps(soup, TFU_STEPS if is_tfu else TEC_STEPS)

        # 2. Remove redundant top blocks on lec-hc.html, lec-dort.html, lec-bc.html
        if is_tfu and fname in ("lec-hc.html", "lec-dort.html", "lec-bc.html"):
            lec_blocks_removed += clean_lecture_top_block(soup, fname.replace(".html", ""))

        # 3. Remove ALL inline body control bars (.pgtools and stray inline [data-secall]/[data-mktog]/[data-coreonly])
        for bar in list(soup.select(".pgtools")):
            bar.decompose()
            pgtools_removed += 1
        for bt in list(soup.select("[data-secall], [data-mktog], [data-coreonly]")):
            bt.decompose()
            pgtools_removed += 1

        # 4. Sync stale old section numbers in non-verbatim navigation/callouts/about-page
        stale_fixed += sync_stale_text(soup, STALE_MAP_TFU if is_tfu else STALE_MAP_TEC)

        new_raw = raw[:m_main.start()] + main_open + str(soup) + main_close + raw[m_main.end():]
        open(path, "w", encoding="utf-8").write(new_raw)

    print(f"[{os.path.basename(repo_dir)}] {version_tag}: files={len(html_files)} | guide_cards={guide_cards} | lec_blocks_removed={lec_blocks_removed} | pgtools_removed={pgtools_removed} | stale_text_nodes_fixed={stale_fixed}")


if __name__ == "__main__":
    process_repo(sys.argv[1], sys.argv[2], sys.argv[3] == "tfu")
