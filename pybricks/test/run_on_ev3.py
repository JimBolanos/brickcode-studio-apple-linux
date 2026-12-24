#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run on EV3, checked against a pretend EV3 that frames its messages with
Pybricks' own C code.

The EV3 with Pybricks 4 speaks the Pybricks profile over a serial byte
stream, the same on the USB cable and on Bluetooth Classic, each message
framed with the SPIKE variant of COBS. The page reaches it through Web
Serial. Here navigator.serial is replaced by a port whose other end is this
script, and this script encodes and decodes every frame with cobs.c from
pybricks-micropython (lib/pbio/src/cobs.c, MIT, copied into fake_ev3/ and
compiled on the fly), so the page's own COBS is checked against the
firmware's, not against itself.

It also compares the two COBS implementations directly on 400 payloads,
including the block-size edges (84, 85, 168, 169 bytes).
"""

import ctypes
import os
import random
import subprocess
import sys
import tempfile

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = "file://" + os.path.join(os.path.dirname(HERE), "pybricks-blocks.html")
SRC = os.path.join(HERE, "fake_ev3")
bad = 0


def build_cobs():
    out = os.path.join(tempfile.mkdtemp(), "libcobs.so")
    subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-I", SRC, "-o", out,
                    os.path.join(SRC, "cobs.c")], check=True)
    return ctypes.CDLL(out)


L = build_cobs()


def c_enc(prefix, payload):
    src = (ctypes.c_uint8 * max(1, len(payload)))(*payload)
    dst = (ctypes.c_uint8 * (len(payload) * 2 + 16))()
    n = L.pbio_cobs_encode_prefixed(ctypes.c_uint8(prefix), src, len(payload), dst)
    return list(dst[:n])


def c_dec(frame):
    src = (ctypes.c_uint8 * max(1, len(frame)))(*frame)
    pre = ctypes.c_uint8()
    dst = (ctypes.c_uint8 * 4096)()
    n = L.pbio_cobs_decode_prefixed(src, len(frame), ctypes.byref(pre), dst, 4096)
    return [pre.value] + list(dst[:n]) if n else None


class FakeEV3:
    """The hub side of pbio/serial.c, as far as a download goes."""

    MAX_WRITE = 40           # so a program goes in several chunks

    def __init__(self):
        self.rx = []
        self.commands = []
        self.subscribed = False
        self.frames_in = 0

    def status(self, running):
        return c_enc(2, [0, 0x40 if running else 0, 0, 0, 0, 0, 0])

    def write(self, data):
        out = []
        for b in data:
            if b != 2:
                self.rx.append(b)
                continue
            m = c_dec(self.rx)
            self.rx = []
            if not m:
                continue
            self.frames_in += 1
            kind, body = m[0], m[1:]
            if kind == 1:                                   # subscribe
                self.subscribed = bool(body[0])
                out += self.status(False)
            elif kind == 3:                                 # read
                service, cid = body[0], body[1] | body[2] << 8
                value = {(1, 0x2a00): b"robot (EV3)", (1, 0x2a26): b"v4.1.3",
                         (1, 0x2a28): b"1.7.0"}.get((service, cid))
                if (service, cid) == (2, 3):
                    value = (self.MAX_WRITE.to_bytes(2, "little") + (0b10).to_bytes(4, "little")
                             + (200000).to_bytes(4, "little") + bytes([5]))
                out += c_enc(3, body[:3] + list(value or b""))
            elif kind == 2:                                 # command
                tag, cmd = body[0], body[1:]
                self.commands.append(cmd)
                if len(cmd) > self.MAX_WRITE:
                    out += c_enc(1, [tag, 5, 0, 0, 0])       # value not allowed
                    continue
                out += c_enc(1, [tag, 0, 0, 0, 0])
                if cmd[0] == 1 and self.subscribed:
                    out += self.status(True)
                    out += c_enc(2, [1] + list(b"hello from the EV3\n"))
        return out


FAKE_PORT = r"""
(() => {
  let feed = null;
  const port = {
    getInfo() { return window.__ev3_info; },
    async open(o) { window.__ev3_opened = o; },
    async setSignals(s) { window.__ev3_signals = s; },
    async close() {},
    readable: new ReadableStream({ start(c) { feed = c; } }),
    writable: new WritableStream({ async write(chunk) {
      const back = await window.__ev3write(Array.from(chunk));
      if (back.length) feed.enqueue(new Uint8Array(back));
    } })
  };
  window.__ev3_info = { usbVendorId: 0x0694, usbProductId: 5 };
  Object.defineProperty(navigator, "serial", { value: {
    async requestPort(opts) { window.__ev3_filters = opts; return port; } } });
})();
"""

SIMPLE = ('<xml xmlns="https://developers.google.com/blockly/xml">'
          '<block type="pb_program" x="30" y="30"><statement name="DO">'
          '<block type="pb_beep"><value name="FREQ"><shadow type="pb_number"><field name="NUM">440'
          '</field></shadow></value><value name="MS"><shadow type="pb_number"><field name="NUM">'
          '100</field></shadow></value></block></statement></block></xml>')
OLD_ONLY = ('<xml xmlns="https://developers.google.com/blockly/xml">'
            '<block type="pb_program" x="30" y="30"><statement name="DO">'
            '<block type="pb_image"><field name="IMG">ANGRY</field></block>'
            '</statement></block></xml>')


def fail(name, msg):
    global bad
    print("%-30s FALLO  %s" % (name, msg))
    bad += 1


def main():
    # ---- the two COBS, side by side
    random.seed(7)
    cases = []
    for _ in range(400):
        n = random.choice([1, 2, 5, 83, 84, 85, 86, 168, 169, 250, 300])
        r = random.random()
        payload = ([random.choice([0, 1, 2, 3]) for _ in range(n)] if r < 0.3 else
                   [0] * n if r < 0.5 else [random.randrange(256) for _ in range(n)])
        cases.append((random.choice([1, 2, 3]), payload))

    with sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page()
        page.goto(PAGE)
        page.wait_for_function("window.__ready === true")
        js = page.evaluate("cs => cs.map(c => { const e = window.__cobs.encode(c[0], c[1]);"
                           " return [e, window.__cobs.decode(e.slice(0, -1))]; })", cases)
        wrong = sum(1 for (pre, pay), (je, jd) in zip(cases, js)
                    if je != c_enc(pre, pay) or jd != [pre] + pay)
        if wrong:
            fail("COBS like the firmware", "%d of %d differ" % (wrong, len(cases)))
        else:
            print("%-30s OK     %d tramas iguales a cobs.c" % ("COBS like the firmware", len(cases)))
        br.close()

        for via, info in (("USB", "{ usbVendorId: 0x0694, usbProductId: 5 }"),
                          ("Bluetooth", "{ bluetoothServiceClassId: 'c5f50101-8280-46da-89f4-6d8051e4aeef' }")):
            ev3 = FakeEV3()
            br = pw.chromium.launch()
            page = br.new_page()
            page.add_init_script(FAKE_PORT)
            page.add_init_script("window.__ev3_info_override = %s;" % info)
            page.expose_function("__ev3write", ev3.write)
            page.goto(PAGE)
            page.wait_for_function("window.__ready === true")
            page.evaluate("() => { window.__ev3_info = window.__ev3_info_override; }")
            page.evaluate("x => window.__load(x)", SIMPLE)
            # unsaved, the program is "main"; saved, it takes the project's name
            prog = "main" if via == "USB" else "sumo-bot 2"
            if prog != "main":
                page.evaluate("n => window.__name(n)", "sumo-bot 2.pybricks")
            page.click("#btnUsb" if via == "USB" else "#btnBle")
            page.wait_for_function("document.getElementById('hubState').textContent === 'ready'",
                                   timeout=20000)
            page.click("#btnRun")
            page.wait_for_function("document.getElementById('hubOut').textContent.includes('hello from the EV3')",
                                   timeout=20000)
            page.wait_for_timeout(200)
            res = page.evaluate("""async () => {
                const c = await window.__compile(window.__code());
                return { mpy: Array.from(c.mpy), out: document.getElementById('hubOut').textContent,
                         state: document.getElementById('hubState').textContent,
                         filters: window.__ev3_filters, dtr: window.__ev3_signals };
            }""")
            name = "run on EV3 over " + via
            w, mpy = ev3.commands, res["mpy"]
            want = list(len(mpy).to_bytes(4, "little")) + list(prog.encode() + b"\0") + mpy
            problems = []
            if w[0] != [3, 0, 0, 0, 0]:
                problems.append("first command %s" % w[0])
            ram, off = [], 0
            for m in w[1:-2]:
                if m[0] != 4 or int.from_bytes(bytes(m[1:5]), "little") != off:
                    problems.append("bad ram write at %d" % off)
                    break
                ram += m[5:]
                off += len(m) - 5
            if ram != want:
                problems.append("program bytes differ")
            if len(w) < 4:
                problems.append("too few chunks")
            if w[-2] != [3] + list(len(want).to_bytes(4, "little")):
                problems.append("size %s" % w[-2])
            if w[-1] != [1, 0]:
                problems.append("start %s" % w[-1])
            if "\u201c%s\u201d" % prog not in res["out"]:
                problems.append("did not say the name " + prog)
            if "over " + via not in res["out"]:
                problems.append("did not say it was " + via)
            if res["state"] != "running":
                problems.append("state " + res["state"])
            f = res["filters"] or {}
            usb_f = {"usbVendorId": 0x0694, "usbProductId": 5}
            bt_f = {"bluetoothServiceClassId": "c5f50101-8280-46da-89f4-6d8051e4aeef"}
            if via == "USB" and f.get("filters") != [usb_f]:
                problems.append("the USB button should list USB only: %s" % f)
            if via == "Bluetooth" and (f.get("filters") != [bt_f] or
                    bt_f["bluetoothServiceClassId"] not in f.get("allowedBluetoothServiceClassIds", [])):
                problems.append("the Bluetooth button should list paired EV3s only: %s" % f)
            if problems:
                fail(name, "; ".join(problems))
                print(res["out"])
            else:
                print("%-30s OK     %d comandos, %d bytes, %d tramas"
                      % (name, len(w), len(want), ev3.frames_in))

            # stop, then a program the EV3 cannot run
            page.click("#btnStop")
            page.wait_for_timeout(300)
            if ev3.commands[-1] != [0]:
                fail("stop " + via, ev3.commands[-1])
            else:
                print("%-30s OK" % ("stop " + via))
            n = len(ev3.commands)
            page.evaluate("x => window.__load(x)", OLD_ONLY)
            page.click("#btnRun")
            page.wait_for_timeout(300)
            out = page.evaluate("document.getElementById('hubOut').textContent")
            if len(ev3.commands) != n or "microSD" not in out:
                fail("refuses microSD-only " + via, out[-200:])
            else:
                print("%-30s OK     no manda nada" % ("refuses microSD-only " + via))
            br.close()

    print("\nFALLOS: %d" % bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
