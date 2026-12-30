#!/usr/bin/env python3
"""Build wedo-blocks.html: one file that works offline from a file:// URL.

Blockly, the icon sprite and the skin are the other editors' own files, and
the page's base style and app icon are taken from the Pybricks page, so the
editors keep looking like one family.
"""

import base64
import io
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def read(*parts):
    with io.open(os.path.join(ROOT, *parts), encoding="utf-8") as fh:
        return fh.read()


def b64(*parts):
    with open(os.path.join(ROOT, *parts), "rb") as fh:
        return base64.b64encode(fh.read()).decode("ascii")


def swap(text, tag, new):
    if tag not in text:
        raise SystemExit("missing " + tag)
    return text.replace(tag, new)


pybricks = read("pybricks", "index.html")
css = re.search(r"<style>\n(.*?)</style>", pybricks, re.S).group(1)
icon = re.search(r'<svg class="appicon".*?</svg>', pybricks, re.S).group(0)
skin = read("blocks", "skin.css").replace(
    "../brickcode-studio/Orbitron-ExtraBold.ttf",
    "data:font/ttf;base64," + b64("brickcode-studio", "Orbitron-ExtraBold.ttf"))
blockly = read("blocks", "blockly.min.js")
if "</script" in blockly:
    raise SystemExit("cannot inline blockly.min.js")

page = read("wedo", "index.html")
page = swap(page, "/*__PAGE_CSS__*/", css)
page = swap(page, '<link rel="stylesheet" href="../blocks/skin.css">', "<style>\n" + skin + "</style>")
page = swap(page, "<!--__APPICON__-->", icon)
page = swap(page, '<link rel="stylesheet" href="../pybricks/watch/panel.css">',
            "<style>\n" + read("pybricks", "watch", "panel.css") + "</style>")
page = swap(page, "__WATCH_ART__", "data:image/png;base64," + b64("pybricks", "watch", "art", "wedo.png"))
page = swap(page, "__SPRITES_DATA_URI__", "data:image/svg+xml;base64," + b64("blocks", "sprites.svg"))
page = swap(page, '<script src="../blocks/blockly.min.js"></script>', "<script>\n" + blockly + "\n</script>")

out = os.path.join(HERE, "wedo-blocks.html")
with io.open(out, "w", encoding="utf-8") as fh:
    fh.write(page)
print("wrote", out, "-", round(os.path.getsize(out) / 1024), "KB")
