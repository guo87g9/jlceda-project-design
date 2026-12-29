# USB-C sink, USB 2.0 enumeration and charging under load

Start with the connector part, mating face and footprint view, data and power roles, cable, controller, charger and fitted variant. This guide covers a fixed sink receptacle with optional USB 2.0 data. Confirm the state machine separately for a plug, dual-role design, source, PD contract, battery supplement or integrated power path.

## Isolate the symptom

| Symptom | First comparison |
| --- | --- |
| A-to-C works but C-to-C fails in one or both orientations | Keep the source and cable fixed. Flip the device end and record CC1, CC2 and VBUS at the receptacle. Inspect solder, fitted terminations, protection leakage and dead-battery behavior. |
| Both orientations power up but only one enumerates | Use a known data cable. Check A6/B6 and A7/B7, pads, joints and ESD channels. For a failure in both orientations also inspect VBUS sensing, MCU power, reset, clock, boot mode and logs. |
| Insertion resets the board or unplugging drops the system | Compare USB only, battery only, both, switchover and reduced load. Check current sharing, polarity and backfeed. Capture the [supply rails](rail-review.md), split node and reset with a common trigger. |
| Charging never terminates | Separate charger output, net cell current and load current. Check which loads are on BAT, thermal regulation and termination logic. |

## Check the physical path

For a simple 5 V sink without internal terminations, fit an independent nominal 5.1 kΩ Rd from each CC pin (A5, B5) to ground. Check tolerance and total leakage. With a controller, UCPD or protection IC, verify internal Rd and dead-battery handover before adding resistors. See [ST AN5225](https://www.st.com/resource/en/application_note/an5225-usb-typec-and-power-delivery-technology-stmicroelectronics.pdf#page=6).

For a direct USB 2.0 connection, join A6/B6 for D+ and A7/B7 for D− near the receptacle. Verify internal ties, grouped VBUS and ground pads, and shield termination. Record permitted current at attachment, before and after enumeration, suspend and advertisement changes. Rd alone cannot establish a 1.5 A or 3 A allowance. Check CC detection, BC1.2 or PD, fallback and cable limits with [TI's sink example](https://www.ti.com/lit/eb/slyy228/slyy228.pdf#page=54) and the applicable [USB-IF specification](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25).

Trace both supply and return, immediately visible capacitance, switches, leakage, body diodes and possible feeds through headers, debug cables and batteries. Check [startup](startup.md) separately. Distinguish input selection, cell protection and charge regulation. Compare [Microchip AN1149 Fig. 7](https://ww1.microchip.com/downloads/en/Appnotes/01149c.pdf#page=6) against actual device orientation.

## Two-layer example

Adafruit Feather RP2040 rev B [schematic](https://github.com/adafruit/Adafruit-Feather-RP2040-PCB/blob/main/Adafruit%20Feather%20RP2040%20rev%20B.sch) and [layout](https://github.com/adafruit/Adafruit-Feather-RP2040-PCB/blob/main/Adafruit%20Feather%20RP2040%20rev%20B.brd) have Git blob prefixes a016451441c3 and b35d64431df4. File observations only.

- R13 and R12 terminate CC1 and CC2 separately. The third 5.1 kΩ resistor, R8, programs U3.5. The nominal MCP73831 current is about 196 mA per [AN1088 Eq. 1](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ApplicationNotes/ApplicationNotes/AN1088-App-Note-0001088.pdf#page=6). Check tolerances, quiescent current, thermal regulation and cell limits.
- D+ and D− reach IC1.47 and IC1.46 through 27 Ω R10 and R9. MCU-side segment sums are about 43.58 and 44.68 mm, each with two vias, excluding via depth, pads and the connector side. For new work place these resistors near the chip per the [RP2040 hardware guide](https://datasheets.raspberrypi.com/rp2040/hardware_design_with_rp2040.pdf#page=13). Recheck the value for other devices.
- VBUS reaches U3.4, D4 anode, Q3 gate and JP3.3. D4 cathode and Q3 source join at VHI feeding U2.1. Q3 drain is on VBAT. Apply D4 drop only to the USB system branch. Check external feeds at JP3.3.

On two layers inspect ground cuts on the reverse side. On four check adjacent references, slots and ESD returns. On six inspect antipads, island edges and overlap with switching and gate nets. Use the actual stackup, mask and fabrication tolerances for impedance. Evaluate skew on end-to-end paths without summing unrelated branches.

## Parallel steady loads

Run `python -B scripts/check_limits.py vbus.json` in the skill folder. Use one case per simultaneous operating state. The synthetic example assumes one source with a shared resistive loop and separate system and charger branches.

```json
[
  {"kind":"vbus","id":"J1-charge","source":"Synthetic case, no assumed USB default",
   "allowed_ma":500,"path_ma":650,"system_ma":300,"charger_ma":210,
   "other_ma":10,"reserve_ma":20,"source_min_mv":4750,"loop_mohm":400,
   "system_drop_mv":280,"system_min_mv":4300,"charger_drop_mv":0,"charger_min_mv":4400}
]
```

- Set `allowed_ma` to a verified source allowance for this state and `path_ma` to the weakest continuous common-path rating. Check each branch separately. Leave unknown conditions pending.
- Refer system, charger input, other current and reserve to the split point. Count each load once. Include LDO ground current or use worst input voltage and efficiency for a converter, then verify the assumed voltage. If charging is absent set all three charger fields to zero and account for standby current elsewhere.
- Subtract design current times hot round-trip milliohms divided by 1000 from source minimum mV. Include nonresistive common losses once, then apply branch drops separately. Voltage estimates outside the guaranteed source range are conditional.
- The example totals 540 mA. Allowance and path margins are −40 and +110 mA. The split point is 4534 mV, system and charger margins −46 and +134 mV. Negative margins return FAIL, zero worst margin REVIEW (both exit 1), positive margins PASS (0), invalid input 2. This model excludes transients, negotiation, dynamic sharing, backfeed, battery safety and USB certification.
