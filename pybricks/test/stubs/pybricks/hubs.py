from . import LOG, DRAW
from .ev3devices import _num
from .parameters import Color, _Enum


def _color(c):
    if not isinstance(c, _Enum) or not repr(c).startswith("Color."):
        raise TypeError("expected a Color, got %r" % (c,))
    return c


class _Light:
    def on(self, color):  LOG.append(("light_on", repr(_color(color))))
    def off(self):        LOG.append(("light_off",))


class _Speaker:
    def beep(self, frequency=500, duration=100):
        _num("frequency", frequency, 0); _num("duration", duration)
        LOG.append(("beep", frequency, duration))

    def play_notes(self, notes, tempo=120):
        notes = list(notes)
        for n in notes:
            if not isinstance(n, str):
                raise TypeError("every note must be a string, got %r" % (n,))
        _num("tempo", tempo, 1)
        LOG.append(("play_notes", notes, tempo))

    def volume(self, *args):
        if args:
            _num("volume", args[0], 0, 100)
            LOG.append(("volume", args[0]))
            return None
        return 100


class _Screen:
    width, height = 178, 128

    def clear(self):
        LOG.append(("screen_clear",))
        DRAW.append(("clear",))

    def load_image(self, source):
        from .media.ev3dev import ImageFile
        if not (isinstance(source, _Enum) and repr(source).startswith("ImageFile.")):
            raise TypeError("expected an ImageFile, got %r" % (source,))
        LOG.append(("load_image", repr(source)))
        DRAW.append(("clear",))

    def print(self, *args, **kw):
        LOG.append(("screen_print",) + tuple(str(a) for a in args))

    def draw_text(self, x, y, text, text_color=Color.BLACK, background_color=None):
        _num("x", x); _num("y", y)
        LOG.append(("draw_text", x, y, str(text)))

    def draw_box(self, x1, y1, x2, y2, r=0, fill=False, color=Color.BLACK):
        for n, v in (("x1", x1), ("y1", y1), ("x2", x2), ("y2", y2)):
            _num(n, v)
        LOG.append(("draw_box", x1, y1, x2, y2, bool(fill)))
        DRAW.append(("box", x1, y1, x2, y2, bool(fill), repr(color)))

    def draw_circle(self, x, y, r, fill=False, color=Color.BLACK):
        _num("x", x); _num("y", y); _num("r", r, 0)
        LOG.append(("draw_circle", x, y, r, bool(fill)))
        DRAW.append(("circle", x, y, r, bool(fill), repr(color)))

    def draw_line(self, x1, y1, x2, y2, width=1, color=Color.BLACK):
        for n, v in (("x1", x1), ("y1", y1), ("x2", x2), ("y2", y2)):
            _num(n, v)
        LOG.append(("draw_line", x1, y1, x2, y2))
        DRAW.append(("line", x1, y1, x2, y2, width, repr(color)))

    def draw_pixel(self, x, y, color=Color.BLACK):
        LOG.append(("draw_pixel", x, y))


class _Keypad:
    def pressed(self):
        LOG.append(("buttons_pressed",))
        return set()


class _Battery:
    def voltage(self): return 8000
    def current(self): return 100


class EV3Brick:
    def __init__(self):
        self.light = _Light(); self.speaker = _Speaker()
        self.screen = _Screen(); self.buttons = _Keypad()
        self.battery = _Battery()
        LOG.append(("EV3Brick",))



# ---- the SPIKE Prime and Robot Inventor hub (pybricks-api hubs.PrimeHub,
# _common.LightMatrix, ColorLight, IMU, Keypad)
def _side(s, allowed=None):
    from .parameters import Side
    if not (isinstance(s, _Enum) and repr(s).startswith("Side.")):
        raise TypeError("expected a Side, got %r" % (s,))
    if allowed and repr(s)[5:] not in allowed:
        raise ValueError("this takes Side.%s, got %r" % (" / Side.".join(allowed), s))
    return s


