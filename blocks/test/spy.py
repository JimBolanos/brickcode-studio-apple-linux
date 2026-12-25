#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Spybot: its page is pinned, its palette has only what the Spybot has, and
the code from every one of its blocks, with every dropdown value, compiles
with nqc -TSpy."""

import os
import subprocess
import tempfile

from playwright.sync_api import sync_playwright

import paths

WORK = tempfile.mkdtemp(prefix="spy-")
SPY_PAGE = "file://" + os.path.join(paths.BLOCKS, "brickcode-blocks-spy.html")

fails = []
def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)

# every block in every category, once per value of each of its dropdowns,
# stacked under one "when the program starts"
EVERYTHING = """() => {
  const ws = window.__ws; ws.clear();
  const hat = ws.newBlock('rcx_task_main'); hat.initSvg(); hat.render();
  let tail = hat.getInput('DO').connection;
  const types = [];
  for (const c of ws.options.languageTree.contents)
    for (const b of (c.contents || []))
      if (b.type && /^spy_/.test(b.type)) types.push(b.type);
  for (const t of types) {
    const probe = ws.newBlock(t);
    const lists = [];
    for (const i of probe.inputList)
      for (const f of i.fieldRow)
        if (f instanceof Blockly.FieldDropdown)
          lists.push([f.name, f.getOptions().map(o => o[1])]);
    probe.dispose();
    const n = Math.max(1, ...lists.map(l => l[1].length));
    for (let k = 0; k < n; k++) {
      const blk = ws.newBlock(t); blk.initSvg();
      for (const [name, values] of lists) blk.setFieldValue(values[k % values.length], name);
      if (blk.outputConnection) {
        const wait = ws.newBlock(blk.outputConnection.getCheck() &&
                                 blk.outputConnection.getCheck().includes('Boolean')
                                 ? 'rcx_wait_until' : 'rcx_if');
        wait.initSvg();
        if (wait.type === 'rcx_wait_until') {
          wait.getInput('COND').connection.connect(blk.outputConnection);
        } else {
          const cmp = ws.newBlock('rcx_compare'); cmp.initSvg(); cmp.setFieldValue('>', 'OP');
          cmp.getInput('A').connection.connect(blk.outputConnection);
          wait.getInput('COND').connection.connect(cmp.outputConnection);
        }
        wait.render(); blk.render();
        tail.connect(wait.previousConnection); tail = wait.nextConnection;
      } else {
        blk.render(); tail.connect(blk.previousConnection); tail = blk.nextConnection;
      }
    }
  }
  return types;
}"""


def compiles(code, name):
    src = os.path.join(WORK, name + ".nqc")
    open(src, "w").write(code)
    r = subprocess.run([paths.compiler("nqc"), "-TSpy", "-O" + os.path.join(WORK, name + ".rcx"), src],
                       capture_output=True, text=True)
    check(r.returncode == 0, "nqc -TSpy compiles %s %s"
          % (name, (r.stdout + r.stderr)[-400:] if r.returncode else ""))


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(SPY_PAGE)
    pg.wait_for_function("window.__ready === true", timeout=20000)
    pg.wait_for_timeout(900)
    check(pg.evaluate("window.__mode()") == "spy", "the page opens in Spybot mode")
    check(pg.inner_text("#tag") == "for the Spybot", "tag says Spybot")
    check(pg.evaluate("document.getElementById('seg').hidden"), "no language switch")
    names = pg.eval_on_selector_all(".blocklyToolboxCategoryLabel", "els => els.map(e => e.textContent)")
    check(names == ["Motors", "Movement", "Light", "Sound", "Events", "Control", "Sensors",
                    "Operators", "Variables", "My Blocks"], "categories: %s" % names)

    example = pg.evaluate("window.__code()")
    for want in ["SetAnimation(ANIMATION_SCAN);", "SetPower(OUT_B + OUT_A, 5);",
                 "OnFwd(OUT_B + OUT_A);", "until (SENSOR_1 > 50);", "PlaySound(SOUND_CRASH);",
                 "OnFwd(OUT_B);\n    OnRev(OUT_A);", "movement: B = left wheel, A = right wheel"]:
        check(want in example, "example: " + want.replace("\n", " "))
    compiles(example, "example")
    pg.screenshot(path=paths.shot("spy.png"))

    types = pg.evaluate(EVERYTHING)
    pg.wait_for_timeout(900)
    code = pg.evaluate("window.__code()")
    check(len(types) == 21, "%d Spybot blocks in the palette" % len(types))
    for bad in ["undefined", "generator error", "SENSOR_3", "OUT_C", "Message"]:
        check(bad not in code, "no %r in the code" % bad)
    compiles(code, "everything")

    # a Spybot program saved and opened again stays a Spybot program
    saved = pg.evaluate("window.__saved()")
    pg.evaluate("window.__ws.clear()")
    pg.evaluate("s => window.__open(s, 'mine.nqc')", saved)
    pg.wait_for_timeout(600)
    check(pg.evaluate("window.__mode()") == "spy", "a saved program opens in Spybot mode")
    check(pg.evaluate("window.__code()") == code, "and gives the same code")

    # the combined page: an RCX program stays RCX, a Spybot one switches
    pg.goto(paths.PAGE)
    pg.wait_for_function("window.__ready === true", timeout=20000)
    pg.wait_for_timeout(600)
    check(pg.evaluate("window.__mode()") == "nqc", "the combined page starts on RCX")
    rcx = pg.evaluate("window.__code()")
    check("OUT_A + OUT_C" in rcx, "RCX movement is still A + C")
    pg.evaluate("s => window.__open(s, 'mine.nqc')", saved)
    pg.wait_for_timeout(600)
    check(pg.evaluate("window.__mode()") == "spy", "opening a Spybot program switches to it")
    pg.click("#mNqc")
    pg.wait_for_timeout(400)
    check("OUT_A + OUT_C" in pg.evaluate("window.__code()"), "and back to RCX")
    check(not errs, "no page errors %s" % errs)
    b.close()

raise SystemExit(1 if fails else 0)
