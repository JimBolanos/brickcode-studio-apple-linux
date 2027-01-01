# Changelog

All notable changes to BrickCode Studio. Dates are release dates.

## Unreleased (branch `beta`)

### Added, in beta: not tried on real hardware yet

- Step by step guides (PDF, English and Spanish) for the mindsensors blocks
  on the EV3, the NXT and SPIKE / Robot Inventor, in `docs/guides`.
- A **MOVE** card: blocks for the LEGO Technic Move Hub (42176, 42214, 42239)
  with a **Watch**. Protocol from Daniele Benedettelli's TechnicMoveHub and
  khymerao's technic-move-hub-web.
- A **DUPLO** card: a control panel for the DUPLO train 10874, with commands as
  documented by node-poweredup.
- **HiTechnic** and **mindsensors** blocks on the EV3 page (Pybricks firmware):
  12 HiTechnic sensors; mindsensors sensors, sensor and touch multiplexers, the
  8-channel servo controller, PFMate, the Grove adapter, NumericPad and the
  port splitter. Tested with simulated devices only.
- The rest of mindsensors' catalogue on the EV3 page: voltmeter, current meter,
  SumoEyes, camera, LED matrix, RGB lights, RFID reader, PlayStation control,
  motor multiplexer (NXTMMX) and fingerprint reader.
- A **mindsensors** category in the **NXT** editor (NXC, LEGO firmware) with the
  same devices. nbc compiles every block; the bytes they send are checked
  against a pretend bus.
- More for mindsensors on the EV3 and the NXT: symbols, numbers and words on
  the LED matrix (also rows, columns and mirror), the NXTCam5 modes, PlayStation
  button pressure, and the Line Leader's position, snapshot and sleep.
- **Grove** sensors picked from a list, on the EV3 and the NXT: one block reads
  the sensor (light, temperature, joystick...) and one asks yes or no (button,
  touch...).
- A **HiTechnic** category in the **NXT** editor: compass, gyro, accelerometer,
  colour, IR seekers, EOPD, force, magnetic, angle, barometer, PIR, touch
  multiplexer, IR receiver, prototype board, SuperPro and the IRLink (Power
  Functions, IR train, messages to an RCX). nbc compiles every block. The
  sensor multiplexer (SMUX) is not included.

- **mindsensors** blocks on the SPIKE Prime and Robot Inventor pages:
  IrTracker, SumoEyes, laser distance, relay board, 3 servo board, NumericPad,
  soil moisture, temperature, pump and TFT screen (the screen needs Pybricks 4). Tested with simulated devices only.

### Fixed

- EV3 page: the HiTechnic barometer gave temperature as pressure and the other
  way round.
- EV3 page: the AbsoluteIMU tilt read as if 128 were level; 0 is level.
- The servo controller's battery voltage read 0 with older controller firmware.
- The skin test expected 10 editor pages; there are 11.

## 2.12.0 — 2026-12-30

### Added

- **Watch** in the Pybricks block editors (EV3, SPIKE Prime, Robot Inventor,
  Technic Hub, SPIKE Essential, City Hub): the sensors and motors on each port,
  live, while no program is running. It uses the hub's Python prompt and saves
  nothing on the brick. Tried on real hardware from the Windows app.

- **Watch** in the app for the RCX (through the tower) and **NXT Watch** for
  the NXT (over USB): sensors and motors on each port, live. The sensor on a
  port is chosen from a list, since neither brick detects it. Tried with
  simulated bricks, with a real NXT on macOS, and with a real NXT and RCX on
  Windows.

- **Watch** in the WeDo 2.0 editor: both ports, the hub button and the
  battery level, also while a program runs. Tried with a real WeDo 2.0 from
  the Windows app.

### Changed

- New drawings of the RCX and the NXT.

## 2.11.0 — 2026-12-29

### Added

- **WeDo 2.0 card and block editor.** The page runs the program on the
  computer and drives the hub over Web Bluetooth (the hub cannot run
  Pybricks): motors, movement, hub and Powered Up lights, sound, variables and
  My Blocks, and the WeDo tilt and motion sensors, the BOOST colour sensor and
  the SPIKE / Robot Inventor force sensor. It names the other motors, passes on
  the hub's low voltage and high current warnings, and says when a port drops
  while its motor is running. Projects are saved as `.wedo`.
