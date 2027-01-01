# BrickCode Studio

A native GTK4 + C editor that brings classic robot bricks back to life, in one window:

- **NQC** for the RCX, the Scout and the Spybot (Spybotics), compiled and sent by `nqc`
- **NXC** for the NXT (compiled by `nbc`; the app uploads and starts the program over USB with libusb)
- **Pybricks Python** for the EV3, the BOOST Move Hub, the SPIKE Essential hub, the Technic Hub, the SPIKE Prime hub, the Robot Inventor hub and the City Hub, written by block editors that also send the program to the brick, over USB or Bluetooth (on bricks running the [Pybricks](https://pybricks.com) firmware — see [Built on Pybricks](#built-on-pybricks))
- **Blocks** for the WeDo 2.0 hub, run from the computer over Bluetooth (the hub keeps its LEGO firmware) — see [WeDo 2.0 block editor](#wedo-20-block-editor)
- **Beta:** blocks for the [Technic Move Hub](#move-hub-blocks-beta) and a control panel for the [DUPLO train 10874](#duplo-train-control-beta), both over Bluetooth. Not tried on real hardware yet

Write a program, press **F5**, and it compiles, downloads and runs on the brick —
or drag blocks instead of typing, and the editor writes the NQC, NXC or Pybricks
Python for you.
Works on **Linux** (Omarchy theme followed live) and **macOS on Apple Silicon**, with no vendor driver.
The interface is available in **English and Spanish** (**EN / ES** on the dashboard, or **Language** in the settings).

Pick the brick on the dashboard and the editor opens set up for it — language,
target and tools in one click.

![Dashboard: pick the brick you are programming](docs/screenshot-dashboard-en.png)

![NQC mode, RCX](docs/screenshot-nqc-en.png)
![NXC mode, NXT](docs/screenshot-nxc-en.png)
![Settings](docs/screenshot-settings-en.png)
![About](docs/screenshot-about-en.png)

The block editor, writing NQC for the RCX and NXC for the NXT:

![Block editor, NQC for the RCX and Scout](docs/screenshot-blocks-nqc-en.png)
![Block editor, NXC for the NXT](docs/screenshot-blocks-nxc-en.png)

The Spybot has a block editor of its own, with its two motors, its lights and
animations, its sounds and its two sensors:

![Block editor for the Spybot](docs/screenshot-blocks-spy-en.png)

And more for Pybricks — the EV3, the BOOST Move Hub, the SPIKE Essential hub,
the Technic Hub, the SPIKE Prime hub and the Robot Inventor hub — which write Pybricks Python and send it to the brick
themselves. Devices
are named once in a **set up** block, the way Pybricks does it, and every
other block picks one by name:

![Pybricks block editor for the EV3](docs/screenshot-blocks-pybricks-en.png)

**Third-party sensors and controllers (in beta, not tried with the real
devices yet):** HiTechnic and mindsensors on the
[NXT](blocks/README.md#hitechnic-blocks-nxt) and the
[EV3](pybricks/README.md#hitechnic-and-mindsensors-ev3-page), and mindsensors'
[SPIKE devices](pybricks/README.md#mindsensors-on-spike-prime-and-robot-inventor)
on the SPIKE Prime and Robot Inventor hubs.

Step by step guides for the mindsensors blocks, one example per device:
[EV3](docs/guides/mindsensors-ev3-en.pdf) ([español](docs/guides/mindsensors-ev3-es.pdf)),
[NXT](docs/guides/mindsensors-nxt-en.pdf) ([español](docs/guides/mindsensors-nxt-es.pdf)),
[SPIKE and Robot Inventor](docs/guides/mindsensors-spike-en.pdf) ([español](docs/guides/mindsensors-spike-es.pdf)).

<p>
<img src="docs/screenshot-sensors-nxt-en.png" width="32%" alt="mindsensors blocks for the NXT">
<img src="docs/screenshot-sensors-ev3-en.png" width="32%" alt="mindsensors blocks for the EV3">
<img src="docs/screenshot-sensors-spike-en.png" width="32%" alt="mindsensors blocks for the SPIKE Prime hub">
</p>

<p>
<img src="docs/screenshot-blocks-inventor-en.png" width="49%" alt="Pybricks block editor for the Robot Inventor hub">
<img src="docs/screenshot-blocks-spike-en.png" width="49%" alt="Pybricks block editor for the SPIKE Prime hub">
</p>
<p>
<img src="docs/screenshot-blocks-technic-en.png" width="49%" alt="Pybricks block editor for the Technic Hub">
<img src="docs/screenshot-blocks-boost-en.png" width="49%" alt="Pybricks block editor for the BOOST Move Hub">
</p>
<p>
<img src="docs/screenshot-blocks-essential-en.png" width="49%" alt="Pybricks block editor for the SPIKE Essential hub">
<img src="docs/screenshot-blocks-city-en.png" width="49%" alt="Pybricks block editor for the City Hub">
</p>

**Watch** shows what is on each port, live, with the ports where they are on the
brick: the RCX and the NXT from the app, the hubs and the WeDo 2.0 from their
block editors. It has been tried with real bricks: on Windows the NXT, the
RCX, the WeDo 2.0 and the Pybricks editors, and NXT Watch also on a Mac. The
pictures use simulated bricks.

<p>
<img src="docs/screenshot-watch-nxt-en.png" width="56%" alt="Watch on the NXT">
<img src="docs/screenshot-watch-rcx-en.png" width="43%" alt="Watch on the RCX">
</p>
<p>
<img src="docs/screenshot-watch-hub-en.png" width="69%" alt="Watch on the SPIKE Prime hub">
<img src="docs/screenshot-watch-wedo-en.png" width="29%" alt="Watch on the WeDo 2.0">
</p>

<p>
<img src="docs/screenshot-firmware-en.png" width="48%" alt="Firmware sheet">
<img src="docs/screenshot-remote-en.png" width="20%" alt="Remote">
</p>
<p>
<img src="docs/screenshot-vll-en.png" width="30%" alt="VLL">
<img src="docs/screenshot-nxt-screen-en.png" width="30%" alt="NXT Screen">
</p>

Full guide: [English](docs/USER_GUIDE.en.md) · [Español](docs/USER_GUIDE.es.md)

## What's new

The headlines of 2.12, 2.11, 2.10, 2.9, 2.8 and 2.6, and of the 2.3, 2.4 and 2.5 lines before it. Every
release, down to the small fixes, is in [CHANGELOG.md](CHANGELOG.md).

**2.12.0 — Watch.** See the sensors and motors live, with the ports where they are
on the brick: the RCX and the NXT from the app, the hubs, the EV3 and the WeDo 2.0
from their block editors. New drawings of the RCX and the NXT. Tried with real
bricks on Windows (not every hub) and, for the NXT, on a Mac.

**2.11.0 — WeDo 2.0 and City Hub.** Two more cards, twelve on the dashboard.
The **WeDo 2.0** block editor drives the hub from the computer over Bluetooth
(the hub keeps its LEGO firmware). The **City Hub** has a Pybricks block editor.
On a real WeDo 2.0 hub the force sensor, the train motor, the SPIKE medium motor
and save / open worked; the City Hub has not been tried with a real one yet.

**2.10.1 — fix:** changing between the RCX and the NXT no longer leaves the file of the other language open. And the [Windows edition](https://github.com/JimBolanos/brickcode-studio-win11#windows-on-arm) now works with the USB tower and the NXT on **Windows on ARM**.

**2.10.0 — Datalog in the console bar.** With the RCX chosen, **Datalog**, next to
**Clear**, reads the data log, and **Save CSV…** and **Save text…** appear beside
it. It is still in the tools too.

**2.9.0 — tabs, and the datalog as text.** Each program gets its own tab, and the
tabs with a file come back next time. **Save text…** writes the datalog in the
format of `nqc -datalog_full` and BricxCC, next to **Save CSV…**.

**2.8.0 — a new code screen.** The editor now fills the window, in the style of
the dashboard: **Run**, **Stop** and **Download** at the bottom, three round
buttons over the editor for the brick status, the tools and the settings, and the
console open underneath. The house goes back to the dashboard. The tool windows
and the block editors wear the same style, and **NXT Screen** uses the
dashboard's NXT. On macOS the Orbitron lettering now shows.

**2.7.0 — bring the NXT's files to the computer.** **NXT datalog** saves the
`.csv` your program recorded, and **Save to computer…** in the NXT Explorer
saves any file. See [the user guide](docs/USER_GUIDE.en.md#nxt-data-logging).
Tried with a simulated NXT, not yet with a real one.

**2.6.3 — newer Blockly.** The block editors now use Blockly 13.5.1.

**2.6.2 — My Blocks with inputs work again.** In every block editor, a My Block
with inputs now declares them, and in the Pybricks editors it can change a
variable of the program.

**2.6.1 — save the RCX datalog.** After **Datalog**, **Save datalog…** writes
what the RCX recorded to a CSV file for any spreadsheet. See
[the user guide](docs/USER_GUIDE.en.md#the-datalog-record-readings-and-save-them).
Suggested by Owen (Captainowie) on Eurobricks; tried with a simulated tower,
not yet with a real RCX.

**2.6 — the Spybot and the SPIKE Essential hub, ten bricks on the dashboard.**

- **Spybot (Spybotics)**: a card on the dashboard that opens the code editor
  on the `Spy` target with a starter program, and a block editor of its own:
  motors and movement, the front lights and their animations, the rear light,
  the sounds, the touch and light sensors and the timer. Every block compiles
  with `nqc -TSpy`; it has not been tried on a real Spybot yet.
- **SPIKE Essential hub**: a card and its own Pybricks editor for
  `EssentialHub`: motors and sensors on ports A and B, the 3×3 colour light
  matrix, the hub's light and tilt, and Remote Control. Tested against a
  simulated hub; not yet on a real one.
- The dashboard is **two rows of five**, and every block editor now opens in
  **Chrome or Chromium**.
- The **Spanish** interface now covers the whole app, dashboard and About
  included, and an **EN / ES** switch in the corner of the dashboard changes
  language in one click. (The block editors are in English.)
- The app **tells you when there is a newer version**: a notice on the
  dashboard and a **Check for updates** button in About. It only opens the
  download page; nothing is installed by itself.
- Fixed: the SCOUT card selected the Spybot compiler target.

**2.5 — programs go to the EV3, the BOOST Move Hub, the Technic Hub, the SPIKE Prime hub and the Robot Inventor hub by themselves.**
The Pybricks block editors open in Chrome or Chromium and send the
program straight to a brick running the Pybricks firmware:

- **EV3** (Pybricks 4): **USB** cable or **Bluetooth**, one button each.
  Tested on a real EV3.
- **Robot Inventor hub** and **SPIKE Prime hub**: **Bluetooth**. Two cards on
  the dashboard, the hub drawn from a photo (teal sides for
  the Robot Inventor, yellow for the SPIKE Prime), open a new editor with
  blocks for the 5 × 5 lights (built-in icons, or a picture you draw), the
  hub's buttons, tilt and yaw, the colour, distance and force sensors (and
  the BOOST and WeDo 2.0 sensors), and a
  **Remote Control** category for the **Xbox controller** and the **LEGO
  Powered Up remote**. The two hubs run the same Pybricks, so they share
  every block; the SPIKE Prime page starts on `PrimeHub`. Tested against a
  simulated hub; a test on a real hub is next.
- **Technic Hub**: **Bluetooth**, the same way. A card on the dashboard, drawn
  from a photo of the hub, opens a page with the same Powered Up blocks —
  motors on A to D, the SPIKE, BOOST and WeDo 2.0 sensors, the hub's light
  and tilt, Remote Control — and no Display or sound blocks, because the
  Technic Hub has no light matrix or speaker (Display keeps only `print`).
  Tested against a simulated hub.
- **BOOST Move Hub**: **Bluetooth**, the same way. Its card opens the second
  row of the dashboard, which is now two rows of four (RCX, Scout, NXT, EV3
  on top; BOOST, Technic, SPIKE, Inventor below). Its page has the Technic
  Hub's blocks with the hub's two built-in motors on A and B, so the
  **Movement** blocks drive it as they are; external motors and sensors go
  on C and D. The Move Hub's Pybricks is the smallest one: whole numbers
  only (÷ drops the remainder, and a decimal left in a block is an error
  before it reaches the hub), no Xbox controller (the Powered Up remote
  works) and no yaw angle. Tested against a simulated hub.

The program is compiled in the page by Pybricks' own **mpy-cross** and sent
with the **Pybricks protocol**, the way Pybricks Code does it; what it prints
shows under the code, and it is stored on the brick under the project's name.
All of that is Pybricks' work, credited below in
[Built on Pybricks](#built-on-pybricks). The firmware itself is installed
with Pybricks' own tools: BrickCode never installs or changes it.

**An EV3 block editor (2.4).** A fourth card on the dashboard opens
[`pybricks`](pybricks), a block editor that writes Pybricks Python for the EV3,
with EV3 and NXT sensors, a drive base and the same palette as the other
editor. In 2.4 it only wrote code to copy and paste; it now sends it too.

**A dashboard.** The app opens on the bricks it can program — twelve cards now, in two rows of six. Picking one
sets the language *and* the target together — until now those were two separate
controls in two different places — and drops you in the editor ready to type.

**A visual block editor.** **BLOCKS** on the dashboard opens a small menu to pick
which one (RCX / Scout NQC, Spybot NQC, NXT NXC, or Pybricks for the EV3, BOOST Move Hub, SPIKE Essential, Technic Hub, SPIKE Prime or Robot Inventor); **Blocks** on the code screen
opens the one for the current mode and target. It opens in Chrome or Chromium. It writes NQC for the
RCX and Scout or NXC for the NXT, with the MINDSTORMS palette, and it works offline. Saved programs carry
their blocks inside a trailing comment, so you can open one again and keep
building where you left off — and both compilers ignore that comment, so the
program you send to the brick is byte for byte the same.

**The MINDSTORMS Robot Inventor look**, sampled colour by colour from the real
thing. The app now opens dark; Light is still one click away in Settings.

**NXT Screen**, the NXT display shown live on the computer over USB, drawn as the
brick, with clickable buttons and keyboard keys.

**A bottom bar**: HOME, CODE, BLOCKS, ABOUT.

## What you need to connect

| Brick | How it connects to the computer |
| --- | --- |
| RCX, Scout, Spybot | **LEGO USB Tower** (infrared). The program is sent through the tower, so the brick must be on, close to the tower and pointing at it. |
| NXT | **USB cable** straight to the computer. No tower needed. |
| EV3 | With the **Pybricks 4** firmware: **USB cable** (the PC port on top) or **Bluetooth** once paired, from the block editor in Chrome or Chromium. With the older microSD Pybricks: copy the Python. |
| BOOST Move Hub, SPIKE Essential hub, Technic Hub, SPIKE Prime hub, Robot Inventor hub | With the **Pybricks** firmware: **Bluetooth**, from the block editor in Chrome or Chromium. |

BrickCode Studio uses the **USB tower**. The older **serial tower** has not been tested yet. The tower is not included with this software; you need the original one that came with the RCX / Robotics Invention System 2.0. Details and permissions per system are in the install sections below.

## Features

- A code screen that fills the window: round buttons for brick status, tools and settings, light and dark look, one program at a time
- Syntax highlighting, error line highlighted in the editor
- Run, Stop and Download in the bottom bar, console below (open from the start)
- Brick status button: shows whether an NXT or an RCX tower is connected
- RCX tools: tower port detection, firmware sheet with a real progress bar, datalog (with export to CSV), IR range, auto-shutoff
- NXT Explorer: files, battery and firmware over USB, and saving any file to the computer
- NXT datalog: save the `.csv` files an NXC program recorded on the NXT
- Watch (RCX) and NXT Watch: the sensors and motors on each port, live; the sensor type is chosen from a list (tried with a real NXT on macOS and Windows, and with a real RCX on Windows)
- Visual block editor (**BLOCKS** on the dashboard, **Blocks** on the code screen, or the ⋮ menu): drag blocks instead of typing, in NQC or NXC, with a separate set of blocks for the Spybot. It opens in Chrome or Chromium (your usual browser if neither is installed), already set to the language of the program. Saved programs carry their blocks inside, so you can open them again and keep building — see [`blocks`](blocks).
- NXT Screen: the NXT display shown live on the computer over USB, drawn as the NXT brick, with clickable buttons (◀ Enter ▶ Exit) and keyboard keys to move through the NXT menus. Tested on macOS (Mac mini M4 with an NXT); still in testing on Linux.
- Remote (RCX): the buttons of the LEGO IR remote (messages, motors A/B/C, programs P1-P5, stop, sound), sent with `nqc`. The motor buttons run the motor while held, like the real remote. The installers patch nqc at build time so it does not wait for a reply the RCX never sends to remote commands (needed for the motor to keep running). Tested on a Mac mini M4 with an RCX 2.0.
- Pybricks block editors for the EV3, the BOOST Move Hub, the SPIKE Essential hub, the Technic Hub, the SPIKE Prime hub and the Robot Inventor hub: build with blocks, then **Run on EV3** / **Run on hub** compiles the program with Pybricks' mpy-cross and sends it over USB or Bluetooth; the brick's output shows under the code. See [`pybricks`](pybricks) and [Built on Pybricks](#built-on-pybricks).
- VLL (Scout): makes a Scout send VLL codes (motor forward / backward, beeps) to a Micro Scout, through the USB tower. Tested on macOS (Mac mini M4); still in testing on Linux.

## Install

| System | Status |
| --- | --- |
| macOS, Apple Silicon | Confirmed on a Mac mini M4 (RCX and NXT). |
| Linux Mint | Tested by COPERNICON (Eurobricks) with the RCX and the USB tower. NXT not tested yet. |
| Fedora | App built and run by COPERNICON. The tower could not be tested there (USB permissions). |
| Ubuntu / Debian | `linux/install-debian.sh` run end to end on Ubuntu 24.04: nqc, nbc and the app all build, and both compilers produce working output. No brick was attached, so the tower is still untested there. |
| Arch / Omarchy | Confirmed with RCX and NXT. |

The Spybot has not been tested on a real one yet (the Scout was tested by COPERNICON), and neither have the SPIKE Essential and City hubs. On the WeDo 2.0 hub only some motors and sensors have been tried: see [`wedo`](wedo). Feedback is welcome.

**VLL** and **NXT Screen** are confirmed on macOS; on Linux they are still in testing.

### macOS (Apple Silicon)

**The quick way:** if the [latest release](https://github.com/JimBolanos/brickcode-studio-apple-linux/releases/latest)
has a `BrickCode-Studio-<version>-arm64.dmg`, download it, open it and drag the
app to Applications: nothing else to install. The app is not signed with an
Apple Developer ID, so macOS asks the first time (**System Settings > Privacy &
Security > Open Anyway**).

**Or build it yourself**, which works with every release:

No drivers, no `sudo`, nothing to buy. It is built from source on your own
Mac, which is five steps in Terminal. Copy each block, paste it, press Return,
and wait for the prompt to come back before the next one.

**1. Open Terminal.** Press ⌘ Space, type `Terminal`, press Return. A window
with a text prompt appears — that is where everything below goes.

**2. Install Apple's developer tools.**

```
xcode-select --install
```

A window pops up: click **Install** and wait. If it says they are already
installed, that is fine, carry on.

**3. Install Homebrew**, which fetches the libraries this needs.

```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

It asks for your Mac password — typing it shows nothing on screen, that is
normal. At the end it may print two `echo` lines and ask you to run them: do
that, they put Homebrew on your path. If Homebrew is already there, skip this.

**4. Download the code.**

```
git clone https://github.com/JimBolanos/brickcode-studio-apple-linux.git
cd brickcode-studio-apple-linux
```

**5. Install it.**

```
bash macos/install-mac.sh
```

This one takes a few minutes the first time — it builds two compilers from
source. It is done when it prints `Done.` and the prompt comes back.

Now open **BrickCode Studio** from your Applications folder, or with ⌘ Space.

**To update later**, two lines:

```
cd brickcode-studio-apple-linux
bash macos/update-mac.sh
```

It builds nqc, nbc and the app into `~/.local/brickcode` and creates `~/Applications/BrickCode Studio.app`.
The RCX needs its firmware once: wrench button → **Firmware…** → pick
`firm0328.lgo` (the installer copies it) → **Install firmware**
(keep the RCX close to the tower and still, about 3-5 minutes).

### Debian, Ubuntu, Linux Mint

One script does all of it. Copy each block into a terminal, press Return, and
wait for the prompt before the next one.

**1. Open a terminal.** Ctrl-Alt-T on most desktops.

**2. Get git**, which is how you fetch the code.

```
sudo apt update && sudo apt install -y git
```

**3. Download the code.**

```
git clone https://github.com/JimBolanos/brickcode-studio-apple-linux.git
cd brickcode-studio-apple-linux
```

**4. Install.**

```
bash linux/install-debian.sh
```

It asks for your password once, for the packages, and near the end asks
whether to install the USB rule for the NXT — answer **y** unless you have no
NXT. The first run takes a few minutes: it builds `nqc` and `nbc` from source,
because neither is packaged with everything this needs.

Then open **BrickCode Studio** from the applications menu.

**To update later:**

```
cd brickcode-studio-apple-linux
git pull
bash linux/install-debian.sh
```

Plug the tower in and, in the app, set **Tower port** to `usb` — the **Detect**
button does it. To check the kernel sees the tower at all, run
`sudo dmesg --follow` while plugging it in: you should see
`registered new interface driver legousbtower`. If you have an NXT, unplug and
replug it after the install so the USB rule applies.

### Linux Fedora

Same shape, with `dnf`:

```
sudo dnf install -y git
git clone https://github.com/JimBolanos/brickcode-studio-apple-linux.git
cd brickcode-studio-apple-linux
bash linux/install-fedora.sh
```

It installs the dependencies, builds nqc, nbc and the app into
`~/.local/brickcode`, and offers the udev rule so the NXT works without root.
Unplug and replug the NXT afterwards.

### Linux, building the app alone

If you already have `nqc` and `nbc` and only want the app:

```
git clone https://github.com/JimBolanos/brickcode-studio-apple-linux.git
cd brickcode-studio-apple-linux/brickcode-studio
make
sudo make install
```

It needs the development packages for GTK4, libusb-1.0 and fontconfig —
`libgtk-4-dev libusb-1.0-0-dev libfontconfig-dev` on Debian and friends,
`gtk4-devel libusb1-devel fontconfig-devel` on Fedora. `make` needs no sudo,
only `make install` does. A good guide to installing NQC on Linux by hand:
https://brickbot.github.io/nqc/PLATFORM-Linux.html

For the RCX tower your user needs access to the device (group `dialout` or `plugdev`, depending on the distro); log out and in after adding it.

### Linux Ubuntu / Debian

Same steps as Linux Mint (Mint is based on Ubuntu). Not tested yet; please report what you find.

### Linux Arch / Omarchy

```
bash linux/install-arch.sh
```
Builds `nqc` (with the Remote patch and the Linux USB tower driver enabled), `nbc` and the app into `~/.local/brickcode`, copies the RCX firmware and offers the udev rule for the NXT. Only the `pacman` packages and the udev rule use `sudo`. Not tested yet on a clean Omarchy install.

Alternative with system packages: `cd nbc-git && makepkg -si`, then `cd ../brickcode-studio && makepkg -si`. The `nqc` from the AUR may not support `-getversion` (the *Test brick* button), so the installer above is recommended.

### Linux, other distros

Install the GTK4, libusb-1.0 and fontconfig development packages, then `cd brickcode-studio && make && sudo make install`.

## Update

When there is a new version the app says so; it never installs anything by itself.
Your programs are your own files and your settings are kept. Close the app first.

**macOS, installed from the DMG:** download the new DMG from
[Releases](https://github.com/JimBolanos/brickcode-studio-apple-linux/releases/latest),
open it, drag **BrickCode Studio** to Applications and choose **Replace**.

**macOS, installed with the script:**

```
cd brickcode-studio-apple-linux
bash macos/update-mac.sh
```

**Linux:** use the script you installed with (`install-debian.sh`,
`install-fedora.sh` or `install-arch.sh`).

```
cd brickcode-studio-apple-linux
git pull
bash linux/install-debian.sh
```

## Uninstall

Your own `.nqc` and `.nxc` programs stay, unless you saved them inside one of the
folders below. The Homebrew or distribution packages the installer added (GTK and
so on) stay too: other programs may use them.

**macOS, installed from the DMG:** drag **BrickCode Studio** to the Trash. To
remove your settings as well:

```sh
rm -rf ~/.config/brickcode-studio
```

**macOS, installed with `macos/install-mac.sh`:**

```sh
rm -rf ~/Applications/"BrickCode Studio.app" ~/.local/brickcode ~/.config/brickcode-studio ~/.cache/brickcode-build
```

**Linux, installed with the Arch, Fedora or Debian installer:** run the
uninstaller. It lists what it removes and asks first.

```sh
bash linux/uninstall-linux.sh
```

**Linux, installed with `sudo make install`:**

```sh
sudo rm -rf /usr/local/bin/brickcode-studio /usr/local/share/brickcode-studio \
    /usr/local/share/applications/brickcode-studio.desktop \
    /usr/local/share/icons/hicolor/*/apps/brickcode-studio.*
rm -rf ~/.config/brickcode-studio
```

## Firmware

The RCX needs a firmware once. `firm0328.lgo` and `firm0309.lgo` are included in the `firmware/` folder of this repo, and the installers copy them to `~/.local/brickcode/share/firmware/`. Descriptions of all firmware files are in the nqc repository:
https://github.com/jverne/nqc/tree/master/firmware

- `firm0328.lgo` is the RCX 2.0 firmware (target **RCX2**, the default). `firm0332.lgo` is the newest LEGO one and also works.
- `firm0309.lgo` is the original RCX 1.0 firmware (target **RCX**).

The target menu in BrickCode Studio shows the matching firmware file next to each name.

## Troubleshooting

Open the tools (wrench button) and use **Test tools** (checks that `nqc` and `nbc` are found) and
**Test brick** / **Test NXT** (asks the brick for its version or battery, so you know the USB link works).

**Firmware fails with `!!!!` and `firmware transfer failed (-3)`.** The `!` marks are nqc retries and `-3` means the RCX did not answer.
Keep the RCX close to the tower and still, check the batteries, unplug and plug the tower again, and retry.
This failed once on a Mac mini M4 with a freshly reset RCX and worked on a later try, so the cause is not fully known.
If it keeps failing, load the firmware once with another tool or computer; BrickCode Studio works with it afterwards.

On Linux the RCX tower port must be `usb` (not `/dev/usb/legousbtower0`); the **Detect** button sets it for you.
If you get a permission error, add your user to the group that owns the tower (`dialout` or `plugdev`, depending on the distro) and log in again.

## Block editor

Prefer dragging blocks to typing? **File → Block editor…** opens
[`blocks/brickcode-blocks.html`](blocks) in Chrome or Chromium (your usual
browser if neither is installed). It is one offline file with the MINDSTORMS
palette, and it writes NQC for the RCX and Scout or NXC for the NXT.

With the target on **Spy**, or from **BLOCKS → Spybot**, it opens the
Spybot's own page instead, with the blocks for what a Spybot has: motor B on
the left and A on the right, the front lights and animations, the rear light,
its sounds, the touch sensor in front and the light sensor at the back.

Press **Save** there and open the file here with **File → Open…**. The
program carries its own blocks in a trailing comment, so opening it back in
the block editor restores exactly what you built. Both compilers ignore that
comment — the compiled program is byte for byte the same with or without it.

## Pybricks block editor (EV3)

The **EV3** card on the dashboard, or **File → Pybricks block editor (EV3)…**,
opens [`pybricks/pybricks-blocks.html`](pybricks) in Chrome or Chromium.

1. Install **Pybricks 4** on the EV3, once, with Pybricks' own installer at
   [code.pybricks.com](https://code.pybricks.com) or
   [beta.pybricks.com](https://beta.pybricks.com). BrickCode does not do this
   step and does not touch the firmware.
2. Press **USB** (cable in the EV3's PC port) or **Bluetooth** (the EV3 paired
   with the computer first) and pick the EV3.
3. **Run on EV3** (or F5): the program is compiled, sent and started, and it
   is stored on the EV3 under the project's name.

Two blocks only exist on the older microSD Pybricks (ev3dev): **show image**
and the **Bluetooth** mailboxes. For that version press **Copy Python** and
save it as `main.py`. See [`pybricks/README.md`](pybricks/README.md).

## Pybricks block editor (SPIKE Essential)

The **ESSENTIAL** card, or **File → Pybricks block editor (SPIKE Essential)…**,
opens [`pybricks/essential-blocks.html`](pybricks) in Chrome or Chromium: the
editor set up for `EssentialHub`. The hub has two ports, **A and B**, for
motors and sensors, so a robot that drives with two motors has no port left
for a sensor. Display holds the **3×3 colour light matrix** of the SPIKE
Essential set (it takes a port) and `print`; the hub has no screen and no
speaker, so there are no sound blocks, and its one button stops the program.
The hub's light, tilt and yaw and Remote Control are there, and
**Connect hub** and **Run on hub** send the program over Bluetooth like the
other hubs. Tested against a simulated hub.

## Pybricks block editor (City Hub)

The **CITY** card, or **File → Pybricks block editor (City Hub)…**, opens
[`pybricks/city-blocks.html`](pybricks) in Chrome or Chromium: the editor set
up for `CityHub`, with ports **A and B**. The motor and movement blocks set a
power, so the Powered Up train motor works too, and movement is timed in
seconds. The angle blocks need a motor with a rotation sensor. The hub has no
screen, speaker or tilt sensor. Tested against a simulated hub, not yet on a
real one.

## WeDo 2.0 block editor

The **WEDO 2.0** card, or **File → WeDo 2.0 block editor…**, opens
[`wedo/wedo-blocks.html`](wedo) in Chrome or Chromium. The WeDo 2.0 hub
cannot run Pybricks, so the program runs in the page, which drives the hub
over Bluetooth: keep the computer near the hub and the page open. **Connect
hub**, then **Run** (F5). See [`wedo/README.md`](wedo/README.md).

## Move Hub blocks (beta)

The **MOVE** card opens [`movehub/movehub-blocks.html`](movehub) in Chrome or
Chromium: blocks for the LEGO Technic Move Hub (42176, 42214, 42239), with a
**Watch** for its three motors and sensors. **Beta:** not run on a real hub yet.
See [`movehub/README.md`](movehub/README.md).

How to drive this hub comes from **Daniele Benedettelli**'s
[TechnicMoveHub](https://github.com/DanieleBenedettelli/TechnicMoveHub).

## DUPLO train control (beta)

The **DUPLO** card opens [`duplo/duplo-control.html`](duplo): speed, stop, sounds,
light and sensors of the DUPLO train 10874. **Beta:** not run on a real train
yet. See [`duplo/README.md`](duplo/README.md).

## Pybricks block editor (BOOST Move Hub)

The **BOOST** card, or **File → Pybricks block editor (BOOST Move Hub)…**,
opens [`pybricks/boost-blocks.html`](pybricks) in Chrome or Chromium: the
Technic Hub's editor set up for `MoveHub`. The hub's two built-in motors are
on ports A and B, so **set movement motors to A+B** (the default) and the
Movement blocks drive a BOOST robot as they are; ports C and D take the
external motors and the SPIKE / Robot Inventor, BOOST and WeDo 2.0 sensors.
Light, tilt, which side is up and the Powered Up remote are there. The Move
Hub's Pybricks leaves out what does not fit its small memory, and the page
follows it: whole numbers only (÷ drops the remainder; a decimal left in a
block is an `# ERROR`), a small built-in generator instead of `urandom` for
the random block, no Xbox controller and no yaw angle. **Connect hub** and
**Run on hub** send the program over Bluetooth like the other hubs.

## Pybricks block editor (Technic Hub)

The **Technic** card, or **File → Pybricks block editor (Technic Hub)…**,
opens [`pybricks/technic-blocks.html`](pybricks) in Chrome or Chromium. It is
the Powered Up editor set up for `TechnicHub`: motors on ports A to D, the
SPIKE / Robot Inventor, BOOST and WeDo 2.0 sensors, the hub's light, tilt and
yaw, and Remote Control (Xbox controller, Powered Up remote). The Technic Hub
has no light matrix and no speaker, so Display holds only `print` and there
are no sound blocks, and its one button stops the program.
**Connect hub** and **Run on hub** send the program over Bluetooth like the
other hubs. The firmware is installed with Pybricks' own tools at
[code.pybricks.com](https://code.pybricks.com), not by BrickCode.

## Pybricks block editor (Robot Inventor, SPIKE Prime)

The **Inventor** card, or **File → Pybricks block editor (Robot Inventor)…**,
opens [`pybricks/inventor-blocks.html`](pybricks) in **Chrome or Chromium**;
the **SPIKE** card, or **File → Pybricks block editor (SPIKE Prime)…**, opens
[`pybricks/spike-blocks.html`](pybricks), the same editor set up for
`PrimeHub`
(the app looks for them; any other browser works for building, not for
sending). It writes Pybricks Python for the LEGO MINDSTORMS Robot Inventor hub
(or a SPIKE Prime hub) with blocks for the 5 × 5 lights, the hub's tilt and
buttons, the colour, distance and force sensors, and a **Remote Control**
category for the Xbox controller and the LEGO Powered Up remote. **Connect
hub** and **Run on hub** compile it with Pybricks' own mpy-cross and send it
over Bluetooth, the way code.pybricks.com does; what the program prints shows
in the page. The hub needs the Pybricks firmware, installed once with
Pybricks' own installer at [code.pybricks.com](https://code.pybricks.com) —
not by BrickCode. On Linux, Web Bluetooth in Chrome is behind
`chrome://flags/#enable-experimental-web-platform-features`. Written and
tested against a simulated hub; the test on a real hub is still to come.

## Built on Pybricks

The EV3, BOOST Move Hub, SPIKE Essential, Technic Hub, SPIKE Prime and Robot Inventor editors would not exist without
**[Pybricks](https://pybricks.com)**, created by **Laurens Valk** and **David
Lechner**, and without everyone in the **Pybricks community** — the
contributors who brought it to the EV3 and NXT, the sponsors who fund it, and
the people who test it, report bugs and answer questions. Thank you. Pybricks
is what keeps the EV3, the NXT and the Powered Up hubs alive and programmable
today; BrickCode only adds a door to it.

**The firmware is Pybricks', and so is installing it.** BrickCode Studio does
not install, change or distribute the Pybricks firmware. You install it on the
brick yourself, with Pybricks' own tools at
[code.pybricks.com](https://code.pybricks.com) or
[beta.pybricks.com](https://beta.pybricks.com). BrickCode only talks to a
brick that already runs it.

**What we use from Pybricks** (all MIT licence, © The Pybricks Authors):

| What | From | How |
| --- | --- | --- |
| The Pybricks firmware | [pybricks-micropython](https://github.com/pybricks/pybricks-micropython) | Runs on the brick. Installed by you, with Pybricks' tools. |
| The Pybricks protocol: the Bluetooth LE service, and the serial profile (COBS framing) for USB and Bluetooth Classic | pybricks-micropython (`lib/pbio`), [pybricks-code](https://github.com/pybricks/pybricks-code) | Read from their source and written again in our pages, to send programs the way Pybricks Code does. |
| **mpy-cross**, compiled to WebAssembly | [`@pybricks/mpy-cross-v6`](https://www.npmjs.com/package/@pybricks/mpy-cross-v6) | Inlined unchanged in the pages, with its licence, in [`pybricks/vendor/mpy-cross`](pybricks/vendor/mpy-cross). |
| The Python API: every class and method the blocks write | [pybricks-api](https://github.com/pybricks/pybricks-api) | The blocks' signatures, icons and parameters follow it. |
| `cobs.c` | pybricks-micropython | Copied, with its licence header, into the tests only, so our COBS is checked against the firmware's. |

**What we made:** the block editors and the Python they write, the
**Remote Control** blocks, the code in the pages that connects and sends the
program (Web Bluetooth and Web Serial), the dashboard cards and drawings, the
opening in Chrome or Chromium, and the tests (stub modules, a simulated hub
and a simulated EV3).

BrickCode Studio is an independent project, not affiliated with or endorsed
by Pybricks. If you enjoy programming your bricks with it, please consider
[supporting Pybricks](https://pybricks.com).

## Examples

See the [`examples`](examples) folder: `forward_and_back.nqc`, `counter_to_display.nqc`, `button_to_light.nqc` (RCX) and `scout_button_light.nqc` (Scout); `forward_and_back.nxc` and `touch_sensor_motor.nxc` (NXT). Thanks to Copernicon for the touch-sensor and Scout examples.

## Español

BrickCode Studio es un editor nativo para programar ladrillos clásicos: **NQC** (RCX, Scout, Spybot), **NXC** (NXT) y **Python de Pybricks** con bloques para el **EV3** y los hubs **BOOST**, **SPIKE Essential**, **Technic**, **SPIKE Prime**, **Robot Inventor** y **City**. El hub **WeDo 2.0** se programa con bloques que corren en el computador y lo manejan por Bluetooth.
Escribe el programa, pulsa **F5** y se compila, se descarga y se ejecuta en el ladrillo.
La interfaz está en inglés y español (botón **EN / ES** en el panel o **Idioma** en los ajustes); los editores de bloques, por ahora, solo en inglés. La instalación es la misma de arriba.

**Cómo se conecta cada ladrillo:** el RCX, el Scout y el Spybot se programan con la **torre USB de LEGO** (infrarrojo; el ladrillo debe estar encendido, cerca de la torre y apuntando a ella). La app usa la torre USB; la torre serial aún no se ha probado. El NXT se programa con un **cable USB** directo al computador, sin torre. El **EV3** (con Pybricks 4) se programa por **cable USB** o **Bluetooth**, y los hubs **BOOST**, **SPIKE Essential**, **Technic**, **SPIKE Prime** y **Robot Inventor** y **City** por **Bluetooth**, desde sus editores de bloques en Chrome o Chromium. El **WeDo 2.0** también va por **Bluetooth**, con su propio editor y sin cambiarle el firmware.

**Actualizar:** los pasos para macOS y Linux están en [Update](#update). Tus programas y ajustes se conservan.

**Desinstalar:** los pasos para macOS y Linux están en [Uninstall](#uninstall). Tus programas no se borran.

**En beta (rama `beta`): MOVE y DUPLO.** Bloques para el **Technic Move Hub** (42176, 42214, 42239) con Watch, y un control del **tren DUPLO 10874**, ambos por Bluetooth. Todavía no se han probado con el hub ni el tren reales. Cómo manejar el Move Hub se lo debemos a **Daniele Benedettelli** y su [TechnicMoveHub](https://github.com/DanieleBenedettelli/TechnicMoveHub).

**Lo nuevo en la 2.12.0: Watch.** Los sensores y motores en vivo, con los puertos donde están en el ladrillo: el RCX y el NXT desde la app, los hubs, el EV3 y el WeDo 2.0 desde sus editores de bloques. Dibujos nuevos del RCX y el NXT. Probado con ladrillos reales en Windows (no con todos los hubs) y, el NXT, en una Mac.

**Lo nuevo en la 2.11.0: WeDo 2.0 y City Hub.** Dos tarjetas más, doce en el panel. El editor de bloques del **WeDo 2.0** maneja el hub desde el computador por Bluetooth (el hub conserva el firmware de LEGO). El **City Hub** tiene su editor de bloques Pybricks. En un WeDo 2.0 real funcionaron el sensor de fuerza, el motor de tren, el motor mediano de SPIKE y guardar / abrir; el City Hub todavía no se ha probado con uno real. Los motores y sensores de otros sets gastan más energía: usa pilas nuevas, al 100 %.

**2.10.1 — corrección:** al cambiar entre el RCX y el NXT ya no se queda abierto el archivo del otro lenguaje. Y la [edición de Windows](https://github.com/JimBolanos/brickcode-studio-win11/blob/main/README.es.md#windows-en-arm) ya funciona con la torre USB y el NXT en **Windows en ARM**.

**Lo nuevo en la 2.10.0: Datalog en la barra de la consola.** Con el RCX elegido, **Datalog**, junto a **Limpiar**, lee el registro de datos, y al lado aparecen **Guardar CSV…** y **Guardar texto…**. También sigue en las herramientas.

**Lo nuevo en la 2.9.0: pestañas y el registro como texto.** Cada programa tiene su pestaña, y las que tienen archivo vuelven la próxima vez. **Guardar texto…** escribe el registro de datos en el formato de `nqc -datalog_full` y BricxCC, junto a **Guardar CSV…**.

**Lo nuevo en la 2.8.0: pantalla de código nueva.** El editor ocupa la ventana, con el estilo del panel: **Ejecutar**, **Detener** y **Descargar** abajo; tres botones redondos sobre el editor para el estado del ladrillo, las herramientas y los ajustes; y la consola abierta debajo. La casita vuelve al panel. Las ventanas de herramientas y los editores de bloques tienen el mismo estilo, y la **Pantalla del NXT** usa el NXT del panel. En macOS ya se ve la letra Orbitron.

**Lo nuevo en la 2.7.0:** los archivos del NXT se pueden traer al computador. **Registro del NXT** guarda los `.csv` que grabó tu programa, y **Guardar en el computador…** del Explorador NXT guarda cualquier archivo. Se probó con un NXT simulado, todavía no con uno real. La [guía en español](docs/USER_GUIDE.es.md) lo explica paso a paso.

**Lo nuevo en la 2.6.3:** los editores de bloques usan ahora Blockly 13.5.1.

**Lo nuevo en la 2.6.2:** los My Blocks con entradas vuelven a funcionar en todos los editores de bloques, y en los de Pybricks un My Block puede cambiar una variable del programa.

**Lo nuevo en la 2.6.1:** el registro de datos del RCX se puede guardar. Después de **Registro de datos**, el botón **Guardar registro…** escribe lo que grabó el RCX en un archivo CSV para cualquier hoja de cálculo. Lo sugirió Owen (Captainowie) en Eurobricks; se probó con una torre simulada, todavía no con un RCX real. La [guía en español](docs/USER_GUIDE.es.md) lo explica paso a paso.

**Lo nuevo en la 2.6:** dos ladrillos más, y el panel pasa a diez en dos filas de cinco (RCX, Scout, Spybot, NXT y EV3 arriba; BOOST, Essential, Technic, SPIKE e Inventor abajo). El **Spybot** (Spybotics) tiene su tarjeta, un programa inicial y su propio editor de bloques: motores, luces y animaciones, sonidos y los sensores de tacto y de luz. El **hub SPIKE Essential** tiene su editor Pybricks, con dos puertos (A y B) y la matriz de colores de 3 × 3. Ninguno de los dos se ha probado todavía con el ladrillo real. Además, todos los editores de bloques se abren en **Chrome o Chromium**, toda la app está en español, con un botón **EN / ES** en la esquina del panel, la app avisa cuando hay una versión nueva (no instala nada sola) y se corrigió que la tarjeta SCOUT elegía el modelo del Spybot.

**En la 2.5:** el panel pasó a ocho ladrillos en dos filas (RCX, Scout, NXT y EV3 arriba; BOOST, Technic, SPIKE e Inventor abajo) y los editores de Pybricks ya envían el programa al ladrillo. Lo compilan en la página con **mpy-cross** de Pybricks y lo mandan con el **protocolo de Pybricks**, igual que Pybricks Code; lo que el programa imprime aparece debajo del código, y queda guardado en el ladrillo con el nombre del proyecto. El EV3 ya se probó con un ladrillo real; los hubs Robot Inventor, SPIKE Prime, Technic y BOOST, solo con hubs simulados, y falta la prueba con los reales. Los editores del Robot Inventor y del SPIKE Prime (los mismos bloques; el panel muestra el SPIKE con los lados amarillos) traen bloques para la matriz de luces de 5 × 5, los botones, la inclinación y el giro del hub, los sensores de color, distancia y fuerza, y la categoría **Remote Control** para el **control de Xbox** y el **control remoto Powered Up** de LEGO. El Technic Hub y el BOOST Move Hub tienen sus propias páginas; en el BOOST no hay control de Xbox. La [guía en español](docs/USER_GUIDE.es.md) explica cada uno paso a paso.

**Créditos a Pybricks.** Esta parte no existiría sin **[Pybricks](https://pybricks.com)**, creado por **Laurens Valk** y **David Lechner**, ni sin toda la **comunidad de Pybricks**: quienes lo llevaron al EV3 y al NXT, quienes lo financian, lo prueban y reportan errores. Gracias. **El firmware es de Pybricks y también su instalación:** BrickCode Studio no instala, no modifica ni distribuye el firmware; lo instalas tú con las herramientas de Pybricks en [code.pybricks.com](https://code.pybricks.com) o [beta.pybricks.com](https://beta.pybricks.com). De Pybricks usamos el firmware (en el ladrillo), su protocolo (leído de su código y escrito de nuevo en nuestras páginas), **mpy-cross** (incluido sin cambios, con su licencia) y su API de Python; todo con licencia MIT, © The Pybricks Authors. Lo nuestro son los editores de bloques, el Python que escriben, los bloques de Remote Control, el código que conecta y envía el programa, las tarjetas del panel y las pruebas. BrickCode Studio es un proyecto independiente, sin afiliación con Pybricks. Detalles en [Built on Pybricks](#built-on-pybricks).

## About me / Acerca de mí

Hi, I'm **Jim Bolaños**. I build and program LEGO robots as a hobby (RCX, Scout, NXT and Powered Up hubs) and I write about them on my blog.
I made BrickCode Studio so these classic bricks can keep running on modern computers: one editor, no old drivers, on Linux and macOS.
If you find a bug or have an idea, open an issue here or find me at [github.com/JimBolanos](https://github.com/JimBolanos). My builds are on [Rebrickable](https://rebrickable.com/users/jimbolanos/).

Hola, soy **Jim Bolaños**. Programo robots de LEGO como pasatiempo (RCX, Scout, NXT y hubs Powered Up) y escribo sobre ellos en mi blog.
Creé BrickCode Studio para que estos ladrillos clásicos sigan funcionando en computadoras modernas: un solo editor, sin drivers viejos, en Linux y macOS.
Si encuentras un error o tienes una idea, abre un issue aquí o búscame en [github.com/JimBolanos](https://github.com/JimBolanos). Mis creaciones están en [Rebrickable](https://rebrickable.com/users/jimbolanos/).

## Thanks / Agradecimientos

Thanks to **Dave Baum**, creator of NQC.

Thanks to **John Hansen**, creator of NXC and its compiler, nbc.

Thanks to **Laurens Valk, David Lechner and the whole Pybricks community**: the EV3, BOOST Move Hub, SPIKE Essential, Technic Hub, SPIKE Prime and Robot Inventor editors run on their firmware, protocol and mpy-cross (see [Built on Pybricks](#built-on-pybricks)).

Thanks to **Daniele Benedettelli** (Danny's LAB): his [TechnicMoveHub](https://github.com/DanieleBenedettelli/TechnicMoveHub) showed how to drive the Technic Move Hub. Thanks too to **khymerao** ([technic-move-hub-web](https://github.com/khymerao/technic-move-hub-web)).

Thanks to **Nathan Kellenicki**: the DUPLO train commands are documented by his [node-poweredup](https://github.com/nathankellenicki/node-poweredup).

Thanks to **COPERNICON** from the Eurobricks forum for providing feedback and installing BrickCode Studio on Fedora Linux.

Gracias a **Dave Baum**, creador de NQC.

Gracias a **John Hansen**, creador de NXC y de su compilador, nbc.

Gracias a **Laurens Valk, David Lechner y toda la comunidad de Pybricks**: los editores del EV3, BOOST Move Hub, SPIKE Essential, Technic Hub, SPIKE Prime y Robot Inventor funcionan con su firmware, su protocolo y su mpy-cross.

Gracias a **Daniele Benedettelli** (Danny's LAB): su [TechnicMoveHub](https://github.com/DanieleBenedettelli/TechnicMoveHub) mostró cómo manejar el Technic Move Hub. Gracias también a **khymerao** ([technic-move-hub-web](https://github.com/khymerao/technic-move-hub-web)).

Gracias a **Nathan Kellenicki**: las órdenes del tren DUPLO están documentadas en su [node-poweredup](https://github.com/nathankellenicki/node-poweredup).

Gracias a **COPERNICON** del foro Eurobricks por dar su opinión e instalar BrickCode Studio en Fedora Linux.

## Notes

- nbc is built compile-only; sending the program to the NXT is done by the app itself.
- Settings are stored in `~/.config/brickcode-studio/settings.ini`.

## Legal

BrickCode Studio is an independent project. It is not affiliated with, or endorsed by, the LEGO Group or Pybricks.
LEGO and MINDSTORMS are trademarks of the LEGO Group. nqc (Mozilla Public License) and nbc (GPL) are separate programs by their authors.
Pybricks, its firmware, protocol and mpy-cross are © The Pybricks Authors, MIT licence; the Pybricks firmware is installed by the user with Pybricks' own tools, never by BrickCode Studio.

MIT License - © 2026 Jim Bolaños · [github.com/JimBolanos](https://github.com/JimBolanos)
