#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""NXT mindsensors blocks. Each block is put in a program, the NXC is compiled
with nbc and then run against a pretend bus (nxc_sim.py): the test looks at the
bytes that go out and at the number the program writes on the screen.

Addresses and registers are the ones of mindsensors' own libraries (EVShield,
mindsensorsPYB), their user guides and the ROBOTC driver suite."""

import os
import subprocess
import sys
import tempfile
from xml.sax.saxutils import escape

from playwright.sync_api import sync_playwright

import nxc_sim
import paths

WORK = tempfile.mkdtemp(prefix="nxtms-")
fails = []


def check(ok, what):
    if not ok:
        fails.append(what)
        print("FAIL " + what)
    elif "-v" in sys.argv:
        print("ok   " + what)


# ---- blocks as Blockly XML ---------------------------------------------------
def block(kind, fields=None, values=None, statements=None, after=""):
    out = '<block type="%s">' % kind
    for name, v in (fields or {}).items():
        out += '<field name="%s">%s</field>' % (name, escape(str(v)))
    for name, v in (values or {}).items():
        out += '<value name="%s">%s</value>' % (name, num(v) if isinstance(v, int) else v)
    for name, v in (statements or {}).items():
        out += '<statement name="%s">%s</statement>' % (name, v)
    if after:
        out += "<next>%s</next>" % after
    return out + "</block>"


def num(n):
    return block("math_number", {"NUM": n})


def ms(kind, after="", port=1, values=None, **fields):
    return block("nxt_ms_" + kind, dict(S=port, **fields), values, after=after)


def show(value, after=""):
    return block("nxt_disp_num", {"LINE": "LCD_LINE1"}, {"VAL": value}, after=after)


def yes(condition):
    """Writes 1 or 0."""
    return block("rcx_if_else", values={"COND": condition},
                 statements={"DO": show(1), "ELSE": show(0)})


def program(statements):
    return ('<xml xmlns="https://developers.google.com/blockly/xml">'
            '<block type="rcx_task_main" x="40" y="40"><statement name="DO">%s'
            "</statement></block></xml>" % statements)


# ---- the cases: name, blocks, what the device holds, what must happen ---------
CASES = []


def case(name, blocks, want=(), mem=None, raw=0, dead=False, once=()):
    CASES.append((name, blocks, list(want), mem, raw, dead, list(once)))


# AbsoluteIMU, 0x22: tilt is a signed byte, 0 when level (user guide, ROBOTC driver)
for raw_tilt, degrees in ((0, 0), (64, 30), (192, -30), (128, -90)):
    case("imu tilt %d" % raw_tilt, show(ms("imu", WHAT="TILT", AXIS=0)),
         ["OUT %d" % degrees], {0x22: {0x42: [raw_tilt]}})
case("imu acceleration y", show(ms("imu", WHAT="ACCEL", AXIS=1)), ["OUT -1000"],
     {0x22: {0x47: [0x18, 0xFC]}})
case("imu gyro z", show(ms("imu", WHAT="GYRO", AXIS=2)), ["OUT -87"], {0x22: {0x57: [0xF0, 0xD8]}})
case("imu magnetic x", show(ms("imu", WHAT="MAG", AXIS=0)), ["OUT -100"], {0x22: {0x4D: [0x9C, 0xFF]}})
case("compass on port 3", show(ms("compass", port=3)), ["LOWSPEED 2", "OUT 300"],
     {0x22: {0x4B: [0x2C, 0x01]}})
case("compass calibration", ms("compass_cal", WHAT="BEGIN", after=ms("compass_cal", WHAT="END")),
     ["W 22 41 43", "W 22 41 63"])

# GlideWheel-AS angle sensor, 0x30
case("angle", show(ms("angle", WHAT="ANGLE")), ["OUT -100000"], {0x30: {0x42: [0x60, 0x79, 0xFE, 0xFF]}})
case("angle rpm", show(ms("angle", WHAT="SPEED")), ["OUT 300"], {0x30: {0x4A: [0x2C, 0x01]}})
case("angle reset", ms("angle_reset"), ["W 30 41 72"])

# IR thermometer 0x2A, in hundredths of a degree
case("object temperature", show(ms("irtemp", WHAT="TARGET")), ["OUT 37"], {0x2A: {0x44: [0x92, 0x0E]}})
case("room temperature below zero", show(ms("irtemp", WHAT="AMBIENT")), ["OUT -5"],
     {0x2A: {0x42: [0x0C, 0xFE]}})

# Line Leader 0x02 and light sensor array 0x14
case("line steering", show(ms("line")), ["OUT -10"], {0x02: {0x42: [0xF6]}})
case("line eye 3", show(ms("line_eye", N=3)), ["OUT 77"], {0x02: {0x4B: [77]}})
case("light array eye 8", show(ms("array_eye", N=8)), ["OUT 55"], {0x14: {0x49: [55]}})
case("calibrate line leader", ms("cal", DEV="0x02", WHAT="W"), ["W 02 41 57"])
case("calibrate light array", ms("cal", DEV="0x14", WHAT="B"), ["W 14 41 42"])

# distance, pressure, voltage, current
case("distance mm", show(ms("dist")), ["OUT 1000"], {0x02: {0x42: [0xE8, 0x03]}})
case("pressure absolute", show(ms("press", WHAT="ABS", after="")), ["W 18 41 6B", "W 18 47 65 00", "OUT 101"],
     {0x18: {0x43: [101, 0]}})
case("pressure gauge, set up once", show(ms("press", WHAT="REL"), show(ms("press", WHAT="REL"))),
     ["OUT -5", "OUT -5"], {0x18: {0x45: [0xFB, 0xFF]}}, once=["W 18 41 6B"])
case("voltage", show(ms("volt")), ["OUT 9000"], {0x26: {0x43: [0x28, 0x23]}})
case("current", show(ms("amp")), ["OUT -500"], {0x28: {0x43: [0x0C, 0xFE]}})

# SumoEyes and TouchMux are analog
case("sumo front", yes(ms("sumo", ZONE="FRONT", RANGE="true")), ["SUMO 0 1", "OUT 1"], raw=790)
case("sumo left", yes(ms("sumo", ZONE="LEFT", RANGE="false")), ["SUMO 0 0", "OUT 1"], raw=337)
case("sumo left is not front", yes(ms("sumo", ZONE="FRONT", RANGE="false")), ["OUT 0"], raw=337)
for raw_touch, n, pressed in ((110, 1, 1), (110, 2, 0), (420, 2, 1), (750, 3, 1), (550, 3, 1),
                              (550, 1, 0), (1023, 1, 0)):
    case("touchmux raw %d touch %d" % (raw_touch, n), yes(ms("touchmux", N=n)),
         ["TYPE 0 6", "OUT %d" % pressed], raw=raw_touch)

# NXTCam 0x02
BLOBS = {0x02: {0x42: [2], 0x43: [1, 0, 0, 9, 9], 0x48: [3, 10, 20, 30, 60]}}
case("camera count starts tracking", show(ms("cam_count"), show(ms("cam_count"))),
     ["W 02 41 44", "W 02 41 41", "W 02 41 42", "W 02 41 45", "W 02 41 4A", "OUT 2", "W 02 41 4B", "OUT 2"],
     BLOBS, once=["W 02 41 45"])
case("camera line mode", ms("cam_mode", WHAT="LINES", after=show(ms("cam_count"))),
     ["W 02 41 44", "W 02 41 58", "W 02 41 4C", "W 02 41 45", "OUT 2"], BLOBS, once=["W 02 41 45"])
for what, value in (("COLOR", 3), ("X", 20), ("Y", 40), ("WIDTH", 20), ("HEIGHT", 40)):
    case("camera object " + what, show(ms("cam_object", N=2, WHAT=what)), ["OUT %d" % value], BLOBS)
case("camera object that is not there", show(ms("cam_object", N=5, WHAT="X")), ["OUT 0"], BLOBS)

# NXTCam5: one order per mode, and reading afterwards does not start the old tracking again
for mode, order in (("OBJECTS", "42"), ("LINES", "4C"), ("FACES", "46"), ("EYES", "65"), ("PHOTO", "50"),
                    ("VIDEO", "4D"), ("LOOP", "52")):
    case("nxtcam5 " + mode, ms("cam5_mode", WHAT=mode, after=show(ms("cam_count"))),
         ["W 02 41 " + order, "W 02 41 4A", "OUT 2"], BLOBS)

case("matrix row", ms("matrix_line", WHICH="ROW", N=3, values={"BITS": 255}), ["W 22 45 03 00 FF", "W 22 41 52"])
case("matrix column", ms("matrix_line", WHICH="COLUMN", N=5, values={"BITS": 129}), ["W 22 45 00 05 81", "W 22 41 43"])
case("matrix mirror", ms("matrix_mirror"), ["W 22 41 56"])
case("matrix heart", ms("matrix_symbol", NAME="HEART"),
     ["W 22 45 00 00 00", "W 22 41 52", "W 22 45 01 00 66", "W 22 45 02 00 FF", "W 22 45 07 00 18", "W 22 41 52"])
case("matrix number 42", ms("matrix_number", values={"N": 42}),
     ["W 22 42 02 00 34", "W 22 41 46", "W 22 42 02 00 32", "W 22 41 46"])
case("matrix word", ms("matrix_word", TEXT="OK"),
     ["W 22 42 02 00 4F", "W 22 41 46", "W 22 42 02 00 4B", "W 22 41 46"])

LINE = {0x02: {0x43: [45], 0x44: [0x18]}}
case("line position", show(ms("line_info", WHAT="POS")), ["OUT 45"], LINE)
case("line eyes", show(ms("line_info", WHAT="BITS")), ["OUT 24"], LINE)
for name, order in (("SNAP", "53"), ("WHITE", "49"), ("BLACK", "52"), ("WAKE", "50"), ("SLEEP", "44")):
    case("line command " + name, ms("line_do", WHAT=name), ["W 02 41 " + order])

# NumericPad 0xB4: bit 7 is the key 5
PAD5 = {0xB4: {0x00: [0x80, 0x00]}}
case("numpad key 5", yes(ms("key", KEY="5")), ["W B4 41 0F 0A 0F 0A 0F 0A 0F 0A 0F", "OUT 1"], PAD5)
case("numpad key #", yes(ms("key", KEY="#")), ["OUT 0"], PAD5)
case("numpad number", show(ms("number"), show(ms("number"))), ["OUT 5", "OUT 5"], PAD5,
     once=["W B4 7B 0B"])
case("numpad nothing", show(ms("number")), ["OUT -1"])

# RFID 0x22
case("rfid tag", show(ms("rfid")), ["OUT 305419896"], {0x22: {0x44: [0x78, 0x56, 0x34, 0x12]}})
case("rfid clear", ms("rfid_clear"), ["W 22 41 43"])

# PSP-Nx 0x02: buttons read 0 when pressed
PSP = {0x02: {0x42: [0xEF, 0xBF, 255, 0, 128, 64]}}
case("psp up", yes(ms("psp_button", BTN="4")), ["W 02 41 49", "OUT 1"], PSP)
case("psp triangle", yes(ms("psp_button", BTN="12")), ["OUT 0"], PSP)
case("psp cross", yes(ms("psp_button", BTN="14")), ["OUT 1"], PSP)
for side, axis, value in (("0", "0", 99), ("0", "1", -100), ("1", "0", 0), ("1", "1", -50)):
    case("psp stick %s %s" % (side, axis), show(ms("psp_stick", SIDE=side, AXIS=axis)),
         ["OUT %d" % value], PSP)
PRESS = {0x02: {0x4A: [255], 0x52: [128], 0x55: [51]}}
for what, button, value in (("up", "4", 100), ("triangle", "12", 50), ("square", "15", 20)):
    case("psp pressure " + what, show(ms("psp_pressure", BTN=button)), ["W 02 41 49", "OUT %d" % value], PRESS)
case("psp missing: no button", yes(ms("psp_button", BTN="4")), ["OUT 0"], dead=True)
case("psp missing: stick at rest", show(ms("psp_stick", SIDE="0", AXIS="0")), ["OUT 0"], dead=True)

# EV3 sensors on an NXT: multiplexer 0xA0/A2/A4 and single adapter 0x32
case("mux colour, mode set once", show(ms("mux_value", CH=2, WHAT="COLOR"),
     show(ms("mux_value", CH=2, WHAT="COLOR"))), ["W A2 52 02", "OUT 5", "OUT 5"],
     {0xA2: {0x54: [5]}}, once=["W A2 52 02"])
case("mux distance cm", show(ms("mux_value", CH=1, WHAT="DISTANCE")), ["W A0 52 00", "OUT 123"],
     {0xA0: {0x54: [0xD2, 0x04]}})
case("mux gyro angle", show(ms("mux_value", CH=3, WHAT="ANGLE")), ["OUT -100"],
     {0xA4: {0x54: [0x9C, 0xFF]}})
case("mux touch", yes(ms("mux_touch", CH=1)), ["W A0 52 0F", "OUT 1"], {0xA0: {0x54: [1]}})
case("adapter gyro speed", show(ms("ev3_value", WHAT="RATE")), ["W 32 52 01", "OUT 16"],
     {0x32: {0x54: [0x10, 0x00]}})
case("adapter touch", yes(ms("ev3_touch")), ["W 32 52 0F", "OUT 0"])

# Grove adapter 0x42
case("grove value", show(ms("grove_value")), ["W 42 42 01", "OUT 1023"], {0x42: {0x44: [0xFF, 0x03]}})
case("grove is on", yes(ms("grove_on")), ["OUT 1"], {0x42: {0x44: [0xFF, 0x03]}})
case("grove output", ms("grove_out", WHAT="true", after=ms("grove_out", WHAT="false")),
     ["W 42 42 03", "W 42 42 02"])
case("grove i2c read", show(ms("grove_read", values={"ADDRESS": 82, "REGISTER": 12})),
     ["W 42 41 50", "W 42 42 04", "W 42 47 52 01 0C", "W 42 41 52", "OUT 9"], {0x42: {0x4A: [9]}})
case("grove i2c write", ms("grove_write", values={"ADDRESS": 82, "REGISTER": 1, "VALUE": 200}),
     ["W 42 41 54", "W 42 42 04", "W 42 6A 52 01 01", "W 42 6D C8"])

# NXTServo 0xB0
case("servo position", ms("servo_pos", SERVO=2, values={"US": 1500}), ["W B0 44 DC 05"])
case("servo position limited", ms("servo_pos", SERVO=1, values={"US": 3000}), ["W B0 42 C4 09"])
case("servo position 0 releases", ms("servo_pos", SERVO=1, values={"US": 0}), ["W B0 42 00 00"])
case("continuous servo", ms("servo_run", SERVO=1, values={"PCT": 50}), ["W B0 42 D6 06"])
case("servo speed", ms("servo_speed", SERVO=8, values={"SPEED": 20}), ["W B0 59 14"])
case("servo release", ms("servo_off", SERVO=3), ["W B0 46 00 00"])
case("servo battery", show(ms("servo_batt")), ["OUT 7400"], {0xB0: {0x62: [200]}})
# older firmware keeps the voltage in 0x41 (ev3dev driver, modes V3 and OLD)
case("servo battery old firmware", show(ms("servo_batt")), ["OUT 6290"], {0xB0: {0x41: [170]}})

# PFMate 0x48
case("pf motor A", ms("pf_run", CH=1, OUT=1, values={"SPEED": 7}),
     ["W 48 42 01 01 01 07 0F 00", "W 48 41 47"])
case("pf motor B back", ms("pf_run", CH=2, OUT=2, values={"SPEED": -3}), ["W 48 42 02 02 0F 00 02 03"])
case("pf both stop", ms("pf_run", CH=3, OUT=0, values={"SPEED": 0}), ["W 48 42 03 00 00 00 00 00"])
case("pf brake", ms("pf_brake", CH=4, OUT=0), ["W 48 42 04 00 03 00 03 00", "W 48 41 47"])

# NXTMMX 0x06
case("mmx run backwards", ms("mmx_run", M=1, values={"SPEED": -50}),
     ["W 06 42 00 00 00 00 CE 00 00 81"])
case("mmx run limited to 100", ms("mmx_run", M=2, values={"SPEED": 150}),
     ["W 06 4A 00 00 00 00 64 00 00 81"])
case("mmx turn", ms("mmx_turn", M=1, values={"DEG": 360, "SPEED": 50}),
     ["W 06 42 68 01 00 00 32 00 00 9D"])
case("mmx turn back", ms("mmx_turn", M=2, values={"DEG": -360, "SPEED": 50}),
     ["W 06 4A 98 FE FF FF CE 00 00 9D"])
case("mmx stop brake", ms("mmx_stop", M=1, HOW="BRAKE"), ["W 06 41 41"])
case("mmx stop float both", ms("mmx_stop", M=3, HOW="FLOAT"), ["W 06 41 63"])
case("mmx angle", show(ms("mmx_angle", M=2)), ["OUT -360"], {0x06: {0x66: [0x98, 0xFE, 0xFF, 0xFF]}})
case("mmx reset", ms("mmx_reset", M=1, after=ms("mmx_reset", M=2)), ["W 06 41 72", "W 06 41 73"])

# LED matrix 0x22 and RGB strip 0x2C
case("matrix character", ms("matrix_char", CHAR="A"), ["W 22 42 02 00 41", "W 22 41 46"])
case("matrix letter the font does not have", ms("matrix_char", CHAR="\u00f1"), ["W 22 42 02 00 3F", "W 22 41 46"])
case("matrix dot", ms("matrix_dot", ROW=2, COL=3, ON=1), ["W 22 45 02 03 01", "W 22 41 50"])
case("matrix clear", ms("matrix_clear"), ["W 22 42 02 00 20", "W 22 41 46"])
case("rgb led", ms("rgb", values={"LED": 1, "R": 255, "G": 0, "B": 128},
     after=ms("rgb", values={"LED": 60, "R": 1, "G": 2, "B": 3})),
     ["W 2C 41 53 FF 00 80 00 01", "W 2C 41 53 01 02 03 3B 01"])      # as in mindsensors' guide
case("rgb all off", ms("rgb_off"), ["W 2C 41 53 00 00 00 00 00", "W 2C 41 53 00 00 00 3B 01"])


# fingerprint reader 0x62 (mindsensors' EV3FPS library): 0x42 matched, 0x43 busy,
# 0x44 finger number, 0x45 how many are saved; commands E learn, D delete, R all
FPS = {0x62: {0x42: [3], 0x45: [7]}}
case("finger matched", show(ms("finger")), ["OUT 3"], FPS)
case("fingers saved", show(ms("finger_count")), ["OUT 7"], FPS)
case("finger learn", ms("finger_learn", values={"N": 5}), ["W 62 44 05", "W 62 41 45"])
case("finger forget", ms("finger_delete", values={"N": 2}), ["W 62 44 02", "W 62 41 44"])
case("finger forget all", ms("finger_clear"), ["W 62 41 52"])

# Grove sensors picked from the list (adapter 0x42, analog reading at 0x44)
def grove(raw_value):
    return {0x42: {0x44: [raw_value % 256, raw_value // 256]}}


for what, raw_value, out in (
        ("LIGHT", 1023, 100), ("SOUND", 512, 50), ("MOISTURE", 0, 0), ("WATER", 1023, 0), ("WATER", 0, 100),
        ("TEMP", 256, 4), ("TEMP", 512, 25), ("TEMP", 768, 50), ("TEMP", 128, -11), ("TEMP", 0, 0),
        ("TEMP", 1023, 0), ("JOY", 798, 100), ("JOY", 206, -100), ("JOY", 502, 0), ("JOY", 1023, 0),
        ("GAS", 700, 700), ("AIR", 300, 300), ("ALCOHOL", 20, 20), ("ELECTRIC", 5, 5), ("UV", 90, 90),
        ("PH", 1023, 5000)):
    case("grove %s raw %d" % (what, raw_value), show(ms("grove_sensor", WHAT=what)), ["OUT %d" % out],
         grove(raw_value))
for what, raw_value, out in (("BUTTON", 1023, 1), ("BUTTON", 3, 0), ("TOUCH", 1023, 1), ("SWITCH", 3, 0),
                             ("IR", 0, 1), ("IR", 1023, 0), ("JOYPRESS", 1023, 1), ("JOYPRESS", 798, 0)):
    case("grove %s is %d at %d" % (what, out, raw_value), yes(ms("grove_is", WHAT=what)), ["OUT %d" % out],
         grove(raw_value))
# the digital light sensor (TSL2561, I2C 0x52): powered once, then read
LUX = {0x42: {0x4A: [0xD2, 0x04], 0x4C: [56, 0]}}
case("grove digital light", show(ms("grove_sensor", WHAT="DLIGHT"), show(ms("grove_sensor", WHAT="DLIGHT_IR"))),
     ["W 42 41 54", "W 42 6A 52 01 80", "W 42 6D 03", "W 42 41 50", "W 42 43 32", "W 42 47 52 04 8C",
      "W 42 41 52", "OUT 1234", "OUT 56"], LUX, once=["W 42 47 52 04 8C"])

def in_order(lines, want):
    rest = iter(lines)
    return all(w in rest for w in want)


def nbc(code, name):
    src = os.path.join(WORK, "s.nxc")
    out = os.path.join(WORK, "s.rxe")
    if os.path.exists(out):
        os.remove(out)
    with open(src, "w") as fh:
        fh.write(code)
    r = subprocess.run([paths.compiler("nbc"), "-O=" + out, src], capture_output=True, text=True, cwd=WORK)
    ok = os.path.exists(out)
    check(ok, "nbc compiles " + name + ("" if ok else ": " + " | ".join(
        l for l in (r.stdout + r.stderr).splitlines() if not l.startswith("# Status"))[:400]))
    return ok


with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 860})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    pg.goto(paths.PAGE)
    pg.wait_for_function("window.__ready === true", timeout=20000)
    pg.wait_for_timeout(1000)
    pg.get_by_text("NXC · NXT").click()
    pg.wait_for_timeout(800)

    def generate(xml):
        pg.evaluate("""(xml) => { const ws = window.__ws; ws.clear();
            Blockly.Xml.domToWorkspace(Blockly.utils.xml.textToDom(xml), ws); }""", xml)
        pg.wait_for_timeout(120)
        return pg.evaluate("window.__nqc()")

    everything = []
    for name, blocks, want, mem, raw, dead, once in CASES:
        try:
            code = generate(program(blocks))
            if not nbc(code, name):
                continue
            lines = nxc_sim.run(code, WORK, mem, raw, dead)
        except Exception as e:                      # a missing block lands here
            check(False, "%s: %s" % (name, str(e).splitlines()[0][:200]))
            continue
        bad = [l for l in lines if l in ("HANG", "TOO LONG")]
        check(in_order(lines, want) and not bad, "%s: wanted %s, got %s" % (name, want, lines[:14]))
        for w in once:
            check(lines.count(w) == 1, "%s: %r once, got %d" % (name, w, lines.count(w)))
        everything.append(blocks)

    # one program with every block in it: the helpers must not trip over each other
    chained = ""
    for blocks in reversed(everything):
        chained = block("rcx_repeat", values={"TIMES": 1}, statements={"DO": blocks}, after=chained)
    if chained:
        nbc(generate(program(chained)), "every block together")

    # the palette
    names = pg.eval_on_selector_all(".blocklyToolboxCategoryLabel", "els => els.map(e => e.textContent)")
    check("mindsensors" in names, "NXT palette has a mindsensors category")
    if "mindsensors" in names:
        pg.locator(".blocklyToolboxCategory").nth(names.index("mindsensors")).click()
        pg.wait_for_timeout(1200)
        flyout = pg.evaluate("""() => Blockly.getMainWorkspace().getFlyout().getWorkspace()
            .getTopBlocks().map(b => b.type)""")
        defined = pg.evaluate("Object.keys(Blockly.Blocks).filter(t => t.startsWith('nxt_ms_'))")
        check(defined and sorted(set(flyout)) == sorted(defined),
              "every mindsensors block is in the palette; missing %s" % sorted(set(defined) - set(flyout)))
        heights = pg.eval_on_selector_all(".blocklyToolboxCategoryLabel", "els => els.map(e => e.offsetHeight)")
        check(heights[names.index("mindsensors")] <= heights[names.index("Events")],
              "the category name fits on one line: %s" % heights)
        pg.screenshot(path=paths.shot("nxt_mindsensors.png"))
    check(not errs, "no page errors %s" % errs[:5])
    b.close()

print("\nnxt_mindsensors: %d cases, %s" % (len(CASES), "%d FAIL" % len(fails) if fails else "todo bien"))
sys.exit(1 if fails else 0)