- **City Hub card and Pybricks block editor** (ports A and B). Motors run by
  power, so the Powered Up train motor works; the angle blocks need a motor
  with a rotation sensor.

## 2.10.1 — 2026-12-27

### Fixed

- After changing between the RCX and the NXT, the file of the other language
  stayed open and did not compile. It now stays in its own tab.

## 2.10.0 — 2026-12-27

### Added

- **Datalog button in the console bar.** With the RCX chosen, **Datalog**, next
  to **Clear**, downloads the data log and opens the console; **Save CSV…** and
  **Save text…** appear beside it. **Datalog** in the tools (the wrench) still
  works.

## 2.9.0 — 2026-12-27

### Added

- **Tabs in the editor.** **+**, **New** and **Open…** add a tab, each with its
  own file, language and undo. **×** closes it, asking first if it has unsaved
  changes.
- **The tabs that have a file come back** the next time the app starts.
- **Save text…** writes the RCX datalog as plain lines (`Sensor 1: 45`), the
  format of `nqc -datalog_full` and of BricxCC. **Save CSV…** is the former
  **Save datalog…**. Both asked for by Owen (Captainowie) on Eurobricks.
- How to update and how to uninstall, in the README.

### Fixed

- A file that is not UTF-8 text is no longer "opened" as an empty editor under
  its own name, where **Save** would overwrite it. The console says why.

## 2.8.0 — 2026-12-27

### Changed

- **A new code screen.** The editor fills the window, with the dashboard's
  lettering and outlined buttons: a house that goes back to the dashboard, the
  file tab and **+** at the top, three round buttons over the editor (brick
  status, tools, settings), and at the bottom **Code / Blocks**, the program
  slot or port, **Download**, **Stop** and **Run**. The console is open from the
  start. The sidebar and the settings drawer are gone; everything in them is
  behind those buttons.
- **About** moved to the ⋮ menu (and stays on the dashboard).
- The **Remote**, **VLL**, firmware and **NXT Explorer** windows wear the same
  style.
- **NXT Screen** uses the dashboard's drawing of the NXT, with the live display
  and the four buttons in it.
- The **block editors** have the same toolbar style. The blocks and their
  colours are unchanged.
- **A new app icon**, on the dashboard, in the block editors and on the desktop.

### Fixed

- On macOS the Orbitron lettering was not loaded: macOS does not see fonts added
  through fontconfig.
- Changing language (NQC / NXC) on a fresh program no longer marks it as
  unsaved, and in Spanish the name stays *sin título*.

### Fixed

- **Mac and Linux:** **+**, **New** and **Open** ask before throwing away
  unsaved changes.
- **Mac and Linux:** the Remote and firmware windows show the new app icon.

## 2.7.0 — 2026-12-27

### Added

- **Copy files from the NXT to the computer.** **Save to computer…** in the NXT
  Explorer saves the chosen file, and the new **NXT datalog** button saves every
  `.csv` your program recorded, without overwriting. Over USB. Tried with a
  simulated NXT, not yet with a real one.
- Example `examples/datalog.nxc`: record a sensor into a `.csv` file.

### Fixed

- The NXT Explorer closed the file search before asking for the next file,
  which the LEGO protocol does not allow, so it could list only one file.

## 2.6.3 — 2026-12-27

### Changed

- The block editors use **Blockly 13.5.1** (was 13.4.0).

## 2.6.2 — 2026-12-26

### Fixed

- **My Blocks with inputs** lost them in every block editor: the function came
  out as `def go():` while the call still sent its values, so it failed (the
  current Blockly no longer has `getVars()`). NQC, NXC and Pybricks declare
  them again.
- **Pybricks**: a My Block that sets or changes a variable of the program now
  declares it `global`. Before, `change` stopped the program with an error and
  `set` changed a copy.

## 2.6.1 — 2026-12-26

### Added

