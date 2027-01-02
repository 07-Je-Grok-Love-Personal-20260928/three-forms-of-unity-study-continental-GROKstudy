#!/usr/bin/env python3
import glob, os, re
from bs4 import BeautifulSoup

TFU = "/workspace/three-forms-of-unity-study-continental-20261017"
VER_OLD = "v20270101-44"
VER_NEW = "v20270102-45"

# Inspect one .bref pattern first
sample_html = open(f"{TFU}/hc.html", encoding="utf-8").read()
m = re.search(r'<[a-z]+[^>]*class="[^"]*bref[^"]*"[^>]*>.*?</[a-z]+>', sample_html)
print("Sample bref:", m.group(0) if m else "NONE")

def bref(ref):
    return f'<button class="bref" data-ref="{ref}" type="button">{ref}</button>' if (m and m.group(0).startswith("<button")) else f'<span class="bref" data-ref="{ref}" role="button" tabindex="0">{ref}</span>'

HC_SECTION = f'''<section class="l2 reveal" id="hcd-mindmap">
<h2 class="t140-h2">🗺️ 全年思维导图与 52 主日全景图谱</h2>
<p class="t140-lead">《海德堡要理问答》并非迎合时代潮流的新奇教导，而是源于圣经「<span class="mk-key">纯正话语的规模</span>」（{bref("提后1:13")}），按一年 <span class="mk-core">52 个主日、129 问</span> 编排，使全家与全教会都能借「<span class="mk-logic">唯一安慰（主日 1）→ 罪恶与愁苦（主日 2–4）→ 我们的救赎（主日 5–31）→ 我们的感恩（主日 32–52）</span>」的圣约脉络记忆全本圣经基本要道（{bref("罗3:20")}；{bref("罗7:24-25")}；{bref("林前6:19-20")}）。下方动态图谱整合了 52 主日更新版结构大纲与逐主日「主题—要点—概况」逻辑分支，点击任意分支节点或主日卡片即可展开精要并直达 1.1 原文。</p>
<div class="t140-wrap" id="t140-hc-app"></div>
</section>'''

WSC_SECTION = f'''<section class="l2 reveal" id="wm-wsc-mindmap">
<h2 class="t140-h2">🧭 威斯敏斯特小要理问答思维导图全景（107 问）</h2>
<p class="t140-lead">《威斯敏斯特小要理问答》（1647）与《威斯敏斯特信条》神学一脉相承，全书 <span class="mk-core">107 问</span> 精炼严密，以「<span class="mk-key">荣耀神、以祂为乐直到永远</span>」（{bref("林前10:31")}）及「<span class="mk-key">新旧约圣经是唯一准则</span>」（{bref("提后3:16")}）为引言（Q1–3），展开为<span class="mk-logic">两大部分</span>：<span class="mk-core">第一部分「我们当信什么」（Q4–38）</span>阐明神的属性、三一、预旨、创造、护理、堕落与基督救赎的实施；<span class="mk-core">第二部分「神要人当尽的本分」（Q39–107）</span>精解道德律十诫、违律刑罚、信心悔改与圣道、圣礼、祷告三大蒙恩之道（{bref("弥6:8")}）。点击下方动态图谱或 31 个专题单元，可逐组展开逻辑分支并与《海德堡要理问答》双向对照。</p>
<div class="t140-wrap" id="t140-wsc-app"></div>
</section>'''

MEM_LAUNCH = '''<div class="t140-launch-grid" id="t140-mem-launch">
<a class="t140-launch-card" href="hc.html#hcd-mindmap">
  <span class="t140-launch-k">🗺️ 3.1 海德堡深读 · 动态交互图谱</span>
  <span class="t140-launch-t">海德堡要理问答 · 52 主日全景思维导图</span>
  <span class="t140-launch-d">4 大分支视图切换、动态流光连线、52 主日「主题—要点—概况」点击展开，一键直达 1.1 原文主日。</span>
</a>
<a class="t140-launch-card" href="westminster.html#wm-wsc-mindmap">
  <span class="t140-launch-k">🧭 5.2 威斯敏斯特对照 · 动态交互图谱</span>
  <span class="t140-launch-t">威斯敏斯特小要理问答 · 107 问全景思维导图</span>
  <span class="t140-launch-d">引言、信仰篇（Q4–38）与责任篇（Q39–107）共 31 组专题逻辑树，并与海德堡要理问答逐组对照。</span>
</a>
</div>'''

