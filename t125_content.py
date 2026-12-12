# -*- coding: utf-8 -*-
"""Discussion questions, tec memory plan, keyword blocks for t125."""
import html as H
import re

DISC = {
  "hc": [
    ("神在问答 1 里应许「身体和灵魂都属于基督」——这对你面对愁苦时的祷告有何改变？", "安慰不从环境来，而从「属于基督」的地位来；愁苦中仍可求恩典甘心乐意而活（HC 1）。"),
    ("「罪、救、谢」三部分如何避免变成「先自救再谢恩」？", "拯救完全在基督；律法先显罪（愁苦），福音赐信心，感恩是新生命的果子，不是赚取条件。"),
    ("为何海德堡用「主日」编排而不是按系统神学章节？", "为牧养与敬拜：一年循回教导信徒认识愁苦、投靠基督、在感恩中守十诫与祷告。"),
  ],
  "bc": [
    ("比利时信条为何以「只有一位神」开篇，而不是以教会或圣礼开篇？", "信仰告白先定神论与启示；神是万有根源，教会与圣礼都建立在真神自我启示之上（BC 1–7）。"),
    ("「真教会的标志」如何帮助你分辨聚会，而不是只看人数或气氛？", "纯正讲道、正规圣礼、施行劝惩（BC 29）；以神的话为标准，不以主观感受为标准。"),
    ("信条强调旧新约同一恩典——这如何纠正「旧约律法、新约恩典」的对立？", "同一位基督贯穿圣约历史；礼仪律预表已应验，道德律在恩典中仍指导感恩生活。"),
  ],
  "dort": [
    ("多特五条如何同时高举神的主权与人的责任？", "拣选、救赎、重生皆出乎恩典；不信的罪责在人，信心与坚忍也是神所赐，却真在人里面运行。"),
    ("为何「普世宣讲福音」与「限定的救赎」不矛盾？", "福音应无分别地宣讲；有效的代赎归于选民。应许是「凡信的人不至灭亡」，不是「基督为人人同样意图代死」。"),
    ("圣徒坚忍是「一次相信就任意犯罪」吗？", "绝非如此：坚忍伴随成圣、警醒与管教；跌倒者蒙保守归回，不是许可放纵。"),
  ],
  "bible": [
    ("圣约故事线如何帮助你读三项联合信条，而不把信条当成抽象教条？", "信条总结圣经：创造—堕落—应许—基督—教会—新天新地；每条教义都落在救赎历史上。"),
    ("「律法与福音」在整本圣经中如何同指一位基督？", "律法显罪并指向中保；福音宣告基督已成全。二者都出于同一位立约的神。"),
    ("为何欧陆改革宗同时持守三大信经与三项联合信条？", "信经守大公根基（三一与基督论）；三项联合在此根基上告白救恩、教会与生活。"),
  ],
  "apostles": [
    ("使徒信经的三一结构如何塑造你的敬拜与祷告？", "向父求、靠子名、在圣灵里；认信不是口号，而是敬拜的骨架。"),
    ("「我信圣而公之教会」是否等于「我信某间地方堂会完美无瑕」？", "不是。是信神召聚、保守的教会；地方堂会以圣道、圣礼、劝惩为标志，仍需改革归正。"),
    ("为何「身体复活」不可改成「灵魂不死就够了」？", "信经跟随圣经：救赎涵盖全人；基督复活是初熟果子，信徒盼望身体得赎。"),
    ("背诵使徒信经时，哪一句最容易变成口头禅？你如何把它具体化？", "可举「我信……赦罪」：指向基督宝血与称义，催促认罪与安息，而非自我安慰。"),
  ],
  "nicene": [
    ("尼西亚「与父一体」如何拒绝亚流「有一段时间子不存在」？", "子是永恒生出，不是被造；本体相同，故可受敬拜，救赎才真实有效。"),
    ("「从父和子出来」（和子句）在欧陆改革宗敬拜中如何理解其要点？", "要点是圣灵的神性与位格，并与父、子同质同荣；争辩细节不可淹没三一敬拜。"),
    ("信经中的「为我等得救」如何连接道成肉身与十架？", "道成肉身不是展览，乃为代替与和好；无真实人性与神性，救赎落空。"),
    ("尼西亚对今日「耶稣只是道德榜样」有何回应？", "基督是真神真人为罪人成就救恩；榜样跟随建立在代赎与联合之上。"),
  ],
  "athanasian": [
    ("亚他那修信经为何用「不是……乃是……」反复界定？", "防混淆与拆分：三一不混位格、不分本质；基督二性不混不分开。"),
    ("「非受造、无限、永恒」同归于三位，如何避免三神论？", "属性同属独一神性；位格有别、本质为一，故不是三位神。"),
    ("基督「完全的神、完全的人」对祷告与圣餐有何意义？", "唯此中保能把神带到人、把人带到神；圣礼指向这位真实的基督。"),
    ("信经警告不坚守此信仰者——如何既严肃又牧养地应用？", "真理关乎救恩对象是谁；以温柔教导、以信经守界，不把警告变成私人定罪的工具。"),
  ],
  "compare": [
    ("三份信经在「长度与用途」上如何分工？", "使徒：洗礼/周常认信；尼西亚：主日大公敬拜与三一；亚他那修：教义精准界定与教学。"),
    ("比较时为何必须先问「这句话在防什么错」？", "信经语言多在争议中定型；不知异端背景，容易把防错句读成抽象哲学。"),
    ("三项联合信条如何「站在」三大信经肩膀上？", "先接受大公三一与基督论，再展开罪、恩典、教会、圣礼与生活（罪–救赎–感恩）。"),
  ],
}


