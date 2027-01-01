#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The mindsensors blocks of the SPIKE Prime and Robot Inventor pages.

IrTracker and SumoEyes answer as Powered Up sensors, the TFT screen is a
serial device. The stubs play the device; the bytes are the ones in
mindsensors' own Pybricks libraries. None of it has met the real hardware.
"""

import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "stubs"))

import pybricks                                   # noqa: E402
from pybricks import iodevices                    # noqa: E402
from gen import dev, xml, blk, chain, n           # noqa: E402

FOLDER = "file://" + os.path.dirname(HERE) + "/"
bad = 0


def check(name, ok, detail=""):
    global bad
    if ok:
        print("%-34s OK" % name)
    else:
        bad += 1
        print("%-34s FALLO  %s" % (name, detail))


def pr(value_block):
    """print() of a value block: the hubs have no screen to print on."""
    return '<block type="pb_print_term"><value name="WHAT">%s</value></block>' % value_block


def execute(source, pup=None, screen=None):
    pybricks.reset_log()
    iodevices.PUP.clear()
    iodevices.PUP.update(pup or {})
    iodevices.SCREEN.clear()
    iodevices.SCREEN.update(screen or {})
    def log_print(*values, **_):
        pybricks.LOG.append(("print",) + tuple(str(v) for v in values))

    exec(compile(source, "<generated>", "exec"), {"__name__": "__main__", "print": log_print})
    return [list(e) for e in pybricks.LOG]


def printed(log):
    return [e[-1] for e in log if e[0] in ("print", "screen_print", "hub_print")]


def sent(log):
    return [e[2] for e in log if e[0] == "uart_write"]


def le(*values):
    return [b for v in values for b in (v & 255, v >> 8)]


def block(kind, fields=None, values=None):
    f = {"DEV": "x"}
    f.update(fields or {})
    return blk(kind, f, values)


def word(text):
    return '<shadow type="pb_text"><field name="TEXT">%s</field></shadow>' % text


def say(text):
    return ('<block type="pb_tft_print"><field name="DEV">x</field><value name="WHAT">%s'
            "</value></block>" % word(text))


RED, BLACK, GREEN = 0xF800, 0x0000, 0x07E0

# name, block type, fields, number inputs, command bytes after the leading 0x01
DRAWING = [
    ("clear", "pb_tft_clear", {}, {}, [0x00]),
    ("cursor", "pb_tft_cursor", {}, {"X": 300, "Y": 10}, [0x18] + le(300, 10)),
    ("colour", "pb_tft_color", {"FG": "0xF800", "BG": "0x07E0"}, {}, [0x07] + le(RED, GREEN)),
    ("font", "pb_tft_font", {}, {"FONT": 2, "SIZE": 3}, [0x06, 3, 2]),
    ("rotation", "pb_tft_rotation", {"TURN": "2"}, {}, [0x08, 2]),
    ("line", "pb_tft_line", {"COLOR": "0xF800"}, {"X1": 1, "Y1": 2, "X2": 200, "Y2": 300},
     [0x0C] + le(1, 2, 200, 300, RED)),
    ("pixel", "pb_tft_pixel", {"COLOR": "0xF800"}, {"X": 5, "Y": 6}, [0x10] + le(5, 6, RED)),
    ("circle filled", "pb_tft_circle", {"FILL": "1", "COLOR": "0xF800"}, {"X": 140, "Y": 103, "R": 4},
     [0x43] + le(140, 103) + [4] + le(RED)),
    ("circle outline", "pb_tft_circle", {"FILL": "0", "COLOR": "0xF800"}, {"X": 140, "Y": 103, "R": 4},
     [0x03] + le(140, 103) + [4] + le(RED)),
    ("rectangle filled", "pb_tft_rect", {"FILL": "1", "COLOR": "0xF800"},
     {"X": 10, "Y": 20, "W": 100, "H": 50, "R": 0}, [0x4F] + le(10, 20, 100, 50, RED)),
    ("rectangle outline", "pb_tft_rect", {"FILL": "0", "COLOR": "0xF800"},
     {"X": 10, "Y": 20, "W": 100, "H": 50, "R": 0}, [0x0F] + le(10, 20, 100, 50, RED)),
    ("rounded filled", "pb_tft_rect", {"FILL": "1", "COLOR": "0xF800"},
     {"X": 10, "Y": 20, "W": 100, "H": 50, "R": 8}, [0x59] + le(10, 20, 100, 50) + [8] + le(RED)),
    ("rounded outline", "pb_tft_rect", {"FILL": "0", "COLOR": "0xF800"},
     {"X": 10, "Y": 20, "W": 100, "H": 50, "R": 8}, [0x19] + le(10, 20, 100, 50) + [8] + le(RED)),
    ("triangle filled", "pb_tft_triangle", {"FILL": "1", "COLOR": "0xF800"},
     {"X1": 1, "Y1": 2, "X2": 3, "Y2": 4, "X3": 5, "Y3": 6}, [0x4E] + le(1, 2, 3, 4, 5, 6, RED)),
    ("triangle outline", "pb_tft_triangle", {"FILL": "0", "COLOR": "0xF800"},
     {"X1": 1, "Y1": 2, "X2": 3, "Y2": 4, "X3": 5, "Y3": 6}, [0x0E] + le(1, 2, 3, 4, 5, 6, RED)),
    ("bitmap", "pb_tft_bitmap", {"FILE": "a.bin"}, {"X": 0, "Y": 0},
     [0x0B] + le(0, 0) + [0] + list(b"a.bin") + [0x0D]),
    ("invert", "pb_tft_mode", {"WHAT": "0x12"}, {}, [0x12]),
    ("demo", "pb_tft_mode", {"WHAT": "0x04"}, {}, [0x04]),
]


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for page_name in ("inventor-blocks.html", "spike-blocks.html"):
            page = br.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)[:200]))
            page.goto(FOLDER + page_name)
            page.wait_for_function("window.__ready === true")
            page.wait_for_timeout(250)

            def run(name, kind, body, **stubs):
                try:
                    source = page.evaluate("x => window.__load(x)", xml(body, [dev(kind, "x", "A")]))
                    if "# ERROR" in source:
                        raise RuntimeError(source)
                    if not page.evaluate("s => window.__compile(s).then(r => r.status === 0)", source):
                        raise RuntimeError("mpy-cross refused it:\n" + source)
                    return execute(source, **stubs)
                except Exception as e:              # noqa: BLE001
                    check(name, False, "%s: %s" % (type(e).__name__, str(e)[:900]))
                    return None

            for name, mode_field, want in (("IrTracker steady IR", "0", "90"),
                                           ("IrTracker 600 Hz", "1", "180"),
                                           ("IrTracker 1200 Hz", "2", "270")):
                log = run(name, "spirt", pr(block("pb_sp_irtracker", {"WHAT": mode_field})),
                          pup={("A", 5): (90, 180, 270, 0)})
                if log is not None:
                    check(name, ["pup_read", "A", 5] in log and want in str(printed(log)), log)

            for name, mode, want in (("SumoEyes long range", "0", "2"),
                                     ("SumoEyes short range", "1", "1")):
                log = run(name, "spsumo", pr(block("pb_sp_sumo", {"RANGE": mode})),
                          pup={("A", 0): (2,), ("A", 1): (1,)})
                if log is not None:
                    check(name, ["pup_read", "A", int(mode)] in log and want in str(printed(log)), log)

            for name, unit, want in (("laser distance mm", "1", "254"),
                                     ("laser distance cm", "10", "25.4"),
                                     ("laser distance inch", "25.4", "10.0")):
                log = run(name, "sptof", pr(block("pb_sp_tof", {"UNIT": unit})),
                          pup={("A", 5): (0, 254, 0, 0)})
                if log is not None:
                    check(name, ["pup_read", "A", 5] in log and want in printed(log), log)

            for name, relay, state, data in (("relay 1 on", "0", "1", [0x21, 0]),
                                             ("relay 2 on", "1", "1", [0, 0x21]),
                                             ("relay 1 off", "0", "0", [0x20, 0])):
                log = run(name, "sprelay", block("pb_sp_relay_set", {"RELAY": relay, "STATE": state}))
                if log is not None:
                    check(name, ["pup_write", "A", 2, data + [0] * 7] in log, log)

            log = run("relay 2 state", "sprelay", pr(block("pb_sp_relay", {"RELAY": "1"})),
                      pup={("A", 0): (0, 1)})
            if log is not None:
                check("relay 2 state", ["pup_read", "A", 0] in log and "1" in printed(log), log)

            for name, servo, angle, data in (("servo 1 to 90", "1", 90, [0x31, 90]),
                                             ("servo 3 to -90", "3", -90, [0x33, -90])):
                log = run(name, "spservo", block("pb_sp_servo_set", {"SERVO": servo}, {"POS": angle}))
                if log is not None:
                    check(name, ["pup_write", "A", 0, data] in log, log)

            log = run("servo 3 position", "spservo", pr(block("pb_sp_servo", {"SERVO": "3"})),
                      pup={("A", 2): (0, 0, 0, 0, 55)})
            if log is not None:
                check("servo 3 position", ["pup_read", "A", 2] in log and "55" in printed(log)
                      and log.index(["pup_read", "A", 0]) > log.index(["pup_read", "A", 2]), log)

            for name, number, want in (("keypad first key", "0", "7"), ("keypad second key", "1", "0")):
                log = run(name, "sppad", pr(block("pb_sp_key", {"N": number})), pup={("A", 5): (7, 0, 0, 0)})
                if log is not None:
                    check(name, ["pup_read", "A", 5] in log and want in printed(log), log)

            for name, want, pup in (("soil moisture", "37", {("A", 0): (37,)}),):
                log = run(name, "spsoil", pr(block("pb_sp_soil")), pup=pup)
                if log is not None:
                    check(name, ["pup_read", "A", 0] in log and want in printed(log), log)

            for name, order, byte in (("soil calibrate dry", "76", 76), ("soil calibrate wet", "72", 72),
                                      ("soil save calibration", "87", 87)):
                log = run(name, "spsoil", block("pb_sp_soil_cal", {"WHAT": order}))
                if log is not None:
                    check(name, ["pup_write", "A", 1, [byte]] in log, log)

            for name, scale, want in (("temperature C", "0", "23.45"), ("temperature F", "1", "74.21")):
                log = run(name, "sptemp", pr(block("pb_sp_temp", {"SCALE": scale})),
                          pup={("A", 5): (2345, 7421)})
                if log is not None:
                    check(name, ["pup_read", "A", 5] in log and want in printed(log), log)

            for name, state, want in (("pump on", "dc(-100)", ["dc", "A", -100]),
                                      ("pump off", "stop()", ["stop", "A"])):
                log = run(name, "sppump", block("pb_sp_pump", {"DO": state}))
                if log is not None:
                    check(name, want in log, log)

            for name, kind, fields, numbers, command in DRAWING:
                log = run("TFT " + name, "tft", block(kind, fields, numbers), screen={"A": (0, 0)})
                if log is not None:
                    check("TFT " + name, sent(log) == [[0x01] + command], sent(log))

            log = run("TFT print text", "tft", chain(say("Hi"), say("")), screen={"A": (0, 0)})
            if log is not None:
                check("TFT print text", sent(log) == [[1, 0x13, 72, 105, 13], [1, 0x13, 13]], sent(log))
                check("TFT opens with power", ["UARTDevice", "A", 115200, 1] in log, log)

            log = run("TFT print number", "tft",
                      '<block type="pb_tft_print"><field name="DEV">x</field><value name="WHAT">%s'
                      "</value></block>" % n(-5), screen={"A": (0, 0)})
            if log is not None:
                check("TFT print number", sent(log) == [[1, 0x13] + list(b"-5") + [13]], sent(log))

            for name, axis, want in (("TFT touch x", "0", "300"), ("TFT touch y", "1", "77")):
                log = run(name, "tft", pr(block("pb_tft_touch", {"AXIS": axis})), screen={"A": (300, 77)})
                if log is not None:
                    check(name, sent(log) == [[1, 2]] and want in str(printed(log)), log)

            # nothing on the port: an error, not a program that hangs
            try:
                source = page.evaluate("x => window.__load(x)",
                                       xml(block("pb_tft_clear"), [dev("tft", "x", "A")]))
                execute(source)
                check("TFT not connected", False, "no error")
            except OSError:
                check("TFT not connected", True)
            except Exception as e:                  # noqa: BLE001
                check("TFT not connected", False, str(e)[:300])

            cats = page.evaluate("""() => [...document.querySelectorAll('.blocklyToolboxCategoryLabel')]
                .map(e => e.textContent)""")
            check("mindsensors category", "mindsensors" in cats, cats)
            check("no page errors", not errors, errors)
            page.close()

        for other in ("pybricks", "technic", "boost", "essential", "city"):
            page = br.new_page()
            page.goto(FOLDER + other + "-blocks.html")
            page.wait_for_function("window.__ready === true")
            found = page.evaluate("""() => Object.keys(Blockly.Blocks).filter(
                t => /^pb_(sp_|tft|dev_sp|dev_tft)/.test(t))""")
            check("not on the %s page" % other, not found, found)
            page.close()
        br.close()

    print("\nFALLOS: %d" % bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
