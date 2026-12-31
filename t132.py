#!/usr/bin/env python3
"""t132: Apply t132.css across both sites, expand TEC ① 信经 dropdown to 4 items, bump versions to v36/v39."""
import re
import sys
from pathlib import Path

SITES = {
    "tfu": {
        "root": Path("/workspace/three-forms-of-unity-study-continental-20261017"),
        "old_ver": "v20261231-35",
        "ver": "v20261231-36",
    },
    "tec": {
        "root": Path("/workspace/three-ecumenical-creeds-study-continental-20261014"),
        "old_ver": "v20261231-38",
        "ver": "v20261231-39",
    },
}

TEC_G1_DD = (
    '<div class="t128-ndd" role="menu"><b class="t128-ndh">① 信经</b>'
    '<a href="index.html#cr-ap" class="{c_ap}"><span class="pn">1.1</span><span class="pt">🕊️ 使徒信经</span><small>12条·3段·全文与背诵版</small></a>'
    '<a href="index.html#cr-ni" class="{c_ni}"><span class="pn">1.2</span><span class="pt">👑 尼西亚信经</span><small>13节·同质论·全文与背诵版</small></a>'
    '<a href="index.html#cr-at" class="{c_at}"><span class="pn">1.3</span><span class="pt">🛡️ 亚他那修信经</span><small>44句·三一与基督二性双峰</small></a>'
    '<a href="index.html#cr-intro" class="{c_in}"><span class="pn">1.4</span><span class="pt">📜 三大信经总览与导言</span><small>三大公教会信经结构与使用说明</small></a>'
    '</div>'
)

def process_site(key: str):
    cfg = SITES[key]
    root: Path = cfg["root"]
    ver = cfg["ver"]
    old_ver = cfg["old_ver"]
    print(f"=== t132 Processing {key.upper()} ({ver}) ===")

    for path in sorted(root.glob("*.html")):
        fname = path.name
        h = path.read_text(encoding="utf-8")

        # 1. Bump version string
        h = h.replace(old_ver, ver)

        # 2. Link t132.css cleanly (idempotent)
        h = re.sub(r'<link rel="stylesheet" href="assets/t132\.css[^"]*">', '', h)
        h = h.replace('</head>', f'<link rel="stylesheet" href="assets/t132.css?v={ver}"></head>', 1)

        # 3. Expand TEC ① 信经 dropdown from 1 item to 4 practical items
        if key == "tec":
            is_home = fname in ("index.html", "creeds.html")
            dd_html = TEC_G1_DD.format(
                c_ap="on" if is_home else "",
                c_ni="",
                c_at="",
                c_in="",
            )
            h = re.sub(
                r'<div class="t128-ndd" role="menu"><b class="t128-ndh">① 信经</b>[\s\S]*?</div>',
                dd_html,
                h,
                count=1,
            )

        path.write_text(h, encoding="utf-8")
    print(f"  Updated {len(list(root.glob('*.html')))} pages in {key.upper()}.")

if __name__ == "__main__":
    for t in (sys.argv[1:] or ["tfu", "tec"]):
        process_site(t)