def _esc(s: str) -> str:
    return H.escape(s)


def disc_html(page: str) -> str:
    items = DISC.get(page) or []
    if not items:
        return ""
    lis = []
    for i, (q, a) in enumerate(items, 1):
        lis.append(
            f'<div class="disc-q"><p class="dq"><span class="dq-n">讨论 {i}</span>{_esc(q)}</p>'
            f'<details class="dq-ans"><summary>参考要点</summary><p>{_esc(a)}</p></details></div>'
        )
    return (
        f'<section class="l2 reveal" id="{page}-disc">'
        f'<h3><span class="n">讨论</span><span class="te" aria-hidden="true">*</span>单元讨论题</h3>'
        f'<p class="core1"><span class="mk-core">先自己答，再看参考要点；要点为本站整理，不是信条原文。</span></p>'
        + "".join(lis)
        + "</section>"
    )


TEC_PLAN = (
    '<section class="l2 reveal" id="mem-plan">'
    '<h3><span class="n">11.10</span><span class="te" aria-hidden="true">*</span>12 周信经记诵计划</h3>'
    '<p class="core1"><i class="core-n">11.10</i><span class="core-l">一句话核心</span>'
    '<span class="mk-core">十二周循环：使徒 → 尼西亚 → 亚他那修要点 → 总复习。</span></p>'
    '<p>建议节奏：周一朗读，周二对照讲解，周三背一句/一节，周四默写关键句，主日在敬拜中认信。'
    "第 1–4 周专使徒信经（三一结构与教会/赦罪/复活）；第 5–8 周尼西亚（与父一体、道成肉身、圣灵）；"
    "第 9–11 周亚他那修（三一界定与二性）；第 12 周对照三项联合信条复习。</p>"
    '<div class="tw"><table class="cmp wk"><thead><tr><th>周次</th><th>焦点</th><th>伴读</th><th>产出</th></tr></thead><tbody>'
    "<tr><td>1–2</td><td>使徒：父与创造</td><td>创 1；太 28:19</td><td>默写前三分之一</td></tr>"
    "<tr><td>3–4</td><td>使徒：子与教会盼望</td><td>林前 15；徒 2</td><td>默写全文</td></tr>"
    "<tr><td>5–6</td><td>尼西亚：与父一体</td><td>约 1:1–14；西 1:15–20</td><td>能解释「一体」</td></tr>"
    "<tr><td>7–8</td><td>尼西亚：圣灵与教会</td><td>约 14–16；弗 4</td><td>主日跟诵无书面</td></tr>"
    "<tr><td>9–10</td><td>亚他那修：三一「是/不是」</td><td>太 28:19；林后 13:14</td><td>画出信仰之盾</td></tr>"
    "<tr><td>11</td><td>亚他那修：二性</td><td>约 1:14；来 2</td><td>用两句话说明二性</td></tr>"
    "<tr><td>12</td><td>总复习 + 联合信条桥</td><td>HC 1；BC 1；Dort I</td><td>自测 15 题</td></tr>"
    "</tbody></table></div></section>"
)

