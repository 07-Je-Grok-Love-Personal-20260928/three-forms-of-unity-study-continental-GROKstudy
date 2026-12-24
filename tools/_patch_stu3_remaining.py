#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path
import json, shutil, re, time

site = Path("/workspace/three-forms-of-unity-study-continental-20261017")
vdir = site / "data/lec-verbatim"
ts = time.strftime("%H%M%S")
for name in ("dort", "hc", "bc"):
    src = vdir / f"{name}.json"
    bak = vdir / f"{name}.json.bak-stu3-{ts}"
    shutil.copy2(src, bak)
    print(f"backed up {bak.name}")

dort = json.loads((vdir / "dort.json").read_text(encoding="utf-8"))
hc = json.loads((vdir / "hc.json").read_text(encoding="utf-8"))
bc = json.loads((vdir / "bc.json").read_text(encoding="utf-8"))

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

# ---- Item 1 ----
ch = ch_by_id(dort, "p175")
i, b = find_block(ch, lambda b: "这是圣经特别强调的（约翰福音3:3）" in (b.get("text") or ""))
b["text"] = "归信就是重生，是成为新造的人，是从死里复活。选民归信完全是神在我们里面做工，其间根本没有我们的参与，这是圣经特别强调的。"
ch["blocks"].insert(i + 1, {"type": "fn", "text": "约翰福音 3:3；哥林多后书 4:6，5:17"})
fixes.append("1 ok")

# ---- Item 2 ----
ch = ch_by_id(dort, "p53")
i, b = find_block(ch, lambda b: "饥渴慕义等等（马太福音" in (b.get("text") or ""))
b["text"] = (
    "然而，选民不是通过好奇地窥探神隐秘之事，而是通过对自身的观察才有这样的确信的。"
    "他们在属灵的、圣洁的喜乐中，从自己身上看到圣经所指的、由蒙拣选而生的经久不衰的果子，"
    "如基督里的真信心、对神孩童般的敬畏、真心为罪忧伤、饥渴慕义等等。"
)
ch["blocks"].insert(i + 1, {"type": "fn", "text": "申命记 29:29；哥林多前书 2:10-11；哥林多后书 13:5，7:10；马太福音 5:6"})
fixes.append("2 ok")

# ---- Item 3 ----
ch = ch_by_id(dort, "p89")
i, b = find_block(ch, lambda b: "从而替我们满足了神的公义（约翰福音" in (b.get("text") or ""))
b["text"] = (
    "虽然我们自己不能满足神的公义，也不能救自己脱离神的忿怒，但是，神以他无限的仁慈，"
    "赐下他的独生爱子作我们的中保，使他为我们、又替我们成为罪和在十字架上的咒诅，从而替我们满足了神的公义。"
)
ch["blocks"].insert(i + 1, {"type": "fn", "text": "约翰福音 3:16；罗马书 5:8；哥林多后书 5:21；加拉太书 3:13"})
fixes.append("3 ok")

# ---- Item 4 ----
ch = ch_by_id(dort, "p198")
i, b = find_block(ch, lambda b: "乐意以他的大能使人降服（以弗所书2:1）" in (b.get("text") or ""))
b["text"] = (
    "堕落后的人还是人，并没有失去人的悟性和意志；蔓延到全人类的罪也没有夺去我们的人性，而是把堕落和灵性的死亡带给了人。"
    "相应地，当神赐予人重生的恩典时，他没有把人当作毫无意识的木头或石头对待，也没有夺走人的意志与特性，更没有粗暴地压制人的意志，"
    "而是使人的意志被更新，并医治它、纠正它，乐意以他的大能使人降服。这带来的结果是，在原本全然被属肉体的悖逆和抗拒所充满的意志中，"
    "属圣灵的、即时、真心的顺服开始占上风，而我们灵命的更新和我们意志的自由就在于这样的顺服。"
    "如果一切美善的奇妙创造主不这样对待我们，那么我们这些因滥用自由意志而自取灭亡、失去起初的圣洁与公义的人就没有希望通过自由意志从堕落中站起来。"
)
ch["blocks"].insert(i + 1, {"type": "fn", "text": "罗马书 8:2；以弗所书 2:1；诗篇 51:12；腓立比书 2:13"})
fixes.append("4 ok")

# ---- Item 5 ----
i, b = find_block(ch, lambda b: "自取灭堕落之人不可能" in (b.get("text") or ""))
old = b["text"]
prefix_end = "就没有希望通过自由意志从堕落中站起来。”"
idx = old.find(prefix_end)
if idx < 0:
    raise SystemExit("item5 prefix not found: " + old[-80:])