- **Save the RCX datalog.** After **Datalog**, a **Save datalog…** button by
  the console writes it to a CSV file (`entry,source,number,value`) that any
  spreadsheet opens. Suggested by Owen (Captainowie) on Eurobricks. Tried
  with a simulated tower, not yet with a real RCX.

### Changed

- **Datalog** now runs `nqc -datalog_full`, so the console says where each
  value came from (`Sensor 1: 45`) and an empty log says it is empty.

## 2.6.0 — 2026-12-24

### Added

- **Spybot (Spybotics)**: a card on the dashboard, its own NQC block editor
  (`brickcode-blocks-spy.html`: motors, movement, front lights and
  animations, sounds, the touch and light sensors) and a starter program for
  its two motors. Every block compiles with `nqc -TSpy`; not yet tried on a
  real Spybot.
- **SPIKE Essential hub**: a card and its own Pybricks editor
  (`essential-blocks.html`): ports A and B, the SPIKE and Powered Up sensors
  and the 3x3 colour light matrix. Not yet tried on a real hub.
- The dashboard is now ten bricks in two rows of five.
- An **EN / ES** switch in the top right corner of the dashboard.
- A notice on the dashboard when a newer release is out, and **Check for
  updates** in About. It asks GitHub once at startup (with `curl`), sends
  nothing else, and only opens the download page.
- The Spybot is drawn from a photo, with its clear blue plastic, and the
  SPIKE Essential hub from above with its two ports.

### Changed

- Every block editor opens in Chrome or Chromium (your usual browser if
  neither is installed).
- The Spanish interface now covers the whole app: the dashboard, the bottom
  bar, About and the block editor messages.

### Fixed

- The SCOUT card selected the Spybot compiler target instead of Scout.

## 2.5.0 — 2026-12-23

### Added

- **BOOST Move Hub: a card and its own page, and the dashboard in two
  rows.** The dashboard is now two rows of four: RCX, Scout, NXT and EV3 on
  top; BOOST, Technic, SPIKE and Inventor below. The BOOST card draws the
  Move Hub from a photo (white, studded, the green button and the light
  slit) and opens `boost-blocks.html`: the Technic Hub's blocks for
  `MoveHub`, with the two built-in motors on A and B, so the Movement blocks
  drive it as they are, and the SPIKE, BOOST and WeDo 2.0 sensors on C and
  D. The Move Hub's Pybricks has no floats, no `urandom`, no Xbox controller
  and no yaw angle, and the page follows it: ÷ becomes `//`, a decimal left
  in the code is an `# ERROR`, the random block brings its own small
  generator, and the Xbox and yaw blocks are left out of the palette (an
  `# ERROR` if a project brings them). Menus list the hubs in the
  dashboard's order.
- **Movement motors on the Technic Hub page**: the choices are now A+B, C+D,
  B+A and D+C; they offered E and F, which the hub does not have.
- **Robot Inventor: a card on the dashboard and its own block editor.**
  The card draws the hub (white, teal port housings, the 5 × 5 lights
  smiling) and opens `inventor-blocks.html` in Chrome or Chromium. Same
  palette and layout as the EV3 editor, built from the same source
  (`pybricks/build.py` writes both pages). Blocks for the light matrix (36
  built-in icons, a picture you draw, text, numbers, single lights,
  orientation), the hub's light, speaker, buttons, tilt and yaw, the colour,
  distance and force sensors, and motors on ports A to F. SPIKE Prime hubs
  work too (the hub block has a dropdown).
- **Technic Hub: a card after the EV3 and its own page.** The hub drawn
  from a photo (light grey, green button, light strip, four mounting tabs),
  opening `technic-blocks.html`: the Powered Up editor for `TechnicHub`,
  ports A to D, the same sensors (SPIKE, BOOST, WeDo 2.0), light, tilt and
  yaw, Remote Control and the same Bluetooth download, without sound blocks
  and with only `print` in Display (it has no light matrix or speaker).
- **About: the author's two links open their pages.** They were labels.
- **SPIKE Prime: a card and its own page.** The same hub drawing with
  yellow port housings, opening `spike-blocks.html`: the Robot Inventor
  editor set up for `PrimeHub` (the two hubs run the same Pybricks and share
  every block, so projects move between the two pages).