TEC_QUIZ_EXTRA = """
<div class="qi" data-ans="与父一体／同质"><p class="qq">尼西亚信经用哪一关键短语拒绝亚流的「子是被造」？</p><button type="button" class="btn ghost qshow">显示要点</button><p class="qans" hidden>「与父一体」（同质）；子永恒为神，不是被造。</p></div>
<div class="qi" data-ans="不混位格、不分本质"><p class="qq">亚他那修信经保护三一的两个界线是什么？</p><button type="button" class="btn ghost qshow">显示要点</button><p class="qans" hidden>位格不混淆，本质不分割；三位一体，一位神。</p></div>
<div class="qi" data-ans="圣道、圣礼、劝惩"><p class="qq">欧陆改革宗辨认真教会的三项标志是什么？（连到比利时信条）</p><button type="button" class="btn ghost qshow">显示要点</button><p class="qans" hidden>纯正讲道、正规施行圣礼、施行劝惩。</p></div>
<div class="qi" data-ans="罪·救·谢"><p class="qq">海德堡要理问答的三大部是什么？如何对应信徒一生？</p><button type="button" class="btn ghost qshow">显示要点</button><p class="qans" hidden>愁苦（罪）、拯救、感恩；认识自己、投靠基督、在感恩中生活。</p></div>
<div class="qi" data-ans="有效恩召与坚忍皆恩典"><p class="qq">多特信经如何同时否认「人可自救」与「神强迫人作恶」？</p><button type="button" class="btn ghost qshow">显示要点</button><p class="qans" hidden>堕落使人无能向善；重生是恩典。罪责在人，救恩在神，坚忍也是神保守。</p></div>
"""

KW_TFU = """<details class="mkdefs"><summary>📘 本页关键词定义 <small>本站用语 · 与信经页一致</small></summary>
<dl class="mkdl">
<div class="mkdef d-god"><dt>三一</dt><dd>独一神本质中的三个位格：圣父、圣子、圣灵；同荣同权，不混不分。</dd></div>
<div class="mkdef d-chr"><dt>中保</dt><dd>耶稣基督以真神真人身份，在神与人之间成就和好与代求。</dd></div>
<div class="mkdef d-sal"><dt>称义</dt><dd>神因基督归算法理上宣告罪人为义；靠恩、藉信，不靠行为赚取。</dd></div>
<div class="mkdef d-cov"><dt>圣约</dt><dd>神主动与人建立的关系纽带；应许与要求同在，并在基督里成全。</dd></div>
<div class="mkdef d-ch"><dt>真教会标志</dt><dd>纯正讲道、圣礼与劝惩（见比利时信条）；不以人数或气氛取代。</dd></div>
</dl>
<p class="about-prov">更完整的词条见 <a href="apostles.html">使徒信经</a> / <a href="nicene.html">尼西亚</a> / <a href="athanasian.html">亚他那修</a> 页的「本页关键词定义」。</p>
</details>"""


def inject_before_about(h: str, block: str) -> str:
    if not block:
        return h
    # idempotent: if a distinctive slice already present
    key = block[block.find("id=") : block.find("id=") + 24] if "id=" in block else block[:40]
    if key and key in h:
        return h
    mark = 'class="about-page"'
    i = h.find(mark)
    if i >= 0:
        j = h.rfind("<details", 0, i)
        if j >= 0:
            return h[:j] + block + h[j:]
    foot = h.find('<footer class="foot">')
    if foot >= 0:
        return h[:foot] + block + h[foot:]
    if "</main>" in h:
        return h.replace("</main>", block + "</main>", 1)
    return h + block


def inject_content(h: str, page: str, site: str) -> str:
    if page in DISC and f'id="{page}-disc"' not in h:
        h = inject_before_about(h, disc_html(page))
    if site == "tec" and page == "memory":
        if 'id="mem-plan"' not in h:
            k = h.find('id="mem-quiz"')
            if k >= 0:
                end = h.find("</section>", k)
                if end > 0:
                    h = h[: end + 10] + TEC_PLAN + h[end + 10 :]
                else:
                    h = inject_before_about(h, TEC_PLAN)
            else:
                h = inject_before_about(h, TEC_PLAN)
        if "尼西亚信经用哪一关键短语" not in h:
            k = h.find('id="mem-quiz"')
            if k >= 0:
                end = h.find("</section>", k)
                if end > 0:
                    h = h[:end] + TEC_QUIZ_EXTRA + h[end:]
                    h = (
                        h.replace("自测（10题）", "自测（15题）")
                        .replace("自测（10 题）", "自测（15 题）")
                        .replace("十题自测", "十五题自测")
                    )
    if site == "tec" and page in ("hc", "bc", "dort") and "mkdefs" not in h:
        h = inject_before_about(h, KW_TFU)
    return h
