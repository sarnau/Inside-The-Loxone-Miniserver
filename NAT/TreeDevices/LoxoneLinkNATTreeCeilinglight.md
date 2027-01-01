# CeilinglightTree (0x802c)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.9.29 · Config 17.3.12.11 record 353** (tagged configuration at `0x1770`, receive callback at `0x169C`)

Config 17.1.7.27 carries 16.3.2.25 for this ID. The 17.3.9.29 receive path now accepts 0 or 1 at callback metadata offset 2 when offset 3 is zero. The earlier receiver required zero at both offsets. See [Receive callback metadata](#receive-callback-metadata) for the local classification.

Wire command → receive event via the translator at `0xDF34`. `0x84 → 0x83`, `0x88 → 0x8E`, `0x8A → 0x9B`, `0x8B → 0xB0`, `0xA9 → 0xB1`. In both grouped events the application compares bytes 0–3 with tag `0x41` and checks bytes 5–6 and 7–10 against separate saved values.

The 16.3.2.25 receiver already selects the same six events. In 17.3.9.29 the jump table at 0x4540 selects events `0x83`, `0x8E`, `0x9B`, `0xA8`, `0xB0` and `0xB1`. The last two share a handler that compares a leading word with the group setting. The configuration routine at 0x5AFC unpacks `0x40` into four bytes, least significant first. The special scalar 101 sets all four entries to 101. Tag `0x41` stores the group word. The ceiling light also forwards events to a second receiver at 0x108BC.

### Receive audit

The light and presence callbacks both run in the tested default metadata state. **16.3.2.25** already distinguishes `0x41` and `0x4E–0x55`. A separate light tag `0x40` branch is visible by **17.2.9.7**. In **17.4.12.22** metadata byte 2 equal to 1 limits forwarding to grouped events `0xB0` and `0xB1` at `0x10D0`.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 16.3.2.25 | 32, 80, 82–83, 8E, 9B, A8, B0–B1 | 41, 4E–55 |
| 17.2.9.7, 17.3.9.29, 17.4.12.22 | 32, 80, 82–83, 8E, 9B, A8, B0–B1 | 40–41, 4E–55 |

## Miniserver evidence

**17.1.6.30** already contains the Gen 3 writer. In **17.3.12.11** `CControlObjectTreeLightGen3.LoadDeviceConfiguration` (`0xC7C064`) assigns pairs of four-byte tags starting at `0x40` and advances by two per light actor. The first entry carries the link-loss value and the second the group ID. Values 100 and 101 are special fallback choices. The first group pair is therefore `0x40/0x41`. [Grouped broadcasts](../LoxoneLinkNATTreeServer.md#lighting) put the ID last on the wire. The event dispatcher sees the ID first.

**17.3.12.11** also calls `IPresenceDevice.DeviceConfiguration` at `0xD0AF04`. Its four-byte tags `0x4E–0x55` are, in order, presence threshold, alarm threshold, presence on-time, motion on-time, volume reporting cycle, brightness reporting cycle, maximum presence time and sensitivity.

Server 17.3.12.11 · `CControlObjectTreeLightGen3.LoadDeviceConfiguration` at `0xc7c064`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.1.6.30** already has the ceiling-specific property set. In **17.3.12.11** `0x4E` and `0x4F` are minimum sound levels for presence and alarm. `0x52` reports minimum and maximum volume (1–3600 seconds or 0 off), `0x53` is the brightness cycle and `0x54` limits sound-only presence after the last movement (0 disables the limit). These settings belong to the ceiling subclass.

Config **17.1.6.30** is the earliest sampled executable containing `CControlObjectTreeLightGen3Ceiling`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 17.1.6.30 | 1858 | 32300 | Presence Volume Threshold |
| 17.1.6.30 | 1859 | 32302 | Sound Level Alarm Volume Threshold |
| 17.1.6.30 | 1860 | 32306 | Overrun Time Presence |
| 17.1.6.30 | 1431 | 62198 | Overrun time motion |
| 17.1.6.30 | 1861 | 32304 | Volume Transmission Cycle |
| 17.1.6.30 | 1075 | 15291 | Brightness transmission cycle |
| 17.1.6.30 | 1969 | 62494 | Presence duration without motion |
| 17.1.6.30 | 1350 | 15293 | Sensitivity |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.9.29** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts class 0 (addressed) and class 1 (broadcast) when +3 is zero. The wrapper delegates this check to `0x4508`.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 16.3.2.25 | `0x918` | 6 | `0x2448` | `0x3e22` | — | `0x8AF0` | +3 at `0xC33C` |
| 17.3.9.29 | `0x169c` | 6 | `0x7b48` | `0x95d2` | `0x7b50` | `0xE3AA` | +3 at `0x4512` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 16.3.2.25 | `0x184C` | `0x1906` | `0x23A8` | +3 → `0xC386` |
| 17.3.9.29 | `0x6F24` | `0x6FDE` | `0x7AA8` | +3 → `0x4518` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.2.9.7 | `5c2cb854` | `0x89f8` | `0x8a14` | `0x20005f70` |
| 17.3.9.29 | `4e9de85d` | `0x8bb0` | `0x8bcc` | `0x20005f88` |
| 17.4.12.22 | `addd9d9f` | `0x67ec` | `0x6808` | `0x20005f50` |

No matching `0xEE` dispatcher was found in the following firmware.

- 16.3.2.25

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
