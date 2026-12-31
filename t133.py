#!/usr/bin/env python3
"""t133: Remove recite bars & 背诵版, purge inline CCI/meta captions, fix sot-* breadcrumbs,
redesign Five Solas SVG, restore #tocgrip drag-resize, sleek 2-dot pill & live-tinted theme panel."""
import re
import sys
from pathlib import Path

SITES = {
    "tfu": {
        "root": Path("/workspace/three-forms-of-unity-study-continental-20261017"),
        "old_ver": "v20261231-36",
        "ver": "v20261231-37",
    },
    "tec": {
        "root": Path("/workspace/three-ecumenical-creeds-study-continental-20261014"),
        "old_ver": "v20261231-39",
        "ver": "v20261231-40",
    },
}

NEW_SOLA_FIG = "<figure class=\"sotfig t133-sola-fig\"><svg class=\"t133-sola-svg\" viewBox=\"0 0 640 440\" role=\"img\" aria-labelledby=\"emblem-t emblem-d\"><title id=\"emblem-t\">五个唯独</title><desc id=\"emblem-d\">以基督与福音为中心的五个唯独关系图：唯独圣经、唯独基督、唯独恩典、唯独信心、唯独神得荣耀。</desc><defs><radialGradient id=\"solaGlow\" cx=\"50%\" cy=\"50%\" r=\"50%\"><stop offset=\"0%\" stop-color=\"var(--gold)\" stop-opacity=\"0.22\"/><stop offset=\"100%\" stop-color=\"var(--gold)\" stop-opacity=\"0\"/></radialGradient></defs><circle cx=\"320\" cy=\"220\" r=\"176\" fill=\"url(#solaGlow)\"/><circle class=\"t133-sola-orbit\" cx=\"320\" cy=\"220\" r=\"146\" fill=\"none\" stroke=\"var(--gold)\" stroke-width=\"1.35\" stroke-dasharray=\"6 6\" opacity=\"0.55\"/><line x1=\"320\" y1=\"220\" x2=\"320\" y2=\"64\" stroke=\"var(--gold)\" stroke-width=\"1.5\" opacity=\"0.45\"/><line x1=\"320\" y1=\"220\" x2=\"508\" y2=\"156\" stroke=\"#5aa9e6\" stroke-width=\"1.5\" opacity=\"0.45\"/><line x1=\"320\" y1=\"220\" x2=\"452\" y2=\"356\" stroke=\"#4fd1c5\" stroke-width=\"1.5\" opacity=\"0.45\"/><line x1=\"320\" y1=\"220\" x2=\"188\" y2=\"356\" stroke=\"#a78bfa\" stroke-width=\"1.5\" opacity=\"0.45\"/><line x1=\"320\" y1=\"220\" x2=\"132\" y2=\"156\" stroke=\"#f28ba8\" stroke-width=\"1.5\" opacity=\"0.45\"/><g class=\"t133-sola-core\"><circle cx=\"320\" cy=\"220\" r=\"64\" fill=\"var(--pnl)\" stroke=\"var(--gold)\" stroke-width=\"2.2\"/><text x=\"320\" y=\"213\" text-anchor=\"middle\" fill=\"var(--gold2)\" font-size=\"18\" font-weight=\"800\">五个唯独</text><text x=\"320\" y=\"236\" text-anchor=\"middle\" fill=\"var(--mut)\" font-size=\"12\" font-family=\"Georgia,serif\">The Five Solas</text></g><g class=\"t133-sola-node\"><rect x=\"236\" y=\"16\" width=\"168\" height=\"62\" rx=\"16\" fill=\"var(--pnl)\" stroke=\"var(--gold)\" stroke-width=\"1.8\"/><text x=\"320\" y=\"42\" text-anchor=\"middle\" fill=\"var(--hi)\" font-size=\"16\" font-weight=\"800\">📖 唯独圣经</text><text x=\"320\" y=\"63\" text-anchor=\"middle\" fill=\"var(--gold2)\" font-size=\"12\" font-family=\"Georgia,serif\">Sola Scriptura</text></g><g class=\"t133-sola-node\"><rect x=\"444\" y=\"122\" width=\"176\" height=\"62\" rx=\"16\" fill=\"var(--pnl)\" stroke=\"#5aa9e6\" stroke-width=\"1.8\"/><text x=\"532\" y=\"148\" text-anchor=\"middle\" fill=\"var(--hi)\" font-size=\"16\" font-weight=\"800\">✝️ 唯独基督</text><text x=\"532\" y=\"169\" text-anchor=\"middle\" fill=\"#8fd0ff\" font-size=\"12\" font-family=\"Georgia,serif\">Solus Christus</text></g><g class=\"t133-sola-node\"><rect x=\"378\" y=\"344\" width=\"174\" height=\"62\" rx=\"16\" fill=\"var(--pnl)\" stroke=\"#4fd1c5\" stroke-width=\"1.8\"/><text x=\"465\" y=\"370\" text-anchor=\"middle\" fill=\"var(--hi)\" font-size=\"16\" font-weight=\"800\">🎁 唯独恩典</text><text x=\"465\" y=\"391\" text-anchor=\"middle\" fill=\"#7bf0e2\" font-size=\"12\" font-family=\"Georgia,serif\">Sola Gratia</text></g><g class=\"t133-sola-node\"><rect x=\"88\" y=\"344\" width=\"174\" height=\"62\" rx=\"16\" fill=\"var(--pnl)\" stroke=\"#a78bfa\" stroke-width=\"1.8\"/><text x=\"175\" y=\"370\" text-anchor=\"middle\" fill=\"var(--hi)\" font-size=\"16\" font-weight=\"800\">🛡️ 唯独信心</text><text x=\"175\" y=\"391\" text-anchor=\"middle\" fill=\"#c9b6ff\" font-size=\"12\" font-family=\"Georgia,serif\">Sola Fide</text></g><g class=\"t133-sola-node\"><rect x=\"20\" y=\"122\" width=\"186\" height=\"62\" rx=\"16\" fill=\"var(--pnl)\" stroke=\"#f28ba8\" stroke-width=\"1.8\"/><text x=\"113\" y=\"148\" text-anchor=\"middle\" fill=\"var(--hi)\" font-size=\"16\" font-weight=\"800\">👑 唯独神得荣耀</text><text x=\"113\" y=\"169\" text-anchor=\"middle\" fill=\"#ffc2d4\" font-size=\"12\" font-family=\"Georgia,serif\">Soli Deo Gloria</text></g></svg></figure>"

