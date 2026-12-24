class _Enum:
    def __init__(self, name, value):
        self._name, self._value = name, value
    def __repr__(self):
        return self._name


class Port:
    A = _Enum("Port.A", "A"); B = _Enum("Port.B", "B")
    C = _Enum("Port.C", "C"); D = _Enum("Port.D", "D")
    E = _Enum("Port.E", "E"); F = _Enum("Port.F", "F")
    S1 = _Enum("Port.S1", "S1"); S2 = _Enum("Port.S2", "S2")
    S3 = _Enum("Port.S3", "S3"); S4 = _Enum("Port.S4", "S4")
    _MOTORS = ("A", "B", "C", "D")


class Stop:
    COAST = _Enum("Stop.COAST", "coast")
    BRAKE = _Enum("Stop.BRAKE", "brake")
    HOLD = _Enum("Stop.HOLD", "hold")


class Direction:
    CLOCKWISE = _Enum("Direction.CLOCKWISE", 1)
    COUNTERCLOCKWISE = _Enum("Direction.COUNTERCLOCKWISE", -1)


class Color:
    NONE = _Enum("Color.NONE", None); BLACK = _Enum("Color.BLACK", "black")
    GRAY = _Enum("Color.GRAY", "gray"); WHITE = _Enum("Color.WHITE", "white")
    RED = _Enum("Color.RED", "red"); ORANGE = _Enum("Color.ORANGE", "orange")
    BROWN = _Enum("Color.BROWN", "brown"); YELLOW = _Enum("Color.YELLOW", "yellow")
    GREEN = _Enum("Color.GREEN", "green"); CYAN = _Enum("Color.CYAN", "cyan")
    BLUE = _Enum("Color.BLUE", "blue"); VIOLET = _Enum("Color.VIOLET", "violet")
    MAGENTA = _Enum("Color.MAGENTA", "magenta")


class Button:
    LEFT = _Enum("Button.LEFT", "left"); RIGHT = _Enum("Button.RIGHT", "right")
    CENTER = _Enum("Button.CENTER", "center")
    UP = _Enum("Button.UP", "up"); DOWN = _Enum("Button.DOWN", "down")
    BEACON = _Enum("Button.BEACON", "beacon")



# The Powered Up side: the Xbox controller, the remote and the hub buttons.
for _n in ("A", "B", "X", "Y", "LB", "RB", "LJ", "RJ", "VIEW", "MENU", "GUIDE",
           "LEFT_PLUS", "LEFT_MINUS", "RIGHT_PLUS", "RIGHT_MINUS", "BLUETOOTH",
           "LEFT_UP", "LEFT_DOWN", "RIGHT_UP", "RIGHT_DOWN"):
    setattr(Button, _n, _Enum("Button." + _n, _n.lower()))

for _n in ("ORANGE", "CYAN", "VIOLET", "MAGENTA"):
    if not hasattr(Color, _n):
        setattr(Color, _n, _Enum("Color." + _n, _n.lower()))


class Side:
    TOP = _Enum("Side.TOP", "top"); BOTTOM = _Enum("Side.BOTTOM", "bottom")
    LEFT = _Enum("Side.LEFT", "left"); RIGHT = _Enum("Side.RIGHT", "right")
    FRONT = _Enum("Side.FRONT", "front"); BACK = _Enum("Side.BACK", "back")


class Icon:
    """Every name pybricks-api has in parameters.Icon, each a 5 x 5 picture."""


for _n in ("UP DOWN LEFT RIGHT ARROW_RIGHT_UP ARROW_RIGHT_DOWN ARROW_LEFT_UP "
           "ARROW_LEFT_DOWN ARROW_UP ARROW_DOWN ARROW_LEFT ARROW_RIGHT HAPPY SAD "
           "EYE_LEFT EYE_RIGHT EYE_LEFT_BLINK EYE_RIGHT_BLINK EYE_RIGHT_BROW "
           "EYE_LEFT_BROW EYE_LEFT_BROW_UP EYE_RIGHT_BROW_UP HEART PAUSE EMPTY FULL "
           "SQUARE TRIANGLE_RIGHT TRIANGLE_LEFT TRIANGLE_UP TRIANGLE_DOWN CIRCLE "
           "CLOCKWISE COUNTERCLOCKWISE TRUE FALSE").split():
    setattr(Icon, _n, _Enum("Icon." + _n, _n))