- **EV3 or NXT on every sensor block** of the EV3 page, the way Pybricks
  Code splits "EV3 sensors" and "NXT sensors": "EV3 touch sensor", "NXT
  colour or light sensor", and so on, in Setup and in Sensors, each block
  listing only its own family's sensors. Blocks that read both got an NXT
  twin with the same code; an older project with an NXT sensor on a shared
  block is moved onto the twin as it loads.
- **The family on every sensor block** of the Robot Inventor and SPIKE Prime
  pages too: the kit's own sensors ("Inventor colour sensor" / "SPIKE colour
  sensor", the distance sensor; the force sensor is "SPIKE force sensor"),
  "BOOST colour and distance sensor" and "WeDo tilt / infrared sensor", in
  Setup and in Sensors (split into the kit's sensors, BOOST sensor and WeDo
  2.0 sensors). The colour blocks got a BOOST twin; older projects with a
  BOOST sensor on them are moved onto it as they load.
- **EV3: the infrared beacon and remote, and the NXT temperature sensor.**
  "infrared sensor sees the beacon on channel N?", "beacon channel N
  distance % / angle °" and "remote channel N button … pressed?"
  (`InfraredSensor.beacon` / `buttons`), and the NXT temperature sensor in °C
  (`nxtdevices.TemperatureSensor`). With them the EV3 page has every sensor
  Pybricks Code lists for the EV3 and the NXT.
- **BOOST and WeDo 2.0 sensors** on the Robot Inventor and SPIKE Prime
  pages, like Pybricks' own "Powered Up sensors": the colour and distance
  sensor (`ColorDistanceSensor`: colour, reflection, ambient, hue, distance
  %, its light), the tilt sensor (`TiltSensor`: pitch, roll) and the infrared
  motion sensor (`InfraredSensor`: distance %, reflection %, objects
  counted), from the pybricks-api signatures.
- **Remote Control category** (Robot Inventor): the Xbox controller
  (`iodevices.XboxController`: sticks, buttons, triggers, rumble) and the
  LEGO Powered Up remote (`pupdevices.Remote`: buttons, light). Both are
  declared for you, with a comment on how to pair them.
- **Run on hub over Bluetooth.** The Robot Inventor editor compiles the
  program with Pybricks' mpy-cross (WebAssembly, vendored and inlined) and
  sends it with the Pybricks Bluetooth protocol, as code.pybricks.com does;
  the hub's output shows in the page. Tested against a pretend hub in
  `pybricks/test/gen_inventor.py`, not yet on a real hub.

- **Run on EV3, over USB or Bluetooth.** The EV3 editor opens in Chrome or
  Chromium and sends the program to an EV3 with Pybricks 4 (installed from
  code.pybricks.com or beta.pybricks.com): Web Serial, the same COBS-framed
  Pybricks profile on the USB cable and on Bluetooth Classic. The page's
  COBS is tested against the firmware's own `cobs.c`, and the download
  against a pretend EV3 (`pybricks/test/run_on_ev3.py`), and it works on a
  real EV3. Copy Python stays for the microSD Pybricks; Run on EV3 refuses the
  two things Pybricks 4 lacks (built-in pictures, Bluetooth mailboxes).
  On every brick (EV3, Robot Inventor, SPIKE Prime) the program is stored
  under the project's name (from Save as or Open), as Pybricks Code names it
  after the file; "main" until it has one.
  The EV3 page has a **USB** and a **Bluetooth** button, each listing only
  that kind of connection.

- **Credits to Pybricks** in the README, the editors' README and a new
  "Thank you" card in About, which also lists the Pybricks editors, links
  and licences: what comes from Pybricks, what BrickCode made, and that the
  firmware is installed with Pybricks' own tools, never by BrickCode.

### Fixed

- The example programs of the Pybricks editors no longer draw one stack on
  top of another.
- The Pybricks block editors showed broken images where the zoom buttons and
  the bin go: the sprite was never put in the page.
- `PKGBUILD` did not list `bricks.inc`, which the program includes.

## 2.4.0 — 2026-11-06

### Added

