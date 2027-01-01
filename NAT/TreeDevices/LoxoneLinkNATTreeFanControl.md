# FanControlTree (0x8029)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.1.9.4 · Config 17.3.12.11 record 194** (tagged configuration at `0x6C4`, receive callback at `0x634`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

Wire command → receive event via the translator at `0x81CC`. `0x80 → 0x80`, `0x81 → 0x82`.

15.5.3.6 and 16.1.9.4 receive events `0x80` and `0x82`. Shared tags 5–8 reach the channel configuration code. For byte 1 equal to 1 the handler reads the word at 4 and sets a flag only when byte 2 has bit 5 set and the word is at most 100 (0x710–0x746).

### Receive audit

**15.5.3.6–17.4.12.15** select shared channel tags `0x05–0x08`. In **17.4.12.15** a helper result is dereferenced at `0x4178`. The following code reads channel byte 1, bit 5 of byte 2 and the word at 4. This requires a longer value than the four-byte probe. The `0x80` branch itself reaches a no-op.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 15.5.3.6, 16.1.9.4, 17.4.12.15 | 80, 82 | 05–08 |

## Miniserver evidence

**16.0.6.3** already has `SetLinkLostValue`. In **17.3.12.11** `GetLinkLostValue` and `GetLinkLostStateType` (`0xB99658`, `0xB99720`) read the analog output child. In the [shared I/O format](../LoxoneLinkNATTreeServer.md#channel-records), tag `0x05` represents analog outputs and flag `0x20` marks the link-loss field. The receiver’s test against 100 applies to that fallback value. Its expanded channel structure differs from the packed bytes.

Server 17.3.12.11 · `CControlObjectTreeFanControl.SetLinkLostValue` at `0xb995f8`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**16.0.6.3** already exposes separate link-loss mode and fallback value properties (1325 and 1330). **17.3.12.11** describes the fallback as an output value applied after loss of communication. The analog child supplies the channel record. Neither Config property number is a tag in the payload.

Config **16.0.6.3** is the earliest sampled executable containing `CControlObjectTreeFanControl`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 16.0.6.3 | 1073 | 11810 | Switch off status LEDs |
| 16.0.6.3 | 1325 | 15313 | Loss of connection |
| 16.0.6.3 | 1330 | 15318 | Value |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

The dispatcher does not copy a receive class on the examined path.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 15.5.3.6 | `0x634` | 6 | `0x219c` | `0x3966` | — | `0x857C` | +3 at `0x63E` |
| 16.1.9.4 | `0x634` | 6 | `0x21cc` | `0x3996` | — | `0x85C8` | +3 at `0x63E` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 15.5.3.6 | `0x15A0` | `0x165A` | `0x20FC` | +3 → `0x68C` |
| 16.1.9.4 | `0x15D0` | `0x168A` | `0x212C` | +3 → `0x68C` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.4.12.15 | `1482998e` | `0x78e0` | `0x78fc` | `0x20002a70` |

No matching `0xEE` dispatcher was found in the following firmware.

- 15.5.3.6, 16.1.9.4

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
