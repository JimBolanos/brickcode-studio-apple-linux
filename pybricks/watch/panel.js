/* Watch: the ports of the hub, live, while no program is running. It opens
   the hub's own Python prompt (nothing is saved on the hub), pastes a small
   reader (pup.py or ev3.py) and draws the "@W;" lines that reader prints.
   build.py puts WATCH = { reader, art } in front of this file. */
function makeWatch(env) {
  "use strict";
  var CMD_STOP = 0, CMD_START = 1, CMD_STDIN = 6, REPL = 0x80;

  /* Ports where they are on the brick: [name, x, y] on the drawing, 0 to 1. */
  var SIX = { left: [["A", .03, .31], ["C", .03, .49], ["E", .03, .67]],
              right: [["B", .97, .31], ["D", .97, .49], ["F", .97, .67]] };
  var LAYOUT = {
    ev3: { width: 170,
           top: [["A", .17, 0], ["B", .39, 0], ["C", .61, 0], ["D", .83, 0]],
           bottom: [["1", .17, 1], ["2", .39, 1], ["3", .61, 1], ["4", .83, 1]] },
    prime: { width: 200, cls: "PrimeHub", left: SIX.left, right: SIX.right },
    inventor: { width: 200, cls: "InventorHub", left: SIX.left, right: SIX.right },
    technic: { width: 200, cls: "TechnicHub",
               left: [["D", .12, .14], ["B", .12, .39]],
               right: [["C", .88, .14], ["A", .88, .39]] },
    essential: { width: 160, cls: "EssentialHub",
                 left: [["A", 0, .24], ["B", 0, .74]], right: [] },
    city: { width: 120, cls: "CityHub", left: [["A", 0, .5]], right: [["B", 1, .5]] }
  };
  var lay = LAYOUT[env.hubId];
  var COLORS = { RED: "#e0342f", ORANGE: "#ff8a1f", YELLOW: "#f6c700", GREEN: "#22a559",
                 CYAN: "#22c7d6", BLUE: "#1d6fe0", VIOLET: "#8a4fd0", MAGENTA: "#e24fa0",
                 WHITE: "#ffffff", GRAY: "#9a9a9a", BLACK: "#000000", BROWN: "#8a5a2b" };

  var root = null, cards = {}, modes = {};
  var state = "off", raw = "", line = "", gen = 0, queue = Promise.resolve();
  var mine = false;        /* what runs on the hub is our reader */

  function el(tag, cls, text, parent) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function button(parent, text, fn) {
    var b = el("button", "", text, parent);
    b.onclick = fn;
    return b;
  }

  function build() {
    root = el("div", "watch");
    var box = el("div", "wbox", "", root);
    var head = el("div", "whead", "", box);
    el("b", "", "Watch \u00b7 " + env.hubName, head);
    el("span", "wstate", "", head);
    button(head, "Pause", function () { set(state === "paused" ? "live" : "paused"); }).className = "wpause";
    button(head, "Close", close).className = "wclose";
    var msg = el("div", "wmsg", "", box);
    el("span", "", "", msg);
    button(msg, "", again);

    var body = el("div", "wbody " + (lay.top ? "wrows" : "wsides"), "", box);
    var lines = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    body.appendChild(lines);
    function column(list, cls) {
      var col = el("div", cls, "", body);
      list.forEach(function (p) { cards[p[0]] = card(p, col); });
    }
    function art() {
      var img = el("img", "wart", "", body);
      img.style.width = lay.width + "px";
      img.alt = env.hubName;
      img.onload = drawLines;
      img.src = WATCH.art;
    }
    if (lay.top) { column(lay.top, "wrow wtop"); art(); column(lay.bottom, "wrow wbottom"); }
    else { column(lay.left, "wcol wleft"); art(); column(lay.right, "wcol wright"); }
    el("div", "wfoot", "", box);
    document.body.appendChild(root);
  }
  function card(port, parent) {
    var box = el("div", "wcard empty", "", parent);
    el("b", "wport", port[0], box);
    var c = { box: box, port: port, icon: el("div", "wicon", "", box), key: "" };
    var text = el("div", "wtext", "", box);
    c.kind = el("small", "", "", text);
    c.value = el("strong", "", "empty", text);
    c.more = el("div", "wmore", "", text);
    return c;
  }

  /* dashed elbow lines from every card to its port on the drawing */
  function drawLines() {
    if (!root || root.hidden) return;
    /* everything below the header, however the editor under it is laid out */
    root.style.top = document.querySelector("header").getBoundingClientRect().bottom + "px";
    var body = root.querySelector(".wbody"), svg = body.querySelector("svg");
    var img = body.querySelector(".wart"), at = body.getBoundingClientRect();
    var art = img.getBoundingClientRect();
    svg.setAttribute("width", body.scrollWidth);
    svg.setAttribute("height", body.scrollHeight);
    svg.textContent = "";
    Object.keys(cards).forEach(function (n) {
      var c = cards[n], r = c.box.getBoundingClientRect();
      var px = art.left - at.left + c.port[1] * art.width;
      var py = art.top - at.top + c.port[2] * art.height, d;
      if (lay.top) {
        var x = r.left - at.left + r.width / 2;
        var y = (c.port[2] ? r.top : r.bottom) - at.top;
        /* the outer ports bend near the brick, so that no two lines cross */
        var bend = y + (py - y) * (c.port[1] < .25 || c.port[1] > .75 ? 2 : 1) / 3;
        d = "M" + x + " " + y + "V" + bend + "H" + px + "V" + py;
      } else {
        var right = c.port[1] > .5;
        var cx = (right ? r.left : r.right) - at.left;
        var cy = r.top - at.top + r.height / 2;
        d = "M" + cx + " " + cy + "H" + (cx + px) / 2 + "V" + py + "H" + px;
      }
      var path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", d);
      svg.appendChild(path);
    });
  }

  function set(next, text, retry) {
    state = next;
    if (!root) return;
    var s = root.querySelector(".wstate");
    s.textContent = { starting: "starting\u2026", live: "live", paused: "paused" }[next] || "not reading";
    s.className = "wstate " + next;
    var p = root.querySelector(".wpause");
    p.textContent = next === "paused" ? "Resume" : "Pause";
    p.disabled = next !== "live" && next !== "paused";
    var msg = root.querySelector(".wmsg");
    msg.hidden = !text;
    msg.firstChild.textContent = text || "";
    msg.lastChild.textContent = retry || "";
    msg.lastChild.hidden = !retry;
    drawLines();
  }

  /* ---- what the reader prints ---- */
  var DIAL = '<svg viewBox="-12 -12 24 24"><circle r="10"/><path d="M0 0V-8"/></svg>';
  var RING = '<svg viewBox="-12 -12 24 24"><circle r="9"/></svg>';
  function describe(kind, v) {
    var angle = { name: "Motor", icon: DIAL, turn: +v[0], value: v[0] + "\u00b0",
                  more: "angle \u00b7 " + v[1] + " \u00b0/s" };
    if (kind === "motor") return angle;
    if (kind === "gyro")
      return { name: "Gyro", icon: DIAL, turn: +v[0], value: v[0] + "\u00b0", more: "angle" };
    if (kind === "color")
      return { name: "Color", swatch: COLORS[v[0]] || "transparent",
               value: v[0].charAt(0) + v[0].slice(1).toLowerCase() };
    if (kind === "reflect") return { name: "Color", bar: v[0] / 100, value: v[0] + " %" };
    if (kind === "dist")
      return { name: "Ultrasonic", bar: v[0] / 2000, value: v[0] + " mm", more: "distance" };
    if (kind === "ir") return { name: "Infrared", bar: v[0] / 100, value: v[0] + " %", more: "distance" };
    if (kind === "force") return { name: "Force", bar: v[0] / 10, value: v[0] + " N", more: "force" };
    if (kind === "touch")
      return { name: "Touch", icon: RING, on: v[0] === "1",
               value: v[0] === "1" ? "Pressed" : "Released", more: "state" };
    var id = +v[0];
    return { name: id === 1 || id === 2 ? "Motor, no rotation" : id === 8 ? "Light" : "Device " + id,
             value: "\u2014", more: "no readings" };
  }
  function show(c, kind, values) {
    var key = kind ? kind + (kind === "other" ? values[0] : "") : "";
    var d = kind ? describe(kind, values) : null;
    if (key !== c.key) {                 /* another device: new icon and labels */
      c.key = key;
      c.box.className = "wcard" + (d ? "" : " empty");
      c.icon.innerHTML = !d ? "" : d.icon || (d.bar !== undefined ? '<span class="wbar"><i></i></span>'
                       : d.swatch ? '<span class="wswatch"></span>' : "");
      c.kind.textContent = d ? d.name : "";
      c.more.textContent = d && d.more || "";
      if (kind === "color" || kind === "reflect") colorMode(c, kind);
    }
    c.value.textContent = d ? d.value : "empty";
    if (!d) return;
    if (kind === "motor") c.more.textContent = d.more;
    var i = c.icon.firstChild;
    if (d.turn !== undefined) i.lastChild.setAttribute("transform", "rotate(" + d.turn % 360 + ")");
    if (d.on !== undefined) i.classList.toggle("on", d.on);
    if (d.bar !== undefined) i.firstChild.style.height = Math.max(0, Math.min(1, d.bar)) * 100 + "%";
    if (d.swatch) i.style.background = d.swatch;
  }
  function colorMode(c, kind) {
    var sel = el("select", "", "", c.more);
    [["color", "color"], ["reflect", "reflection"]].forEach(function (o) {
      el("option", "", o[1], sel).value = o[0];
    });
    sel.value = kind;
    sel.onchange = function () { modes[c.port[0]] = sel.value; again(); };
  }
  function frame(text) {
    var cells = text.split(";");
    cells.shift();
    cells.forEach(function (cell) {
      var p = cell.split(",");
      if (p[0] === "hub") {
        var foot = "Battery " + (p[1] / 1000).toFixed(1) + " V";
        if (p.length > 4) foot = "Tilt " + p[2] + "\u00b0, " + p[3] + "\u00b0 \u00b7 Yaw " + p[4] +
                                 "\u00b0 \u00b7 " + foot;
        root.querySelector(".wfoot").textContent = foot;
      } else if (cards[p[0]]) show(cards[p[0]], p[1], p.slice(2));
    });
  }
  /* program output while watching; true means it was for us */
  function feed(text) {
    if (state === "off") return false;
    raw = (raw + text).slice(-600);
    line += text;
    var parts = line.split("\n");
    line = parts.pop();
    parts.forEach(function (t) {
      t = t.trim();
      if (t.indexOf("@W;") === 0) {
        if (state === "starting") set("live");
        if (state === "live") frame(t);
      } else if (state === "live" && /Error|Traceback/.test(t)) {
        set("stopped", "The reader stopped: " + raw.slice(-200).trim(), "Try again");
      }
    });
    return true;
  }

  /* ---- the reader on the hub ---- */
  function wait(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  async function until(ready, ms, my) {
    for (var t = 0; t < ms; t += 20) {
      if (my !== gen) return false;
      if (ready()) return true;
      await wait(20);
    }
    return false;
  }
  async function type(text) {
    var bytes = new TextEncoder().encode(text);
    var size = Math.max(1, Math.min(env.hub.maxWrite - 1, 100));
    for (var off = 0; off < bytes.length; off += size) {
      var msg = new Uint8Array([CMD_STDIN].concat(Array.from(bytes.subarray(off, off + size))));
      for (var t = 0; ; t++) {                  /* the hub refuses while it is busy */
        try { await env.send(msg); break; }
        catch (e) { if (t > 40) throw e; await wait(25); }
      }
    }
  }
  async function stopHubProgram() {
    /* our reader is stopped even if the hub has not yet said it is running */
    var running = env.hub.running || mine;
    mine = false;
    if (!env.hub.link || !running) return;
    await env.send(new Uint8Array([CMD_STOP]));
    for (var t = 0; t < 100 && env.hub.running; t++) await wait(20);
  }
  function source() {
    var head = "MODES = " + JSON.stringify(modes) + "\n";
    if (lay.cls)
      head = "from pybricks.hubs import " + lay.cls + " as Hub\nPORTS = \"" +
             lay.left.concat(lay.right).map(function (p) { return p[0]; }).sort().join("") +
             "\"\n" + head;
    return head + WATCH.reader;
  }
  async function startReader(my) {
    set("starting");
    await stopHubProgram();
    if (my !== gen) return;
    raw = ""; line = "";
    await env.send(new Uint8Array([CMD_START, REPL]));
    mine = true;
    if (!(await until(function () { return raw.indexOf(">>> ") >= 0; }, 5000, my))) {
      if (my === gen) set("stopped", "The hub did not open its Python prompt.", "Try again");
      return;
    }
    await type("\x05");                                  /* paste mode */
    if (!(await until(function () { return raw.indexOf("=== ") >= 0; }, 3000, my))) {
      if (my === gen) set("stopped", "The hub did not take the reader.", "Try again");
      return;
    }
    await type(source().replace(/\n/g, "\r"));
    await type("\x04");
    if (!(await until(function () { return state !== "starting"; }, 8000, my)) && my === gen)
      set("stopped", "No readings came back. " + raw.slice(-200).trim(), "Try again");
  }
  /* one start or stop at a time; a newer one cancels the one in progress */
  function then_(job) {
    queue = queue.then(job).catch(function (e) {
      if (root && !root.hidden) set("stopped", "Watch failed: " + (e && e.message || e), "Try again");
    });
    return queue;
  }
  function again() {
    var my = ++gen;
    return then_(function () { return my === gen && env.hub.link ? startReader(my) : null; });
  }

  var opening = false;
  async function open() {
    if (root && !root.hidden) return close();
    if (env.hub.busy || opening) return;
    opening = true;                       /* one device chooser at a time */
    try {
      await queue;                        /* a Close still on its way */
      if (!env.hub.link) {
        if (!(await env.connect())) return;
        await wait(400);                  /* for the first status report */
      }
    } finally { opening = false; }
    if (!env.profileAtLeast(1, 4)) {
      env.log("Watch needs a newer Pybricks. Install the current firmware from code.pybricks.com.", "bad");
      return;
    }
    if (!root) build();
    root.hidden = false;
    state = "off";
    if (env.hub.running)
      set("stopped", "A program is running on the hub. Watch reads the ports when it is stopped.",
          "Stop it and watch");
    else again();
    drawLines();
  }
  function close() {
    if (!root || root.hidden) return queue;
    gen++;
    if (state !== "off") state = "closing";        /* still swallow the output */
    root.hidden = true;
    return then_(async function () {
      /* a program that was running before Watch read anything is left alone */
      if (mine) { await stopHubProgram(); await wait(100); }
      state = "off";
    });
  }

  window.addEventListener("resize", drawLines);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });

  return {
    open: open,
    close: close,
    feed: feed,
    active: function () { return state !== "off"; },
    status: function (running) {
      if (running || (state !== "live" && state !== "paused")) return;
      mine = false;
      set("stopped", "Stopped on the hub.", "Watch again");
    },
    gone: function () {
      gen++;
      state = "off";
      mine = false;
      if (root) root.hidden = true;
    }
  };
}