html_files = sorted(glob.glob(f"{TFU}/*.html"))
stats = {"files": 0, "toc_hc": 0, "toc_wm": 0}

for fp in html_files:
    bn = os.path.basename(fp)
    raw = open(fp, encoding="utf-8").read()
    s = BeautifulSoup(raw, "html.parser")

    # 1. Inject t140 CSS/JS on hc.html, westminster.html, memory.html
    if bn in ("hc.html", "westminster.html", "memory.html"):
        head = s.find("head")
        if head and not head.find("link", href=re.compile(r"t140-maps\.css")):
            lk = s.new_tag("link", rel="stylesheet", href=f"assets/t140-maps.css?v={VER_NEW}")
            head.append(lk)
        if bn in ("hc.html", "westminster.html"):
            body = s.find("body")
            if body and not body.find("script", src=re.compile(r"t140-maps\.js")):
                sc = s.new_tag("script", src=f"assets/t140-maps.js?v={VER_NEW}")
                sc["defer"] = ""
                body.append(sc)

    # 2. Insert HC mind map section into hc.html right after #hcd-struct
    if bn == "hc.html" and not s.find(id="hcd-mindmap"):
        anchor = s.find("section", id="hcd-struct")
        if anchor:
            frag = BeautifulSoup(HC_SECTION, "html.parser")
            anchor.insert_after(frag)

    # 3. Insert WSC mind map section into westminster.html right after #wm-table
    if bn == "westminster.html" and not s.find(id="wm-wsc-mindmap"):
        anchor = s.find("section", id="wm-table")
        if anchor:
            frag = BeautifulSoup(WSC_SECTION, "html.parser")
            anchor.insert_after(frag)

    # 4. Insert launch cards into memory.html inside #mem-mind right after its h3
    if bn == "memory.html" and not s.find(id="t140-mem-launch"):
        mm = s.find("section", id="mem-mind")
        if mm:
            h3 = mm.find("h3")
            if h3:
                frag = BeautifulSoup(MEM_LAUNCH, "html.parser")
                h3.insert_after(frag)

    # 5. Sync #toc entries across all pages
    toc = s.find(id="toc")
    if toc:
        if not toc.find("a", href="hc.html#hcd-mindmap"):
            ref_a = toc.find("a", href="hc.html#hcd-struct")
            if ref_a and ref_a.parent:
                li = s.new_tag("li", **{"class": "t2"})
                a = s.new_tag("a", href="hc.html#hcd-mindmap")
                a.string = "全年思维导图与 52 主日全景图谱"
                li.append(a)
                ref_a.parent.insert_after(li)
                stats["toc_hc"] += 1
        if not toc.find("a", href="westminster.html#wm-wsc-mindmap"):
            ref_a = toc.find("a", href="westminster.html#wm-table")
            if ref_a and ref_a.parent:
                li = s.new_tag("li", **{"class": "t2"})
                a = s.new_tag("a", href="westminster.html#wm-wsc-mindmap")
                a.string = "威斯敏斯特小要理问答思维导图全景（107 问）"
                li.append(a)
                ref_a.parent.insert_after(li)
                stats["toc_wm"] += 1

    # 6. Bump version string v20270101-44 -> v20270102-45
    out = str(s).replace(VER_OLD, VER_NEW)
    open(fp, "w", encoding="utf-8").write(out)
    stats["files"] += 1

print("t140.py DONE:", stats)