- **Bluetooth blocks to make two bricks talk, numbers only.**
  - EV3 (Pybricks): a Bluetooth category with "wait for the other EV3 to
    connect" (server), "connect to the EV3 named" (client), "send number on
    channel" , "last number received on channel" and "wait for a new number
    on channel" (`pybricks.messaging` mailboxes). The generator adds a warning
    when sending is used before either connect block.
  - NXT (NXC): a Bluetooth category with "this NXT is the leader / follower",
    "Bluetooth connected?", "send number on channel" and "last number received
    on channel" (`SendRemoteNumber` / `SendResponseNumber` / `ReceiveRemoteNumber`
    behind a small helper). The leader makes the connection from the NXT's own
    Bluetooth menu. Compiled with nbc (`nxt_bt`) and run against the Pybricks
    stubs, but not tried on two real bricks yet.

- **NXT colour, light and sound blocks.** "set sensor as" gains "colour, sees
  colours" (`SetSensorColorFull`) and "colour, as a light sensor"
  (`SetSensorColorRed`). New blocks: "sensor N sees [colour] ?", "light sensor
  N level %" and "sound sensor N loudness %". Compiled with nbc in the new
  test `nxt_sensors`; not tried on a real NXT yet.
- **EV3: "colour sensor amount of red/green/blue %"** (`rgb()`), for the EV3
  and the NXT colour sensor. The EV3 already had colour, reflection, ambient
  light and sound loudness.

- **IR Messages in the RCX block editor.** A new category after Sound with
  four blocks: "set IR transmitter power to low/high" (`SetTxPower`), "send IR
  message" (`SendMessage`, 42 by default), "clear last received IR message"
  (`ClearMessage`) and the round "receive IR message" (`Message()`), which
  fits in comparisons and in "wait until". The generated NQC compiles for RCX,
  RCX 2 and Scout (new test `ir`); it has not been tried on a real brick. The
  NXT editor does not get them: the NXT has no IR.
- **Pictures and drawing in the NXT block editor.** Display gets **show … on
  the screen** with the same 25 pictures as the EV3 editor (faces, hearts,
  ZZZ, speech bubble, thumbs, cross, check, question mark, stop sign, teeth,
  arrows), redrawn for the NXT's 100 × 64 screen, and **dot**, **line**,
  **box** and **circle** blocks (`PointOut`, `LineOut`, `RectOut`,
  `CircleOut`; the box and circle can be filled). x and y are counted from
  the top left, as in the EV3 editor; the NXT counts y from the bottom, so
  the code turns every y into `63 - y`. The standard firmware cannot fill a
  shape and ignores `DRAW_OPT_CLEAR_PIXELS` (white), so each picture is painted
  in the editor and only its black pixels are written, as one `LineOut` per run
  along a row. Each picture is a small function written above `task main`, and every one is compiled with `nbc` and checked pixel by
  pixel in the tests. A program that only draws needs a final **wait**.
- **Open, Save and Save as… are buttons in the header** of the NQC/NXC block
  editor, beside Example and Clear, the way the EV3 editor has them, instead
  of a File menu. Same shortcuts (Ctrl/Cmd+S, Shift+S, O). Clear now also
  forgets the file it came from, so a later Save cannot overwrite it with an
  empty program. *New project* is gone from the menu; Ctrl/Cmd+N still works.
