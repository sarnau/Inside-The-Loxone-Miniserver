# WDLightTree (0x8025)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.9.29 · Config 17.3.12.11 record 181** (tagged configuration at `0xFA4`, receive callback at `0xC68`)

Config 17.1.7.27 carries 15.6.5.2 for this ID. The 17.3.9.29 receive path now accepts 0 or 1 at callback metadata offset 2 when offset 3 is zero. The earlier receiver required zero at both offsets. See [Receive callback metadata](#receive-callback-metadata) for the local classification.

Wire command → receive event via the translator at `0x88E0`. `0x84 → 0x83`, `0x88 → 0x8E`, `0x8A → 0x9B`, `0x8B → 0xB0`. In the `0x8B` event body, bytes 0–3 carry the comparison word, 5–6 the fade and 10 the output level. The RGBW dimmer reads its comparison word from the reassembled body at 8–11. The two offsets refer to different processing stages.

13.3.3.1 dispatches events `0x83`, `0x8E` and `0x9B`. By 14.4.8.24 the receiver also tests `0xB0`. The grouped path compares a four-byte prefix with the identifier held as a 16-bit value from tag `0x40`. A zero fade becomes 1. The current configuration handler also reads byte 3 and the low byte of the word at 4 in a shared channel record when byte 1 equals 1.

### Receive audit

**13.3.3.1** selects three events. **14.4.8.24** adds the observed grouped `0xB0` path and tag `0x40`. By **15.6.5.2**, the tested `0x83` path reads the last value byte without the earlier separate access at body byte 1. In **17.4.12.17** the grouped path reads fade at body 5–6 and level at 10.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 13.3.3.1 | 83, 8E, 9B | — |
| 14.4.8.24, 14.5.10.24, 15.6.5.2, 17.1.7.6, 17.3.9.29, 17.4.12.17 | 83, 8E, 9B, B0 | 40 |

## Miniserver evidence

**10.0.9.24** already builds grouped `0x8B`. **17.3.12.11** confirms the [broadcast layout](../LoxoneLinkNATTreeServer.md#lighting). Bytes 2–3 are fade, byte 7 is white and 8–11 hold the group ID. These correspond to event-body offsets 5–6, 10 and 0–3. The server’s byte 0 is absent from that normalized body. The device compares the group with a narrowed 16-bit identifier. A separate named server writer for this product was not established, so the Gen 3 pair layout cannot be assumed.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**14.0.3.28** already lists W & D Light Tree (10848). By **15.1.8.5** this reads Wever & Ducré Light Tree. **17.3.12.11** retains that identity. The name change supplies no evidence for a new `0x8B` layout. Use the receiver’s translated offsets above.

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.9.29** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts class 0 (addressed) and class 1 (broadcast) when +3 is zero.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With five bytes cleared, the copy length occupies +0 and the handler checks +2 then +1. The zero at +3 is outside this pair. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 13.3.3.1 | `0x720` | 5 | `0x20a0` | `0x32e6` | — | `0x7F32` | +2 at `0x72A` |
| 14.4.8.24 | `0x7f0` | 6 | `0x22b8` | `0x35da` | — | `0x82DC` | +3 at `0x7FA` |
| 14.5.10.24 | `0x8e8` | 6 | `0x23b0` | `0x39c6` | — | `0x844C` | +3 at `0x8F2` |
| 15.6.5.2 | `0x8e0` | 6 | `0x2474` | `0x3aae` | — | `0x856C` | +3 at `0x8EA` |
| 17.3.9.29 | `0xc68` | 6 | `0x2968` | `0x3fea` | `0x2970` | `0x8C5C` | +3 at `0xC72` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The five-byte descriptor uses +2 for this check, with lower confidence in the original field name. The six-byte descriptor uses +3. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 13.3.3.1 | `0x1534` | `0x15EE` | `0x2000` | +2 → `0x7F8` |
| 14.4.8.24 | `0x16E4` | `0x179E` | `0x2218` | +3 → `0x92A` |
| 14.5.10.24 | `0x17DC` | `0x1896` | `0x2310` | +3 → `0xA22` |
| 15.6.5.2 | `0x1878` | `0x1932` | `0x23D4` | +3 → `0xA6E` |
| 17.3.9.29 | `0x1D44` | `0x1DFE` | `0x28C8` | +3 → `0xE52` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.3.9.29 | `ec79fccd` | `0x384c` | `0x3868` | `0x2000210c` |
| 17.4.12.17 | `6ac9af01` | `0x8050` | `0x806c` | `0x200025c0` |

No matching `0xEE` dispatcher was found in the following firmware.

- 13.3.3.1, 14.4.8.24, 14.5.10.24, 15.6.5.2, 17.1.7.6

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
