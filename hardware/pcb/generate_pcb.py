#!/usr/bin/env python3
"""Generate the Pi Zero retro console PCB (KiCad 10, pcbnew python API). All through-hole.

Front: buttons + display header. Back: Pi Zero socket, amp module socket, pull-ups, 5V header.
Steps: place parts -> export DSN -> Freerouting -> import SES -> GND zones -> save.
Usage: python3 generate_pcb.py <freerouting-cli>
"""
import subprocess
import sys
from pathlib import Path

import pcbnew
from pcbnew import FromMM as mm, VECTOR2I

FP = Path("/usr/share/kicad/footprints")
OUT = Path(__file__).parent
FREEROUTING = sys.argv[1]

PIN_NETS = {
    1: "+3V3", 17: "+3V3", 2: "+5V", 4: "+5V",
    6: "GND", 9: "GND", 14: "GND", 20: "GND", 25: "GND", 30: "GND", 34: "GND", 39: "GND",
    24: "DISP_CS", 22: "DISP_RST", 18: "DISP_DC", 19: "DISP_MOSI", 23: "DISP_SCK",
    12: "I2S_BCLK", 35: "I2S_LRCLK", 40: "I2S_DIN",
    29: "BTN_A", 31: "BTN_B", 33: "BTN_UP", 32: "BTN_DOWN",
    36: "BTN_LEFT", 38: "BTN_RIGHT", 13: "BTN_START", 37: "BTN_SELECT",
}

b = pcbnew.BOARD()
nets = {}


def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(b, name)
        b.Add(n)
        nets[name] = n
    return nets[name]


