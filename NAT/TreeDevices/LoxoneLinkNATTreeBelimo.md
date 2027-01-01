# BelimoTree (0x8020)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.2.12.15 · Config 17.3.12.11 record 284** (tagged configuration at `0xAA0`, receive callback at `0x71C`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

Wire command → receive event via the translator at `0xFF04`. `0x80 → 0x80`, `0x81 → 0x82`.

For event `0xC0` the first payload byte is a selector. The upper bound progresses from `0x15` in 12.4.6.24 to `0x20` in 13.3.3.22, `0x21` in 14.2.6.6 and 14.5.11.8, then `0x22` in 16.2.12.15 (0x752). This is a range check, not proof every selector has a function. Events `0x80` and `0x82` also reach the callback.

14.2.6.6 handles `0x40` as a Boolean and `0x41` as a scalar. In 16.2.12.15 tag `0x42` starts initialization. For `0x42–0x51` the handler forwards the low byte only when it differs from `0xFF` and bit 16 is set (0xB26–0xB74).

### Receive audit

**12.4.6.24–16.2.12.15** include no-op cases for events `0x80` and `0x82`. Event `0xC0` actually reads the first body byte. The grouped `0x42–0x51` processing in **16.2.12.15** shares code. The table shows the distinct initialization branch at `0x42`. A full selector-to-payload map for `0xC0` remains open.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 12.4.6.24, 13.3.3.22, 14.2.6.6, 14.5.11.8 | 80, 82, C0 | 40–41 |
| 16.2.12.15 | 80, 82, C0 | 40–42 |

## Miniserver evidence

**13.0.7.26** already has the two fixed tag writes. **17.3.12.11** delegates to `CommonBelimo.LoadDeviceConfiguration` (`0xBF26A4`). `0x40` carries MP-Bus supply activation and `0x41` the device-status update cycle, both four bytes. Their sources match `SetMPBusSupplyActive` and `SetUpdateCycleTimeDeviceStatus`. The later per-address entries use calculated keys. The full meaning of their packed flags remains unresolved.

Server 17.3.12.11 · `CControlObjectTreeBelimoDevice.LoadDeviceConfiguration` at `0xbe28d8`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**13.0.7.26** already exposes properties 2070 and 2096. In **17.3.12.11**, resources 38043–38044 specify seconds and a range of 10–600 for tag `0x41`. The child sensor menu (`0xBF0B60`) lists 0 active mV, 1 passive 850–1600 Ω, 2 passive 200–50000 Ω, 3 digital and 4 unassigned. The packed per-address fields have not been independently matched to these menu values.

Config **13.0.7.26** is the earliest sampled executable containing `CControlObjectTreeBelimoDevice`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 13.0.7.26 | 2070 | 38016 | MP-Bus Supply |
| 13.0.7.26 | 2096 | 38043 | Device Status Update Cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

The dispatcher does not copy a receive class on the examined path.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With five bytes cleared, the copy length occupies +0 and the handler checks +2 then +1. The zero at +3 is outside this pair. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 12.4.6.24 | `0x6de` | 5 | `0x59f0` | `0x6fb2` | — | `0xC372` | +2 at `0x6E8` |
| 13.3.3.22 | `0x704` | 6 | `0x8d48` | `0xa446` | — | `0xF8BC` | +3 at `0x70E` |
| 14.2.6.6 | `0x71c` | 6 | `0x95d8` | `0xacda` | — | `0xFF54` | +3 at `0x726` |
| 14.5.11.8 | `0x71c` | 6 | `0x967c` | `0xaebe` | — | `0x10154` | +3 at `0x726` |
| 16.2.12.15 | `0x71c` | 6 | `0x9724` | `0xaf86` | — | `0x10300` | +3 at `0x726` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The five-byte descriptor uses +2 for this check, with lower confidence in the original field name. The six-byte descriptor uses +3. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 12.4.6.24 | `0x51D8` | `0x5292` | `0x5950` | +2 → `0x772` |
| 13.3.3.22 | `0x8160` | `0x821A` | `0x8CA8` | +3 → `0x81A` |
| 14.2.6.6 | `0x8758` | `0x8812` | `0x9538` | +3 → `0x832` |
| 14.5.11.8 | `0x8808` | `0x88C2` | `0x95DC` | +3 → `0x832` |
| 16.2.12.15 | `0x8888` | `0x8942` | `0x9684` | +3 → `0x832` |

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 12.4.6.24, 13.3.3.22, 14.2.6.6, 14.5.11.8, 16.2.12.15

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
