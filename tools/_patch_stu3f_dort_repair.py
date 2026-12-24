#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dort lecture extraction repair (items 1-22 + confirmed same-class).
Does NOT commit/tag/deploy. Does not touch /workspace/pdfin.
"""
from pathlib import Path
import json, shutil, time

site = Path("/workspace/three-forms-of-unity-study-continental-20261017")
lec = Path("/workspace/lec103")
vdir = site / "data/lec-verbatim"
ts = time.strftime("%H%M%S")
suffix = f"bak-stu3f-{ts}"

# Prefer source with split('\\n')
dort_src = (lec / "dort-12-full.txt").read_text(encoding="utf-8").split("\n")
assert len(dort_src) > 11000, len(dort_src)

for name in ("dort", "hc", "bc"):
    src = vdir / f"{name}.json"
    bak = vdir / f"{name}.json.{suffix}"
    shutil.copy2(src, bak)
    print(f"backed up {bak.name}")

dort = json.loads((vdir / "dort.json").read_text(encoding="utf-8"))
fixes = []

def ch_by_id(cid):
    for ch in dort["chapters"]:
        if ch["id"] == cid:
            return ch
    raise KeyError(cid)

def find_block(ch, pred):
    for i, b in enumerate(ch["blocks"]):
        if pred(b):
            return i, b
    raise KeyError("block not found")

def note(text):
    t = text.strip()
    if not t.startswith("📝"):
        t = "📝 " + t
    return {"type": "p", "text": t}

# ========== 1 p26 ==========
ch = ch_by_id("p26")
i, b = find_block(ch, lambda b: "一个人不可能选择信神，除非神先拣选了他（参见约6:44，15:16）。" in (b.get("text") or ""))
assert "一个人若不是先被圣灵感动" not in (b.get("text") or "")
nxt = ch["blocks"][i + 1]
assert (nxt.get("text") or "").startswith("虽然神是人信他的唯一的始作者")
missing = (
    "一个人若不是先被圣灵感动，就不可能信基督（参见林前12:3）。"
    "因此保罗说，信心是神赐下的恩典，而不是人靠自己的能力得到的（参见弗2:8-10；腓1:29）。"
    "人信神，其唯一的始作者就是神。"
)
ch["blocks"].insert(i + 1, {"type": "p", "text": missing})
fixes.append("1 p26 restored 圣灵感动 / 信心是神赐下的恩典 paragraph")

# ========== 2 p61 ==========
ch = ch_by_id("p61")
i, b = find_block(ch, lambda b: "在旧约和新约时期，拣选教义都被传讲给了众圣徒。信徒越多地听到" in (b.get("text") or "")
                  or "却是不争的事实有这样的例子" in (b.get("text") or ""))
assert "却是不争的事实有这样的例子" in b["text"]
body2 = (
    "尽管上述的诸多原因都会使人不愿宣讲拣选教义，但《多特信经》的作者却宣告说，"
    "这一教义必须得到宣讲。原因很简单，圣经启示说：在旧约和新约时期，此教义都被传讲给了众圣徒。"
    "神的这种拣选之爱有时很清楚地被启示出来，有时则不然。但是不管怎么说，"
    "圣经中大量经文都提到神的拣选之爱这一点却是不争的事实。"
    "由于并非所有的相关经文都讲得很清晰，所以我们只看几个非常清楚的例子。"
)
sidebar2 = "在旧约和新约时期，拣选教义都被传讲给了众圣徒。"
ch["blocks"][i] = {"type": "p", "text": body2}
ch["blocks"].insert(i + 1, note(sidebar2))
# ensure previous paragraph (block before) was not duplicated into this one
prev = ch["blocks"][i - 1]
assert "信徒越多地听到神所赐的" in (prev.get("text") or "")
assert "显然会有这样谈到这一点" not in body2
fixes.append("2 p61 restored must-preach body + sidebar note; removed duplicate")

# ========== 3 p17 ==========
ch = ch_by_id("p17")
i, b = find_block(ch, lambda b: "如果有人问神“谁会得救”" in (b.get("text") or ""))
assert "圣经教导说，一个人是否会信、是否得救首先不是人所能选择的，而是神决定的。" in b["text"]
# strip sidebar from end of this paragraph
b["text"] = (
    "如果有人问神“谁会得救”，那么神会回答说：“谁都可以！这取决于他是否接受我所提供的救恩。”"
)
j, b2 = find_block(ch, lambda b: (b.get("text") or "").startswith("弃绝的预旨中命定的。"))
body3 = (
    "在接下来的两条中，参加多特大会的教父们将要指出阿米念主义的错误所在。"
    "圣经教导说，一个人是否会信、是否得救首先不是人所能选择的，而是神在其永恒的拣选和"
    "弃绝的预旨中命定的。赐给谁信心，光照谁，更新谁的心思意念，都是神的决定。"
)
sidebar3 = "圣经教导说，一个人是否会信、是否得救首先不是人所能选择的，而是神决定的。"
ch["blocks"][j] = {"type": "p", "text": body3}
ch["blocks"].insert(j + 1, note(sidebar3))
fixes.append("3 p17 restored 接下来的两条 body + sidebar note")

# ========== 4 p108 ==========
ch = ch_by_id("p108")
i7, b7 = find_block(ch, lambda b: (b.get("text") or "").strip() == "《信经》的作者写下这一条是为了捍卫改革宗“有限的救赎”这一教义。")
assert "基督的救赎有限是因为基督之死的价值有限吗" in (ch["blocks"][i7 + 1].get("text") or "")
assert (ch["blocks"][i7 + 2].get("text") or "").strip() == "赎”这一教义的曲解。"
body4 = (
    "《信经》的作者写下这一条是为了捍卫改革宗“有限的救赎”这一教义。"
    "阿米念主义者曲解了这一教义，并诽谤和错误地指控说改革宗是在教导神不能赐给所有人信心，"
    "因为基督的死不足以为所有人的罪付上赎价。他们以此得出结论，说改革宗说到底是在教导特定数目的人不信基督是基督的错。"
    "下面我们来更深入地讨论阿米念主义对改革宗“有限的救赎”这一教义的曲解。"
)
sidebar4 = "基督的救赎有限是因为基督之死的价值有限吗？"
ch["blocks"][i7] = {"type": "p", "text": body4}
ch["blocks"][i7 + 1] = note(sidebar4)
del ch["blocks"][i7 + 2]  # dangling 赎”
# ensure no duplicate short intro remains
assert sum(1 for b in ch["blocks"] if (b.get("text") or "").strip() == "《信经》的作者写下这一条是为了捍卫改革宗“有限的救赎”这一教义。") == 0
fixes.append("4 p108 restored 有限的救赎 body once + sidebar; removed dangling/dup")

# ========== 5 p143 ==========
ch = ch_by_id("p143")
i, b = find_block(ch, lambda b: (b.get("text") or "").startswith("这么说：“然而罪趁着机会"))
# preceding paragraph should keep 罗8:3 and not be repeated inside this one
prev = ch["blocks"][i - 1]
assert "罗 8:3" in (prev.get("text") or "") or "罗8:3" in (prev.get("text") or "")
body5 = (
    "事实上，律法只是使我们知罪——它使我们的罪显明出来，并确证我们有罪，并不能激励我们去顺服，反倒刺激我们更加地不顺服。"
    "对此，保罗是这么说：“然而罪趁着机会，就藉着诫命叫诸般的贪心在我里头发动，因为没有律法，罪是死的。”（罗 7:8）"
    "律法既不催促属血气的人为罪忧伤，也不激励人顺服。保罗说，恰恰相反，律法使属血气的人犯更大的罪，更加地不顺服，"
    "它对人犯罪起到助推作用，就像体操助跳板对体操运动员起到的作用一样。属血气之人的犯罪欲望会被律法唤醒。"
    "藉着律法，罪会变得更加穷凶极恶。保罗在罗马书第 7 章第 5-13 节是这么说的："
)
ch["blocks"][i] = {"type": "p", "text": body5}
# keep sidebars already present as fn; ensure 罗8:3 not inside body5
assert "罗 8:3" not in body5 and "罗8:3" not in body5
# strip duplicated intro from quotation block if present
iq, bq = find_block(ch, lambda b: "那因律法而生的恶欲就在我们肢体中发动" in (b.get("text") or ""))
qt = bq["text"]
if qt.startswith("保罗在罗马书第 7 章第 5-13 节是这么说的："):
    qt = qt[len("保罗在罗马书第 7 章第 5-13 节是这么说的："):]
    bq["type"] = "q"
    bq["text"] = qt if qt.startswith("“") or qt.startswith('"') else "“" + qt
fixes.append("5 p143 restored law body with 对此保罗 / 助跳板; no 罗8:3 repeat; quote cleaned")

# ========== 6 p168 + same-class nearby ==========
ch = ch_by_id("p168")
# Fix block with mashed gospel paragraph
i, b = find_block(ch, lambda b: "即使最没能使选民归信并悔改" in (b.get("text") or "")
                  or ("当教会向人宣讲福音时，圣灵总是同时" in (b.get("text") or "") and "神藉着人的归信" in (b.get("text") or "")))
body6 = (
    "当教会向人宣讲福音时，圣灵总是同时在选民身上做使人重生的工作。"
    "宣讲福音本身并没有什么能力，如果没有圣灵大能的做工，即使最有恩赐的牧师讲道，也不能使任何人归信；"
    "反之，有圣灵大能的做工，即使最没有恩赐的牧师讲道，也能使选民归信并悔改。"
)
sidebar6 = "神藉着人的归信，恢复、重建人因犯罪而丧失的恩赐和能力。"
ch["blocks"][i] = {"type": "p", "text": body6}
ch["blocks"].insert(i + 1, note(sidebar6))
fixes.append("6 p168 restored gospel/Spirit body + sidebar")

# Additional confirmed: mashed paragraphs just above item 6
i10, b10 = find_block(ch, lambda b: "请注意《多特信经》非常强调福音宣讲对归信的重要意义" in (b.get("text") or ""))
assert "神的其他选民必须通过教会的福音宣教工作被领入神的圣约和教会。彻底改变的使人归信的工作" in b10["text"] or "彻底改变的使人归信的工作" in b10["text"]
body10 = (
    "请注意《多特信经》非常强调福音宣讲对归信的重要意义。神首先确保他的选民听到福音。"
    "神的许多选民都出生在神恩典的圣约中，出生在基督的教会里，所以从小就听到圣经的教导。"
    "这绝不是偶然的。在教会中长大的人都不应该这样想或这样说：“我很幸运，生在教会里，否则我就会和不信的邻舍一样了。”"
    "生在圣约中、基督教会里并不是你运气好，而是神对他许多儿女的安排。"
)
sidebar10 = "许多蒙神拣选的人都生在神恩典的圣约中，生在教会里。"
ch["blocks"][i10] = {"type": "p", "text": body10}
# insert sidebar if not already next
if not (ch["blocks"][i10 + 1].get("text") or "").startswith("📝 许多蒙神拣选的人都生在"):
    ch["blocks"].insert(i10 + 1, note(sidebar10))
fixes.append("extra p168 cleaned 请注意福音宣讲 paragraph + sidebar")

i11, b11 = find_block(ch, lambda b: "并不是所有的选民都是生在圣约" in (b.get("text") or "") and "神的其他选民必须通过教" in (b.get("text") or ""))
body11 = "但是，并不是所有的选民都是生在圣约中，生在教会里的，所以神喜悦人向圣约和教会外的人宣讲福音。"
sidebar11 = "神的其他选民必须通过教会的福音宣教工作被领入神的圣约和教会。"
ch["blocks"][i11] = {"type": "p", "text": body11}
# next should continue with 基督呼召 / 他们所生活
nxt = ch["blocks"][i11 + 1]
nt = nxt.get("text") or ""
if nt.startswith("他们所生活的世界中做"):
    nxt["text"] = "基督呼召教会成员在" + nt
elif not nt.startswith("基督呼召教会成员在"):
    # if sidebar was inserted somehow, look further
    pass
if not (ch["blocks"][i11 + 1].get("text") or "").startswith("📝 神的其他选民"):
    # insert after body11, before continuation — but continuation may be next
    # Place sidebar after body; if next is continuation, insert between
    if (ch["blocks"][i11 + 1].get("text") or "").startswith("基督呼召"):
        ch["blocks"].insert(i11 + 1, note(sidebar11))
    else:
        ch["blocks"].insert(i11 + 1, note(sidebar11))
fixes.append("extra p168 cleaned 并非所有选民生在圣约 mash + sidebar")

# ========== 7 p175 ==========
ch = ch_by_id("p175")
i, b = find_block(ch, lambda b: (b.get("text") or "").strip() == "阿米念主义者说，神在人归信一事上所发挥的作用只是劝说。")
j, b2 = find_block(ch, lambda b: (b.get("text") or "").startswith("事上所发挥的作用是一样的"))
body7 = (
    "阿米念主义者说，神在人归信一事上所发挥的作用，从本质上说与撒但在人悖逆一事上所发挥的作用是一样的，他们都只能劝说。"
    + b2["text"][len("事上所发挥的作用是一样的，他们都只能劝说。"):]
)
# b2 after the truncated opening continues with 阿米念主义者承认...
# Actually b2 = "事上所发挥的作用是一样的，他们都只能劝说。阿米念主义者承认..."
# Full body first sentence ends at 他们都只能劝说。 then continues.
cont = b2["text"]
assert cont.startswith("事上所发挥的作用是一样的，他们都只能劝说。")
cont_rest = cont[len("事上所发挥的作用是一样的，他们都只能劝说。"):]
body7 = (
    "阿米念主义者说，神在人归信一事上所发挥的作用，从本质上说与撒但在人悖逆一事上所发挥的作用是一样的，他们都只能劝说。"
    + cont_rest
)
sidebar7 = "阿米念主义者说，神在人归信一事上所发挥的作用只是劝说。"
ch["blocks"][i] = note(sidebar7)
ch["blocks"][j] = {"type": "p", "text": body7}
fixes.append("7 p175 restored 与撒但…一样 body; sidebar as note only")

# ========== 8 p192 ==========
ch = ch_by_id("p192")
i, b = find_block(ch, lambda b: "因为他所拥有的一切，无论是能力还是财物，都是从神领受的。" in (b.get("text") or ""))
assert "以色列人为建圣殿" not in b["text"]
missing8 = (
    "以色列人为建圣殿向神献上礼物时说得对：“因为万物都从你而来，我们把从你而得的献给你。”（代上 29:14）"
    "亚当所能献给神的也都只是从神领受的。一个人将从神得的献给神有什么功德可言呢？"
    "可见即便是伊甸园里的始祖，都不配从神得到任何的好处。"
)
ch["blocks"].insert(i + 1, {"type": "p", "text": missing8})
# next after insert should still lead to 我们的主耶稣也说
k = i + 2
while k < len(ch["blocks"]) and (ch["blocks"][k].get("text") or "").startswith("📝"):
    k += 1
assert "我们的主耶稣也说" in (ch["blocks"][k].get("text") or "")
fixes.append("8 p192 restored 代上29:14 / 不配从神得到任何的好处 paragraph")

# ========== 9 p192 ==========
ch = ch_by_id("p192")
i, b = find_block(ch, lambda b: "任何人有人归信的恩典而指责神" in (b.get("text") or ""))
# rebuild from start of block through quote open, then keep/repair continuation block
prefix_end = "神只把归信的恩典赐给了选民。"
assert "第三、四项第十一条是这样说的" in b["text"]
# Keep everything up to and including 工作。” then proper continuation
marker = "并在他们中间做使其真正归信的工作。”"
idx = b["text"].index(marker) + len(marker)
head = b["text"][:idx]
body9a = (
    head
    + "神只把归信的恩典赐给了选民。任何人都不应该为此而指责神！"
    + "因为正如《多特信经》在第一项第一条中所强调的，“人都在亚当里犯了罪，处在咒诅之下，当受永死。"
)
ch["blocks"][i] = {"type": "p", "text": body9a}
# next block should be the quote continuation — ensure correct
j = i + 1
b2 = ch["blocks"][j]
# expected continuation already mostly correct
assert "因此，即使神定意要任凭全人类陷在罪中" in (b2.get("text") or "")
assert "哪怕只赐给了一个人而赞美他" in (b2.get("text") or "")
# normalize spaces lightly in continuation without rewriting correct text beyond mash fix
b2["text"] = (
    "因此，即使神定意要任凭全人类陷在罪中，处在咒诅之下，并定他们的罪，他也没有对任何人行不义”。"
    "神不欠任何人恩典。所以，我们不应该为神没有赐予所有人归信的恩典而指责神，"
    "而要为神将恩典赐予人，哪怕只赐给了一个人而赞美他！"
)
sidebar9 = "我们不应该为神没有赐予所有人归信的恩典而指责神，而要为神将恩典赐予人，哪怕只赐给了一个人而赞美他！"
ch["blocks"].insert(j + 1, note(sidebar9))
fixes.append("9 p192 restored 归信恩典/第一项第一条 body; sidebar note")

# ========== 10 p163 ==========
ch = ch_by_id("p163")
i, b = find_block(ch, lambda b: "难怪神藉着先知以赛亚说：“素来没有寻找我的，我叫他们找到。”" in (b.get("text") or ""))
# replace truncated ending
old = b["text"]
assert old.rstrip().endswith("我叫他们找到。”") or "我叫他们找到。”" in old
head = old[: old.index("难怪神藉着先知以赛亚说：")]
body10 = (
    head
    + "难怪神藉着先知以赛亚说：“素来没有寻求我的，我把自己向他们显明；"
    + "素来没有寻找我的，我叫他们找到；素来没有求告我名的民，我对他们说：‘我在这里！我在这里！’”（赛 65:1）。"
    + "在人归信的事上，首先采取行动的一定是神。"
)
# also keep short margin quote if useful
sidebar10a = "“素来没有寻找我的，我叫他们找到。”"
ch["blocks"][i] = {"type": "p", "text": body10}
# ensure next still 人已经全然败坏了
assert (ch["blocks"][i + 1].get("text") or "").startswith("人已经全然败坏了")
if not any((b.get("text") or "").startswith("📝 “素来没有寻找我的") for b in ch["blocks"][i:i+3]):
    ch["blocks"].insert(i + 1, note(sidebar10a))
fixes.append("10 p163 restored full 赛65:1 quotation + 首先采取行动的一定是神")

# ========== 11 p135 ==========
ch = ch_by_id("p135")
i18, b18 = find_block(ch, lambda b: (b.get("text") or "").startswith("在前面两条中，我们已经阐述了阿米念主义者如何看待亚当犯罪对人类造成的影响。"))
# Current bad sequence: 18, premature 基于这一点 short, sidebar, mid-sentence 如果有人指点, 通过查考, fuller 基于这一点
body11 = (
    "他们因此得出结论：如果有人告诉一个人何为良善，这个人就会选择行善："
    "他能饥渴慕义，也能迫切渴望遵行神的旨意。另外，如果有人指点他什么是善、什么是恶，"
    "那么他就能抵挡恶、选择善，就会为罪忧伤痛悔。如果向他解释了什么是恶，他就能痛恨罪。"
)
# Remove premature short conclusion if it is the next block
nxt = ch["blocks"][i18 + 1]
if (nxt.get("text") or "").startswith("基于这一点，《多特信经》作者得出结论：堕落之人不能行出任何善事来拯救自己。") and "属血气的人能做出" not in (nxt.get("text") or ""):
    del ch["blocks"][i18 + 1]
# Remove orphan mid-sentence block
for k, blk in list(enumerate(ch["blocks"])):
    t = blk.get("text") or ""
    if t.startswith("如果有人指点他什么是善、什么是恶，那么他就能抵挡恶"):
        del ch["blocks"][k]
        break
# Insert restored body after 18
# re-find i18
i18, b18 = find_block(ch, lambda b: (b.get("text") or "").startswith("在前面两条中，我们已经阐述了阿米念主义者如何看待亚当犯罪对人类造成的影响。"))
ch["blocks"].insert(i18 + 1, {"type": "p", "text": body11})
# ensure sidebar still present nearby
if not any("阿米念主义者教导说，堕落之人仍然能够行善" in (b.get("text") or "") for b in ch["blocks"][i18:i18+6]):
    ch["blocks"].insert(i18 + 2, note("阿米念主义者教导说，堕落之人仍然能够行善，如悔改、归信，以拯救自己。"))
# Clean later 基于这一点 if it mashed sidebar "圣经教导说"
for blk in ch["blocks"]:
    t = blk.get("text") or ""
    if t.startswith("基于这一点，《多特信经》作者得出结论：圣经教导说，堕落之人不能行出任何善事以拯救自己。"):
        blk["text"] = t.replace(
            "基于这一点，《多特信经》作者得出结论：圣经教导说，堕落之人不能行出任何善事以拯救自己。",
            "基于这一点，《多特信经》作者得出结论：堕落之人不能行出任何善事来拯救自己。",
            1,
        )
        # add sidebar note after this block if missing
        # find index
        bi = ch["blocks"].index(blk)
        if not any("圣经教导说，堕落之人不能行出任何善事以拯救自己" in (x.get("text") or "") for x in ch["blocks"][bi:bi+3] if x is not blk):
            ch["blocks"].insert(bi + 1, note("圣经教导说，堕落之人不能行出任何善事以拯救自己。"))
        break
fixes.append("11 p135 restored 他们因此得出结论 paragraph; removed mid-sentence orphan; cleaned 基于这一点")

# ========== 12 p139 ==========
ch = ch_by_id("p139")
i, b = find_block(ch, lambda b: (b.get("text") or "").startswith("全然败坏并不意味着人完全不认识神、完全不知道神的旨意。神的永能和神性藉着所造之物是明明可知的"))
body12 = (
    "在前面几条中，我们讨论了人的全然败坏。人因为堕落犯罪而使“自己的悟性有了盲区、可怕的昏昧、虚妄的思想以及判断上的错谬”。"
    "但是，人悟性的全然败坏并不是说他完全不认识神，完全不知道神的旨意。"
    "神的永能和神性藉着所造之物是明明可知的，所以即便是堕落之人也知道有一位神，也能在一定程度上区分是非曲直。"
)
sidebar12 = "全然败坏并不意味着人完全不认识神、完全不知道神的旨意。"
ch["blocks"][i] = {"type": "p", "text": body12}
ch["blocks"].insert(i + 1, note(sidebar12))
fixes.append("12 p139 restored 在前面几条中… body + sidebar")

# ========== 13 p218 ==========
ch = ch_by_id("p218")
i, b = find_block(ch, lambda b: "信徒能持守信仰，不是因为人对神忠心不变，而是因为神信实不变。" in (b.get("text") or ""))
assert "耶和“我虽" in b["text"]
body13 = (
    "可见，信徒能持守信仰并不在于他对神有多忠心，而在于神是信实的神。"
    "当《多特信经》的作者谈到神的信实时，他们是在说，神应许保守属他的人永远不离开救恩，他就照着自己的应许行。"
    "圣经常常谈到神的这一应许。我们来看一些相关经文："
)
sidebar13 = "信徒能持守信仰，不是因为人对神忠心不变，而是因为神信实不变。"
ch["blocks"][i] = {"type": "p", "text": body13}
# next starts 照着自己的应许行 — remove/replace that broken remnant
j = i + 1
nt = ch["blocks"][j].get("text") or ""
if nt.startswith("照着自己的应许行。"):
    # the rest may be "圣经常常谈到...诗篇 37..." — already included in body13; if it has scripture label keep as label-only
    rest = nt[len("照着自己的应许行。圣经常常谈到神的这一应许。我们来看一些相关经文："):] if "我们来看一些相关经文：" in nt else ""
    if rest.strip().startswith("诗篇"):
        ch["blocks"][j] = {"type": "p", "text": rest.strip()}
    else:
        del ch["blocks"][j]
ch["blocks"].insert(i + 1, note(sidebar13))
fixes.append("13 p218 restored 可见信徒能持守信仰… body; unmashed quotes follow; sidebar note")

# ========== 14 p228 ==========
ch = ch_by_id("p228")
i, b = find_block(ch, lambda b: (b.get("text") or "").startswith("这时，妻子拿着饮料回来了。她看见女儿掉进水里"))
# next two are mashed
assert "神保守属他的人意味着真信徒不可能犯罪吗" in (ch["blocks"][i + 1].get("text") or "")
assert "照说的去做，否则女儿不会掉到游泳池。" in (ch["blocks"][i + 2].get("text") or "")
body14 = (
    "“你说你会看顾好女儿的！怎么还让她掉到水里了呢？”"
    "在她看来，丈夫没有照说的去做，否则女儿不会掉到游泳池。"
)
sidebar14 = "神保守属他的人意味着真信徒不可能犯罪吗？"
ch["blocks"][i + 1] = {"type": "p", "text": body14}
ch["blocks"][i + 2] = note(sidebar14)
# ensure no 第五项教义 running header remains there
assert "第五项教义" not in body14
fixes.append("14 p228 restored wife quotation; removed header/dup; sidebar note")

# ========== 15 p232 ==========
ch = ch_by_id("p232")
i, b = find_block(ch, lambda b: "信徒也不会永远停止操练信心。" in (b.get("text") or "") and "他们备受折磨的良心会得医治" not in (b.get("text") or ""))
assert b["text"].rstrip().endswith("信徒也不会永远停止操练信心。")
b["text"] = b["text"].rstrip() + "他们备受折磨的良心会得医治，他们也将重新感受到神的恩宠。"
fixes.append("15 p232 appended 良心会得医治 / 重新感受到神的恩宠")

# ========== 16 p236 ==========
ch = ch_by_id("p236")
i, b = find_block(ch, lambda b: "惟独说话干犯圣灵的， 亵渎圣灵就是内心刚硬，否" in (b.get("text") or "")
                  or ("惟独说话干犯圣灵的" in (b.get("text") or "") and "亵渎圣灵就是内心刚硬" in (b.get("text") or "")))
# restore clean Matthew quotation portion inside the paragraph
t = b["text"]
# Replace mashed quotation ending
old_mash = "惟独说话干犯圣灵的， 亵渎圣灵就是内心刚硬，否 今世、来世总不得赦免。”认圣灵的善工。"
new_clean = "惟独说话干犯圣灵的，今世、来世总不得赦免。”"
if old_mash not in t:
    # try flexible
    import re
    t2, n = re.subn(
        r"惟独说话干犯圣灵的，\s*亵渎圣灵就是内心刚硬，否\s*今世、来世总不得赦免。”认圣灵的善工。",
        "惟独说话干犯圣灵的，今世、来世总不得赦免。”",
        t,
        count=1,
    )
    assert n == 1, t[:200]
    t = t2
else:
    t = t.replace(old_mash, new_clean, 1)
b["text"] = t
sidebar16 = "亵渎圣灵就是内心刚硬，否认圣灵的善工。"
# insert sidebar after this block if absent
if not any("亵渎圣灵就是内心刚硬" in (x.get("text") or "") for x in ch["blocks"][i:i+3] if x is not b):
    ch["blocks"].insert(i + 1, note(sidebar16))
# restore next paragraph opening
j, b2 = find_block(ch, lambda b: (b.get("text") or "").startswith("以至于死的罪，也不允许他们犯下亵渎圣灵的罪"))
b2["text"] = (
    "《多特信经》的作者声明，神不允许属他的人深陷罪中，以至他们犯下"
    + b2["text"]
)
fixes.append("16 p236 cleaned Mt12 quote; restored 作者声明 opening; sidebar note")

# ========== 17 p236 ==========
ch = ch_by_id("p236")
i43, b43 = find_block(ch, lambda b: "《多特信经》的作者通过比较“暂时性的信”与“真信心”之间三方面的不同" in (b.get("text") or ""))
missing17 = (
    "信了一段时间就不信了的人显然没有重生，没有得到神赐给归信之人的“肉心”（参见结 11:19；36:26）。"
    "他们的心可以被比作“土浅石头地”。真信徒的心是“好土”，神亲自预备“好土”接受福音的种子。"
)
# insert if missing
if not any("信了一段时间就不信了的人显然没有重生" in (b.get("text") or "") for b in ch["blocks"]):
    ch["blocks"].insert(i43 + 1, {"type": "p", "text": missing17})
# merge split surface-faith paragraph
i44, b44 = find_block(ch, lambda b: "信了一段时间就不信了的人的“信心”是表面的。" in (b.get("text") or "") and "从来都不曾有真信心。" in (b.get("text") or ""))
i45, b45 = find_block(ch, lambda b: (b.get("text") or "").startswith("或为自己的罪真心痛悔"))
body17 = (
    "信了一段时间就不信了的人的“信心”是表面的。他们不像真信徒那样听到福音就觉得“扎心”（参见徒 2:37；7:54），"
    "或为自己的罪真心痛悔；他们对神也没有真挚的爱。他们无疑体验过各种情感，但是这些情感都是表面的，并不是从重生之人的心灵深处发出的。"
)
sidebar17 = "从来都不曾有真信心。"
# also keep broader sidebar if present earlier: 暂时性的信心不是真信心 / 信了一段时间后不信了的人从来都不曾有真信心
ch["blocks"][i44] = {"type": "p", "text": body17}
del ch["blocks"][i45 if i45 > i44 else i44]  # delete the orphan; re-find carefully
# re-find and delete orphan if still present
for k, blk in list(enumerate(ch["blocks"])):
    if (blk.get("text") or "").startswith("或为自己的罪真心痛悔"):
        del ch["blocks"][k]
        break
# sidebar
i44, b44 = find_block(ch, lambda b: (b.get("text") or "").startswith("信了一段时间就不信了的人的“信心”是表面的。"))
if not any("从来都不曾有真信心" in (x.get("text") or "") for x in ch["blocks"][i44:i44+3]):
    ch["blocks"].insert(i44 + 1, note("信了一段时间后不信了的人从来都不曾有真信心。"))
fixes.append("17 p236 inserted 显然没有重生 paragraph; rejoined surface-faith sentence; sidebar note")

# ========== 18 p249 ==========
ch = ch_by_id("p249")
i, b = find_block(ch, lambda b: b.get("type") == "h" and "父“按其旨意发出的呼召不会撤回”" in (b.get("text") or ""))
quote18 = (
    "《多特信经》的作者引用了保罗在罗马书第 8 章第 28 节所说的话："
    "“我们晓得万事都互相效力，叫爱神的人得益处，就是按他旨意被召的人。”"
)
# insert after heading if missing
if not any("我们晓得万事都互相效力" in (x.get("text") or "") for x in ch["blocks"][i:i+4]):
    ch["blocks"].insert(i + 1, {"type": "p", "text": quote18})
fixes.append("18 p249 restored 罗8:28 quotation after third-reason heading")

# ========== 19 p269 ==========
ch = ch_by_id("p269")
i, b = find_block(ch, lambda b: "就会遵守他的命令吗（参见约 14:15；约 15:14）？" in (b.get("text") or ""))
missing19 = "正因为自己犯罪，神的儿女并不总能感觉到自己对蒙保守和持守信仰有确信，也不肯定自己有确信。"
if not any("正因为自己犯罪，神的儿女并不总能感觉到" in (x.get("text") or "") for x in ch["blocks"]):
    ch["blocks"].insert(i + 1, {"type": "p", "text": missing19})
# next should be second reason
j = i + 2
# skip notes
while j < len(ch["blocks"]) and (ch["blocks"][j].get("text") or "").startswith("📝"):
    j += 1
assert "第二个原因" in (ch["blocks"][j].get("text") or "") or "新人还没有完全地活出来" in (ch["blocks"][j].get("text") or "")
fixes.append("19 p269 restored 正因为自己犯罪…有确信 paragraph")

# ========== 20 p286 ==========
ch = ch_by_id("p286")
i, b = find_block(ch, lambda b: (b.get("text") or "").rstrip().endswith("这两种人都滥用了神保守信徒的教义。")
                  or ((b.get("text") or "").endswith("这两种人都滥用了神保守信徒的教义。") ))
# may end exactly that way without continuation
t = b["text"]
if "不勤于遵守神的命令" not in t:
    # replace ending phrase with full continuation (source uses 这一教义)
    if t.endswith("这两种人都滥用了神保守信徒的教义。"):
        b["text"] = (
            t[: -len("这两种人都滥用了神保守信徒的教义。")]
            + "这两种人都滥用了神保守信徒这一教义，因为他们“不勤于遵守神的命令”，也让他们“误认为自己进了保险箱”。"
            + "他们以为有了神保守信徒的可靠应许，自己就不需追求公义和圣洁了，因此就不在意、忽视敬虔了。"
        )
    else:
        raise AssertionError("unexpected ending: " + t[-40:])
assert "137" not in b["text"]
fixes.append("20 p286 restored 不勤于遵守神的命令 continuation; no fn 137")

# ========== 21 p279 ==========
ch = ch_by_id("p279")
i, b = find_block(ch, lambda b: "两个原没有什么比一次次悖逆神更" in (b.get("text") or ""))
body21 = (
    "《多特信经》的这一条给出了两个原因。首先，“通过行在其间，他们不会对自己蒙保守持守信仰这一点失去信心”。"
)
# next block already has 这么说是因为...
assert (ch["blocks"][i + 1].get("text") or "").startswith("这么说是因为没有什么比一次又一次悖逆神")
ch["blocks"][i] = {"type": "p", "text": body21}
ch["blocks"].insert(i + 1, note("没有什么比一次次悖逆神更会让人怀疑神的保守了。"))
fixes.append("21 p279 restored two-reasons body; sidebar note; kept 这么说是因为 continuation")

# ========== 22 hist ==========
ch = ch_by_id("hist")
i, b = find_block(ch, lambda b: "这些委员会都从 1 月 17 日一直工作到 3 月 6 日。" in (b.get("text") or ""))
t = b["text"]
marker = "这些委员会都从 1 月 17 日一直工作到 3 月 6 日。"
assert marker in t
head, tail = t.split(marker, 1)
head = head + marker
tail = tail.lstrip()
assert tail.startswith("从 3 月 6 日到 3 月 21 日")
# footnote 10 should currently be next
assert ch["blocks"][i + 1].get("type") == "fn"
assert "大会书面写下了阿米念主义者的观点" in (ch["blocks"][i + 1].get("text") or "")
ch["blocks"][i] = {"type": "p", "text": head}
# keep fn as-is at i+1
# insert continuation after fn
ch["blocks"].insert(i + 2, {"type": "p", "text": tail})
fixes.append("22 hist split after 3月6日; footnote 10 immediately after; continue 从3月6日…")

# ========== persist ==========
(vdir / "dort.json").write_text(json.dumps(dort, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("\nFIXES:")
for f in fixes:
    print(" -", f)
print("suffix", suffix)
print("done")
