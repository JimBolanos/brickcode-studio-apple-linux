#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The HiTechnic blocks for the NXT: every block with every dropdown value,
in the main program, in a parallel task and in a My Block, through nbc. The
blocks that read registers themselves also run against a pretend bus."""

import os
import re
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

import nxc_sim
import paths

WORK = tempfile.mkdtemp(prefix="nxtht-")

BLOCKS = ["strength", "compass_cal", "gyro_cal", "compass", "gyro", "accel", "color", "seeker", "seeker2", "eopd",
          "force", "magnet", "angle", "angle_reset", "baro", "pir", "mux",
          "remote", "proto", "superpro", "pf", "train", "rcx"]

# Builds, in the page, a program that uses each block once per dropdown value.
PROGRAM = """(types) => {
  const ws = window.__ws; ws.clear();
  const make = (t) => { const b = ws.newBlock(t); b.initSvg(); b.render(); return b; };
  const number = (n) => { const b = make('math_number'); b.setFieldValue(String(n), 'NUM'); return b; };
  const main = make('rcx_task_main');
  let last = null, count = 0;
  const chain = (stmt) => {
    if (last) last.nextConnection.connect(stmt.previousConnection);
    else main.getInput('DO').connection.connect(stmt.previousConnection);
    last = stmt;
  };
  for (const name of types) {
    const probe = make('nxt_ht_' + name);
    const lists = [];
    for (const input of probe.inputList) for (const f of input.fieldRow)
      if (f.getOptions) lists.push([f.name, f.getOptions(false).map(o => o[1])]);
    probe.dispose();
    const runs = Math.max(1, ...lists.map(l => l[1].length));
    for (let i = 0; i < runs; i++) {
      const b = make('nxt_ht_' + name);
      for (const [field, values] of lists) b.setFieldValue(values[i % values.length], field);
      for (const input of b.inputList) if (input.connection && input.type === 1)
        input.connection.connect(number(-3).outputConnection);
      if (b.outputConnection) {
        const show = make(b.outputConnection.getCheck() && b.outputConnection.getCheck()[0] === 'Boolean'
                          ? 'rcx_if' : 'nxt_disp_num');
        show.getInput(show.type === 'rcx_if' ? 'COND' : 'VAL').connection.connect(b.outputConnection);
        chain(show);
      } else chain(b);
      count++;
    }
  }
  return count;
}"""

fails = []
def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok: fails.append(what)

def compile_ok(code, name):
    src = os.path.join(WORK, name + ".nxc"); out = os.path.join(WORK, name + ".rxe")
    open(src, "w").write(code)
    r = subprocess.run([paths.compiler("nbc"), "-O=" + out, src], capture_output=True, text=True, cwd=WORK)
    why = "" if os.path.exists(out) else " | ".join(
        l for l in (r.stdout + r.stderr).splitlines() if not l.startswith("# Status"))[:400]
    check(os.path.exists(out), "nbc compiles " + name + " " + why)

def one(t, fields, extra=""):
    f = "".join('<field name="%s">%s</field>' % kv for kv in fields)
    return '<block type="%s">%s%s</block>' % (t, f, extra)

def load(pg, inner):
    pg.evaluate("""(xml) => { const ws = window.__ws; ws.clear();
        Blockly.Xml.domToWorkspace(Blockly.utils.xml.textToDom(xml), ws); }""",
        '<xml xmlns="https://developers.google.com/blockly/xml">%s</xml>' % inner)
    pg.wait_for_timeout(300)
    return pg.evaluate("window.__nqc()")

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(paths.PAGE)
    pg.wait_for_function("window.__ready === true", timeout=20000); pg.wait_for_timeout(800)
    pg.get_by_text("NXC · NXT").click(); pg.wait_for_timeout(800)

    names = pg.eval_on_selector_all(".blocklyToolboxCategoryLabel", "els => els.map(e => e.textContent)")
    check("HiTechnic" in names, "the NXT palette has a HiTechnic category")
    check("HiTechnic" in names and names[names.index("HiTechnic") - 1] == "Sensors",
          "it sits right under Sensors")
    flyout = []
    if "HiTechnic" in names:
        pg.locator(".blocklyToolboxCategory").nth(names.index("HiTechnic")).click(); pg.wait_for_timeout(900)
        flyout = pg.evaluate("""() => Blockly.getMainWorkspace().getFlyout().getWorkspace()
            .getTopBlocks().map(b => b.type)""")
        pg.screenshot(path=paths.shot("nxt_hitechnic.png"))
    missing = [n for n in BLOCKS if "nxt_ht_" + n not in flyout]
    check(not missing, "all %d blocks are in it %s" % (len(BLOCKS), missing))

    if not missing:
        count = pg.evaluate(PROGRAM, BLOCKS); pg.wait_for_timeout(1500)
        code = pg.evaluate("window.__nqc()")
        check("not supported" not in code and "undefined" not in code, "every block has code")
        defs = re.findall(r"^\w[\w ]*\b(__ht\w+)\(", code, re.M)
        check(len(defs) == len(set(defs)) and len(defs) >= 20, "each helper is written once (%d)" % len(defs))
        compile_ok(code, "all_blocks")
        print("     (%d block uses)" % count)

        # a sensor used only inside a My Block and inside a parallel task
        compass = one("nxt_ht_compass", [("S", "2")])
        pir = one("nxt_ht_pir", [("S", "3")])
        show = lambda v: one("nxt_disp_num", [("LINE", "LCD_LINE1")], '<value name="VAL">%s</value>' % v)
        code = load(pg,
            one("rcx_task_main", [], '<statement name="DO"><block type="procedures_callnoreturn">'
                '<mutation name="look"></mutation><next>'
                '<block type="rcx_parallel"><statement name="A">%s</statement>'
                '<statement name="B">%s</statement></block></next></block></statement>'
                % (show(pir), show(compass)))
            + '<block type="procedures_defnoreturn" x="20" y="200"><field name="NAME">look</field>'
              '<statement name="STACK">%s</statement></block>' % show(compass))
        compile_ok(code, "myblock_and_task")

        code = load(pg, one("rcx_task_main", [], '<statement name="DO">%s</statement>'
                            % show(one("nxt_sensor_value", [("S", "1")]))))
        check("__ht" not in code, "a program without HiTechnic blocks gets no helpers")

        # registers from NXC's own headers (HTBAR_REG_*) and HiTechnic's guides;
        # each pair of cases keeps different numbers in neighbouring registers
        baro = {0x02: {0x42: [0xFF, 0xCB], 0x44: [0x74, 0xE1]}}   # -5.3 C, 29.921 inHg
        analog = {0x02: {0x44: [200, 3]}, 0x10: {0x42: [100, 1]}}
        seeker = {0x10: {0x43: [11], 0x4C: [33]}}     # DC eyes 0x43.., AC eyes 0x4A..
        for name, t, fields, mem, want in (
                ("temperature", "baro", [("PART", "0x42")], baro, -53),
                ("pressure", "baro", [("PART", "0x44")], baro, 29921),
                ("pir", "pir", [], {0x02: {0x42: [0xF6]}}, -10),
                ("prototype A1", "proto", [("A", "1")], analog, 803),
                ("superpro A0", "superpro", [("A", "0")], analog, 401),
                ("seeker eye 1 DC", "strength", [("N", "1"), ("MODE", "DC")], seeker, 11),
                ("seeker eye 3 AC", "strength", [("N", "3"), ("MODE", "AC")], seeker, 33)):
            used = one("nxt_ht_" + t, [("S", "1")] + fields)
            code = load(pg, one("rcx_task_main", [], '<statement name="DO">%s</statement>' % show(used)))
            lines = nxc_sim.run(code, WORK, mem)
            check("OUT %d" % want in lines, "%s reads %d %s" % (name, want, lines))

        # the compass is calibrated with 'C' and then 0 in its command register
        cal = lambda what: one("nxt_ht_compass_cal", [("S", "2"), ("WHAT", what)])
        code = load(pg, one("rcx_task_main", [], '<statement name="DO">%s</statement>'
                            % cal("BEGIN").replace("</block>", "<next>%s</next></block>" % cal("END"))))
        writes = [l for l in nxc_sim.run(code, WORK) if l.startswith("W ")]
        check(writes == ["W 02 41 43", "W 02 41 00"], "compass calibration writes %s" % writes)

    check(not errs, "no page errors %s" % errs)
    b.close()

print("\nnxt_hitechnic: %s" % ("FALLA" if fails else "todo bien"))
sys.exit(1 if fails else 0)
