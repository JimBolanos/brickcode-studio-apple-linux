#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The HiTechnic and mindsensors blocks of the EV3 page.

They talk to the sensors themselves (I2CDevice and AnalogSensor), so each
case gives the stubs the register bytes or millivolts a sensor would give,
runs the generated program, and checks the number it prints and what it
writes. Every program also goes through the page's own mpy-cross, the
compiler Run on EV3 uses.

Nothing here has met a real sensor: the registers are the ones in the
ev3dev drivers and in mindsensors' own Python library.
"""

import io
import os
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "stubs"))

import pybricks                                   # noqa: E402
from pybricks import iodevices                    # noqa: E402
from gen import PAGE, HEAD, dev, xml, blk, pr, chain   # noqa: E402

bad = 0


def check(name, ok, detail=""):
    global bad
    if ok:
        print("%-34s OK" % name)
    else:
        bad += 1
        print("%-34s FALLO  %s" % (name, detail))


def le(value, size=2):
    return (value & ((1 << 8 * size) - 1)).to_bytes(size, "little")


def be(value, size=2):
    return (value & ((1 << 8 * size) - 1)).to_bytes(size, "big")


def at(address, regs, port="S1"):
    return {(port, address): regs}


def one(kind, block, fields=None, values=None):
    """A device of that kind on S1, and one block that uses it."""
    f = {"DEV": "x"}
    f.update(fields or {})
    return [dev(kind, "x", "S1")], blk(block, f, values)


def execute(source, memory=None, mv=None):
    pybricks.reset_log()
    iodevices.MEMORY.clear()
    for key, regs in (memory or {}).items():
        table = iodevices.MEMORY.setdefault(key, {})
        for reg, data in regs.items():
            for i, byte in enumerate(data):
                table[reg + i] = byte
    iodevices.MV.clear()
    iodevices.MV.update(mv or {})
    exec(compile(source, "<generated>", "exec"), {"__name__": "__main__"})
    return [list(e) for e in pybricks.LOG]


def printed(log):
    return [e[1] for e in log if e[0] == "screen_print"]


def writes(log):
    return [e[1:] for e in log if e[0] == "i2c_write"]


# name, kind, block, fields, memory, millivolts, printed
VALUES = [
    ("ht colour number", "htcolor", "pb_ht_color", {}, at(1, {0x42: b"\x05"}), {}, "5"),
    ("ht colour red", "htcolor", "pb_ht_rgb", {"WHAT": "0"}, at(1, {0x43: bytes([210, 20, 30])}), {}, "210"),
    ("ht colour blue", "htcolor", "pb_ht_rgb", {"WHAT": "2"}, at(1, {0x43: bytes([210, 20, 30])}), {}, "30"),
    ("ht compass", "htcompass", "pb_ht_compass", {}, at(1, {0x44: le(271)}), {}, "271"),
    ("ht accel positive", "htaccel", "pb_ht_accel", {"AXIS": "0"},
     at(1, {0x42: bytes([50, 0, 0, 1, 0, 0])}), {}, "201"),
    ("ht accel negative", "htaccel", "pb_ht_accel", {"AXIS": "2"},
     at(1, {0x42: bytes([0, 0, 0xCE, 0, 0, 2])}), {}, "-198"),
    ("ht angle", "htangle", "pb_ht_angle", {"WHAT": "ANGLE"}, at(1, {0x42: bytes([150, 1])}), {}, "301"),
    ("ht total angle negative", "htangle", "pb_ht_angle", {"WHAT": "TOTAL"},
     at(1, {0x44: be(-100000, 4)}), {}, "-100000"),
    ("ht angle speed", "htangle", "pb_ht_angle", {"WHAT": "SPEED"}, at(1, {0x48: be(-75)}), {}, "-75"),
    ("ht seeker AC", "htseeker", "pb_ht_seek", {"WHAT": "AC"}, at(8, {0x49: b"\x07"}), {}, "7"),
    ("ht seeker DC", "htseeker", "pb_ht_seek", {"WHAT": "DC"}, at(8, {0x42: b"\x03"}), {}, "3"),
    ("ht seeker AC eye 5", "htseeker", "pb_ht_strength", {"N": "5", "WHAT": "AC"},
     at(8, {0x49: bytes([5, 1, 2, 3, 4, 99])}), {}, "99"),
    ("ht seeker DC eye 1", "htseeker", "pb_ht_strength", {"N": "1", "WHAT": "DC"},
     at(8, {0x42: bytes([5, 11, 2, 3, 4, 5, 6])}), {}, "11"),
    ("ht pressure", "htbaro", "pb_ht_baro", {"WHAT": "PRESS"}, at(1, {0x44: be(29921)}), {}, "29.921"),
    ("ht temperature below zero", "htbaro", "pb_ht_baro", {"WHAT": "TEMP"}, at(1, {0x42: be(-53)}), {}, "-5.3"),
    ("ht pir negative", "htpir", "pb_ht_pir", {}, at(1, {0x42: bytes([0xF6])}), {}, "-10"),
    ("ht ir receiver ch 3 blue", "htirrec", "pb_ht_irrec", {"CH": "3", "OUT": "1"},
     at(1, {0x42: bytes([0, 0, 0, 0, 0, 0x9C, 0, 0])}), {}, "-100"),
    ("ht gyro still", "htgyro", "pb_ht_gyro", {}, {}, {"S1": 2400}, "0"),
    ("ht eopd long", "hteopd", "pb_ht_eopd", {"WHAT": "long"}, {}, {"S1": 800}, "40"),
    ("ht eopd short", "hteopd", "pb_ht_eopd", {"WHAT": "short"}, {}, {"S1": 1250}, "50"),
    ("ht force", "htforce", "pb_ht_force", {}, {}, {"S1": 2500}, "511"),
    ("ht magnetic", "htmag", "pb_ht_mag", {}, {}, {"S1": 5000}, "1023"),

    ("ms tilt level", "msimu", "pb_ms_imu", {"WHAT": "TILT", "AXIS": "0"}, at(0x11, {0x42: bytes([0, 0, 0])}), {}, "0"),
    ("ms tilt 30", "msimu", "pb_ms_imu", {"WHAT": "TILT", "AXIS": "1"}, at(0x11, {0x42: bytes([0, 64, 0])}), {}, "30"),
    ("ms tilt -30", "msimu", "pb_ms_imu", {"WHAT": "TILT", "AXIS": "2"}, at(0x11, {0x42: bytes([0, 0, 192])}), {}, "-30"),
    ("ms tilt -90", "msimu", "pb_ms_imu", {"WHAT": "TILT", "AXIS": "0"}, at(0x11, {0x42: bytes([128, 0, 0])}), {}, "-90"),
    ("ms acceleration", "msimu", "pb_ms_imu", {"WHAT": "ACCEL", "AXIS": "1"}, at(0x11, {0x47: le(-981)}), {}, "-0.981"),
    ("ms gyro", "msimu", "pb_ms_imu", {"WHAT": "GYRO", "AXIS": "2"}, at(0x11, {0x57: le(8000)}), {}, "70.0"),
    ("ms magnetic", "msimu", "pb_ms_imu", {"WHAT": "MAG", "AXIS": "0"}, at(0x11, {0x4D: le(-321)}), {}, "-321"),
    ("ms compass", "msimu", "pb_ms_compass", {}, at(0x11, {0x4B: le(359)}), {}, "359"),
    ("ms angle negative", "msangle", "pb_ms_angle", {"WHAT": "ANGLE"}, at(0x18, {0x42: le(-7200, 4)}), {}, "-7200"),
    ("ms angle speed", "msangle", "pb_ms_angle", {"WHAT": "SPEED"}, at(0x18, {0x4A: le(-120)}), {}, "-120"),
    ("ms ir object", "msirtemp", "pb_ms_irtemp", {"WHAT": "TARGET"}, at(0x15, {0x44: le(3650)}), {}, "36.5"),
    ("ms ir room", "msirtemp", "pb_ms_irtemp", {"WHAT": "AMBIENT"}, at(0x15, {0x42: le(2150)}), {}, "21.5"),
    ("ms line steering", "msline", "pb_ms_line", {}, at(1, {0x42: bytes([0xD8])}), {}, "-40"),
    ("ms line eye 8", "msline", "pb_ms_line_eye", {"N": "8"}, at(1, {0x49: bytes([1, 2, 3, 4, 5, 6, 7, 88])}), {}, "88"),
    ("ms array eye 1", "mslsa", "pb_ms_array_eye", {"N": "1"}, at(0x0A, {0x42: bytes([77])}), {}, "77"),
    ("ms laser distance", "msdist", "pb_ms_dist", {}, at(1, {0x42: le(1234)}), {}, "1234"),
    ("ms pressure absolute", "mspress", "pb_ms_press", {"WHAT": "ABS"}, at(0x0C, {0x43: le(101)}), {}, "101"),
    ("ms pressure gauge", "mspress", "pb_ms_press", {"WHAT": "REL"}, at(0x0C, {0x45: le(-12)}), {}, "-12"),
    ("ms touchmux 1 of 1+2", "mstouchmux", "pb_ms_touch", {"N": "1"}, {}, {"S1": 3000}, "True"),
    ("ms touchmux 3 of 1+2", "mstouchmux", "pb_ms_touch", {"N": "3"}, {}, {"S1": 3000}, "False"),
    ("ms mux touch ch 2", "mssmux", "pb_ms_mux_touch", {"CH": "2"}, at(0x51, {0x54: b"\x01"}), {}, "True"),
    ("ms mux colour ch 1", "mssmux", "pb_ms_mux_value", {"CH": "1", "WHAT": "COLOR"}, at(0x50, {0x54: b"\x05"}), {}, "5"),
    ("ms mux distance ch 3", "mssmux", "pb_ms_mux_value", {"CH": "3", "WHAT": "DISTANCE"}, at(0x52, {0x54: le(255)}), {}, "25.5"),
    ("ms mux gyro negative", "mssmux", "pb_ms_mux_value", {"CH": "1", "WHAT": "ANGLE"}, at(0x50, {0x54: le(-90)}), {}, "-90"),
    ("ms servo battery", "msservo", "pb_ms_servo_batt", {}, at(0x58, {0x62: bytes([162])}), {}, "5994"),
    # older firmware keeps the voltage in 0x41 (ev3dev driver, modes V3 and OLD)
    ("ms servo battery old firmware", "msservo", "pb_ms_servo_batt", {}, at(0x58, {0x41: bytes([170])}), {}, "6290"),
    ("ms grove analog", "msgrove", "pb_ms_grove_value", {}, at(0x21, {0x44: le(700)}), {}, "700"),
    ("ms grove is on", "msgrove", "pb_ms_grove_on", {}, at(0x21, {0x44: le(700)}), {}, "True"),
    ("ms grove is off", "msgrove", "pb_ms_grove_on", {}, at(0x21, {0x44: le(20)}), {}, "False"),
    ("ms numpad key 5", "mspad", "pb_ms_key", {"KEY": "5"}, at(0x5A, {0x00: le(0x0080)}), {}, "True"),
    ("ms numpad key star not held", "mspad", "pb_ms_key", {"KEY": "*"}, at(0x5A, {0x00: le(0x0080)}), {}, "False"),
    ("ms numpad number 4", "mspad", "pb_ms_number", {}, at(0x5A, {0x00: le(0x0800)}), {}, "4"),
    ("ms numpad no number", "mspad", "pb_ms_number", {}, at(0x5A, {0x00: le(0x0100)}), {}, "-1"),
    ("ms voltmeter", "msvolt", "pb_ms_volt", {}, at(0x13, {0x43: le(9000)}), {}, "9000"),
    ("ms current negative", "msamp", "pb_ms_amp", {}, at(0x14, {0x43: le(-500)}), {}, "-500"),
    ("ms sumo eyes long range", "mssumo", "pb_ms_sumo", {"RANGE": "True"}, {}, {"S1": 1700}, "1700"),
    ("ms line position", "msline", "pb_ms_line_info", {"WHAT": "0x43"}, at(1, {0x43: bytes([45])}), {}, "45"),
    ("ms line eyes", "msline", "pb_ms_line_info", {"WHAT": "0x44"}, at(1, {0x44: bytes([0xF0])}), {}, "240"),
    ("ms camera count", "mscam", "pb_ms_cam_count", {}, at(1, {0x42: bytes([2])}), {}, "2"),
    ("ms camera object x", "mscam", "pb_ms_cam_object", {"N": "2", "WHAT": "X"},
     at(1, {0x42: bytes([2]), 0x48: bytes([3, 10, 20, 30, 60])}), {}, "20"),
    ("ms camera object height", "mscam", "pb_ms_cam_object", {"N": "2", "WHAT": "HEIGHT"},
     at(1, {0x42: bytes([2]), 0x48: bytes([3, 10, 20, 30, 60])}), {}, "40"),
    ("ms camera object missing", "mscam", "pb_ms_cam_object", {"N": "5", "WHAT": "X"},
     at(1, {0x42: bytes([2])}), {}, "0"),
    ("ms rfid tag", "msrfid", "pb_ms_rfid", {}, at(0x11, {0x44: le(0x12345678, 4)}), {}, "305419896"),
    ("ms ps2 up pressed", "mspsp", "pb_ms_psp_button", {"BTN": "4"}, at(1, {0x42: bytes([0xEF, 0xBF])}), {}, "True"),
    ("ms ps2 triangle not held", "mspsp", "pb_ms_psp_button", {"BTN": "12"},
     at(1, {0x42: bytes([0xEF, 0xBF])}), {}, "False"),
    ("ms ps2 left stick up", "mspsp", "pb_ms_psp_stick", {"SIDE": "0", "AXIS": "1"},
     at(1, {0x44: bytes([255, 0, 128, 64])}), {}, "-100"),
    ("ms ps2 right stick y", "mspsp", "pb_ms_psp_stick", {"SIDE": "1", "AXIS": "1"},
     at(1, {0x44: bytes([255, 0, 128, 64])}), {}, "-50"),
    ("ms ps2 up pressure", "mspsp", "pb_ms_psp_pressure", {"BTN": "4"}, at(1, {0x4A: bytes([255])}), {}, "100"),
    ("ms ps2 square pressure", "mspsp", "pb_ms_psp_pressure", {"BTN": "15"}, at(1, {0x55: bytes([51])}), {}, "20"),
    ("ms motor mux angle", "msmmx", "pb_ms_mmx_angle", {"M": "2"}, at(3, {0x66: le(-360, 4)}), {}, "-360"),
    ("ms finger seen", "msfinger", "pb_ms_finger", {}, at(0x31, {0x42: bytes([3])}), {}, "3"),
    ("ms fingers saved", "msfinger", "pb_ms_finger_count", {}, at(0x31, {0x45: bytes([7])}), {}, "7"),
    ("grove light raw 1023", "msgrove", "pb_ms_grove_sensor", {"WHAT": "LIGHT"}, at(0x21, {0x44: le(1023)}), {}, "100"),
    ("grove sound raw 512", "msgrove", "pb_ms_grove_sensor", {"WHAT": "SOUND"}, at(0x21, {0x44: le(512)}), {}, "50"),
    ("grove water raw 0", "msgrove", "pb_ms_grove_sensor", {"WHAT": "WATER"}, at(0x21, {0x44: le(0)}), {}, "100"),
    ("grove temp raw 256", "msgrove", "pb_ms_grove_sensor", {"WHAT": "TEMP"}, at(0x21, {0x44: le(256)}), {}, "3.8"),
    ("grove temp raw 512", "msgrove", "pb_ms_grove_sensor", {"WHAT": "TEMP"}, at(0x21, {0x44: le(512)}), {}, "25.0"),
    ("grove temp raw 0", "msgrove", "pb_ms_grove_sensor", {"WHAT": "TEMP"}, at(0x21, {0x44: le(0)}), {}, "0"),
    ("grove joy raw 798", "msgrove", "pb_ms_grove_sensor", {"WHAT": "JOY"}, at(0x21, {0x44: le(798)}), {}, "100"),
    ("grove joy raw 206", "msgrove", "pb_ms_grove_sensor", {"WHAT": "JOY"}, at(0x21, {0x44: le(206)}), {}, "-100"),
    ("grove joy raw 1023", "msgrove", "pb_ms_grove_sensor", {"WHAT": "JOY"}, at(0x21, {0x44: le(1023)}), {}, "0"),
    ("grove gas raw 700", "msgrove", "pb_ms_grove_sensor", {"WHAT": "GAS"}, at(0x21, {0x44: le(700)}), {}, "700"),
    ("grove ph raw 1023", "msgrove", "pb_ms_grove_sensor", {"WHAT": "PH"}, at(0x21, {0x44: le(1023)}), {}, "5000"),
    ("grove button is at 1023", "msgrove", "pb_ms_grove_is", {"WHAT": "BUTTON"}, at(0x21, {0x44: le(1023)}), {}, "True"),
    ("grove ir is at 1023", "msgrove", "pb_ms_grove_is", {"WHAT": "IR"}, at(0x21, {0x44: le(1023)}), {}, "False"),
    ("grove ir is at 0", "msgrove", "pb_ms_grove_is", {"WHAT": "IR"}, at(0x21, {0x44: le(0)}), {}, "True"),
    ("grove joypress is at 798", "msgrove", "pb_ms_grove_is", {"WHAT": "JOYPRESS"}, at(0x21, {0x44: le(798)}), {}, "False"),
]

# name, kind, block, fields, number inputs, writes as [port, address, register, bytes]
ACTIONS = [
    ("ht compass begin cal", "htcompass", "pb_ht_compass_cal", {"WHAT": "BEGIN"}, {}, [["S1", 1, 0x41, [0x43]]]),
    ("ht compass end cal", "htcompass", "pb_ht_compass_cal", {"WHAT": "END"}, {}, [["S1", 1, 0x41, [0]]]),
    ("ht angle reset", "htangle", "pb_ht_angle_reset", {}, {}, [["S1", 1, 0x41, [0x52]]]),
    ("ms compass begin cal", "msimu", "pb_ms_compass_cal", {"WHAT": "BEGIN"}, {}, [["S1", 0x11, 0x41, [ord("C")]]]),
    ("ms compass end cal", "msimu", "pb_ms_compass_cal", {"WHAT": "END"}, {}, [["S1", 0x11, 0x41, [ord("c")]]]),
    ("ms angle reset", "msangle", "pb_ms_angle_reset", {}, {}, [["S1", 0x18, 0x41, [ord("r")]]]),
    ("ms line calibrate white", "msline", "pb_ms_cal", {"WHAT": "W"}, {}, [["S1", 1, 0x41, [ord("W")]]]),
    ("ms array calibrate black", "mslsa", "pb_ms_cal", {"WHAT": "B"}, {}, [["S1", 0x0A, 0x41, [ord("B")]]]),
    ("ms servo position", "msservo", "pb_ms_servo_pos", {"SERVO": "1"}, {"US": 1500},
     [["S1", 0x58, 0x42, [0xDC, 0x05]]]),
    ("ms servo 8 position clamped", "msservo", "pb_ms_servo_pos", {"SERVO": "8"}, {"US": 9000},
     [["S1", 0x58, 0x50, [0xC4, 0x09]]]),
    ("ms servo continuous -50", "msservo", "pb_ms_servo_run", {"SERVO": "2"}, {"PCT": -50},
     [["S1", 0x58, 0x44, [0xE2, 0x04]]]),
    ("ms servo movement speed", "msservo", "pb_ms_servo_speed", {"SERVO": "3"}, {"SPEED": 10},
     [["S1", 0x58, 0x54, [10]]]),
    ("ms servo off", "msservo", "pb_ms_servo_off", {"SERVO": "4"}, {},
     [["S1", 0x58, 0x48, [0, 0]]]),
    ("pf motor A forward 5", "mspf", "pb_ms_pf_run", {"CH": "1", "OUT": "1"}, {"SPEED": 5},
     [["S1", 0x24, 0x42, [1, 1, 1, 5]], ["S1", 0x24, 0x41, [ord("G")]]]),
    ("pf motor B reverse clamped", "mspf", "pb_ms_pf_run", {"CH": "2", "OUT": "2"}, {"SPEED": -50},
     [["S1", 0x24, 0x42, [2, 2]], ["S1", 0x24, 0x46, [2, 7]], ["S1", 0x24, 0x41, [ord("G")]]]),
    ("pf both brake", "mspf", "pb_ms_pf_brake", {"CH": "4", "OUT": "0"}, {},
     [["S1", 0x24, 0x42, [4, 0, 3, 0, 3, 0]], ["S1", 0x24, 0x41, [ord("G")]]]),
    ("grove output on", "msgrove", "pb_ms_grove_out", {"WHAT": "True"}, {}, [["S1", 0x21, 0x42, [3]]]),
    ("grove output off", "msgrove", "pb_ms_grove_out", {"WHAT": "False"}, {}, [["S1", 0x21, 0x42, [2]]]),
    ("grove i2c write", "msgrove", "pb_ms_grove_write", {}, {"ADDRESS": 82, "REGISTER": 15, "VALUE": 3},
     [["S1", 0x21, 0x41, [ord("T")]], ["S1", 0x21, 0x42, [4]], ["S1", 0x21, 0x6A, [82, 1, 15]],
      ["S1", 0x21, 0x6D, [3]]]),
    ("ms matrix letter", "msmatrix", "pb_ms_matrix_char", {"CHAR": "A"}, {},
     [["S1", 0x11, 0x42, [2, 0, 65]], ["S1", 0x11, 0x41, [ord("F")]]]),
    ("ms matrix dot", "msmatrix", "pb_ms_matrix_dot", {"ROW": "2", "COL": "3", "ON": "1"}, {},
     [["S1", 0x11, 0x45, [2, 3, 1]], ["S1", 0x11, 0x41, [ord("P")]]]),
    ("ms matrix letter not in the font", "msmatrix", "pb_ms_matrix_char", {"CHAR": "\u00f1"}, {},
     [["S1", 0x11, 0x42, [2, 0, ord("?")]], ["S1", 0x11, 0x41, [ord("F")]]]),
    ("ms matrix clear", "msmatrix", "pb_ms_matrix_clear", {}, {},
     [["S1", 0x11, 0x42, [2, 0, 32]], ["S1", 0x11, 0x41, [ord("F")]]]),
    ("ms rgb led 60", "msrgb", "pb_ms_rgb", {}, {"LED": 60, "R": 300, "G": 2, "B": 3},
     [["S1", 0x16, 0x41, [ord("S"), 255, 2, 3, 59, 1]]]),
    ("ms rfid forget", "msrfid", "pb_ms_rfid_clear", {}, {}, [["S1", 0x11, 0x41, [ord("C")]]]),
    ("ms camera lines", "mscam", "pb_ms_cam_mode", {"WHAT": "LINES"}, {},
     [["S1", 1, 0x41, [ord(c)]] for c in "DXLE"]),
    ("ms nxtcam5 objects", "mscam", "pb_ms_cam5_mode", {"WHAT": "B"}, {}, [["S1", 1, 0x41, [ord("B")]]]),
    ("ms nxtcam5 faces", "mscam", "pb_ms_cam5_mode", {"WHAT": "F"}, {}, [["S1", 1, 0x41, [ord("F")]]]),
    ("ms nxtcam5 eyes", "mscam", "pb_ms_cam5_mode", {"WHAT": "e"}, {}, [["S1", 1, 0x41, [ord("e")]]]),
    ("ms matrix row", "msmatrix", "pb_ms_matrix_line", {"WHICH": "row", "N": "3"}, {"BITS": 255},
     [["S1", 0x11, 0x45, [3, 0, 255]], ["S1", 0x11, 0x41, [ord("R")]]]),
    ("ms matrix column", "msmatrix", "pb_ms_matrix_line", {"WHICH": "column", "N": "5"}, {"BITS": 129},
     [["S1", 0x11, 0x45, [0, 5, 129]], ["S1", 0x11, 0x41, [ord("C")]]]),
    ("ms matrix heart", "msmatrix", "pb_ms_matrix_symbol", {"NAME": "HEART"}, {},
     [w for row, bits in enumerate((0x00, 0x66, 0xFF, 0xFF, 0xFF, 0x7E, 0x3C, 0x18))
      for w in (["S1", 0x11, 0x45, [row, 0, bits]], ["S1", 0x11, 0x41, [ord("R")]])]),
    ("ms matrix number", "msmatrix", "pb_ms_matrix_number", {}, {"N": 7},
     [["S1", 0x11, 0x42, [2, 0, ord("7")]], ["S1", 0x11, 0x41, [ord("F")]]]),
    ("ms matrix word", "msmatrix", "pb_ms_matrix_word", {"TEXT": "OK"}, {},
     [["S1", 0x11, 0x42, [2, 0, ord("O")]], ["S1", 0x11, 0x41, [ord("F")]],
      ["S1", 0x11, 0x42, [2, 0, ord("K")]], ["S1", 0x11, 0x41, [ord("F")]]]),
    ("ms matrix mirror", "msmatrix", "pb_ms_matrix_mirror", {}, {}, [["S1", 0x11, 0x41, [ord("V")]]]),
    ("ms line snapshot", "msline", "pb_ms_line_do", {"WHAT": "S"}, {}, [["S1", 1, 0x41, [ord("S")]]]),
    ("ms line sleep", "msline", "pb_ms_line_do", {"WHAT": "D"}, {}, [["S1", 1, 0x41, [ord("D")]]]),
    ("ms motor mux run back", "msmmx", "pb_ms_mmx_run", {"M": "1"}, {"SPEED": -50},
     [["S1", 3, 0x42, [0, 0, 0, 0, 0xCE, 0, 0, 0x81]]]),
    ("ms motor mux turn back", "msmmx", "pb_ms_mmx_turn", {"M": "2"}, {"DEG": -360, "SPEED": 50},
     [["S1", 3, 0x4A, [0x98, 0xFE, 0xFF, 0xFF, 0xCE, 0, 0, 0x9D]]]),
    ("ms motor mux stop both", "msmmx", "pb_ms_mmx_stop", {"M": "3", "HOW": "FLOAT"}, {},
     [["S1", 3, 0x41, [ord("c")]]]),
    ("ms motor mux reset", "msmmx", "pb_ms_mmx_reset", {"M": "2"}, {}, [["S1", 3, 0x41, [ord("s")]]]),
    ("ms finger learn", "msfinger", "pb_ms_finger_learn", {}, {"N": 5},
     [["S1", 0x31, 0x44, [5]], ["S1", 0x31, 0x41, [ord("E")]]]),
    ("ms finger forget", "msfinger", "pb_ms_finger_delete", {}, {"N": 2},
     [["S1", 0x31, 0x44, [2]], ["S1", 0x31, 0x41, [ord("D")]]]),
    ("ms finger forget all", "msfinger", "pb_ms_finger_clear", {}, {}, [["S1", 0x31, 0x41, [ord("R")]]]),
]

NEW = ("pb_ht_", "pb_ms_", "pb_dev_ht", "pb_dev_ms")


def main():
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        page = br.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        page.goto(PAGE)
        page.wait_for_function("window.__ready === true")
        page.wait_for_timeout(250)

        def load(devs, body):
            return page.evaluate("x => window.__load(x)", xml(body, devs))

        def compiles(source):
            return page.evaluate("s => window.__compile(s).then(r => r.status === 0 && !!r.mpy)", source)

        def run(name, devs, body, memory=None, mv=None):
            """The log of the generated program, or None after reporting why not."""
            try:
                source = load(devs, body)
                if "# ERROR" in source:
                    raise RuntimeError(source)
                if not compiles(source):
                    raise RuntimeError("mpy-cross refused it:\n" + source)
                return execute(source, memory, mv)
            except Exception as e:                  # noqa: BLE001
                check(name, False, "%s: %s" % (type(e).__name__, str(e)[:900]))
                return None

        for name, kind, block, fields, memory, mv, want in VALUES:
            devs, b = one(kind, block, fields)
            log = run(name, devs, pr(b), memory, mv)
            if log is not None:
                check(name, printed(log) == [want], "printed %s, wanted %s" % (printed(log), want))

        for name, kind, block, fields, values, want in ACTIONS:
            devs, b = one(kind, block, fields, values)
            log = run(name, devs, b, at(1, {}))
            if log is not None:
                check(name, writes(log) == want, "wrote %s, wanted %s" % (writes(log), want))

        devs, b = one("msrgb", "pb_ms_rgb_off")
        log = run("ms rgb all off", devs, b)
        if log is not None:
            w = writes(log)
            check("ms rgb all off", len(w) == 60 and w[0][3] == [ord("S"), 0, 0, 0, 0, 0]
                  and w[-1][3] == [ord("S"), 0, 0, 0, 59, 1], w[:2] + w[-2:])

        # the PS2 receiver is started once
        devs, b = one("mspsp", "pb_ms_psp_button", {"BTN": "4"})
        log = run("ms ps2 starts once", devs, chain(pr(b), pr(b)))
        if log is not None:
            check("ms ps2 starts once", writes(log) == [["S1", 1, 0x41, [ord("I")]]], writes(log))

        # the camera starts tracking objects the first time it is asked
        devs, b = one("mscam", "pb_ms_cam_count")
        log = run("ms camera starts once", devs, chain(pr(b), pr(b)))
        if log is not None:
            check("ms camera starts once",
                  [chr(x[3][0]) for x in writes(log)] == list("DABEJKJK"), writes(log))

        # SumoEyes: long range is the passive side, as mindsensors' own EV3 block does it
        for name, value, side in (("ms sumo long is passive", "True", "passive"),
                                  ("ms sumo short is active", "False", "active")):
            devs, b = one("mssumo", "pb_ms_sumo", {"RANGE": value})
            log = run(name, devs, pr(b))
            if log is not None:
                check(name, [side, "S1"] in log, log)

        # an NXTCam5 mode is kept: reading does not start the old tracking over it
        devs, b = one("mscam", "pb_ms_cam_count")
        face = blk("pb_ms_cam5_mode", {"DEV": "x", "WHAT": "F"})
        log = run("nxtcam5 mode is kept", devs, chain(face, pr(b)))
        if log is not None:
            check("nxtcam5 mode is kept",
                  [chr(x[3][0]) for x in writes(log)] == list("FJK"), writes(log))

        # the Grove digital light sensor is powered once, then only read
        devs, b = one("msgrove", "pb_ms_grove_sensor", {"WHAT": "DLIGHT"})
        ir = blk("pb_ms_grove_sensor", {"DEV": "x", "WHAT": "DLIGHT_IR"})
        log = run("grove digital light", devs, chain(pr(b), pr(ir)), at(0x21, {0x4A: le(1234), 0x4C: le(56)}))
        if log is not None:
            check("grove digital light", printed(log) == ["1234", "56"]
                  and [x[2:] for x in writes(log)] == [
                      [0x41, [ord("T")]], [0x42, [4]], [0x6A, [82, 1, 128]], [0x6D, [3]],
                      [0x41, [ord("P")]], [0x43, [50]], [0x47, [82, 4, 0x8C]], [0x41, [ord("R")]]],
                  (printed(log), writes(log)))

        # the keypad gets mindsensors' touch settings before it is read
        devs, b = one("mspad", "pb_ms_number")
        log = run("numpad set up", devs, pr(b))
        if log is not None:
            w = writes(log)
            check("numpad set up", [x[2] for x in w] == [0x41, 0x4A, 0x52, 0x5C, 0x2B, 0x7B, 0x7D]
                  and w[3][3] == [0x0B, 0x20, 0x0C], w)

        # a Grove I2C register: the adapter is set up once, then only read
        devs, b = one("msgrove", "pb_ms_grove_read", values={"ADDRESS": 82, "REGISTER": 15})
        log = run("grove i2c read", devs, chain(pr(b), pr(b)), at(0x21, {0x4A: b"\xd3"}))
        if log is not None:
            check("grove i2c read", printed(log) == ["211", "211"] and writes(log) == [
                ["S1", 0x21, 0x41, [ord("P")]], ["S1", 0x21, 0x42, [4]], ["S1", 0x21, 0x47, [82, 1, 15]],
                ["S1", 0x21, 0x41, [ord("R")]]], (printed(log), writes(log)))

        # ---- the port splitter ----
        wait = blk("pb_wait", values={"MS": 1})
        source = load([dev("mssplit", "s", "S1"), dev("msimu", "a", "S1"), dev("msangle", "b", "S1"),
                       dev("mssmux", "c", "S1")], pr(blk("pb_ms_compass", {"DEV": "a"})))
        check("splitter shares a port", "# ERROR" not in source and not page.evaluate("window.__warnings()")
              and compiles(source) and "# Port S1: a mindsensors port splitter" in source
              and "\ns = " not in source, source)
        if "# ERROR" not in source:
            log = execute(source, at(0x11, {0x4B: le(90)}))
            check("splitter program runs", printed(log) == ["90"], log)
        source = load([dev("mssplit", "s", "S1"), dev("htcolor", "a", "S1"), dev("htcompass", "b", "S1")], wait)
        check("splitter: same address", "cannot share port S1: both answer at I2C address 1" in source
              and len(page.evaluate("window.__warnings()")) == 3, source)
        source = load([dev("mssplit", "s", "S1"), dev("htgyro", "a", "S1")], wait)
        check("splitter: analog refused", "a cannot go on the port splitter" in source, source)
        source = load([dev("mssplit", "s", "S1"), dev("touch", "a", "S1")], wait)
        check("splitter: LEGO refused", "a cannot go on the port splitter" in source, source)
        source = load([dev("msimu", "a", "S1"), dev("msangle", "b", "S1")], wait)
        check("no splitter, one per port", "# ERROR: port S1 is used by a and b." in source, source)

        # the gyro takes its zero again when asked
        devs, b = one("htgyro", "pb_ht_gyro_cal")
        log = run("ht gyro calibrate", devs, b, mv={"S1": 2400})
        if log is not None:
            check("ht gyro calibrate", sum(1 for e in log if e == ["wait", 10]) == 40,
                  "the zero should be taken at the start and again: %s" % log[:5])

        # the pressure sensor is set to kPa, with one atmosphere as its gauge zero
        devs, b = one("mspress", "pb_ms_press", {"WHAT": "ABS"})
        log = run("ms pressure set up", devs, pr(b))
        if log is not None:
            check("ms pressure set up", writes(log) == [["S1", 0x0C, 0x41, [ord("k")]],
                                                        ["S1", 0x0C, 0x47, [101, 0]]], writes(log))

        # a mux channel is switched to its mode once, not at every reading
        devs, b = one("mssmux", "pb_ms_mux_value", {"CH": "1", "WHAT": "REFLECT"})
        touch = blk("pb_ms_mux_touch", {"DEV": "x", "CH": "2"})
        log = run("ms mux switches once", devs, chain(pr(b), pr(b), pr(touch)))
        if log is not None:
            check("ms mux switches once",
                  writes(log) == [["S1", 0x50, 0x52, [0]], ["S1", 0x51, 0x52, [0x0F]]], writes(log))

        # several sensors at once: each helper is written once
        devs = [dev("brick", "ev3"), dev("htaccel", "a", "S1"), dev("htbaro", "b", "S2"),
                dev("msimu", "c", "S3"), dev("mssmux", "d", "S4")]
        body = chain(pr(blk("pb_ht_accel", {"DEV": "a", "AXIS": "0"})),
                     pr(blk("pb_ht_baro", {"DEV": "b", "WHAT": "TEMP"})),
                     pr(blk("pb_ms_imu", {"DEV": "c", "WHAT": "TILT", "AXIS": "0"})),
                     pr(blk("pb_ms_mux_value", {"DEV": "d", "CH": "1", "WHAT": "ANGLE"})))
        log = run("four sensors together", devs, body)
        if log is not None:
            source = page.evaluate("window.__code()")
            check("four sensors together",
                  len(printed(log)) == 4 and source.count("def read_int(") == 1
                  and source.count("import I2CDevice") == 1, source)

        # a port can still only have one thing on it
        source = load([dev("touch", "a", "S1"), dev("htcolor", "b", "S1")], blk("pb_wait", values={"MS": 1}))
        warns = page.evaluate("window.__warnings()")
        check("port used twice", "# ERROR: port S1" in source and len(warns) == 2, warns)

        # every new block can be opened and used from the toolbox
        shapes = page.evaluate("""() => {
          const types = Object.keys(Blockly.Blocks).filter(t => /^pb_(ht|ms|dev_ht|dev_ms)/.test(t));
          const ws = Blockly.getMainWorkspace();
          const inBox = [];
          ws.options.languageTree.contents.forEach(c => (c.contents || []).forEach(b => b.type && inBox.push(b.type)));
          return { types: types, missing: types.filter(t => inBox.indexOf(t) < 0),
                   cats: ws.options.languageTree.contents.map(c => [c.name, c.colour || ""]) };
        }""")
        check("36 devices in the toolbox",
              sum(1 for t in shapes["types"] if t.startswith("pb_dev_")) == 36 and not shapes["missing"],
              shapes)
        cats = dict((c[0], c[1]) for c in shapes["cats"])
        check("HiTechnic is light blue", cats.get("HiTechnic", "").upper() == "#6EA8FE"
              and "mindsensors" in cats, cats)
        height = page.evaluate("""() => [...document.querySelectorAll('.blocklyToolboxCategoryLabel')]
            .filter(e => e.textContent === 'mindsensors')[0].getBoundingClientRect().height""")
        check("mindsensors fits on one line", height < 20, height)
        check("no page errors", not errors, errors)
        br.close()

    # the hub pages keep their own toolboxes: none of this appears on them
    for other in ("inventor", "spike", "technic", "boost", "essential", "city"):
        br_ok = True
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            page = br.new_page()
            page.goto(PAGE.replace("pybricks-blocks.html", other + "-blocks.html"))
            page.wait_for_function("window.__ready === true")
            found = page.evaluate("""() => Object.keys(Blockly.Blocks).filter(
                t => /^pb_(ht|ms|dev_ht|dev_ms)/.test(t))""")
            br_ok = not found
            br.close()
        check("not on the %s page" % other, br_ok, found)

    print("\nFALLOS: %d" % bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
