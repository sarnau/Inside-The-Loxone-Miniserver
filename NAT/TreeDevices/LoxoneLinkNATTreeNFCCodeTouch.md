# NFC Code Touch Tree (0x801c)

Uses an encrypted communication, this device should be on a dedicated Tree branch, otherwise the encryption would be kind of useless, because a hacker could inject the door open messages directly.

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.9.16 · Config 17.3.12.11 record 314** (fixed revision 1, 16 bytes, registration at `0x80c`)

Config 17.1.7.27 carries 16.3.3.23 for this ID. In 16.3.3.23 and 17.3.9.16 the four configuration bytes at 8–11 default to `01 01 02 03`.

The revision 1 initializer writes bytes 8–11 at 0x8B0–0x8BA. A digital report uses the `0x80` helper at 0xA0A. This establishes a report path only. The assignment of individual bits and the credential payload remain unspecified.

### Receive audit

**12.4.5.24–17.4.12.14** select the same four ordinary cases. `0x80` and `0x89` read the index and value, `0x81` the value, and `0x84` the index and four separate bytes. A common selector set does not establish that the physical keypad indicators or button numbering match product `0x8009`.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 12.4.5.24, 14.3.8.7, 14.5.11.29, 15.6.5.9, 16.1.8.5, 16.3.3.23, 17.1.8.6, 17.2.8.26, 17.3.9.16, 17.4.12.14 | 1/16 | 80–81, 84, 89 | — | — | — |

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

In **17.3.9.16** the command switch dispatches `0x89` at `0x836` to `0x1078C`. The LED task tests bits 0, 1 and 3 at `0xFCF4–0xFD04` before testing bit 2 at `0xFFA2`. The yellow loop alternates brightness 50 and 0 for six intervals (`0xFE1E–0xFE46`).

In **17.3.9.16** each yellow interval requests a delay of 50. The timed lock uses the upper halfword in seconds multiplied by 250 for each quarter of the countdown in milliseconds. The active LED mask shifts from `0x0F` through `0x07`, `0x03` and `0x01`. Zero duration skips the timed reduction.

The table gives device code offsets for the low-nibble dispatch, each pattern and the shared LED writer. The colour columns locate a representative instruction in each pattern.

| Firmware | Dispatch | Green | Red | Lock | Yellow | LED writer |
|---|---|---|---|---|---|---|
| 12.4.5.24 | `0xE222` | `0xE874` | `0xE8BC` | `0xEBFC` | `0xE906` | `0xE05C` |
| 14.3.8.7 | `0xF3F6` | `0xF4AA` | `0xF4F2` | `0xF83C` | `0xF53C` | `0xEC80` |
| 14.5.11.29 | `0xFD0E` | `0xF28E` | `0xF2D6` | `0xF620` | `0xF320` | `0xF11C` |
| 15.6.5.9 | `0x1023C` | `0xF7AE` | `0xF7F6` | `0xFB4A` | `0xF842` | `0xF63C` |
| 16.1.8.5 | `0x10258` | `0xF806` | `0xF84E` | `0xFBA2` | `0xF89A` | `0xF658` |
| 16.3.3.23 | `0x106A4` | `0xFC5E` | `0xFCA6` | `0xFFFA` | `0xFCF2` | `0xFAB0` |
| 17.3.9.16 | `0x107D4` | `0xFD8E` | `0xFDD6` | `0x1012A` | `0xFE22` | `0xFBE0` |

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 12.4.5.24, 14.3.8.7, 14.5.11.29, 15.6.5.9, 16.1.8.5, 16.3.3.23, 17.1.8.6, 17.2.8.26, 17.3.9.16, 17.4.12.14

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
