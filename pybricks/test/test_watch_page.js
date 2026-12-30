// The Watch panel of the built pages against a simulated hub: a fake Web
// Bluetooth (or Web Serial for the EV3) with a REPL that runs the pasted
// reader on the fake pybricks of watch_fake.py.
// Usage: node test_watch_page.js [folder for screenshots]
const path = require("path");
const { execFileSync } = require("child_process");
const fs = require("fs");
const assert = require("assert");
const { chromium } = require("playwright");

const page_ = name => "file://" + path.join(__dirname, "..", name);
const shots = process.argv[2];
const src = fs.readFileSync(path.join(__dirname, "..", "index.html"), "utf8");
// the page's own serial framing, so the fake EV3 speaks it too
const COBS = src.slice(src.indexOf("var COBS_DELIM"), src.indexOf("/* ---- Web Serial"));

function fakeHub(cfg) {
  const log = window.SIM = { sent: [], running: false, code: "" };
  let emit, typed = "", pasting = false, timer = null, session = 0;
  const text = t => {
    const b = new TextEncoder().encode(t);
    for (let i = 0; i < b.length; i += 60) emit([1, ...b.slice(i, i + 60)]);
  };
  const status = () => emit([0, log.running ? 64 : 0, 0, 0, 0, 0, 0]);
  const stop = () => { session++; clearInterval(timer); log.running = false; pasting = false; typed = ""; status(); };
  log.stop = stop;
  log.start = () => { log.running = true; status(); };
  async function command(bytes) {
    const cmd = bytes[0];
    log.sent.push(cmd === 1 ? "start " + bytes[1] : String(cmd));
    if (cmd === 0) stop();
    if (cmd === 1) {
      log.running = true;
      const mine = session;
      // as on a real hub, the status report comes after the command's answer
      setTimeout(() => { if (mine !== session) return; status();
                         if (bytes[1] === 128) text("MicroPython\r\n>>> "); }, 150);
    }
    if (cmd === 6) {
      for (const ch of new TextDecoder().decode(bytes.slice(1))) {
        if (ch === "\x05") { pasting = true; typed = ""; text("\r\npaste mode\r\n=== "); }
        else if (ch === "\x04" && pasting) {
          pasting = false;
          log.code = typed.replace(/\r/g, "\n");
          const mine = session;
          const lines = await window.runReader(log.code, cfg.plugged);
          if (mine !== session) continue;
          const beat = () => lines.forEach(l => text(l + "\r\n"));
          beat(); timer = setInterval(beat, 100);
        } else {
          typed += ch;
          if (pasting && ch === "\r") text("\r\n=== ");
        }
      }
    }
  }
  const view = a => new DataView(new Uint8Array(a).buffer);
  const value = a => ({ readValue: async () => view(a) });
  const str = s => Array.from(new TextEncoder().encode(s));
  const caps = [158, 0, 2, 0, 0, 0, 0, 0, 4, 0, 1];

  const listeners = [];
  const control = {
    addEventListener: (t, f) => listeners.push(f), startNotifications: async () => {},
    writeValueWithResponse: async b => command(new Uint8Array(b)),
  };
  const dev = { name: "Sim Hub", addEventListener: (t, f) => { dev.off = f; },
    gatt: { disconnect: () => dev.off && dev.off(), connect: async () => ({
      getPrimaryService: async id => ({ getCharacteristic: async c =>
        id === 0x180a ? value(str("1.6.0"))
          : String(c).startsWith("c5f50003") ? value(caps) : control }) }) } };
  Object.defineProperty(navigator, "bluetooth", { value: { requestDevice: async () => {
    emit = a => listeners.forEach(f => f({ target: { value: view(a) } }));
    return dev;
  } } });

  // the EV3: the same hub behind a serial port
  (0, eval)(cfg.cobs);
  let toPage, rx = [];
  const frame = (type, payload) => toPage.enqueue(cobsEncode(type, payload));
  const port = {
    getInfo: () => ({ usbVendorId: 0x694 }), open: async () => {
      emit = a => frame(2, a);
      port.readable = new ReadableStream({ start: c => { toPage = c; } });
      port.writable = new WritableStream({ write: async data => {
        for (const byte of data) {
          if (byte !== 2) { rx.push(byte); continue; }
          const m = cobsDecode(rx); rx = [];
          if (m[0] === 2) { await command(new Uint8Array(m.slice(2))); frame(1, [m[1], 0, 0, 0, 0]); }
          if (m[0] === 3) {
            const id = m[2] | (m[3] << 8);
            const v = m[1] === 2 ? caps : str(id === 0x2a00 ? "Sim EV3" : id === 0x2a28 ? "1.6.0" : "4.1.0");
            frame(3, [m[1], m[2], m[3], ...v]);
          }
        }
      } });
    }, setSignals: async () => {}, close: async () => {},
  };
  Object.defineProperty(navigator, "serial", { value: { requestPort: async () => port } });
}

