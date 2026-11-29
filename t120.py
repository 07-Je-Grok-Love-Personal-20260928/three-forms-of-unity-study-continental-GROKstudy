# -*- coding: utf-8 -*-
"""t120: smaller translucent dock, grid/end reserves, hide on scroll-down."""
import re


def _assets(h, page, site):
    if "assets/t119.css" not in h:
        print("t120 MISS t119.css", site, page)
        return h
    if "assets/t120.css" not in h:
        m = re.search(r'<link rel="stylesheet" href="assets/t119\.css\?v=([^"]+)">', h)
        if m:
            ver = m.group(1)
            h = h.replace(
                m.group(0),
                m.group(0) + f'<link rel="stylesheet" href="assets/t120.css?v={ver}.t120">',
                1,
            )
        else:
            print("t120 MISS exact t119 link", site, page)
    if 'data-chain="' in h and ",t120" not in h:
        if 't102,t106,t107,t112,t114,t117,t118,t119"' in h:
            h = h.replace(
                't102,t106,t107,t112,t114,t117,t118,t119"',
                't102,t106,t107,t112,t114,t117,t118,t119,t120"',
                1,
            )
        else:
            print("t120 MISS chain", site, page)
    return h


def apply(h, page, site):
    h = _assets(h, page, site)
    try:
        import mmap5
        h = mmap5.enhance(h, page, site)
    except Exception as e:
        print("t120 mmap5", site, page, type(e).__name__, e)
    return h
