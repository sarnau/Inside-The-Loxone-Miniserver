# DownlightTree (0x802e)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.9.29 · Config 17.3.12.11 record 260** (tagged configuration at `0x1648`, receive callback at `0x1594`)

Config 17.1.7.27 carries 16.3.2.25 for this ID. The 17.3.9.29 receive path now accepts 0 or 1 at callback metadata offset 2 when offset 3 is zero. The earlier receiver required zero at both offsets. See [Receive callback metadata](#receive-callback-metadata) for the local classification.

Wire command → receive event via the translator at `0xDA4C`. `0x84 → 0x83`, `0x88 → 0x8E`, `0x8A → 0x9B`, `0x8B → 0xB0`, `0xA9 → 0xB1`. In both grouped events the application compares bytes 0–3 with tag `0x41` and checks bytes 5–6 and 7–10 against separate saved values.

The 16.3.2.25 receiver already selects the same six events. In 17.3.9.29 the jump table at 0x4354 selects events `0x83`, `0x8E`, `0x9B`, `0xA8`, `0xB0` and `0xB1`. The last two share a handler that compares a leading word with the group setting. The configuration routine at 0x5904 unpacks `0x40` into four bytes, least significant first. The special scalar 101 sets all four entries to 101. Tag `0x41` stores the group word.

### Receive audit

The earliest **16.3.2.25** sample distinguishes `0x41`. **17.2.9.7** already distinguishes both `0x40` and `0x41`. In **17.4.12.22** grouped events read a word at body offset 0 and a halfword at 5. The remaining four bytes are read as individual bytes for `0xB0` and two halfwords for `0xB1`.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 16.3.2.25 | 83, 8E, 9B, A8, B0–B1 | 41 |
| 17.2.9.7, 17.3.9.29, 17.4.12.22 | 83, 8E, 9B, A8, B0–B1 | 40–41 |

## Miniserver evidence

**17.1.6.30** already contains the Gen 3 writer. In **17.3.12.11** `CControlObjectTreeLightGen3.LoadDeviceConfiguration` (`0xC7C064`) assigns pairs of four-byte tags starting at `0x40` and advances by two per light actor. The first entry carries the link-loss value and the second the group ID. Values 100 and 101 are special fallback choices. The first group pair is therefore `0x40/0x41`. [Grouped broadcasts](../LoxoneLinkNATTreeServer.md#lighting) put the ID last on the wire. The event dispatcher sees the ID first.

Server 17.3.12.11 · `CControlObjectTreeLightGen3.LoadDeviceConfiguration` at `0xc7c064`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

Config **17.3.12.11** distinguishes the shared `LightGen3` class from `LightGen3Ceiling`. The latter owns the presence properties. The common light-actor pair starts with the fallback followed by the group identifier. The Config property list gives no basis for adding the ceiling-only presence tags to this model.

Config **17.1.6.30** is the earliest sampled executable containing `CControlObjectTreeLightGen3`.

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.9.29** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts class 0 (addressed) and class 1 (broadcast) when +3 is zero. The wrapper delegates this check to `0x431C`.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 16.3.2.25 | `0x8b0` | 6 | `0x2314` | `0x3a62` | — | `0x86DC` | +3 at `0xBF2C` |
| 17.3.9.29 | `0x1594` | 6 | `0x7950` | `0x913e` | `0x7958` | `0xDEC2` | +3 at `0x4326` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 16.3.2.25 | `0x1718` | `0x17D2` | `0x2274` | +3 → `0xBF76` |
| 17.3.9.29 | `0x6D2C` | `0x6DE6` | `0x78B0` | +3 → `0x432C` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.2.9.7 | `7ad9f3cb` | `0x8708` | `0x8724` | `0x20005d10` |
| 17.3.9.29 | `724d9ac4` | `0x88c0` | `0x88dc` | `0x20005d28` |
| 17.4.12.22 | `c45fd3dc` | `0x65d4` | `0x65f0` | `0x20005cf0` |

No matching `0xEE` dispatcher was found in the following firmware.

- 16.3.2.25

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
