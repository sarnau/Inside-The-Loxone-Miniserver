# PowerUnitTree (0x8021)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.2.8.27 · Config 17.3.12.11 record 243** (tagged configuration at `0x4280`, receive callback at `0x2A54`)

Config 17.1.7.27 carries 17.1.4.28 for this ID. 17.1.4.28 and 17.2.8.27 share the digital event and the same three scalar tags.

Wire command → receive event via the translator at `0xD3A4`. `0x80 → 0x80`.

Event `0x80` is present from 12.4.5.27. Both 13.1.10.18 and 17.2.8.27 select `0x40`, `0x43` and `0x44`. In 17.2.8.27 tag `0x40` accepts 24000–27000 inclusive and stores 16 bits. `0x43` stores a word and tests the range 1000–1000000. `0x44` stores 1 for zero and 0 otherwise (0x42D0, 0x433C, 0x43D4).

### Receive audit

In **12.4.5.27** the jump table at `0x1E94` covers `0x40–0x44`, but `0x41` and `0x42` share the default target `0x1FA8`. The narrower later branch set through **17.4.12.15** therefore does not demonstrate removal of two settings. The receiver still needs to be distinguished from the five-tag server writer.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 12.4.5.27 | 80 | 40–44 |
| 13.1.10.18, 17.1.4.28, 17.2.8.27, 17.4.12.15 | 80 | 40, 43–44 |

## Miniserver evidence

**13.0.7.26** already emits five explicit tags. In **17.3.12.11** `LoadDeviceConfiguration` at `0xA68D74` writes each as four bytes. `0x40` is output voltage, `0x43` is battery capacity multiplied by 1000 and converted to an integer, and `0x44` is supply mode. The receiver’s inverted Boolean is a local representation. The server also writes `0x41` and `0x42` for charge and discharge cutoff voltage respectively, from object offsets `0x24C` and `0x250`. Neither has a dedicated case in the sampled receiver.

Server 17.3.12.11 · `CControlObjectTreePowerUnit.LoadDeviceConfiguration` at `0xa68d74`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**13.0.7.26** already contains the XML keys `VOUT`, `VCHR`, `VDCH` and `CAPB`. Config resources 32511–32518 distinguish output voltage, battery charge voltage, discharge cutoff voltage and single-battery capacity. **17.3.12.11** `XmlDataSerialize` (`0xA68B84`) and the tag writer use the same object offsets. This identifies **`0x41` as charge voltage** and **`0x42` as discharge cutoff voltage**. The voltage scale is unverified. For `0x44` (`SUPM`), **13.0.7.26** and **17.3.12.11** map 0 to battery backup enabled and 1 to power supply only.

Config **13.0.7.26** is the earliest sampled executable containing `CControlObjectTreePowerUnit`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 13.0.7.26 | 2078 | 32511 | Output-Voltage |
| 13.0.7.26 | 2081 | 32517 | Battery-Capacity |
| 13.0.7.26 | 2090 | 32570 | Supply Type |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

The dispatcher does not copy a receive class on the examined path.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With five bytes cleared, the copy length occupies +0 and the handler checks +2 then +1. The zero at +3 is outside this pair. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 12.4.5.27 | `0x1014` | 5 | `0x5298` | `0x68d6` | — | `0xBA64` | +2 at `0x101C` |
| 13.1.10.18 | `0x137c` | 5 | `0x60c8` | `0x7722` | — | `0xCB2E` | +2 at `0x1384` |
| 17.1.4.28 | `0x2a54` | 6 | `0x69d0` | `0x822a` | — | `0xD6CE` | +3 at `0x2A5C` |
| 17.2.8.27 | `0x2a54` | 6 | `0x6aa0` | `0x8332` | — | `0xD81A` | +3 at `0x2A5C` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The five-byte descriptor uses +2 for this check, with lower confidence in the original field name. The six-byte descriptor uses +3. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 12.4.5.27 | `0x4A80` | `0x4B3A` | `0x51F8` | +2 → `0x1058` |
| 13.1.10.18 | `0x587C` | `0x5936` | `0x6028` | +2 → `0x13C0` |
| 17.1.4.28 | `0x5B34` | `0x5BEE` | `0x6930` | +3 → `0x2A98` |
| 17.2.8.27 | `0x5BDC` | `0x5C96` | `0x6A00` | +3 → `0x2A98` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.2.8.27 | `73cdb149` | `0x7a60` | `0x7a7c` | `0x20002f50` |
| 17.4.12.15 | `447556aa` | `0xb67c` | `0xb698` | `0x20003680` |

No matching `0xEE` dispatcher was found in the following firmware.

- 12.4.5.27, 13.1.10.18, 17.1.4.28

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
