#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""My Blocks with inputs: the function has to declare them, in NQC and NXC,
and the real compiler has to take the program. Blockly 13 dropped getVars(),
and every input vanished from the definition without an error on the page."""

import os
import subprocess
import tempfile

from playwright.sync_api import sync_playwright

import paths

WORK = tempfile.mkdtemp(prefix="mbi-")
NUM = '<block type="math_number"><field name="NUM">%d</field></block>'
VAR = '<block type="variables_get"><field name="VAR" id="%s">%s</field></block>'


def program(mode):
    defs = ('<block type="procedures_defnoreturn" x="520" y="40"><mutation>'
            '<arg name="low" varid="a"/><arg name="high" varid="b"/></mutation>'
            '<field name="NAME">keep</field><statement name="STACK">'
            '<block type="variables_set"><field name="VAR" id="t">total</field>'
            '<value name="VALUE"><block type="rcx_arith"><field name="OP">+</field>'
            '<value name="A">' + VAR % ("a", "low") + '</value>'
            '<value name="B">' + VAR % ("b", "high") + '</value></block></value>'
            '</block></statement></block>')
    call = ('<block type="procedures_callnoreturn"><mutation name="keep">'
            '<arg name="low"/><arg name="high"/></mutation>'
            '<value name="ARG0">' + NUM % 10 + '</value>'
            '<value name="ARG1">' + NUM % 20 + '</value>%s</block>')
    after = ""
    if mode == "nxc":
        defs += ('<block type="procedures_defreturn" x="520" y="300"><mutation>'
                 '<arg name="low" varid="a"/></mutation>'
                 '<field name="NAME">same</field>'
                 '<value name="RETURN">' + VAR % ("a", "low") + '</value></block>')
        after = ('<next><block type="variables_set"><field name="VAR" id="t">total</field>'
                 '<value name="VALUE"><block type="procedures_callreturn">'
                 '<mutation name="same"><arg name="low"/></mutation>'
                 '<value name="ARG0">' + NUM % 7 + '</value></block></value></block></next>')
    return ('<xml xmlns="https://developers.google.com/blockly/xml"><variables>'
            '<variable id="a">low</variable><variable id="b">high</variable>'
            '<variable id="t">total</variable></variables>' + defs +
            '<block type="rcx_task_main" x="40" y="40"><statement name="DO">' +
            call % after + '</statement></block></xml>')


def compile_it(mode, code):
    src = os.path.join(WORK, "p." + mode)
    out = os.path.join(WORK, "p.rxe" if mode == "nxc" else "p.rcx")
    with open(src, "w") as fh:
        fh.write(code)
    cmd = ([paths.compiler("nbc"), "-O=" + out, src] if mode == "nxc"
           else [paths.compiler("nqc"), "-TRCX2", "-O" + out, src])
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=WORK)
    return os.path.exists(out), (r.stdout + r.stderr).strip()[:300]


def main():
    bad = 0
    with sync_playwright() as pw:
        page = pw.chromium.launch().new_page()
        page.goto(paths.PAGE)
        page.wait_for_function("window.__ready === true")
        for mode in ("nqc", "nxc"):
            page.click("#mNxc" if mode == "nxc" else "#mNqc")
            page.wait_for_function("window.__mode() === '%s'" % mode)
            page.evaluate("""(x) => { window.__ws.clear(); Blockly.Xml.domToWorkspace(
                Blockly.utils.xml.textToDom(x), window.__ws); }""", program(mode))
            page.wait_for_timeout(200)
            code = page.evaluate("window.__code()")
            want = ["void keep(int low, int high)", "keep(10, 20);"]
            if mode == "nxc":
                want += ["int same(int low)", "same(7)"]
            missing = [w for w in want if w not in code]
            ok, info = compile_it(mode, code)
            if missing or not ok:
                bad += 1
                print("%s FAIL  missing %s  %s\n%s" % (mode, missing, info, code))
            else:
                print("%s OK    inputs declared, and it compiles" % mode)
    raise SystemExit(1 if bad else 0)


main()
