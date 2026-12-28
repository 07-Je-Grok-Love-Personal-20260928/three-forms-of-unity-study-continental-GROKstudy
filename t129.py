#!/usr/bin/env python3
"""t129: restore themes, top-nav dropdowns, and the bottom-right 2-dot dock."""
import re
from pathlib import Path

SITES = {
    "tfu": {
        "root": Path("/workspace/three-forms-of-unity-study-continental-20261017"),
        "old": "v20261226-32",
        "ver": "v20261228-33",
    },
    "tec": {
        "root": Path("/workspace/three-ecumenical-creeds-study-continental-20261014"),
        "old": "v20261226-35",
        "ver": "v20261228-36",
    },
}

THEMES = [
    ("starry", "#070d22", "星", "深夜星空"),
    ("dawn", "#f7f1e6", "晨", "晨光暖白"),
    ("jade", "#03201e", "青", "青绿山水"),
    ("grape", "#140a26", "葡", "葡萄紫韵"),
    ("sakura", "#fbf1f4", "樱", "樱花粉"),
    ("ocean", "#031a2e", "海", "深海蓝"),
    ("amber", "#1c1108", "琥", "秋叶琥珀"),
    ("cloud", "#f4f5f7", "云", "云端灰白"),
    ("eye", "#e6f0df", "护", "护眼绿"),
    ("inkjade", "#0b1110", "玉", "墨玉"),
    ("navy", "#0a1020", "蓝", "午夜藏蓝金"),
    ("court", "#f3ead8", "宫", "宫廷纸本"),
    ("celadon", "#e8f0ea", "瓷", "青瓷"),
    ("wisteria", "#efeaf4", "藤", "紫藤晨雾"),
    ("charcoal", "#161314", "炭", "炭灰玫瑰金"),
    ("graphite", "#0f1011", "墨", "墨灰"),
    ("lights", "#000000", "夜", "夜幕"),
    ("dim", "#15202b", "暗", "暗蓝灰"),
    ("paper", "#f0f2f5", "雅", "雅白"),
    ("warm", "#fbfbfa", "纸", "素纸"),
    ("mono", "#ffffff", "净", "素净"),
]

BOOT = (
    '<script>try{var M={starry:"#070d22",graphite:"#0f1011",inkjade:"#0b1110",dawn:"#f7f1e6",jade:"#03201e",grape:"#140a26",sakura:"#fbf1f4",ocean:"#031a2e",amber:"#1c1108",cloud:"#f4f5f7",eye:"#e6f0df",navy:"#0a1020",court:"#f3ead8",celadon:"#e8f0ea",wisteria:"#efeaf4",charcoal:"#161314",lights:"#000000",dim:"#15202b",paper:"#f0f2f5",warm:"#fbfbfa",mono:"#ffffff"};'
    'var T=localStorage.getItem("ui.theme");var F=localStorage.getItem("ui.theme.t129");'
    'if(!F){if(!T||T==="night")T="starry";try{localStorage.setItem("ui.theme.t129","1");localStorage.setItem("ui.theme",T)}catch(e){}}'
    'if(!T||T==="night"||!M[T])T="starry";'
    'document.documentElement.setAttribute("data-theme",T);'
    'var m=document.querySelector(\'meta[name="theme-color"]\');if(m)m.setAttribute("content",M[T]||M.starry)}catch(e){document.documentElement.setAttribute("data-theme","starry")}</script>'
)

def menu_html():
    bits = []
    for key, sw, icon, label in THEMES:
        bits.append(
            f'<button type="button" role="menuitemradio" data-theme-set="{key}" style="--sw:{sw}"><i>{icon}</i>{label}</button>'
        )
    return "".join(bits)

MENU_RE = re.compile(r'(<div id="thmm"[^>]*>)(.*?)(</div>)', re.S)
BOOT_RE = re.compile(r'<script>\s*try\{var M=\{night:.*?</script>', re.S)

def process(html, ver, old):
    if "assets/t129.css" not in html and "assets/t128.css" in html:
        html = re.sub(
            r'(<link rel="stylesheet" href="assets/t128\.css[^"]*">)',
            r'\1<link rel="stylesheet" href="assets/t129.css?v=' + ver + '">',
            html,
            count=1,
        )
    if "assets/t129.js" not in html and "assets/t128.js" in html:
        html = re.sub(
            r'(<script src="assets/t128\.js[^"]*"[^>]*></script>)',
            r'\1<script src="assets/t129.js?v=' + ver + '" defer></script>',
            html,
            count=1,
        )
    html = BOOT_RE.sub(BOOT, html, count=1)
    html = MENU_RE.sub(lambda m: m.group(1) + menu_html() + m.group(3), html, count=1)
    html = html.replace(old, ver)
    return html

def main():
    for name, cfg in SITES.items():
        root = cfg["root"]
        n = 0
        for p in sorted(root.glob("*.html")):
            s = p.read_text(encoding="utf-8")
            if "assets/t128.css" not in s and 'id="thmm"' not in s:
                if cfg["old"] in s:
                    p.write_text(s.replace(cfg["old"], cfg["ver"]), encoding="utf-8")
                continue
            out = process(s, cfg["ver"], cfg["old"])
            if out != s:
                p.write_text(out, encoding="utf-8")
                n += 1
        print(name, "updated", n)

if __name__ == "__main__":
    main()
