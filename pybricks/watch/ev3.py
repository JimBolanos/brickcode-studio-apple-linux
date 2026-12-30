# Watch reader for the EV3. Sent through the REPL.
# The page sets MODES first. One "@W;" line per cycle.
from pybricks.ev3devices import (ColorSensor, GyroSensor, InfraredSensor,
                                 Motor, TouchSensor, UltrasonicSensor)
from pybricks.hubs import EV3Brick
from pybricks.parameters import Port
from pybricks.tools import wait

SENSORS = (("touch", TouchSensor), ("color", ColorSensor), ("dist", UltrasonicSensor),
           ("gyro", GyroSensor), ("ir", InfraredSensor))


def read(n, kind, d):
    if kind == "motor":
        return "%d,%d" % (d.angle(), d.speed())
    if kind == "touch":
        return "%d" % d.pressed()
    if kind == "color":
        if MODES.get(n) == "reflect":
            return "%d" % d.reflection()
        return str(d.color()).split(".")[-1]
    if kind == "gyro":
        return "%d" % d.angle()
    return "%d" % d.distance()


# the EV3 has no device id here: try each class until one accepts the port
def probe(port, kinds):
    for kind, cls in kinds:
        try:
            return [kind, cls(port)]
        except OSError:
            pass


def watch():
    hub = EV3Brick()
    ports = [(n, getattr(Port, n), (("motor", Motor),)) for n in "ABCD"]
    ports += [(n, getattr(Port, "S" + n), SENSORS) for n in "1234"]
    devs, tick = {}, 0
    while True:
        line = "@W"
        for n, port, kinds in ports:
            cell = n
            try:
                d = devs.get(n)
                if d is None and tick % 15 == 0:
                    d = devs[n] = probe(port, kinds)
                if d:
                    mode = MODES.get(n)
                    cell += "," + (mode if mode == "reflect" and d[0] == "color" else d[0])
                    cell += "," + read(n, d[0], d[1])
            except OSError:
                devs.pop(n, None)
                cell = n
            line += ";" + cell
        print(line + ";hub,%d" % hub.battery.voltage())
        tick += 1
        wait(100)


watch()