prefix = old[: idx + len(prefix_end)]
body = "人的确是因滥用了自由意志而自取灭亡的，然而，堕落后，人不可能通过自由意志重新站起来，除非神更新了他的意志。"
sidebar = "堕落之人不可能藉着自由意志从堕落中站起来。"
b["text"] = prefix
ch["blocks"].insert(i + 1, {"type": "p", "text": body})
ch["blocks"].insert(i + 2, {"type": "fn", "text": sidebar})
fixes.append("5 ok")

# ---- Item 6 ----
ch = ch_by_id(dort, "p245")
i, b = find_block(ch, lambda b: "做成自己得救的工夫（彼得前书" in (b.get("text") or ""))
old = b["text"]
new = re.sub(r"（彼得前书1:23；约翰壹书3:9；哥林多后书7:10；诗篇32:5；诗篇51:19）（腓立比书2:12）。\s*$", "。", old)
if new == old:
    raise SystemExit("item6 strip failed: " + old[-100:])
b["text"] = new
ch["blocks"].insert(i + 1, {"type": "fn", "text": "彼得前书 1:23；约翰壹书 3:9；哥林多后书 7:10；诗篇 32:5；诗篇 51:19；腓立比书 2:12"})
fixes.append("6 ok")

# ---- Item 7 ----
ch = ch_by_id(dort, "p283")
i_h, b_h = find_block(ch, lambda b: b.get("type") == "h" and (b.get("text") or "").startswith("正如神喜悦藉着福音的宣讲"))
i_p, b_p = find_block(ch, lambda b: (b.get("text") or "").startswith("这恩典之工，同样他也藉着"))
if i_p != i_h + 1:
    raise SystemExit(f"item7 unexpected indices {i_h} {i_p}")
merged = (
    "正如神喜悦藉着福音的宣讲在我们身上开始这恩典之工，同样他也藉着听道、读经，默想经文、圣经的劝勉、警告和应许以及圣礼这些方法来维持、继续并完成这恩典之工。"
)
b_h["type"] = "p"
b_h["text"] = merged
del ch["blocks"][i_p]
ch["blocks"].insert(i_h + 1, {"type": "fn", "text": "申命记 6:20-25；提摩太后书 3:16-17；使徒行传 2:42"})
if not (ch["blocks"][1]["type"] == "h" and "第十四条" in ch["blocks"][1]["text"]):
    raise SystemExit("item7 title missing")
fixes.append("7 ok")

# ---- Item 8 ----
ch = ch_by_id(bc, "p11")
i, b = find_block(ch, lambda b: "关于神是谁，圣经有许多不同的表达" in (b.get("text") or ""))
lead = (
    "“纯粹”的反义词是“复合”，后者的意思是由不同部分组合而成。举个例子，“他自己”这个词是一个复合词，由“他”和“自己”组成的。"
    "神是纯粹的，是一个单一体，而不是复合体。关于神是谁，圣经有许多不同的表达："
)
line1 = "约 4:24：“神是灵”"
line2 = "约壹 1:5：“神是光”"
line3 = "约壹 4:8：“神是爱”"
rest = (
    "对神的这些不同描述并不说明神是一个复合体。神不是由灵、光、爱三部分组成的，而始终是纯粹的、单一的："
    "他是百分之百的灵，也是百分之百的光，还是百分之百的爱。在他所行的一切事上，他始终是完全的爱、完全的光、完全的圣洁等等。"
)
b["text"] = lead
for offset, txt in enumerate([line1, line2, line3, rest], start=1):
    ch["blocks"].insert(i + offset, {"type": "p", "text": txt})
fixes.append("8 ok")

# ---- Item 9 ----
ch = ch_by_id(dort, "p100")
i, b = find_block(ch, lambda b: "和等经文" in (b.get("text") or ""))
b["text"] = (
    "这节经文和林后 5:14-15，提前 2:1-6 等经文，看起来像是在教导说，基督之死的功德被运用在所有人身上，"
    "其结果就是所有人都在基督里得救了。其实，这些经文并不是这个意思。"
)
i2, b2 = find_block(ch, lambda b: (b.get("text") or "").startswith("48.") and "启 7:4" in (b.get("text") or ""))
b2["type"] = "fn"
b2["text"] = "启 7:4 中的这个数字代表的是所有蒙神拣选、被基督救赎，并有圣灵加上印记的人。"
fixes.append("9 ok")

