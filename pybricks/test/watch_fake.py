"""A fake pybricks for the Watch readers. Run as a script it takes
{"code", "plugged"} as JSON and prints what the reader prints."""
import contextlib, io, json, os, sys, types

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGGED = {}          # port name -> (kind, device id)


class Done(Exception):
    pass


class Port:
    A, B, C, D, E, F, S1, S2, S3, S4 = "A B C D E F S1 S2 S3 S4".split()


def device(*kinds):
    class Dev:
        def __init__(self, port):
            self.port = port
            self._read(None)

        def _read(self, value):          # a real device raises once unplugged
            if PLUGGED.get(self.port, ("",))[0] not in kinds:
                raise OSError(19)
            return value

        def info(self): return self._read({"id": PLUGGED.get(self.port, ("", 0))[1]})
        def angle(self): return self._read(450)
        def speed(self): return self._read(100)
        def color(self): return self._read("Color.RED")
        def reflection(self): return self._read(48)
        def distance(self, *a): return self._read(230)
        def force(self): return self._read(4.52)
        def pressed(self): return self._read(True)
    return Dev


class Hub:
    class battery:
        def voltage(): return 7900

    class imu:
        def tilt(): return (3, -1)
        def heading(): return -39.4


class NoImu:
    battery = Hub.battery


def run(reader, header, plugged, cycles=1, change=None):
    with open(os.path.join(HERE, "..", "watch", reader)) as fh:
        return run_code(header + fh.read(), plugged, cycles, change)


def run_code(code, plugged, cycles=1, change=None):
    PLUGGED.clear(); PLUGGED.update(plugged)
    count = [0]

    def wait(ms):
        count[0] += 1
        if change:
            change(count[0])
        if count[0] >= cycles:
            raise Done

    mods = {
        "pybricks": {},
        "pybricks.tools": {"wait": wait},
        "pybricks.parameters": {"Port": Port},
        "pybricks.hubs": {"PrimeHub": Hub, "EssentialHub": Hub, "TechnicHub": Hub, "InventorHub": Hub, "EV3Brick": lambda: Hub, "CityHub": NoImu},
        "pybricks.iodevices": {"PUPDevice": device("motor", "color", "dist", "force", "other")},
        "pybricks.pupdevices": {"Motor": device("motor"), "ColorSensor": device("color"),
                                "ColorDistanceSensor": device("color"),
                                "UltrasonicSensor": device("dist"), "ForceSensor": device("force")},
        "pybricks.ev3devices": {"Motor": device("motor"), "ColorSensor": device("color"),
                                "TouchSensor": device("touch"), "UltrasonicSensor": device("dist"),
                                "InfraredSensor": device("ir"), "GyroSensor": device("gyro")},
    }
    for name, attrs in mods.items():
        m = types.ModuleType(name)
        m.__dict__.update(attrs)
        sys.modules[name] = m
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            exec(code, {})
        except Done:
            pass
    return out.getvalue().splitlines()


if __name__ == "__main__":
    job = json.load(sys.stdin)
    print("\n".join(run_code(job["code"], job["plugged"])))