- **A block editor for the EV3**, in `pybricks/`. It writes Pybricks Python:
  nothing is compiled or sent from the app, you copy the code and paste it
  into Pybricks. It opens from a fourth card on the dashboard, or from
  **File → Pybricks block editor (EV3)…**.
  - **Devices are set up once, by name,** the way Pybricks' own editor does
    it: a **set up** block names the brick, each motor and sensor with its
    port, and a drive base, and every other block picks one from a list of
    those names. The output reads like a program written by hand
    (`arm1 = Motor(Port.B)`, `arm1.run_angle(...)`), not `motor_b`.
    Renaming a device carries every block that uses it.
  - EV3 sensors (touch, colour, gyro, ultrasonic, infrared) and NXT sensors
    (touch, light, colour, sound, ultrasonic). The NXT classes are imported
    as `NXTTouchSensor` and so on, because three of them share a name with an
    EV3 class and both can sit in one program.
  - A block pointing at a missing device, two devices on one port or two with
    one name get a warning triangle, and the file says so in an `# ERROR:`
    line at the top.
  - Same palette, category order and look as the NQC/NXC editor. It shares
    that editor's copy of Blockly rather than carrying a second one.
  - **Motors and Movement work like the NXT editor**, with no Set up for
    them. A motor block has a port, A to D, and the program declares the
    motor itself; the speed is in per cent and the amount in seconds,
    degrees or rotations: `motor A run for 1 seconds at 75 % speed`,
    `start motor A at 75 % speed`, `stop motor A brake`, `stop all motors`,
    `reset motor A degrees counted`, `reset all motors`. Movement is the
    two-wheel robot: `set movement motors to B+C` (B+C when left out),
    `set movement speed to 50 %` (50 % when left out), `move forward for 1
    seconds`, `turn right for 90 degrees`, `start moving` and `stop moving`,
    with `tank` below. The speed is set once and the blocks use it, as in the
    RCX and NXT editors; the program keeps it in `move_speed`. The wheel size
    and axle track are not asked for: the Python assumes the EV3 kit (56 mm
    wheels, 114 mm apart) and says so in a comment. 100 % is 1000 °/s for a motor, 500 mm/s for the
    robot and 300 °/s for a turn. Degrees and rotations of the robot come
    from the 56 mm wheel. A number typed in is calculated in the Python
    (`run_time(750, 1000)`); a variable stays an expression.
  - **Display and Light & Sound** are separate categories. Light & Sound has
    the brick light, beep, play notes and volume. Display gains **dot at x y** (`draw_pixel()`) and, under
    "Terminal", **print in the terminal** (`print()`, which goes to the
    computer's terminal and not to the EV3 screen).
  - **Pictures on the EV3 screen.** Display starts with **show image**, a
    dropdown of the EV3's built-in pictures (eyes neutral, angry, sleepy,
    evil, dizzy, crazy, winking, looking up/down/left/right; thumbs up/down,
    warning, question mark, stop, arrows…), written as
    `ev3.screen.load_image(ImageFile.ANGRY)` with
    `from pybricks.media.ev3dev import ImageFile`. Names taken from
    pybricks.com/ev3-micropython/media.html. Below it, **show … on the
    screen** draws a happy, sad or serious face, eyes open or closed, or an
    arrow in the four directions, a smiling, winking or unsure face, a big
    or small heart, sleeping ZZZ, a speech bubble, thumbs up and down, a cross,
    a check mark, a question mark, a stop sign and mouths with teeth or
    fangs, with plain `draw_*` calls in a small
    function written above the program. A program that only draws needs a
    final **wait**, because the screen goes back to normal when it ends.
  - **Save as… and Open.** Save as… writes the blocks to a `.pybricks`
    project, or the Python to a `.py` file; Open reads a project back, so a
    program can be kept and edited later. Ctrl/Cmd+S and Ctrl/Cmd+O work too.
    Chrome and Edge show their own Save dialog with a folder; Safari and
    Firefox get a small dialog for the name and kind, and download the file.
  - **Movement works like the RCX and NXT editors: `set movement motors to
    B+C` (A+D, A+B, C+D too) is back at the top of Movement and the drive
    base is gone from Set up.** The first letter is the left wheel; the
    program writes the two motors and `robot = DriveBase(...)` for you
    (B+C when the block is left out). Dropping a Movement block no longer
    touches Set up. A drive base saved in an older project still loads and is
    still the robot the movement blocks drive. The example uses the block.
  - **wait is in seconds.** The Control block reads `wait 1 seconds` (a
    decimal like 0.5 works) and writes `wait(1000)`, since Pybricks counts in
    milliseconds. The old `wait … ms` block is still read from saved
    programs, it is just not in the palette any more.
  - **Set up can still declare the devices, as in Pybricks' own editor**:
    `motor named … on port A with forward clockwise ↻` (or counterclockwise
    ↺), `drive base named … left motor … right motor …` (not in the palette any
    more, programs that have it still run). A motor block
    on a port Set up already has uses that motor; the movement blocks drive
    the drive base declared in Set up when there is one, and otherwise the
    robot from `set movement motors`. The car blocks (`car named …`,
    `drive at power`, `steer by`) are not in the palette: programs saved with
    them still load and run.

