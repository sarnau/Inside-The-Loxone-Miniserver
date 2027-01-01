# TouchFlexTree, TouchFlexTree_V2 (0x801f)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.11.4 · Config 17.3.12.11 record 219** (tagged configuration at `0x52AC`, receive callback at `0x3BA0`)

Config 17.1.7.27 carries 16.3.3.26, 16.3.3.30 for this ID. The 17.3.11.4 receive path now accepts 0 or 1 at callback metadata offset 2 when offset 3 is zero. The earlier receiver required zero at both offsets. See [Receive callback metadata](#receive-callback-metadata) for the local classification.

Wire command → receive event via the translator at `0x10DC0`. `0x80 → 0x80`, `0x81 → 0x82`, `0xA6 → 0x9A`, `0xA5 → 0x9E`.

The tag table at 0x5304 stores `0x40` and `0x41` as 16-bit values and `0x42–0x46` as bytes. The digital event `0x80` enters a selector dispatch. There is no eighth scalar tag in this table.

**17.3.11.4 · Config 17.3.12.11 record 233** (tagged configuration at `0x5280`, receive callback at `0x3B84`)

Config 17.1.7.27 carries 16.3.3.26, 16.3.3.30 for this ID. The 17.3.11.4 receive path now accepts 0 or 1 at callback metadata offset 2 when offset 3 is zero. The earlier receiver required zero at both offsets. See [Receive callback metadata](#receive-callback-metadata) for the local classification.

Wire command → receive event via the translator at `0x109B8`. `0x80 → 0x80`, `0x81 → 0x82`, `0xA6 → 0x9A`, `0xA5 → 0x9E`.

The `0x80` event and seven scalar cases appear by 12.4.6.23. The tables at 0x3BE4 in 13.3.1.16 and 0x52D8 in 17.3.11.4 retain two 16-bit fields followed by five byte fields. The `0x42` handler conditionally caps its byte at 50 (0x5312–0x5332).

### Payload changes

The switch selects the same six events in 13.3.1.16 (0x28A0), 16.3.3.26 (0x32C4), 16.3.3.30 (0x32AC) and both 17.3.11.4 builds (0x3BD8 and 0x3BBC). Their payload handling evolves separately.

| Event | Observed behavior |
| --- | --- |
| `0x80` | 12.4.6.23, 13.3.1.16 and 15.1.5.24 mask the low byte with `0x1F`. 15.1.7.29 uses `0x5F` at 0x2F12, retaining bit 6. Both 17.3.11.4 builds retain this mask. Bit 5 is tested separately. |
| `0x82` | In 17.3.11.4 the analog path splits out index 1 and compares the converted byte with 99 (record 233 at 0x3C50). |
| `0x9A` | Separate branch at 0x3D9E in record 233. Where the receiver translates `0xA6` to this event, the 17.3.12.11 Miniserver sender identifies the payload as date and time. |
| `0x9E` | In 17.3.11.4 the handler caps the halfword at body offset 3 at 101, then tests byte 0 (0x3DA6). |
| `0xA3`, `0xA4` | Record 233 copies 20 and 51 bytes respectively at 0x3E3A and 0x3E80. These are copy lengths in the application, not CAN frame lengths. |

### Receive audit

The six receive selectors and seven scalar tag branches persist through both **17.4.12.16** images. The `0x9A` event reads a word at body offset 4 and `0x9E` reads the first byte and a halfword at offset 3. The `0xA3` and `0xA4` event copy sizes alone do not describe the individual fields.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 12.4.6.23, 13.3.1.16, 15.1.5.24, 15.1.7.29, 15.5.1.30, 15.5.3.24, 16.1.8.13, 16.3.3.26, 16.3.3.30, 17.1.8.13, 17.3.11.4, 17.4.12.16 | 80, 82, 9A, 9E, A3–A4 | 40–46 |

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

Server 17.3.12.11 · `CControlObjectTreeTouchFlex.LoadDeviceConfiguration` at `0xbc5184`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

The common option list in **13.0.7.26** maps button behaviour 0 to pulse on press and 1 to separate on/off events on press and release. **16.0.6.3** adds a conditional 2 labelled T5. **16.1.11.6** renames it Automatic. In **17.3.12.11** resource 22374 describes pulses for buttons 1, 3 and 4 and press/release for 2 and 5. This describes the selector used by tag `0x44`. Availability depends on the device. It does not imply a new wire command. The idle display choices in **13.0.7.26** are time 1, date 2, humidity 4 and temperature 8. **15.1.8.5** also offers CO₂ 32. The option list alone does not place these bits in `0x46`.

Config **13.0.7.26** is the earliest sampled executable containing `CControlObjectTreeTouchFlex`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 13.0.7.26 | 2098 | 22358 | Config ID |
| 13.0.7.26 | 2035 | 22339 | Brightness |
| 13.0.7.26 | 2030 | 22320 | Display duration after last input |
| 13.0.7.26 | 2032 | 22324 | Idle display output |
| 13.0.7.26 | 2034 | 22373 | Button Behaviour |
| 15.1.8.5 | 1361 | 15840 | Audible acknowledgement |
| 17.1.6.30 | 3233 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.11.4** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts class 0 (addressed) and class 1 (broadcast) when +3 is zero. The two **17.3.11.4** images have different code offsets. In record 233 the outgoing descriptor at `0xAB34` and `0xAC48` carries a length of 7, a value of 3 at +4 and packed flags at +5. Its layout cannot be assumed for the receive argument.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With five bytes cleared, the copy length occupies +0 and the handler checks +2 then +1. The zero at +3 is outside this pair. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 12.4.6.23 | `0xbe4` | 5 | `0x6d1c` | `0x8806` | — | `0xD0BE` | +2 at `0xBEE` |
| 13.3.1.16 | `0x2870` | 5 | `0x782c` | `0x9716` | — | `0xE378` | +2 at `0x287A` |
| 15.1.5.24 | `0x2b78` | 6 | `0x7e1c` | `0xa0b6` | — | `0xEBD8` | +3 at `0x2B82` |
| 15.1.7.29 | `0x2ddc` | 6 | `0x87e4` | `0xaaa6` | — | `0xF5CC` | +3 at `0x2DE6` |
| 15.5.1.30 | `0x3014` | 6 | `0x8c80` | `0xaf82` | — | `0xFB18` | +3 at `0x301E` |
| 15.5.3.24 | `0x305c` | 6 | `0x8cf0` | `0xaff2` | — | `0xFB9C` | +3 at `0x3066` |
| 16.1.8.13 | `0x3244` | 6 | `0x91f0` | `0xb4f2` | — | `0x100A4` | +3 at `0x324E` |
| 16.1.8.13 | `0x322c` | 6 | `0x91cc` | `0xb4d2` | — | `0x10084` | +3 at `0x3236` |
| 16.3.3.26 | `0x3294` | 6 | `0x94b4` | `0xb7ca` | — | `0x10462` | +3 at `0x329E` |
| 16.3.3.30 | `0x327c` | 6 | `0x948c` | `0xb7a2` | — | `0x1043A` | +3 at `0x3286` |
| 17.3.11.4 | `0x3ba0` | 6 | `0xa1f8` | `0xc55a` | `0xa200` | `0x11236` | +3 at `0x3BAA` |
| 17.3.11.4 | `0x3b84` | 6 | `0x9df4` | `0xc152` | `0x9dfc` | `0x10E2E` | +3 at `0x3B8E` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The five-byte descriptor uses +2 for this check, with lower confidence in the original field name. The six-byte descriptor uses +3. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 12.4.6.23 | `0x6514` | `0x65CE` | `0x6C7C` | +2 → `0xEFE` |
| 13.3.1.16 | `0x7024` | `0x70D0` | `0x779E` | +2 → `0x2BFE` |
| 15.1.5.24 | `0x6F94` | `0x704E` | `0x7D7C` | +3 → `0x2ED6` |
| 15.1.7.29 | `0x795C` | `0x7A16` | `0x8744` | +3 → `0x3122` |
| 15.5.1.30 | `0x7DF8` | `0x7EB2` | `0x8BE0` | +3 → `0x33A2` |
| 15.5.3.24 | `0x7E68` | `0x7F22` | `0x8C50` | +3 → `0x33EA` |
| 16.1.8.13 | `0x8368` | `0x8422` | `0x9150` | +3 → `0x35D2` |
| 16.1.8.13 | `0x8344` | `0x83FE` | `0x912C` | +3 → `0x35BA` |
| 16.3.3.26 | `0x862C` | `0x86E6` | `0x9414` | +3 → `0x3664` |
| 16.3.3.30 | `0x8604` | `0x86BE` | `0x93EC` | +3 → `0x364C` |
| 17.3.11.4 | `0x9348` | `0x9402` | `0xA158` | +3 → `0x3F5E` |
| 17.3.11.4 | `0x8F44` | `0x8FFE` | `0x9D54` | +3 → `0x3F42` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.1.8.13 | `5aa074a2` | `0xb01c` | `0xb038` | `0x2000adc8` |
| 17.1.8.13 | `61c8a46a` | `0xb044` | `0xb060` | `0x20007948` |
| 17.3.11.4 | `9c1f4bbe` | `0xb43c` | `0xb458` | `0x20007960` |
| 17.3.11.4 | `67152172` | `0xb034` | `0xb050` | `0x2000adc8` |
| 17.4.12.16 | `feb484d2` | `0xa314` | `0xa330` | `0x2000b5f8` |
| 17.4.12.16 | `cca2836f` | `0xa33c` | `0xa358` | `0x20008178` |

No matching `0xEE` dispatcher was found in the following firmware.

- 12.4.6.23, 13.3.1.16, 15.1.5.24, 15.1.7.29, 15.5.1.30, 15.5.3.24, 16.1.8.13, 16.3.3.26, 16.3.3.30

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
