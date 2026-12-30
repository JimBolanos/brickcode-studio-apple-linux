# Watch reader for the Pybricks Powered Up hubs. Sent through the REPL.
# The page imports Hub and sets PORTS and MODES first. One "@W;" line per cycle.
import pybricks.pupdevices as pup
from pybricks.iodevices import PUPDevice
from pybricks.parameters import Port
from pybricks.tools import wait

# device id: kind, class
KINDS = {37: ("color", "ColorDistanceSensor"), 61: ("color", "ColorSensor"),
         62: ("dist", "UltrasonicSensor"), 63: ("force", "ForceSensor")}
for i in (38, 46, 47, 48, 49, 65, 75, 76):
    KINDS[i] = ("motor", "Motor")


def read(n, kind, d):
    mode = MODES.get(n)
    if kind == "motor":
        return "%d,%d" % (d.angle(), d.speed())
    if kind == "color":
        if mode == "reflect":
            return "%d" % d.reflection()
        return str(d.color()).split(".")[-1]
    if kind == "dist":
        return "%d" % d.distance()
    return "%.1f" % d.force()


def probe(port):
    i = PUPDevice(port).info()["id"]
    kind, cls = KINDS.get(i, ("other", None))
    return [kind, getattr(pup, cls)(port) if cls else None, i]


def watch():
    hub = Hub()
    devs, tick = {}, 0
    while True:
        line = "@W"
        for n in PORTS:
            cell = n
            try:
                d = devs.get(n)
                if d is None and tick % 10 == 0:
                    d = devs[n] = probe(getattr(Port, n))
                if d and d[1]:
                    mode = MODES.get(n)
                    cell += "," + (mode if mode == "reflect" and d[0] == "color" else d[0])
                    cell += "," + read(n, d[0], d[1])
                elif d:
                    cell += ",other,%d" % d[2]
                    if tick % 10 == 0:
                        devs.pop(n)
            except OSError:
                devs.pop(n, None)
                cell = n
            line += ";" + cell
        line += ";hub,%d" % hub.battery.voltage()
        if hasattr(hub, "imu"):
            tilt = hub.imu.tilt()
            line += ",%d,%d,%d" % (tilt[0], tilt[1], hub.imu.heading())
        print(line)
        tick += 1
        wait(100)


watch()