# ---- Item 10 ----
ch = ch_by_id(hc, "lec三十七")
i, b = find_block(ch, lambda b: "结出平安的果子，就是义”（希伯来书12:3-11）" in (b.get("text") or ""))
b["text"] = b["text"].replace("（希伯来书12:3-11）", "")
if not any(bb.get("type") == "h" and "请阅读希伯来书 12:3-11" in (bb.get("text") or "") for bb in ch["blocks"]):
    raise SystemExit("item10 reading heading missing")
fixes.append("10 ok")

# ---- Item 11 ----
ch = ch_by_id(hc, "lec三十八")
i, b = find_block(ch, lambda b: "（指内在动机）（12:20；40）" in (b.get("text") or ""))
b["text"] = b["text"].replace("（12:20；40）", "")
i2, b2 = find_block(ch, lambda b: (b.get("text") or "").startswith("问与答 107 还指出"))
if b2["type"] != "p":
    raise SystemExit("item11 Q107 not p")
fixes.append("11 ok")

# ---- Item 12 ----
ch = ch_by_id(hc, "lec五十")
i66, b66 = find_block(ch, lambda b: "引用了以下的经文作为佐证" in (b.get("text") or "") and "诗篇" in (b.get("text") or ""))
i67, b67 = find_block(ch, lambda b: "结果不止（耶利米书17:5-8）" in (b.get("text") or ""))
marker = "《海德堡要理问答》引用了以下的经文作为佐证："
idx = b66["text"].find(marker)
if idx < 0:
    raise SystemExit("item12 marker missing")
prose = b66["text"][: idx + len(marker)]
psalm = "诗篇55：22 你要把你的重担卸给耶和华，他必抚养你，他永不叫义人动摇。"
jer = (
    "耶利米书 17：5-8 耶和华如此说：倚靠人血肉的膀臂，心中离弃耶和华的，那人有祸了！"
    "因他必像沙漠的杜松，不见福乐来到，却要住旷野干旱之处，无人居住的碱地。"
    "倚靠耶和华、以耶和华为可靠的，那人有福了。他必像树栽于水旁，在河边扎根，炎热来到，并不惧怕，叶子仍必青翠，在乾旱之年毫无挂虑，而且结果不止。"
)
b66["text"] = prose
b67["text"] = jer
ch["blocks"].insert(i66 + 1, {"type": "p", "text": psalm})
fixes.append("12 ok")

# ---- Item 13 ----
ch = ch_by_id(dort, "p236")
i, b = find_block(ch, lambda b: "撒种的出去撒种（马太福音13:3-8" in (b.get("text") or ""))
b2 = ch["blocks"][i + 1]
if not (b2.get("text") or "").startswith("撒的时候"):
    raise SystemExit("item13 continuation missing: " + repr((b2.get("text") or "")[:40]))
label = "马太福音 13:3-8，18-23"
# Use ASCII double-quote carefully in source text with Chinese quotes
joined = "\u201c他用比喻对他们讲许多道理，说：\u2018有一个撒种的出去撒种。" + b2["text"]
b["type"] = "p"
b["text"] = label
b2["text"] = joined
fixes.append("13 ok")

# ======== Additional same-class ========

# A1 p175 blk7
ch = ch_by_id(dort, "p175")
i, b = find_block(
    ch,
    lambda b: "那么我们（参见多3:5），它的字面意义圣经也把人的归信说成是新的创造" in (b.get("text") or ""),
)
b["text"] = (
    "我们必须再次强调，按本性，我们是死在罪中的人。只有当我们承认这一点，我们才可能承认我们的归信完全是神的工作。"
    "这正是这一条所要谈的。如果我们还认为堕落之人仍留有一些行真善事的能力，那么我们就会把归信看作是自己的作为，"
    "或者至少是我们发起、有我们的功劳的一个行为。"
)
ch["blocks"].insert(i + 1, {"type": "fn", "text": "只有承认自己死在罪中的人，才会宣告自己的归信完全是神做工的结果。"})
fixes.append("A1 ok")

# A2 p175 new creation
ch = ch_by_id(dort, "p175")
i, b = find_block(
    ch,
    lambda b: (b.get("text") or "").startswith("圣经也把人的归信说成是新的创造")
    and "人在自己的出生或受造上没有发挥任何作用" in (b.get("text") or ""),
)
note = ch["blocks"][i + 1]
if "神在死于罪中的堕落之人里面创造了新的属灵生命" not in (note.get("text") or ""):
    raise SystemExit("A2 note unexpected: " + repr(note.get("text")))