### Fixed
-- **Docs say what BLOCKS does now.** README and the user guide (English and Spanish)
  describe the BLOCKS menu in the bottom bar.
- **About screen cut off on a short window.** The three columns now sit in
  a scrolled window, so the author card (the "JB" one) is reachable however
  small the window is. The documentation rows wrap their text so the middle
  column can narrow.
- **BLOCKS in the bottom bar asks which editor.** It used to open the editor
  for the current mode, so the EV3 one was out of reach from there. It now
  opens a text bubble, the same style as the File menu, above the button: RCX /
  Scout (NQC blocks), NXT (NXC blocks), EV3 (Pybricks blocks). The File menu
  and the sidebar button still open the editor for the current mode.
 **The NXT's Blocks button opened the RCX editor on macOS.** The app told
  the page which language to start in with a `#nxc` after the file name, and
  macOS `open` throws that away. The editor now ships one page per brick
  family, `brickcode-blocks-rcx.html` and `brickcode-blocks-nxt.html`, each
  pinned to its language with the switch hidden, and the app opens the one
  that matches by file name. `build.py` writes both; an install without them
  falls back to the shared page and the fragment.
- **Run from the source tree, the app could not open the block editor.** It
  found the page by a relative path, and a `file://` address has to be
  absolute, so the click only logged an error. Installed copies were never
  affected.
- **The four bricks on the dashboard were not the same size.** Each drawing
  was fitted to the card by its own box, so the EV3 (tall and narrow) came
  out biggest and the NXT smallest. All four are now scaled to the same
  height, whatever the shape of the card, and the widths stay natural. The
  cards were also different widths (the EV3 footer line is the longest), and
  the drawing grows with the card, so the row is now homogeneous.
- The dashboard cards use blended gradients of four or five colours, with
  colours taken from the Robot Inventor home screen in the same order:
  violet to wine (RCX), teal-grey to magenta (Scout), teal to deep purple
  (NXT) and teal to indigo to violet (EV3).

### Changed
- The dashboard screenshot in the README was stale; it is regenerated, with the
  current RCX and the new card.
- **EV3: the brick button block now reads "is the [centre] button pressed?"
  and sits at the top of Sensors,** like the NXT one. Same block underneath,
  so saved projects keep working.
- **`set movement motors` is the first block of Movement in the RCX, NXT and EV3
  editors,** so the robot is chosen before it is moved.

## 2.3.3 — 2026-11-02

### Fixed
- **`linux/install-arch.sh` could not build the app.** It compiled without
  fontconfig, so linking died on `undefined reference to
  FcConfigAppFontAddFile` — and it died at step 4 of 5, after spending
  minutes building nqc and nbc. It also never installed the block editor or
  the Orbitron font, and never passed `-DBLOCKS_DIR`, so even a binary that
  had linked would not have found the editor. Reported from Omarchy.
- The three Linux installers each carried their own copy of everything after
  the package step — about 55 identical lines, three times over. Arch was
  simply the copy nobody updated when fontconfig and the block editor were
  added. Those steps live in `linux/_build.sh` now, sourced by all three, so
  the next fix lands everywhere at once. Verified by running the Debian one
  end to end on Ubuntu 24.04 after the change: nqc, nbc, the app, the editor
  and the font all install, and both compilers produce working output.

## 2.3.2 — 2026-11-02

### Fixed
- **The Links in About were unreadable.** 2.3.1 stopped them wrapping into
  ragged lines by cutting them with an ellipsis instead, but the column only
  gives an address about 190px beside its label: every github row came out as
  the same `github.com/JimBolano…`, so Repository and Issues read identically.
  The address now sits under its own label, with the full width, and the two
  github rows drop the `github.com/JimBolanos/` that was eating it. Hovering
  still shows the real address.
- **`linux/install-debian.sh` failed at the first step on Debian, Ubuntu and
  Mint.** It asked apt for `libfontconfig-1-dev`, which is not a package —
  the name is `libfontconfig-dev` — so `apt` stopped with "Unable to locate
  package" and nothing was installed. Nobody on that family of distributions
  could have used the script. The README repeated the same wrong name in its
  manual steps.

