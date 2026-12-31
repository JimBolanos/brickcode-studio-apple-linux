# Move Hub blocks (beta)

Blocks for the **LEGO Technic Move Hub** (sets 42176, 42214, 42239), run from the
computer over Web Bluetooth. The hub keeps its LEGO firmware.

**Beta:** tried only against a pretend hub. It has not been run on a real one.
First run it with the wheels off the ground: the steering moves end to end to
calibrate.

- Motors A, B (drive) and C (steering), by speed, time or degrees
- Lamps, hub light, tilt, acceleration, temperature, battery
- Sounds play on the computer; an Xbox controller can drive the car
- **Watch**: motors and sensors live

Open `movehub-blocks.html` in Chrome, Chromium or Edge, press **Connect hub**,
then **Run**. Do not pair the hub in the computer's Bluetooth settings.

`index.html` is the source; `movehub-blocks.html` is built from it:

```
python3 movehub/build.py && python3 movehub/test/test_movehub.py
```

## Credits

**Thanks first to Daniele Benedettelli** (Danny's LAB), whose
[TechnicMoveHub](https://github.com/DanieleBenedettelli/TechnicMoveHub) (MIT) showed
how to drive this hub. These blocks would not exist without that work.

Thanks too to **khymerao**, for
[technic-move-hub-web](https://github.com/khymerao/technic-move-hub-web) (MIT), and to
LEGO for publishing the
[LEGO Wireless Protocol](https://lego.github.io/lego-ble-wireless-protocol-docs/).
Motor positions on the hub follow [The Rambling Brick's review](https://ramblingbrick.com/2024/07/28/42176-porsche/).

Not affiliated with the LEGO Group.
