from . import LOG


def wait(time):
    if not isinstance(time, (int, float)) or isinstance(time, bool):
        raise TypeError("wait() takes a number of milliseconds, got %r" % (time,))
    if time < 0:
        raise ValueError("wait() cannot take a negative time: %r" % (time,))
    LOG.append(("wait", time))


class StopWatch:
    def __init__(self):
        self._t = 0
    def time(self):
        return self._t
    def reset(self):
        self._t = 0


class Matrix:
    """pybricks.tools.Matrix, as display.icon() is given one: rows of numbers."""
    def __init__(self, rows):
        rows = [list(r) for r in rows]
        if not rows or any(len(r) != len(rows[0]) for r in rows):
            raise ValueError("every row of a Matrix needs the same length")
        for r in rows:
            for v in r:
                if isinstance(v, bool) or not isinstance(v, (int, float)):
                    raise TypeError("a Matrix holds numbers, got %r" % (v,))
        self.rows = rows
