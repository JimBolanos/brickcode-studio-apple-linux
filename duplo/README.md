# DUPLO train control (beta)

A control panel for the **DUPLO train 10874** (10875 uses the same train base),
in one page, over Web Bluetooth. The train keeps its LEGO firmware.

**Beta:** tried only against a pretend train. It has not been run on a real one.
The 2025 trains (10427, 10428) are a different design and are not supported.

- Speed lever and stop, five sounds, the light colour
- Colour sensor, speed sensor and battery
- Keyboard: arrows, space, H. Xbox controller: D-pad, B, A

Turn the train on and, while its light blinks white, open `duplo-control.html`
in Chrome, Chromium or Edge and press **Connect train**. Do not pair it in the
computer's Bluetooth settings.

```
python3 duplo/test/test_duplo.py
```

## Credits

Command formats from [node-poweredup](https://github.com/nathankellenicki/node-poweredup)
by Nathan Kellenicki (MIT). See also the
[Pybricks DUPLO train project](https://pybricks.com/project/control-the-duplo-train/).

Not affiliated with the LEGO Group.
