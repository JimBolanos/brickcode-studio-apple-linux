#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The footer of every editor names the Blockly it really carries. The number
is written by hand in both index.html, and an update leaves it behind."""

import glob
import os

from playwright.sync_api import sync_playwright

import paths


def main():
    root = os.path.dirname(paths.BLOCKS)
    pages = (glob.glob(os.path.join(paths.BLOCKS, "brickcode-blocks*.html")) +
             glob.glob(os.path.join(root, "pybricks", "*-blocks.html")))
    bad = 0
    with sync_playwright() as pw:
        page = pw.chromium.launch().new_page()
        for f in sorted(pages):
            page.goto("file://" + f)
            page.wait_for_function("window.Blockly !== undefined")
            want = "Blockly " + page.evaluate("Blockly.VERSION")
            if want not in page.evaluate("document.body.textContent"):
                bad += 1
                print("%s FAIL  the page does not say %s" % (os.path.basename(f), want))
    if not bad:
        print("%d pages OK" % len(pages))
    raise SystemExit(1 if bad else 0)


main()
