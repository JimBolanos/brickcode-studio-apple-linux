#!/usr/bin/env python3
"""Build the single-file pages: inline Blockly, the icon sprite and the
mpy-cross compiler, so each page works offline from a file:// URL.

One source, several pages:
  pybricks-blocks.html   the EV3: copy the Python for the microSD Pybricks, or
                         Run on EV3 (Pybricks 4) over USB or Bluetooth
  inventor-blocks.html   the Robot Inventor hub, data-hub="inventor" on its
                         <html>, with Run on hub over Bluetooth
  spike-blocks.html      the SPIKE Prime hub, data-hub="prime": the same
                         blocks, PrimeHub instead of InventorHub
  technic-blocks.html    the Technic Hub, data-hub="technic": the same
                         blocks less the light matrix and the speaker
  boost-blocks.html      the BOOST Move Hub, data-hub="boost": the Technic
                         Hub's blocks less the Xbox controller and the yaw
                         angle; whole numbers only
  essential-blocks.html  the SPIKE Essential hub, data-hub="essential": ports
                         A and B, and the 3x3 colour light matrix
  city-blocks.html       the City Hub, data-hub="city": ports A and B, motors
                         driven by power, no IMU
"""

import base64
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
# Blockly and the icon sprite are the NQC/NXC editor's, not a second copy:
# two editors on two copies of Blockly would drift apart the first time one
# of them was upgraded.
SHARED = os.path.join(os.path.dirname(HERE), "blocks")
MEDIA = os.path.join(SHARED, "sprites.svg")
MPY = os.path.join(HERE, "vendor", "mpy-cross")
PAGES = (("ev3", "pybricks-blocks.html"), ("inventor", "inventor-blocks.html"),
         ("prime", "spike-blocks.html"), ("technic", "technic-blocks.html"),
         ("boost", "boost-blocks.html"),
         ("essential", "essential-blocks.html"), ("city", "city-blocks.html"))


def read(path):
    with io.open(path, encoding="utf-8") as fh:
        return fh.read()


def script(js, name):
    if "</script" in js:
        raise SystemExit("cannot inline, the file closes the tag: " + name)
    return "<script>\n" + js + "\n</script>"


src = read(os.path.join(HERE, "index.html"))

# 1. the icon sprite as a data URI
with open(MEDIA, "rb") as fh:
    sprite = base64.b64encode(fh.read()).decode("ascii")
src = src.replace("__SPRITES_DATA_URI__", "data:image/svg+xml;base64," + sprite)

# the shared look (blocks/skin.css), with its font inside
with open(os.path.join(SHARED, "skin.css"), encoding="utf-8") as fh:
    skin = fh.read()
with open(os.path.join(SHARED, "..", "brickcode-studio", "Orbitron-ExtraBold.ttf"), "rb") as fh:
    font = base64.b64encode(fh.read()).decode("ascii")
skin = skin.replace("../brickcode-studio/Orbitron-ExtraBold.ttf", "data:font/ttf;base64," + font)
SKIN_TAG = '<link rel="stylesheet" href="../blocks/skin.css">'
if SKIN_TAG not in src:
    raise SystemExit("no encuentro " + SKIN_TAG)
src = src.replace(SKIN_TAG, "<style>\n" + skin + "</style>")

# 2. Blockly itself
tag = '<script src="blockly.min.js"></script>'
if tag not in src:
    raise SystemExit("no encuentro " + tag)
src = src.replace(tag, script(read(os.path.join(SHARED, "blockly.min.js")), "blockly.min.js"))

MPY_TAG = '<script src="vendor/mpy-cross/mpy-cross-v6.js"></script>'
if MPY_TAG not in src:
    raise SystemExit("no encuentro " + MPY_TAG)
HTML_TAG = '<html lang="en">'
if HTML_TAG not in src:
    raise SystemExit("no encuentro " + HTML_TAG)

# 3. the compiler, and the wasm it runs, as base64: both pages send programs
with open(os.path.join(MPY, "mpy-cross-v6.wasm"), "rb") as fh:
    wasm = base64.b64encode(fh.read()).decode("ascii")
src = src.replace(MPY_TAG,
    script(read(os.path.join(MPY, "mpy-cross-v6.js")), "mpy-cross-v6.js") +
    '\n<script>var MPY_CROSS_WASM = "' + wasm + '";</script>')

# 4. the Watch panel: its script, this hub's port reader and its drawing
WATCH = os.path.join(HERE, "watch")
CSS_TAG = '<link rel="stylesheet" href="watch/panel.css">'
WATCH_TAG = '<script src="watch/panel.js"></script>'
if CSS_TAG not in src or WATCH_TAG not in src:
    raise SystemExit("no encuentro " + CSS_TAG + " / " + WATCH_TAG)
src = src.replace(CSS_TAG, "<style>\n" + read(os.path.join(WATCH, "panel.css")) + "</style>")


def watch_for(hub):
    if hub == "boost":                      # no Python prompt on the Move Hub
        return ""
    with open(os.path.join(WATCH, "art", hub + ".png"), "rb") as fh:
        art = base64.b64encode(fh.read()).decode("ascii")
    code = read(os.path.join(WATCH, "ev3.py" if hub == "ev3" else "pup.py"))
    code = "".join(l + "\n" for l in code.splitlines()     # less to send
                   if l.strip() and not l.lstrip().startswith("#"))
    data = json.dumps({"reader": code, "art": "data:image/png;base64," + art})
    return (script("var WATCH = " + data + ";", "watch data") + "\n" +
            script(read(os.path.join(WATCH, "panel.js")), "panel.js"))


for hub, name in PAGES:
    html = src.replace(WATCH_TAG, watch_for(hub))
    if hub != "ev3":
        html = html.replace(HTML_TAG, '<html lang="en" data-hub="%s">' % hub, 1)
    out = os.path.join(HERE, name)
    with io.open(out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print("escrito", out, "-", round(os.path.getsize(out) / 1024), "KB")
