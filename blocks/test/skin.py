#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every editor wears the look of the app's code screen: Orbitron, outlined
pill buttons, blue for the download action and green for Run."""

import glob
import os

from playwright.sync_api import sync_playwright

from paths import BLOCKS

ROOT = os.path.dirname(BLOCKS)
PAGES = sorted(glob.glob(os.path.join(BLOCKS, "brickcode-blocks*.html")) +
               glob.glob(os.path.join(ROOT, "pybricks", "*-blocks.html")))

LOOK = """(sel) => {
  var e = document.querySelector(sel), s = getComputedStyle(e);
  return { font: s.fontFamily, border: s.borderTopWidth, radius: parseFloat(s.borderTopLeftRadius),
           fill: s.backgroundColor, color: s.color };
}"""

fails = []
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 760})
    for path in PAGES:
        name = os.path.basename(path)
        page.goto("file://" + path)
        page.wait_for_function("document.fonts.status === 'loaded'")
        if not page.evaluate("Array.from(document.fonts).some(f => "
                             "f.family.replace(/\"/g, '') === 'Orbitron' && f.status === 'loaded')"):
            fails.append(name + ": Orbitron did not load")
        b = page.evaluate(LOOK, "#btnTheme")
        if not ("Orbitron" in b["font"] and b["border"] == "2px" and b["radius"] >= 14
                and b["fill"] == "rgba(0, 0, 0, 0)"):
            fails.append("%s: toolbar button %s" % (name, b))
        # one coloured action per page: Run where there is one, else Copy
        if page.query_selector("#btnRun"):
            if page.evaluate(LOOK, "#btnRun")["color"] != "rgb(0, 176, 68)":
                fails.append(name + ": Run is not green")
        elif page.evaluate(LOOK, "#btnCopy")["color"] != "rgb(0, 133, 243)":
            fails.append(name + ": the copy button is not blue")
    browser.close()

print("%d pages" % len(PAGES))
for f in fails:
    print("FALLO", f)
raise SystemExit(1 if fails or len(PAGES) != 11 else 0)
