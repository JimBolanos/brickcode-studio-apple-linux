# Block editor

`brickcode-blocks.html` is a visual editor that writes NQC for the RCX and
Scout, NQC for the Spybot, or NXC for the NXT. It is one self-contained file: Blockly, the icons
and every style are inlined, so it works from `file://` with no network at
all. Open it on its own, or from **File → Block editor…** inside BrickCode
Studio.

The app passes `#nqc`, `#nxc` or `#spy` in the URL so the editor comes up on the same
language as the toolbar. Opening the file directly starts on NQC. Adding
`-only` — `#nqc-only` — also takes the language switch away, for a host that
can compile one of the two and not the other.

## One editor, two editions

This folder is the editor's only home. The Windows edition carries a built
copy in `package\BrickCodeStudio\blocks\`, and that copy is made from here:

```
python3 build.py                                   # index.html -> brickcode-blocks.html
python3 pin.py nqc-only /path/to/win11/package/BrickCodeStudio/blocks/brickcode-blocks.html
```

`pin.py` writes the same page with `data-pin` on `<html>`, which does what
`#nqc-only` does but from inside the file. Windows needs that: it opens the
editor through `ShellExecute`, which resolves a `file:` URL back to a plain
path before the browser sees it and loses everything after the `#`. A
fragment cannot override a pin, so the Windows copy cannot be talked into
offering NXC, which that package has no `nbc` to compile.

`build.py` also writes `brickcode-blocks-rcx.html` and
`brickcode-blocks-nxt.html`, the same page pinned (`nqc-only`, `nxc-only`) to
one language, and `brickcode-blocks-spy.html` (`spy-only`) for the Spybot. The
desktop app opens the one for the brick it is on, by file name, so it never depends on a `#fragment` surviving: macOS `open` drops it.

The Windows edition takes `brickcode-blocks-spy.html` as it is built.

Edit `index.html` here, never a built `brickcode-blocks.html`: those are
generated and the next build overwrites them.

## Blocks ride inside the program

Blocks cannot be reconstructed from code — `OnFwd(OUT_AC, 75);` could have
come from any number of block arrangements, and most NQC in the wild has no
block equivalent at all. So **Save** writes the workspace into the file as a
trailing C comment, and **Open** reads it back:

```nqc
task main()
{
    OnFwd(OUT_A + OUT_C);
}

/* The blocks that made this program, for the BrickCode block
   editor. Edit the code by hand and this stops matching it;
   delete these four lines to keep the program alone.
   brickcode-blocks:1:PHhtbD4... */
```

A file saved here comes back with its blocks intact. Any other `.nqc` or
`.nxc` is shown as code, with the page saying plainly that the blocks are not
recoverable, rather than inventing an arrangement that was never there.

Both compilers ignore the comment: `nqc` and `nbc` produce byte-identical
output with and without it.

## The two languages are not the same

Two differences are easy to get wrong, and both are handled in the generator:

- **Motor pairs.** In NQC the output constants are a bit mask (`OUT_A` is 1,
  `OUT_C` is 4), so `OUT_A + OUT_C` really means both motors. In NXC they are
  an enumeration (`OUT_A` is 0, `OUT_C` is 2), so the same expression means
  `OUT_C` alone — it compiles perfectly and drives the wrong motor. The NXC
  side always writes the pair as one token, `OUT_AC`.
- **Definition order.** NXC needs a function defined before it is called;
  NQC does not care. My Blocks definitions are emitted above `task main` on
  the NXT side and below it on the RCX side.

Time units differ too: NQC counts in hundredths of a second, NXC in
milliseconds. Motor power is 0–7 on the RCX, so a percentage is scaled onto
those eight steps; on the NXT the percentage is passed through.

## HiTechnic blocks (NXT)

Each `nxt_ht_*` block calls a small `__ht…` function, written into the program
only when a block needs it, that sets the port up on first use. Where nbc
1.2.1.r4 has no function for a sensor (force, barometer, PIR, prototype board,
SuperPro) the helper reads the sensor itself. The helpers are `safecall`, so
parallel tasks can use them.

**Not tried with the real sensors yet.** The sensor multiplexer (SMUX) is not
covered.

## The Spybot mode

The Spybot is NQC too, but not an RCX: its blocks (`spy_*`) are only what it
has. `OUT_B` is the left motor and `OUT_A` the right one, `SENSOR_1` is the
touch sensor in front and `SENSOR_2` the light sensor at the back; front
lights with `SetLED` and `SetAnimation`, the rear one with `SetLight`, and it
has no `Message()`. The test compiles every block and every dropdown value
with `nqc -TSpy`.

## mindsensors (NXT only)

**Not tried with the real devices yet.** `mindsensors_nxt.js` holds the blocks
and the NXC helpers behind them; `build.py` inlines it. Each block has its own
port, and a helper is written into the program only when a block needs it.

- Addresses and registers come from mindsensors' user guides and libraries and
  from the ROBOTC driver suite. The Grove temperature uses Seeed's thermistor
  curve.
- The Grove digital light sensor is read from register `0x8C`, where the
  TSL2561 keeps the light; the adapter's guide says `0x80`.
- SumoEyes uses NXC's own `SetSensorNXTSumoEyes`: long range is the sensor
  with its light off, as in mindsensors' NXT-G block.
- LED matrix: letters, numbers, words, 15 symbols, single lights, rows,
  columns and mirror. Line Leader: also position, eyes on the line, snapshot
  and sleep. Camera: also the NXTCam5 modes. PlayStation control: also button
  pressure.
- Not covered: the flow and humidity sensors (no published registers, or EV3
  only), the Grove barometer and the TFT screens of the NXT and the EV3.

`test/nxt_mindsensors.py` compiles each block with `nbc` and then runs the
same program, turned into C++ by `test/nxc_sim.py`, against a pretend bus.
It also needs `g++`.

## Building it

`brickcode-blocks.html` is generated. `build.py` inlines `blockly.min.js` and
the Blockly sprite sheet into `index.html` to produce it.

Blockly 13.5.1, Apache 2.0.

## The tests

```
cd test
python3 run_all.py            # the ones that have to pass
python3 run_all.py nxc pin    # or only some
```

Needs playwright with chromium, and `nqc` and `nbc` on `PATH` (or `NQC=` and
`NBC=` pointing at them). Plain `python3`, not `python3 -I`: the tests import
`paths.py` from that folder and isolated mode keeps it off `sys.path`.

Nothing is taken on trust. Every program the generator writes is handed to
the real `nqc` or `nbc`, and a test fails if no `.rcx` or `.rxe` comes out —
which is how two bugs were caught that read perfectly well as source:

- `OUT_A + OUT_C` compiles under both compilers and drives the wrong motor on
  the NXT, because there the constants are an enumeration and not a bit mask.
- NXC rejects a function used before it is defined, so My Blocks have to be
  emitted above `task main` on that side.

The other files in `test/` take screenshots for a human to look at. They are
not in `run_all.py`: there is nothing in them to assert.
