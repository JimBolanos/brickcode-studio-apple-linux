#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The Robot Inventor page, tested the way gen.py tests the EV3 one.

Every generated program is parsed and run against the stub pybricks modules
(hubs.InventorHub, pupdevices, iodevices, tools.Matrix), which check their
arguments and record each call. On top of that:

  - the page's own mpy-cross compiles programs, and a syntax error comes
    back as an error, not as bytecode;
  - Run on hub is driven against a pretend hub (a fake navigator.bluetooth)
    and the bytes it writes are checked against the Pybricks protocol: size
    0, the program in chunks at the right offsets, the size, start.
"""

import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from gen import HEAD, blk, chain, dev, n, program, run, setup  # noqa: E402

PAGE = "file://" + os.path.join(os.path.dirname(HERE), "inventor-blocks.html")
SPIKE = "file://" + os.path.join(os.path.dirname(HERE), "spike-blocks.html")
TECHNIC = "file://" + os.path.join(os.path.dirname(HERE), "technic-blocks.html")
BOOST = "file://" + os.path.join(os.path.dirname(HERE), "boost-blocks.html")
ESSENTIAL = "file://" + os.path.join(os.path.dirname(HERE), "essential-blocks.html")
CITY = "file://" + os.path.join(os.path.dirname(HERE), "city-blocks.html")
bad = 0


def xml(body, devs=()):
    return HEAD + setup(*devs, y=30) + program(body, y=420) + "</xml>"


def val(name, block):
    return '<value name="%s">%s</value>' % (name, block)


def motor_with(value_block, port="A"):
    return ('<block type="pb_motor_on"><field name="PORT">%s</field>%s</block>'
            % (port, val("PCT", value_block)))


def num_block(v):
    return '<block type="pb_number"><field name="NUM">%s</field></block>' % v


def stick(side="left", axis="1"):
    return ('<block type="pb_xb_stick"><field name="SIDE">%s</field>'
            '<field name="AXIS">%s</field></block>' % (side, axis))


def if_(cond, then=""):
    return ('<block type="pb_if">%s<statement name="DO">%s</statement></block>'
            % (val("COND", cond), then))


HUB = dev("hub", "hub", MODEL="InventorHub")

# (name, devices, blocks, the calls the stubs must see)
CASES = [
    ("hub added when needed", [],
     blk("pb_mx_icon", {"ICON": "HEART"}),
     [["InventorHub"], ["display_icon", "Icon.HEART"]]),

    ("SPIKE Prime hub", [dev("hub", "prime", MODEL="PrimeHub")],
     blk("pb_mx_number", values={"NUM": 42}),
     [["PrimeHub"], ["display_number", 42]]),

    ("lights: text, pixel, off, orientation", [HUB],
     chain('<block type="pb_mx_text">%s</block>' % val("WHAT",
           '<shadow type="pb_text"><field name="TEXT">Hi</field></shadow>'),
           blk("pb_mx_pixel", values={"ROW": 1, "COL": 5, "PCT": 80}),
           blk("pb_mx_orient", {"SIDE": "LEFT"}),
           blk("pb_mx_off")),
     [["InventorHub"], ["display_text", "Hi"], ["display_pixel", 0, 4, 80],
      ["display_orientation", "Side.LEFT"], ["display_off"]]),

    ("number written as text", [HUB],
     '<block type="pb_mx_text">%s</block>' % val("WHAT", num_block(7)),
     [["InventorHub"], ["display_text", "7"]]),

    ("drawn picture", [HUB],
     blk("pb_mx_image", {"GRID": "1000001000001000001000001"}),
     [["InventorHub"], ["display_icon", [[100 if r == c else 0 for c in range(5)]
                                         for r in range(5)]]]),

    ("light and sound", [HUB],
     chain(blk("pb_light", {"COLOR": "VIOLET"}), blk("pb_light", {"COLOR": "OFF"}),
           blk("pb_beep", values={"FREQ": 440, "MS": 100}),
           blk("pb_volume", values={"VOL": 60})),
     [["InventorHub"], ["hub_light_on", "Color.VIOLET"], ["hub_light_off"],
      ["beep", 440, 100], ["volume", 60]]),

    ("motor on port F", [],
     blk("pb_motor_on", {"PORT": "F"}, {"PCT": 50}),
     [["Motor", "F", "Direction.CLOCKWISE"], ["run", "F", 500]]),

    ("movement: left wheel turns the other way", [],
     blk("pb_go_for", {"DIR": "FWD", "UNIT": "ROT"}, {"AMT": 1}),
     [["Motor", "A", "Direction.COUNTERCLOCKWISE"], ["Motor", "B", "Direction.CLOCKWISE"],
      ["DriveBase", "A", "B", 56, 112], ["drive_settings", 250, None, None, None],
      ["straight", 176, "Stop.HOLD"]]),

    ("tank: left wheel turns the other way", [],
     blk("pb_tank", values={"L": 50, "R": 50}),
     [["Motor", "A", "Direction.COUNTERCLOCKWISE"], ["Motor", "B", "Direction.CLOCKWISE"],
      ["run", "A", 500], ["run", "B", 500]]),

    ("sensors", [HUB, dev("color", "eye", "C"), dev("ultra", "dist", "D"),
                 dev("force", "push", "E")],
     chain(if_('<block type="pb_color"><field name="DEV">eye</field>'
               '<field name="COLOR">RED</field></block>'),
           if_('<block type="pb_force_pressed"><field name="DEV">push</field></block>'),
           blk("pb_us_lights", {"DEV": "dist"}, {"PCT": 50}),
           motor_with('<block type="pb_ultra"><field name="DEV">dist</field></block>', "A"),
           motor_with('<block type="pb_hsv"><field name="DEV">eye</field>'
                      '<field name="CH">h</field></block>', "B"),
           motor_with('<block type="pb_force"><field name="DEV">push</field></block>', "F")),
     None),

    ("BOOST and WeDo 2.0 sensors", [HUB, dev("cdist", "boost", "A"), dev("tilt", "wedo_tilt", "B"),
                                     dev("infra", "wedo_ir", "C")],
     chain(if_('<block type="pb_color"><field name="DEV">boost</field>'
               '<field name="COLOR">GREEN</field></block>'),
           blk("pb_cds_light", {"DEV": "boost", "COLOR": "BLUE"}),
           blk("pb_cds_light", {"DEV": "boost", "COLOR": "OFF"}),
           motor_with('<block type="pb_cds_distance"><field name="DEV">boost</field></block>', "D"),
           motor_with('<block type="pb_reflection"><field name="DEV">boost</field></block>', "D"),
           motor_with('<block type="pb_hsv"><field name="DEV">boost</field><field name="CH">s</field></block>', "D"),
           motor_with('<block type="pb_tilt_sensor"><field name="DEV">wedo_tilt</field>'
                      '<field name="AXIS">0</field></block>', "E"),
           motor_with('<block type="pb_infra"><field name="DEV">wedo_ir</field></block>', "F"),
           motor_with('<block type="pb_ir_reflection"><field name="DEV">wedo_ir</field></block>', "F"),
           motor_with('<block type="pb_ir_count"><field name="DEV">wedo_ir</field></block>', "F")),
     [["InventorHub"], ["Motor", "D", "Direction.CLOCKWISE"], ["Motor", "E", "Direction.CLOCKWISE"],
      ["Motor", "F", "Direction.CLOCKWISE"], ["ColorDistanceSensor", "A"], ["TiltSensor", "B"],
      ["InfraredSensor", "C"], ["color", "A"], ["cds_light", "A", "Color.BLUE"], ["cds_light_off", "A"],
      ["cds_distance", "A"], ["run", "D", 1000], ["reflection", "A"], ["run", "D", 0],
      ["hsv", "A"], ["run", "D", 0], ["tilt_sensor", "B"], ["run", "E", 0],
      ["ir_distance", "C"], ["run", "F", 1000], ["ir_reflection", "C"], ["run", "F", 0],
      ["ir_count", "C"], ["run", "F", 0]]),

    ("hub sensors", [HUB],
     chain(if_('<block type="pb_button"><field name="BTN">LEFT</field></block>'),
           if_('<block type="pb_up"><field name="SIDE">FRONT</field></block>'),
           blk("pb_yaw_reset", values={"ANGLE": 0}),
           motor_with('<block type="pb_tilt"><field name="AXIS">1</field></block>'),
           motor_with('<block type="pb_yaw"></block>', "B")),
     None),

    ("xbox", [],
     chain(motor_with(stick("left", "1"), "A"),
           if_('<block type="pb_xb_button"><field name="BTN">B</field>'
               '<field name="STATE">R</field></block>'),
           if_('<block type="pb_xb_stick_is"><field name="SIDE">right</field>'
               '<field name="DIR">CENTER</field></block>'),
           motor_with('<block type="pb_xb_trigger"><field name="SIDE">right</field></block>', "B"),
           blk("pb_xb_rumble", values={"POWER": 80, "MS": 300})),
     [["Motor", "A", "Direction.CLOCKWISE"], ["Motor", "B", "Direction.CLOCKWISE"],
      ["XboxController"], ["joystick_left"], ["run", "A", 0],
      ["xbox_pressed"], ["joystick_right"], ["triggers"], ["run", "B", 0],
      ["rumble", 80, 300]]),

    ("powered up remote", [],
     chain(blk("pb_rc_light", {"COLOR": "GREEN"}),
           if_('<block type="pb_rc_button"><field name="BTN">LEFT_PLUS</field></block>')),
     [["Remote"], ["remote_light", "Color.GREEN"], ["remote_buttons"]]),

    ("remote and controller renamed", [dev("remote", "rc"), dev("xbox", "pad")],
     chain(blk("pb_rc_light", {"COLOR": "OFF"}), blk("pb_xb_rumble", values={"POWER": 50, "MS": 100})),
     [["Remote"], ["XboxController"], ["remote_light_off"], ["rumble", 50, 100]]),

    ("motors before the controller", [],
     chain(blk("pb_xb_rumble", values={"POWER": 10, "MS": 10}),
           blk("pb_motor_on", {"PORT": "C"}, {"PCT": 10})),
     [["Motor", "C", "Direction.CLOCKWISE"], ["XboxController"], ["rumble", 10, 10],
      ["run", "C", 100]]),
]

# (name, devices, blocks, must be in the code, must not be)
TEXT = [
    ("no shebang, no EV3", [],
     blk("pb_mx_icon", {"ICON": "HAPPY"}),
     ["# Written with Pybricks Blocks for the Robot Inventor hub.",
      "from pybricks.hubs import InventorHub", "hub = InventorHub()",
      "hub.display.icon(Icon.HAPPY)", "import Port, Icon"],
     ["#!/usr/bin/env", "ev3devices", "EV3Brick", "# ERROR"]),

    ("pairing notes", [],
     chain(blk("pb_xb_wait", {"BTN": "A"}), blk("pb_rc_wait", {"BTN": "CENTER"})),
     ["from pybricks.iodevices import XboxController",
      "from pybricks.pupdevices import Remote", "Xbox button flashes fast",
      "Press the green button on the remote",
      "while Button.A not in controller.buttons.pressed():",
      "while Button.CENTER not in remote.buttons.pressed():",
      "from pybricks.tools import wait"], ["# ERROR"]),

    ("a name the hub cannot take", [dev("motor", "hub", "A")],
     blk("pb_mx_off"),
     ["hub2 = InventorHub()", "hub2.display.off()"], ["# ERROR"]),

    ("two hubs", [dev("hub", "a", MODEL="InventorHub"), dev("hub", "b", MODEL="PrimeHub")],
     blk("pb_mx_off"), ["# ERROR: there is more than one hub in Set up."], []),

    ("sensor and motor on one port", [dev("color", "eye", "A")],
     blk("pb_motor_on", {"PORT": "A"}, {"PCT": 50}),
     ["# ERROR: port A is used by"], []),

    ("print on this page", [],
     '<block type="pb_print_term">%s</block>' % val("WHAT", num_block(3)),
     ["print(3)"], ["# ERROR", "InventorHub()"]),

    ("Matrix imported", [],
     blk("pb_mx_image", {"GRID": "0" * 25}),
     ["from pybricks.tools import Matrix", "hub.display.icon(Matrix([[0, 0, 0, 0, 0],"],
     []),
]


def main():
    global bad

    def fail(name, msg):
        global bad
        print("%-34s FALLO  %s" % (name, msg))
        bad += 1

    with sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page()
        page.on("pageerror", lambda e: print("PAGEERROR", str(e)[:200]))
        page.goto(PAGE)
        page.wait_for_function("window.__ready === true")
        page.wait_for_timeout(250)

        def load(x):
            return page.evaluate("x => window.__load(x)", x)

        src = page.evaluate("window.__code()")
        if "# ERROR" in src or "InventorHub()" not in src:
            fail("example", src)
        else:
            print("%-34s OK     sin errores" % "example")

        for name, devs, body, want in CASES:
            src = load(xml(body, devs))
            r = run(src)
            if not r["ok"] or "# ERROR" in src:
                fail(name, "%s: %s" % (r.get("where"), r.get("error")))
                print("".join("    " + l + "\n" for l in src.split("\n")))
                continue
            if want is not None and r["log"] != want:
                fail(name, "los dispositivos recibieron otra cosa")
                print("   esperado: %s" % want)
                print("   recibido: %s" % r["log"])
                print("".join("    " + l + "\n" for l in src.split("\n")))
                continue
            print("%-34s OK     %d llamadas" % (name, len(r["log"])))

        for name, devs, body, want_in, want_out in TEXT:
            src = load(xml(body, devs))
            missing = [w for w in want_in if w not in src]
            present = [w for w in want_out if w in src]
            if missing or present:
                fail(name, "falta %s, sobra %s" % (missing, present))
                print("".join("    " + l + "\n" for l in src.split("\n")))
            else:
                print("%-34s OK     revisado por texto" % name)

        # ---- the compiler in the page
        ok = page.evaluate("""async () => {
            const a = await window.__compile(window.__code());
            const b = await window.__compile("x = (\\n");
            return [a.status, a.mpy ? Array.from(a.mpy.slice(0, 2)) : null,
                    b.status, b.err.join(" ")];
        }""")
        if ok[0] == 0 and ok[1] == [77, 6] and ok[2] != 0 and "SyntaxError" in ok[3]:
            print("%-34s OK     MPY v6, y el error de sintaxis vuelve" % "mpy-cross")
        else:
            fail("mpy-cross", ok)
        br.close()

        # ---- the family on every sensor block: the kit's own, BOOST, WeDo 2.0;
        # a BOOST sensor on a colour block loads onto the BOOST twin
        def labels(pg):
            pg.evaluate("x => window.__load(x)", xml(chain(
                motor_with('<block type="pb_reflection"><field name="DEV">boost</field></block>'),
                motor_with('<block type="pb_reflection"><field name="DEV">eye</field></block>', "B"),
                motor_with('<block type="pb_tilt_sensor"><field name="DEV">wt</field>'
                           '<field name="AXIS">0</field></block>', "C"),
                if_('<block type="pb_force_pressed"><field name="DEV">push</field></block>')),
                [dev("color", "eye", "D"), dev("cdist", "boost", "E"), dev("tilt", "wt", "F"),
                 dev("force", "push", "A")]))
            return pg.evaluate("""() => Blockly.getMainWorkspace().getAllBlocks(false)
                .filter(b => b.getField('DEV') && !/^pb_dev/.test(b.type))
                .map(b => b.type + ' | ' + b.inputList[0].fieldRow.map(f => f.getText()).join(' ')
                          + ' | ' + b.getField('DEV').getOptions().map(o => o[1]).join(','))
                .sort()""")
        for url, fam in ((PAGE, "Inventor"), (SPIKE, "SPIKE")):
            br = pw.chromium.launch()
            page = br.new_page()
            page.goto(url)
            page.wait_for_function("window.__ready === true")
            got = labels(page)
            br.close()
            want = ["pb_boost_reflection | BOOST colour and distance sensor boost reflection % | boost",
                    "pb_force_pressed | SPIKE force sensor push pressed? | push",
                    "pb_reflection | %s colour sensor eye reflection %% | eye" % fam,
                    "pb_tilt_sensor | WeDo tilt sensor wt pitch angle | wt"]
            if got != want:
                fail("labels " + fam, got)
            else:
                print("%-34s OK     %s, BOOST, WeDo, SPIKE" % ("labels on the " + fam + " page", fam))

        # ---- the SPIKE Prime page: the same blocks, PrimeHub
        br = pw.chromium.launch()
        page = br.new_page()
        page.goto(SPIKE)
        page.wait_for_function("window.__ready === true")
        ex = page.evaluate("window.__code()")
        src = page.evaluate("x => window.__load(x)", xml(blk("pb_mx_icon", {"ICON": "HEART"})))
        r = run(src)
        if ("hub = PrimeHub()" in ex and "for the SPIKE Prime hub" in ex and r["ok"]
                and r["log"] == [["PrimeHub"], ["display_icon", "Icon.HEART"]]):
            print("%-34s OK     PrimeHub, mismos bloques" % "SPIKE Prime page")
        else:
            fail("SPIKE Prime page", "%s / %s" % (ex[:200], r))
        br.close()

        # ---- the Technic Hub page: the same Powered Up blocks, ports A to D,
        # no light matrix or speaker (an error, not a crash on the hub)
        br = pw.chromium.launch()
        page = br.new_page()
        page.goto(TECHNIC)
        page.wait_for_function("window.__ready === true")
        ex = page.evaluate("window.__code()")
        ok_src = page.evaluate("x => window.__load(x)", xml(chain(
            blk("pb_light", {"COLOR": "BLUE"}),
            if_('<block type="pb_up"><field name="SIDE">FRONT</field></block>'),
            blk("pb_motor_on", {"PORT": "D"}, {"PCT": 50}),
            if_('<block type="pb_rc_button"><field name="BTN">LEFT_PLUS</field></block>'))))
        r = run(ok_src)
        bad_src = page.evaluate("x => window.__load(x)", xml(chain(
            blk("pb_mx_icon", {"ICON": "HEART"}), blk("pb_beep", values={"FREQ": 440, "MS": 100}))))
        ports = page.evaluate("""() => Blockly.Blocks['pb_motor_on'] &&
            Blockly.getMainWorkspace().newBlock('pb_motor_on').getField('PORT').getOptions().map(o => o[1]).join('')""")
        cats = page.evaluate("""() => Array.from(document.querySelectorAll('.blocklyToolboxCategoryLabel'))
            .map(e => e.textContent).join(',')""")
        problems = []
        if "hub = TechnicHub()" not in ex or "for the Technic Hub" not in ex:
            problems.append("example")
        if not r["ok"] or r["log"] != [["TechnicHub"], ["Motor", "D", "Direction.CLOCKWISE"], ["Remote"],
                                       ["hub_light_on", "Color.BLUE"], ["up"], ["run", "D", 500],
                                       ["remote_buttons"]]:
            problems.append("run %s" % r)
        if "# ERROR: the Technic Hub has no light matrix" not in bad_src or \
                "# ERROR: the Technic Hub has no speaker" not in bad_src:
            problems.append("no error for display / speaker")
        if ports != "ABCD":
            problems.append("ports " + str(ports))
        if "Light & Sound" in cats or ",Light," not in cats:
            problems.append("categories " + cats)
        if problems:
            fail("Technic Hub page", "; ".join(problems))
        else:
            print("%-34s OK     TechnicHub, A-D, sin pantalla ni altavoz" % "Technic Hub page")
        br.close()

        # ---- the BOOST Move Hub page: the Technic Hub's blocks, motors A and B
        # built in, no Xbox controller, no yaw angle, whole numbers only
        br = pw.chromium.launch()
        page = br.new_page()
        page.goto(BOOST)
        page.wait_for_function("window.__ready === true")
        ex = page.evaluate("window.__code()")
        rex = run(ex)
        ok_src = page.evaluate("x => window.__load(x)", xml(chain(
            blk("pb_light", {"COLOR": "BLUE"}),
            blk("pb_go_for", {"DIR": "FWD", "UNIT": "ROT"}, {"AMT": 1}),
            '<block type="pb_go_for"><field name="DIR">REV</field><field name="UNIT">DEG</field>%s</block>'
            % val("AMT", '<block type="pb_arith"><field name="OP">/</field>%s%s</block>'
                  % (val("A", num_block(7)), val("B", num_block(2)))),
            motor_with('<block type="pb_random">%s%s</block>'
                       % (val("LO", num_block(1)), val("HI", num_block(9))), "C"),
            '<block type="pb_move_speed">%s</block>' % val("PCT",
                '<block type="pb_tilt_sensor"><field name="DEV">t</field><field name="AXIS">0</field></block>'),
            if_('<block type="pb_rc_button"><field name="BTN">LEFT_PLUS</field></block>')),
            [dev("tilt", "t", "D")]))
        r = run(ok_src)
        bad_src = page.evaluate("x => window.__load(x)", xml(chain(
            motor_with('<block type="pb_yaw"></block>', "C"),
            if_('<block type="pb_xb_button"><field name="BTN">A</field></block>'),
            '<block type="pb_move_speed">%s</block>' % val("PCT", num_block("0.5")))))
        opts = page.evaluate("""() => {
            const w = Blockly.getMainWorkspace();
            return [w.newBlock('pb_motor_on').getField('PORT').getOptions().map(o => o[1]).join(''),
                    w.newBlock('pb_base_set').getField('PAIR').getOptions().map(o => o[1]).join(',')]; }""")
        cats = page.evaluate("""() => Array.from(document.querySelectorAll('.blocklyToolboxCategoryLabel'))
            .map(e => e.textContent).join(',')""")
        tb = page.evaluate("""() => JSON.stringify(Blockly.getMainWorkspace().options.languageTree)""")
        problems = []
        if "hub = MoveHub()" not in ex or "for the BOOST Move Hub" not in ex:
            problems.append("example")
        if not rex["ok"] or ["DriveBase", "A", "B", 56, 112] not in rex["log"] or \
                ["Motor", "A", "Direction.COUNTERCLOCKWISE"] not in rex["log"] or \
                [l for l in rex["log"] if l[0] == "turn"] != [["turn", 90, "Stop.HOLD"]] * 4:
            problems.append("example run %s" % rex)
        if not r["ok"]:
            problems.append("run %s" % r)
        for want in ("(7 // 2)", "def randint(a, b):", "_rand = 75 * _rand % 65537",
                     "hub.battery.voltage()", "straight(176)", "-((7 // 2) * 49 // 100)"):
            if want not in ok_src:
                problems.append("missing " + want)
        if "from urandom" in ok_src or "# ERROR" in ok_src:
            problems.append("urandom or error in the good program")
        import re
        body = re.sub(r'#[^\n]*|"[^"\n]*"', "", ok_src)
        if re.search(r"(^|[^\w.])\d+\.\d+", body):
            problems.append("a decimal reached the code")
        for e in ("cannot measure its yaw angle", "cannot connect to an Xbox controller",
                  "only works with whole numbers"):
            if "# ERROR: the BOOST Move Hub " + e not in bad_src:
                problems.append("no error: " + e)
        if opts != ["ABCD", "AB,CD,BA,DC"]:
            problems.append("ports %s" % opts)
        if "Light & Sound" in cats or ",Light," not in cats:
            problems.append("categories " + cats)
        if "pb_xb_" in tb or "pb_yaw" in tb or "pb_dev_xbox" in tb or "Xbox" in tb:
            problems.append("Xbox or yaw in the palette")
        if problems:
            fail("BOOST Move Hub page", "; ".join(problems))
        else:
            print("%-34s OK     MoveHub, A+B internos, enteros, sin Xbox" % "BOOST Move Hub page")
        br.close()

        # ---- the SPIKE Essential page: ports A and B, the 3x3 colour matrix,
        # no built-in screen or speaker
        br = pw.chromium.launch()
        page = br.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        page.goto(ESSENTIAL)
        page.wait_for_function("window.__ready === true")
        ex = page.evaluate("window.__code()")
        pixels = "".join('<field name="P%d">%s</field>' % (i, c) for i, c in enumerate(
            ["RED", "NONE", "RED", "NONE", "BLUE", "NONE", "WHITE", "GREEN", "YELLOW"]))
        ok_src = page.evaluate("x => window.__load(x)", xml(chain(
            blk("pb_light", {"COLOR": "BLUE"}),
            blk("pb_clm_fill", {"DEV": "matrix", "COLOR": "CYAN"}),
            '<block type="pb_clm_picture"><field name="DEV">matrix</field>%s</block>' % pixels,
            blk("pb_clm_fill", {"DEV": "matrix", "COLOR": "NONE"}),
            blk("pb_clm_off", {"DEV": "matrix"}),
            if_('<block type="pb_color"><field name="DEV">eye</field></block>'),
            if_('<block type="pb_up"><field name="SIDE">FRONT</field></block>')),
            [dev("matrix", "matrix", "B"), dev("color", "eye", "A")]))
        r = run(ok_src)
        # two ports only: the movement blocks use both, so a sensor cannot join
        drive = blk("pb_go_for", {"DIR": "FWD", "UNIT": "ROT"}, {"AMT": 1})
        drive_src = page.evaluate("x => window.__load(x)", xml(chain(drive)))
        rd = run(drive_src)
        full_src = page.evaluate("x => window.__load(x)", xml(chain(drive), [dev("color", "eye", "A")]))
        bad_src = page.evaluate("x => window.__load(x)", xml(chain(
            blk("pb_mx_icon", {"ICON": "HEART"}), blk("pb_beep", values={"FREQ": 440, "MS": 100}))))
        opts = page.evaluate("""() => {
            const w = Blockly.getMainWorkspace();
            return [w.newBlock('pb_motor_on').getField('PORT').getOptions().map(o => o[1]).join(''),
                    w.newBlock('pb_base_set').getField('PAIR').getOptions().map(o => o[1]).join(',')]; }""")
        tb = page.evaluate("""() => JSON.stringify(Blockly.getMainWorkspace().options.languageTree)""")
        problems = list(errors)
        if "hub = EssentialHub()" not in ex or "for the SPIKE Essential hub" not in ex:
            problems.append("example")
        names = [l[0] for l in r["log"]]
        for want in ("EssentialHub", "ColorLightMatrix", "matrix_on", "matrix_pixels", "matrix_off", "up"):
            if want not in names:
                problems.append("missing call " + want)
        if not r["ok"]:
            problems.append("run %s" % r)
        if "# ERROR" in ok_src:
            problems.append("error in the good program")
        if "# ERROR" in drive_src or not rd["ok"] or ["DriveBase", "A", "B", 56, 112] not in rd["log"]:
            problems.append("drive %s" % rd)
        if "# ERROR: port A is used by eye and motor_a" not in full_src:
            problems.append("no error when the two ports are full")
        for e in ("has no light matrix", "has no speaker"):
            if "# ERROR: the SPIKE Essential hub " + e not in bad_src:
                problems.append("no error: " + e)
        if opts != ["AB", "AB,BA"]:
            problems.append("ports %s" % opts)
        if "pb_dev_matrix" not in tb or "pb_clm_picture" not in tb or "pb_button" in tb or "pb_beep" in tb:
            problems.append("palette")
        if problems:
            fail("SPIKE Essential page", "; ".join(problems))
        else:
            print("%-34s OK     EssentialHub, A-B, matriz 3x3, sin pantalla ni altavoz" % "SPIKE Essential page")
        br.close()

        # ---- the City Hub page: ports A and B, motors without rotation
        # sensors (train, WeDo) driven by power, no IMU, no Xbox controller
        br = pw.chromium.launch()
        page = br.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        page.goto(CITY)
        page.wait_for_function("window.__ready === true")
        ex = page.evaluate("window.__code()")
        rex = run(ex)
        ok_src = page.evaluate("x => window.__load(x)", xml(chain(
            blk("pb_motor_on", {"PORT": "A"}, {"PCT": 40}),
            blk("pb_motor_for", {"PORT": "A", "UNIT": "SEC"}, {"AMT": 1, "PCT": -60}),
            blk("pb_m_stop", {"PORT": "A", "HOW": "stop"}),
            blk("pb_motor_for", {"PORT": "B", "UNIT": "ROT"}, {"AMT": 1, "PCT": 50}),
            blk("pb_motor_on", {"PORT": "B"}, {"PCT": 30}))))
        r = run(ok_src)
        move_src = page.evaluate("x => window.__load(x)", xml(chain(
            blk("pb_move_speed", values={"PCT": 70}),
            blk("pb_go_for", {"DIR": "FWD", "UNIT": "SEC"}, {"AMT": 1}),
            blk("pb_spin_for", {"SIDE": "R", "UNIT": "SEC"}, {"AMT": 1}),
            blk("pb_go_start", {"DIR": "REV"}),
            blk("pb_move_stop"),
            blk("pb_tank", values={"L": 20, "R": -20}))))
        rm = run(move_src)
        bad_src = page.evaluate("x => window.__load(x)", xml(chain(
            blk("pb_mx_icon", {"ICON": "HEART"}), blk("pb_beep", values={"FREQ": 440, "MS": 100}),
            if_('<block type="pb_up"><field name="SIDE">FRONT</field></block>'),
            if_('<block type="pb_xb_button"><field name="BTN">A</field></block>'))))
        opts = page.evaluate("""() => {
            const w = Blockly.getMainWorkspace();
            const o = (t, f) => w.newBlock(t).getField(f).getOptions().map(o => o[1]).join(',');
            return [o('pb_motor_on', 'PORT'), o('pb_base_set', 'PAIR'), o('pb_go_for', 'UNIT')]; }""")
        tb = page.evaluate("""() => JSON.stringify(Blockly.getMainWorkspace().options.languageTree)""")
        problems = list(errors)
        for src in (ex, ok_src, move_src):
            got = page.evaluate("async s => { const r = await window.__compile(s); return [r.status, r.err.join(' ')]; }", src)
            if got[0] != 0:
                problems.append("mpy-cross: %s" % got[1])
        if "hub = CityHub()" not in ex or "for the City Hub" not in ex or not rex["ok"]:
            problems.append("example %s" % rex)
        if not r["ok"] or "# ERROR" in ok_src or "motor_a = DCMotor(Port.A)" not in ok_src \
                or "motor_b = Motor(Port.B)" not in ok_src or "motor_b.dc(30)" not in ok_src \
                or "motor_b.run_angle(500, 360)" not in ok_src:
            problems.append("motors %s\n%s" % (r, ok_src))
        if [l for l in r["log"] if l[0] == "dc"] != [["dc", "A", 40], ["dc", "A", -60], ["dc", "B", 30]]:
            problems.append("motor power %s" % r["log"])
        got = [l for l in rm["log"] if l[0] == "dc"]
        # the left motor is declared turning the other way, so its own duty is
        # written unmirrored: forward is + on both
        want = [["dc", "A", 70], ["dc", "B", 70], ["dc", "A", 70], ["dc", "B", -70],
                ["dc", "A", -70], ["dc", "B", -70], ["dc", "A", 20], ["dc", "B", -20]]
        if not rm["ok"] or got != want or "DriveBase" in move_src or "# ERROR" in move_src \
                or "DCMotor(Port.A, Direction.COUNTERCLOCKWISE)" not in move_src:
            problems.append("movement %s\n%s" % (rm, move_src))
        for e in ("has no light matrix", "has no speaker", "has no tilt sensor inside",
                  "cannot connect to an Xbox controller"):
            if "# ERROR: the City Hub " + e not in bad_src:
                problems.append("no error: " + e)
        if opts != ["A,B", "AB,BA", "SEC"]:
            problems.append("options %s" % opts)
        for gone in ("pb_xb_", "pb_yaw", '"pb_up"', '"pb_tilt"', "pb_dev_xbox", "Xbox", "pb_beep",
                     "pb_button", "pb_m_reset_all"):
            if gone in tb:
                problems.append("in the palette: " + gone)
        if problems:
            fail("City Hub page", "; ".join(problems))
        else:
            print("%-34s OK     CityHub, A+B, motores simples y de tren" % "City Hub page")
        br.close()

        # ---- Run on hub, against a pretend hub. Profile 1.5 and later store
        # the program under the project's name, older ones as __main__.
        for page_url, profile, start_len, prog in ((PAGE, "1.5.0", 2, "main"),
                                                   (PAGE, "1.5.0", 2, "sumo bot"),
                                                   (SPIKE, "1.5.0", 2, "spike-1"),
                                                   (TECHNIC, "1.5.0", 2, "technic car"),
                                                   (BOOST, "1.5.0", 2, "vernie"),
                                                   (ESSENTIAL, "1.5.0", 2, "essential"),
                                                   (CITY, "1.5.0", 2, "train"),
                                                   (PAGE, "1.3.0", 1, "__main__")):
            br = pw.chromium.launch()
            page = br.new_page()
            page.add_init_script(FAKE_HUB.replace("@@PROFILE@@", profile))
            page.goto(page_url)
            page.wait_for_function("window.__ready === true")
            if prog not in ("main", "__main__"):
                page.evaluate("n => window.__name(n)", prog + ".pybricks")
            page.click("#btnRun")
            page.wait_for_function("window.__ble.started === true", timeout=15000)
            page.wait_for_timeout(300)
            res = page.evaluate("""async () => {
                const w = window.__ble.writes;
                const c = await window.__compile(window.__code());
                return { w: w, mpy: Array.from(c.mpy), out: document.getElementById('hubOut').textContent,
                         state: document.getElementById('hubState').textContent };
            }""")
            w, mpy = res["w"], res["mpy"]
            name = prog.encode() + b"\0"
            want = list(len(mpy).to_bytes(4, "little")) + list(name) + mpy
            problems = []
            if w[0] != [3, 0, 0, 0, 0]:
                problems.append("first write %s" % w[0])
            ram, off = [], 0
            for m in w[1:-2]:
                if m[0] != 4 or int.from_bytes(bytes(m[1:5]), "little") != off:
                    problems.append("bad ram write at %d" % off)
                    break
                if len(m) > 20:
                    problems.append("write longer than the hub takes: %d" % len(m))
                ram += m[5:]
                off += len(m) - 5
            if ram != want:
                problems.append("the program bytes differ")
            if w[-2] != [3] + list(len(want).to_bytes(4, "little")):
                problems.append("size write %s" % w[-2])
            if len(w[-1]) != start_len or w[-1][0] != 1:
                problems.append("start %s" % w[-1])
            if "hello from the hub" not in res["out"]:
                problems.append("stdout not shown")
            label = "run on %s, %s, \"%s\"" % ({SPIKE: "SPIKE", TECHNIC: "Technic", BOOST: "BOOST", ESSENTIAL: "Essential", CITY: "City"}.get(page_url, "hub"),
                                                profile, prog)
            if problems:
                fail(label, "; ".join(problems))
            else:
                print("%-34s OK     %d escrituras, %d bytes, start %s"
                      % (label, len(w), len(want), w[-1]))
            br.close()

    print("\nFALLOS: %d" % bad)
    raise SystemExit(1 if bad else 0)


# A hub that answers like Pybricks: device information, capabilities (a
# 20-byte write, so the program goes in several chunks), and on start a
# status report saying it runs plus a line of output.
FAKE_HUB = r"""
(() => {
  const enc = new TextEncoder();
  window.__ble = { writes: [], started: false };
  let notify = null;
  function dv(bytes) { return new DataView(new Uint8Array(bytes).buffer); }
  const ctl = {
    addEventListener(t, fn) { if (t === "characteristicvaluechanged") notify = fn; },
    async startNotifications() {},
    async writeValueWithResponse(b) {
      const a = Array.from(new Uint8Array(b.buffer ? b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) : b));
      window.__ble.writes.push(a);
      if (a[0] === 1) setTimeout(() => {
        notify({ target: { value: dv([0, 0x40, 0, 0, 0, 0, 0]) } });
        notify({ target: { value: dv([1].concat(Array.from(enc.encode("hello from the hub\n")))) } });
        window.__ble.started = true;
      }, 10);
    }
  };
  const caps = new Uint8Array(11), cd = new DataView(caps.buffer);
  cd.setUint16(0, 20, true); cd.setUint32(2, 0b10, true); cd.setUint32(6, 261512, true); cd.setUint8(10, 5);
  const svc = { async getCharacteristic(u) {
    if (u === "c5f50002-8280-46da-89f4-6d8051e4aeef") return ctl;
    if (u === "c5f50003-8280-46da-89f4-6d8051e4aeef") return { async readValue() { return new DataView(caps.buffer); } };
    throw new Error("no such characteristic " + u); } };
  const info = { async getCharacteristic(u) {
    return { async readValue() { return new DataView(enc.encode("@@PROFILE@@").buffer); } }; } };
  const server = { async getPrimaryService(u) { return u === 0x180a ? info : svc; } };
  const device = { name: "Pybricks Hub", addEventListener() {},
                   gatt: { async connect() { return server; }, disconnect() {} } };
  Object.defineProperty(navigator, "bluetooth", { value: {
    async requestDevice(opts) { window.__ble.filters = opts; return device; } } });
})();
"""

if __name__ == "__main__":
    main()
