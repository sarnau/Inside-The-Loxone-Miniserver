# KeypadTree (0x8009)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.9.16 · Config 17.3.12.11 record 226** (fixed revision 1, 16 bytes, registration at `0x15f8`)

Config 17.1.7.27 carries 16.3.3.23 for this ID. In 16.3.3.23 and 17.3.9.16 the four configuration bytes at 8–11 default to `01 01 02 03`.

The keypad registers a 16-byte revision 1 record. Defaults cover bytes 8–11 (0x132C–0x133E). The digital send path calls the `0x80` helper at 0x151C. The button bit assignment is unresolved. This ID is distinct from [NFC Code Touch](LoxoneLinkNATTreeNFCCodeTouch.md).

### Receive audit

All sampled builds select four ordinary commands. In **11.2.10.27–17.4.12.14**, `0x80` and `0x89` read index and value, `0x81` reads the value and `0x84` reads index plus four individual value bytes. In **17.4.12.14** the `0x81` branch passes zero as its first argument at `0x158A`. The four feedback bytes on the wire must be distinguished from the three configuration bytes at 9–11. The physical button-to-bit map still needs independent evidence.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.2.28, 10.3.9.17, 10.3.11.11, 10.5.3.18, 11.1.7.15, 11.2.10.27, 12.4.1.21, 14.3.8.7, 15.6.5.9, 16.1.8.5, 16.3.3.23, 17.1.8.6, 17.2.8.26, 17.3.9.16, 17.4.12.14 | 1/16 | 80–81, 84, 89 | — | — | — |

## Miniserver evidence

**17.3.12.11** explicitly tests both product IDs `0x8009` and `0x801C` at `0x4CD2D8–0x4CD2FC`. The server sends `0x89` with index and flags zero. The value word combines four fields shifted by 0, 1, 2 and 3 and a 16-bit field shifted by 16. The server already has an outbound `0x89` path in **10.0.9.24**. Among these two IDs, **10.0.9.24** and **10.2.3.26** load only `0x8009` in the send routine. **10.3.11.11** is the first sample to load both `0x801C` (`0x152410`) and `0x8009` (`0x152424`). Both appear in all 18 samples from that build onward.

`SetAcousticConf` at `0x9451A0` changes only bit 0 of configuration byte 8. `SetConfigData` at `0x945584` treats 9–11 as a single three-byte field, clearing or copying it according to project configuration. Device initialization defaults are not necessarily the values sent by the server.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 16 | 1 | `0x3aa8c8` |

