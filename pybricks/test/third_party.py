#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The HiTechnic and mindsensors blocks of the EV3 page.

They talk to the sensors themselves (I2CDevice and AnalogSensor), so each
case gives the stubs the register bytes or millivolts a sensor would give,
runs the generated program, and checks the number it prints and what it
writes. Every program also goes through the page's own mpy-cross, the
compiler Run on EV3 uses.

Nothing here has met a real sensor: the registers are the ones in the
ev3dev drivers and in mindsensors' own Python library.
"""

import io
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "stubs"))

import pybricks                                   # noqa: E402
from pybricks import iodevices                    # noqa: E402
from gen import PAGE, HEAD, dev, xml, blk, pr, chain   # noqa: E402

bad = 0


def check(name, ok, detail=""):
    global bad
    if ok:
        print("%-34s OK" % name)
    else:
        bad += 1
        print("%-34s FALLO  %s" % (name, detail))


def le(value, size=2):
    return (value & ((1 << 8 * size) - 1)).to_bytes(size, "little")


def be(value, size=2):
    return (value & ((1 << 8 * size) - 1)).to_bytes(size, "big")


def at(address, regs, port="S1"):
    return {(port, address): regs}


def one(kind, block, fields=None, values=None):
    """A device of that kind on S1, and one block that uses it."""
    f = {"DEV": "x"}
    f.update(fields or {})
    return [dev(kind, "x", "S1")], blk(block, f, values)


def execute(source, memory=None, mv=None):
    pybricks.reset_log()
    iodevices.MEMORY.clear()
    for key, regs in (memory or {}).items():
        table = iodevices.MEMORY.setdefault(key, {})
        for reg, data in regs.items():
            for i, byte in enumerate(data):
                table[reg + i] = byte
    iodevices.MV.clear()
    iodevices.MV.update(mv or {})
    exec(compile(source, "<generated>", "exec"), {"__name__": "__main__"})
    return [list(e) for e in pybricks.LOG]


def printed(log):
    return [e[1] for e in log if e[0] == "screen_print"]


def writes(log):
    return [e[1:] for e in log if e[0] == "i2c_write"]


# name, kind, block, fields, memory, millivolts, printed
VALUES = [
    ("ht colour number", "htcolor", "pb_ht_color", {}, at(1, {0x42: b"\x05"}), {}, "5"),
    ("ht colour red", "htcolor", "pb_ht_rgb", {"WHAT": "0"}, at(1, {0x43: bytes([210, 20, 30])}), {}, "210"),
    ("ht colour blue", "htcolor", "pb_ht_rgb", {"WHAT": "2"}, at(1, {0x43: bytes([210, 20, 30])}), {}, "30"),
    ("ht compass", "htcompass", "pb_ht_compass", {}, at(1, {0x44: le(271)}), {}, "271"),
    ("ht accel positive", "htaccel", "pb_ht_accel", {"AXIS": "0"},
     at(1, {0x42: bytes([50, 0, 0, 1, 0, 0])}), {}, "201"),
    ("ht accel negative", "htaccel", "pb_ht_accel", {"AXIS": "2"},
     at(1, {0x42: bytes([0, 0, 0xCE, 0, 0, 2])}), {}, "-198"),
    ("ht angle", "htangle", "pb_ht_angle", {"WHAT": "ANGLE"}, at(1, {0x42: bytes([150, 1])}), {}, "301"),
    ("ht total angle negative", "htangle", "pb_ht_angle", {"WHAT": "TOTAL"},
     at(1, {0x44: be(-100000, 4)}), {}, "-100000"),
    ("ht angle speed", "htangle", "pb_ht_angle", {"WHAT": "SPEED"}, at(1, {0x48: be(-75)}), {}, "-75"),
    ("ht seeker AC", "htseeker", "pb_ht_seek", {"WHAT": "AC"}, at(8, {0x49: b"\x07"}), {}, "7"),
    ("ht seeker DC", "htseeker", "pb_ht_seek", {"WHAT": "DC"}, at(8, {0x42: b"\x03"}), {}, "3"),
    ("ht seeker AC eye 5", "htseeker", "pb_ht_strength", {"N": "5", "WHAT": "AC"},
     at(8, {0x49: bytes([5, 1, 2, 3, 4, 99])}), {}, "99"),
    ("ht seeker DC eye 1", "htseeker", "pb_ht_strength", {"N": "1", "WHAT": "DC"},
     at(8, {0x42: bytes([5, 11, 2, 3, 4, 5, 6])}), {}, "11"),
    ("ht pressure", "htbaro", "pb_ht_baro", {"WHAT": "PRESS"}, at(1, {0x42: be(29921)}), {}, "29.921"),
    ("ht temperature below zero", "htbaro", "pb_ht_baro", {"WHAT": "TEMP"}, at(1, {0x44: be(-53)}), {}, "-5.3"),
    ("ht pir negative", "htpir", "pb_ht_pir", {}, at(1, {0x42: bytes([0xF6])}), {}, "-10"),
    ("ht ir receiver ch 3 blue", "htirrec", "pb_ht_irrec", {"CH": "3", "OUT": "1"},
     at(1, {0x42: bytes([0, 0, 0, 0, 0, 0x9C, 0, 0])}), {}, "-100"),
    ("ht gyro still", "htgyro", "pb_ht_gyro", {}, {}, {"S1": 2400}, "0"),
    ("ht eopd long", "hteopd", "pb_ht_eopd", {"WHAT": "long"}, {}, {"S1": 800}, "40"),
    ("ht eopd short", "hteopd", "pb_ht_eopd", {"WHAT": "short"}, {}, {"S1": 1250}, "50"),
    ("ht force", "htforce", "pb_ht_force", {}, {}, {"S1": 2500}, "511"),
    ("ht magnetic", "htmag", "pb_ht_mag", {}, {}, {"S1": 5000}, "1023"),

    ("ms tilt level", "msimu", "pb_ms_imu", {"WHAT": "TILT", "AXIS": "0"}, at(0x11, {0x42: bytes([128, 0, 0])}), {}, "0"),
    ("ms tilt 30", "msimu", "pb_ms_imu", {"WHAT": "TILT", "AXIS": "1"}, at(0x11, {0x42: bytes([0, 64, 0])}), {}, "30"),
    ("ms tilt -30", "msimu", "pb_ms_imu", {"WHAT": "TILT", "AXIS": "2"}, at(0x11, {0x42: bytes([0, 0, 192])}), {}, "-30"),
    ("ms acceleration", "msimu", "pb_ms_imu", {"WHAT": "ACCEL", "AXIS": "1"}, at(0x11, {0x47: le(-981)}), {}, "-0.981"),
    ("ms gyro", "msimu", "pb_ms_imu", {"WHAT": "GYRO", "AXIS": "2"}, at(0x11, {0x57: le(8000)}), {}, "70.0"),
    ("ms magnetic", "msimu", "pb_ms_imu", {"WHAT": "MAG", "AXIS": "0"}, at(0x11, {0x4D: le(-321)}), {}, "-321"),
    ("ms compass", "msimu", "pb_ms_compass", {}, at(0x11, {0x4B: le(359)}), {}, "359"),
    ("ms angle negative", "msangle", "pb_ms_angle", {"WHAT": "ANGLE"}, at(0x18, {0x42: le(-7200, 4)}), {}, "-7200"),
    ("ms angle speed", "msangle", "pb_ms_angle", {"WHAT": "SPEED"}, at(0x18, {0x4A: le(-120)}), {}, "-120"),
    ("ms ir object", "msirtemp", "pb_ms_irtemp", {"WHAT": "TARGET"}, at(0x15, {0x44: le(3650)}), {}, "36.5"),
    ("ms ir room", "msirtemp", "pb_ms_irtemp", {"WHAT": "AMBIENT"}, at(0x15, {0x42: le(2150)}), {}, "21.5"),
    ("ms line steering", "msline", "pb_ms_line", {}, at(1, {0x42: bytes([0xD8])}), {}, "-40"),
    ("ms line eye 8", "msline", "pb_ms_line_eye", {"N": "8"}, at(1, {0x49: bytes([1, 2, 3, 4, 5, 6, 7, 88])}), {}, "88"),
    ("ms array eye 1", "mslsa", "pb_ms_array_eye", {"N": "1"}, at(0x0A, {0x42: bytes([77])}), {}, "77"),
    ("ms laser distance", "msdist", "pb_ms_dist", {}, at(1, {0x42: le(1234)}), {}, "1234"),
    ("ms pressure absolute", "mspress", "pb_ms_press", {"WHAT": "ABS"}, at(0x0C, {0x43: le(101)}), {}, "101"),
    ("ms pressure gauge", "mspress", "pb_ms_press", {"WHAT": "REL"}, at(0x0C, {0x45: le(-12)}), {}, "-12"),
    ("ms touchmux 1 of 1+2", "mstouchmux", "pb_ms_touch", {"N": "1"}, {}, {"S1": 3000}, "True"),
    ("ms touchmux 3 of 1+2", "mstouchmux", "pb_ms_touch", {"N": "3"}, {}, {"S1": 3000}, "False"),
    ("ms mux touch ch 2", "mssmux", "pb_ms_mux_touch", {"CH": "2"}, at(0x51, {0x54: b"\x01"}), {}, "True"),
    ("ms mux colour ch 1", "mssmux", "pb_ms_mux_value", {"CH": "1", "WHAT": "COLOR"}, at(0x50, {0x54: b"\x05"}), {}, "5"),
    ("ms mux distance ch 3", "mssmux", "pb_ms_mux_value", {"CH": "3", "WHAT": "DISTANCE"}, at(0x52, {0x54: le(255)}), {}, "25.5"),
    ("ms mux gyro negative", "mssmux", "pb_ms_mux_value", {"CH": "1", "WHAT": "ANGLE"}, at(0x50, {0x54: le(-90)}), {}, "-90"),
    ("ms servo battery", "msservo", "pb_ms_servo_batt", {}, at(0x58, {0x62: bytes([162])}), {}, "5994"),
    ("ms grove analog", "msgrove", "pb_ms_grove_value", {}, at(0x21, {0x44: le(700)}), {}, "700"),
    ("ms grove is on", "msgrove", "pb_ms_grove_on", {}, at(0x21, {0x44: le(700)}), {}, "True"),
    ("ms grove is off", "msgrove", "pb_ms_grove_on", {}, at(0x21, {0x44: le(20)}), {}, "False"),
    ("ms numpad key 5", "mspad", "pb_ms_key", {"KEY": "5"}, at(0x5A, {0x00: le(0x0080)}), {}, "True"),
    ("ms numpad key star not held", "mspad", "pb_ms_key", {"KEY": "*"}, at(0x5A, {0x00: le(0x0080)}), {}, "False"),
    ("ms numpad number 4", "mspad", "pb_ms_number", {}, at(0x5A, {0x00: le(0x0800)}), {}, "4"),
    ("ms numpad no number", "mspad", "pb_ms_number", {}, at(0x5A, {0x00: le(0x0100)}), {}, "-1"),
]

# name, kind, block, fields, number inputs, writes as [port, address, register, bytes]
ACTIONS = [
    ("ht compass begin cal", "htcompass", "pb_ht_compass_cal", {"WHAT": "BEGIN"}, {}, [["S1", 1, 0x41, [0x43]]]),
    ("ht compass end cal", "htcompass", "pb_ht_compass_cal", {"WHAT": "END"}, {}, [["S1", 1, 0x41, [0]]]),
    ("ht angle reset", "htangle", "pb_ht_angle_reset", {}, {}, [["S1", 1, 0x41, [0x52]]]),
    ("ms compass begin cal", "msimu", "pb_ms_compass_cal", {"WHAT": "BEGIN"}, {}, [["S1", 0x11, 0x41, [ord("C")]]]),
    ("ms compass end cal", "msimu", "pb_ms_compass_cal", {"WHAT": "END"}, {}, [["S1", 0x11, 0x41, [ord("c")]]]),
    ("ms angle reset", "msangle", "pb_ms_angle_reset", {}, {}, [["S1", 0x18, 0x41, [ord("r")]]]),
    ("ms line calibrate white", "msline", "pb_ms_cal", {"WHAT": "W"}, {}, [["S1", 1, 0x41, [ord("W")]]]),
    ("ms array calibrate black", "mslsa", "pb_ms_cal", {"WHAT": "B"}, {}, [["S1", 0x0A, 0x41, [ord("B")]]]),
    ("ms servo position", "msservo", "pb_ms_servo_pos", {"SERVO": "1"}, {"US": 1500},
     [["S1", 0x58, 0x42, [0xDC, 0x05]]]),
    ("ms servo 8 position clamped", "msservo", "pb_ms_servo_pos", {"SERVO": "8"}, {"US": 9000},
     [["S1", 0x58, 0x50, [0xC4, 0x09]]]),
    ("ms servo continuous -50", "msservo", "pb_ms_servo_run", {"SERVO": "2"}, {"PCT": -50},
     [["S1", 0x58, 0x44, [0xE2, 0x04]]]),
    ("ms servo movement speed", "msservo", "pb_ms_servo_speed", {"SERVO": "3"}, {"SPEED": 10},
     [["S1", 0x58, 0x54, [10]]]),
    ("ms servo off", "msservo", "pb_ms_servo_off", {"SERVO": "4"}, {},
     [["S1", 0x58, 0x48, [0, 0]]]),
    ("pf motor A forward 5", "mspf", "pb_ms_pf_run", {"CH": "1", "OUT": "1"}, {"SPEED": 5},
     [["S1", 0x24, 0x42, [1, 1, 1, 5]], ["S1", 0x24, 0x41, [ord("G")]]]),
    ("pf motor B reverse clamped", "mspf", "pb_ms_pf_run", {"CH": "2", "OUT": "2"}, {"SPEED": -50},
     [["S1", 0x24, 0x42, [2, 2]], ["S1", 0x24, 0x46, [2, 7]], ["S1", 0x24, 0x41, [ord("G")]]]),
    ("pf both brake", "mspf", "pb_ms_pf_brake", {"CH": "4", "OUT": "0"}, {},
     [["S1", 0x24, 0x42, [4, 0, 3, 0, 3, 0]], ["S1", 0x24, 0x41, [ord("G")]]]),
    ("grove output on", "msgrove", "pb_ms_grove_out", {"WHAT": "True"}, {}, [["S1", 0x21, 0x42, [3]]]),
    ("grove output off", "msgrove", "pb_ms_grove_out", {"WHAT": "False"}, {}, [["S1", 0x21, 0x42, [2]]]),
    ("grove i2c write", "msgrove", "pb_ms_grove_write", {}, {"ADDRESS": 82, "REGISTER": 15, "VALUE": 3},
     [["S1", 0x21, 0x41, [ord("T")]], ["S1", 0x21, 0x42, [4]], ["S1", 0x21, 0x6A, [82, 1, 15]],
      ["S1", 0x21, 0x6D, [3]]]),
]

NEW = ("pb_ht_", "pb_ms_", "pb_dev_ht", "pb_dev_ms")


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        page.goto(PAGE)
        page.wait_for_function("window.__ready === true")
        page.wait_for_timeout(250)

        def load(devs, body):
            return page.evaluate("x => window.__load(x)", xml(body, devs))

        def compiles(source):
            return page.evaluate("s => window.__compile(s).then(r => r.status === 0 && !!r.mpy)", source)

        def run(name, devs, body, memory=None, mv=None):
            """The log of the generated program, or None after reporting why not."""
            try:
                source = load(devs, body)
                if "# ERROR" in source:
                    raise RuntimeError(source)
                if not compiles(source):
                    raise RuntimeError("mpy-cross refused it:\n" + source)
                return execute(source, memory, mv)
            except Exception as e:                  # noqa: BLE001
                check(name, False, "%s: %s" % (type(e).__name__, str(e)[:900]))
                return None

        for name, kind, block, fields, memory, mv, want in VALUES:
            devs, b = one(kind, block, fields)
            log = run(name, devs, pr(b), memory, mv)
            if log is not None:
                check(name, printed(log) == [want], "printed %s, wanted %s" % (printed(log), want))

        for name, kind, block, fields, values, want in ACTIONS:
            devs, b = one(kind, block, fields, values)
            log = run(name, devs, b, at(1, {}))
            if log is not None:
                check(name, writes(log) == want, "wrote %s, wanted %s" % (writes(log), want))

        # the keypad gets mindsensors' touch settings before it is read
        devs, b = one("mspad", "pb_ms_number")
        log = run("numpad set up", devs, pr(b))
        if log is not None:
            w = writes(log)
            check("numpad set up", [x[2] for x in w] == [0x41, 0x4A, 0x52, 0x5C, 0x2B, 0x7B, 0x7D]
                  and w[3][3] == [0x0B, 0x20, 0x0C], w)

        # a Grove I2C register: the adapter is set up once, then only read
        devs, b = one("msgrove", "pb_ms_grove_read", values={"ADDRESS": 82, "REGISTER": 15})
        log = run("grove i2c read", devs, chain(pr(b), pr(b)), at(0x21, {0x4A: b"\xd3"}))
        if log is not None:
            check("grove i2c read", printed(log) == ["211", "211"] and writes(log) == [
                ["S1", 0x21, 0x41, [ord("P")]], ["S1", 0x21, 0x42, [4]], ["S1", 0x21, 0x47, [82, 1, 15]],
                ["S1", 0x21, 0x41, [ord("R")]]], (printed(log), writes(log)))

        # ---- the port splitter ----
        wait = blk("pb_wait", values={"MS": 1})
        source = load([dev("mssplit", "s", "S1"), dev("msimu", "a", "S1"), dev("msangle", "b", "S1"),
                       dev("mssmux", "c", "S1")], pr(blk("pb_ms_compass", {"DEV": "a"})))
        check("splitter shares a port", "# ERROR" not in source and not page.evaluate("window.__warnings()")
              and compiles(source) and "# Port S1: a mindsensors port splitter" in source
              and "\ns = " not in source, source)
        if "# ERROR" not in source:
            log = execute(source, at(0x11, {0x4B: le(90)}))
            check("splitter program runs", printed(log) == ["90"], log)
        source = load([dev("mssplit", "s", "S1"), dev("htcolor", "a", "S1"), dev("htcompass", "b", "S1")], wait)
        check("splitter: same address", "cannot share port S1: both answer at I2C address 1" in source
              and len(page.evaluate("window.__warnings()")) == 3, source)
        source = load([dev("mssplit", "s", "S1"), dev("htgyro", "a", "S1")], wait)
        check("splitter: analog refused", "a cannot go on the port splitter" in source, source)
        source = load([dev("mssplit", "s", "S1"), dev("touch", "a", "S1")], wait)
        check("splitter: LEGO refused", "a cannot go on the port splitter" in source, source)
        source = load([dev("msimu", "a", "S1"), dev("msangle", "b", "S1")], wait)
        check("no splitter, one per port", "# ERROR: port S1 is used by a and b." in source, source)

        # the gyro takes its zero again when asked
        devs, b = one("htgyro", "pb_ht_gyro_cal")
        log = run("ht gyro calibrate", devs, b, mv={"S1": 2400})
        if log is not None:
            check("ht gyro calibrate", sum(1 for e in log if e == ["wait", 10]) == 40,
                  "the zero should be taken at the start and again: %s" % log[:5])

        # the pressure sensor is set to kPa, with one atmosphere as its gauge zero
        devs, b = one("mspress", "pb_ms_press", {"WHAT": "ABS"})
        log = run("ms pressure set up", devs, pr(b))
        if log is not None:
            check("ms pressure set up", writes(log) == [["S1", 0x0C, 0x41, [ord("k")]],
                                                        ["S1", 0x0C, 0x47, [101, 0]]], writes(log))

        # a mux channel is switched to its mode once, not at every reading
        devs, b = one("mssmux", "pb_ms_mux_value", {"CH": "1", "WHAT": "REFLECT"})
        touch = blk("pb_ms_mux_touch", {"DEV": "x", "CH": "2"})
        log = run("ms mux switches once", devs, chain(pr(b), pr(b), pr(touch)))
        if log is not None:
            check("ms mux switches once",
                  writes(log) == [["S1", 0x50, 0x52, [0]], ["S1", 0x51, 0x52, [0x0F]]], writes(log))

        # several sensors at once: each helper is written once
        devs = [dev("brick", "ev3"), dev("htaccel", "a", "S1"), dev("htbaro", "b", "S2"),
                dev("msimu", "c", "S3"), dev("mssmux", "d", "S4")]
        body = chain(pr(blk("pb_ht_accel", {"DEV": "a", "AXIS": "0"})),
                     pr(blk("pb_ht_baro", {"DEV": "b", "WHAT": "TEMP"})),
                     pr(blk("pb_ms_imu", {"DEV": "c", "WHAT": "TILT", "AXIS": "0"})),
                     pr(blk("pb_ms_mux_value", {"DEV": "d", "CH": "1", "WHAT": "ANGLE"})))
        log = run("four sensors together", devs, body)
        if log is not None:
            source = page.evaluate("window.__code()")
            check("four sensors together",
                  len(printed(log)) == 4 and source.count("def read_int(") == 1
                  and source.count("import I2CDevice") == 1, source)

        # a port can still only have one thing on it
        source = load([dev("touch", "a", "S1"), dev("htcolor", "b", "S1")], blk("pb_wait", values={"MS": 1}))
        warns = page.evaluate("window.__warnings()")
        check("port used twice", "# ERROR: port S1" in source and len(warns) == 2, warns)

        # every new block can be opened and used from the toolbox
        shapes = page.evaluate("""() => {
          const types = Object.keys(Blockly.Blocks).filter(t => /^pb_(ht|ms|dev_ht|dev_ms)/.test(t));
          const ws = Blockly.getMainWorkspace();
          const inBox = [];
          ws.options.languageTree.contents.forEach(c => (c.contents || []).forEach(b => b.type && inBox.push(b.type)));
          return { types: types, missing: types.filter(t => inBox.indexOf(t) < 0),
                   cats: ws.options.languageTree.contents.map(c => [c.name, c.colour || ""]) };
        }""")
        check("26 devices in the toolbox",
              sum(1 for t in shapes["types"] if t.startswith("pb_dev_")) == 26 and not shapes["missing"],
              shapes)
        cats = dict((c[0], c[1]) for c in shapes["cats"])
        check("HiTechnic is light blue", cats.get("HiTechnic", "").upper() == "#6EA8FE"
              and "mindsensors" in cats, cats)
        height = page.evaluate("""() => [...document.querySelectorAll('.blocklyToolboxCategoryLabel')]
            .filter(e => e.textContent === 'mindsensors')[0].getBoundingClientRect().height""")
        check("mindsensors fits on one line", height < 20, height)
        check("no page errors", not errors, errors)
        br.close()

    # the hub pages keep their own toolboxes: none of this appears on them
    for other in ("inventor", "spike", "technic", "boost", "essential", "city"):
        br_ok = True
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            page = br.new_page()
            page.goto(PAGE.replace("pybricks-blocks.html", other + "-blocks.html"))
            page.wait_for_function("window.__ready === true")
            found = page.evaluate("""() => Object.keys(Blockly.Blocks).filter(
                t => /^pb_(ht|ms|dev_ht|dev_ms)/.test(t))""")
            br_ok = not found
            br.close()
        check("not on the %s page" % other, br_ok, found)

    print("\nFALLOS: %d" % bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
