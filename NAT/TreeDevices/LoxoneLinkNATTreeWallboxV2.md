# WallboxTree_V2

## Large firmware updates

Gen1 **17.3.12.11** selects this path for product `0x8023` at hardware revision 2. All six sampled V2 applications from **17.1.9.2** through **17.3.12.3** initialize a large-update callback. In **17.3.12.3** the wrapper at `0x4AE68` reaches `0x5324C`. The package carries a [prerequisite stage](../LoxoneLinkNATTreeLargeUpdate.md#wallbox-prerequisite-stage) at **17.3.12.1** after the first image. See [0xEE transaction and payloads](../LoxoneLinkNATTreeLargeUpdate.md).

The startup copy and initializer installed a nonzero callback in each image. The wrapper reached the receiver for all nine `0xEE` operations in simulation. The [original Wallbox](LoxoneLinkNATTreeWallbox.md#large-firmware-updates) leaves the slot empty. See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee).

| Firmware | RAM slot | Wrapper | Receiver |
| --- | --- | --- | --- |
| 17.1.9.2 | `0x240001e0` | `0x61b60` | `0x6b3e0` |
| 17.3.9.14 | `0x240001d4` | `0x73fa8` | `0x7dc48` |
| 17.3.9.30 | `0x240001c0` | `0x47480` | `0x4fb08` |
| 17.3.11.6 | `0x24000460` | `0x496a8` | `0x51a2c` |
| 17.3.11.23 | `0x24000384` | `0x4a9c8` | `0x52dc4` |
| 17.3.12.3 | `0x24000384` | `0x4ae68` | `0x5324c` |

## Firmware 17.3.12.3

Config 17.3.12.11 record 168 contains a separate application. Its callback table is at `0x57AF8`. The receive callback at `0xF516` delegates to `0x1E5F8`, which selects digital event `0x80`, analog event `0x82` and event `0xD0` among others. Like [WallboxTree](LoxoneLinkNATTreeWallbox.md) it tests the analog index against zero.

The [tagged configuration](../LoxoneLinkNATTreeConfiguration.md) callback at `0xF6AC` delegates first to `0x2970`, then processes a local switch.

| Tag | Local action |
| --- | --- |
| `0x40–0x42` | Three distinct word slots. In particular `0x41` has a handler here, unlike WallboxTree 17.3.10.8. |
| `0x43`, `0x44` | Convert nonzero values to true in two separate byte slots. |
| `0x45` | Length comparison at `0xF7DC`. No independent setting established. |
| `0x46` | Separate processing at `0xF7E4` including a low-byte conversion. |
| `0x47` | Separate processing at `0xF840` including a test for `0xFF`. |

The two applications ship together. This comparison does not date a migration between hardware revisions.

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

**17.3.12.3** explicitly identifies nonzero descriptor byte **+3 as a fragmented-message CRC failure**. The receive wrapper at `0xF516` calls `0x1E5F8`. The load at `0x1E602` and branch at `0x1E606` lead to `0x1E766` for any nonzero byte. The handler passes `MSCOM` and `FragmentedCrcFail` to the diagnostic routine at `0x15648` and leaves the switch. With +3 zero it accepts receive classes 0 and 1 at +2.

The literal pointers at file offsets `0x1E7A8` and `0x1E7AC` are `0x0807B7EC` and `0x0807B7F4`. Subtract the image base `0x08020000` to find the strings at `0x5B7EC` and `0x5B7F4`. The receive slot at `0x57B04` points to `0x0802F517` (Thumb wrapper).

### What reaches the callback

The dispatcher clears the six-byte descriptor at `sp+0x210` (`0x17A8–0x17AE`). The event starts at `sp+0x0C`. The ordinary path translates at `0x1866` and calls the wrapper indirectly at `0x1874`.

For `0xF0/0xF1`, the call at `0x17D0` enters `0x53A84`. The CRC comparison at `0x53B3C` returns **4** on mismatch (`0x53B40`) and **0** on completion (`0x53B4A`). The status goes to `sp+0x217`, outside the descriptor. The nonzero branch at `0x17E0` skips the translation and callback at `0x17F4` and `0x1802`.

Thus the diagnostic names the intended failure flag, while this dispatcher filters failures before delivery. No value other than zero was observed being assigned to +3 on these paths. There is no basis for encoding 4 at +3 or adding a byte to a Tree frame. See the [standalone comparison](../LoxoneLinkNATTreeConfiguration.md#fragment-crc-failure).
