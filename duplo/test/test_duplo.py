#!/usr/bin/env python3
"""duplo-control.html against a pretend DUPLO train. No real train is involved."""
import os, sys
from playwright.sync_api import sync_playwright

PAGE = "file://" + os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "duplo-control.html")

FAKE = """
window.written = [];
window.padState = null;
Object.defineProperty(navigator, 'getGamepads', { value: () => [window.padState] });
window.press = (...held) => { window.padState = { connected: true,
  buttons: Array.from({ length: 17 }, (_, i) => ({ pressed: held.includes(i) })) }; };
const ch = new EventTarget();
window.notify = bytes => { ch.value = new DataView(new Uint8Array(bytes).buffer);
  ch.dispatchEvent(new Event('characteristicvaluechanged')); };
const attach = (port, type) => notify([15, 0, 4, port, 1, type, 0, 0, 0, 0, 0, 0, 0, 0, 0]);
Object.assign(ch, {
  writeValueWithoutResponse: async d => written.push(Array.from(d)),
  startNotifications: async () => setTimeout(() => {
    attach(0, 41); attach(1, 42); attach(17, 23); attach(18, 43); attach(19, 44); }, 20),
});
const device = new EventTarget();
device.name = 'Train Base';
device.gatt = { connected: false,
  connect: async () => { device.gatt.connected = true;
    return { getPrimaryService: async () => ({ getCharacteristic: async () => ch }) }; },
  disconnect: () => { device.gatt.connected = false; device.dispatchEvent(new Event('gattserverdisconnected')); } };
Object.defineProperty(navigator, 'bluetooth', { value: { requestDevice: async () => device } });
"""

bad = 0
def check(name, got, want):
    global bad
    bad += got != want
    print("ok   " if got == want else "FAIL ", name, "" if got == want else "\n   got  %r\n   want %r" % (got, want))

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.add_init_script(FAKE)
    page.goto(PAGE)
    text = lambda i: page.text_content("#" + i)
    sent = lambda: page.evaluate("written.splice(0)")
    settle = lambda: page.wait_for_timeout(300)

    check("the train is drawn", page.evaluate("document.getElementById('art').naturalWidth"), 450)
    check("controls are off until connected", page.is_disabled("#stop"), True)
    page.click("#connect"); page.wait_for_timeout(600)
    got = sent()
    check("connected", [text("state"), page.is_disabled("#stop")], ["Train Base", False])
    check("asks for battery, colour and speed reports",
          [f for f in ([5, 0, 1, 6, 2], [10, 0, 0x41, 18, 1, 1, 0, 0, 0, 1], [10, 0, 0x41, 19, 0, 1, 0, 0, 0, 1]) if f not in got], [])
    check("nothing moves on connect", [f for f in got if f[2] == 0x81], [])

    page.fill("#speed", "50"); settle()
    check("forward", sent(), [[8, 0, 0x81, 0, 0x11, 0x51, 0, 50]])
    page.fill("#speed", "-40"); settle()
    check("backwards", sent(), [[8, 0, 0x81, 0, 0x11, 0x51, 0, 256 - 40]])
    page.click("#stop"); settle()
    check("stop", [sent(), page.input_value("#speed")], [[[8, 0, 0x81, 0, 0x11, 0x51, 0, 0]], "0"])

    page.click("text=Horn"); settle()
    check("horn", sent(), [[10, 0, 0x41, 1, 1, 1, 0, 0, 0, 1], [8, 0, 0x81, 1, 0x11, 0x51, 1, 9]])
    page.click("text=Steam"); settle()
    check("steam", sent()[-1], [8, 0, 0x81, 1, 0x11, 0x51, 1, 10])
    page.click("[title=red]"); settle()
    check("red light", sent(), [[10, 0, 0x41, 17, 0, 1, 0, 0, 0, 1], [8, 0, 0x81, 17, 0x11, 0x51, 0, 9]])

    page.evaluate("notify([5,0,0x45,18,9]); notify([6,0,0x45,19,0xf6,0xff]); notify([6,0,1,6,6,80])"); settle()
    check("readings", [text("colour"), text("measured"), text("battery")], ["red", "-10", "80 %"])

    page.fill("#speed", "60"); settle(); sent()
    page.click("#connect"); settle()
    check("disconnect stops the train first", [sent()[:1], text("state")],
          [[[8, 0, 0x81, 0, 0x11, 0x51, 0, 0]], "not connected"])
    motor = lambda v: [8, 0, 0x81, 0, 0x11, 0x51, 0, v & 255]
    page.click("#connect"); page.wait_for_timeout(600); sent()
    page.keyboard.press("ArrowUp"); page.keyboard.press("ArrowUp"); settle()
    check("arrow up adds 10 each press", [sent(), text("shown")], [[motor(10), motor(20)], "20"])
    page.keyboard.press("ArrowDown"); settle()
    check("arrow down", sent(), [motor(10)])
    page.keyboard.press("Space"); settle()
    check("space stops", sent(), [motor(0)])
    page.keyboard.press("h"); settle()
    check("h is the horn", sent()[-1], [8, 0, 0x81, 1, 0x11, 0x51, 1, 9])

    page.evaluate("press(12)"); settle()
    check("Xbox d-pad up: one step, even if held", sent(), [motor(10)])
    page.evaluate("press()"); settle(); page.evaluate("press(12)"); settle()
    check("...and another after letting go", sent(), [motor(20)])
    page.evaluate("press(1)"); settle()
    check("Xbox B stops", sent(), [motor(0)])
    page.evaluate("press(0)"); settle()
    check("Xbox A is the horn", sent()[-1], [8, 0, 0x81, 1, 0x11, 0x51, 1, 9])
    page.evaluate("padState = null")
    page.set_viewport_size({"width": 400, "height": 800})
    check("fits a narrow window", page.evaluate("document.documentElement.scrollWidth <= 400"), True)
    check("no page errors", errors, [])
    browser.close()
sys.exit(1 if bad else 0)