def process_site(key: str):
    cfg = SITES[key]
    root: Path = cfg["root"]
    ver = cfg["ver"]
    old_ver = cfg["old_ver"]
    print(f"=== t133 Processing {key.upper()} ({ver}) ===")

    for path in sorted(root.glob("*.html")):
        fname = path.name
        h = path.read_text(encoding="utf-8")

        # 1. Bump version string
        h = h.replace(old_ver, ver)

        # 2. Link t133.css and t133.js cleanly (idempotent)
        h = re.sub(r'<link rel="stylesheet" href="assets/t133\.css[^"]*">', '', h)
        h = re.sub(r'<script src="assets/t133\.js[^"]*"[^>]*></script>', '', h)
        h = h.replace('</head>', f'<link rel="stylesheet" href="assets/t133.css?v={ver}"></head>', 1)
        h = h.replace('</body>', f'<script src="assets/t133.js?v={ver}" defer></script></body>', 1)

        # 3. Delete ALL recitation toolbars (.rtool) & childq recite checkbox
        h = re.sub(r'<div class="rtool"[^>]*>[\s\S]*?</div>', '', h)
        h = re.sub(r'<label class="cq-recite">[\s\S]*?</label>', '', h)

        # 4. Split off bottom <details class="about-page"> and <footer> so provenance notes at bottom remain intact
        if fname != "sources.html":
            split_m = re.search(r'(<details class="about-page"|<footer\b)', h)
            b_part = h[:split_m.start()] if split_m else h
            f_part = h[split_m.start():] if split_m else ""

            # Remove 背诵版 phrases everywhere in body/TOC/topbar
            b_part = re.sub(r'（背诵版[^）]*）', '', b_part)
            b_part = b_part.replace('全文与背诵版', '全文')
            b_part = b_part.replace('与背诵版', '')
            b_part = b_part.replace('背诵版', '')

            # Purge remaining inline CCI / source / explanatory headings & captions (WITHOUT touching verbatim text!)
            b_part = b_part.replace('CCI 导言与原文整段（逐字）', '导言与整段')
            b_part = b_part.replace('CCI 导言与原文整段', '导言与整段')
            b_part = b_part.replace('CCI 导言（原文）', '导言')
            b_part = b_part.replace('CCI 导言', '导言')
            b_part = b_part.replace('使徒信经（原文）', '使徒信经')
            b_part = b_part.replace('尼西亚信经（原文）', '尼西亚信经')
            b_part = b_part.replace('亚他那修信经（原文）', '亚他那修信经')
            b_part = re.sub(r'（逐字）|\(逐字\)|（原文）|\(原文\)', '', b_part)
            b_part = re.sub(r'<figcaption[^>]*>[^<]*本站原作示意图[^<]*</figcaption>', '', b_part)
            b_part = re.sub(r'（本站原作[^）]*）', '', b_part)

            # Fix stale sot-* breadcrumb & headings (十六 -> 6.1)
            b_part = b_part.replace('返回十六、救恩教义专题', '返回 6.1 救恩教义专题')
            b_part = re.sub(r'(<h1 class="page-h1">)十六\s+', r'\g<1>6.1 ', b_part)
            b_part = re.sub(r'(<h2[^>]*>(?:<span[^>]*>[^<]*</span>)?)十六[、.\s]+', r'\g<1>6.1 ', b_part)

            h = b_part + f_part

        # 5. Redesign Five Solas SVG in sot-sola.html
        if fname == "sot-sola.html":
            h = re.sub(r'<figure class="sotfig[^"]*">[\s\S]*?</figure>', NEW_SOLA_FIG, h, count=1)

        path.write_text(h, encoding="utf-8")

    print(f"  Completed {key.upper()} ({len(list(root.glob('*.html')))} pages).")


if __name__ == "__main__":
    for target in (sys.argv[1:] or ["tfu", "tec"]):
        process_site(target)
