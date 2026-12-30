"""Powered Up devices (pybricks-api pupdevices): the motor on six ports,
the SPIKE colour, distance and force sensors, and the Powered Up remote."""
from . import LOG
from .ev3devices import Motor as _EV3Motor, _num
from .parameters import Color, Direction, _Enum
from .hubs import _color


def _port(port):
    if not isinstance(port, _Enum) or repr(port)[5:] not in "ABCDEF" or len(repr(port)) != 6:
        raise ValueError("a Powered Up device needs Port.A to Port.F, got %r" % (port,))
    return repr(port)[5:]


class Motor(_EV3Motor):
    _PORTS = ("A", "B", "C", "D", "E", "F")

    def __init__(self, port, positive_direction=Direction.CLOCKWISE, gears=None,
                 reset_angle=True, profile=None):
        if positive_direction not in (Direction.CLOCKWISE, Direction.COUNTERCLOCKWISE):
            raise TypeError("positive_direction must be a Direction")
        _EV3Motor.__init__(self, port, positive_direction, gears)
        LOG[-1] = ("Motor", self.port, repr(positive_direction))


class _HSV:
    h, s, v = 0, 0, 0


class ColorSensor:
    def __init__(self, port):
        self.port = _port(port); LOG.append(("ColorSensor", self.port))
    def color(self, surface=True):
        LOG.append(("color", self.port)); return Color.NONE
    def reflection(self):
        LOG.append(("reflection", self.port)); return 0
    def ambient(self):
        LOG.append(("ambient", self.port)); return 0
    def hsv(self, surface=True):
        LOG.append(("hsv", self.port)); return _HSV()


class _Lights4:
    def __init__(self, port): self.port = port
    def on(self, brightness):
        _num("brightness", brightness, 0, 100)
        LOG.append(("us_lights", self.port, brightness))
    def off(self): LOG.append(("us_lights_off", self.port))


class UltrasonicSensor:
    def __init__(self, port):
        self.port = _port(port); self.lights = _Lights4(self.port)
        LOG.append(("UltrasonicSensor", self.port))
    def distance(self):
        LOG.append(("distance", self.port)); return 2000
    def presence(self):
        return False


class ForceSensor:
    def __init__(self, port):
        self.port = _port(port); LOG.append(("ForceSensor", self.port))
    def force(self):
        LOG.append(("force", self.port)); return 0.0
    def distance(self):
        return 0.0
    def pressed(self, force=3):
        _num("force", force, 0); LOG.append(("pressed", self.port)); return False
    def touched(self):
        return False


class _RemoteLight:
    def on(self, color): LOG.append(("remote_light", repr(_color(color))))
    def off(self): LOG.append(("remote_light_off",))


class _RemoteButtons:
    def pressed(self):
        LOG.append(("remote_buttons",)); return set()


class Remote:
    def __init__(self, name=None, timeout=10000, connect=True):
        self.light = _RemoteLight(); self.buttons = _RemoteButtons()
        LOG.append(("Remote",))


# ---- the BOOST and WeDo 2.0 sensors (pybricks-api pupdevices)
class _CDLight:
    def __init__(self, port): self.port = port
    def on(self, color): LOG.append(("cds_light", self.port, repr(_color(color))))
    def off(self): LOG.append(("cds_light_off", self.port))


class ColorDistanceSensor:
    def __init__(self, port):
        self.port = _port(port); self.light = _CDLight(self.port)
        LOG.append(("ColorDistanceSensor", self.port))
    def color(self):                      # no surface= argument on this one
        LOG.append(("color", self.port)); return Color.NONE
    def reflection(self):
        LOG.append(("reflection", self.port)); return 0
    def ambient(self):
        LOG.append(("ambient", self.port)); return 0
    def hsv(self):
        LOG.append(("hsv", self.port)); return _HSV()
    def distance(self):
        LOG.append(("cds_distance", self.port)); return 100


class TiltSensor:
    def __init__(self, port):
        self.port = _port(port); LOG.append(("TiltSensor", self.port))
    def tilt(self):
        LOG.append(("tilt_sensor", self.port)); return (0, 0)


class InfraredSensor:
    def __init__(self, port):
        self.port = _port(port); LOG.append(("InfraredSensor", self.port))
    def reflection(self):
        LOG.append(("ir_reflection", self.port)); return 0
    def distance(self):
        LOG.append(("ir_distance", self.port)); return 100
    def count(self):
        LOG.append(("ir_count", self.port)); return 0


class ColorLightMatrix:
    """pybricks-api pupdevices.ColorLightMatrix: 3x3, one colour or nine."""

    def __init__(self, port):
        self.port = _port(port); LOG.append(("ColorLightMatrix", self.port))

    def on(self, color):
        if isinstance(color, (list, tuple)):
            assert len(color) == 9, "the matrix takes nine colours"
            LOG.append(("matrix_pixels", self.port, [str(c) for c in color]))
        else:
            LOG.append(("matrix_on", self.port, str(color)))

    def off(self):
        LOG.append(("matrix_off", self.port))


class DCMotor:
    """pybricks-api pupdevices.DCMotor: a motor without rotation sensors,
    such as the train motor."""

    def __init__(self, port, positive_direction=Direction.CLOCKWISE):
        if positive_direction not in (Direction.CLOCKWISE, Direction.COUNTERCLOCKWISE):
            raise TypeError("positive_direction must be a Direction")
        self.port = _port(port)
        LOG.append(("DCMotor", self.port, repr(positive_direction)))

    def dc(self, duty):
        _num("duty", duty, -100, 100)
        LOG.append(("dc", self.port, duty))

    def stop(self):
        LOG.append(("stop", self.port))

    def brake(self):
        LOG.append(("brake", self.port))