b["text"] = (
    "圣经也把人的归信说成是新的创造（参见林后 5:17，加 6:15）。正如在地上还没有生命时神创造出新的肉体生命一样，"
    "神在死于罪中的堕落之人里面创造了新的属灵生命。人在起初受造时没有发挥任何作用，在被再造时也没有发挥任何作用。"
)
note["type"] = "fn"
note["text"] = "人在自己的出生或受造上没有发挥任何作用，同样，他在自己的重生上也没有发挥任何作用。"
fixes.append("A2 ok")

# A3 p261
ch = ch_by_id(dort, "p261")
i, b = find_block(ch, lambda b: "十分重要每日胜过罪会让信徒确信自" in (b.get("text") or ""))
b["text"] = (
    "所以说，追求清洁的良心、行真正的善事对信徒建立起对未来的确信是十分重要的。"
    "如果一个信徒每天都能胜过罪，那么他会确信自己将来也能胜过罪。"
)
if ch["blocks"][i + 1].get("text", "").strip() == "会确信自己将来也能胜过罪。":
    del ch["blocks"][i + 1]
ch["blocks"].insert(i + 1, {"type": "fn", "text": "每日胜过罪会让信徒确信自己将来也能胜过罪。"})
fixes.append("A3a ok")

i, b = find_block(ch, lambda b: "（参见林前 2:11 和林后 1:12）。（徒 24:16）" in (b.get("text") or ""))
b["text"] = "这里的“心”指一个人的内心，要么在神面前指控这人的罪，要么在神面前为他开脱（参见林前 2:11 和林后 1:12）。"
i2, b2 = find_block(ch, lambda b: (b.get("text") or "").startswith("保罗这么做是想要确知自己将来会被判为义人"))
b2["text"] = "（徒 24:16）保罗这么做是想要确知自己将来会被判为义人，并复活得永生。"
fixes.append("A3b ok")

i, b = find_block(ch, lambda b: (b.get("text") or "").startswith("上节制；有了节制"))
correct_peter = (
    "使徒彼得也鼓励亚细亚的基督徒，说：“所以弟兄们，应当更加殷勤，使你们所蒙的恩召和拣选坚定不移。你们若行这几样，就永不失脚。"
    "这样，必叫你们丰丰富富地得以进入我们主救主耶稣基督永远的国。”（彼后1:10-11）彼得所说的“使你们所蒙的恩召和拣选坚定不移”是指信徒自己，而不是神，"
    "应该对所蒙的拣选更加确信，因为信徒可能会因自己犯罪而对此有所怀疑，但神从不怀疑对他们的拣选，他对他们的拣选也永会改变。因此，他们应该"
    "“有了信心，又要加上德行；有了德行，又要加上知识；有了知识，又要加上节制；有了节制，又要加上忍耐；有了忍耐，又要加上虔敬；有了虔敬，又要加上爱弟兄的心；"
    "有了爱弟兄的心，又要加上爱众人的心”（彼后1:5-7）。凭着这些果子，他们会对自己所蒙的恩召和拣选更加确定不疑。"
)
follow = (
    "信徒若“为神的缘故认真地追求清洁的良心，行真正的善事”，就会确信自己能持守信仰。"
    "正如前面所说的那样，信徒如果靠着神出于恩典赐给他们的力量在今天胜过罪，就会更有信心靠着同样的恩典在明天胜过罪。"
    "相反，如果信徒在罪面前频频跌倒，那么他们就会产生怀疑。"
)
sidebar = "通过行真正的善事，信徒能对自己的蒙选更加确定不疑。"
b["text"] = correct_peter
ch["blocks"].insert(i + 1, {"type": "fn", "text": sidebar})
ch["blocks"].insert(i + 2, {"type": "p", "text": follow})
fixes.append("A3c ok")

# A4 Van Delden
ch = ch_by_id(hc, "lec四十七")
i, b = find_block(ch, lambda b: (b.get("text") or "").startswith("正如凡·戴尔敦牧师所说，这一祈求是对两种情形的回应"))
if b["type"] != "h":
    raise SystemExit("A4 expected h, got " + b["type"])
b["type"] = "p"
fixes.append("A4 ok")

(vdir / "dort.json").write_text(json.dumps(dort, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(vdir / "hc.json").write_text(json.dumps(hc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(vdir / "bc.json").write_text(json.dumps(bc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("Applied:", fixes)
print("JSON saved")
