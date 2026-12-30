# WeDo 2.0 Blocks

A block editor for the LEGO WeDo 2.0 hub (45300). The hub cannot run
Pybricks, so the program runs in the page and drives the hub over Web
Bluetooth: it works in Chrome or Chromium, with the computer near the hub.

## Use

1. Press the hub's green button, then **Connect hub** and pick it.
2. Build the program under **when program starts** and press **Run** (F5).
3. **Stop** switches the motors and the sound off.

**Save** writes a `.wedo` project.

## Motors and sensors

The hub has two ports, 1 and 2.

| Plugged in | State |
|---|---|
| WeDo motor | tested on a real hub with the Bluetooth test page |
| Powered Up train motor | tested the same way; the hub powers it at 5 V, so it is weaker than on a City Hub |
| SPIKE / Robot Inventor medium motor | runs both ways on a real hub |
| SPIKE / Robot Inventor large motor | asks for more current than the hub gave: the hub dropped both ports |
| WeDo tilt and motion sensors | tested against a simulated hub only |
| BOOST colour sensor (colour only, no distance) | tested against a simulated hub only |
| SPIKE / Robot Inventor force sensor | works on a real hub |
| SPIKE / Robot Inventor ultrasonic sensor | not supported: the hub recognises it but gave no distance |
| Powered Up lights | tested against a simulated hub only |
| Control+ L and XL motors | named, not tried |

**Batteries:** motors and sensors from other sets (SPIKE, Robot Inventor,
Control+, BOOST) draw more power than WeDo parts: use fresh batteries, at
100 %. The SPIKE large motor has not been tried that way.

Motors do not turn under 30 % power, so a speed of 1 to 100 is spread over
30 to 100. The editor has run on a real hub with the force sensor and the
SPIKE medium motor; the rest of its blocks are tested against a simulated hub.

## Build and test

    python3 wedo/build.py        # writes wedo/wedo-blocks.html
    python3 wedo/test/test_wedo.py

`index.html` is the source. The protocol (service and characteristic numbers,
commands, device types) follows
[node-poweredup](https://github.com/nathankellenicki/node-poweredup) (MIT) by
Nathan Kellenicki.