def load(lib, name, ref, value, x, y, rot=0, back=False):
    f = pcbnew.FootprintLoad(str(FP / f"{lib}.pretty"), name)
    f.SetReference(ref)
    f.SetValue(value)
    f.SetPosition(VECTOR2I(mm(x), mm(y)))
    b.Add(f)
    if back:
        f.Flip(f.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
    f.SetOrientationDegrees(rot)
    return f


def connect(f, mapping):
    for p in f.Pads():
        n = mapping.get(p.GetNumber())
        if n:
            p.SetNet(net(n))


def text(s, x, y, size=1.0, back=False, angle=0):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetPosition(VECTOR2I(mm(x), mm(y)))
    t.SetLayer(pcbnew.B_SilkS if back else pcbnew.F_SilkS)
    t.SetTextSize(VECTOR2I(mm(size), mm(size)))
    if back:
        t.SetMirrored(True)
    t.SetTextAngleDegrees(angle)
    b.Add(t)


def pad_labels(f, labels, dy, back=False, angle=90, dx=0):
    for p in f.Pads():
        lab = labels.get(p.GetNumber())
        if lab:
            text(lab, p.GetPosition().x / 1e6 + dx, p.GetPosition().y / 1e6 + dy, 0.8, back, angle)


def line(x1, y1, x2, y2, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(VECTOR2I(mm(x1), mm(y1)))
    s.SetEnd(VECTOR2I(mm(x2), mm(y2)))
    s.SetLayer(layer)
    s.SetWidth(mm(w))
    b.Add(s)


def rect(x1, y1, x2, y2, layer, w=0.15):
    for a, c in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
        line(*a, *c, layer=layer, w=w)


W, H = 136, 54
rect(0, 0, W, H, pcbnew.Edge_Cuts, 0.1)

# --- Pi Zero socket on the back; the Zero sits under the board, header side up ---
ZX, ZY = 36.0, 12.0
# flipped to the back, rotation 270 puts pin 1 left, pin 2 above it, pin 3 right (as seen from the front)
J_PI = load("Connector_PinSocket_2.54mm", "PinSocket_2x20_P2.54mm_Vertical", "J1", "Pi Zero 2x20", 0, 0, 270, back=True)
pos = {q.GetNumber(): q.GetPosition() for q in J_PI.Pads()}
assert pos["1"].x < pos["39"].x and pos["2"].y < pos["1"].y and pos["3"].x > pos["1"].x
xs = [q.GetPosition().x for q in J_PI.Pads()]
ys = [q.GetPosition().y for q in J_PI.Pads()]
J_PI.SetPosition(J_PI.GetPosition() + VECTOR2I(mm(ZX + 32.5) - (min(xs) + max(xs)) // 2,
                                               mm(ZY + 3.5) - (min(ys) + max(ys)) // 2))
connect(J_PI, {str(k): v for k, v in PIN_NETS.items()})
rect(ZX, ZY, ZX + 65, ZY + 30, pcbnew.B_SilkS)
text("Pi Zero (header side up)", ZX + 32.5, ZY + 18, 1.0, back=True)
for dx in (3.5, 61.5):
    for dy in (3.5, 26.5):
        load("MountingHole", "MountingHole_2.7mm_M2.5", f"H{int(dx)}{int(dy)}", "M2.5", ZX + dx, ZY + dy).Reference().SetVisible(False)

# --- ILI9341 display header on the front: VCC GND CS RESET DC MOSI SCK LED MISO ---
J_DISP = load("Connector_PinSocket_2.54mm", "PinSocket_1x09_P2.54mm_Vertical", "J2", "ILI9341", ZX + 12.2, 8, 90)
connect(J_DISP, {"1": "+3V3", "2": "GND", "3": "DISP_CS", "4": "DISP_RST", "5": "DISP_DC",
                 "6": "DISP_MOSI", "7": "DISP_SCK", "8": "+3V3"})
pad_labels(J_DISP, dict(zip("123456789", ("VCC", "GND", "CS", "RST", "DC", "SDI", "SCK", "LED", "SDO"))), -4.2)

# --- buttons on the front (6mm tact, 4 legs) ---
BUTTONS = {
    "UP": (19, 16), "DOWN": (19, 36), "LEFT": (8, 26), "RIGHT": (30, 26),
    "A": (126, 22), "B": (114, 32), "START": (78, 47), "SELECT": (62, 47),
}
for i, (name, (x, y)) in enumerate(BUTTONS.items(), 1):
    f = load("Button_Switch_THT", "SW_PUSH_6mm", f"SW{i}", name, x - 3.25, y - 2.25)
    connect(f, {"1": f"BTN_{name}", "2": "GND"})
    text(name, x, y - 6.5, 0.8)

# --- 10k pull-ups on the back (vertical axial) ---
for i, name in enumerate(BUTTONS):
    r = load("Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P2.54mm_Vertical", f"R{i + 1}", "10k",
             101 + 3.6 * i, 4.5, 90, back=True)
    connect(r, {"1": "+3V3", "2": f"BTN_{name}"})
    r.Reference().SetVisible(False)
text("10k pull-ups", 112, 10, 0.8, back=True)

# --- MAX98357A breakout module on the back: Vin GND SD GAIN DIN BCLK LRC ---
J_AMP = load("Connector_PinSocket_2.54mm", "PinSocket_1x07_P2.54mm_Vertical", "J3", "MAX98357A", 25, 45, 90, back=True)
connect(J_AMP, {"1": "+5V", "2": "GND", "5": "I2S_DIN", "6": "I2S_BCLK", "7": "I2S_LRCLK"})
pad_labels(J_AMP, dict(zip("1234567", ("Vin", "GND", "SD", "GAIN", "DIN", "BCLK", "LRC"))), 4.2, back=True)

J_PWR = load("Connector_PinSocket_2.54mm", "PinSocket_1x02_P2.54mm_Vertical", "J4", "5V in", 128, 44, 0, back=True)
connect(J_PWR, {"1": "+5V", "2": "GND"})
pad_labels(J_PWR, {"1": "5V", "2": "GND"}, 0, back=True, angle=0, dx=4)
text("Pi Zero retro console", 105, 49, 1.2)

# M3 screw holes in the four corners
for i, (x, y) in enumerate(((4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)), 1):
    load("MountingHole", "MountingHole_3.2mm_M3", f"HC{i}", "M3", x, y).Reference().SetVisible(False)

for n in ("+5V", "+3V3", "GND"):
    net(n)

ds = b.GetDesignSettings()
ds.m_NetSettings.GetDefaultNetclass().SetTrackWidth(mm(0.3))
ds.m_NetSettings.GetDefaultNetclass().SetClearance(mm(0.2))
power = pcbnew.NETCLASS("Power")
power.SetTrackWidth(mm(0.4))
power.SetClearance(mm(0.2))
ds.m_NetSettings.SetNetclass("Power", power)
ds.m_NetSettings.SetNetclassPatternAssignment("+5V", "Power")

dsn, ses = OUT / "route.dsn", OUT / "route.ses"
pcbnew.ExportSpecctraDSN(b, str(dsn))
subprocess.run([FREEROUTING, "-de", str(dsn), "-do", str(ses), "-mp", "30"], check=True)
pcbnew.ImportSpecctraSES(b, str(ses))

for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK" and t.GetWidth() < mm(0.2):
        t.SetWidth(mm(0.2))

for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(nets["GND"])
    z.SetMinThickness(mm(0.25))
    z.SetLocalClearance(mm(0.3))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in ((0.5, 0.5), (W - 0.5, 0.5), (W - 0.5, H - 0.5), (0.5, H - 0.5)):
        ol.Append(mm(x), mm(y))
    b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())

b.Save(str(OUT / "pizero_retro.kicad_pcb"))
print("saved", OUT / "pizero_retro.kicad_pcb")
