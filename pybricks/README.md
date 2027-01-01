# Pybricks Blocks

Visual block editors that write Pybricks Python and send it to the brick:
the LEGO MINDSTORMS **EV3** (USB or Bluetooth, with Pybricks 4; or copy the
Python for the older microSD Pybricks), the **BOOST Move Hub**, the
**SPIKE Essential hub**, the **Technic Hub**, the **Robot Inventor hub** and the **SPIKE Prime hub**
(Bluetooth). One source, seven pages (the seventh is the **City Hub**) (see *Six pages* below), all built on
[Pybricks](https://pybricks.com) — see *Credits* first.

Eleven categories: Setup first, then the ten of the NQC/NXC editor beside
it, in the MINDSTORMS Robot Inventor palette: Motors, Movement, Display,
Sound, Events, Control, Sensors, Operators, Variables and My Blocks.

## Credits: built on Pybricks

These editors stand on **[Pybricks](https://pybricks.com)**, created by
**Laurens Valk** and **David Lechner**, and on the whole **Pybricks
community**: the contributors who brought it to the EV3 and NXT, the sponsors
who fund it, and everyone who tests it, reports bugs and answers questions.
Without their work none of this would run. Thank you.

- **The firmware is theirs, and so is installing it.** BrickCode never
  installs, changes or distributes the Pybricks firmware: you install it with
  Pybricks' own tools at [code.pybricks.com](https://code.pybricks.com) or
  [beta.pybricks.com](https://beta.pybricks.com), and these pages only talk
  to a brick that already runs it.
- **What we use from Pybricks** (MIT, © The Pybricks Authors): the Python API
  the blocks write ([pybricks-api](https://github.com/pybricks/pybricks-api));
  the protocol that sends a program, read from
  [pybricks-code](https://github.com/pybricks/pybricks-code) and
  [pybricks-micropython](https://github.com/pybricks/pybricks-micropython) and
  written again here; **mpy-cross**, inlined unchanged with its licence
  ([`vendor/mpy-cross`](vendor/mpy-cross)); and `cobs.c`, copied with its
  licence header into the tests only.
- **What we made:** the block editors and the Python they write, the Remote
  Control blocks, the code that connects and sends the program (Web Bluetooth,
  Web Serial), and the tests with their stubs, simulated hub and simulated EV3.

Not affiliated with or endorsed by Pybricks. If these editors are useful to
you, please consider supporting [Pybricks](https://pybricks.com).

## Motors and the robot

The Motors and Movement blocks work like the NXT editor's, with nothing to set
up. A motor block has a port (A, B, C or D) and the program declares that
motor for you (`motor_a = Motor(Port.A)`). The Movement blocks drive a
two-wheel robot whose wheels are the pair chosen with `set movement motors to
B+C` (B+C when that block is left out; the first letter is the left wheel).
It is written as `robot = DriveBase(motor_b, motor_c, ...)` for the EV3 kit's
56 mm wheels, 114 mm apart (the two numbers are in the Python if yours differ). A motor
block has its own speed in per cent; the robot's speed is set once with
`set movement speed to 50 %` and used by `move`, `turn` and `start moving`
(50 % when the block is left out). 100 % is 1000 °/s for a motor, 500 mm/s
for a robot and 300 °/s for a turn.
A motor already in Set up on the same port keeps its own name, and a drive
base from an older project in Set up is still the robot the movement blocks
drive. Set up is where to declare a motor turning the other way
(`Direction.COUNTERCLOCKWISE`) or the sensors.

## Set up

Devices are declared the way Pybricks' own editor does it. A **set up**
block holds one block per device, each with a name you choose:

```
set up
  EV3 brick named  ev3
  motor named      arm1   on port B
  touch sensor named touch on port S1
  drive base named robot  left motor arm1  right motor arm2 ...
```

Every other block then picks a device from a list of those names, so
`arm1.run_angle(...)` reads as what it does and two motors of the same kind
cannot be mixed up. The Setup category has the EV3 sensors (touch, colour,
gyro, ultrasonic, infrared) and the NXT ones (touch, light, colour, sound,
ultrasonic), a motor, a drive base and the brick.

- Rename a device and every block that picked it follows.
- Names are unique and cannot be a Python or Pybricks word; the field
  refuses them.
- A block pointing at a missing device, two devices on one port or two with
  one name get a warning triangle, and the file says so with an
  `# ERROR:` line at the top.
- The brick is the one device that may be left out: if a block needs it and
  none is set up, `ev3 = EV3Brick()` is added.
- The NXT touch, colour and ultrasonic sensors share their names with the
  EV3 ones, so they are imported as `NXTTouchSensor` and so on and both
  kinds can sit in one program.
- Devices are written at the top in a fixed order (brick, motors, sensors,
  drive bases) wherever the blocks sit on the page, so a drive base always
  comes after its motors.

The signatures come from
[pybricks/pybricks-api](https://github.com/pybricks/pybricks-api), not from
the rendered documentation. They disagree in places: the v2 docs say the
gyro takes `positive_direction`, and the API source says `direction`.

`pybricks-blocks.html` is one self-contained file: Blockly and every style
are inlined, so it works from `file://` with no network and no account.

## HiTechnic and mindsensors (EV3 page)

**In beta: not tried with the real devices yet.** Their blocks are in two
categories, and each device is declared in **set up** like any other. They use
`I2CDevice` and `AnalogSensor` from the Pybricks firmware.

- **HiTechnic:** colour, compass, accelerometer, angle, IR Seeker, barometer,
  PIR, IR receiver, gyro, EOPD, force and magnetic sensors.
- **mindsensors:** AbsoluteIMU, angle, IR thermometer, Line Leader, light
  sensor array, laser distance, pressure, TouchMux, EV3 sensor multiplexer
  (LEGO EV3 sensors only), 8-channel servo controller (needs its own battery),
  PFMate (Power Functions motors), Grove adapter, NumericPad, port splitter,
  voltmeter, current meter, SumoEyes, camera, LED matrix, RGB lights, RFID
  reader, PlayStation control, motor multiplexer and fingerprint reader.
- **Grove sensors:** pick yours in **Grove adapter read** or in the yes/no
  block. The barometer is not in the list (it needs calibration math); use the
  I2C blocks for it.
- **SumoEyes** gives its reading in mV: mindsensors' sources do not agree on
  the voltage of each side, so note the values of your own sensor. Long range
  is the passive mode, as in mindsensors' own EV3 block.
- **LED matrix:** a letter, a number, a word one letter at a time, 15 symbols,
  one light, a whole row or column, and mirror.
- **Line Leader:** steering, each eye, position of the line, the eyes that see
  it, calibration, snapshot, white or black line, sleep and wake up.
- **Camera:** tracking objects or lines; with an NXTCam5 also faces, eyes,
  pictures and video.
- **PlayStation control:** buttons, how hard they are pressed, and the sticks.

One device goes on a port. With the **port splitter** block on a port, several
I2C devices can share it if their addresses differ; analog and LEGO sensors
cannot go on it. The Grove digital and I2C modes follow mindsensors' guide and
are the least certain.

## mindsensors on SPIKE Prime and Robot Inventor

**In beta: not tried with the real devices yet.** A **mindsensors** category on
those two pages, with each device declared in **set up**. The bytes are the
ones in mindsensors' own Pybricks libraries (by Nitin Patil, mindsensors.com).

- **IrTracker:** direction of an IR ball or flame, 30 to 360 like a clock; 0
  when it sees nothing.
- **SumoEyes:** the code of the side where it sees an object, long or short
  range. The user guide says what each number means.
- **Laser distance:** mm, cm or inches.
- **Relay board:** switch relay 1 or 2 and read its state.
- **3 servo board:** move servo 1, 2 or 3 to a position and read it back.
- **NumericPad:** the keys it has detected, one by one.
- **Soil moisture:** moisture %, and calibration (dry, wet, save).
- **Temperature:** °C or °F.
- **Pump:** on and off. It is driven like a motor at full power.
- **TFT screen:** text, colours, shapes, stored pictures and touch position.
  It is a serial device and needs **Pybricks 4** on the hub. If it does not
  answer in 2 seconds the program stops with an error.

## Seven pages: the EV3, the BOOST Move Hub, the SPIKE Essential hub, the Technic Hub, the SPIKE Prime hub, the Robot Inventor hub, the City Hub

`index.html` is one source for seven editors. `build.py` writes

- `pybricks-blocks.html`, the EV3 page described above, and
- `inventor-blocks.html`, the **Robot Inventor hub** (51515) page, the same
  file with `data-hub="inventor"` on its `<html>`, and
- `spike-blocks.html`, the **SPIKE Prime hub** page, `data-hub="prime"`. The
  two hubs run the same Pybricks (`InventorHub` is `PrimeHub`), so they share
  every block; this page starts on `PrimeHub` and says SPIKE Prime, and
- `technic-blocks.html`, the **Technic Hub** page, `data-hub="technic"`
  (`TECH`): the same Powered Up blocks with ports A to D and without the
  Display and sound blocks, since `TechnicHub` has a light and an IMU but no
  light matrix or speaker. A Display or sound block in a project opened here
  gives an `# ERROR` line instead of a crash on the hub, and
- `boost-blocks.html`, the **BOOST Move Hub** page, `data-hub="boost"`
  (`MOVEHUB`; `SMALL` is any of the three hubs without a screen): the Technic Hub's
  blocks for `MoveHub`, its two built-in motors on A and B (the Movement
  blocks' default pair). The Move Hub's Pybricks is built without floats,
  `urandom`, `iodevices` or a yaw angle (`bricks/movehub/mpconfigport.h` in
  pybricks-micropython), so this page writes `//` for ÷, turns a distance
  worked out from a name into whole-number maths, gives the random block a
  small generator of its own (the one the Pybricks docs show for the Move
  Hub, seeded from the battery), leaves the Xbox and yaw blocks out, and
  writes an `# ERROR` for a decimal, an Xbox controller or a yaw block that
  a project brings in, and
- `essential-blocks.html`, the **SPIKE Essential hub** page,
  `data-hub="essential"` (`ESS`): the Technic Hub's blocks for `EssentialHub`
  with ports A and B only, and in Display the 3×3 `ColorLightMatrix` (fill,
  picture, off) and `print`. It has no speaker, so no sound blocks, and
- `city-blocks.html`, the **City Hub** page, `data-hub="city"` (`CITY`):
  ports A and B, no IMU, speaker or Xbox blocks. A port used by an angle
  block is declared as `Motor`; the others as `DCMotor`, so the train motor
  works. The motor and movement blocks set a power (`.dc()`), and movement
  is timed in seconds.

Everything the hub pages share reads `INV` in the script; `PRIME` only picks
the hub class, the names and the example. A project saved on one hub page
opens on the other.

The Robot Inventor page shares Motors, Movement, Events, Control, Operators,
Variables and My Blocks with the EV3 one, and has its own Setup, Display,
Light & Sound and Sensors, plus a **Remote Control** category. It writes
Pybricks 3 for the hub (`pybricks.hubs`, `pupdevices`, `iodevices`), from
the signatures in [pybricks-api](https://github.com/pybricks/pybricks-api):

| Category | Blocks |
|---|---|
| Setup | the hub (Robot Inventor or SPIKE Prime: the same Pybricks), motor, colour sensor, distance sensor, force sensor; the BOOST colour and distance sensor, the WeDo 2.0 tilt and infrared (motion) sensors; drive base, car, Powered Up remote, Xbox controller. Sensors and motors share ports A to F. |
| Motors, Movement | as on the EV3, ports A to F. The movement pair defaults to A+B, and a left wheel the blocks declare turns `Direction.COUNTERCLOCKWISE`: on the hub kits the two wheel motors face each other. 56 mm wheels, 112 mm apart. |
| Display | the 5 × 5 lights: show an icon (the 36 in `Icon`, each drawn in its dropdown), show a picture you draw by clicking (a `Matrix`), write text, show a number, one light by row and column (1 to 5), turn off, which side is up. `print` goes to the Hub panel of the page. |
| Light & Sound | the centre button's colour, the distance sensor's four lights, the BOOST sensor's light, beep, play notes, volume. |
| Sensors | hub buttons (left, right, Bluetooth: the centre one stops a Pybricks program), tilt (pitch, roll), yaw angle and reset, which side is up; colour sensor (sees, reflection, ambient, hue / saturation / brightness — the same blocks read the BOOST colour and distance sensor), distance in mm, force sensor (pressed, newtons), BOOST distance in %, WeDo 2.0 tilt (pitch, roll), WeDo 2.0 infrared (distance %, reflection %, objects counted). |
| Remote Control | the Xbox controller (sticks, sticks as directions, buttons, triggers, wait for a button, rumble) and the LEGO Powered Up remote 88010 (buttons, wait for a button, its light). The controller and the remote are declared for you as `controller` and `remote`. |

There is no Bluetooth category: the EV3 mailboxes do not exist on the hub.

The Xbox stick's y is read from the Pybricks C source, not tried on a
controller: pushing a stick **up** gives a **positive** y. If it is upside
down on yours, the sign flips in one place.

### Run on hub, Run on EV3

The Robot Inventor page sends the program itself, the way code.pybricks.com
does, read from its source (`pybricks-code`: `ble-pybricks-service/protocol.ts`,
`hub/sagas.ts`, `mpy/sagas.ts`):

1. the Python is compiled to MicroPython bytecode (MPY v6) by **mpy-cross**,
   Pybricks' own WebAssembly build, vendored in `vendor/mpy-cross/` and
   inlined by `build.py`, so it works offline;
2. it is wrapped as one multi-mpy6 module: size (u32 little-endian), name
   (zero-terminated: `main`, or `__main__` before Pybricks profile 1.5),
   the bytecode;
3. the Pybricks commands: program size 0, the bytes in chunks of the hub's
   largest write less 5, the real size, start. What the program prints, and
   when it ends, come back as events and show in the Hub panel.

The commands travel two ways:

- **Robot Inventor:** Bluetooth Low Energy, the Pybricks GATT service
  (`c5f50001-…`), through Web Bluetooth.
- **EV3 with Pybricks 4** (4.1 or later, Pybricks profile 1.6+): a serial
  byte stream, the same over the **USB cable** (CDC) and over **Bluetooth
  Classic** (RFCOMM, service `c5f50101-…`), through **Web Serial**. Each
  message is a frame in the SPIKE Prime variant of COBS, ended by `0x02`:
  subscribe `[1, 1]`, command `[2, tag, …]`, read `[3, service, id]`; the EV3
  answers with response `[1, tag, status32]`, event `[2, …]` and read reply
  `[3, service, id, value]`. Read from `pybricks-micropython`
  (`lib/pbio/src/serial.c`, `src/cobs.c`, `include/pbio/protocol.h`). Over
  Bluetooth the EV3 has to be paired with the computer first.

The EV3 page still writes the Python of the microSD Pybricks (2.0, ev3dev),
and Pybricks 4 runs it as it is, with two exceptions it does not have:
**show image** (the EV3's built-in pictures) and the **Bluetooth mailbox**
blocks. Run on EV3 refuses a program with either and says so; Copy Python
still works for the microSD.

It needs **Pybricks on the hub** (install it once from code.pybricks.com) and
**Web Bluetooth**, which only Chromium browsers have: the app opens this page
in Chrome or Chromium. On Linux, Chrome also wants
`chrome://flags/#enable-experimental-web-platform-features`; the app passes
that flag when it starts the browser. `test/gen_inventor.py` drives Run on
hub against a pretend hub and checks every byte written, and
`test/run_on_ev3.py` does the same for Run on EV3 over USB and Bluetooth with
a pretend EV3 whose frames are encoded and decoded by Pybricks' own `cobs.c`
(copied into `test/fake_ev3/`, MIT), after checking the page's COBS against it
on 400 payloads. Neither has been tried on a real hub or EV3 yet.

## Where the code goes

The Robot Inventor page sends its program with **Run on hub**; its Python
also pastes into **code.pybricks.com** as it is.

For the EV3, which is not supported by **code.pybricks.com**, two routes work:

- **labs.pybricks.com**, the beta site, with the EV3 firmware installed,
  connected over USB. This is where Pybricks' own EV3 support lives, and
  its maintainers describe it as not yet ready for casual use.
- **ev3dev**, the older route: save the program as `main.py` on the brick's
  SD card image and run it there.

The generated program suits both, because for motors the two APIs are the
same call for call — `run_angle(speed, rotation_angle, then, wait)` either
way, in °/s, degrees and milliseconds.

## Why there are stub modules

The RCX and NXT editors are kept honest by their compilers: every generated
program goes through the real `nqc` or `nbc`, and the test fails if no
`.rcx` or `.rxe` comes out. That is what caught `OUT_A + OUT_C`, which
compiles cleanly and drives the wrong motor on an NXT.

Pybricks has no compiler, so `test/stubs/pybricks/` is the substitute: fake
`ev3devices`, `parameters` and `tools` modules that check their own
arguments and record every call. Generated programs are parsed and then
**run** against them, and the test compares what the motor actually
received. A wrong method name, a missing argument or a value out of range
fails there.

```
cd test
python3 gen.py
```

Needs playwright with chromium. Each program runs in a subprocess, so one
that loops forever cannot take the suite with it.

## Building

```
python3 build.py
```

Inlines `blockly.min.js` and the icon sprite into `index.html` to produce
`pybricks-blocks.html` (EV3) and the five hub pages (with mpy-cross inlined as
well). Edit `index.html`, never the built files.

```
cd test
python3 gen.py            # the EV3 page
python3 gen_inventor.py   # the hub pages, mpy-cross and Run on hub
python3 run_on_ev3.py     # Run on EV3 over USB and Bluetooth, COBS against cobs.c
```

## What is deliberately missing

`speaker.say()` and `speaker.set_volume()` exist on the ev3dev build and not
on the newer firmware, so they are left out: everything the editor writes
runs on both. That is also why the motor blocks were easy — for motors the
two APIs are the same call for call.

Every sensor block on the EV3 page says which family it is for, **EV3** or
**NXT**, in Setup and in Sensors (split into *EV3 sensors* and *NXT sensors*),
and lists only that family's sensors. Where one Pybricks method reads both
(touch, colour, reflection, ambient, ultrasonic) there are two blocks, an
EV3 one and its NXT twin (`pb_nxt_…`), with the same code behind them; a
project saved before the split is moved onto the right one as it loads.

The Robot Inventor and SPIKE Prime pages do the same with their three
families: the kit's own sensors ("Inventor …" or "SPIKE …"; the force sensor
is always "SPIKE force sensor", it is a SPIKE part), the **BOOST** colour and
distance sensor, and the **WeDo 2.0** tilt and infrared sensors. The colour
blocks have a BOOST twin (`pb_boost_…`).

The EV3 page reads every sensor Pybricks Code lists for the EV3 and the NXT:
EV3 touch, colour, gyro, ultrasonic and infrared (distance, and the infrared
**beacon and remote**: whether the beacon is in sight, its distance and
angle, and the remote's buttons, each on channel 1 to 4); NXT touch, light,
colour, sound, ultrasonic and **temperature** (°C). `beacon()` gives `None`
with no beacon in sight, so the distance and angle blocks go through a small
`beacon_read` helper written above the program: distance 100 and angle 0
then.

Not yet: `draw_image`, fonts, `StopWatch`, the `arc` and `move_by` moves a
drive base can do, the NXT energy-meter and Vernier sensors, and NXT motors.

Blockly 13.5.1, Apache 2.0.