### Added
- **Install instructions that assume nothing**, for macOS and for Debian,
  Ubuntu and Mint: numbered steps from opening a terminal to opening the app,
  one block per step. They used to start at `bash macos/install-mac.sh`,
  which is no use to someone who has not got the code yet or does not have
  Homebrew.
- `update-mac.sh` run outside a clone said only "Not a git clone" and
  stopped. Most people arrive from a release zip, where there is nothing to
  pull, so it now points at `install-mac.sh`.

### Changed
- The Linux instructions said `cd brickcode-studio/brickcode-studio` after
  cloning, a path that stopped existing when the repository was renamed.
- `install-debian.sh` was marked "not tested yet". It has now been run end to
  end on Ubuntu 24.04: nqc 3.2 and nbc 1.2.1 both build, and both produce
  working output. No brick was attached, so the tower is still untested there.
- The README's "What's new in 2.3.0" heading needed editing every release to
  stay true, and had already stopped being true. It is "What's new" now, with
  a pointer to this file for the full history. The About screenshot beside it
  still showed 2.3.0 and the repository's old name.

## 2.3.1 — 2026-11-02

### Fixed
- **The Links column in About came out ragged.** Those labels wrapped, so a
  long address broke into three lines and pushed the rows under it out of
  line. They are cut with an ellipsis on one line now, with the whole address
  on hover.
- **Every link pointed at the repo's old name.** GitHub redirects it, so
  nothing looked broken — but that redirect stops working the moment a repo
  called `brickcode-studio` exists on the account again, and then the links
  go somewhere wrong instead of failing loudly.

### Added
- `blocks/pin.py` and `blocks/test/`. The script that builds the Windows
  edition's copy of the editor, and the suite that compiles everything the
  generator writes, both lived outside the repo — so neither edition could be
  rebuilt from what was committed anywhere. `blocks/test/run_all.py` runs the
  twelve tests that assert something.
- `CLAUDE.md`, with the handful of traps that have each already cost a
  rebuild.

## 2.3.0 — 2026-11-02

Two lines of work landed together: the NXT Screen, and a new front end with a
visual block editor.

### Added
- **Dashboard.** The app opens on the three bricks it can program. Picking one
  sets the language and the target in a single click; they used to be two
  separate controls in two different places.
- **Visual block editor** (`BLOCKS` in the bottom bar, or the button in the
  drawer). One self-contained offline page that writes NQC or NXC, with the
  MINDSTORMS palette, Save as, and the language fixed by the host when it can
  only compile one of the two.
- **Programs keep their blocks.** Saving from the block editor writes the
  workspace into the file as a trailing C comment, so the program opens back
  into blocks. Measured: `nqc` and `nbc` produce byte-identical output with and
  without it.
- **NXT Screen.** The NXT display shown live over USB, drawn as the brick, with
  clickable buttons and keyboard keys to walk its menus.
- **VLL panel.** The Scout sends VLL codes to a Micro Scout.
- **Bottom navigation**: HOME, CODE, BLOCKS, ABOUT.
- **ABOUT screen** with what the app uses, the documentation, the links and the
  author — all of it opening the guide installed beside the app, so it works
  with no network.

### Changed
- The window is painted in the MINDSTORMS Robot Inventor palette, sampled colour
  by colour. First run opens dark; Light stays one click away in Settings and
  keeps its own palette.
- The wordmark is set in Orbitron, which ships with the app under the SIL OFL.
- `make install` now also installs the block editor, the font and the user guide.

### Fixed
- The chosen language in the NQC/NXC switch was filled with a colour darker than
  the track behind it, so the selection read as a hole rather than a highlight.
- `PREFIX` is compiled into the binary, so `make && make install PREFIX=elsewhere`
  used to install a binary that looked for its data under the old prefix and
  silently found none. Changing `PREFIX` now forces the rebuild.
- `bricks.inc` was missing from the Makefile prerequisites, so editing the brick
  art did not trigger a rebuild.

## 2.1.1 and earlier

See the git history and the release tags.