class _Matrix5:
    def _rc(self, row, column):
        _num("row", row, 0, 4); _num("column", column, 0, 4)

    def icon(self, icon):
        from .tools import Matrix
        if isinstance(icon, Matrix):
            LOG.append(("display_icon", icon.rows))
        elif isinstance(icon, _Enum) and repr(icon).startswith("Icon."):
            LOG.append(("display_icon", repr(icon)))
        else:
            raise TypeError("display.icon() takes an Icon or a Matrix, got %r" % (icon,))

    def text(self, text, on=500, off=50):
        if not isinstance(text, str):
            raise TypeError("display.text() takes a str, got %r" % (text,))
        LOG.append(("display_text", text))

    def number(self, number):
        _num("number", number, -99, 99)
        LOG.append(("display_number", number))

    def pixel(self, row, column, brightness=100):
        self._rc(row, column); _num("brightness", brightness, 0, 100)
        LOG.append(("display_pixel", row, column, brightness))

    def off(self):
        LOG.append(("display_off",))

    def orientation(self, up):
        _side(up, ("TOP", "BOTTOM", "LEFT", "RIGHT"))
        LOG.append(("display_orientation", repr(up)))


class _HubLight:
    def on(self, color): LOG.append(("hub_light_on", repr(_color(color))))
    def off(self):       LOG.append(("hub_light_off",))


class _HubButtons:
    def pressed(self):
        LOG.append(("hub_buttons",))
        return set()


class _IMU:
    def tilt(self, calibrated=True):
        LOG.append(("tilt",)); return (0, 0)
    def heading(self):
        LOG.append(("heading",)); return 0.0
    def reset_heading(self, angle):
        _num("angle", angle); LOG.append(("reset_heading", angle))
    def up(self, calibrated=True):
        from .parameters import Side
        LOG.append(("up",)); return Side.TOP


class PrimeHub:
    _NAME = "PrimeHub"

    def __init__(self, top_side=None, front_side=None):
        self.display = _Matrix5(); self.light = _HubLight()
        self.speaker = _Speaker(); self.buttons = _HubButtons()
        self.imu = _IMU(); self.battery = _Battery()
        LOG.append((self._NAME,))


class InventorHub(PrimeHub):
    _NAME = "InventorHub"


class TechnicHub:
    """pybricks-api hubs.TechnicHub: a light, an IMU, a battery and one button
    (which stops the program). No light matrix, no speaker."""

    def __init__(self, top_side=None, front_side=None):
        self.light = _HubLight(); self.imu = _IMU()
        self.buttons = _HubButtons(); self.battery = _Battery()
        LOG.append(("TechnicHub",))


class _MoveIMU:
    """The Move Hub's IMU: up(), tilt() and acceleration(), no heading."""
    def tilt(self):
        LOG.append(("tilt",)); return (0, 0)
    def up(self):
        from .parameters import Side
        LOG.append(("up",)); return Side.TOP
    def acceleration(self):
        LOG.append(("acceleration",)); return (0, 0, 9810)


class EssentialHub:
    """pybricks-api hubs.EssentialHub: a light, an IMU, a battery, a charger and
    one button (which stops the program). No screen, no speaker."""

    def __init__(self, top_side=None, front_side=None):
        self.light = _HubLight(); self.imu = _IMU()
        self.buttons = _HubButtons(); self.battery = _Battery()
        LOG.append(("EssentialHub",))


class MoveHub:
    """pybricks-api hubs.MoveHub (LEGO BOOST): a light, a small IMU, a battery
    and one button (which stops the program). No light matrix, no speaker,
    no yaw angle. Its firmware has no floats, so a float handed to the hub
    is refused here too."""

    def __init__(self, top_side=None, front_side=None):
        self.light = _HubLight(); self.imu = _MoveIMU()
        self.buttons = _HubButtons(); self.battery = _Battery()
        LOG.append(("MoveHub",))


class CityHub:
    """pybricks-api hubs.CityHub: a light, a battery and one button (which
    stops the program). No IMU, no light matrix, no speaker."""

    def __init__(self):
        self.light = _HubLight(); self.buttons = _HubButtons(); self.battery = _Battery()
        LOG.append(("CityHub",))
