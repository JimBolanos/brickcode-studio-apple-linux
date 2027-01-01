/* mindsensors blocks for the NXT editor (NXC, LEGO firmware).
 *
 * Addresses and registers come from mindsensors' user guides and libraries
 * (EVShield, mindsensorsPYB) and from the ROBOTC driver suite. Addresses are
 * the 8-bit ones NXC uses. Tests: test/nxt_mindsensors.py
 */
function mindsensorsNXT(Blockly, nxc, ATOMIC, NONE, PORTS) {
  "use strict";

  var COLOUR = "#7048E8";
  var NOTE = "mindsensors device. Not yet tried with the real one.";

  // ---- NXC helpers, written only when a block needs them --------------------
  // Listed in dependency order: NXC wants a function defined before it is used.
  var HELPERS = [
    ["bus", [], `bool __msUp[4];
safecall bool __msBus(byte port, byte cmd[], byte count, byte &reply[])
{
    byte got = count;
    if (!__msUp[port]) { SetSensorLowspeed(port); __msUp[port] = true; }
    return I2CBytes(port, cmd, got, reply) && got == count;
}`],
    ["num", ["bus"], `// a number kept in 1, 2 or 4 registers, low byte first; 0 when nobody answers
safecall long __msNumber(byte port, byte addr, byte first, byte size, bool isSigned)
{
    byte cmd[] = {0, 0};
    byte r[];
    long v = 0;
    int i;
    cmd[0] = addr;
    cmd[1] = first;
    if (__msBus(port, cmd, size, r)) {
        for (i = size - 1; i >= 0; i--) v = v * 256 + r[i];
        if (isSigned) {
            if (size == 1 && v > 127) v -= 256;
            if (size == 2 && v > 32767) v -= 65536;
        }
    }
    return v;
}`],
    ["set", ["bus"], `safecall void __msSet(byte port, byte addr, byte first, byte value)
{
    byte cmd[] = {0, 0, 0};
    byte r[];
    cmd[0] = addr;
    cmd[1] = first;
    cmd[2] = value;
    __msBus(port, cmd, 0, r);
}`],
    ["tilt", ["num"], `// the tilt registers hold 128 * sin(angle)
safecall int __msTilt(byte port, byte first)
{
    int v = __msNumber(port, 0x22, first, 1, true);
    int size = v < 0 ? -v : v;
    int a = 0;
    while (a < 90 && Sin(a) * 128 < size * 100) a++;
    if (size >= 127) a = 90;
    return v < 0 ? -a : a;
}`],
    ["press", ["num", "set"], `bool __msPressUp[4];
safecall int __msPress(byte port, byte first)
{
    byte zero[] = {0x18, 0x47, 101, 0};   // reference: one atmosphere
    byte r[];
    if (!__msPressUp[port]) {
        __msSet(port, 0x18, 0x41, 'k');
        Wait(100);
        __msBus(port, zero, 0, r);
        __msPressUp[port] = true;
    }
    return __msNumber(port, 0x18, first, 2, true);
}`],
    ["sumo", [], `int __msSumoSet[4];
safecall bool __msSumo(byte port, byte range, byte zone)
{
    if (__msSumoSet[port] != range + 1) {
        SetSensorNXTSumoEyes(port, range == 1);
        __msSumoSet[port] = range + 1;
        Wait(50);
    }
    return SensorNXTSumoEyes(port) == zone;
}`],
    ["touchmux", [], `// TouchMux: the reading says which of its 3 touch sensors are pressed
bool __msTouchUp[4];
safecall bool __msTouch(byte port, byte n)
{
    int v;
    int pressed = 0;                     // bit 0 = touch 1, bit 2 = touch 3
    if (!__msTouchUp[port]) {
        SetSensorType(port, SENSOR_TYPE_LIGHT_INACTIVE);
        SetSensorMode(port, SENSOR_MODE_RAW);
        __msTouchUp[port] = true;
        Wait(50);
    }
    v = SensorRaw(port);
    if (v > 60 && v < 160) pressed = 1;
    else if (v >= 210 && v <= 290) pressed = 2;
    else if (v >= 370 && v <= 460) pressed = 3;
    else if (v >= 500 && v <= 599) pressed = 4;
    else if (v >= 600 && v <= 658) pressed = 5;
    else if (v >= 659 && v <= 723) pressed = 6;
    else if (v >= 724 && v <= 800) pressed = 7;
    if (n == 2) pressed /= 2;
    if (n == 3) pressed /= 4;
    return pressed % 2 == 1;
}`],
    ["cam", ["num", "set"], `// NXTCam: tracking starts by itself the first time it is asked something
int __msCamOn[4];
safecall void __msCamStart(byte port, bool lines)
{
    __msSet(port, 0x02, 0x41, 'D');      // stop
    Wait(500);
    __msSet(port, 0x02, 0x41, lines ? 'X' : 'A');
    Wait(500);
    __msSet(port, 0x02, 0x41, lines ? 'L' : 'B');
    Wait(500);
    __msSet(port, 0x02, 0x41, 'E');      // start
    Wait(500);
    __msCamOn[port] = 1;
}
safecall void __msCam5(byte port, byte order)
{
    __msSet(port, 0x02, 0x41, order);    // NXTCam5: one order per mode
    Wait(100);
    __msCamOn[port] = 1;
}
// what: 0 = how many, 1 = colour, 2 = x, 3 = y, 4 = width, 5 = height
safecall int __msCam(byte port, byte n, byte what)
{
    byte cmd[] = {0x02, 0};
    byte r[];
    int v = 0;
    int count;
    if (!__msCamOn[port]) __msCamStart(port, false);
    __msSet(port, 0x02, 0x41, 'J');      // hold the picture while reading
    Wait(25);
    count = __msNumber(port, 0x02, 0x42, 1, false);
    if (what == 0) v = count;
    else if (n <= count) {
        cmd[1] = 0x43 + 5 * (n - 1);
        if (__msBus(port, cmd, 5, r)) {  // colour, left, top, right, bottom
            if (what == 1) v = r[0];
            if (what == 2) v = (r[1] + r[3]) / 2;
            if (what == 3) v = (r[2] + r[4]) / 2;
            if (what == 4) v = r[3] - r[1];
            if (what == 5) v = r[4] - r[2];
        }
    }
    __msSet(port, 0x02, 0x41, 'K');
    return v;
}`],
    ["finger", ["set"], `// fingerprint reader: choose the finger number, then give the order
safecall void __msFinger(byte port, byte number, byte order)
{
    __msSet(port, 0x62, 0x44, number);
    Wait(100);
    __msSet(port, 0x62, 0x41, order);
    Wait(100);
}`],
    ["learn", ["finger", "num"], `// waits while the reader asks for the finger
safecall void __msLearn(byte port, byte number)
{
    __msFinger(port, number, 'E');
    while (__msNumber(port, 0x62, 0x43, 1, false) > 0) Wait(500);
}`],
    ["pad", ["num"], `bool __msPadUp[4];
safecall void __msPadSetup(byte port)
{
    byte a[] = {0xB4, 0x41, 15, 10, 15, 10, 15, 10, 15, 10, 15};
    byte b[] = {0xB4, 0x4A, 10, 15, 10, 15, 10, 15, 10, 15};
    byte c[] = {0xB4, 0x52, 10, 15, 10, 15, 10, 15, 10, 15};
    byte d[] = {0xB4, 0x5C, 0x0B, 0x20, 0x0C};
    byte e[] = {0xB4, 0x2B, 1, 1, 0, 0, 1, 1, 255, 2};
    byte f[] = {0xB4, 0x7B, 0x0B};
    byte g[] = {0xB4, 0x7D, 0x9C, 0x65, 0x8C};
    byte r[];
    __msBus(port, a, 0, r);
    __msBus(port, b, 0, r);
    __msBus(port, c, 0, r);
    __msBus(port, d, 0, r);
    __msBus(port, e, 0, r);
    __msBus(port, f, 0, r);
    __msBus(port, g, 0, r);
    __msPadUp[port] = true;
}
// key is the bit of that key in "#9630825*714"
safecall bool __msKey(byte port, byte key)
{
    long keys;
    int i;
    if (!__msPadUp[port]) __msPadSetup(port);
    keys = __msNumber(port, 0xB4, 0x00, 2, false);
    for (i = 0; i < key; i++) keys /= 2;
    return keys % 2 == 1;
}`],
    ["number", ["pad"], `safecall int __msDigit(byte port)
{
    byte bits[] = {4, 10, 6, 3, 11, 7, 2, 9, 5, 1};   // keys 0 to 9
    int i;
    for (i = 0; i < 10; i++)
        if (__msKey(port, bits[i])) return i;
    return -1;
}`],
    ["psp", ["bus", "set"], `// PSP-Nx: what = 0..15 a button, 16..19 a stick (LX LY RX RY)
bool __msPspUp[4];
safecall int __msPsp(byte port, byte what)
{
    byte cmd[] = {0x02, 0x42};
    byte r[];
    int v;
    int i;
    if (!__msPspUp[port]) {
        __msSet(port, 0x02, 0x41, 'I');
        Wait(100);
        __msPspUp[port] = true;
    }
    if (!__msBus(port, cmd, 6, r)) return 0;
    if (what >= 16) {
        v = r[what - 14];
        return (v - 128) * 100 / 128;
    }
    v = r[what / 8];                     // a pressed button reads 0
    for (i = 0; i < what % 8; i++) v /= 2;
    return v % 2 == 0;
}`],
    ["psppress", ["psp", "num"], `safecall int __msPspPress(byte port, byte what)
{
    if (!__msPspUp[port]) __msPsp(port, 0);      // starts the receiver
    return __msNumber(port, 0x02, 0x46 + what, 1, false) * 100 / 255;
}`],
    ["ev3", ["num", "set"], `// EV3 sensors through the multiplexer or the adapter
int __msEv3Mode[20];                     // mode set in each place, plus 1
safecall long __msEv3(byte port, byte addr, byte place, byte mode, byte size, bool isSigned)
{
    if (__msEv3Mode[place] != mode + 1) {
        __msSet(port, addr, 0x52, mode);
        __msEv3Mode[place] = mode + 1;
        Wait(300);
    }
    return __msNumber(port, addr, 0x54, size, isSigned);
}`],
    ["grove", ["num", "set"], `// Grove adapter modes: 1 analog, 2 output off, 3 output on, 4 I2C
int __msGroveMode[4];
safecall void __msGroveSet(byte port, byte mode)
{
    if (__msGroveMode[port] != mode) {
        __msSet(port, 0x42, 0x42, mode);
        __msGroveMode[port] = mode;
        Wait(100);
    }
}
safecall long __msGroveValue(byte port)
{
    __msGroveSet(port, 1);
    return __msNumber(port, 0x42, 0x44, 2, false);
}`],
    ["groveread", ["grove"], `safecall int __msGroveRead(byte port, byte device, byte first)
{
    byte ask[] = {0x42, 0x47, 0, 1, 0};
    byte r[];
    ask[2] = device;
    ask[4] = first;
    __msSet(port, 0x42, 0x41, 'P');
    __msGroveSet(port, 4);
    __msBus(port, ask, 0, r);
    __msSet(port, 0x42, 0x41, 'R');
    Wait(100);
    return __msNumber(port, 0x42, 0x4A, 1, false);
}`],
    ["grovewrite", ["grove"], `safecall void __msGroveWrite(byte port, byte device, byte first, byte value)
{
    byte tell[] = {0x42, 0x6A, 0, 1, 0};
    byte r[];
    tell[2] = device;
    tell[4] = first;
    __msSet(port, 0x42, 0x41, 'T');
    __msGroveSet(port, 4);
    __msBus(port, tell, 0, r);
    __msSet(port, 0x42, 0x6D, value);
    Wait(100);
}`],
    ["grovetemp", ["grove"], `// Grove temperature sensor: degrees from a table of tenths (thermistor B 4275)
safecall int __msGroveTemp(byte port)
{
    int tenths[] = {-223, -106, -26, 38, 95, 148, 199, 250, 304, 361, 424, 498, 591, 720, 949};
    long v = __msGroveValue(port);       // a table entry every 64, from 64 to 960
    long low;
    long t;
    int i;
    if (v < 64 || v > 960) return 0;
    i = v / 64 - 1;
    if (i > 13) i = 13;
    low = tenths[i];
    t = low + (tenths[i + 1] - low) * (v - 64 * (i + 1)) / 64;
    return (t < 0 ? t - 5 : t + 5) / 10;
}`],
    ["grovejoy", ["grove"], `// Grove thumb joystick, x axis: about 206 to 798; pressing it reads 1023
safecall int __msGroveJoy(byte port)
{
    long v = __msGroveValue(port);
    long x;
    if (v >= 1000) return 0;
    x = (v - 502) * 100 / 296;
    if (x > 100) x = 100;
    if (x < -100) x = -100;
    return x;
}`],
    ["grovelux", ["bus", "set", "num", "grovewrite"], `// Grove digital light sensor (TSL2561): 0x4A is all light, 0x4C infrared
bool __msLuxUp[4];
safecall long __msGroveLight(byte port, byte first)
{
    byte ask[] = {0x42, 0x47, 0x52, 4, 0x8C};
    byte r[];
    if (!__msLuxUp[port]) {
        __msGroveWrite(port, 0x52, 0x80, 3);          // power on
        __msSet(port, 0x42, 0x41, 'P');
        __msSet(port, 0x42, 0x43, 50);                // read it every 50 ms
        __msBus(port, ask, 0, r);
        __msSet(port, 0x42, 0x41, 'R');
        Wait(500);
        __msLuxUp[port] = true;
    }
    return __msNumber(port, 0x42, first, 2, false);
}`],
    ["servo", ["bus"], `safecall void __msServoPos(byte port, byte servo, int us)
{
    byte cmd[] = {0xB0, 0, 0, 0};
    byte r[];
    if (us > 0 && us < 500) us = 500;
    if (us > 2500) us = 2500;
    if (us < 0) us = 0;                  // 0 releases the servo
    cmd[1] = 0x40 + 2 * servo;
    cmd[2] = us % 256;
    cmd[3] = us / 256;
    __msBus(port, cmd, 0, r);
}`],
    ["servobatt", ["num"], `// battery in mV; older firmware keeps it in 0x41
safecall long __msServoBatt(byte port)
{
    long v = __msNumber(port, 0xB0, 0x62, 1, false);
    if (v == 0) v = __msNumber(port, 0xB0, 0x41, 1, false);
    return v * 37;
}`],
    ["servorun", ["servo"], `safecall void __msServoRun(byte port, byte servo, int percent)
{
    if (percent > 100) percent = 100;
    if (percent < -100) percent = -100;
    __msServoPos(port, servo, 1500 + 5 * percent);
}`],
    ["servospeed", ["set"], `safecall void __msServoSpeed(byte port, byte servo, int speed)
{
    if (speed > 255) speed = 255;
    if (speed < 0) speed = 0;
    __msSet(port, 0xB0, 0x51 + servo, speed);
}`],
    ["pf", ["bus", "set"], `// PFMate: operation 0 float, 1 forward, 2 reverse, 3 brake; speed 0 to 7
safecall void __msPF(byte port, byte channel, byte motors, byte op, byte speed)
{
    byte cmd[] = {0x48, 0x42, 0, 0, 0, 0, 0, 0};
    byte r[];
    cmd[2] = channel;
    cmd[3] = motors;                     // 0 both, 1 A, 2 B
    cmd[4] = motors == 2 ? 0x0F : op;    // 0x0F leaves a motor as it is
    cmd[5] = motors == 2 ? 0 : speed;
    cmd[6] = motors == 1 ? 0x0F : op;
    cmd[7] = motors == 1 ? 0 : speed;
    __msBus(port, cmd, 0, r);
    Wait(100);
    __msSet(port, 0x48, 0x41, 'G');
    Wait(100);
}`],
    ["pfrun", ["pf"], `safecall void __msPFRun(byte port, byte channel, byte motors, int speed)
{
    byte op = speed > 0 ? 1 : (speed < 0 ? 2 : 0);
    int size = speed < 0 ? -speed : speed;
    if (size > 7) size = 7;
    __msPF(port, channel, motors, op, size);
}`],
    ["mmx", ["bus", "num"], `// NXTMMX: target, speed, time, command B, command A
safecall void __msMMX(byte port, byte first, long target, int speed, byte command)
{
    byte cmd[] = {0x06, 0, 0, 0, 0, 0, 0, 0, 0, 0};
    byte r[];
    unsigned long t = target;
    int i;
    cmd[1] = first;
    for (i = 2; i < 6; i++) { cmd[i] = t % 256; t /= 256; }
    cmd[6] = speed;
    cmd[9] = command;
    __msBus(port, cmd, 0, r);
}`],
    ["mmxrun", ["mmx"], `safecall void __msMMXRun(byte port, byte first, int speed)
{
    if (speed > 100) speed = 100;
    if (speed < -100) speed = -100;
    __msMMX(port, first, 0, speed, 0x81);
}`],
    ["mmxturn", ["mmx"], `// turns some degrees, brakes, and waits until the motor gets there
safecall void __msMMXTurn(byte port, byte first, byte status, long degrees, int speed)
{
    if (speed > 100) speed = 100;
    if (speed < -100) speed = -100;
    if (degrees == 0 || speed == 0) return;
    if (speed < 0) { speed = -speed; degrees = -degrees; }
    __msMMX(port, first, degrees, degrees < 0 ? -speed : speed, 0x9D);
    Wait(50);
    while ((__msNumber(port, 0x06, status, 1, false) & 0x08) != 0) Wait(20);
}`],
    ["matrix", ["bus", "set"], `// EV3Matrix LED matrix
safecall void __msMatrixChar(byte port, byte character)
{
    byte cmd[] = {0x22, 0x42, 2, 0, 0};  // brightness 2, normal font
    byte r[];
    cmd[4] = character;
    __msBus(port, cmd, 0, r);
    __msSet(port, 0x22, 0x41, 'F');
}`],
    ["dot", ["bus", "set"], `safecall void __msMatrixDot(byte port, byte row, byte column, byte lit)
{
    byte cmd[] = {0x22, 0x45, 0, 0, 0};
    byte r[];
    cmd[2] = row;
    cmd[3] = column;
    cmd[4] = lit;
    __msBus(port, cmd, 0, r);
    __msSet(port, 0x22, 0x41, 'P');
}`],
    ["matrixline", ["bus", "set"], `// a whole row (what = 'R') or column ('C'): each bit of pattern is one light
safecall void __msMatrixLine(byte port, byte row, byte column, byte pattern, byte what)
{
    byte cmd[] = {0x22, 0x45, 0, 0, 0};
    byte r[];
    cmd[2] = row;
    cmd[3] = column;
    cmd[4] = pattern;
    __msBus(port, cmd, 0, r);
    __msSet(port, 0x22, 0x41, what);
}`],
    ["matrixpicture", ["matrixline"], `// eight rows, top one first
safecall void __msMatrixPicture(byte port, byte a, byte b, byte c, byte d, byte e, byte f, byte g, byte h)
{
    __msMatrixLine(port, 0, 0, a, 'R');
    __msMatrixLine(port, 1, 0, b, 'R');
    __msMatrixLine(port, 2, 0, c, 'R');
    __msMatrixLine(port, 3, 0, d, 'R');
    __msMatrixLine(port, 4, 0, e, 'R');
    __msMatrixLine(port, 5, 0, f, 'R');
    __msMatrixLine(port, 6, 0, g, 'R');
    __msMatrixLine(port, 7, 0, h, 'R');
}`],
    ["matrixtext", ["matrix"], `// one letter or digit at a time
safecall void __msMatrixText(byte port, string text)
{
    int i;
    for (i = 0; i < StrLen(text); i++) {
        __msMatrixChar(port, StrIndex(text, i));
        Wait(500);
    }
}`],
    ["led", ["bus"], `// EV3Lights V2: LEDs 0 to 59; they change when update is 1.
// Each write starts with 'S' (WS2812 mode) on register 0x41, as in the guide
safecall void __msLed(byte port, byte led, int red, int green, int blue, byte update)
{
    byte cmd[] = {0x2C, 0x41, 'S', 0, 0, 0, 0, 0};
    byte r[];
    cmd[3] = red > 255 ? 255 : (red < 0 ? 0 : red);
    cmd[4] = green > 255 ? 255 : (green < 0 ? 0 : green);
    cmd[5] = blue > 255 ? 255 : (blue < 0 ? 0 : blue);
    cmd[6] = led;
    cmd[7] = update;
    __msBus(port, cmd, 0, r);
}`],
    ["rgb", ["led"], `safecall void __msRGB(byte port, int led, int red, int green, int blue)
{
    if (led >= 1 && led <= 60) __msLed(port, led - 1, red, green, blue, 1);
}`],
    ["rgboff", ["led"], `safecall void __msRGBOff(byte port)
{
    int i;
    for (i = 0; i < 60; i++) __msLed(port, i, 0, 0, 0, i == 59);
}`]
  ];
  /* pictures for the 8 by 8 LED matrix: a byte for each row, top first, bit 7 on the left */
  var SYMBOLS = [];
  var PICTURES = {};
  [["heart", "HEART", "00 66 FF FF FF 7E 3C 18"], ["smile", "SMILE", "3C 42 A5 81 A5 99 42 3C"],
   ["sad face", "SAD", "3C 42 A5 81 99 A5 42 3C"], ["serious face", "SERIOUS", "3C 42 A5 81 BD 81 42 3C"],
   ["arrow up", "UP", "18 3C 7E DB 18 18 18 18"], ["arrow down", "DOWN", "18 18 18 18 DB 7E 3C 18"],
   ["arrow left", "LEFT", "10 30 60 FF FF 60 30 10"], ["arrow right", "RIGHT", "08 0C 06 FF FF 06 0C 08"],
   ["check mark", "CHECK", "00 01 03 06 8C D8 70 20"], ["cross", "CROSS", "81 42 24 18 18 24 42 81"],
   ["square", "SQUARE", "FF 81 81 81 81 81 81 FF"], ["diamond", "DIAMOND", "18 24 42 81 81 42 24 18"],
   ["triangle", "TRIANGLE", "00 18 18 24 24 42 42 FF"], ["star", "STAR", "18 18 FF 7E 3C 7E 66 42"],
   ["music note", "NOTE", "0C 0E 0B 08 08 78 F8 70"]].forEach(function (s) {
    SYMBOLS.push([s[0], s[1]]);
    PICTURES[s[1]] = s[2].split(" ").map(function (h) { return "0x" + h; }).join(", ");
  });

  var NEEDS = {};
  HELPERS.forEach(function (h) { NEEDS[h[0]] = h[1]; });
  var used = {};
  function use(name) {
    used[name] = true;
    NEEDS[name].forEach(use);
  }

  // ---- blocks ---------------------------------------------------------------
  var toolbox = [];
  function label(text) { toolbox.push({ kind: "label", text: text }); }
  function drop(name, options) { return { type: "field_dropdown", name: name, options: options }; }
  function input(name) { return { type: "input_value", name: name }; }
  function numbers(from, to) {
    var out = [];
    for (var i = from; i <= to; i++) out.push([String(i), String(i)]);
    return out;
  }
  function F(b, name) { return b.getFieldValue(name); }
  function port(b) { return "IN_" + F(b, "S"); }
  function val(g, b, name) { return g.valueToCode(b, name, NONE) || "0"; }

  /* name, message ("%1" is always the port), other fields, what it gives
     (null: it does something), code, starting numbers of the inputs */
  function block(name, message, args, output, code, shadows) {
    var type = "nxt_ms_" + name;
    var def = { type: type, message0: message, args0: [drop("S", PORTS)].concat(args),
                inputsInline: true, colour: COLOUR, tooltip: NOTE };
    if (output) def.output = output;
    else { def.previousStatement = null; def.nextStatement = null; }
    Blockly.defineBlocksWithJsonArray([def]);
    nxc.forBlock[type] = function (b, g) {
      var text = code(b, g);
      return output ? [text, ATOMIC] : text;
    };
    var entry = { kind: "block", type: type };
    if (shadows) {
      entry.inputs = {};
      Object.keys(shadows).forEach(function (k) {
        entry.inputs[k] = { shadow: { type: "math_number", fields: { NUM: shadows[k] } } };
      });
    }
    toolbox.push(entry);
  }
  /* read registers straight away */
  function number(b, address, register, size, signed) {
    use("num");
    return "__msNumber(" + port(b) + ", " + address + ", " + register + ", " + size + ", " + signed + ")";
  }
  function command(b, address, what) {
    use("set");
    return "__msSet(" + port(b) + ", " + address + ", 0x41, '" + what + "');\n";
  }
  function plus(base, field, step) {
    var n = parseInt(base, 16) + Number(field) * (step || 1);
    return "0x" + (n < 16 ? "0" : "") + n.toString(16).toUpperCase();
  }

  var XYZ = [["x", "0"], ["y", "1"], ["z", "2"]];
  var EYES = drop("N", numbers(1, 8));

  label("sensors");
  block("imu", "IMU port %1 %2 %3 axis",
    [drop("WHAT", [["tilt \u00B0", "TILT"], ["acceleration mg", "ACCEL"],
                   ["turning \u00B0/s", "GYRO"], ["magnetic field", "MAG"]]), drop("AXIS", XYZ)], "Number",
    function (b) {
      var what = F(b, "WHAT"), axis = F(b, "AXIS");
      if (what === "TILT") { use("tilt"); return "__msTilt(" + port(b) + ", " + plus("42", axis) + ")"; }
      if (what === "ACCEL") return number(b, "0x22", plus("45", axis, 2), 2, true);
      if (what === "MAG") return number(b, "0x22", plus("4D", axis, 2), 2, true);
      return "(" + number(b, "0x22", plus("53", axis, 2), 2, true) + " * 875 / 100000)";
    });
  block("compass", "IMU port %1 compass heading \u00B0", [], "Number",
    function (b) { return number(b, "0x22", "0x4B", 2, false); });
  block("compass_cal", "IMU port %1 %2 compass calibration",
    [drop("WHAT", [["begin", "BEGIN"], ["end", "END"]])], null,
    function (b) { return command(b, "0x22", F(b, "WHAT") === "BEGIN" ? "C" : "c"); });
  block("angle", "angle sensor port %1 %2",
    [drop("WHAT", [["angle \u00B0", "ANGLE"], ["speed rpm", "SPEED"]])], "Number",
    function (b) {
      return F(b, "WHAT") === "ANGLE" ? number(b, "0x30", "0x42", 4, true) : number(b, "0x30", "0x4A", 2, true);
    });
  block("angle_reset", "angle sensor port %1 reset", [], null,
    function (b) { return command(b, "0x30", "r"); });
  block("irtemp", "IR thermometer port %1 %2 \u00B0C",
    [drop("WHAT", [["object", "TARGET"], ["room", "AMBIENT"]])], "Number",
    function (b) { return "(" + number(b, "0x2A", F(b, "WHAT") === "TARGET" ? "0x44" : "0x42", 2, true) + " / 100)"; });
  block("line", "line leader port %1 steering", [], "Number",
    function (b) { return number(b, "0x02", "0x42", 1, true); });
  block("line_eye", "line leader port %1 sensor %2 light", [EYES], "Number",
    function (b) { return number(b, "0x02", plus("48", F(b, "N")), 1, false); });
  block("array_eye", "light sensor array port %1 sensor %2 light", [EYES], "Number",
    function (b) { return number(b, "0x14", plus("41", F(b, "N")), 1, false); });
  block("line_info", "line leader port %1 line %2",
    [drop("WHAT", [["position (0 to 80)", "POS"], ["eyes that see it (bits)", "BITS"]])], "Number",
    function (b) { return number(b, "0x02", F(b, "WHAT") === "POS" ? "0x43" : "0x44", 1, false); });
  block("line_do", "line leader port %1 %2",
    [drop("WHAT", [["take a snapshot of the line", "SNAP"], ["follow a white line", "WHITE"],
                   ["follow a black line", "BLACK"], ["wake up", "WAKE"], ["sleep", "SLEEP"]])], null,
    function (b) {
      return command(b, "0x02", { SNAP: "S", WHITE: "I", BLACK: "R", WAKE: "P", SLEEP: "D" }[F(b, "WHAT")]);
    });
  block("cal", "port %1 calibrate %2 %3",
    [drop("DEV", [["line leader", "0x02"], ["light sensor array", "0x14"]]),
     drop("WHAT", [["white", "W"], ["black", "B"]])], null,
    function (b) { return command(b, F(b, "DEV"), F(b, "WHAT")); });
  block("dist", "laser distance port %1 mm", [], "Number",
    function (b) { return number(b, "0x02", "0x42", 2, false); });
  block("press", "pressure sensor port %1 %2 kPa",
    [drop("WHAT", [["absolute", "ABS"], ["above the air", "REL"]])], "Number",
    function (b) {
      use("press");
      return "__msPress(" + port(b) + ", " + (F(b, "WHAT") === "ABS" ? "0x43" : "0x45") + ")";
    });
  block("volt", "voltmeter port %1 mV", [], "Number",
    function (b) { return number(b, "0x26", "0x43", 2, true); });
  block("amp", "current meter port %1 mA", [], "Number",
    function (b) { return number(b, "0x28", "0x43", 2, true); });
  block("sumo", "SumoEyes port %1 sees %2 range %3",
    [drop("ZONE", [["in front", "FRONT"], ["on the left", "LEFT"], ["on the right", "RIGHT"], ["nothing", "NONE"]]),
     drop("RANGE", [["long", "true"], ["short", "false"]])], "Boolean",
    function (b) {
      use("sumo");
      return "__msSumo(" + port(b) + ", " + (F(b, "RANGE") === "true" ? 1 : 0) +
             ", NXTSE_ZONE_" + F(b, "ZONE") + ")";
    });
  block("touchmux", "TouchMux port %1 touch sensor in input %2 pressed?", [drop("N", numbers(1, 3))], "Boolean",
    function (b) { use("touchmux"); return "__msTouch(" + port(b) + ", " + F(b, "N") + ")"; });

  label("camera");
  block("cam_mode", "camera port %1 track %2",
    [drop("WHAT", [["objects", "OBJECTS"], ["lines", "LINES"]])], null,
    function (b) {
      use("cam");
      return "__msCamStart(" + port(b) + ", " + (F(b, "WHAT") === "LINES") + ");\n";
    });
  block("cam_count", "camera port %1 objects seen", [], "Number",
    function (b) { use("cam"); return "__msCam(" + port(b) + ", 0, 0)"; });
  block("cam_object", "camera port %1 object %2 %3",
    [drop("N", numbers(1, 8)),
     drop("WHAT", [["x", "X"], ["y", "Y"], ["width", "WIDTH"], ["height", "HEIGHT"], ["colour", "COLOR"]])], "Number",
    function (b) {
      use("cam");
      var what = ["COLOR", "X", "Y", "WIDTH", "HEIGHT"].indexOf(F(b, "WHAT")) + 1;
      return "__msCam(" + port(b) + ", " + F(b, "N") + ", " + what + ")";
    });

  block("cam5_mode", "camera port %1 NXTCam5: %2",
    [drop("WHAT", [["track objects", "OBJECTS"], ["track lines", "LINES"], ["track faces", "FACES"],
                   ["track eyes", "EYES"], ["take a picture", "PHOTO"], ["record video", "VIDEO"],
                   ["record continuously", "LOOP"]])], null,
    function (b) {
      use("cam");
      var order = { OBJECTS: "B", LINES: "L", FACES: "F", EYES: "e", PHOTO: "P", VIDEO: "M", LOOP: "R" };
      return "__msCam5(" + port(b) + ", '" + order[F(b, "WHAT")] + "');\n";
    });

  label("controllers");
  var KEYS = "#9630825*714";                       // the bit of each key
  block("key", "NumericPad port %1 key %2 pressed?",
    [drop("KEY", "1234567890*#".split("").map(function (k) { return [k, k]; }))], "Boolean",
    function (b) { use("pad"); return "__msKey(" + port(b) + ", " + KEYS.indexOf(F(b, "KEY")) + ")"; });
  block("number", "NumericPad port %1 number key (-1 if none)", [], "Number",
    function (b) { use("number"); return "__msDigit(" + port(b) + ")"; });
  block("rfid", "RFID reader port %1 tag number", [], "Number",
    function (b) { return number(b, "0x22", "0x44", 4, true); });
  block("rfid_clear", "RFID reader port %1 forget the tag", [], null,
    function (b) { return command(b, "0x22", "C"); });
  block("finger", "fingerprint reader port %1 finger seen (0 none)", [], "Number",
    function (b) { return number(b, "0x62", "0x42", 1, false); });
  block("finger_count", "fingerprint reader port %1 fingers saved", [], "Number",
    function (b) { return number(b, "0x62", "0x45", 1, false); });
  block("finger_learn", "fingerprint reader port %1 learn finger number %2", [input("N")], null,
    function (b, g) { use("learn"); return "__msLearn(" + port(b) + ", " + val(g, b, "N") + ");\n"; }, { N: 1 });
  block("finger_delete", "fingerprint reader port %1 forget finger number %2", [input("N")], null,
    function (b, g) {
      use("finger");
      return "__msFinger(" + port(b) + ", " + val(g, b, "N") + ", 'D');\n";
    }, { N: 1 });
  block("finger_clear", "fingerprint reader port %1 forget all fingers", [], null,
    function (b) { return command(b, "0x62", "R"); });
  var BUTTONS = ["select", "L3", "R3", "start", "up", "right", "down", "left",
                 "L2", "R2", "L1", "R1", "triangle", "circle", "cross", "square"]
    .map(function (n, i) { return [n, String(i)]; });
  block("psp_button", "PlayStation control port %1 button %2 pressed?", [drop("BTN", BUTTONS)], "Boolean",
    function (b) { use("psp"); return "__msPsp(" + port(b) + ", " + F(b, "BTN") + ")"; });
  block("psp_pressure", "PlayStation control port %1 button %2 pressure %%",
    [drop("BTN", BUTTONS.slice(4))], "Number",
    function (b) { use("psppress"); return "__msPspPress(" + port(b) + ", " + F(b, "BTN") + ")"; });
  block("psp_stick", "PlayStation control port %1 %2 stick %3 %%",
    [drop("SIDE", [["left", "0"], ["right", "1"]]), drop("AXIS", [["x", "0"], ["y", "1"]])], "Number",
    function (b) {
      use("psp");
      return "__msPsp(" + port(b) + ", " + (16 + 2 * Number(F(b, "SIDE")) + Number(F(b, "AXIS"))) + ")";
    });

  label("EV3 sensors on the NXT");
  /* mode, bytes, signed */
  var EV3 = { COLOR: [2, 1, false], REFLECT: [0, 1, false], AMBIENT: [1, 1, false], DISTANCE: [0, 2, false],
              ANGLE: [0, 2, true], RATE: [1, 2, true], PROXIMITY: [0, 1, false], TOUCH: [15, 1, false] };
  var EV3_VALUES = drop("WHAT", [
    ["EV3 colour number", "COLOR"], ["EV3 reflected light %", "REFLECT"], ["EV3 ambient light %", "AMBIENT"],
    ["EV3 distance cm", "DISTANCE"], ["EV3 gyro angle \u00B0", "ANGLE"], ["EV3 gyro speed \u00B0/s", "RATE"],
    ["EV3 infrared proximity %", "PROXIMITY"]]);
  var CH = drop("CH", numbers(1, 3));
  function ev3(b, address, place, what) {
    use("ev3");
    var m = EV3[what];
    var code = "__msEv3(" + port(b) + ", " + address + ", " + place + ", " + m.join(", ") + ")";
    return what === "DISTANCE" ? "(" + code + " / 10)" : code;
  }
  function channel(b, what) {
    var ch = Number(F(b, "CH"));                   // channels answer at 0xA0, 0xA2, 0xA4
    return ev3(b, plus("A0", ch - 1, 2), "IN_" + F(b, "S") + " * 4 + " + (ch - 1), what);
  }
  function adapter(b, what) { return ev3(b, "0x32", "16 + " + port(b), what); }
  block("mux_value", "sensor mux port %1 channel %2 %3", [CH, EV3_VALUES], "Number",
    function (b) { return channel(b, F(b, "WHAT")); });
  block("mux_touch", "sensor mux port %1 channel %2 EV3 touch pressed?", [CH], "Boolean",
    function (b) { return "(" + channel(b, "TOUCH") + " != 0)"; });
  block("ev3_value", "EV3 adapter port %1 %2", [EV3_VALUES], "Number",
    function (b) { return adapter(b, F(b, "WHAT")); });
  block("ev3_touch", "EV3 adapter port %1 EV3 touch pressed?", [], "Boolean",
    function (b) { return "(" + adapter(b, "TOUCH") + " != 0)"; });

  label("Grove sensors: pick yours");
  block("grove_sensor", "Grove port %1 read %2",
    [drop("WHAT", [["light (0-100)", "LIGHT"], ["digital light", "DLIGHT"], ["digital light, infrared", "DLIGHT_IR"],
      ["temperature \u00B0C", "TEMP"], ["sound (0-100)", "SOUND"], ["moisture (0-100)", "MOISTURE"],
      ["water (0 dry, 100 wet)", "WATER"], ["joystick x (-100 to 100)", "JOY"], ["gas (0-1023)", "GAS"],
      ["air quality (0-1023)", "AIR"], ["alcohol (0-1023)", "ALCOHOL"], ["electricity (0-1023)", "ELECTRIC"],
      ["UV (0-1023)", "UV"], ["pH probe mV", "PH"]])], "Number",
    function (b) {
      var what = F(b, "WHAT"), p = port(b);
      if (what === "TEMP") { use("grovetemp"); return "__msGroveTemp(" + p + ")"; }
      if (what === "JOY") { use("grovejoy"); return "__msGroveJoy(" + p + ")"; }
      if (what === "DLIGHT" || what === "DLIGHT_IR") {
        use("grovelux");
        return "__msGroveLight(" + p + ", " + (what === "DLIGHT" ? "0x4A" : "0x4C") + ")";
      }
      use("grove");
      var v = "__msGroveValue(" + p + ")";
      if (/^(LIGHT|SOUND|MOISTURE)$/.test(what)) return "(" + v + " * 100 / 1023)";
      if (what === "WATER") return "(100 - " + v + " * 100 / 1023)";
      if (what === "PH") return "(" + v + " * 5000 / 1023)";
      return v;
    });
  block("grove_is", "Grove port %1 %2 ?",
    [drop("WHAT", [["button pressed", "BUTTON"], ["touch sensor touched", "TOUCH"], ["switch on", "SWITCH"],
      ["infrared receiver gets a signal", "IR"], ["joystick pressed", "JOYPRESS"]])], "Boolean",
    function (b) {
      use("grove");
      var what = F(b, "WHAT");
      var test = what === "IR" ? " < 512" : (what === "JOYPRESS" ? " >= 1000" : " > 512");
      return "(__msGroveValue(" + port(b) + ")" + test + ")";
    });

  label("other Grove devices");
  block("grove_value", "Grove port %1 sensor value (0-1023)", [], "Number",
    function (b) { use("grove"); return "__msGroveValue(" + port(b) + ")"; });
  block("grove_on", "Grove port %1 sensor is on?", [], "Boolean",
    function (b) { use("grove"); return "(__msGroveValue(" + port(b) + ") > 512)"; });
  block("grove_out", "Grove port %1 turn relay or IR emitter %2", [drop("WHAT", [["on", "true"], ["off", "false"]])], null,
    function (b) {
      use("grove");
      return "__msGroveSet(" + port(b) + ", " + (F(b, "WHAT") === "true" ? 3 : 2) + ");\n";
    });
  block("grove_read", "Grove port %1 I2C address %2 read register %3",
    [input("ADDRESS"), input("REGISTER")], "Number",
    function (b, g) {
      use("groveread");
      return "__msGroveRead(" + port(b) + ", " + val(g, b, "ADDRESS") + ", " + val(g, b, "REGISTER") + ")";
    }, { ADDRESS: 82, REGISTER: 0 });
  block("grove_write", "Grove port %1 I2C address %2 write register %3 value %4",
    [input("ADDRESS"), input("REGISTER"), input("VALUE")], null,
    function (b, g) {
      use("grovewrite");
      return "__msGroveWrite(" + port(b) + ", " + val(g, b, "ADDRESS") + ", " + val(g, b, "REGISTER") +
             ", " + val(g, b, "VALUE") + ");\n";
    }, { ADDRESS: 82, REGISTER: 0, VALUE: 0 });

  label("servos (they need their own battery)");
  var SERVO = drop("SERVO", numbers(1, 8));
  block("servo_pos", "servo controller port %1 servo %2 to position %3 \u00B5s", [SERVO, input("US")], null,
    function (b, g) {
      use("servo");
      return "__msServoPos(" + port(b) + ", " + F(b, "SERVO") + ", " + val(g, b, "US") + ");\n";
    }, { US: 1500 });
  block("servo_run", "servo controller port %1 turn continuous servo %2 at %3 %%", [SERVO, input("PCT")], null,
    function (b, g) {
      use("servorun");
      return "__msServoRun(" + port(b) + ", " + F(b, "SERVO") + ", " + val(g, b, "PCT") + ");\n";
    }, { PCT: 50 });
  block("servo_speed", "servo controller port %1 servo %2 moves at speed %3 (1-255, 0 fastest)",
    [SERVO, input("SPEED")], null,
    function (b, g) {
      use("servospeed");
      return "__msServoSpeed(" + port(b) + ", " + F(b, "SERVO") + ", " + val(g, b, "SPEED") + ");\n";
    }, { SPEED: 20 });
  block("servo_off", "servo controller port %1 release servo %2", [SERVO], null,
    function (b) { use("servo"); return "__msServoPos(" + port(b) + ", " + F(b, "SERVO") + ", 0);\n"; });
  block("servo_batt", "servo controller port %1 battery mV", [], "Number",
    function (b) { use("servobatt"); return "__msServoBatt(" + port(b) + ")"; });

  label("Power Functions motors (PFMate)");
  var CHANNEL = drop("CH", numbers(1, 4));
  var OUTPUT = drop("OUT", [["A", "1"], ["B", "2"], ["A and B", "0"]]);
  block("pf_run", "PFMate port %1 channel %2 motor %3 speed %4 (-7 to 7)", [CHANNEL, OUTPUT, input("SPEED")], null,
    function (b, g) {
      use("pfrun");
      return "__msPFRun(" + port(b) + ", " + F(b, "CH") + ", " + F(b, "OUT") + ", " + val(g, b, "SPEED") + ");\n";
    }, { SPEED: 7 });
  block("pf_brake", "PFMate port %1 channel %2 brake motor %3", [CHANNEL, OUTPUT], null,
    function (b) {
      use("pf");
      return "__msPF(" + port(b) + ", " + F(b, "CH") + ", " + F(b, "OUT") + ", 3, 0);\n";
    });

  label("motor multiplexer (NXTMMX)");
  var MOTOR = drop("M", [["1", "1"], ["2", "2"]]);
  function first(b) { return F(b, "M") === "1" ? "0x42" : "0x4A"; }
  block("mmx_run", "motor mux port %1 motor %2 run at %3 %%", [MOTOR, input("SPEED")], null,
    function (b, g) {
      use("mmxrun");
      return "__msMMXRun(" + port(b) + ", " + first(b) + ", " + val(g, b, "SPEED") + ");\n";
    }, { SPEED: 50 });
  block("mmx_turn", "motor mux port %1 motor %2 turn %3 degrees at %4 %%",
    [MOTOR, input("DEG"), input("SPEED")], null,
    function (b, g) {
      use("mmxturn");
      return "__msMMXTurn(" + port(b) + ", " + first(b) + ", " + (F(b, "M") === "1" ? "0x72" : "0x73") +
             ", " + val(g, b, "DEG") + ", " + val(g, b, "SPEED") + ");\n";
    }, { DEG: 360, SPEED: 50 });
  block("mmx_stop", "motor mux port %1 stop %2 %3",
    [drop("M", [["motor 1", "1"], ["motor 2", "2"], ["both", "3"]]),
     drop("HOW", [["brake", "BRAKE"], ["float", "FLOAT"]])], null,
    function (b) {
      var what = "ABC".charAt(Number(F(b, "M")) - 1);
      return command(b, "0x06", F(b, "HOW") === "BRAKE" ? what : what.toLowerCase());
    });
  block("mmx_angle", "motor mux port %1 motor %2 angle \u00B0", [MOTOR], "Number",
    function (b) { return number(b, "0x06", F(b, "M") === "1" ? "0x62" : "0x66", 4, true); });
  block("mmx_reset", "motor mux port %1 motor %2 reset angle", [MOTOR], null,
    function (b) { return command(b, "0x06", F(b, "M") === "1" ? "r" : "s"); });

  label("lights");
  block("matrix_char", "LED matrix port %1 show %2", [{ type: "field_input", name: "CHAR", text: "A" }], null,
    function (b) {
      use("matrix");
      return "__msMatrixChar(" + port(b) + ", " + (F(b, "CHAR").replace(/[^ -~]/g, "?").charCodeAt(0) || 32) + ");\n";
    });
  block("matrix_dot", "LED matrix port %1 row %2 column %3 %4",
    [drop("ROW", numbers(0, 7)), drop("COL", numbers(0, 7)), drop("ON", [["on", "1"], ["off", "0"]])], null,
    function (b) {
      use("dot");
      return "__msMatrixDot(" + port(b) + ", " + F(b, "ROW") + ", " + F(b, "COL") + ", " + F(b, "ON") + ");\n";
    });
  block("matrix_line", "LED matrix port %1 %2 %3 pattern %4",
    [drop("WHICH", [["row", "ROW"], ["column", "COLUMN"]]), drop("N", numbers(0, 7)), input("BITS")], null,
    function (b, g) {
      use("matrixline");
      var row = F(b, "WHICH") === "ROW";
      return "__msMatrixLine(" + port(b) + ", " + (row ? F(b, "N") + ", 0" : "0, " + F(b, "N")) + ", " +
             val(g, b, "BITS") + (row ? ", 'R'" : ", 'C'") + ");\n";
    }, { BITS: 255 });
  block("matrix_symbol", "LED matrix port %1 symbol %2", [drop("NAME", SYMBOLS)], null,
    function (b) {
      use("matrixpicture");
      return "__msMatrixPicture(" + port(b) + ", " + PICTURES[F(b, "NAME")] + ");  // " +
             F(b, "NAME").toLowerCase() + "\n";
    });
  block("matrix_number", "LED matrix port %1 show number %2", [input("N")], null,
    function (b, g) { use("matrixtext"); return "__msMatrixText(" + port(b) + ", NumToStr(" + val(g, b, "N") + "));\n"; },
    { N: 7 });
  block("matrix_word", "LED matrix port %1 show word %2", [{ type: "field_input", name: "TEXT", text: "HOLA" }], null,
    function (b) {
      use("matrixtext");
      return "__msMatrixText(" + port(b) + ", " + JSON.stringify(F(b, "TEXT").replace(/[^ -~]/g, "?")) + ");\n";
    });
  block("matrix_mirror", "LED matrix port %1 mirror", [], null,
    function (b) { use("set"); return "__msSet(" + port(b) + ", 0x22, 0x41, 'V');\n"; });
  block("matrix_clear", "LED matrix port %1 clear", [], null,
    function (b) { use("matrix"); return "__msMatrixChar(" + port(b) + ", ' ');\n"; });
  block("rgb", "RGB lights port %1 LED %2 red %3 green %4 blue %5",
    [input("LED"), input("R"), input("G"), input("B")], null,
    function (b, g) {
      use("rgb");
      return "__msRGB(" + port(b) + ", " + val(g, b, "LED") + ", " + val(g, b, "R") + ", " +
             val(g, b, "G") + ", " + val(g, b, "B") + ");\n";
    }, { LED: 1, R: 255, G: 0, B: 0 });
  block("rgb_off", "RGB lights port %1 all off", [], null,
    function (b) { use("rgboff"); return "__msRGBOff(" + port(b) + ");\n"; });

  return {
    reset: function () { used = {}; },
    helpers: function () {
      return HELPERS.filter(function (h) { return used[h[0]]; })
        .map(function (h) { return h[2] + "\n\n"; }).join("");
    },
    category: { name: "mindsensors", colour: COLOUR, contents: toolbox,
                cssconfig: { label: "blocklyToolboxCategoryLabel long-label" } }
  };
}
