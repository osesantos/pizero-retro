# Pi Zero retro console on proto boards

Same console as the PCB design, built by hand with the proto board kit. No order needed.
Uses the same GPIO map as `hardware/pcb/README.md` and `config/retrogame-pcb.cfg`.

## What you have
| Part | Spec | Use |
|---|---|---|
| Proto boards | 2.54mm holes, 5 each of 2x8, 3x7, 4x6, 5x7 cm | Main board = 5x7. Button board = 5x7 or 4x6. |
| Headers | 40-pin single row, male and female, 15 pcs | Zero socket (2 female strips), module headers |
| Screw terminals | 5.08mm, 2P and 3P | 5V input |
| Nylon standoffs | M2, hex, 10mm + 6mm thread | Optional, see the note below |
| Jumper wires | 560 pcs | Display and buttons |

Also owned: 18650 single-cell holders (3.7V) and USB-C TP4056 charger boards (5V 1A).

Still to buy or check: 8 tact switches, an ILI9341 module, a MAX98357A breakout, **a 5V boost module (1A or more)**, a slide switch, a small speaker.

## Plan: two boards
- **Board A (5x7, 50x70mm): main board.** Pi Zero on top, headers for the display, the amp, the buttons and the 5V terminal.
- **Board B (4x6 or 5x7): buttons.** D-pad and A/B, connected to board A with 9 jumper wires.

Board A layout (top view, 70mm long side horizontal):

```
 <------------- 70 mm ------------->
 +----------------------------------+  ^
 |  Pi Zero (65 x 30) on 2 female   |  |
 |  strips, header side up          |  |
 |                                  |  50 mm
 |----------------------------------|  |
 | [5V]  [J_AMP 1x7]  [J_DISP 1x9]  |  |
 | [J_BTN 1x9 male]       GND rail  |  v
 +----------------------------------+
```

The Zero uses 30mm of the 50mm width. The other 20mm is for the headers.

## Step 1: make the Zero pluggable
1. Take two 1x20 **male** strips. Push them through the Zero's 2x20 holes, long pins down.
2. Solder them from the top side. The Zero's own holes keep the 2.54mm gap right.
3. Take two 1x20 **female** strips. Put them on board A in two **adjacent** hole rows (2.54mm apart).
4. **Plug the Zero onto the female strips before soldering them.** The Zero acts as a jig. Solder the strips from the back.

> Check pin 1 before you solder: pin 1 (3V3) is the first pin in the row nearest the Zero's SD card corner. Pin 2 (5V) is next to it, in the other row.

## Option A: use a power bank (simplest, start here)
- Plug the power bank into the Zero's **PWR micro-USB** port. No boost, no charger, no switch, no extra wiring.
- Feed the amp's Vin from Zero pin 2 or 4 (5V). Leave the 5V screw terminal empty.
- Use a power bank that gives **1A or more**.
- Many power banks **switch off when the load is small** (under about 50 to 100mA). The Zero with a display usually draws enough, but if it shuts off, use a bank with an "always on" or "low current" mode, or a USB-A cable with the data wires cut and a small dummy load.
- A power bank is bulky, so it is for the prototype. The 18650 build below is for the final handheld.

## Option B: power chain (18650 + TP4056 + boost)
The TP4056 board only charges. Its output is the battery voltage (3.0 to 4.2V), which is too low for the Zero. A **boost module** raises it to 5V.

```
USB-C --> [TP4056 board] --B+/B-----> [18650 holder]
                |
              OUT+/OUT- --> [slide switch on OUT+] --> [boost module IN]
                                                          |
                                                   OUT 5V / GND
                                                          |
                                           board A screw terminal
```

1. **Your board is protected** (listing: "funções de proteção duplas"). Over-discharge cutoff at 3.0V, overcurrent at 3A, charge to 4.2V at up to 1A. Red LED = charging, green = full. Still look at it: 3 small chips and 4 pads (B+, B-, OUT+, OUT-) confirms it.
   - On the first battery connection the protection may be tripped. Plug in 5V USB-C once to wake it.
   - Its output is the battery voltage (about 3.0 to 4.2V), not 5V. That is why the boost module is needed.
