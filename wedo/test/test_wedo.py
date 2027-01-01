#!/usr/bin/env python3
"""The WeDo 2.0 page against a pretend hub (a fake navigator.bluetooth).

Every program is built from blocks, run on the page, and the bytes written
to the hub are compared. No real hub is involved.

    python3 wedo/build.py && python3 wedo/test/test_wedo.py
"""

import os
import struct
import sys

from playwright.sync_api import sync_playwright

PAGE = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "wedo-blocks.html")

FAKE = """
const U = n => `0000${n}-1212-efde-1523-785feabcd123`;
window.written = [];
const chars = {};
function make(n) {
  const t = new EventTarget();
  Object.assign(t, {
    properties: { writeWithoutResponse: true },
    writeValueWithoutResponse: async d => window.written.push([n, Array.from(d)]),
    startNotifications: async () => {},
    readValue: async () => new DataView(new Uint8Array([87]).buffer),
  });
  return chars[n] = t;
}
const all = {};
for (const n of ['1526', '1527', '1528', '1529', '1560', '1563', '1565']) all[n] = make(n);
const device = new EventTarget();
device.name = 'Pretend Hub';
device.gatt = {
  connected: false,
  connect: async () => { device.gatt.connected = true; return {
    getPrimaryService: async s => ({
      getCharacteristic: async id => typeof id === 'string' && id.length > 20
        ? all[id.slice(4, 8)] : make('battery'),
    }),
  }; },
  disconnect: () => { device.gatt.connected = false;
                      device.dispatchEvent(new Event('gattserverdisconnected')); },
};
Object.defineProperty(navigator, 'bluetooth',
  { value: { requestDevice: async () => device } });
window.notify = (n, bytes) => {
  chars[n].value = new DataView(new Uint8Array(bytes).buffer);
  chars[n].dispatchEvent(new Event('characteristicvaluechanged'));
};
"""

bad = 0


def check(name, got, want):
    global bad
    if got == want:
        print("ok   ", name)
    else:
        bad += 1
        print("FAIL ", name, "\n   got ", got, "\n   want", want)


def num(name, v):
    return ('<value name="%s"><shadow type="math_number">'
            '<field name="NUM">%s</field></shadow></value>' % (name, v))


def blk(type_, fields=None, values="", statements="", nxt=""):
    f = "".join('<field name="%s">%s</field>' % kv for kv in (fields or {}).items())
    return ('<block type="%s">%s%s%s%s</block>'
            % (type_, f, values, statements, "<next>%s</next>" % nxt if nxt else ""))


def chain(*blocks):
    out = ""
    for b in reversed(blocks):
        if out:
            b = b[:-len("</block>")] + "<next>%s</next></block>" % out
        out = b
    return out


def body(name, block):
    return '<statement name="%s">%s</statement>' % (name, block)


def value(name, block):
    return '<value name="%s">%s</value>' % (name, block)


def program(*blocks):
    return ('<xml xmlns="https://developers.google.com/blockly/xml">'
            + blk("wd_start", nxt=chain(*blocks)) + "</xml>")


def run(page, xml):
    """Loads and runs a program; returns what it wrote to the outputs."""
    page.evaluate("x => { loadXml(x); window.written = []; }", xml)
    page.evaluate("() => runProgram()")
    return [b for n, b in page.evaluate("window.written") if n == "1565"]


def power(port, byte):
    return [port, 1, 1, byte]


