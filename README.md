# RRU2 RF SX1255

This is an M.2 RF card for the M17 Remote Radio Unit v2 (RRU v2). The card
has the Semtech SX1255 transceiver for the 400 MHz to 510 MHz band. You can
replace the card with a card for a different band or a different chip. The
mainboard with the Raspberry Pi CM4 or CM5 stays the same. You can also use
the card without the RRU.

Revision A.

## Status

Ready to order. The board has not been made or tested yet, so treat the first
order as a prototype.

## Block diagram

```mermaid
flowchart LR
    M2["M.2 key E edge connector<br/>3.3 V, 5 V, SPI, I2S,<br/>ID_SD/ID_SC, GPIO, 10 MHz reference"]

    EEPROM["AT24C32D ID EEPROM<br/>Raspberry Pi HAT format"]
    PLL["ADF4002 PLL"]
    VCXO["32 MHz VCXO"]
    SX["SX1255 transceiver"]
    AMP["HMC374 TX driver"]
    LPF["LFCN-490+ low-pass filter"]
    ATT["2x PE4312<br/>digital step attenuator"]
    TXC["U.FL TX"]
    RXC["U.FL RX"]

    M2 -- "ID_SD, ID_SC" --> EEPROM
    M2 -- "SPI, SX_CS" --> SX
    M2 -- "SPI, ATT_LE1, ATT_LE2" --> ATT
    M2 -- "SPI, PLL_LE" --> PLL
    PLL -- "MUXOUT" --> M2
    M2 <-->|"I2S"| SX
    SX -- "CK_OUT as I2S_BCLK" --> M2

    M2 -- "10 MHz" --> PLL
    PLL -- "tune" --> VCXO
    VCXO -- "32 MHz" --> PLL
    VCXO -- "32 MHz" --> SX

    SX -- "TX" --> AMP --> LPF --> TXC

    RXC --> ATT
    ATT -- "RX" --> SX
```

The card has no other RF connectors. The M.2 connector has only power and
digital signals. The RF signals go through the two U.FL connectors. The RF part
of the card is under a shield (BMI-S-209 frame and cover).

### M.2 control signals

Use the [RRU RF pinout](lib/docs/rru-rf-interface.html) on the card and the main board.
The M.2 Key E connector uses a custom electrical pinout. Standard M.2
devices are incompatible. Pins 1 and 2 supply 3.3 V. Pins 72 to 75 supply 5 V.

The RF card uses the 7-bit address `0x50` on the shared ID bus (pin 5 for
ID_SD and pin 7 for ID_SC). Reserve `0x51` for the PA board. Each board on
this bus needs a unique address. The RF card has 10 kΩ pull-ups on both ID lines.

This card leaves the following contacts open for future modules.

| Pin | Signal | Function |
|---|---|---|
| 17 | RF_TX_EN | Active-high TX enable from the controller |
| 19 | RF_RX_EN | Active-high RX enable from the controller |
| 69 | RF_PPS | One pulse per second from the controller |
| 6, 8 | RF_SDA, RF_SCL | Separate I2C bus for peripherals |

### SPI bus

The SX1255, the ADF4002 and both PE4312 attenuators share one SPI bus. SCK and
MOSI go to all of them, and only the SX1255 drives MISO. All of them use SPI
mode 0 with the MSB first. Keep SCK at 8 MHz or lower, because the SX1255 needs 60 ns of MOSI hold time.

SX_CS is the chip select of the SX1255. PLL_LE, ATT_LE1 and ATT_LE2 are latch enables
and not chip selects: the parts shift in every transfer on the bus and take the data
on a high pulse of their LE after the transfer. So drive them as GPIOs, keep them
low while you talk to another part, and pulse one of them only after its own transfer.
PLL_LE has a 10 kΩ pull-down and the PE4312 has an internal pull-up on LE, so set all
LE lines low before the first SPI transfer.

SCK and MOSI go from the M.2 contacts through 120 Ω series resistors (R10 and R8)
before they reach the other parts. Set PLL_MUXOUT of the ADF4002 to digital lock
detect in normal operation.

## Key facts

| Item | Value |
|---|---|
| Form factor | M.2 Key E, 2242 (22 × 42 mm), custom RRU pinout |
| Board | 0.8 mm, 4 layers, JLCPCB stackup JLC04081H-3313 |
| RF50 | 0.15 mm tracks on F.Cu, 0.25 mm clearance to the ground pour, solid ground on In1.Cu |
| RF connectors | 2x U.FL (TX and RX) |
| Shield | BMI-S-209-F-20-R frame with BMI-S-209-C-20 cover |
| Reference | 32 MHz VCXO locked by the ADF4002 to the 10 MHz reference from the main board |
| Frequency range | 400 MHz to 510 MHz (SX1255) |
| TX path | 420 to 450 MHz matching target. Output power at J2 still needs measurement. |
| RX attenuation | 0 to 63 dB in 0.5 dB steps |

## Repository

This is a KiCad 10 project. The KiCad library is the git submodule `lib`. It is
the [M17 KiCad library](https://github.com/M17-Project/M17_kicad_library).
The [library README](https://github.com/M17-Project/M17_kicad_library#readme)
tells how to add parts.

### Get the files

Clone the repository with the library submodule:

```sh
git clone --recursive https://github.com/M17-Project/rru2-rf-sx1255.git
```

If you cloned without `--recursive`, get the library:

```sh
git submodule update --init
```

### Build

Install KiCad 10 and KiKit. Then run:

```sh
make
```

The build checks the design first. Any ERC or DRC violation stops the build.
Each part on the BOM must have a Mouser number or a source. The outputs are in `build/`.

To use the same tools as the CI, run the build in Docker:

```sh
make docker
```

To run only the checks, run:

```sh
make check
```

This target runs the ERC, the DRC with the schematic parity check, and the BOM
check. Any violation is an error.

### Panel for JLCPCB

```sh
make panel
```

This makes the panel for JLCPCB assembly in `build/panel/`: Gerbers, the CPL and
the BOM with unique designators. The target runs kicad-fab and KiKit in the
kicad-builder Docker image, so it needs Docker. The settings are in `panel.json` and
`kicad-fab.toml`.

The panel has six cards in two rows of three (77 × 84 mm). The upper row is turned
by 180°, so the gold fingers of all cards are on the top and the bottom edge of the
panel, and the two half-circle notches of the screw make one hole in the middle.
JLCPCB bevels gold fingers only on an outer edge of a panel that is at least 50 mm
on both sides. V-cuts separate the cards. The rails (5.5 mm) are on the left and the
right, with three fiducials and three 1.152 mm tooling holes. Copper stays at least
0.45 mm away from the V-cuts.

Order options:

| Option | Value |
|---|---|
| Layers, thickness | 4, 0.8 mm, stackup JLC04081H-3313 |
| Surface finish | ENIG |
| Gold fingers | Yes, bevelled at 30° (M.2 asks for 20° ±5°, JLCPCB offers 30° or 45°) |
| Panel | By customer, the panel Gerbers from `build/panel/` |
| Assembly | Standard PCBA, top side only (the back has only test points) |

### Update the library

```sh
make lib-update
```

Then open the project in KiCad and update the symbols and footprints.
Commit the `lib` submodule change together with the design change.

## License

This work is licensed under a
[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License][cc-by-nc-sa].
Refer to `LICENSE.txt`.

[![CC BY-NC-SA 4.0][cc-by-nc-sa-image]][cc-by-nc-sa]

[cc-by-nc-sa]: http://creativecommons.org/licenses/by-nc-sa/4.0/
[cc-by-nc-sa-image]: https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png
