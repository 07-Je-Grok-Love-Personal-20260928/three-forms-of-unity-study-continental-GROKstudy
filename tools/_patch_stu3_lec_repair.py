#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Lecture-text repair: confirmed items 1-7 + source-confirmed same-class damage.
Does NOT commit/tag/deploy. Does not touch /workspace/pdfin.
"""
from pathlib import Path
import json, shutil, re, time

site = Path("/workspace/three-forms-of-unity-study-continental-20261017")
lec = Path("/workspace/lec103")
vdir = site / "data/lec-verbatim"
ts = time.strftime("%H%M%S")
for name in ("dort", "hc", "bc"):
    src = vdir / f"{name}.json"
    bak = vdir / f"{name}.json.bak-stu3-{ts}"
    shutil.copy2(src, bak)
    print(f"backed up {bak.name}")

bc = json.loads((vdir / "bc.json").read_text(encoding="utf-8"))
dort = json.loads((vdir / "dort.json").read_text(encoding="utf-8"))
hc = json.loads((vdir / "hc.json").read_text(encoding="utf-8"))

def ch_by_id(book, cid):
    for ch in book["chapters"]:
        if ch["id"] == cid:
            return ch
    raise KeyError(cid)

def find_block(ch, pred):
    for i, b in enumerate(ch["blocks"]):
        if pred(b):
            return i, b
    raise KeyError("block not found")

fixes = []

# ========== Item 1: bc p11 辜负 / 神是全能的 ==========
ch = ch_by_id(bc, "p11")
i, b = find_block(ch, lambda b: "我们要辜负了我们吗" in (b.get("text") or ""))
old = b["text"]
b["text"] = old.replace(
    "我们要辜负了我们吗？别忘了你的神是谁！",
    "我们要向这样一位伟大的神抱怨，说他辜负了我们吗？别忘了你的神是谁！",
)
assert "我们要向这样一位伟大的神抱怨，说他辜负了我们吗" in b["text"]
# Remove erroneous h "神是全能的" that duplicates the section head and splits the next para
j, hb = find_block(ch, lambda b: b.get("type") == "h" and (b.get("text") or "").strip() == "神是全能的")
# There may be the legitimate section heading earlier; find the one immediately before "尽管如此"
j = None
for k, blk in enumerate(ch["blocks"]):
    if blk.get("type") == "h" and (blk.get("text") or "").strip() == "神是全能的":
        nxt = ch["blocks"][k + 1] if k + 1 < len(ch["blocks"]) else {}
        if (nxt.get("text") or "").startswith("尽管如此"):
            j = k
            break
assert j is not None, "erroneous 神是全能的 heading not found"
nxt = ch["blocks"][j + 1]
assert nxt.get("type") == "p" and (nxt.get("text") or "").startswith("尽管如此")
nxt["text"] = "神是全能的。" + nxt["text"]
del ch["blocks"][j]
fixes.append("1 bc-p11 restored 辜负 clause + paragraph 神是全能的。尽管如此")

# ========== Item 2: bc p59 Yahweh ==========
ch = ch_by_id(bc, "p59")
i, b = find_block(ch, lambda b: "后Yahweh" in (b.get("text") or ""))
b["text"] = b["text"].replace("后Yahweh", "后者在希伯来原文中是 Yahweh")
assert "后者在希伯来原文中是 Yahweh" in b["text"]
fixes.append("2 bc-p59 restored 后者在希伯来原文中是")

# ========== Item 3: bc p154 missing paragraph ==========
ch = ch_by_id(bc, "p154")
i, b = find_block(ch, lambda b: "这种区分方法的圣经依据不足" in (b.get("text") or ""))
# insert missing paragraph after this block, before heading 加入教会是信徒的责任
missing = (
    "如果我们不受这种理论的牵制，那么我们就能从信条中读出它所要表明的意思，"
    "并与德布利一同重述神在圣经中关于加入教会是信徒的责任这方面的启示。"
)
# ensure not already present
assert not any(missing[:20] in (x.get("text") or "") for x in ch["blocks"])
ch["blocks"].insert(i + 1, {"type": "p", "text": missing})
# next should still be the heading
assert ch["blocks"][i + 2].get("type") == "h"
assert "加入教会是信徒的责任" in (ch["blocks"][i + 2].get("text") or "")
fixes.append("3 bc-p154 restored missing paragraph before 加入教会是信徒的责任")

# ========== Item 4+5 (+ same-class block20): dort p203 ==========
ch = ch_by_id(dort, "p203")

# Item 4: replace corrupted blocks 6-8 area
i6, b6 = find_block(ch, lambda b: (b.get("text") or "").startswith("除了藉着福音的宣讲，神还用其他方法生发新的属灵生命吗？“藉"))
assert ch["blocks"][i6 + 1].get("text", "").strip() == "吗？"
assert "这里问的是，神是否。" in (ch["blocks"][i6 + 2].get("text") or "")

body_spiritual = (
    "人属灵生命的形成也是神的工作。神藉着福音的宣讲在人里面生发新的属灵生命，"
    "在这一点上，阿米念主义和改革宗并没有分歧。问题是，神难道必须使用这一“方法”"
    "来生发新的属灵生命吗？前面提到肉身生命的形成有例外，那么属灵生命的形成有例外吗？"
    "除了藉着福音的宣讲，神还用其他方法生发新的属灵生命吗？"
)
sidebar_q = "📝 除了藉着福音的宣讲，神还用其他方法生发新的属灵生命吗？"
note_para = (
    "请特别注意这个问题问的是什么。这里问的不是神有没有这个能力用其他方法生发新的属灵生命"
    "——我想对于这一点，没有一个基督徒会给出否定的回答；这里问的是，神是否用其他方法生发新的属灵生命。"
)

ch["blocks"][i6] = {"type": "p", "text": body_spiritual}
ch["blocks"][i6 + 1] = {"type": "p", "text": sidebar_q}
ch["blocks"][i6 + 2] = {"type": "p", "text": note_para}
fixes.append("4 dort-p203 restored spiritual-life body + sidebar + truncated 神是否…")

# Item 5: Arminius quote / Romans split / 真道生100 / footnotes 98-100
# Find the broken q ending with 罗马书第10章第
iq, bq = find_block(ch, lambda b: b.get("type") == "q" and (b.get("text") or "").rstrip().endswith("罗马书第10章第"))
arm_end = "又有什么错可言呢？”"
full_q = bq["text"]
assert arm_end in full_q
# Split at end of Arminius quote
arm_idx = full_q.index(arm_end) + len(arm_end)
arm_q = full_q[:arm_idx]
# Body from after Arminius through Romans — rebuild cleanly from source order
body_scripture = (
    "圣经没有给我们不藉着福音宣讲就使人归信的例子，阿米念本人也承认这一点。"
    "恰恰相反，圣经让我们看到神藉着福音宣讲使人得重生。我们来看一些相关经文。"
    "哥林多前书第 1 章第 21 节说：“……神就乐意用人所当作愚拙的道理拯救那些信的人……”"
    "罗马书第10章第14 节和第 17 节说：“然而人未曾信他，怎能求他呢？未曾听见他，怎能信他呢？"
    "没有传道的，怎能听见呢？……可见信道是从听道来的，听道是从基督的话来的。”"
    "说得最清楚的是彼得和雅各。"
)
# Next block should be the 📝 14 节... — delete it after rejoining
assert ch["blocks"][iq + 1].get("text", "").startswith("📝 14 节和第 17 节说")
ch["blocks"][iq] = {"type": "q", "text": arm_q}
ch["blocks"][iq + 1] = {"type": "p", "text": body_scripture}
fixes.append("5a dort-p203 rejoined Romans scripture into body; split Arminius quote")

# 真道生100了
ip, bp = find_block(ch, lambda b: "用真道生100了我们" in (b.get("text") or ""))
bp["text"] = bp["text"].replace("用真道生100了我们", "用真道生了我们")
fixes.append("5b dort-p203 真道生了我们 (footnote 100 out of word)")

# footnote 98 + Vol 2）
i98, b98 = find_block(ch, lambda b: (b.get("text") or "").startswith("98. 雅各·阿米念") and "The Works of James Arminius" in (b.get("text") or ""))
assert ch["blocks"][i98 + 1].get("text", "").strip() == "Vol 2）"
# Source: 雅各·阿米念（James Arminius）,《雅各·阿米念文集》第 2 卷（The Works of James Arminius,
#      ，由雅各·尼克斯(James Nichols)翻译，Baker 出版社,1986 年，第 21-22 页。
# Vol 2）
# Rejoin Vol 2） into title; restore 第 21-22 页
b98["type"] = "li"
b98["text"] = (
    "98. 雅各·阿米念（James Arminius）,《雅各·阿米念文集》第 2 卷"
    "（The Works of James Arminius, Vol 2），由雅各·尼克斯(James Nichols)翻译，"
    "Baker 出版社,1986 年，第 21-22 页。"
)
del ch["blocks"][i98 + 1]
fixes.append("5c dort-p203 footnote 98 rejoined Vol 2） + 第 21-22 页")

# After deleting Vol2 block, indices shift: old i98+2 was q "若有人说：", i98+3 was li 99
# Re-find
i99q, b99q = find_block(ch, lambda b: b.get("type") == "q" and (b.get("text") or "").strip() == "“若有人说：")
i99, b99 = find_block(ch, lambda b: (b.get("text") or "").startswith("99. ‘某件事确定无疑地成就在很多人的身上。’"))
assert i99 == i99q + 1
# Rejoin quotation with footnote 99
joined99 = "99. “若有人说：" + b99["text"][len("99. "):]
# b99 currently starts with 99. ‘某件事 — after 若有人说： the source continues with ‘某件事
# So: 99. “若有人说：‘某件事...
b99["type"] = "li"
b99["text"] = "99. “若有人说：" + b99["text"][len("99. "):]
del ch["blocks"][i99q]
fixes.append("5d dort-p203 footnote 99 rejoined opening quotation")

# footnote 100 content currently type q without number
i100, b100 = find_block(ch, lambda b: (b.get("text") or "").startswith("“生”这个字在希腊文原文中的字面意义"))
b100["type"] = "li"
b100["text"] = "100. " + b100["text"]
fixes.append("5e dort-p203 footnote 100 as list footnote, not quote")

# Same-class: block with interleaved margin in 属灵生命也需要按时得到喂养
i20, b20 = find_block(ch, lambda b: "其实，这各书第1章第15节的希腊语原文。属灵生命也需要按时得到喂养" in (b.get("text") or "")
                      or ((b.get("text") or "").startswith("其实，这各书") and "属灵生命也需要按时得到喂养" in (b.get("text") or "")))
body20 = (
    "属灵生命也需要按时得到喂养。属灵的食物首先包括福音的宣讲——神的话语是属灵的粮食。"
    "神也用其他方法来滋养我们的属灵生命、坚固我们的信心，这些方法包括圣礼（即洗礼和圣餐）和教会纪律。"
    "正因为我们的属灵生命需要持续不断的喂养，所以使徒们不但向听众教导神的恩典，领他们信主，"
    "也劝诫众信徒继续使用神施恩典的这些方法，即宣讲福音、圣礼和教会纪律。"
)
sidebar20 = "📝 重生的开始和成圣的过程都需要福音的宣讲。"
b20["text"] = body20
ch["blocks"].insert(i20 + 1, {"type": "p", "text": sidebar20})
fixes.append("extra dort-p203 fixed margin-interleave in 属灵生命喂养 paragraph + sidebar")

# Remove stray page-header heading 第三、四项教义 if it sits between footnote 100 and 属灵生命喂养
# (freq header; source page running head). Only remove if immediately before the feeding paragraph.
for k, blk in enumerate(ch["blocks"]):
    if blk.get("type") == "h" and (blk.get("text") or "").strip() == "第三、四项教义":
        nxt = ch["blocks"][k + 1] if k + 1 < len(ch["blocks"]) else {}
        if (nxt.get("text") or "").startswith("属灵生命也需要按时得到喂养"):
            del ch["blocks"][k]
            fixes.append("extra dort-p203 removed running-header 第三、四项教义 before feeding para")
            break

# ========== Item 6: rejoin 为什么？ tails ==========
rejoins = [
    (bc, "p174", "牧师是长老会的“老板”吗"),
    (dort, "p151", "我们应该以什么态度来对待我们已经听到福音这件事"),
    (dort, "p228", "根据阿米念主义的观点，信徒会犯严重的罪"),
    (hc, "lec三十一", "都无法带给他们所寻找的"),
    (hc, "lec四十一", "没有什么器具比我们的舌头更危险"),
]
for book, cid, needle in rejoins:
    ch = ch_by_id(book, cid)
    # Prefer the question block that is immediately followed by standalone 为什么？
    i = None
    for k, blk in enumerate(ch["blocks"]):
        if needle not in (blk.get("text") or ""):
            continue
        nxt = ch["blocks"][k + 1] if k + 1 < len(ch["blocks"]) else {}
        if (nxt.get("text") or "").strip() in ("为什么？", "为什么?"):
            i = k
            break
    assert i is not None, (cid, needle)
    prev = ch["blocks"][i]
    pt = (prev.get("text") or "").rstrip()
    if not pt.endswith("为什么？"):
        prev["text"] = pt + "为什么？"
    del ch["blocks"][i + 1]
    fixes.append(f"6 rejoin 为什么？ after {cid} / {needle[:20]}")

# ========== Item 7: HC 参考资料 split ==========
hc_src_lines = (lec / "hc-11-full.txt").read_text(encoding="utf-8").splitlines()

def parse_ref_blocks(lines):
    """Return list of (heading_line_idx0, list_of_entry_strings) from source."""
    out = []
    for i, l in enumerate(lines):
        if l.strip() != "参考资料":
            continue
        entries = []
        j = i + 1
        blanks = 0
        buf = None
        while j < len(lines) and blanks < 3:
            s = lines[j].rstrip()
            raw = s.strip()
            if not raw:
                blanks += 1
                j += 1
                continue
            if re.match(r"^\d+$", raw) or "版权所有" in raw or "未经许可" in raw:
                break
            if raw.startswith("请在使用本课资料时"):
                break
            if raw in ("问答题", "讨论题", "深入思考题") or re.match(r"^主日\s*\d+", raw):
                break
            blanks = 0
            # continuation of previous entry? (starts lowercase, or short wrap like Publications / from this / 1953.)
            cont = False
            if buf is not None:
                if raw[0].islower() or raw.startswith(("Publications", "from this", "1953.")):
                    cont = True
                # indented continuation in source often has leading spaces already stripped
                if lines[j].startswith("   ") and not re.match(r"^[A-Z(]", raw):
                    cont = True
                # Holwerda wrap already handled as new entry when starts with (
            if cont:
                buf = buf + " " + raw
            else:
                if buf is not None:
                    entries.append(buf)
                buf = raw
            j += 1
            if len(entries) > 20:
                break
        if buf is not None:
            entries.append(buf)
        # drop copyright-ish trailing
        entries = [e for e in entries if not e.startswith("请在使用")]
        out.append((i, entries))
    return out

ref_src = parse_ref_blocks(hc_src_lines)
print(f"parsed {len(ref_src)} 参考资料 blocks from source")

# Map each HC chapter that has 参考资料 heading to source block by order
hc_ref_chapters = []
for ch in hc["chapters"]:
    for bi, b in enumerate(ch["blocks"]):
        if b.get("type") == "h" and (b.get("text") or "").strip() == "参考资料":
            hc_ref_chapters.append((ch, bi))
            break

print(f"hc chapters with 参考资料: {len(hc_ref_chapters)}")
# Align by order — counts should match
if len(hc_ref_chapters) != len(ref_src):
    print(f"WARNING count mismatch json={len(hc_ref_chapters)} src={len(ref_src)}")

n_ref_fixed = 0
for (ch, bi), (src_i, entries) in zip(hc_ref_chapters, ref_src):
    # Collect existing blocks after heading until next h or end-ish
    old_idxs = []
    k = bi + 1
    while k < len(ch["blocks"]):
        bt = ch["blocks"][k]
        tt = (bt.get("text") or "").strip()
        if bt.get("type") == "h":
            break
        if tt.startswith("出处"):
            break
        old_idxs.append(k)
        k += 1
        if len(old_idxs) > 15:
            break
    old_texts = [(ch["blocks"][x].get("text") or "") for x in old_idxs]
    # Skip if already correctly split (same count and each entry appears)
    if len(old_idxs) == len(entries) and all(
        any(e[: min(40, len(e))] in ot for ot in old_texts) for e in entries
    ):
        continue
    # Replace old blocks with one p per entry
    # Delete from end to start
    for x in reversed(old_idxs):
        del ch["blocks"][x]
    for offset, e in enumerate(entries):
        ch["blocks"].insert(bi + 1 + offset, {"type": "p", "text": e})
    n_ref_fixed += 1
    fixes.append(f"7 hc {ch['id']} 参考资料 -> {len(entries)} lines (src L{src_i+1})")

fixes.append(f"7 total 参考资料 chapters rewritten: {n_ref_fixed}")

# ========== persist ==========
(vdir / "bc.json").write_text(json.dumps(bc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(vdir / "dort.json").write_text(json.dumps(dort, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(vdir / "hc.json").write_text(json.dumps(hc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("\nFIXES:")
for f in fixes:
    print(" -", f)
print("done")
