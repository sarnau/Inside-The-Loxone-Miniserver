# LED Ceiling Light Tree (0x8006)

The LED Ceiling Light Tree is similar the the RGBW 24V Dimmer and the Motion Sensor Tree.

The dimming is updated at a fixed frequency of 200Hz.

|         Type    | Index   | Name        | Dir | Description |
| --------------  | ------- | ----------- | --- | ----------- |
|         Digital | 0       | Motion      | S←E | !=0:Motion detected |
|         Analog  | 0       | Brightness  | S←E | Value in Lx |
|            RGBW |         | Light RGBW  | S→E | 4 bytes (RGBW) in value32 for standard devices |
|  Composite RGBW |         | Light RGBW  | S→E | 4 bytes (RGBW) in value32 for smart devices,  |
|            0x8B |         | Light RGBW  | S→E | `B0-B7` contain the Composite RGBW, only executed if `B8-B11` is !=0 and matches the light group ID from the config. |

Smart Device have a fade time, which is managed by the device. The fade time is either in 1/10s (bit 14=0) or in seconds (bit 14=1). The standard devices always use the fade rate, but it can be disabled by setting bit 0 to bit 3 in `B1` (for the four RGBW components). If any of the bits 0-2 are set, fading is disabled for RGB. If bit 3 is set, it is disabled for white. So, it can strangely be disabled independently.
 
Configuration Version 2:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|     8    |    1  | Motion Sensor Sensitivity (0-3) |
|        9 | 0…101 | Red: Loss of connection value in % (101% = Retain Last State) |
|       10 | 0…101 | Green: Loss of connection value in % (101% = Retain Last State) |
|       11 | 0…101 | Blue: Loss of connection value in % (101% = Retain Last State) |
|       12 | 0…101 | White: Loss of connection value in % (101% = Retain Last State) |
|       13 | 0…100 | Red: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       14 | 0…100 | Green: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       15 | 0…100 | Blue: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       16 | 0…100 | White: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|    17-20 | long  | light group ID |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**15.1.6.18 · Config 17.3.12.11 record 198** (fixed revision 2, 29 bytes, registration at `0x1436`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

10.5.3.25 extends revision 2 by four bytes. The two words at 17–20 and 21–24 precede the trailer. The light accepts `0x84` and `0x88` (0x154C). The sensor sends `0x80` at 0x1004 and `0x81` index 0, scale 5 at 0x10AE.

### Receive audit

**10.5.3.25** adds a distinct `0x14` value-word path to the sampled `0x84`, `0x88` and grouped `0x8B` handling. In **17.4.12.14** the ordinary lighting paths read the low flags byte for `0x84` and both flag bytes for `0x88`. The 29-byte configuration retains the word at 21–24.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.8.20, 10.2.1.25, 10.3.11.8, 10.3.11.11 | 2/25 | 84, 88 | — | — | 8B |
| 10.5.3.25, 10.5.4.6, 12.3.12.17, 13.3.1.15, 15.1.6.18, 17.4.12.14 | 2/29 | 14, 84, 88 | — | — | 8B |

## Miniserver evidence

**17.3.12.11** writes sensitivity at 8 and copies the light group identifier from the analog output at 17–20 (`SetConfigData`, `0x909FA0`). The 29-byte layout adds the motion overrun at 21–24 copied from object offset `0x280`. The tagged writer present by **13.0.7.26** uses `0x40` for sensitivity, `0x41` for that separate word and `0x42` for zero. All three are four-byte values. A tagged writer in the server does not establish support in every ceiling light. See [grouped lighting](../LoxoneLinkNATTreeServer.md#lighting).

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 25 | 2 | `0x38a170` |
| 10.5.3.31 | 29 | 2 | `0x428d50` |

Server 17.3.12.11 · `CControlObjectTreeCorridorLight.LoadDeviceConfiguration` at `0x90a548`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**11.0.4.29** already pairs 1431 with resource 62198 on the ceiling light. **17.3.12.11** binds it to `0x280` at `0x909BB4`. The fixed word at **21–24** and tagged value **`0x41`** both set motion overrun in seconds. Tag `0x40` sets sensitivity independently. The group ID at 17–20 still selects which `0x8B` broadcasts apply.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeCorridorLight`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1350 | 15293 | Sensitivity |
| 11.0.4.29 | 1431 | 62198 | Overrun time motion |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.8.20, 10.2.1.25, 10.3.11.8, 10.3.11.11, 10.5.3.25, 10.5.4.6, 12.3.12.17, 13.3.1.15, 15.1.6.18, 17.4.12.14

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
