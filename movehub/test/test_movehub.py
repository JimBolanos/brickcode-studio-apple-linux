#!/usr/bin/env python3
"""The Move Hub page against a pretend hub (a fake navigator.bluetooth).
No real hub is involved.   python3 movehub/build.py && python3 movehub/test/test_movehub.py
"""
import os
import sys

from playwright.sync_api import sync_playwright

PAGE = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "movehub-blocks.html")

FAKE = """
window.written = []; window.times = []; window.asked = 0;
window.padState = null;
Object.defineProperty(navigator, 'getGamepads', { value: () => [window.padState] });
window.pad = (axes, held = {}) => { window.padState = { connected: true, id: 'Pretend Pad', axes,
  buttons: Array.from({ length: 17 }, (_, i) => ({ value: held[i] || 0, pressed: (held[i] || 0) > 0.5 })) }; };
const ch = new EventTarget();
Object.assign(ch, {
  writeValueWithoutResponse: async d => {
    written.push(Array.from(d)); times.push(performance.now()); motorWrite(Array.from(d));
    const v = { 0x3a: [30, 0, 251, 255, 0, 0], 0x38: [0, 0, 0, 0, 232, 3], 0x37: [16, 1] }[d[3]];
    if (d[2] === 0x41 && v) setTimeout(() => notify([4 + v.length, 0, 0x45, d[3], ...v]), 20);
  },
  startNotifications: async () => {},
});
const device = new EventTarget();
device.name = 'Technic Move';
device.gatt = {
  connected: false,
  connect: async () => { device.gatt.connected = true;
    return { getPrimaryService: async () => ({ getCharacteristic: async () => ch }) }; },
  disconnect: () => { device.gatt.connected = false;
    device.dispatchEvent(new Event('gattserverdisconnected')); },
};
Object.defineProperty(navigator, 'bluetooth', { value: { requestDevice: async () => (asked++, device) } });
window.enc = { 50: 0, 51: 0, 52: 0 }; window.blocked = {}; window.mute = false;
const speed = {}, watched = {};
const report = p => { const b = new DataView(new ArrayBuffer(4)); b.setInt32(0, Math.round(enc[p]), true);
  notify([8, 0, 0x45, p, ...new Uint8Array(b.buffer)]); };
window.report = report;
window.motorWrite = d => {
  if (d[2] === 0x41 && d[4] === 2 && !mute) { watched[d[3]] = true; setTimeout(() => report(d[3]), 10); }
  if (d[2] === 0x81 && d[3] in enc) speed[d[3]] = d[5] === 7 ? (d[6] << 24 >> 24) : 0;
};
let tick = performance.now();
setInterval(() => { const now = performance.now(), dt = (now - tick) / 1000; tick = now;
  for (const p in speed) if (speed[p] && !blocked[p]) { enc[p] += speed[p] * 10 * dt; if (watched[p]) report(+p); } }, 10);
window.notify = bytes => {
  ch.value = new DataView(new Uint8Array(bytes).buffer);
  ch.dispatchEvent(new Event('characteristicvaluechanged'));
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
    return ('<value name="%s"><shadow type="math_number"><field name="NUM">%s</field></shadow></value>'
            % (name, v))


def blk(type_, *parts, **fields):
    f = "".join('<field name="%s">%s</field>' % kv for kv in fields.items())
    return '<block type="%s">%s%s</block>' % (type_, f, "".join(parts))


def program(*blocks):
    out = ""
    for b in reversed(blocks):
        if out:
            b = b[:-len("</block>")] + "<next>%s</next></block>" % out
        out = b
    return ('<xml xmlns="https://developers.google.com/blockly/xml"><block type="mh_start">'
            "<next>%s</next></block></xml>" % out)


def run(page, xml):
    page.evaluate("x => { loadXml(x); written = []; times = []; }", xml)
    page.evaluate("() => runProgram()")
    return page.evaluate("written")


def drive(speed, steer, control=4):
    return [13, 0, 0x81, 0x36, 0x11, 0x51, 0, 3, 0, speed & 255, steer & 255, control, 0]


ARM = [drive(0, 0, 0x10), drive(0, 0, 0x08)]
A, B, S = 0x32, 0x33, 0x34


def spin(port, speed):
    return [9, 0, 0x81, port, 0x11, 7, speed & 255, 100, 3]


def free(port):
    return [8, 0, 0x81, port, 0x11, 0x51, 0, 0]


def printed(page, block):
    run(page, program(blk("mh_print", '<value name="WHAT">%s</value>' % block)))
    return page.evaluate("[...document.querySelectorAll('#hubOut .out')].at(-1).textContent")


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.add_init_script(FAKE)
        page.goto(PAGE)

        got = run(page, program(blk("mh_lamp", num("PCT", 100), LAMP="3")))
        check("simulator: nothing is sent, no device asked", [got, page.evaluate("asked")], [[], 0])
        check("simulator: lamp 3 lit", page.evaluate("car.lamps"), [0, 0, 100, 0, 0, 0])

        page.evaluate("() => connect()")
        check("connected", page.evaluate("document.getElementById('hubState').textContent"), "ready")

        got = run(page, program(blk("mh_drive_for", num("SPEED", 50), num("STEER", -30), num("SEC", 0.2))))
        check("arm, drive, stop", got, ARM + [drive(50, -30), drive(0, 0)])
        gaps = page.evaluate("times.slice(1).map((t, i) => t - times[i])")
        check("at least 60 ms between writes", all(g >= 55 for g in gaps), True)

        got = run(page, program(blk("mh_drive_for", num("SPEED", 500), num("STEER", 500), num("SEC", 0.1))))
        check("armed once; values clamped", got, [drive(100, 97), drive(0, 0)])

        got = run(page, program(blk("mh_drive_for", num("SPEED", 40), num("STEER", 0), num("SEC", 1.3))))
        check("a held command is refreshed", got.count(drive(40, 0)) >= 3 and got[-1] == drive(0, 0), True)

        got = run(page, program(blk("mh_drive", num("SPEED", -60), num("STEER", 0))))
        check("the car stops when the program ends", got, [drive(-60, 0), drive(0, 0)])

        got = run(page, program(blk("mh_car_lights", MODE="0"), blk("mh_steer", num("STEER", 20))))
        check("car lights and steer", got, [drive(0, 0, 0), drive(0, 20, 0), drive(0, 0, 0)])

        got = run(page, program(blk("mh_lamp", num("PCT", 50), LAMP="6"),
                                blk("mh_lamps", num("PCT", 0)),
                                blk("mh_led", COLOR="9")))
        check("lamps and hub light", got, [
            [9, 0, 0x81, 0x35, 0x11, 0x51, 0, 32, 50],
            [9, 0, 0x81, 0x35, 0x11, 0x51, 0, 63, 0],
            [8, 0, 0x81, 0x3F, 0x11, 0x51, 0, 9]])

        # ports are taken from what the hub reports
        page.evaluate("notify([15, 0, 4, 0x3e, 1, 0x17, 0, 0, 0, 0, 0, 0, 0, 0, 0])")
        got = run(page, program(blk("mh_led", COLOR="3")))
        check("port found by type", got, [[8, 0, 0x81, 0x3E, 0x11, 0x51, 0, 3]])

        page.evaluate("notify([6, 0, 1, 6, 6, 87])")
        got = run(page, program(blk("mh_print", '<value name="WHAT">%s</value>' % blk("mh_battery"))))
        check("battery block", page.evaluate(
            "[...document.querySelectorAll('#hubOut .out')].at(-1).textContent"), "87")

        got = run(page, program(blk("mh_motor_for", num("SEC", 0.2), num("PCT", 50), MOTOR="AB")))
        check("both drive motors; A is mirrored", got, [spin(A, -50), spin(B, 50), free(A), free(B)])
        began = page.evaluate("performance.now()")
        got = run(page, program(blk("mh_motor_for", num("SEC", 9), num("PCT", 100), MOTOR="C")))
        # the refresh repeats the command while it is held
        check("steering motor: 40 % at most", [f for i, f in enumerate(got) if not i or f != got[i - 1]],
              [spin(S, 40), free(S)])
        check("steering motor: 1 s at most", page.evaluate("performance.now()") - began < 2500, True)
        got = run(page, program(blk("mh_motor_on", num("PCT", 30), MOTOR="B")))
        check("motors stop when the program ends", got, [spin(B, 30), free(B)])
        got = run(page, program(blk("mh_drive", num("SPEED", 40), num("STEER", 0)),
                                blk("mh_motor_on", num("PCT", 30), MOTOR="A")))
        check("a motor block ends driving", got, [drive(40, 0), drive(0, 0), spin(A, -30), free(A)])
        got = run(page, program(blk("mh_motor_on", num("PCT", 30), MOTOR="B"),
                                blk("mh_drive", num("SPEED", 40), num("STEER", 0))))
        check("driving frees the motors", got, [spin(B, 30), free(B), drive(40, 0), drive(0, 0)])

        check("tilt x", printed(page, blk("mh_tilt", AXIS="0")), "30")
        check("tilt subscription", page.evaluate("written"), [[10, 0, 0x41, 0x3A, 0, 5, 0, 0, 0, 1]])
        check("tilt y is signed", printed(page, blk("mh_tilt", AXIS="1")), "-5")
        check("subscribed once", page.evaluate("written"), [])
        check("acceleration z", printed(page, blk("mh_accel", AXIS="2")), "1000")
        check("temperature", printed(page, blk("mh_temp")), "27.2")

        axis = lambda name: printed(page, blk("mh_stick", AXIS=name))
        check("no controller reads 0", axis("RT"), "0")
        page.evaluate("pad([0.5, -1, 0.05, 0], { 7: 0.8, 0: 1 })")
        check("sticks and trigger", [axis(n) for n in ("LX", "LY", "RX", "RT")], ["50", "100", "0", "80"])
        check("button A", printed(page, blk("mh_button", BUTTON="0")), "true")
        check("button B", printed(page, blk("mh_button", BUTTON="1")), "false")

        page.evaluate("pad([0.5, 0, 0, 0], { 7: 0.6 }); written = []")
        page.click("#btnPad")
        page.evaluate("() => { window.going = runProgram(); }")
        page.wait_for_timeout(450)
        check("controller drives; same frame not repeated", page.evaluate("written"),
              [drive(60, 50)])
        page.evaluate("pad([0, 0, 0, 0])")
        page.wait_for_timeout(200)
        check("released controller stops the car", page.evaluate("written.at(-1)"), drive(0, 0))
        page.click("#btnStop")
        page.evaluate("() => going")

        run(page, program(blk("mh_sound", SOUND="horn")))
        check("horn plays on the computer", page.evaluate("[...playing.keys()]"), ["horn"])
        page.evaluate("x => loadXml(x)", program(blk("mh_engine", ON="1"), blk("mh_wait", num("SEC", 0.5))))
        page.evaluate("() => { window.going = runProgram(); }")
        page.wait_for_timeout(150)
        check("engine sound on", page.evaluate("!!engine"), True)
        check("the engine is a loop of firing pulses, not a bare tone",
              page.evaluate("[engine instanceof AudioBufferSourceNode, engine.loop, engine.buffer.duration]"),
              [True, True, 1])
        check("it revs with speed, forwards or backwards",
              page.evaluate("[revs(0).rate, revs(100).rate > 3, revs(-100).rate === revs(100).rate, revs(100).cutoff > revs(0).cutoff]"),
              [1, True, True, True])
        page.evaluate("() => going")
        check("silent when the program ends", page.evaluate("[!!engine, playing.size]"), [False, 0])
        page.evaluate("padState = null")

        turn = lambda m, deg, pct=50: run(page, program(blk("mh_turn", num("DEG", deg), num("PCT", pct), MOTOR=m)))
        where = lambda m: float(printed(page, blk("mh_position", MOTOR=m)))
        near = lambda got, want: abs(got - want) <= 25

        page.evaluate("enc[50] = enc[51] = enc[52] = 0")  # earlier tests turned them
        got = turn("B", 180)
        check("turn B by 180 degrees", near(page.evaluate("enc[0x33]"), 180), True)
        check("...then lets it free", got[-1], free(B))
        check("no position commands (they can crash the hub)",
              [f for f in got if f[2] == 0x81 and f[5] in (0x0B, 0x0D)], [])
        check("position reporter", near(where("B"), 180), True)
        turn("B", -90)
        check("negative degrees turn back", near(where("B"), 90), True)
        turn("A", 90)
        check("A is mirrored in position too",
              [near(page.evaluate("enc[0x32]"), -90), near(where("A"), 90)], [True, True])
        run(page, program(blk("mh_zero", MOTOR="B")))
        check("reset position", where("B"), 0)

        page.evaluate("blocked[0x34] = true")
        began = page.evaluate("performance.now()")
        got = turn("C", 720, 100)
        check("a blocked motor is stopped", [got[-1], page.evaluate("performance.now()") - began < 4000],
              [free(S), True])
        check("...at 40 % on the Porsche", max(f[6] for f in got if f[2] == 0x81 and f[5] == 7), 40)
        page.evaluate("blocked[0x34] = false")
        got = run(page, program(blk("mh_motor_on", num("PCT", 80), MOTOR="C")))
        check("Porsche: C cannot be left running", got, [])

        page.select_option("#model", "own")
        got = run(page, program(blk("mh_motor_on", num("PCT", 80), MOTOR="C")))
        check("own build: C is a normal motor", got, [spin(S, 80), free(S)])
        began = page.evaluate("performance.now()")
        got = run(page, program(blk("mh_motor_for", num("SEC", 1.3), num("PCT", 100), MOTOR="C")))
        check("own build: no limits on C", [got[0], page.evaluate("performance.now()") - began > 1250],
              [spin(S, 100), True])
        page.select_option("#model", "porsche")

        page.evaluate("() => disconnect()")
        page.evaluate("async () => { mute = true; await connect(); }")
        got = turn("B", 90)
        check("no position reports: the motor does not start",
              [f for f in got if f[2] == 0x81], [])
        page.evaluate("mute = false")
        run(page, program(blk("mh_drive_for", num("SPEED", 20), num("STEER", 0), num("SEC", 0.1))))  # arm again

        page.evaluate("x => { loadXml(x); written = []; }",
                      program(blk("mh_drive_for", num("SPEED", 70), num("STEER", 0), num("SEC", 30))))
        page.evaluate("() => { window.going = runProgram(); }")
        page.wait_for_timeout(400)
        page.click("#btnStop")
        page.evaluate("() => going")
        check("Stop halts the car", page.evaluate("written.at(-1)"), drive(0, 0))

        page.evaluate("() => { written = []; return disconnect(); }")
        check("disconnect stops and ends the session", page.evaluate("written"),
              [drive(0, 0), [4, 0, 2, 2]])

        shown = lambda i: page.evaluate("id => document.getElementById(id).textContent", i)
        page.evaluate("async () => { if (hub.char) await disconnect(); written = []; }")
        page.click("#btnWatch")
        page.wait_for_timeout(250)
        check("watch opens on the simulator", [page.is_visible("#watch"), shown("wState")], [True, "simulator"])
        before = int(shown("wB")[:-1])
        run(page, program(blk("mh_motor_for", num("SEC", 0.3), num("PCT", 50), MOTOR="B")))
        page.wait_for_timeout(250)
        check("watch follows the simulated motor", 100 < int(shown("wB")[:-1]) - before < 220, True)

        page.evaluate("async () => { enc[50] = enc[51] = enc[52] = 0; written = []; await connect(); }")
        page.wait_for_timeout(1500)
        got = page.evaluate("written")
        check("watch only asks for readings", [f for f in got if f[2] == 0x81], [])
        check("...of the motors and sensors", sorted(f[3] for f in got if f[2] == 0x41),
              [0x32, 0x33, 0x34, 0x37, 0x38, 0x3A])
        page.evaluate("notify([6, 0, 1, 6, 6, 87]); enc[0x33] = 450; report(0x33)")
        page.wait_for_timeout(250)
        check("live values", [shown(i) for i in ("wState", "wB", "wTilt", "wAccel", "wTemp", "wBattery")],
              ["live", "450°", "x 30°  y -5°", "0 0 1000", "27.2 °C", "87 %"])
        kinds = lambda: page.evaluate("['cA', 'cC'].map(i => document.querySelector('#' + i + ' small').textContent)")
        porsche = kinds()
        page.evaluate("document.getElementById('model').value = 'own'")
        page.wait_for_timeout(250)
        check("motor names follow the model", [porsche, kinds()],
              [["Drive motor", "Steering motor"], ["Motor", "Motor"]])
        page.evaluate("document.getElementById('model').value = 'porsche'")
        where = page.evaluate("[...document.querySelectorAll('#wBody .wcard')].filter(c => c.querySelector('.wport'))"
                              ".map(c => c.id + ' ' + c.parentElement.id)")
        check("A at the left, B at the right, C below", where, ["cA wLeft", "cC wBottom", "cB wRight"])
        ends = page.evaluate("""(() => {
          const art = $('wArt').getBoundingClientRect(), at = $('wBody').getBoundingClientRect();
          return [...$('wLines').children].map(p => { const e = p.getPointAtLength(p.getTotalLength());
            return [(e.x - art.left + at.left) / art.width, (e.y - art.top + at.top) / art.height]
              .map(v => Math.round(v * 100) / 100); }); })()""")
        check("lines end at the motor outputs: A B on the sides, C at the end", ends,
              [[0.05, 0.13], [0.95, 0.13], [0.5, 0.99]])
        page.click("#wClose")
        check("watch closes", page.is_visible("#watch"), False)

        page.click("#btnExample")
        check("example loads", page.evaluate("ws.getAllBlocks(false).length > 5"), True)
        check("no page errors", errors, [])
        browser.close()
    sys.exit(1 if bad else 0)


main()
