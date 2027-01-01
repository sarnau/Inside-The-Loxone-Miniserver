# WallboxTree (0x8023)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.10.8 · Config 17.3.12.11 record 178** (tagged configuration at `0x7D60`, receive callback at `0x7B70`)

Config 17.1.7.27 carries 17.1.7.20 for this ID. The 17.3.10.8 receive path now accepts 0 or 1 at callback metadata offset 2 when offset 3 is zero. The earlier receiver required zero at both offsets. See [Receive callback metadata](#receive-callback-metadata) for the local classification.

Wire command → receive event via the translator at `0x17A70`. `0x80 → 0x80`, `0x81 → 0x82`.

14.3.8.3 and 14.5.11.29 store `0x40` and `0x42` as words. `0x41` and `0x43` take the default branch. By 15.3.10.14 tags `0x43` and `0x44` convert nonzero values to 1 (table at 0x7200). Both persist in 16.1.8.4. In 17.1.6.19, 17.1.7.20 and 17.3.10.8 the switch extends to `0x45`, which takes the default branch just like `0x41`. The current Boolean handlers are at 0x7DFA and 0x7E16.

Event `0x80` takes bit 0, `0x82` takes the index 0 value word and `0xD0` passes its body to a separate decoder. Event `0x12` appears by 15.3.10.14 and sets a flag at 0x7C08 in 17.3.10.8. The extra comparisons against `0x10`, `0xA9` and `0x9A` lead directly to exits in this callback. See also [Wallbox V2](LoxoneLinkNATTreeWallboxV2.md).

### Receive audit

By **15.3.10.14** event `0x12` has a separate path. In **17.4.12.15** it sets a byte flag at `0x813C`. Events `0x10`, `0x9A` and `0xA9` reach no-ops there, while `0xD0` passes the body to another decoder. The nested payload remains outside this callback trace. Tag `0x41` can enter a default branch even when present in the switch range. Keep this application separate from V2.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 13.3.3.14 | 80, 82, D0 | 40–42 |
| 14.3.8.3, 14.5.11.29 | 80, 82, D0 | 40–43 |
| 15.3.10.14, 16.1.8.4 | 12, 80, 82, D0 | 40–44 |
| 17.1.6.19, 17.1.7.20, 17.3.10.8, 17.4.12.15 | 10, 12, 80, 82, 9A, A9, D0 | 40–45 |

## Miniserver evidence

**14.0.3.28** through **17.1.7.27** show explicit power tags `0x40–0x42`. In **17.3.12.11** `LoadDeviceConfiguration` at `0xBB30E0` also writes `0x46` and conditionally `0x47` for hardware above version 1. `NeedAddChildIoToConfigData` (`0xBB1C1C`) filters V2-only I/O on older hardware.

| Tag | Server encoding in 17.3.12.11 |
| --- | --- |
| `0x40`, `0x41` | Maximum and minimum power respectively, four bytes each |
| `0x42` | Link-loss setting. Type 0 writes `0xFFFFFFFF`, type 1 writes zero and type 2 writes the configured value multiplied by 1000 and converted to an integer. |
| `0x46` | Phase count as a four-byte scalar |
| `0x47` | Validated EVSE identifier, variable length |

The presence of minimum power in a server record does not guarantee processing by the original Wallbox. Its `0x41` case exits. The explicit server writer does not name the two receiver Boolean slots `0x43` and `0x44`.

Server 17.3.12.11 · `CControlObjectTreeWallbox.LoadDeviceConfiguration` at `0xbb30e0`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

The common Wallbox settings in **14.0.3.28** use kW for the user-entered minimum and maximum. The link-loss menu maps 0 to keeping the last state, 1 to stopping and 2 to limiting charging to the configured value. For `0x42` the latter converts kW to W. **17.3.12.11** adds phase configuration 3283 and EVSE ID 3289 to the Tree class. Tag `0x46` selects the phase count. The variable identifier at `0x47` describes a public charging point (62695–62696). The [regional cutoff settings](LoxoneLinkNATTreeEnergyMeter.md#loxone-config) are sent to the meter.

Config **14.0.3.28** is the earliest sampled executable containing `CControlObjectTreeWallbox`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 14.0.3.28 | 1325 | 15313 | Loss of connection |
| 14.0.3.28 | 1330 | 15318 | Value |
| 17.3.12.11 | 3283 | 62683 | Phase configuration |
| 17.3.12.11 | 3289 | 62695 | EVSE ID |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.10.8** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts class 0 (addressed) and class 1 (broadcast) when +3 is zero.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 13.3.3.14 | `0x5e90` | 6 | `0xfa48` | `0x1038e` | — | `0x148AC` | +3 at `0x5EA0` |
| 14.3.8.3 | `0x66a4` | 6 | `0x10bec` | `0x115ee` | — | `0x16084` | +3 at `0x66B4` |
| 14.5.11.29 | `0x6a8c` | 6 | `0x1118c` | `0x11b8e` | — | `0x16624` | +3 at `0x6A9C` |
| 15.3.10.14 | `0x6d80` | 6 | `0x115c8` | `0x11fe6` | — | `0x16A80` | +3 at `0x6D90` |
| 16.1.8.4 | `0x71ec` | 6 | `0x11bcc` | `0x125ee` | — | `0x17090` | +3 at `0x71FC` |
| 17.1.6.19 | `0x79c4` | 6 | `0x12d0c` | `0x135fe` | — | `0x17D0E` | +3 at `0x79D4` |
| 17.1.7.20 | `0x7a24` | 6 | `0x12d54` | `0x13646` | — | `0x17D56` | +3 at `0x7A34` |
| 17.3.10.8 | `0x7b70` | 6 | `0x12ed8` | `0x137da` | `0x12ee0` | `0x17EE6` | +3 at `0x7B80` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 13.3.3.14 | `0xEE7C` | `0xEF36` | `0xF9A8` | +3 → `0x5F4A` |
| 14.3.8.3 | `0xFD04` | `0xFDBE` | `0x10B4C` | +3 → `0x671E` |
| 14.5.11.29 | `0x10304` | `0x103BE` | `0x110EC` | +3 → `0x6B06` |
| 15.3.10.14 | `0x10740` | `0x107FA` | `0x11528` | +3 → `0x6E0C` |
| 16.1.8.4 | `0x10D44` | `0x10DFE` | `0x11B2C` | +3 → `0x7278` |
| 17.1.6.19 | `0x11E88` | `0x11F42` | `0x12C6C` | +3 → `0x7A66` |
| 17.1.7.20 | `0x11ED0` | `0x11F8A` | `0x12CB4` | +3 → `0x7AC6` |
| 17.3.10.8 | `0x12028` | `0x120E2` | `0x12E38` | +3 → `0x7C1E` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

The [Wallbox V2](LoxoneLinkNATTreeWallboxV2.md#large-firmware-updates) shares product ID `0x8023`. Gen1 **17.3.12.11** selects the large updater for hardware revision 2.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.3.10.8 | `ddf555ab` | `0x18744` | `0x18774` | `0x20008fc4` |
| 17.4.12.15 | `d1672b3d` | `0x18cd8` | `0x18d08` | `0x200092ec` |

No matching `0xEE` dispatcher was found in the following firmware.

- 13.3.3.14, 14.3.8.3, 14.5.11.29, 15.3.10.14, 16.1.8.4, 17.1.6.19, 17.1.7.20

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
