# ACControlTree (0x8027)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.2.9.2 · Config 17.3.12.11 record 254** (tagged configuration at `0x165C`, receive callback at `0x1468`)

Config 17.1.7.27 carries 17.1.6.8 for this ID. The 17.2.9.2 receive path now accepts 0 or 1 at callback metadata offset 2 when offset 3 is zero. The earlier receiver required zero at both offsets. See [Receive callback metadata](#receive-callback-metadata) for the local classification.

Wire command → receive event via the translator at `0x16AFC`. `0x80 → 0x80`, `0x81 → 0x82`.

17.1.6.8 and 17.2.9.2 handle events `0x80` and `0x82`. The latter splits analog values by index, including 0, 1, 2 and 3. Tag `0x46` carries a scalar of up to four bytes, stored as a word at 0x16AA. The units vary by channel and remain unverified.

### Receive audit

Both **17.1.6.8** and **17.2.9.2** select digital and indexed analog events. Only `0x46` produced a distinct local scalar path. The shared writer’s `0x40–0x45` need separate handling evidence before assigning them to this callback. Channel units remain unverified.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 17.1.6.8, 17.2.9.2 | 80, 82 | 46 |

## Miniserver evidence

**16.0.6.3** already has the seven-key writer. In **17.3.12.11** `IAirconCommon.LoadDeviceConfigurationAircon` at `0xB8D740` sends four bytes per tag. `0x40` is the air-conditioner type. `0x41–0x45` are five distinct settings at object offsets `0x18–0x28`. `0x46` comes from `HasCurrentTemperature` and is normalized to 0 or 1. The receiver stores this capability as a word. The following order is consistent in **16.0.6.3, 16.1.11.6, 17.1.6.30, 17.1.7.19, 17.1.7.27 and 17.3.12.11**. The XML keys and defaults come from matching the same object offsets in `SerializeAircon`, `InitAircon` and the tag writer. The names expand the XML abbreviations using the defaults and interface and parity option routines.

| Tag | Object offset | XML key | Setting | Initial value |
| --- | --- | --- | --- | ---: |
| `0x40` | `0x14` | `AT` | AC type | 0 |
| `0x41` | `0x18` | `AI` | AC interface | 0 |
| `0x42` | `0x1C` | `BR` | Baud rate | 2400 |
| `0x43` | `0x20` | `DB` | Data bits | 8 |
| `0x44` | `0x24` | `SB` | Stop bits | 1 |
| `0x45` | `0x28` | `P` | Parity selector | 1 |

In **16.0.6.3** the initializer, XML serializer and writer start at `0x96B744`, `0x96B7F0` and `0x96C090`. In **17.3.12.11** they start at `0xB8CDEC`, `0xB8CE98` and `0xB8D740`. The option list below identifies the default as even parity.

Server 17.3.12.11 · `CControlObjectTreeAircon.LoadDeviceConfiguration` at `0xb943a8`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**16.0.6.3** through **17.3.12.11** pair properties 2000 and 2001 with type and interface, and 1266–1269 with serial settings. `0x41` selects 0 automatic, 1 UART, 2 RS-485, 3 LIN, 4 SPI or 5 HBS (18344–18349). `0x45` selects 0 none, 1 even or 2 odd parity (14668–14670). This resolves the initializer as **2400 baud, 8 data bits, even parity, 1 stop bit**. The option builders in 17.3.12.11 are at `0xB8EA14` and `0xB8E724`.

Config **16.0.6.3** is the earliest sampled executable containing `CControlObjectTreeAircon`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 16.0.6.3 | 2000 | 18340 | Type |
| 16.0.6.3 | 2001 | 18342 | Interface |
| 16.0.6.3 | 1266 | 14660 | Baud Rate |
| 16.0.6.3 | 1267 | 14662 | Number of data bits |
| 16.0.6.3 | 1268 | 14664 | Stop Bits |
| 16.0.6.3 | 1269 | 14666 | Parity |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.2.9.2** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts class 0 (addressed) and class 1 (broadcast) when +3 is zero.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 17.1.6.8 | `0x1468` | 6 | `0xff7c` | `0x119aa` | — | `0x16812` | +3 at `0x1472` |
| 17.2.9.2 | `0x1468` | 6 | `0x106c4` | `0x12102` | `0x106cc` | `0x16F72` | +3 at `0x1472` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 17.1.6.8 | `0xF0F8` | `0xF1B2` | `0xFEDC` | +3 → `0x1624` |
| 17.2.9.2 | `0xF814` | `0xF8CE` | `0x10624` | +3 → `0x1638` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.2.9.2 | `aa09845f` | `0x18a30` | `0x18a60` | `0x2001bba0` |

No matching `0xEE` dispatcher was found in the following firmware.

- 17.1.6.8

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
