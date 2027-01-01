# SmokePresenceTree_EU, SmokePresenceTree_US (0x801b)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.10.14 · Config 17.3.12.11 record 240** (tagged configuration at `0x1DE0`, receive callback at `0x17C0`)

Config 17.1.7.27 carries 16.1.8.22, 17.1.6.19 for this ID. Compared with 17.1.6.19, the active scalar tags are unchanged. In 17.3.10.14 analog index 0 stores the low 16 bits of a nonzero value and index 1 stores the full word. Digital input to the device tests bits 0 and 31 (0x17F8–0x1836).

Wire command → receive event via the translator at `0x14DB8`. `0x14 → 0x32`, `0x80 → 0x80`, `0x81 → 0x82`.

The scalar switch handles `0x40–0x49`, `0x4C` and `0x4D`. Both `0x4A` and `0x4B` take the default path. `0x4C` stores a word and `0x4D` stores the low 16 bits (0x1EDE–0x1EEC). The extra `0x4D` branch and event `0xD2` are already present in 17.1.6.19. The current receiver also tests events `0x80`, `0x32` and `0x82`.

**16.1.8.22 · Config 17.3.12.11 record 241** (tagged configuration at `0x21BC`, receive callback at `0x1BB0`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

Wire command → receive event via the translator at `0x14238`. `0x14 → 0x32`, `0x80 → 0x80`, `0x81 → 0x82`.

This variant handles `0x40–0x49` and `0x4C`. The table at 0x221C sends `0x4A` and `0x4B` to the default branch and ends before `0x4D`. Receive events include `0x80`, `0x32`, `0x82` and `0xD0`. Firmware 16.1.10.17 has the same tag selection at 0x2214. The product ID alone cannot distinguish the two layouts.

### Receive audit

**17.1.6.19** and **17.1.7.6** have both a no-op `0xD0` branch and event `0xD2`. From **17.1.8.18** only the latter appears in this pair. It tests body byte 1 for `0xC3`, then forwards the data at body offset 4 with an eight-bit count of byte 0 minus four. The wire mapping and meaning of bytes 2–3 remain open. Tag `0x4D` first appears here in **17.1.6.19**. The later event `0x32` traces stop inside the handler.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 16.1.8.22, 16.1.10.17 | 32, 80, 82, D0 | 40–49, 4C |
| 17.1.6.19, 17.1.7.6 | 32, 80, 82, D0, D2 | 40–49, 4C–4D |
| 17.1.8.18, 17.3.10.9, 17.3.10.14 | 32, 80, 82, D2 | 40–49, 4C–4D |

## Miniserver evidence

The server class name predates the standalone product. **15.1.8.5** has a tagged writer with `0x40–0x48` and `0x4B`. **16.0.6.3** selects `0x40–0x49` and `0x4C`. **17.1.6.30** adds `0x4D`. These observations date the server writer only.

In **17.3.12.11** `LoadDeviceConfiguration` at `0xAB00E8` passes four bytes for each entry, including settings the device narrows to a byte or halfword.

| Tag | Setting |
| --- | --- |
| `0x40`, `0x41` | Application type and interconnection |
| `0x42`, `0x43` | Presence and alarm thresholds |
| `0x44`, `0x45` | Motion on-time and presence on-time, in that order |
| `0x46`, `0x47` | Reporting cycle and brightness reporting cycle |
| `0x48`, `0x49` | Sensitivity and use in brightness controller |
| `0x4C`, `0x4D` | On-time limit and a separate constant 900 |

The earlier `0x4B` has no confirmed equivalence to `0x4C`. Record 241 lacks the final `0x4D` handler.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.3.11.11 | 21 | 2 | `0x4faa6c` |
| 11.1.9.3 | 47 | 2 | `0x5701c0` |

Server 17.3.12.11 · `CControlObjectTreeSmokePresence.LoadDeviceConfiguration` at `0xab00e8`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**15.1.8.5** already registers detection mode and interconnection (3158 and 3159). In **17.3.12.11**, `GetApplicationTypeOptions` (`0xAB13F8`) assigns resources 43002–43004 sequentially. Tag `0x40` selects 0 smoke and heat, 1 smoke, 2 heat. Tag `0x41` controls interconnection on the same Tree branch. Tag `0x46` reports minimum and maximum volume at intervals of 1–3600 seconds, with 0 disabling periodic reports. Tag `0x4C` limits presence sustained by noise without motion (0 disables this limit).

Config **11.0.4.29** is the earliest sampled executable containing `CControlObjectTreeSmokePresence`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 11.0.4.29 | 1858 | 32300 | Presence Volume Threshold |
| 11.0.4.29 | 1859 | 32302 | Sound Level Alarm Volume Threshold |
| 11.0.4.29 | 1860 | 32306 | Overrun Time Presence |
| 11.0.4.29 | 1861 | 32304 | Volume Transmission Cycle |
| 11.0.4.29 | 1350 | 15293 | Sensitivity |
| 12.0.2.24 | 1431 | 62198 | Overrun time motion |
| 12.0.2.24 | 1075 | 15291 | Brightness transmission cycle |
| 15.1.8.5 | 3158 | 43000 | Fire alarm detection mode |
| 15.1.8.5 | 3159 | 43005 | Enable Interconnection |
| 15.1.8.5 | 1969 | 62494 | Presence duration without motion |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

The dispatcher does not copy a receive class on the examined path.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 16.1.8.22 | `0x1bb0` | 6 | `0xde00` | `0xe92a` | — | `0x14634` | +3 at `0x1BBA` |
| 16.1.10.17 | `0x1b78` | 6 | `0xda04` | `0xe556` | — | `0x14264` | +3 at `0x1B82` |
| 17.1.6.19 | `0x2014` | 6 | `0xfb20` | `0x106b6` | — | `0x163EA` | +3 at `0x201E` |
| 17.3.10.14 | `0x17c0` | 6 | `0xec08` | `0xf79e` | — | `0x1522E` | +3 at `0x17C2` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 16.1.8.22 | `0xCF78` | `0xD032` | `0xDD60` | +3 → `0x1C8E` |
| 16.1.10.17 | `0xCB7C` | `0xCC36` | `0xD964` | +3 → `0x1C88` |
| 17.1.6.19 | `0xEC98` | `0xED52` | `0xFA80` | +3 → `0x216E` |
| 17.3.10.14 | `0xDD80` | `0xDE3A` | `0xEB68` | +3 → `0x17D8` |

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 16.1.8.22, 16.1.10.17, 17.1.6.19, 17.1.7.6, 17.1.8.18, 17.3.10.9, 17.3.10.14

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
