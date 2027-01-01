# RGBW 24V Dimmer Tree (0x800c)

The RGBW 24V Dimmer has some additional special cases vs the standard [LED devices](LoxoneLinkNATLED.md)

The dimming is updated at a fixed frequency of 123Hz. It seems the frequency can not be changed, but the software would supports a range between 123Hz and 1kHz


|            Type | Dir | Description |
| --------------- | --- | ----------- |
|            RGBW | S→E | 4 bytes (RGBW) in value32 for standard devices |
|  Composite RGBW | S→E | 4 bytes (RGBW) in value32 for smart devices |
| Composite White | S→E | A fragmented package with RGBW in `B2-B5` and the 16-bit fade time values for 4 components in `B6-B13`. The 17.3.12.11 server sends 14 bytes total. These are body offsets including the address. |

Standard Device with two actuators:
Dimmer RGB: RGB=RGB from value32, WW=0
Dimmer WW: RGB=0, WW=W from value32

Standard Device with 4 individual channels:
Changes in the same cycle will be transmitted as one message!

Smart Device have a fade time, which is managed by the device. The fade time is either in 1/10s (bit 14=0) or in seconds (bit 14=1). The standard devices always use the fade rate, but it can be disabled by setting bit 0 to bit 3 in `B1` (for the four RGBW components).

Configuration Version 1:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|        8 | 0…101 | Red: Loss of connection value in % (101% = Retain Last State) |
|        9 | 0…101 | Green: Loss of connection value in % (101% = Retain Last State) |
|       10 | 0…101 | Blue: Loss of connection value in % (101% = Retain Last State) |
|       11 | 0…101 | White: Loss of connection value in % (101% = Retain Last State) |
|       12 | 0…100 | Red: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       13 | 0…100 | Green: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       14 | 0…100 | Blue: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       15 | 0…100 | White: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       16 | byte  | Red: RGB Actuator Type |
|       17 | byte  | Green: RGB Actuator Type (unused) |
|       18 | byte  | Blue: RGB Actuator Type (unused) |
|       19 | byte  | White: RGB Actuator Type (unused) |

Smart devices do not use the fade rate from the configuration (it is set to "Jump" and perception correction is always active), because the fade is transmitted with each command.

The possible values for the RGB Actuators are:

| Value | Type |
| ----- | ---- |
|    27 | Standard RGBW |
|    35 | Standard Red |
|    36 | Standard Green |
|    37 | Standard Blue |
|    38 | Standard White |
|   158 | Smart RGBW |
|   159 | Smart Red |
|   160 | Smart Green |
|   161 | Smart Blue |
|   162 | Smart White |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**15.2.9.11 · Config 17.3.12.11 record 282** (fixed revision 1, 36 bytes, registration at `0x2092`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

12.4.6.24 already registers 32 bytes and handles `0xA8` and `0x8A` (0x17C6, 0x19B8). The [server writer](#miniserver-evidence) identifies bytes 20–27 as tunable-white limits. 13.3.3.15 still uses 32 bytes. 15.0.4.22 adds four bytes and handles fragmented `0x8B` at 0x1AB4. All three layouts identify as revision 1.

In 15.0.4.22 and 15.2.9.11 the reassembled body contains an eight-byte `0x88` data block at 0–7 followed by a little-endian comparison word at 8–11. The latter must match the nonzero word at configuration offsets 28–31. The handler also requires state 3 before passing bytes 0–7 to the normal `0x88` decoder. See 0x1BEE–0x1C28 in 15.2.9.11. The comparison word defaults to zero at 0x1CEA.

### Receive audit

**17.4.12.17** adds a sampled `0xA9` branch alongside `0x8B` at `0x21F0`. Both require a nonzero group word at configuration offset 28, compare it with reassembled bytes 8–11 and test a separate mode against 3. The routine copies bytes 0–7, translates `0x8B` to `0x88` or `0xA9` to `0xA8` and calls `0x1BF0`. The latter reads fade at 2–3, temperature at 4–5 and brightness at 6–7. The **15.2.9.11** sample has only `0x8B` in that branch. The separate `0x00` comparison is a no-op.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.2.20, 10.3.11.8 | 1/24 | 84, 88 | — | 8A | — |
| 10.3.11.11 | 1/24 | 84, 88 | 00 | 8A | — |
| 12.4.6.24, 13.3.3.15 | 1/32 | 84, 88, A8 | 00 | 8A | — |
| 15.0.4.22, 15.2.9.11 | 1/36 | 84, 88, A8 | 00 | 8A | 8B |
| 17.4.12.17 | 1/36 | 84, 88, A8 | 00 | 8A | 8B, A9 |

## Miniserver evidence

**10.0.9.24** already has the server’s grouped RGBW sender. The dimmer configuration grows to 32 bytes by **13.0.7.26** and 36 by **15.1.8.5**. In **17.3.12.11** the server’s `SetConfigData` at `0x949DEC` clears the word at 28–31, then copies the light group identifier there for a grouped output. Compare the last four bytes of [the 12-byte broadcast](../LoxoneLinkNATTreeServer.md#lighting) with that word. Support in the server predates the dimmer’s 15.0.4.22 receive handler.

**13.0.7.26** (`0x66E350`) and **17.3.12.11** (`0x949DEC`) store two tunable-white limits per channel for actor types `0xC0` and `0xC1`. The two minimum temperatures occupy 20–21 and 22–23. The maxima occupy 24–25 and 26–27. All are little-endian halfwords. In 17.3.12.11 `CControlObjectAnalogOut.Init` sets the source limits to 2000 and 6500 K. `CheckTWMinMax` reads the same source fields.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 24 | 1 | `0x3adbf0` |
| 13.0.7.26 | 32 | 1 | `0x66e898` |
| 15.1.8.5 | 36 | 1 | `0x75b620` |

Server 17.3.12.11 · `CControlObjectTreeRgbwDimmer.SetConfigData` at `0x949dec`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

In **17.3.12.11** the analog-output property menu (`0x624E64`) distinguishes retain, on, off and an explicit value. In the fixed percentage fields, 101 means retain. The `0x8B` group selector is a separate identifier. Status LED suppression and brightness values should be decoded independently.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeRgbwDimmer`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 11.0.4.29 | 1073 | 11810 | Switch off status LEDs |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

**17.4.12.17** (SHA-256 `59511b9e…`) checks `0xEE` at `0x4bfe` and `0x4ce6`. The check returns a Boolean. No large-update receiver was identified.

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.2.2.20, 10.3.11.8, 10.3.11.11, 12.4.6.24, 13.3.3.15, 15.0.4.22, 15.2.9.11

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
