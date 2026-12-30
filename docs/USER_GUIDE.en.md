# BrickCode Studio — User guide

[Español](USER_GUIDE.es.md)

## 1. What is BrickCode Studio

BrickCode Studio is a native editor for programming classic LEGO-compatible bricks on Linux and macOS, without old drivers: write the program, press **Run** and the brick runs it.

It writes three languages. NQC and NXC are typed in the app and switched with the **NQC / NXC** selector in the top bar; Pybricks Python is built with blocks (section 12):

- **NQC** for the RCX, the Scout and the Spybot (Spybotics). `nqc` compiles the program and sends it through the USB tower (infrared).
- **NXC** for the NXT. `nbc` compiles it and the app itself uploads it over USB, with no system driver.
- **Pybricks Python** for the EV3, the BOOST Move Hub, the SPIKE Essential hub, the Technic Hub, the SPIKE Prime hub, the Robot Inventor hub and the City Hub, over USB or Bluetooth.
- **WeDo 2.0 blocks** for the WeDo 2.0 hub, run from the computer over Bluetooth (section 12).

**What you need to connect.** The RCX, the Scout and the Spybot are programmed through the **LEGO USB Tower** (infrared; the serial tower has not been tested yet); the NXT is programmed with a **USB cable** straight to the computer. The EV3 and the hubs need the Pybricks firmware and **Chrome, Chromium or Edge** (section 12).

For NQC and NXC the app is only an interface: it uses `nqc` and `nbc` underneath, so both must be installed. It works on Linux (Arch/Omarchy, Fedora, Mint and others) and on macOS with Apple Silicon. The interface is available in English and Spanish (the block editors, in English).

![NQC mode](screenshot-nqc-en.png)

## 2. Installation

