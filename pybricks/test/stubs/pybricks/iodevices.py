from . import LOG
from .ev3devices import _num
from .parameters import Button, _Enum

_NAMES = ("A", "B", "X", "Y", "LB", "RB", "LJ", "RJ", "VIEW", "MENU", "GUIDE",
          "UP", "DOWN", "LEFT", "RIGHT")


class _Pad:
    def __init__(self, owner):
        self.owner = owner

    def pressed(self):
        LOG.append(("xbox_pressed",))
        return set()


class XboxController:
    """Shaped like pybricks.iodevices.XboxController: an unconnected one has
    nothing pressed, sticks at (0, 0) and triggers at 0."""

    def __init__(self, joystick_deadzone=10, name=None, timeout=10000, connect=True):
        self.buttons = _Pad(self)
        LOG.append(("XboxController",))

    def joystick_left(self):
        LOG.append(("joystick_left",))
        return (0, 0)

    def joystick_right(self):
        LOG.append(("joystick_right",))
        return (0, 0)

    def triggers(self):
        LOG.append(("triggers",))
        return (0, 0)

    def rumble(self, power=100, duration=200, count=1, delay=100):
        _num("power", power, 0, 100); _num("duration", duration, 0, 2500)
        LOG.append(("rumble", power, duration))
