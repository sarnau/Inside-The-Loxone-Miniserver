# TouchFlexUSTree (0x802a)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.1.8.20 · Config 17.3.12.11 record 322** (tagged configuration at `0x10D0`, receive callback at `0xD5C`)

Config 17.1.7.27 contains no standalone image for this ID.

Wire command → receive event via the translator at `0xE29C`. `0x80 → 0x80`, `0x81 → 0x82`.

The receiver tests `0x80` and `0x82`. Tags `0x40` and `0x41` store halfwords and `0x42–0x46` store bytes. Compared with [Touch Flex](LoxoneLinkNATTreeTouchFlex.md), the table at 0x1128 has one more entry. `0x47` stores 0 when its low byte equals 1 and 1 otherwise (0x118E).

### Receive audit

In the only sample, **17.1.8.20**, event `0x80` reads a word at body offset 3 and `0x82` starts by checking byte 0. The extra `0x47` tag distinguishes this switch from Touch Flex. The archive cannot date its introduction or establish complete parity with that product.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 17.1.8.20 | 80, 82 | 40–47 |

Only one firmware version was found for this ID. Its introduction date is unknown.

## Miniserver evidence

**13.0.7.26** already has the common Flex writer. **17.1.6.30** adds a conditional `0x47` case. This dates the shared code, independently of the US product. In **17.3.12.11** both Tree wrappers call `CTouchFlexCommon.LoadDeviceConfigurationFlex` at `0xBCEE00`.

| Tag | Bytes | Server setting |
| --- | ---: | --- |
| `0x40` | 2 | Display overrun duration |
| `0x41` | 2 | Sensor reporting cycle |
| `0x42` | 1 | Active display brightness. A conditional path includes bit 7. |
| `0x43` | 1 | Zero in the observed writer |
| `0x44` | 1 | Button behaviour |
| `0x45` | 1 | Button count |
| `0x46` | 1 | Packed options. Bit 1 is set for a 12-hour clock. The mapped project date format is shifted left two bits. |
| `0x47` | 1 | Conditional variant field. The observed write supplies 1. |

`0xA6` is a date/time message. The `0x9A` event therefore carries clock data where that translation is enabled. See [server messages](../LoxoneLinkNATTreeServer.md#date-and-time).

Server 17.3.12.11 · `CControlObjectTreeTouchFlexUS.LoadDeviceConfiguration` at `0xbcb9f4`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

The common option list in **13.0.7.26** maps button behaviour 0 to pulse on press and 1 to separate on/off events on press and release. **16.0.6.3** adds a conditional 2 labelled T5. **16.1.11.6** renames it Automatic. In **17.3.12.11** resource 22374 describes pulses for buttons 1, 3 and 4 and press/release for 2 and 5. This describes the selector used by tag `0x44`. Availability depends on the device. It does not imply a new wire command. Config **16.0.6.3** describes property 2030 as the backlight timeout on this variant. The corresponding `0x40` still occupies two bytes.

Config **16.0.6.3** is the earliest sampled executable containing `CControlObjectTreeTouchFlexUS`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 16.0.6.3 | 2098 | 22358 | Config ID |
| 16.0.6.3 | 2035 | 22339 | Brightness |
| 16.0.6.3 | 2030 | 22832 | Backlight duration after last input |
| 16.0.6.3 | 1361 | 15840 | Audible acknowledgement |
| 16.0.6.3 | 2034 | 22373 | Button Behaviour |
| 17.1.6.30 | 3233 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

The dispatcher does not copy a receive class on the examined path.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 17.1.8.20 | `0xd5c` | 6 | `0x7b94` | `0x994a` | — | `0xE712` | +3 at `0xD66` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 17.1.8.20 | `0x6D10` | `0x6DCA` | `0x7AF4` | +3 → `0xE4A` |

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 17.1.8.20

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