All the code and releases are at [github.com/JimBolanos/brickcode-studio-apple-linux](https://github.com/JimBolanos/brickcode-studio-apple-linux). Run the commands in a terminal from the project folder.

| System | How to install |
| --- | --- |
| Arch / Omarchy | `bash linux/install-arch.sh` builds nqc, nbc and the app in `~/.local/brickcode`. |
| Fedora | `bash linux/install-fedora.sh` installs the dependencies and builds nqc, nbc and the app in `~/.local/brickcode`. |
| Debian / Ubuntu / Mint | `bash linux/install-debian.sh` (same idea as Fedora). |
| Other Linux | Install the GTK4 and libusb-1.0 development packages, then `make && sudo make install`. |
| macOS (Apple Silicon) | With Homebrew and the Xcode Command Line Tools, run `bash macos/install-mac.sh`. It creates `~/Applications/BrickCode Studio.app`. |

The installers also copy the RCX firmware files (`firmware/*.lgo`) and patch `nqc` so the Remote works smoothly.

### From nothing, step by step

If you have never opened a terminal, this is all of it. Copy each block, paste
it, press Return, and wait for the prompt before the next one.

**On macOS (Apple Silicon)**

1. Open Terminal: ⌘ Space, type `Terminal`, Return.

2. Apple's developer tools:

   ```
   xcode-select --install
   ```

   A window pops up: click **Install** and wait. If it says they are already
   installed, carry on.

3. Homebrew, which fetches the libraries:

   ```
   /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
   ```

   It asks for your Mac password — typing it shows nothing on screen, that is
   normal. At the end it may print two `echo` lines and ask you to run them:
   do that, they put Homebrew on your path. Skip this if you already have it.

4. Download the code:

   ```
   git clone https://github.com/JimBolanos/brickcode-studio-apple-linux.git
   cd brickcode-studio-apple-linux
   ```

5. Install:

   ```
   bash macos/install-mac.sh
   ```

   The first run takes a few minutes: it builds two compilers from source. It
   is done when it prints `Done.` and the prompt comes back.

Open **BrickCode Studio** from Applications. To update later:
`cd brickcode-studio-apple-linux` and `bash macos/update-mac.sh`.

**On Debian, Ubuntu or Linux Mint**

1. Open a terminal: Ctrl-Alt-T.

2. `sudo apt update && sudo apt install -y git`

3. Download the code:

   ```
   git clone https://github.com/JimBolanos/brickcode-studio-apple-linux.git
   cd brickcode-studio-apple-linux
   ```

4. `bash linux/install-debian.sh`

   It asks for your password once, for the packages, and near the end asks
   whether to install the NXT USB rule: answer **y** unless you have no NXT.
   The first run takes a few minutes.

Open it from the applications menu. To update: `git pull`, then run the script
again.

Fedora is the same with `sudo dnf install -y git` and
`bash linux/install-fedora.sh`.

**USB permissions on Linux.** For the NXT to work without root you need the `70-nxt.rules` udev rule (installed by the `nbc-git` package and the Fedora script); then unplug and replug the NXT. For the RCX tower your user must be in the group that controls it (`dialout` or `plugdev`, depending on the distro); log out and in after adding it.

**macOS needs no drivers and no sudo.** `nqc` talks to the tower by itself and the app uses libusb for the NXT.

## 3. The main window

The app opens on **HOME**, a dashboard with the twelve bricks it can program, in two rows of six.

![The dashboard](screenshot-dashboard-en.png)

The **EN / ES** switch in the top right corner changes the whole app between
English and Español in one click. The app remembers your choice.

| Row | Cards | What a click does |
| --- | --- | --- |
| Top | **RCX**, **SCOUT**, **SPYBOT**, **NXT** | Opens the code editor set up for that brick: language, target and tools. |
| Top | **EV3** | Opens the Pybricks block editor for the EV3 in your browser. |
| Bottom | **BOOST**, **ESSENTIAL**, **TECHNIC**, **SPIKE**, **INVENTOR** | Opens the Pybricks block editor for that hub in your browser. |

Along the bottom there are four entries:

| Entry | What it does |
| --- | --- |
| **HOME** | The dashboard. Pick a brick. |
| **CODE** | The editor. This is the window described below. |
| **BLOCKS** | Opens a small menu to pick the block editor (RCX / Scout NQC, Spybot NQC, NXT NXC, or Pybricks for the EV3, BOOST Move Hub, SPIKE Essential, Technic Hub, SPIKE Prime, Robot Inventor or City Hub, or the WeDo 2.0 blocks), then opens it in Chrome or Chromium. It is a door, not a screen: you stay where you were. See section 11. |
| **ABOUT** | What the app is, what it uses, the documentation and the links. |

The four entries are on the dashboard and on About. The editor screen has its own bars instead.

### The editor screen

![The editor screen](screenshot-nqc-en.png)

The program fills the window, with the console under it. You work on one program at a time.

| Where | Element | What it does |
| --- | --- | --- |
| Top left | House | Goes back to the dashboard. |
| Top left | NQC / NXC tag and file name | The active language and the open program (`untitled` if not saved yet). A dot • after the name means unsaved changes. |
| Top left | Tabs | One per program, with its language and file name. Click one to show it, **×** to close it. |
| Top left | ⋮ menu | **New**, **Open…**, **Save**, **Save as…**, the block editors and **About BrickCode Studio**. |
| Top left | **+** | New program in a new tab. |
| Top right | **NQC · RCX / Scout** and **NXC · NXT** | Switches the language and its tools. |
| Over the editor | Brick button | Brick status: the RCX tower and the NXT. Its dot turns green when one is found. |
| Over the editor | Wrench button | The tools (below). |
| Over the editor | Gear button | The settings: target, editor theme, **Language**, and on the RCX side firmware file, tower port, auto-shutoff; the command line. |
| Console header | **>_** | Shows or hides the console. The last result (*Ready.*, errors or progress) is on the left; on the right, **Datalog** (RCX only), **Save CSV…** and **Save text…** (once a datalog is downloaded) and **Clear**. |
| Bottom left | **Code** / **Blocks** | **Blocks** opens the block editor for the current language and target in your browser (section 11). |
| Bottom right | Program (NQC) or port (NXC) | The RCX program slot, or **USB** / **Bluetooth** for the NXT. |
| Bottom right | Blue **Download** | Compiles and sends the program without running it. |
| Bottom right | **Stop** | Stops the running command. Only active while something runs. |
| Bottom right | Green **Run (F5)** | Compiles, sends and runs. F5 does the same from the keyboard. |

### The tools

- **NQC**: *Remote*, *VLL*, *Datalog*, *Firmware…*, *Watch*, *Test brick*, *Test tools*, and under **On the brick** *Run program*, *Clear brick*, *IR near* and *IR far*.
- **NXC**: *NXT Explorer*, *NXT Screen*, *NXT Watch*, *NXT datalog*, *Test NXT* and *Test tools*.

![The tools](screenshot-tools-en.png)

## 4. Files and editor

The editor has line numbers and highlights the syntax of the active language: keywords, brick functions, `#` directives, numbers, strings and comments. The editor theme (dark or light) is chosen in the settings.

1. **New** (⋮ menu or **+** button) opens a new tab with an example program. The other tabs stay as they are.
2. **Open…** opens `.nqc`, `.nxc`, `.nqh` and `.nxh` files in a new tab (an untouched *untitled* tab is reused). The tab is NQC or NXC by the extension. A file that is not UTF-8 text is not opened.
3. **Save** and **Save as…** save the program. The compiler works on the file, not on the editor text: if you press Run without saving, the app asks for a name and saves first.
4. **Closing** a tab (**×**) or the window with unsaved changes asks: **Save**, **Don't save** or **Cancel**.
5. **Next time**, the tabs that have a file come back. *Untitled* tabs do not.

In NXC the compiled `.rxe` is left next to the source file, and the name on the NXT is the file name without extension, at most 15 characters, plus `.rxe`.

The `examples/` folder has ready-made programs, for example `forward_and_back.nqc`, `counter_to_display.nqc`, `button_to_light.nqc` (RCX), `scout_button_light.nqc` (Scout), `forward_and_back.nxc` and `touch_sensor_motor.nxc` (NXT).

## 5. NQC mode: RCX, Scout and Spybot

Open the settings (gear button) to see the NQC options.

![Settings, NQC](screenshot-settings-en.png)

**Target.** Tells `nqc` which brick you have and which firmware it uses.

| Target | For which brick |
| --- | --- |
| RCX2 (firm0328.lgo) | RCX 2.0 with firmware 0328 or newer. The nqc default. |
| RCX (firm0309.lgo) | RCX 1.0 with the original firmware. |
| Scout | Scout. |
| Spy | Spybot (Spybotics). See *The Spybot* below. |

**Program slot (1 to 5).** The RCX stores five programs. The chosen slot is where the program is downloaded; **Run** runs the program in the active slot.

**How a program is sent.** **Download** compiles and sends the program to the chosen slot. **Run (F5)** does the same and runs it at once. The brick must be on, close to the tower and pointing at it. Compile errors appear in the console and the app marks the line in the editor.

**Tower port.** Set in the settings, **Tower port** field. On Linux and macOS the right value for the USB tower is `usb`. The **Detect** button fills it for you. The serial tower has not been tested yet; if you try it, type its port, for example `/dev/ttyUSB0`, and tell us how it goes. Empty means the `nqc` default.

### The Spybot

The **SPYBOT** card opens the code editor with **Target** on `Spy` and a
starter program that drives forward, comes back and plays a sound.

| What | In NQC |
| --- | --- |
| Left motor / right motor | `OUT_B` / `OUT_A` |
| Touch sensor (front) | `SENSOR_1` |
| Light sensor (back) | `SENSOR_2` |

Download and run it like any NQC program, through the USB tower. It has not
been tried on a real Spybot yet: if you have one, tell us how it goes. The
Spybot also has its own block editor (section 11).

### The datalog: record readings and save them

The RCX can note down values while a program runs, and hand them to the
computer afterwards. A program asks for the room first and then adds one value
at a time. This one reads the light sensor on port 1 once a second:

```c
task main()
{
    CreateDatalog(100);                  // room for 100 readings
    SetSensor(SENSOR_1, SENSOR_LIGHT);

    repeat (50)
    {
        AddToDatalog(SENSOR_1);          // one reading
        Wait(100);                       // once a second
    }
    PlaySound(SOUND_UP);
}
```

1. **Run** it and wait for the sound.
2. Point the RCX at the tower and press **Datalog**, next to **Clear** (it is also in the tools). The console lists every entry with where it came from, such as `Sensor 1: 45`.
3. Press **Save CSV…** or **Save text…**, which appear beside it, and choose where to put the file.

![The datalog and the buttons that save it](screenshot-datalog-en.png)

**Save CSV…** writes a table, which LibreOffice, Excel, Numbers and Google Sheets open:

```
entry,source,number,value
1,Sensor,1,45
2,Sensor,1,47
3,Variable,3,10
```

**source** is `Sensor`, `Variable`, `Timer` or `Watch`, and **number** says which one (`Watch` has none). Sensor values are the ones the program saw, timers count in tenths of a second and the watch in minutes. **Save text…** writes the same entries as plain lines, one each (`Sensor 1: 45`), the format of `nqc -datalog_full` and BricxCC, for scripts made for those.

The buttons keep the last log downloaded until you press **Datalog** again.

### Remote

**Remote** (tools) opens a window with the keys of the RCX infrared remote control, to move the motors and send messages without writing a program.

![Remote](screenshot-remote-en.png)

| Button | What it does |
| --- | --- |
| Message 1, 2, 3 | Sends message key 1, 2 or 3. An NQC program can read it. |
| ▲ / ▼ of A, B, C | While held, the motor runs forward (▲) or backward (▼). It stops when released. |
| P1 to P5 | Selects program 1 to 5 on the RCX. |
| Stop | Stops the motors. |
| Sound | Sends the remote sound key. |

The RCX needs its firmware, must be on and pointing at the tower, and **Target** and **Tower port** must be right (use **Test brick** to check). The console shows every command sent, prefixed `$ nqc -raw1`.

### Watch: the RCX live

**Watch** (tools) shows the three sensors (1 to 3) and the three motor outputs (A to C) of the RCX, and its battery, through the tower: keep the brick pointing at it. The RCX cannot tell which sensor is plugged in, so choose it in the list on each card, or leave **as it is** to read what the last program set. A motor shows whether it is on, its direction and power, not degrees. Infrared is slow, so the values change about once a second or slower. Choosing a sensor type changes that setting on the brick. It does not read the Scout or the Spybot yet. Tried with a real RCX in the Windows app; on macOS and Linux only with a simulated one so far.

![Watch with an RCX (simulated)](screenshot-watch-rcx-en.png)

### VLL (Micro Scout)

**VLL** (tools, NQC mode) opens a window to control a Micro Scout from a **Scout** brick. The app tells the Scout (through the USB tower) to send a VLL code with its light, so no program is needed.

![VLL](screenshot-vll-en.png)

| Button | What it does |
| --- | --- |
| ▲ / ▼ | Motor forward / backward (VLL direct commands 0 and 1). |
| Beep 1 to 5 | Plays beep 1 to 5 (VLL codes 4 to 8). |

Point the Scout's light at the Micro Scout. The Scout must be on, in range of the tower, with its firmware. This always uses the Scout target, whatever **Target** says. The console shows each command, prefixed `$ nqc -TScout -raw1`. Tested on macOS; still in testing on Linux.

### Firmware

The RCX needs its firmware once, and loses it when the batteries are removed for a while. **Firmware…** opens a sheet to install it.

![Firmware sheet](screenshot-firmware-en.png)

1. Choose `firm0328.lgo` (RCX 2.0, recommended), `firm0309.lgo` (RCX 1.0), or **Choose another .lgo file…**. The installers copy the two standard files, so they appear ready to use.
2. Put new batteries in the RCX, turn it on, point it at the tower, close and still.
3. Press **Install firmware**. A progress bar shows the percentage and the block, for example *block 40 of 125*, with the time left. It takes about 3 to 5 minutes. Do not move the RCX until the window says it is done.
4. **Cancel** stops the transfer; the RCX may stay without firmware, so install it again before using the brick. If the RCX does not answer, the sheet says so and offers **Try again**.

## 6. NXC mode: NXT

When you switch to **NXC · NXT**, the bottom bar shows the connection port, and the settings the fixed target of the NXT (standard firmware).

![Settings, NXC](screenshot-nxc-settings-en.png)

**Port.** **USB** is the normal choice: the app talks to the NXT directly through libusb. With **Bluetooth** a device field appears, `/dev/rfcomm0` by default, and the download is then done by `nbc`. Bluetooth is only meant for Linux.

**How a program is sent over USB.**

1. `nbc` compiles the `.nxc` into a `.rxe`.
2. If a program is running on the NXT, the app stops it (an NXT does not accept a new file while running another).
3. It deletes the previous version of the file, writes the new one in blocks and closes it. If the NXT says it is busy, it retries up to four times.
4. **Run (F5)** starts the program; **Download** only leaves it saved on the brick.

**NXT Explorer** (tools) manages the files on the brick:

- **Connect** connects to the NXT and shows its battery (in mV) and firmware version.
- **Refresh** updates the file list, with each size in bytes.
- **Save to computer…** copies the chosen file from the NXT to a folder you pick.
- **Delete selected** deletes the chosen file. It does not ask for confirmation.

### NXT data logging

Your program can record readings into a file on the NXT, and the app brings it to the computer.

1. Open or paste this program ([`examples/datalog.nxc`](../examples/datalog.nxc)) and press **Run (F5)**. It reads the light sensor on port 3 for 10 seconds and beeps when it is done.

```c
// Records the light sensor (port 3) every half second for 10 seconds into
// datalog.csv on the NXT. Then press "NXT datalog" to save it on the computer.
#define SAMPLES 20

task main()
{
    byte handle;
    unsigned int size = 1024, written;
    string line = "sample,light";              // nbc splits a literal at its comma

    SetSensorLight(IN_3);
    DeleteFile("datalog.csv");                 // start a new file each run
    CreateFile("datalog.csv", size, handle);
    WriteLnString(handle, line, written);

    for (int i = 1; i <= SAMPLES; i++) {
        int light = Sensor(IN_3);
        line = NumToStr(i) + "," + NumToStr(light);
        WriteLnString(handle, line, written);
        NumOut(0, LCD_LINE1, light);
        Wait(500);
    }

    CloseFile(handle);                         // without this the file is not kept whole
    PlayTone(880, 200);
    Wait(300);
}
```

2. Press **NXT datalog** (tools). The app copies every `.csv` file on the NXT: with one file it asks for its name, with several it asks for a folder. It never writes over a file in that folder.
3. Open the `.csv` in any spreadsheet.

Close the file in your program (`CloseFile`) before reading it. If the NXT says it cannot be read, stop the program first. Any other file can be copied with **Save to computer…** in the NXT Explorer. It works over the USB cable. Tried with a simulated NXT, not yet with a real one.

**NXT Screen** (tools) shows a drawing of the NXT with its display, refreshed twice a second. It connects when it opens; **Connect** tries again. Click the drawn buttons (◀ orange Enter ▶ and the gray Exit) like the NXT's own, to move through its menus from the computer; hold one for a long press. The arrow keys, Return and Esc do the same. The NXT Explorer and the NXT Screen cannot use the USB cable at the same time, so close one before opening the other. Tested on macOS; still in testing on Linux.

![NXT Screen](screenshot-nxt-screen-en.png)

**NXT Watch** (tools) shows, over the USB cable, the motors A to C (degrees turned, and the power while they run), the sensors 1 to 4 and the battery, each where it is on the brick. The NXT cannot tell which sensor is plugged in, so choose it in the list on each card (touch, light, sound, ultrasonic or the NXT 2.0 color sensor), or leave **as it is**. It reads while no program is running; if one is, it offers to stop it. Tried with a real NXT on macOS and in the Windows app; not yet on Linux.

![NXT Watch (simulated)](screenshot-watch-nxt-en.png)

If the NXT is in firmware mode (SAMBA), the brick status says so, but the app does not upload programs in that state.

![NXC mode](screenshot-nxc-en.png)

## 7. Tools, one by one

### NQC mode (RCX and Scout)

| Button | What it does | nqc command |
| --- | --- | --- |
| Run program | Runs the program already on the brick, sending nothing. | `-run` |
| Clear brick | Deletes all programs and the datalog from the brick. | `-clear` |
| Datalog | Downloads the data log your program recorded and shows it in the console. **Save CSV…** (for a spreadsheet) or **Save text…**, next to **Clear**, then writes it to a file. | `-datalog_full` |
| IR near | Sets the tower to short range. | `-near` |
| IR far | Sets the tower to long range. | `-far` |
| Send firmware | Sends the chosen `.lgo` file to the RCX. The **…** button opens the file picker. | `-firmware` |
| Tower port + Detect | Sets the tower port. **Detect** finds the right value and writes it. | `RCX_PORT` |
| Auto-shutoff + Apply | Minutes of inactivity before the brick turns itself off. **0** disables it. Stored by the RCX or Scout itself. | `-sleep` |
| Test tools | Checks that `nqc` and `nbc` are in the PATH and shows their path and first help line. | — |
| Watch | The sensors and motors of the RCX, live (section 5). | `-raw` |
| Test brick | Asks the brick for its version. If it answers, tower, port and brick work. | `-getversion` |

### NXC mode (NXT)

| Button | What it does |
| --- | --- |
| NXT Explorer | Window to see, save to the computer and delete the files on the NXT (section 6). |
| NXT datalog | Saves the `.csv` files your program recorded on the NXT (section 6). |
| NXT Screen | The NXT display and buttons on the computer (section 6). |
| NXT Watch | The sensors and motors of the NXT, live (section 6). |
| Test tools | Same as in NQC: checks `nqc` and `nbc`. |
| Test NXT | Opens the NXT over USB and asks for battery and firmware version. If it answers, the cable and permissions are fine. |

### Common settings

Besides the target, port and slot, the panel has **Editor theme** (dark or light). Settings are saved when the window closes.

## 8. Console and command line

**Console.** Shown under the editor, open from the start (**>_** hides it). Every command appears prefixed with `$` and its output in colors: cyan for the command, green for success, red for errors, yellow for warnings and gray for details. **Clear** empties it. When `nqc` or `nbc` report an error with a line number, the app jumps to that line and highlights it.

**Command line.** The last row of the settings. Its prefix (`nqc` or `nbc`, depending on the mode) is already written; you add the arguments and press **Run**. Use it for any option the interface has no button for, for example `-firmware fast.lgo`, `-sleep 5` or `-pgm 3 -run`. The ↑ and ↓ keys walk through previous commands.

**Time limits.** Every command has a 90-second limit; the firmware transfer, 7 minutes. If time runs out, the app stops the command and says so. **Stop** stops it earlier.

**Changing mode.** When you switch between NQC and NXC, if the editor still has the untouched starter program, the app puts the starter program of the other language. Your own code is never replaced.

## 9. Troubleshooting

Always start with **Test tools** and **Test brick** (section 7): they separate installation failures from connection failures.

| Symptom | Probable cause | What to do |
| --- | --- | --- |
| *'nqc' was not found* (or nbc) | The tool is not installed or not in the PATH. | Install nqc/nbc (section 2). The app already looks in `~/.local/brickcode/bin`, `~/.local/bin`, `/usr/local/bin` and `/opt/homebrew/bin`. |
| nqc cannot open the tower on Linux | The port has a path like `/dev/usb/legousbtower0`: nqc takes it for a serial port. | Put `usb` in **Tower port** (use **Detect**). |
| Permission denied with the tower or the NXT | Missing udev rule or user group. | Install `70-nxt.rules` for the NXT; add your user to `dialout` or `plugdev` for the tower; log out and reconnect the device. |
| Test brick gets no reply (RCX) | No firmware, low batteries, the RCX is not facing the tower, or the target does not match. | Check the batteries, move it close to the tower, choose the right target and install the firmware if needed. |
| Firmware shows `!!!!` or *failed (-3)* | The RCX did not answer during the transfer. | New batteries, RCX close and still, unplug and replug the tower, try again. |
| *NXT not found* | Cable, brick off, or permissions. | Check the cable, turn the NXT on, install the udev rule and reconnect. **Test NXT** checks it. |
| The NXT says the file exists or is busy | A previous program was still running. | The app stops it and retries. If it persists, stop the program on the NXT with the gray button and try again. |
| The console says *No answer in time* | The command took longer than the limit. | Bring the brick close to the tower and repeat. For firmware, do not move the RCX during the transfer. |
| Run asks to save | The compiler works on a file. | Save the program with a name and press Run again. |

If none of this solves it, open an issue on the GitHub repository or write in the Eurobricks thread, and include what the console shows.

## 10. Language, settings and links

**Language.** The **EN / ES** switch on the dashboard, or **Language** in the settings, switches the whole interface between English and Español instantly. The first time, the app picks the system language and remembers your choice.

**New versions.** When it starts, the app asks GitHub for the latest release. If there is a newer one, **Version X available** appears in the top left corner of the dashboard; **Check for updates** in About asks again whenever you like. Both only open the download page: nothing is downloaded or installed by itself, and to update you install the new version the same way as the first one. The request carries nothing about you or your programs (GitHub sees your IP address, as with any visit), and with no connection the app simply stays quiet. It uses `curl`, which macOS and most Linux systems already have.

**Saved settings.** When the window closes, the language, target, slot, port, editor theme and other options are saved in `~/.config/brickcode-studio/settings.ini`. If something behaves oddly, deleting that file restores the defaults.

**Omarchy theme.** On Omarchy the app follows the system theme colors live.

**About.** **About BrickCode Studio** in the ⋮ menu (or **ABOUT** on the dashboard) shows the version, the license (MIT) and the author, Jim Bolaños.

**Links.**

- Code and downloads: [github.com/JimBolanos/brickcode-studio-apple-linux](https://github.com/JimBolanos/brickcode-studio-apple-linux)
- Rebrickable profile: [rebrickable.com/users/jimbolanos](https://rebrickable.com/users/jimbolanos/)
- RCX firmware files: [nqc firmware folder](https://github.com/jverne/nqc/tree/master/firmware)

BrickCode Studio is not affiliated with LEGO. LEGO, Mindstorms, RCX, Scout and NXT are trademarks of their respective owners.

## 11. The block editor

Prefer dragging blocks to typing? **BLOCKS** on the dashboard asks which editor you want (RCX / Scout, Spybot, NXT, or one of the Pybricks editors of section 12), and **Blocks** at the bottom of the editor screen opens the one for the current mode and target; both open it in Chrome or Chromium, or in your usual browser if neither is installed. It is one self-contained page: Blockly, the palette and the icons are all inside it, so it works with no network.

It writes **NQC** for the RCX and Scout or **NXC** for the NXT, and the switch at the top right chooses which. The app passes the language it is already on, so it usually comes up right.

**Save** and **Save as…** always use the extension the language needs: whatever you type, a program written in NQC mode is saved `.nqc` and one in NXC mode `.nxc`. `nqc` and `nbc` are chosen by extension further down the line, so a `.txt` would simply not compile.

**Programs keep their blocks.** Saving writes the workspace into the file as a comment at the end, and **Open** reads it back, so a program made here opens again as blocks and you carry on where you left off. A `.nqc` or `.nxc` written anywhere else is shown as code, with the page saying so: blocks cannot be rebuilt from text, since the same code can come from many different arrangements.

Both compilers ignore that comment. Measured: the `.rcx` and `.rxe` they produce are byte for byte the same with and without it.

### The Spybot blocks

![Spybot block editor](screenshot-blocks-spy-en.png)

The Spybot has a page of its own, with only what a Spybot has:

| Category | Blocks |
| --- | --- |
| Motors | Run forward or backward, stop and set the power (0 to 7) of the left (B), right (A) or both motors. |
| Movement | Move and turn for a number of seconds, start and stop moving, movement speed. |
| Light | The front light animations, the front lights on and off, the rear light. |
| Sound | The Spybot's own sounds, a tone, stop all sounds. |
| Sensors | Touch sensor pressed, light sensor in per cent, raw value, timer. |

Events, Control, Operators, Variables and My Blocks are the same as for the
RCX. Press **Save** and open the file in the app with the target on `Spy`.

## 12. Pybricks: the EV3 and the Powered Up hubs

Six cards of the dashboard open a block editor that writes **Pybricks Python** and sends it to the brick by itself. There is no code screen in the app for them: the editor is a page in your browser, and it works with no network.

| Card | Page | Connects over |
| --- | --- | --- |
| EV3 | `pybricks-blocks.html` | USB cable or Bluetooth |
| BOOST | `boost-blocks.html` | Bluetooth |
| ESSENTIAL | `essential-blocks.html` | Bluetooth |
| TECHNIC | `technic-blocks.html` | Bluetooth |
| SPIKE | `spike-blocks.html` | Bluetooth |
| INVENTOR | `inventor-blocks.html` | Bluetooth |
| CITY | `city-blocks.html` | Bluetooth |

The same editors are in **BLOCKS** and in the **File** menu. They are in English only for now.

### Before the first program

1. Install **Chrome or Chromium** (Edge works too). Other browsers cannot reach the brick; you can still build a program there and copy the Python. On Linux, the Bluetooth hubs also need `chrome://flags/#enable-experimental-web-platform-features` turned on, once.
2. Install the **Pybricks firmware** on the brick, once, with Pybricks' own installer at [code.pybricks.com](https://code.pybricks.com) (for the EV3, Pybricks 4, also at [beta.pybricks.com](https://beta.pybricks.com)). **BrickCode Studio does not install, change or distribute the firmware.**

### Running a program

1. Click the card. The page opens with an example already on it.
2. Turn the brick on.
3. Press **Connect hub** and pick the hub in the browser's list (EV3: press **USB** or **Bluetooth**).
4. Press **Run on hub** / **Run on EV3**, or F5. The program is compiled in the page and sent, the way Pybricks Code does it. What it prints shows under the code, and **Stop** ends it.

The program is stored on the brick under the project's name (the one from **Save as…** or **Open**), or `main` until it has one. **Copy Python** puts the code on the clipboard.

### Watch: sensors and motors live

**Watch**, the button beside the hub's name under the Python, shows what is plugged into each port, with its value, while no program is running: motor angle and speed, colour or reflected light (pick it on the card), distance, force, touch and gyro, and on the hubs the tilt, yaw and battery. It saves nothing on the brick. **Run** closes it and runs your program; if a program is already running, Watch asks before stopping it. Tried on real hardware from the Windows app, though not with every hub.

![Watch on a SPIKE Prime hub (simulated)](screenshot-watch-hub-en.png)

It works on the EV3, SPIKE Prime, Robot Inventor, Technic Hub, SPIKE Essential and City Hub. The BOOST Move Hub does not have it.

### How the editors work

A **set up** block at the top names every device once: the brick, motors, sensors, a drive base. Every other block picks a device from a list of those names, so two motors of one kind cannot be mixed up, and renaming a device renames it everywhere. The **Movement** blocks need only the pair of wheel motors (`set movement motors to A+B`). A block that points at something missing, or two devices on one port, shows a warning triangle and the Python says so in an `# ERROR:` line.

Every sensor block says which family the sensor is from (EV3, NXT, SPIKE, Inventor, BOOST or WeDo 2.0).

### The EV3 editor

![EV3 editor](screenshot-blocks-pybricks-en.png)

Motors on ports A to D, sensors on S1 to S4: the EV3 ones (touch, colour, gyro, ultrasonic, infrared with its beacon and remote) and the NXT ones (touch, light, colour, sound, ultrasonic, temperature).

**Connecting.** **USB** uses the cable in the EV3's PC port. **Bluetooth** needs the EV3 paired with the computer first: the EV3 shows the pairing steps on its screen, then pair it from the computer's Bluetooth settings.

With the older **microSD** Pybricks (ev3dev), press **Copy Python** and save it as `main.py`. Two blocks exist only there, **show image** and the **Bluetooth** mailboxes; Run on EV3 refuses a program with them and says so.

### The Robot Inventor editor

![Robot Inventor editor](screenshot-blocks-inventor-en.png)

For the LEGO MINDSTORMS Robot Inventor hub (51515). Motors and sensors on ports A to F. Blocks for the 5 × 5 lights (built-in icons, a picture you draw by clicking the squares, text, numbers, single lights), the button light and speaker, the hub's buttons, tilt and yaw, and the colour, distance and force sensors, plus the BOOST and WeDo 2.0 sensors.

The **Remote Control** category reads an **Xbox controller** or the **LEGO Powered Up remote**. The program connects to it when it starts, so turn it on and put it in pairing mode first.

### The SPIKE Prime editor

![SPIKE Prime editor](screenshot-blocks-spike-en.png)

The same editor set up for `PrimeHub`. The two hubs run the same Pybricks and share every block, so a project saved on one opens on the other.

### The Technic Hub editor

![Technic Hub editor](screenshot-blocks-technic-en.png)

Motors and sensors on ports A to D: the SPIKE, BOOST and WeDo 2.0 sensors, the hub's light, tilt and yaw, and Remote Control. The hub has no light matrix and no speaker, so **Display** holds only `print` and there are no sound blocks. Its one button stops the program.

### The BOOST Move Hub editor

![BOOST Move Hub editor](screenshot-blocks-boost-en.png)

The hub's two built-in motors are on A and B, so the Movement blocks drive a BOOST robot as they are; external motors and sensors go on C and D. The Move Hub's Pybricks is the smallest one: whole numbers only (÷ drops the remainder, and a decimal left in a block is an error), no Xbox controller and no yaw angle. The Powered Up remote works.

### The SPIKE Essential editor

![SPIKE Essential editor](screenshot-blocks-essential-en.png)

For the small hub of the LEGO Education SPIKE Essential set, as
`EssentialHub`. It has two ports, **A and B**, for motors and sensors: a robot
driven by two motors has no port left for a sensor. **Display** has the
**3×3 colour light matrix** of the set, which plugs into a port (fill it with
one colour, draw a picture, turn it off), and `print`, which shows on the
page. The hub has no screen and no speaker, so there are no sound blocks, and
its one button stops the program. The hub's light, tilt and yaw and Remote
Control are there. Tested against a simulated hub; not yet on a real one.

### The City Hub editor

![City Hub editor](screenshot-blocks-city-en.png)

For the Powered Up City Hub (`CityHub`), with ports **A and B**. Motors run by
power, so the Powered Up train motor works; the blocks that turn by degrees need
a motor with a rotation sensor. Tested against a simulated hub; not yet on a
real one.

### The WeDo 2.0 editor

![WeDo 2.0 editor](screenshot-blocks-wedo-en.png)

The WeDo 2.0 hub cannot run Pybricks, so this editor is different: the program
runs **on the computer** and drives the hub over Bluetooth. No firmware is
installed; keep the page open while the program runs.

1. Click the **WEDO 2.0** card (Chrome, Chromium or Edge).
2. Press the green button on the hub, then **Connect hub**.
3. Press **Run**. **Save as…** keeps the project as a `.wedo` file.

The blocks cover motors and movement, the hub and Powered Up lights, sound,
variables, My Blocks, and the WeDo tilt and motion, BOOST colour and SPIKE /
Robot Inventor force sensors. The SPIKE ultrasonic sensor is not supported.
Motors and sensors from other sets draw more power than WeDo parts: use fresh
batteries, at 100 %. What has been tried on a real hub is listed in
[`wedo`](../wedo).

**Watch**, beside the hub name, shows both ports large: what is plugged in, its
reading or the motor power, the hub button and the battery level read on
connecting. It keeps updating while a program runs. Tried with a real WeDo 2.0
from the Windows app.

![Watch on the WeDo 2.0 (simulated)](screenshot-watch-wedo-en.png)

### When something does not work

| What you see | What to try |
| --- | --- |
| *This browser cannot reach the hub* | Open the page in Chrome, Chromium or Edge. |
| The hub is not in the list | Turn it on, check that it has Pybricks, and close any other page or app connected to it (such as code.pybricks.com). On Linux, check the flag above. |
| The EV3 is not in the Bluetooth list | Pair it with the computer first. |
| The EV3 over USB gives a permission error on Linux | Add your user to the `dialout` group (`uucp` on Arch) and log in again. |
| An `# ERROR:` line at the top of the Python | Find the block with the warning triangle and fix what it says. |

