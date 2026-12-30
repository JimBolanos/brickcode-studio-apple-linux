#!/usr/bin/env python3
"""Runs the two Watch readers against a fake pybricks and checks the lines."""
import sys
sys.dont_write_bytecode = True      # the repo keeps no new caches
from watch_fake import PLUGGED, run

PUP = 'from pybricks.hubs import PrimeHub as Hub\nPORTS = "ABCDEF"\nMODES = {}\n'
plugged = {"A": ("motor", 49), "B": ("other", 2), "C": ("color", 61),
           "D": ("force", 63), "E": ("dist", 62)}
got = run("pup.py", PUP, plugged)
assert got == [
    "@W;A,motor,450,100;B,other,2;C,color,RED;D,force,4.5;E,dist,230;F;hub,7900,3,-1,-39"]
assert "C,reflect,48" in run("pup.py", PUP.replace("{}", '{"C": "reflect"}'), plugged)[0]


def unplug(n):
    if n == 1:
        del PLUGGED["C"]


lines = run("pup.py", PUP, {"C": ("color", 61)}, cycles=2, change=unplug)
assert lines[1].split(";")[3] == "C", lines

# a City Hub: two ports, no IMU; a train motor and a BOOST colour sensor
CITY = 'from pybricks.hubs import CityHub as Hub\nPORTS = "AB"\nMODES = {}\n'
assert run("pup.py", CITY, {"A": ("other", 2), "B": ("color", 37)}) == [
    "@W;A,other,2;B,color,RED;hub,7900"]


EV3 = "MODES = {}\n"
plugged = {"A": ("motor", 0), "S1": ("touch", 0), "S3": ("color", 0), "S4": ("dist", 0)}
assert run("ev3.py", EV3, plugged) == [
    "@W;A,motor,450,100;B;C;D;1,touch,1;2;3,color,RED;4,dist,230;hub,7900"]
assert "3,reflect,48" in run("ev3.py", 'MODES = {"3": "reflect"}\n', plugged)[0]


def plug_late(n):
    if n == 1:
        PLUGGED["S2"] = ("gyro", 0)


assert "2,gyro,450" in run("ev3.py", EV3, {}, cycles=16, change=plug_late)[-1]
print("watch readers: OK")
