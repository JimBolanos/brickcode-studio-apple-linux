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


# ---- I2C and analog sensors, as Pybricks 4 offers them on the EV3 ----
MEMORY = {}   # (port name, 7-bit address) -> {register: byte}
MV = {}       # port name -> millivolts


class I2CDevice:
    def __init__(self, port, address):
        if not 0 <= address <= 127:
            raise ValueError("an I2C address has 7 bits: %r" % (address,))
        self.port, self.address = port._value, address

    def read(self, reg=None, length=1):
        table = MEMORY.get((self.port, self.address), {})
        LOG.append(("i2c_read", self.port, self.address, reg, length))
        return bytes(table.get(reg + i, 0) for i in range(length))

    def write(self, reg=None, data=None):
        if not isinstance(data, bytes):
            raise TypeError("I2CDevice.write() takes bytes, got %r" % (data,))
        LOG.append(("i2c_write", self.port, self.address, reg, list(data)))


class AnalogSensor:
    def __init__(self, port, custom=False):
        if not custom:
            raise OSError("no LEGO analog sensor on that port")
        self.port = port._value

    def voltage(self):
        return MV.get(self.port, 0)

    def active(self):
        LOG.append(("active", self.port))

    def passive(self):
        LOG.append(("passive", self.port))
