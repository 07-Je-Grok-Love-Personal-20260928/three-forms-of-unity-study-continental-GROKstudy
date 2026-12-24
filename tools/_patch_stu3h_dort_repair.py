#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dort lecture extraction repair stu3h — remaining confirmed damage.
Does NOT commit/tag/deploy. Does not touch /workspace/pdfin.
"""
from pathlib import Path
import json, shutil, time, re, copy

site = Path("/workspace/three-forms-of-unity-study-continental-20261017")
lec = Path("/workspace/lec103")
vdir = site / "data/lec-verbatim"
# Backup already made by agent; keep editing current dort.json

dort_src = (lec / "dort-12-full.txt").read_text(encoding="utf-8").split("\n")
assert len(dort_src) > 11000, len(dort_src)

dort = json.loads((vdir / "dort.json").read_text(encoding="utf-8"))
fixes = []
changes = []  # (cid, idx_or_desc, before, after)

def ch_by_id(cid):
    for ch in dort["chapters"]:
        if ch["id"] == cid:
            return ch
    raise KeyError(cid)

def note(text):
    t = text.strip()
    if not t.startswith("📝"):
        t = "📝 " + t
    return {"type": "p", "text": t}

def li_fn(n, text):
    t = text.strip()
    if not t.startswith(f"{n}."):
        t = f"{n}. {t}"
    return {"type": "li", "text": t}

def rec(cid, desc, before, after):
    changes.append({"id": cid, "desc": desc, "before": before, "after": after})
    fixes.append(f"{cid}: {desc}")

def set_text(ch, i, new_text, desc):
    b = ch["blocks"][i]
    before = b.get("text") or ""
    if before == new_text:
        return False
    b["text"] = new_text
    rec(ch["id"], f"[{i}] {desc}", before, new_text)
    return True

def ensure_note_near(ch, i_after, sidebar, desc):
    """Insert sidebar note after i_after if not already present nearby."""
    sb = sidebar.strip()
    for j in range(max(0, i_after - 2), min(len(ch["blocks"]), i_after + 5)):
        t = (ch["blocks"][j].get("text") or "")
        if sb in t or t.replace("📝 ", "").strip() == sb:
            return j
    ch["blocks"].insert(i_after + 1, note(sb))
    rec(ch["id"], f"insert note after [{i_after}] {desc}", "(missing)", "📝 " + sb)
    return i_after + 1

def ensure_li_near(ch, i_after, n, text, desc):
    needle = text.strip()[:40]
    for j, b in enumerate(ch["blocks"]):
        t = b.get("text") or ""
        if b.get("type") == "li" and (t.startswith(f"{n}.") or needle in t):
            return j
    ch["blocks"].insert(i_after + 1, li_fn(n, text))
    rec(ch["id"], f"insert fn {n} after [{i_after}] {desc}", "(missing)", f"{n}. {text}")
    return i_after + 1

def update_or_insert_fn_after(ch, i_confession, refs, desc):
    """Ensure a type=fn scripture block right after confession with given refs."""
    refs = refs.strip()
    # If next is already fn with scriptures (has digit/colon), replace/merge
    if i_confession + 1 < len(ch["blocks"]):
        nxt = ch["blocks"][i_confession + 1]
        if nxt.get("type") == "fn":
            old = nxt.get("text") or ""
            # Keep if already contains key parts; else set to full list
            if old.strip() == refs:
                return i_confession + 1
            # If it's a sidebar note (no verse pattern), insert before it
            if not re.search(r"\d:\d", old):
                ch["blocks"].insert(i_confession + 1, {"type": "fn", "text": refs})
                rec(ch["id"], f"insert fn refs after [{i_confession}] {desc}", "(missing)", refs)
                return i_confession + 1
            before = old
            nxt["text"] = refs
            rec(ch["id"], f"update fn after [{i_confession}] {desc}", before, refs)
            return i_confession + 1
    ch["blocks"].insert(i_confession + 1, {"type": "fn", "text": refs})
    rec(ch["id"], f"insert fn refs after [{i_confession}] {desc}", "(missing)", refs)
    return i_confession + 1

# ========== 1 p135[10] ==========
ch = ch_by_id("p135")
i = 10
b = ch["blocks"][i]
assert "若不是差我来的父吸引" in (b.get("text") or "")
body = (
    "若没有圣灵使人重生的恩典，我们既没有意愿，也没有能力转向神。基督说："
    "“若不是差我来的父吸引人，就没有能到我这里来的。”（约 6:44）"
    "保罗说：“没有寻求神的”（罗 3:11）；又说：“若不是被圣灵感动的，也没有能说‘耶稣是主’的”（林前 12:3）。"
)
sidebar = "“若不是差我来的父吸引人，就没有能到我（基督）这里来的。”（约 6:44）"
set_text(ch, i, body, "restore body; unmash margin quotation")
ensure_note_near(ch, i, sidebar, "margin quotation 约6:44")

# ========== 2 p148[7] ==========
ch = ch_by_id("p148")
i = 7
b = ch["blocks"][i]
assert "不是就能归信并得救吗？的" in (b.get("text") or "") or "光藉着福音的宣讲" in (b.get("text") or "")
body = (
    "那么光藉着福音的宣讲，人们就能归信并得救吗？人自己有能力接受神在福音中所应许的救恩吗？"
    "信心是人能产生的吗？不是的，信心是神所赐的（弗 2:8）。藉着福音的宣讲，基督呼召人“到我这里来”，"
    "但是没有人能凭自己的能力来回应基督的邀请并信他。一个人能回应基督、信基督一定是父吸引他到基督那里去（参见约 6:44）。"
)
sidebar = "光藉着福音的宣讲，人们就能归信并得救吗？"
set_text(ch, i, body, "fix 不是的; keep body question; unmash sidebar")
ensure_note_near(ch, i, sidebar, "left sidebar")

# ========== 3 p154[24] ==========
ch = ch_by_id("p154")
i = 24
b = ch["blocks"][i]
assert "神想要人做的事" in (b.get("text") or "") and "胡克斯玛" in (b.get("text") or "")
diagram = "神想要人做的事：悔改归信\n神想做的事：把悔改和信心赐给一些人，而不给其他人"
hoek = (
    "一位名叫荷马∙胡克斯玛（Homer Hoeksema）的《多特信经》注释者认为，"
    "《多特信经》在这一点上说得不够清晰：《多特信经》说神应许所有蒙了福音呼召后就来到神面前并归信他的人得灵魂的安息和永生；"
    "而他认为，这一应许不是给所有蒙福音呼召的人的，而是只给蒙神拣选之人的。如果他是这么理解这一点的，那么我们来听听他是怎么解释接下来的第九条中说到的"
    "“神愿意用福音召我们去信的那位基督”（the Christ offered by the gospel）中的“offer”一词的。"
    "他说拉丁文“offero”一词在那里只是指“呈现”（to present）、"
)
before = b.get("text") or ""
ch["blocks"][i] = {"type": "p", "text": diagram}
ch["blocks"].insert(i + 1, {"type": "p", "text": hoek})
rec(ch["id"], "[24] split diagram + Hoeksema body; drop fn75 cite from body", before, diagram + " || " + hoek)
# Fix footnote 75 li to include 参见 intro if present as bare quote
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if bb.get("type") == "li" and t.startswith("75."):
        if "参见胡克斯玛" not in t:
            new = "75. 参见胡克斯玛，前面引用的书，487 页：" + t[len("75."):].lstrip()
            set_text(ch, j, new, "fn75 add 参见 intro")
        break

# ========== 4 p256[38] ==========
ch = ch_by_id("p256")
i = 38
b = ch["blocks"][i]
assert "其中就包自己得了永生" in (b.get("text") or "")
body = (b.get("text") or "").replace(
    "其中就包自己得了永生。 括了得永生。",
    "其中就包括了得永生。"
).replace(
    "其中就包自己得了永生。括了得永生。",
    "其中就包括了得永生。"
)
set_text(ch, i, body, "unmash sidebar 坚信自己得了永生 from 包括")
# sidebar note already at [40]

# ========== 5 p114[18] ==========
ch = ch_by_id("p114")
i = 18
b = ch["blocks"][i]
assert "信心以及信心蒙保守都是神所赐" in (b.get("text") or "")
# Rebuild clean ending of paragraph
prefix = (b.get("text") or "").split("那么，难道接受基督的恩典")[0]
body = (
    prefix
    + "那么，难道接受基督的恩典这件事都不需要他们去做吗？需要，而且必须要！但是，"
)
# The body in source continues into next block about 基督已经藉着死 — currently [19]
# So [18] should end at 但是，
assert "需要，而且必须要！但是" in body or True
body18 = (
    "这种确定性的依据是什么呢？依据就是基督成就了大工。藉着他所流的宝血，基督坚立了圣约。"
    "这意味着，基督成就了圣约所要求的一切，满足了圣约的全部要求，使选民的得救不致落空。"
    "他是为选民做，也是代表选民做这一切的。他死，就是为他们死、代他们死；他付赎价就算是他们付了赎价；"
    "他顺服就算为他们顺服。在基督里，选民满足了圣约的一切要求；圣约中没有任何一个要求是留给他们去满足，以赚取永生的。"
    "那么，难道接受基督的恩典这件事都不需要他们去做吗？需要，而且必须要！但是，"
)
sidebar = "信心以及信心蒙保守都是神所赐、基督为我们赢得的，基督将这些礼物毫无偏差地给了他的选民。"
set_text(ch, i, body18, "unmash right sidebar from 那么难道…但是")
ensure_note_near(ch, i, sidebar, "right sidebar 信心以及信心蒙保守")

# ========== 6 p29[6] ==========
ch = ch_by_id("p29")
i = 6
body = (
    "历史是在神的旨意下，根据神从亘古就定好的计划向前发展的。"
    "神定计划不是根据他预知人按其自由意志会做什么，而是根据他自己至高的、美好的旨意。"
    "神以他永恒的、主权的计划掌管、指引整个历史。"
)
sidebar = "神从亘古就决定了历史。"
set_text(ch, i, body, "unmash sidebar 神从亘古就决定了历史")
ensure_note_near(ch, i, sidebar, "sidebar")

# ========== 7 p57[5] ==========
ch = ch_by_id("p57")
i = 5
body = (
    "我们已经看到，不变的拣选这一教义可以使信徒确信自己得救。这一确信转而给圣徒带来极大的安慰。"
    "不仅如此，《多特信经》的作者宣告说，确信自己蒙了不变的拣选使信徒更没有理由不在神的面前谦卑自己。"
)
sidebar = "确信自己蒙选使信徒更加谦卑。"
set_text(ch, i, body, "unmash sidebar 确信自己蒙选使信徒更加谦卑")
ensure_note_near(ch, i, sidebar, "sidebar")

# ========== 8 p131[5],[6],[8] ==========
ch = ch_by_id("p131")
# Rebuild [5] body through sidebar unmash; [6] mid-sentence; [8] continuation
# [5] currently has mash with sidebar 亚当所犯的罪也是我们的...
body5 = (
    "我们不禁要问：这公平吗？亚当的后裔应该为始祖的罪受到惩罚吗？这符合圣经吗？"
    "我们提出这样的问题是合情合理的，毕竟，以西结书第18章第20节就说：“儿子必不担当父亲的罪孽，父亲也不担当儿子的罪孽。”"
    "如果圣经中只有这一节经文谈到父子是否互相担罪的问题，那么我们一定会说《多特信经》的这一条是站不住脚的。"
    "但是，圣经中还有很多其他的经文也谈到这一问题。罗马书告诉我们，亚当的身份特殊，被神指定为全人类的头，"
    "这是除了“末后的亚当”耶稣基督（参见罗5:14；林前15:45）之外没有人拥有的特殊身份。"
    "亚当代表着从他而出的所有人，所有人都由亚当来代表。亚当的所作所为，不仅代表他自己，也代表他所有的后裔。"
    "亚当所有的后裔都在他所犯的第一个罪（原罪）上有分。准确地说，我们不应该把原罪说成是亚当的罪，"
    "因为它同样也是我们的罪，在亚当里我们都犯了罪。"
)
body6 = (
    "保罗说：“……因一次的过犯，众人都被定罪……”；“……因一人的悖逆，众人成为罪人”（罗5:18-19，另见林前15:21-22）。"
    "由于我们都在原罪上有分，所以也在原罪的罪疚及原罪当承受的刑罚上有分。"
    "正因如此，前面所提到的以西结书第18章教导——人只为自己所犯的罪受罚，也适用在我们身上。"
    "我们受罚不是为亚当担罪，而是为自己在亚当里所犯的罪担罪。"
)
sidebar_adam = "亚当所犯的罪也是我们的罪，因为在伊甸园里，亚当代表着全人类。"
set_text(ch, 5, body5, "restore body through 犯了罪; unmash sidebar")
set_text(ch, 6, body6, "rejoin mid-sentence; move fn62 out; merge [8] continuation")
# Remove dangling [8] if it starts with 身上
if (ch["blocks"][8].get("text") or "").startswith("身上。我们受罚"):
    before = ch["blocks"][8].get("text")
    del ch["blocks"][8]
    rec(ch["id"], "delete dangling [8] 身上… (merged into [6])", before, "(deleted)")
ensure_note_near(ch, 5, sidebar_adam, "sidebar 亚当所犯的罪")
# Ensure fn 62 as li before fn 63
# Find fn 63
idx63 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if bb.get("type") == "li" and t.startswith("63."):
        idx63 = j
        break
if idx63 is not None:
    ensure_li_near(ch, idx63 - 1, 62, "关于亚当作为“旧”人的头或代表，请参见第一项第一条。", "fn62")

# ========== 9 p131[10] ==========
ch = ch_by_id("p131")
# indices may have shifted; find by content
i10 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "只有一个人没有继承原罪" in t and "亚当这位代表犯罪" in t:
        i10 = j
        break
assert i10 is not None
body = (
    "亚当这位代表犯罪，原罪的罪咎和刑罚就一代代地传给了他所有的后裔，也就是他所代表的所有人——除了耶稣基督。"
)
# But wait - preceding sentence about 由于亚当所有的后裔... should remain in previous block
# Looking at current [9] and [10]: [9] has 由于亚当所有的后裔都是由亚当代表的...
# [10] should only be the 亚当这位代表犯罪 sentence
set_text(ch, i10, body, "unmash sidebar 只有一个人没有继承原罪")
ensure_note_near(ch, i10, "只有一个人没有继承原罪，那就是耶稣基督。", "sidebar")

# ========== 10-11 p139[27],[28] ==========
ch = ch_by_id("p139")
i27 = None
for j, bb in enumerate(ch["blocks"]):
    if "信道只从听道而来" in (bb.get("text") or ""):
        i27 = j
        break
assert i27 is not None
set_text(
    ch,
    i27,
    "在第一项教义第三条中，《信经》的作者就已经宣告过，信心是唯独藉着福音的传讲而生发的。"
    "保罗在罗马书第 10 章 14-17 节中说得很清楚：",
    "unmash sidebar 信道只从听道而来",
)
# [28] quotation — remove trailing sidebar
i28 = i27 + 1
# skip notes
while i28 < len(ch["blocks"]) and (ch["blocks"][i28].get("text") or "").startswith("📝"):
    i28 += 1
t28 = ch["blocks"][i28].get("text") or ""
# normalize quotes
t28_clean = t28.replace("人不能藉着本性之余光获得信心。", "").replace("人不能藉着本性之余光获 得。", "").strip()
# Also handle split sidebar form in note separately
if "人不能藉着本性之余光" in t28:
    set_text(ch, i28, t28_clean, "remove sidebar from end of quotation")
sidebar_full = "信道只从听道而来，信心不能藉着本性之余光获得。"
# Source sidebar is two lines: 信道只从听道而来，信心 / 不能藉着本性之余光获得。
ensure_note_near(ch, i27, sidebar_full, "sidebar 信道/本性之余光")

# ========== 12 p123[2] margin refs ==========
ch = ch_by_id("p123")
t = ch["blocks"][2].get("text") or ""
t2 = t.replace("（创世记1:26-27；创世记3:1-7）", "")
set_text(ch, 2, t2, "remove margin Genesis refs from confession")
update_or_insert_fn_after(
    ch, 2,
    "创世记1:26-27；创世记3:1-7；以弗所书 4:17-19",
    "p123 confession margins",
)

# ========== 13 p159 ==========
ch = ch_by_id("p159")
# [6] already has body; [7] is note; [8] duplicate fragment — delete
# find blocks
idx = { }
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if t.startswith("📝 福音的核心信息对所有人来说都是清晰易懂的"):
        idx["note"] = j
    if t.startswith("来说都是清晰易懂的"):
        idx["dup"] = j
    if "而是人心" in t and "我们已经在前面提出过这个问题" in t:
        idx["fnmash"] = j
    if t.startswith("和悟性被罪玷污了"):
        idx["cont"] = j

assert "dup" in idx and "fnmash" in idx and "cont" in idx
before_dup = ch["blocks"][idx["dup"]].get("text")
del ch["blocks"][idx["dup"]]
rec(ch["id"], f"delete duplicate fragment block", before_dup, "(deleted)")
# re-find after deletion
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "而是人心" in t and "我们已经在前面提出过这个问题" in t:
        idx["fnmash"] = j
    if t.startswith("和悟性被罪玷污了"):
        idx["cont"] = j

body_join = (
    "虽然保罗在哥林多前书第 2 章第 14 节中说，属血气的人不能明白属灵的事（即福音的真理），"
    "但我们不能用这节经文为自己的不信推卸责任，因为保罗明确地教导说，人在理解福音真理方面有困难，"
    "不是圣经难懂，而是人心和悟性被罪玷污了。神任凭人存“邪僻的心”（罗 1:28）。"
    "这世界的神（即魔鬼）弄瞎了他们的心眼（参见林后 3:14，4:4），因此他们存虚妄的心行事（参见弗 4:17）。"
    "他们的心体贴肉体，与神为敌（参见罗 8:7，西 1:21）。"
)
before = ch["blocks"][idx["fnmash"]].get("text")
ch["blocks"][idx["fnmash"]]["text"] = body_join
# delete continuation block
cont_text = ch["blocks"][idx["cont"]].get("text")
# cont index may be after fnmash
if idx["cont"] > idx["fnmash"]:
    del ch["blocks"][idx["cont"]]
else:
    # search again
    for j, bb in enumerate(ch["blocks"]):
        if (bb.get("text") or "").startswith("和悟性被罪玷污了"):
            del ch["blocks"][j]
            break
rec(ch["id"], "rejoin 而是人心 + 和悟性; remove fn77 from body", before, body_join)
# insert fn 77
for j, bb in enumerate(ch["blocks"]):
    if "不是圣经难懂，而是人心和悟性被罪玷污了" in (bb.get("text") or ""):
        ensure_li_near(
            ch, j, 77,
            "我们已经在前面提出过这个问题，也给出了答案。参见第一项第五条和第二项第六条。"
            "这个问题在此再次出现，说明它在人的败坏这一新的背景中也具有重要的意义。",
            "fn77",
        )
        break

# ========== 14-15 p49 ==========
ch = ch_by_id("p49")
# [11] q mixed with body start + sidebar; [12] continuation
# Find
i11 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "深哉！神丰富的智慧和知识" in t and "人对某件事的认识" in t:
        i11 = j
        break
assert i11 is not None
# Split: keep quotations as q; body as next p
qtext = (
    "“神的名是应当称颂的，从亘古直到永远，因为智慧能力都属乎他。”（但2:20）"
    "“深哉！神丰富的智慧和知识。他的判断何其难测！他的踪迹何其难寻！”（罗11:33）"
)
body = "人对某件事的认识可能会越来越深，可能知道一些过去他所不知道的东西。但是神始终知晓万事。"
before = ch["blocks"][i11].get("text")
ch["blocks"][i11] = {"type": "q", "text": qtext}
# next should be body — replace [12]
i12 = i11 + 1
if "能知道一些过去" in (ch["blocks"][i12].get("text") or "") or "神始终知晓万事" in (ch["blocks"][i12].get("text") or ""):
    set_text(ch, i12, body, "rejoin body; remove sidebar from q")
else:
    ch["blocks"].insert(i12, {"type": "p", "text": body})
    rec(ch["id"], "insert rejoined body", "(missing)", body)
rec(ch["id"], "[11] quotations only", before, qtext)
ensure_note_near(ch, i12, "……神始终知晓万事。", "right sidebar")

# [16] sidebar 神是完全的
i16 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "神是完全的，他从不犯错" in t and "不会改变" in t:
        i16 = j
        break
assert i16 is not None
t = ch["blocks"][i16].get("text") or ""
# Keep quotations, fix body part
# Current is q type mixing quotes + mash
q16 = (
    "“至于神，他的道是完全的。”（撒下22:31）"
    "“他是磐石，他的作为完全。”（申32:4）"
)
body16 = "神不会弄错自己的旨意，所以不会改变心意。"
before = t
ch["blocks"][i16] = {"type": "q", "text": q16}
ch["blocks"].insert(i16 + 1, {"type": "p", "text": body16})
rec(ch["id"], "[16] split quotes / body; unmash sidebar", before, q16 + " || " + body16)
ensure_note_near(ch, i16 + 1, "神是完全的，他从不犯错。", "sidebar")

# ========== 16 p102[7] ==========
ch = ch_by_id("p102")
i7 = None
for j, bb in enumerate(ch["blocks"]):
    if "在丝毫不失他神性无限的价值的同时" in (bb.get("text") or ""):
        i7 = j
        break
assert i7 is not None
t = ch["blocks"][i7].get("text") or ""
set_text(ch, i7, t.replace("在丝毫不失他神性无限的价值的同时取了我们人性。", "在丝毫不失他神性的同时取了我们人性。"), "remove sidebar fragment 无限的价值")

# ========== 17 p184[9] ==========
ch = ch_by_id("p184")
i9 = None
for j, bb in enumerate(ch["blocks"]):
    if "圣经向我们启示了重生这项" in (bb.get("text") or "") and "但是话说回来" in (bb.get("text") or ""):
        i9 = j
        break
assert i9 is not None
body = (
    "但是话说回来，这并不意味着关于重生，我们什么也不能说，因为神已经在圣经中向我们启示了相关的真理。"
    "我们从圣经中得知，重生是神的工作，尤其是神的第三个位格——圣灵的工作。"
    "圣灵使用各种途径使人重生，其中的一个途径是宣讲福音。"
    "我们可以把重生在我们身上的果效描述为我们开始用理性认识神，用心爱神，用意志服侍神。"
)
sidebar = "圣经向我们启示了重生这项工作是谁做的、通过什么途径做的、果效如何、产生了什么属灵的果子。"
set_text(ch, i9, body, "unmash sidebar prefix; restore body")
ensure_note_near(ch, i9, sidebar, "full sidebar")

# ========== 18 p249[43] ==========
ch = ch_by_id("p249")
i43 = None
for j, bb in enumerate(ch["blocks"]):
    if "基督的代求不会无效" in (bb.get("text") or "") and "大能而有效的代" in (bb.get("text") or ""):
        i43 = j
        break
assert i43 is not None
t = ch["blocks"][i43].get("text") or ""
body = t.replace("代基督的代求不会无效。 求", "代求").replace("代基督的代求不会无效。求", "代求")
set_text(ch, i43, body, "unmash sidebar 基督的代求不会无效")
ensure_note_near(ch, i43, "基督的代求不会无效。", "sidebar")

# ========== 19 hist[54]/[55] ==========
ch = ch_by_id("hist")
i54 = None
for j, bb in enumerate(ch["blocks"]):
    if "即著名的" in (bb.get("text") or "") and "Remonstrance" in (bb.get("text") or ""):
        i54 = j
        break
assert i54 is not None
body = (
    "在莫里斯王子的影响下，全国教会联盟总会会议得以召开（即著名的"
    "1618-1619 年多特会议），荷兰各省的教会都派代表参加。"
    "改革宗教会与阿米念主义者在教义上的分歧将在这次会议上一判正谬。"
)
before = ch["blocks"][i54].get("text")
# merge next if continuation
if i54 + 1 < len(ch["blocks"]) and "1618-1619" in (ch["blocks"][i54 + 1].get("text") or ""):
    before2 = ch["blocks"][i54 + 1].get("text")
    ch["blocks"][i54]["text"] = body
    del ch["blocks"][i54 + 1]
    rec(ch["id"], "rejoin hist Dort meeting; remove fn8 from body", before + " || " + before2, body)
else:
    set_text(ch, i54, body, "rejoin; remove fn8")
ensure_li_near(ch, i54, 8, "Remonstrance，意为抗议或抱怨，阿米念主义者也被称为抗辩派。", "fn8")

# ========== 20 p17[7]/[8] ==========
ch = ch_by_id("p17")
i7 = None
for j, bb in enumerate(ch["blocks"]):
    if "比利时信条》第 17 条" in (bb.get("text") or "") and "whoever" in (bb.get("text") or ""):
        i7 = j
        break
assert i7 is not None
body = (
    "虽然这一条不证自明，但把它写进《多特信经》中仍有充分的理由。"
    "阿米念主义者在他们的《抗辩书》中使用了这段经文，用以证明所有人都有机会信基督。"
    "他们的依据就是约翰福音第3章第16节中的“一切”（whoever，该词也可译作“任何人”——译注）这个词。"
    "他们写道：“耶稣基督是为世上所有人，或者说为每一个人而死……但是，除了信徒没有人可以真正地享受罪得赦免。”"
    "从他们对“一切”这个词的解释可以看出，他们认为神把一个人是否得救的决定权留给了人自己，或者说，人有权选择自己要不要得救。"
)
before = ch["blocks"][i7].get("text")
# merge [8] if starts with 该词也可译作
if i7 + 1 < len(ch["blocks"]) and (ch["blocks"][i7 + 1].get("text") or "").startswith("该词也可译作"):
    before2 = ch["blocks"][i7 + 1].get("text")
    ch["blocks"][i7]["text"] = body
    del ch["blocks"][i7 + 1]
    rec(ch["id"], "rejoin translator note; remove fn17 from body", before + " || " + before2, body)
else:
    set_text(ch, i7, body, "rejoin translator note")
ensure_li_near(ch, i7, 17, "《比利时信条》第 17 条。", "fn17")

# ========== 21 p26[20] ==========
ch = ch_by_id("p26")
i20 = None
for j, bb in enumerate(ch["blocks"]):
    if "C 人不信神，其责任在于人" in (bb.get("text") or "") and "关于人的全然败坏" in (bb.get("text") or ""):
        i20 = j
        break
assert i20 is not None
before = ch["blocks"][i20].get("text")
body_prefix = (
    "人要为自己的不信负责任。同时，神乐意在一些人身上恢复这一失去的能力，"
    "在他们心中生发信心。所以，生发信心是神的事。与阿米念主义者所说改革宗的两难之境正相反，改革宗相信："
)
c_line = "C 人不信神，其责任在于人"
ch["blocks"][i20]["text"] = body_prefix
ch["blocks"].insert(i20 + 1, {"type": "p", "text": c_line})
rec(ch["id"], "[20] split body / C line; drop fn19 from para", before, body_prefix + " || " + c_line)
ensure_li_near(
    ch, i20 + 1, 19,
    "关于人的全然败坏，靠自己无力归信这一点，我们会在第三、四项第一至第四条进行进一步讨论。",
    "fn19",
)

# ========== 22 p32[36] ==========
ch = ch_by_id("p32")
i36 = None
for j, bb in enumerate(ch["blocks"]):
    if "9）蒙选之人的去处" in (bb.get("text") or "") and "第一项第九条对信和拣选" in (bb.get("text") or ""):
        i36 = j
        break
assert i36 is not None
t = ch["blocks"][i36].get("text") or ""
body = t.replace("第一项第九条对信和拣选之间关系有更详细的阐述。", "").rstrip()
set_text(ch, i36, body, "remove fn22 from list item 9")
ensure_li_near(ch, i36, 22, "第一项第九条对信和拣选之间关系有更详细的阐述。", "fn22")

# ========== 23 p114[15] ==========
ch = ch_by_id("p114")
i15 = None
for j, bb in enumerate(ch["blocks"]):
    if "圣徒永蒙保守：信徒蒙保守" in (bb.get("text") or ""):
        i15 = j
        break
assert i15 is not None
body = (
    "与“施无不达的恩典”有密切关系的是“圣徒永蒙保守”的教义。也就是说，圣徒蒙保守永不离开救恩，也不再被定罪。"
    "《多特信经》的作者宣告这一点时说，父神叫基督“信实地保守他们（选民）到底，最终在荣耀中将他们献给自己，无瑕无疵”。"
)
set_text(ch, i15, body, "unmash sidebar 圣徒永蒙保守")
ensure_note_near(ch, i15, "圣徒永蒙保守：信徒蒙保守永不离开救恩。", "sidebar")

# ========== 24 p123[60]/[61] ==========
ch = ch_by_id("p123")
i60 = None
for j, bb in enumerate(ch["blocks"]):
    if "属血气之人的心是困惑了" in (bb.get("text") or ""):
        i60 = j
        break
assert i60 is not None
# Rebuild [60] without sidebar; merge [61]
body = (
    "然而，圣经告诉我们，堕落犯罪之人的心智是不健全的。哪怕真理就摆在他面前，他不能明白，也不能接受。"
    "使徒保罗说：“然而，属血气的人不领会神圣灵的事，反倒以为愚拙，并且不能知道，因为这些事惟有属灵的人才能看透。”（林前2:14）"
    "另外，人心“困惑”和“败坏”也不一样。阿米念主义者说堕落后的人“情感混乱”，意思是人的情感一片混乱，"
    "不知道自己哪些渴望是好的，哪些是坏的，但如果有人向他指明善与恶，他就能悔改，"
    "离弃罪恶，不但渴望行善，而且的确能在一定程度上行善。"
)
before = ch["blocks"][i60].get("text")
ch["blocks"][i60]["text"] = body
# delete [61] if starts with 离弃罪恶
if i60 + 1 < len(ch["blocks"]) and (ch["blocks"][i60 + 1].get("text") or "").startswith("离弃罪恶"):
    before2 = ch["blocks"][i60 + 1].get("text")
    del ch["blocks"][i60 + 1]
    rec(ch["id"], "rejoin [60]/[61]; unmash sidebar", before + " || " + before2, body)
else:
    rec(ch["id"], "unmash sidebar in [60]", before, body)
ensure_note_near(ch, i60, "属血气之人的心是困惑了还是败坏了？", "sidebar")

# ========== 25 p131[13]/[14] ==========
ch = ch_by_id("p131")
i13 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "同伯拉纠一样，阿米念主义者不认为" in t and "半伯拉纠主义" in t:
        i13 = j
        break
# After earlier edits indices changed; also handle if [13] is sidebar-only and [14] starts 义”
if i13 is None:
    for j, bb in enumerate(ch["blocks"]):
        t = bb.get("text") or ""
        if t.startswith("义”与伯拉纠一样") or (t.startswith("在原罪的问题上") and "半伯拉纠" in t):
            i13 = j
            break
assert i13 is not None
# Find the split pair
# Case A: [13] has both body start + sidebar, [14] starts 义”
t13 = ch["blocks"][i13].get("text") or ""
if "同伯拉纠一样，阿米念主义者不认为" in t13 and i13 + 1 < len(ch["blocks"]) and (ch["blocks"][i13 + 1].get("text") or "").startswith("义”与伯拉纠"):
    body = (
        "在原罪的问题上，阿米念主义者接受的是“半伯拉纠主义”的观点。"
        "“半伯拉纠主义”与伯拉纠一样，宣称“一个人没有犯罪的意愿，却要为不是他所犯的罪受刑罚是有失公允的”。"
        "就是说，如果我们不选择去犯罪，那我们就不应被算为有罪。"
    )
    before = t13
    before2 = ch["blocks"][i13 + 1].get("text")
    ch["blocks"][i13]["text"] = body
    del ch["blocks"][i13 + 1]
    rec(ch["id"], "rejoin half-Pelagian; move sidebar out", before + " || " + before2, body)
elif (ch["blocks"][i13].get("text") or "").startswith("义”与伯拉纠"):
    # previous block is sidebar placed as body
    i_prev = i13 - 1
    body = (
        "在原罪的问题上，阿米念主义者接受的是“半伯拉纠主义”的观点。"
        "“半伯拉纠主义”与伯拉纠一样，宣称“一个人没有犯罪的意愿，却要为不是他所犯的罪受刑罚是有失公允的”。"
        "就是说，如果我们不选择去犯罪，那我们就不应被算为有罪。"
    )
    # replace prev+current
    before = (ch["blocks"][i_prev].get("text") or "") + " || " + (ch["blocks"][i13].get("text") or "")
    ch["blocks"][i_prev]["text"] = body
    del ch["blocks"][i13]
    rec(ch["id"], "rejoin half-Pelagian from split", before, body)
    i13 = i_prev
else:
    # already partly fixed? force clean
    body = (
        "在原罪的问题上，阿米念主义者接受的是“半伯拉纠主义”的观点。"
        "“半伯拉纠主义”与伯拉纠一样，宣称“一个人没有犯罪的意愿，却要为不是他所犯的罪受刑罚是有失公允的”。"
        "就是说，如果我们不选择去犯罪，那我们就不应被算为有罪。"
    )
    set_text(ch, i13, body, "normalize half-Pelagian body")
ensure_note_near(ch, i13, "同伯拉纠一样，阿米念主义者不认为亚当的后裔有分于原罪带来的罪疚。", "sidebar")

# ========== 26 p143 ==========
ch = ch_by_id("p143")
# [36] should not append 虽然律法使人知罪...
i36 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "诗篇第 19 篇中的“律法”显然是广义上的“律法”" in t:
        i36 = j
        break
assert i36 is not None
t36 = ch["blocks"][i36].get("text") or ""
# trim appended next paragraph if present
marker = "虽然律法使人知罪，但人仍因着信而接受律法书中所启示的罪得赦免"
if marker in t36:
    # keep only up through 看律法的。
    cut = t36.find(marker)
    t36_new = t36[:cut].rstrip()
    set_text(ch, i36, t36_new, "remove appended next paragraph from [36]")

# Find [38]-like mash
i38 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "保罗讲到了律法在没有信" in t or ("如腓 3:19" in t and "靠行律法得救" in t):
        i38 = j
        break
assert i38 is not None
body38 = (
    "虽然律法使人知罪，但人仍因着信而接受律法书中所启示的罪得赦免。他也因信承认，顺服就蒙福。"
    "从信神的恩典得了益处的人会因律法已经给自己带来的、并还将继续带来的有益影响而感到喜乐。"
    "另外，新约有些地方“律法”一词的意思与这个词在旧约中常见的意思不同，有时甚至是“信心”的反义词，"
    "说得更具体一点，“靠行律法得救”与“因信得恩典”就是对立的，如罗 3:28，4:14，加 2:15，腓 3:19。"
    "在这些经文中，保罗指责犹太人，他们不承认自己的败坏，以为凭自己的本性就可以完全遵守神的诫命，"
    "靠自己的顺服就可以获得神所要求的义。犹太人想靠行律法，而不是单靠恩典得救，所以试图通过守律法而不是通过信"
    "神的恩典来赚取义。在罗马书第 7 章中，保罗正是从这一意义上谈律法的。"
    "若不藉着圣灵，若不藉着信接受神的恩典，那么律法对属血气之人就没有任何有益的影响。"
    "可见，阿米念主义者所谓律法能预备属血气之人归信的这一说法是错误的。"
)
before = ch["blocks"][i38].get("text")
# delete following dangling 典得救 if present
ch["blocks"][i38]["text"] = body38
if i38 + 1 < len(ch["blocks"]) and (ch["blocks"][i38 + 1].get("text") or "").startswith("典得救"):
    before2 = ch["blocks"][i38 + 1].get("text")
    del ch["blocks"][i38 + 1]
    rec(ch["id"], "rejoin 恩典得救; restore citations; unmash sidebar", before + " || " + before2, body38)
else:
    rec(ch["id"], "restore p143 law paragraph", before, body38)
ensure_note_near(ch, i38, "保罗讲到了律法在没有信心、没有得道恩典的属血气之人身上的作用。", "sidebar")

# ========== 27 p192[26] ==========
ch = ch_by_id("p192")
i26 = None
for j, bb in enumerate(ch["blocks"]):
    if "重生之人必然会向神献上感恩的祭" in (bb.get("text") or "") and "是领受" in (bb.get("text") or ""):
        i26 = j
        break
assert i26 is not None
body = (
    "请注意，《多特信经》说“……是领受神恩典的人亏欠了神，他要向神献上永远的感谢”。"
    "向神献上感恩不仅是一条命令，也是必然会发生的事。"
    "那些从神领受了信心并归向神的人，都一定会向神献上感谢的祭，因为这是重生必然结出的果子之一。"
)
set_text(ch, i26, body, "unmash sidebar from quotation")
ensure_note_near(ch, i26, "重生之人必然会向神献上感恩的祭。", "sidebar")

# ========== 28 p249[37]/[38] ==========
ch = ch_by_id("p249")
i37 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "阿米念主义者并不缺乏圣经知识" in t and ("（约17:20）" in t or "阿米念主义者认为，决定是" in t):
        i37 = j
        break
assert i37 is not None
body = (
    "阿米念主义者并不缺乏圣经知识，他们知道圣经中有《多特信经》作者在上面的“驳斥”中引用的经文，"
    "所以并不否认基督为信徒代求。但是，他们争辩说，基督从来不曾求父神保守信徒持守信仰到底，"
    "只求父神为信徒提供抵挡和胜过试探所需的一切；基督不想让父神辖制人的意志，"
    "只要信徒想要他保守并求他保守的时候保守他们就可以了。"
    "一个人如果选择放弃基督信仰，向仇敌投降，并甘愿回去受仇敌的蹂躏，父神不会做任何事情加以阻止。"
)
before = ch["blocks"][i37].get("text")
ch["blocks"][i37]["text"] = body
if i37 + 1 < len(ch["blocks"]) and (ch["blocks"][i37 + 1].get("text") or "").startswith("愿回去受仇敌"):
    before2 = ch["blocks"][i37 + 1].get("text")
    del ch["blocks"][i37 + 1]
    rec(ch["id"], "remove dup quotation prefix; rejoin; unmash sidebar", before + " || " + before2, body)
else:
    rec(ch["id"], "restore Arminian intercession body", before, body)
ensure_note_near(ch, i37, "阿米念主义者认为，决定是否要持守信仰的是人，而不是神。", "sidebar")

# ========== 29 p261[11] ==========
ch = ch_by_id("p261")
i11 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "阿米念主义抢夺了信徒因确知而得的安慰" in t and "追随者" in t:
        i11 = j
        break
assert i11 is not None
t = ch["blocks"][i11].get("text") or ""
# Remove sidebar and fn120; complete sentence
# Cut at sidebar insertion
cut_markers = ["阿米念主义抢夺了信徒因确知而得的安慰", "参见我们在讨论第三、四项第十七条"]
body = t
for m in cut_markers:
    if m in body:
        body = body.split(m)[0]
body = body.rstrip()
# Ensure ends ready for continuation
if body.endswith("追随者"):
    body = body + "们所持的怀疑被再次引入教会”。"
elif "追随者们所持的怀疑被再次引入教会" not in body:
    # try to complete
    if "这一说法也使罗马教皇的追随者" in body:
        body = body.split("这一说法也使罗马教皇的追随者")[0] + "这一说法也使罗马教皇的追随者们所持的怀疑被再次引入教会”。"
set_text(ch, i11, body, "remove sidebar+fn120; restore 们所持的怀疑…")
ensure_note_near(ch, i11, "阿米念主义抢夺了信徒因确知而得的安慰。", "sidebar")
ensure_li_near(
    ch, i11, 120,
    "参见我们在讨论第三、四项第十七条时所引用的阿米念主义的观点。",
    "fn120",
)

# ========== 30 p286[31] ==========
ch = ch_by_id("p286")
i31 = None
for j, bb in enumerate(ch["blocks"]):
    if (bb.get("text") or "").startswith("将它视为无价之宝。") and "我们挚爱并捍卫这项教义首先是因为我们爱神" in (bb.get("text") or ""):
        i31 = j
        break
assert i31 is not None
t = ch["blocks"][i31].get("text") or ""
body = t.replace("将它视为无价之宝。 ", "").replace("将它视为无价之宝。", "")
set_text(ch, i31, body, "remove duplicated sidebar prefix 将它视为无价之宝")
# Enrich note [29] if missing 将它视为无价之宝
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if t.startswith("📝 基督的新妇挚爱神保守信徒的教义"):
        if "将它视为无价之宝" not in t:
            set_text(ch, j, "📝 基督的新妇挚爱神保守信徒的教义，并坚定地护卫它，将它视为无价之宝。", "complete sidebar note")
        break

# ========== Margin scripture refs in confession bodies ==========
MARGIN_FIXES = [
    # cid, find_substr_in_block, remove_patterns (list), fn_refs_full, desc
    ("p17", "神差他独生子到世间来", ["（约翰壹书4:9）"], "约翰壹书4:9；约翰福音3:16", "p17[2]"),
    ("p19", "为了使人归信，神在他所定的时刻", ["（以赛亚书52:7）"], "以赛亚书52:7；哥林多前书1:23-24；罗马书10:14-15", "p19[2]"),
    ("p26", "腓立比书第 1 章第 29 节也说", ["（腓立比书1:29）"], "希伯来书4:6；以弗所书2:8；腓立比书1:29", "p26[4]"),
    ("p29", "神适时地赐信心给一部分人", ["（使徒行传13:48；彼得前书2:8）"], "使徒行传13:48；彼得前书2:8；以弗所书1:11", "p29[2]"),
    ("p61", "按着神极其智慧的旨意，拣选教义", ["（使徒行传20:7；约伯记36:23-26）"], "使徒行传20:7；约伯记36:23-26；罗马书11:33，12:3；哥林多前书 4:6", "p61[2]"),
    ("p80", "因此，我们以敬畏的心，赞美这奇妙的事", ["（罗马书11:33-36）"], "罗马书9:20；约伯记34:34-37；马太福音20:15；罗马书 11:33-36", "p80[5]"),
    ("p139", "可以肯定，人在堕落之后，本性中仍有一些余光", ["（罗马书1:19-20；2:14-15）", "（罗马书1:18，20）"], "罗马书1:19-20，2:14-15；罗马书1:18，20", "p139[1]"),
    ("p163", "另有一些人藉着福音事工蒙召", ["（歌罗西书1:13；加拉太书1:4；彼得前书2:9；哥林多前书1:31；哥林多后书10:17；以弗所书2:8-9）"], "罗马书9:16；歌罗西书1:13；加拉太书1:4；彼得前书2:9；哥林多前书1:31；哥林多后书10:17；以弗所书2:8-9", "p163[2]"),
    ("p192", "神不欠任何人恩典", ["（罗马书11:35）"], None, "p192[2]"),  # special: two blocks
    ("p203", "神以他的全能创造和维系我们肉身生命时", ["（哥林多前书1:21；雅各书1:18；彼得前书2:2；使徒行传2:42；提摩太后书4:2；彼得前书1:23，25；哥林多后书5:11-21；罗马书10:14-17；犹大书1:24-25）"], "以赛亚书55:10-11；哥林多前书1:21；雅各书1:18；彼得前书1:23，25；彼得前书2:2；使徒行传2:42；哥林多后书5:11-21；提摩太后书4:2；罗马书10:14-17；犹大书1:24-25", "p203[2]"),
    ("p228", "神借以坚固和保守真信徒常在恩典中的能力", ["（帖撒罗尼迦前书5:6，17；以弗所书1:19；马太福音26:41）", "（马太福音26；撒母耳记下11）"], "以弗所书1:19；马太福音26:41；帖撒罗尼迦前书5:6，17；撒母耳记下11；马太福音26", "p228[2]"),
    ("p279", "这种确信不会让犯罪跌倒后被重建的人", ["（以弗所书2:10）"], "哥林多后书7:10；以弗所书2:10；诗篇63:4；以赛亚书64:7；耶利米书33:5", "p279[2]"),
]

for cid, needle, removes, refs, desc in MARGIN_FIXES:
    if cid == "p192":
        continue  # handled below
    ch = ch_by_id(cid)
    i = None
    for j, bb in enumerate(ch["blocks"]):
        if needle in (bb.get("text") or ""):
            i = j
            break
    if i is None:
        fixes.append(f"WARN margin {desc}: block not found")
        continue
    t = ch["blocks"][i].get("text") or ""
    new = t
    for rmv in removes:
        new = new.replace(rmv, "")
    # cleanup double spaces
    new = re.sub(r"  +", " ", new)
    set_text(ch, i, new, f"remove margin refs {desc}")
    if refs:
        update_or_insert_fn_after(ch, i, refs, desc)

# p192 special: [2] and [3]
ch = ch_by_id("p192")
# [2]
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if t.startswith("神不欠任何人恩典"):
        set_text(ch, j, t.replace("（罗马书11:35）", ""), "p192[2] remove margin")
        i2 = j
        break
# [3]
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "有谁是先给予神" in t and "（阿摩司书6:1；耶利米书7:4）" in t:
        new = t
        for rmv in ["（阿摩司书6:1；耶利米书7:4）", "（罗马书4:17；哥林多前书4:7；罗马书 14:10）"]:
            new = new.replace(rmv, "")
        new = re.sub(r"  +", " ", new)
        set_text(ch, j, new, "p192[3] remove margin refs")
        i3 = j
        break
# Insert combined fn after [2] (confession spans 2 blocks — put fn after last confession block i3)
refs192 = "罗马书11:35；阿摩司书6:1；耶利米书7:4；罗马书14:10；罗马书4:17；哥林多前书4:7"
update_or_insert_fn_after(ch, i3, refs192, "p192 confession margins")

# p32[2] special — inside quotations
ch = ch_by_id("p32")
i2 = None
for j, bb in enumerate(ch["blocks"]):
    if "拣选是神不变的旨意" in (bb.get("text") or "") and "（罗马书8:30；约翰福音6:37，44；以弗所书1:4-6）" in (bb.get("text") or ""):
        i2 = j
        break
if i2 is not None:
    t = ch["blocks"][i2].get("text") or ""
    new = t.replace("（罗马书8:30；约翰福音6:37，44；以弗所书1:4-6）", "")
    new = new.replace("（以弗所书1:4，11）", "")
    set_text(ch, i2, new, "p32[2] remove margin refs inside quotations")
    update_or_insert_fn_after(
        ch, i2,
        "以弗所书1:4，11；约翰福音17:2，12，24；约翰福音6:37，44；哥林多前书1:9；以弗所书1:4-6；罗马书 8:30",
        "p32 confession margins",
    )

# p41[2]
ch = ch_by_id("p41")
i2 = None
for j, bb in enumerate(ch["blocks"]):
    if "（罗马书8:30；以弗所书1:4）" in (bb.get("text") or ""):
        i2 = j
        break
if i2 is not None:
    t = ch["blocks"][i2].get("text") or ""
    new = t.replace("（罗马书8:30；以弗所书1:4）", "")
    set_text(ch, i2, new, "p41[2] remove margin refs inside quotation")
    update_or_insert_fn_after(ch, i2, "罗马书8:30；以弗所书1:4", "p41 confession margins")

# p119[4]
ch = ch_by_id("p119")
i4 = None
for j, bb in enumerate(ch["blocks"]):
    t = bb.get("text") or ""
    if "救主是新郎" in t and "以弗所书 5:25" in t:
        i4 = j
        break
if i4 is not None:
    # Rebuild clean confession from source
    # The block may start mid-sentence from heading split
    t = ch["blocks"][i4].get("text") or ""
    # Replace the mashed parenthesis and trailing margins
    new = t
    new = new.replace("（救主是新郎， 以弗所书 5:25 在十字架上为他的新妇舍命）", "（救主是新郎，在十字架上为他的新妇舍命）")
    new = new.replace("（救主是新郎，以弗所书 5:25 在十字架上为他的新妇舍命）", "（救主是新郎，在十字架上为他的新妇舍命）")
    new = new.replace("（马太福音16:18；约翰福音11:52；列王纪上19:18）", "")
    set_text(ch, i4, new, "p119[4] unmash 以弗所书5:25; remove trailing margins")
    update_or_insert_fn_after(
        ch, i4,
        "马太福音16:18；约翰福音11:52；列王纪上19:18；以弗所书 5:25",
        "p119 confession margins",
    )

# Recalc chars
for ch in dort["chapters"]:
    ch["chars"] = sum(len(b.get("text") or "") for b in ch["blocks"])
dort["chars"] = sum(ch.get("chars", 0) for ch in dort["chapters"])

out = vdir / "dort.json"
out.write_text(json.dumps(dort, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# Write change log
log = site / "tools/_stu3h_changes.json"
log.write_text(json.dumps({"fixes": fixes, "changes": changes}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Wrote {out} with {len(fixes)} fix records, {len(changes)} change records")
for f in fixes:
    print("-", f)
