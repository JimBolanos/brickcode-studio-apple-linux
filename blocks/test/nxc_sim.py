#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Run the NXC the editor writes against a pretend I2C bus.

nbc only says that a program compiles. This turns the same program into C++,
where every I2C transaction is recorded and every read comes from a table, so a
test can check the bytes that go out and the numbers that come back. It knows
just the part of NXC that the sensor blocks use."""

import os
import re
import subprocess

PRELUDE = r"""
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <string>
#include <vector>
typedef uint8_t byte; typedef int16_t s16; typedef int32_t s32; typedef uint32_t u32;
struct Bytes {
    std::vector<byte> v;
    Bytes() {}
    Bytes(int n) : v(n, 0) {}
    Bytes(std::initializer_list<int> l) { for (int x : l) v.push_back((byte)x); }
    byte &operator[](int i) { if (i >= (int)v.size()) v.resize(i + 1, 0); return v[i]; }
};
static std::map<int, byte> MEM[256];   // MEM[address][register]
static int RAW = 0;                    // analog reading, 0..1023
static bool DEAD = false;              // nothing answers on the bus
using std::string;
static int StrLen(const string &s) { return (int)s.size(); }
static int StrIndex(const string &s, int i) { return (unsigned char)s[i]; }
static string NumToStr(long v) { return std::to_string(v); }
static void SetSensorLowspeed(int port) { printf("LOWSPEED %d\n", port); }
static bool I2CBytes(int port, Bytes &out, byte &count, Bytes &in) {
    if (out.v.size() > 16 || count > 16) { printf("TOO LONG\n"); return false; }
    if (DEAD) return false;
    int a = out[0], r = out[1];
    if (count == 0) {
        printf("W %02X %02X", a, r);
        for (size_t i = 2; i < out.v.size(); i++) { printf(" %02X", out.v[i]); MEM[a][r + i - 2] = out.v[i]; }
        printf("\n");
        return true;
    }
    in.v.clear();
    for (int i = 0; i < count; i++) in.v.push_back(MEM[a].count(r + i) ? MEM[a][r + i] : 0);
    return true;
}
static int waits = 0;
static void Wait(int ms) { if (++waits > 2000) { printf("HANG\n"); exit(0); } }
static void NumOut(int x, int line, long long v) { printf("OUT %lld\n", v); }
static int Sin(int deg) { return (int)lround(100 * sin(deg * M_PI / 180)); }
static void SetSensorType(int p, int t) { printf("TYPE %d %d\n", p, t); }
static void SetSensorMode(int p, int m) { printf("MODE %d %d\n", p, m); }
static int SensorRaw(int p) { return RAW; }
static void SetSensorNXTSumoEyes(int p, bool isLong) { printf("SUMO %d %d\n", p, isLong ? 1 : 0); }
static int SensorNXTSumoEyes(int p) {
    int v = RAW * 100 / 1023;
    if (v > 30 && v < 36) return 2;
    if (v > 63 && v < 69) return 3;
    if (v > 74 && v <= 80) return 1;
    return 0;
}
enum { IN_1, IN_2, IN_3, IN_4 };
enum { LCD_LINE1 = 56, LCD_LINE2 = 48 };
enum { SENSOR_TYPE_LIGHT_INACTIVE = 6, SENSOR_MODE_RAW = 0 };
enum { NXTSE_ZONE_NONE, NXTSE_ZONE_FRONT, NXTSE_ZONE_LEFT, NXTSE_ZONE_RIGHT };
"""


def to_cpp(nxc):
    """The few places where NXC is not C++, and NXC's shorter int and long."""
    s = nxc
    s = re.sub(r"\bsafecall\s+", "", s)
    s = re.sub(r"\btask\s+main\s*\(\s*\)", "void task_main()", s)
    s = re.sub(r"\bunsigned\s+long\b", "u32", s)
    s = re.sub(r"\blong\b", "s32", s)
    s = re.sub(r"\bint\b", "s16", s)
    s = re.sub(r"\bbyte\s*&\s*(\w+)\[\]", r"Bytes &\1", s)
    s = re.sub(r"\bbyte\s+(\w+)\[\]", r"Bytes \1", s)
    s = re.sub(r"\bbyte\s+(\w+)\[(\d+)\];", r"Bytes \1(\2);", s)
    s = re.sub(r"#include\s+\S+", "", s)
    return s


def run(nxc, work, mem=None, raw=0, dead=False):
    """The lines the program printed. mem is {address: {register: [bytes]}}."""
    setup = ["RAW = %d;" % raw, "DEAD = %s;" % ("true" if dead else "false")]
    for address, regs in (mem or {}).items():
        for register, data in regs.items():
            for i, value in enumerate(data):
                setup.append("MEM[%d][%d] = %d;" % (address, register + i, value))
    src = (PRELUDE + to_cpp(nxc) +
           "\nint main() {\n    %s\n    task_main();\n    return 0;\n}\n" % "\n    ".join(setup))
    cpp, exe = os.path.join(work, "sim.cpp"), os.path.join(work, "sim")
    with open(cpp, "w") as fh:
        fh.write(src)
    r = subprocess.run(["g++", "-std=c++17", "-w", "-o", exe, cpp], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("g++: " + r.stderr[:600])
    return subprocess.run([exe], capture_output=True, text=True, timeout=20).stdout.splitlines()