def f32(v):
    return list(struct.pack("<f", v))


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script(FAKE)
        page.goto(PAGE)

        check("not connected: Run connects first", page.evaluate(
            "async () => { await runProgram(); return hub.name; }"), "Pretend Hub")

        page.evaluate("notify('1527', [1, 1, 0, 1]); notify('1527', [2, 1, 0, 9]);")
        check("ports named", page.evaluate(
            "[1, 2].map(p => document.getElementById('port' + p).textContent)"),
            ["motor", "train motor"])

        # speed 1..100 becomes power 30..100, negative is two's complement
        got = run(page, program(blk("wd_motor_on", {"PORT": "1"}, num("PCT", 100)),
                                blk("wd_motor_on", {"PORT": "2"}, num("PCT", -100)),
                                blk("wd_motor_on", {"PORT": "1"}, num("PCT", 50)),
                                blk("wd_motor_stop", {"PORT": "12"})))
        check("start and stop motors", got,
              [power(1, 100), power(2, 156), power(1, 65), power(1, 0), power(2, 0)])

        got = run(page, program(blk("wd_motor_for", {"PORT": "12"},
                                    num("SEC", 0.1) + num("PCT", 100))))
        check("run motors for a time", got,
              [power(1, 100), power(2, 100), power(1, 0), power(2, 0)])

        # the left motor faces the other way, so it is written inverted
        got = run(page, program(blk("wd_move_speed", values=num("PCT", 100)),
                                blk("wd_move_for", {"DIR": "FWD"}, num("SEC", 0.05)),
                                blk("wd_turn_for", {"SIDE": "R"}, num("SEC", 0.05))))
        check("move forward and turn right", got,
              [power(1, 156), power(2, 100), power(1, 0), power(2, 0),
               power(1, 156), power(2, 156), power(1, 0), power(2, 0)])

        got = run(page, program(blk("wd_move_set", {"PAIR": "21"}),
                                blk("wd_tank", values=num("L", 100) + num("R", -100)),
                                blk("wd_move_stop")))
        check("swapped pair and tank", got,
              [power(2, 156), power(1, 156), power(2, 0), power(1, 0)])

        got = run(page, program(blk("wd_light", {"COLOR": "255,0,0"}),
                                blk("wd_beep", values=num("FREQ", 262) + num("SEC", 0.5))))
        check("light and tone", got, [[6, 4, 3, 255, 0, 0], [5, 2, 4, 6, 1, 244, 1]])

        got = run(page, program(blk("wd_repeat", values=num("TIMES", 3), statements=body(
            "DO", blk("wd_motor_on", {"PORT": "1"}, num("PCT", 100))))))
        check("repeat", got, [power(1, 100)] * 3)

        # sensors: a tilt sensor on 1, a motion sensor on 2. The motion sensor
        # is read in SI units (a Float32, 0 to 10), as the SDK does; raw units
        # send nothing on a real hub.
        page.evaluate("window.written = []; notify('1527', [1, 1, 0, 34]); notify('1527', [2, 1, 0, 35]);")
        page.wait_for_timeout(50)
        check("sensors subscribed", [b for n, b in page.evaluate("window.written") if n == "1563"],
              [[1, 2, 1, 34, 0, 1, 0, 0, 0, 0, 1], [1, 2, 2, 35, 0, 1, 0, 0, 0, 2, 1]])
        page.evaluate("notify('1560', [0, 1, 20, 0]); notify('1560', [4, 2, %s]);"
                      % ", ".join(map(str, f32(7.0))))
        check("sensor values shown", page.evaluate(
            "[1, 2].map(p => document.getElementById('value' + p).textContent)"),
            ["x 20  y 0", "distance 7"])
        near = blk("logic_compare", {"OP": "EQ"},
                   value("A", blk("wd_distance")) + value("B", blk("math_number", {"NUM": 7})))
        got = run(page, program(blk("wd_if_else", values=value("COND", near), statements=
            body("DO", blk("wd_motor_on", {"PORT": "1"}, num("PCT", 100))) +
            body("ELSE", blk("wd_motor_on", {"PORT": "1"}, num("PCT", -100))))))
        check("distance", got, [power(1, 100)])
        tilted = blk("wd_tilted", {"DIR": "right"})
        got = run(page, program(blk("wd_if", values=value("COND", tilted), statements=
            body("DO", blk("wd_motor_on", {"PORT": "2"}, num("PCT", 100))))))
        check("tilted right", got, [power(2, 100)])

        page.evaluate("notify('1527', [2, 0])")
        run(page, program(blk("wd_wait_until", values=value("COND", blk(
            "logic_compare", {"OP": "LT"}, value("A", blk("wd_distance")) +
            value("B", blk("math_number", {"NUM": 3})))))))
        check("missing sensor is reported", "no motion sensor" in page.evaluate(
            "document.getElementById('hubOut').textContent"), True)

        # variables and a My Block with a parameter
        xml = ('<xml xmlns="https://developers.google.com/blockly/xml">'
               '<variables><variable id="v1">speed</variable><variable id="v2">p</variable></variables>'
               '<block type="procedures_defnoreturn"><mutation><arg name="p" varid="v2"></arg></mutation>'
               '<field name="NAME">go</field><statement name="STACK">'
               '<block type="wd_motor_on"><field name="PORT">1</field><value name="PCT">'
               '<block type="variables_get"><field name="VAR" id="v2">p</field></block></value></block>'
               '</statement></block>'
               '<block type="wd_start"><next>'
               '<block type="variables_set"><field name="VAR" id="v1">speed</field>'
               '<value name="VALUE"><block type="math_number"><field name="NUM">40</field></block></value>'
               '<next><block type="math_change"><field name="VAR" id="v1">speed</field>' +
               num("DELTA", 60) +
               '<next><block type="procedures_callnoreturn"><mutation name="go"><arg name="p"></arg></mutation>'
               '<value name="ARG0"><block type="variables_get"><field name="VAR" id="v1">speed</field>'
               '</block></value></block></next></block></next></block></next></block></xml>')
        check("variables and My Blocks", run(page, xml), [power(1, 100)])

        # Stop ends a forever loop and switches everything off
        page.evaluate("x => { loadXml(x); window.written = []; window.done = runProgram(); }",
                      program(blk("wd_forever", statements=body(
                          "DO", blk("wd_motor_on", {"PORT": "1"}, num("PCT", 100))))))
        page.wait_for_timeout(150)
        page.click("#btnStop")
        page.evaluate("window.done")
        got = [b for n, b in page.evaluate("window.written") if n == "1565"]
        check("Stop ends the program", got[-3:], [power(1, 0), power(2, 0), [5, 3, 0]])
        count = len(page.evaluate("window.written"))
        page.wait_for_timeout(150)
        check("nothing is sent after Stop", len(page.evaluate("window.written")), count)

        # Run while a program is running: the old one must not switch off the new one's motor
        page.evaluate("x => { loadXml(x); window.done = runProgram(); }",
                      program(blk("wd_forever", statements=body("DO", blk(
                          "wd_wait", values=num("SEC", 1))))))
        page.wait_for_timeout(50)
        got = run(page, program(blk("wd_motor_on", {"PORT": "1"}, num("PCT", 100))))
        page.evaluate("window.done")
        page.wait_for_timeout(50)
        got = [b for n, b in page.evaluate("window.written") if n == "1565"]
        check("Run again while running", got[-1], power(1, 100))

        # SPIKE and Robot Inventor motors (node-poweredup device types)
        for t, name in ((48, "SPIKE medium motor"), (49, "SPIKE large motor"), (65, "SPIKE small motor"),
                        (75, "Inventor medium motor"), (76, "Inventor large motor")):
            page.evaluate("t => notify('1527', [2, 1, 0, t])", t)
            check("type %d is named" % t, page.evaluate(
                "document.getElementById('port2').textContent"), name)

        # a port that drops while its motor runs: the hub cut the power
        cut = "() => document.getElementById('hubOut').textContent.includes('Port 2 dropped')"
        run(page, program(blk("wd_motor_on", {"PORT": "2"}, num("PCT", 100)),
                          blk("wd_motor_stop", {"PORT": "2"})))
        page.evaluate("notify('1527', [2, 0])")
        check("unplugging a stopped motor is not reported", page.evaluate(cut), False)
        page.evaluate("notify('1527', [2, 1, 0, 49])")
        run(page, program(blk("wd_motor_on", {"PORT": "2"}, num("PCT", 100))))
        page.evaluate("notify('1527', [2, 0])")
        check("power cut is reported", page.evaluate(cut), True)

        # SPIKE / Inventor force sensor (63) and BOOST colour sensor (37)
        text = lambda i: page.evaluate("i => document.getElementById(i).textContent", i)
        page.evaluate("window.written = []; notify('1527', [2, 1, 0, 63]); notify('1527', [1, 1, 0, 37]);")
        page.wait_for_timeout(50)
        check("new sensors named", [text("port1"), text("port2")],
              ["BOOST colour sensor", "force sensor"])
        check("new sensors subscribed", [b for n, b in page.evaluate("window.written") if n == "1563"],
              [[1, 2, 2, 63, 0, 1, 0, 0, 0, 0, 1], [1, 2, 1, 37, 0, 1, 0, 0, 0, 0, 1]])
        on = blk("wd_motor_on", {"PORT": "2"}, num("PCT", 100))
        when = lambda cond: program(blk("wd_if", values=value("COND", cond),
                                        statements=body("DO", on)))
        seen = blk("wd_color_is", {"COLOR": "0"})
        check("no colour before the first reading", run(page, when(seen)), [])
        check("force 0 is not pressed", run(page, when(blk("wd_force_pressed"))), [])
        page.evaluate("notify('1560', [0, 2, 25]); notify('1560', [1, 1, 9])")
        check("new values shown", [text("value2"), text("value1")], ["force 25 %  (2.5 N)", "red"])
        check("force pressed", run(page, when(blk("wd_force_pressed"))), [power(2, 100)])
        more = blk("logic_compare", {"OP": "EQ"},
                   value("A", blk("wd_force")) + value("B", blk("math_number", {"NUM": 2.5})))
        check("force in newtons", run(page, when(more)), [power(2, 100)])
        percent = blk("logic_compare", {"OP": "EQ"}, value("A", blk("wd_force", {"UNIT": "PCT"})) +
                      value("B", blk("math_number", {"NUM": 25})))
        check("force in percent", run(page, when(percent)), [power(2, 100)])
        check("sees red", run(page, when(blk("wd_color_is", {"COLOR": "9"}))), [power(2, 100)])
        number = blk("logic_compare", {"OP": "EQ"},
                     value("A", blk("wd_color")) + value("B", blk("math_number", {"NUM": 9})))
        check("colour number", run(page, when(number)), [power(2, 100)])
        page.evaluate("notify('1560', [2, 1, 255])")
        check("nothing seen", text("value1"), "no colour")

        # Powered Up lights: brightness is written as it is, 0 to 100
        got = run(page, program(blk("wd_ext_light", {"PORT": "1"}, num("PCT", 10)),
                                blk("wd_ext_light", {"PORT": "2"}, num("PCT", 200))))
        check("external light brightness", got, [power(1, 10), power(2, 100)])
        for t, name in ((46, "Control+ L motor"), (47, "Control+ XL motor")):
            page.evaluate("t => notify('1527', [2, 1, 0, t])", t)
            check("type %d is named" % t, text("port2"), name)

        # the SPIKE / Inventor ultrasonic sensor (62) gave no distance on a real hub
        page.evaluate("window.written = []; notify('1527', [2, 1, 0, 62]);")
        page.wait_for_timeout(50)
        check("ultrasonic sensor is named as not supported", text("port2"),
              "ultrasonic sensor (not supported)")
        check("and not subscribed", [b for n, b in page.evaluate("window.written") if n == "1563"], [])
        check("no distance block", page.evaluate("'wd_ultrasonic' in Blockly.Blocks"), False)

        # the Watch panel: both ports, live
        cards = lambda: page.evaluate(
            "[1, 2].map(p => ['wKind', 'wValue', 'wMore'].map(i => document.getElementById(i + p).textContent))")
        refresh = lambda: page.wait_for_timeout(250)
        check("Watch starts closed", page.is_visible("#watch"), False)
        page.evaluate("notify('1527', [1, 0]); notify('1527', [2, 0]);")
        page.click("#btnWatch")
        refresh()
        check("Watch opens", [page.is_visible("#watch"), page.is_visible("#wMsg")], [True, False])
        check("Watch: empty ports", cards(), [["", "empty", ""], ["", "empty", ""]])
        page.evaluate("notify('1527', [1, 1, 0, 34]); notify('1527', [2, 1, 0, 35]);"
                      "notify('1560', [0, 1, 12, 253]); notify('1560', [4, 2, %s]);"
                      % ", ".join(map(str, f32(7.0))))
        refresh()
        check("Watch: tilt and distance", cards(), [["Tilt sensor", "x 12  y -3", "tilt"],
                                                    ["Motion sensor", "7", "distance"]])
        page.evaluate("notify('1527', [1, 1, 0, 37]); notify('1527', [2, 1, 0, 63]);"
                      "notify('1560', [0, 1, 3]); notify('1560', [0, 2, 25]);")
        refresh()
        check("Watch: colour and force", cards(), [["Colour sensor", "blue", "colour"],
                                                   ["Force sensor", "2.5 N", "25 %"]])
        page.evaluate("notify('1527', [1, 1, 0, 1]); notify('1527', [2, 1, 0, 8]); motor(1, -100);")
        refresh()
        check("Watch: a motor running and a light", cards(),
              [["Motor", "On", "backward, power 100 %"], ["Light", "Off", "brightness 0 %"]])
        page.evaluate("motor(1, 0); motor(2, 50); notify('1527', [2, 1, 0, 62]);")
        refresh()
        check("Watch: stopped motor and no readings",
              [c[1:] for c in cards()], [["Stopped", "power 0 %"], ["\u2014", "no readings"]])
        page.evaluate("notify('1526', [1])")
        refresh()
        check("Watch: the hub button", "Button pressed" in page.inner_text("#wFoot"), True)
        page.click("#wClose")
        check("Watch closes", page.is_visible("#watch"), False)

        # the hub's own alerts, each one once per run
        page.evaluate("window.before = document.getElementById('hubOut').textContent.length")
        page.evaluate("notify('1529', [1]); notify('1528', [1]); notify('1528', [1])")
        check("an alert is not repeated", page.evaluate(
            "document.getElementById('hubOut').textContent.slice(window.before).split('low voltage').length - 1"), 1)
        check("high current alert", "too much current" in text("hubOut"), True)
        check("low voltage alert", "low voltage" in text("hubOut"), True)

        page.click("#btnExample")
        check("the example loads", page.evaluate("ws.getTopBlocks(false).length"), 1)
        check("project round trip", page.evaluate(
            "() => { const a = projectText(); loadXml(a); return a === projectText(); }"), True)
        check("no page errors", errors, [])
        browser.close()
    print("\n%d failed" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