const PUP = { A: ["motor", 49], B: ["motor", 48], C: ["color", 61], D: ["force", 63], E: ["dist", 62] };
const CASES = [
  { page: "spike-blocks.html", hub: "prime", plugged: PUP, ports: "ACEBDF", full: 5 },
  { page: "inventor-blocks.html", hub: "inventor", plugged: PUP, ports: "ACEBDF", full: 5 },
  { page: "technic-blocks.html", hub: "technic", plugged: { A: ["motor", 46], B: ["motor", 47] },
    ports: "DBCA", full: 2 },
  { page: "essential-blocks.html", hub: "essential",
    plugged: { A: ["motor", 65], B: ["color", 61] }, ports: "AB", full: 2 },
  { page: "city-blocks.html", hub: "city", plugged: { A: ["other", 2] }, ports: "AB", full: 1 },
  { page: "pybricks-blocks.html", hub: "ev3",
    plugged: { A: ["motor", 0], B: ["motor", 0], S1: ["touch", 0], S3: ["color", 0], S4: ["dist", 0] },
    ports: "ABCD1234", full: 5 },
];

(async () => {
  const browser = await chromium.launch();
  for (const c of CASES) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 800 },
                                         deviceScaleFactor: shots ? 2 : 1 });
    const errors = [];
    page.on("pageerror", e => errors.push(e.message));
    page.on("console", m => m.type() === "error" && errors.push(m.text()));
    await page.exposeFunction("runReader", (code, plugged) => execFileSync("python3",
      ["-B", path.join(__dirname, "watch_fake.py")],
      { input: JSON.stringify({ code, plugged }) }).toString().trim().split("\n"));
    await page.addInitScript(fakeHub, { plugged: c.plugged, cobs: COBS });
    await page.goto(page_(c.page));
    const state = () => page.textContent(".wstate");
    const live = () => page.waitForSelector(".wstate.live", { timeout: 10000 });
    const sim = () => page.evaluate(() => window.SIM);

    await page.click("#btnWatch");
    await live();
    const names = await page.$$eval(".wport", e => e.map(x => x.textContent).join(""));
    assert.strictEqual(names, c.ports, c.hub + " ports");
    await page.waitForTimeout(300);
    assert.strictEqual(await page.$$eval(".wcard:not(.empty)", e => e.length), c.full, c.hub + " devices");
    assert.strictEqual(await page.$$eval(".wbody > svg path", e => e.length), c.ports.length);
    assert.strictEqual(await page.textContent("#hubState"), "watching");
    assert.ok(!(await page.textContent("#hubOut")).includes("@W"), "readings leaked into the output");
    if (shots) await page.screenshot({ path: path.join(shots, "watch-" + c.hub + ".png") });

    // the colour mode: the reader starts again in reflection
    if (await page.$(".wmore select")) {
      await page.selectOption(".wmore select", "reflect");
      await page.waitForFunction(() => /48 %/.test(document.querySelector(".watch").textContent),
                                 null, { timeout: 10000 });
    }
    // Pause keeps the values on screen, Resume goes on
    await page.click(".wpause");
    assert.strictEqual(await state(), "paused");
    await page.click(".wpause");
    assert.strictEqual(await state(), "live");
    // Escape closes, and the button opens it again
    await page.keyboard.press("Escape");
    await page.waitForFunction(() => !window.SIM.running);
    await page.click("#btnWatch");
    await live();
    if (shots && (c.hub === "ev3" || c.hub === "prime")) {
      await page.setViewportSize({ width: 900, height: 560 });
      await page.evaluate(() => document.body.dataset.theme = "light");
      await page.waitForTimeout(300);
      await page.screenshot({ path: path.join(shots, "small-" + c.hub + ".png") });
      await page.setViewportSize({ width: 1280, height: 800 });
    }
    // the hub's button stops the reader
    await page.evaluate(() => window.SIM.stop());
    await page.waitForFunction(() => /not reading/.test(document.querySelector(".wstate").textContent));
    await page.click(".wmsg button");
    await live();
    // Close frees the hub and nothing was saved on it
    await page.click(".wclose");
    await page.waitForFunction(() => !window.SIM.running);
    await page.waitForTimeout(300);
    let s = await sim();
    assert.ok(s.sent.every(x => ["0", "6", "start 128"].includes(x)), c.hub + " sent " + s.sent);

    // a program that is running is not stopped just by opening and closing
    await page.evaluate(() => { window.SIM.sent.length = 0; window.SIM.start(); });
    await page.click("#btnWatch");
    assert.ok((await page.textContent(".wmsg")).includes("A program is running"));
    await page.click(".wclose");
    await page.waitForTimeout(300);
    s = await sim();
    assert.ok(s.running && !s.sent.length, c.hub + " touched a running program: " + s.sent);
    await page.evaluate(() => window.SIM.stop());

    // Run while watching: the reader is stopped, then the program is sent
    await page.click("#btnWatch");
    await live();
    await page.evaluate(() => { window.SIM.sent.length = 0; });
    await page.click("#btnRun");
    await page.waitForFunction(() => window.SIM.sent.some(x => x.startsWith("start ")), null,
                               { timeout: 10000 });
    s = await sim();
    assert.strictEqual(s.sent[0], "0", "stop the reader first");
    assert.strictEqual(s.sent[s.sent.length - 1], "start 0", "then run the program");
    assert.strictEqual(await page.isVisible(".watch"), false);

    // Run pressed while the reader is still starting
    for (const delay of [0, 30, 200]) {
      await page.evaluate(() => { window.SIM.stop(); window.SIM.sent.length = 0; });
      await page.click("#btnWatch");
      await page.waitForTimeout(delay);
      await page.click("#btnRun");
      await page.waitForFunction(() => window.SIM.sent.includes("start 0"), null, { timeout: 15000 });
      s = await sim();
      const before = s.sent.slice(0, s.sent.indexOf("start 0"));
      assert.ok(!before.includes("start 128") ||
                before.lastIndexOf("0") > before.lastIndexOf("start 128"),
                c.hub + " reader left running: " + s.sent);
      await page.waitForTimeout(300);
      assert.ok(!(await page.textContent("#hubOut")).includes("@W"));
    }

    // disconnecting closes the panel
    await page.evaluate(() => window.SIM.stop());
    await page.click("#btnWatch");
    await live();
    await page.click("#btnBle");
    await page.waitForSelector(".watch", { state: "hidden" });
    assert.deepStrictEqual(errors, [], c.hub + " page errors");
    console.log(c.hub + ": OK");
    await page.close();
  }
  // no Watch on the Move Hub
  const page = await browser.newPage();
  await page.goto(page_("boost-blocks.html"));
  assert.strictEqual(await page.isVisible("#btnWatch"), false);
  console.log("boost: no Watch button, OK");
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
