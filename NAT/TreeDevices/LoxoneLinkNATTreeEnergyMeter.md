# EnergyMeterTree (0x8024)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.10.23 · Config 17.3.12.11 record 306** (tagged configuration at `0x47A0`, receive callback at `0x3BB0`)

Config 17.1.7.27 carries 16.1.9.3 for this ID. The 17.3.10.23 receive path now accepts 0 or 1 at callback metadata offset 2 when offset 3 is zero. The earlier receiver required zero at both offsets. See [Receive callback metadata](#receive-callback-metadata) for the local classification. The earlier receiver dispatches `0xD0`. The new `0x9A` branch at 0x3BE8 also consumes eight bytes when enabled and the destination is empty. It forms the first word as `(LE16[0] << 16) + (byte[2] << 8) + byte[3]` and loads the second little-endian word at offset 4.

Wire command → receive event via the translator at `0xED98`. `0xA6 → 0x9A`.

The 14.4.9.15 image for this ID uses another package key. Its `0xD0` event forwards the body to 0x608 and its configuration delegates to 0x720, with a Modbus-style tag grouping. 15.0.4.7 tests `0x40–0x42` directly. Treat this as a product-level comparison.

The tables in 16.1.9.3 (0x3C30) and 17.3.10.23 (0x47F0) select `0x40–0x43` and `0x49–0x4D`. Tags `0x44–0x48` take the default branch. In the current image `0x40` stores a word and clears the `0x49` slot, `0x41` and `0x42` store bytes, and `0x43`, `0x49`, `0x4C` and `0x4D` store words. The receiver tests `0xD0` and `0x9A`.

### Receive audit

**17.3.9.7** already selects `0x9A` alongside `0xD0`, earlier than the previously compared **17.3.10.23**. Both are still present in **17.4.12.16**. Their outer branches delegate processing. The `0x44–0x48` gap between tag groups persists. The **14.4.9.15** grouped decoder should not be interpreted using the later scalar map.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 14.4.9.15 | D0 | — |
| 15.0.4.7 | D0 | 40–42 |
| 16.1.9.3 | D0 | 40–43, 49–4D |
| 17.3.9.7, 17.3.10.23, 17.4.12.16 | 9A, D0 | 40–43, 49–4D |

## Miniserver evidence

**14.4.9.25** has a separate `TreeEastron` writer. **15.1.8.5** has the Energy Meter writer with `0x40–0x42`. **16.0.6.3** adds `0x43`. **16.1.11.6** adds the conditional group `0x49–0x4D`.

In **17.3.12.11**, `LoadDeviceConfiguration` (`0xC47190`) writes four-byte values. `0x40` suppresses the running LED. `0x41` is wiring type (`Setting_GetWiringType`, `0xC438B4`) and `0x42` is wiring direction (`Setting_SetWiringDirection`, `0xC429BC`). The metering child supplies these from offsets `0x10` and `0x1C` respectively. `0x43` is the current-transformer configuration. `0x49` is the Wallbox regional mode. `0x4A–0x4D` are four values obtained from its supervisor with selectors 0–3. The Config mapping below identifies these settings.

The new `0x9A` branch is a [date/time handler](../LoxoneLinkNATTreeServer.md#date-and-time). The final word it stores is milliseconds since midnight. Its first word packs the year, month and day.

Server 17.3.12.11 · `CControlObjectTreeEnergyMeter.LoadDeviceConfiguration` at `0xc47190`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**15.1.8.5** through **17.3.12.11** expose the following wiring choices. The numeric selectors come from `GetWiringTypeOptions` and `Setting_GetWiringDirectionOptions` (`0xC49D88` and `0xC492B8` in 17.3.12.11).

| Tag | Config option values |
| --- | --- |
| `0x41` | 0 three-phase with neutral, 1 three-phase without neutral, 3 split phase, 4 three independent single phases with neutral |
| `0x42` | 0 top is input, 1 top is output |

**16.1.11.6** first exposes the regional settings alongside the conditional meter tags. In **17.3.12.11**, `CControlObjectWallbox.InitSettings` (`0x85A918`) binds properties 3200–3203 to supervisor offsets `0x2C`, `0x34`, `0x3C` and `0x44`. `GetConfiguration` (`0x84CCFC`) selects those same doubles. The meter writer converts each to an unsigned integer before sending four bytes.

| Tag | Property | Meaning |
| --- | ---: | --- |
| `0x49` | 3199 | 0 none, 1 Austrian TOR v1.2 |
| `0x4A` | 3200 | Nominal grid voltage in V |
| `0x4B` | 3201 | Undervoltage cutoff relative to nominal voltage |
| `0x4C` | 3202 | Delay before cutoff in seconds |
| `0x4D` | 3203 | Delay before resuming in seconds |

Resource 31590 labels the cutoff as a percentage while 31591 explains it using a per-unit ratio. The property bounds at `0x85ACD0` are 50 and 85. The writer converts the stored number directly to an integer, so `0x4B` carries whole percentage points. For example, 80% encodes as `50 00 00 00`.

Config **15.1.8.5** is the earliest sampled executable containing `CControlObjectTreeEnergyMeter`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 15.1.8.5 | 1375 | 30549 | Meter Type |
| 15.1.8.5 | 3114 | 31464 | Type of use |
| 15.1.8.5 | 3122 | 31483 | Wiring direction |
| 15.1.8.5 | 1073 | 11810 | Switch off status LEDs |
| 16.0.6.3 | 3181 | 31521 | Primary Current |
| 16.0.6.3 | 3182 | 31523 | Secondary Current |
| 16.0.6.3 | 3183 | 31525 | Permanently set CT ratio |
| 16.1.11.6 | 3197 | 32695 | Transmission cycle power [s] |
| 16.1.11.6 | 3198 | 32697 | Transmission cycle energy [s] |
| 17.3.12.11 | 3284 | 62688 | Monitor voltage loss |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.10.23** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts class 0 (addressed) and class 1 (broadcast) when +3 is zero.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 14.4.9.15 | `0x2e48` | 6 | `0x5a48` | `0x71c6` | — | `0xC3DC` | +3 at `0x2E52` |
| 15.0.4.7 | `0x30c0` | 6 | `0x6070` | `0x780a` | — | `0xCA68` | +3 at `0x30CA` |
| 16.1.9.3 | `0x34d4` | 6 | `0x7738` | `0x8f52` | — | `0xE264` | +3 at `0x34DE` |
| 17.3.10.23 | `0x3bb0` | 6 | `0x852c` | `0x9dd2` | `0x8534` | `0xF20E` | +3 at `0x3BBA` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 14.4.9.15 | `0x4B4C` | `0x4C06` | `0x59A8` | +3 → `0x2E76` |
| 15.0.4.7 | `0x51D4` | `0x528E` | `0x5FD0` | +3 → `0x30EE` |
| 16.1.9.3 | `0x689C` | `0x6956` | `0x7698` | +3 → `0x3502` |
| 17.3.10.23 | `0x7668` | `0x7722` | `0x848C` | +3 → `0x3C4E` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.3.9.7 | `9d1f87b1` | `0x8b3c` | `0x8b58` | `0x200084c4` |
| 17.3.10.23 | `62e73552` | `0x9500` | `0x951c` | `0x2000850c` |
| 17.4.12.16 | `27607615` | `0xd1ac` | `0xd1c8` | `0x20008c6c` |

No matching `0xEE` dispatcher was found in the following firmware.

- 14.4.9.15, 15.0.4.7, 16.1.9.3

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