2. **Set the boost module to 5.0V with a multimeter before you connect the Zero.** Adjustable modules (like the MT3608) ship at a random voltage. Too high kills the Zero.
3. Pick a boost rated **1A or more**, 5V output.
4. The boost module has no low-battery cutoff. The protection chip on the TP4056 board does that job.
5. Polarity matters. A reversed battery destroys the charger. Check B+ and B- with the multimeter first.
6. You can use the console while it charges. The 5V may dip a little. For long sessions, charge it off.

## Step 2: power and ground
- Screw terminal 2P: **5V** and **GND** from your boost module.
- 5V goes to Zero pins **2** and **4**, and to `J_AMP` Vin.
- Solder a bare wire along one edge as a **GND rail**. Connect Zero pins 6, 9, 14, 20, 25, 30, 34, 39 to it, plus the terminal GND.

> Do not plug the Zero's own USB power in while the 5V terminal feeds it.

## Step 3: wires from the Zero to the headers
Pin numbers are the Zero's physical header pins.

**J_DISP: 1x9 female header (ILI9341)**
| Header pin | Signal | Zero pin | GPIO |
|---|---|---|---|
| 1 | VCC | 1 | 3V3 |
| 2 | GND | GND rail | |
| 3 | CS | 24 | 8 |
| 4 | RST | 22 | 25 |
| 5 | DC | 18 | 24 |
| 6 | SDI | 19 | 10 |
| 7 | SCK | 23 | 11 |
| 8 | LED | 17 | 3V3 |
| 9 | SDO | not connected | |

Check your display module's pin order against this table.

**J_AMP: 1x7 female header (MAX98357A breakout)**
| Header pin | Signal | Connect to |
|---|---|---|
| 1 | Vin | 5V |
| 2 | GND | GND rail |
| 3 | SD | not connected |
| 4 | GAIN | not connected |
| 5 | DIN | Zero pin 40 (GPIO21) |
| 6 | BCLK | Zero pin 12 (GPIO18) |
| 7 | LRC | Zero pin 35 (GPIO19) |

The speaker connects to the module's own terminal. Check your module's pin order.

**J_BTN: 1x9 male header, to board B**
| Header pin | Button | Zero pin | GPIO |
|---|---|---|---|
| 1 | A | 29 | 5 |
| 2 | B | 31 | 6 |
| 3 | Up | 33 | 13 |
| 4 | Down | 32 | 12 |
| 5 | Left | 36 | 16 |
| 6 | Right | 38 | 20 |
| 7 | Start | 13 | 27 |
| 8 | Select | 37 | 26 |
| 9 | GND | GND rail | |

## Step 4: button board (board B)
- One leg of each tact switch goes to a shared GND rail. The diagonal leg goes to its own header pin.
- 10k pull-ups are optional. The Pi's internal pull-ups work.
- Link B to A with 9 jumper wires, `J_BTN` to the matching header on B.

## Step 5: check before power
1. With a multimeter in continuity mode, check that 5V is not shorted to GND.
2. Check that 3V3 (pin 1) is not shorted to GND.
3. Power the Zero **alone first**, with nothing else plugged in.
4. Add the display, then the amp, then the buttons, one at a time.

## Your Pi Zero: v1.3 (no W, no header)
- No Wi-Fi or Bluetooth. For first setup use a **mini-HDMI to HDMI adapter**, a **micro-USB OTG adapter** and a USB keyboard. A USB Wi-Fi dongle works through the OTG port if you want a network.
- No header, so Step 1 (solder two male strips) is required.
- Single core 1GHz (ARMv6). Use the RetroPie image for **Pi Zero / Pi 1**. Expect NES, Game Boy, Game Boy Color, Master System, Mega Drive and most SNES games. PlayStation and N64 are too heavy.
- It draws less power than a Zero 2 W, about 100 to 350mA, so a small 5V boost module (1A) is enough.

## Step 6: software
Same as the main README, with these changes:
- Use `config/retrogame-pcb.cfg` for the buttons.
- For the amp, add to `/boot/config.txt`: `dtoverlay=hifiberry-dac` and `dtoverlay=i2s-mmap` (from memory, verify).

## Standoffs
The nylon standoffs are M2. The Zero's holes are about 2.75mm, so M2 fits with some slack. A female header is about 8.5mm tall, and the standoff body is 10mm. That is a little taller than the socket, so measure before you fix them. Do not force the Zero onto pins to reach a standoff.