Server 17.3.12.11 · `CControlObjectTreeKeypad.SetConfigData` at `0x945584`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**10.0.9.24** already includes the shared Keypad class and property 1361 (15840). **17.3.12.11** connects that setting to audible acknowledgement, bit 0 of configuration byte 8. See [Keypad feedback word](#keypad-feedback-word) for the separate status fields.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeKeypad`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1361 | 15840 | Audible acknowledgement |
| 10.0.9.24 | 1362 | 18006 | NFC App ID |
| 10.0.9.24 | 1363 | 18008 | NFC App Key |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Keypad feedback word

The [20 Gen1 Miniserver builds](../../csv/TreeKeypadWeatherEvidence.csv) use the same `0x89` packing pattern from **10.0.9.24** (`0x11EB38`) through **17.3.12.11** (`0x4CD354`). The table identifies the writers in **17.3.12.11**. Offsets are relative to `CKeypadCommon`, embedded at `+0x254` in the Tree keypad object (`0x945630`).

| Value bits | Source | Interpretation and evidence |
|---|---|---|
| 0 | `+0x40` | Positive feedback. `SetOutputAllow` writes it at `0x9504F8`. Other progress states also use it, so it cannot establish that a door opened. |
| 1 | `+0x44` | Denial feedback. `SetOutputDeny` writes it at `0x958924`. |
| 2 | `+0x48` | Lock active. See `StartLock` at `0x94EC50` and `HandleLock` at `0x94EDA8`. |
| 3 | `+0x4C` | Alternate feedback. Internal states 2 and 16 select this field in place of bit 1 (`0x967270`, `0x9673E4`). The LEDs flash yellow three times. |
| 4–15 | — | No separate field in the observed packer. |
| 16–31 | `+0x58` | Unsigned lock duration in seconds. `0x94EC54–0x94EC64` divides milliseconds by 1000 before the halfword store. |

In **17.3.12.11**, `CKeypadCommon.BeginCycle` clears denial feedback when positive feedback is active. Colour and backlight have separate controls (`0x94F7A4`, `0x94EE24`). The device renders the feedback flags as patterns described below. The incoming digital path is separate too. `SetDigitalInValue` routes subtype `0x95` to `SetBellInput` (`0x94572C–0x94576C`). This does not identify a raw button bit in device firmware **17.3.9.16**.

### Status LED colours

The low nibble of `0x89` selects feedback patterns. The device LED driver takes a separate LED selection mask, a colour mask and a brightness. The four feedback bits do not correspond to four individual LEDs.

| Value bit | Indication | Driver colour mask |
|---|---|---|
| 0 | All four green, fading out | `0x02` |
| 1 | All four red, fading out | `0x04` |
| 2 | Red flashes with a countdown for timed locks | `0x04` |
| 3 | All four yellow, three flashes | `0x06` (red and green together) |

The [manufacturer’s NFC Code Touch LED descriptions](https://www.loxone.com/enus/kb/nfc-code-touch-tree-2/) identify green confirmation, red refusal and red lock countdown. The firmware connects these indications to the bits. Yellow follows from the combined channels. A yellow indication by itself cannot identify the originating event. The masks describe nominal colours, independent of channel calibration.

**10.0.7.25** tests lock before confirmation (`0x62C8–0x634C`). The early green and red paths also have an optional rising ramp (`0x6364`, `0x642A`). The additional ramp is present through **11.2.10.27** and absent in the sampled builds from **12.4.1.21**. In **17.3.9.16** the green, red and yellow tests precede the lock test (`0xB0FC`, `0xB154`, `0xB1AC`, `0xB532`). The yellow loop runs from 0 through 5 (`0xB1B4–0xB1FA`).

In **17.3.9.16** each yellow interval requests a delay of 50. The timed lock uses the upper halfword in seconds multiplied by 250 for each quarter of the countdown in milliseconds. The active LED mask shifts from `0x0F` through `0x07`, `0x03` and `0x01`. Zero duration skips the timed reduction.

The table gives device code offsets for the low-nibble dispatch, each pattern and the shared LED writer. The colour columns locate a representative instruction in each pattern.

| Firmware | Dispatch | Green | Red | Lock | Yellow | LED writer |
|---|---|---|---|---|---|---|
| 10.0.7.25 | `0x5A78` | `0x63BC` | `0x647C` | `0x62F4` | `0x64F8` | `0x6A20` |
| 10.2.2.28 | `0x5B54` | `0x6470` | `0x6530` | `0x6898` | `0x65AC` | `0x6B8C` |
| 10.3.9.17 | `0x5A28` | `0x6374` | `0x6434` | `0x679C` | `0x64B0` | `0x6AA0` |
| 10.3.11.11 | `0x77F0` | `0x813C` | `0x81FC` | `0x8564` | `0x8278` | `0x8868` |
| 10.5.3.18 | `0x7838` | `0x829C` | `0x835C` | `0x86C8` | `0x83D8` | `0x89CC` |
| 11.1.7.15 | `0x79B8` | `0x843C` | `0x84FC` | `0x886C` | `0x8578` | `0x8B70` |
| 11.2.10.27 | `0xCBC8` | `0xD800` | `0xD8C0` | `0xDCAA` | `0xD93C` | `0xDF68` |
| 12.4.1.21 | `0x8BB4` | `0x9B24` | `0x9B7C` | `0x9F6C` | `0x9BF8` | `0xA26C` |
| 14.3.8.7 | `0x90D0` | `0xA288` | `0xA2E0` | `0xA6E0` | `0xA35C` | `0xA9C4` |
| 15.6.5.9 | `0x96C4` | `0xA8FC` | `0xA954` | `0xAD54` | `0xA9D0` | `0xB054` |
| 16.1.8.5 | `0x96EC` | `0xA8C0` | `0xA918` | `0xAD18` | `0xA994` | `0xB018` |
| 16.3.3.23 | `0x9B08` | `0xAE40` | `0xAE98` | `0xB298` | `0xAF14` | `0xB598` |
| 17.3.9.16 | `0x9DCC` | `0xB104` | `0xB15C` | `0xB55C` | `0xB1D8` | `0xB85C` |

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.2.2.28, 10.3.9.17, 10.3.11.11, 10.5.3.18, 11.1.7.15, 11.2.10.27, 12.4.1.21, 14.3.8.7, 15.6.5.9, 16.1.8.5, 16.3.3.23, 17.1.8.6, 17.2.8.26, 17.3.9.16, 17.4.12.14

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
