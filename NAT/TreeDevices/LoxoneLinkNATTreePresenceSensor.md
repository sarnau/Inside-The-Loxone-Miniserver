# PresenceSensorTree (0x801a)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.1.5.12 · Config 17.3.12.11 record 331** (fixed revision 3, 52 bytes, registration at `0x1344`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

11.1.9.1 already uses 47 bytes. Revision 3 is present by 11.2.12.11. In the later layout two word positions move from 31 and 39 to 32 and 40. The word at 44 is multiplied by 1000 (0x1B7A). Defaults at offsets 8, 10, 12 and 14 are 75, 150, 300 and 300. Both words at 16 and 20 start at `0xFFFFFFFF`. Offsets 24, 26 and 28 start at 1, 10 and 900.

The receive path at 0x1A2E tests digital `0x80` bit 0. For `0x81` it scales a nonzero index 0 value by 1000 and takes the index 1 word directly.

### Receive audit

From **10.5.2.19** through **17.4.12.14** eleven images contain the same outbound `0x8E` construction. After clearing the frame the sender sets index 0 and value 4. The command load is at `0x3D44` in the first and `0x1680` in the last. The trigger meaning remains open. On reception the sampled `0x14` branch appears in **11.1.9.1** and `0x80` in **12.4.1.31**. These changes are independent of record growth.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.3.7.30 | 2/21 | — | — | — | — |
| 10.5.2.19, 10.5.4.21 | 2/21 | 81 | — | — | — |
| 11.1.9.1 | 2/47 | 14, 81 | — | — | — |
| 11.2.12.11 | 3/52 | 14, 81 | — | — | — |
| 12.4.1.31, 14.4.8.9, 15.0.5.21, 15.6.4.9, 16.1.7.8, 17.1.5.12, 17.4.12.14 | 3/52 | 14, 80–81 | — | — | — |

## Miniserver evidence

**17.3.12.11** resolves these fields in the 52-byte revision 3 record first seen on the server in **12.0.2.24**. `SetConfigData` starts at `0xAA0384`. The named setters run from `0xAA0420` through `0xAA0844`.

| Offset | Server field |
| --- | --- |
| 8–9, 10–11 | Presence threshold, alarm threshold |
| 12–13, 14–15 | Presence on-time, reporting cycle |
| 16–19, 20–23 | Analog and digital input-use masks respectively |
| 24 | Sensitivity |
| 26–27 | Motion on-time |
| 28–29 | Brightness reporting cycle, copied again to 36–37 |
| 31 | Used by a brightness controller, stored as 0 or 1 |
| 44–47 | On-time limit. The device converts this value to milliseconds. |

No independent name was established for the words at 32 and 40.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.3.11.11 | 21 | 2 | `0x4f2d10` |
| 11.1.9.3 | 47 | 2 | `0x565a28` |
| 12.0.2.24 | 52 | 3 | `0x590320` |

Server 17.3.12.11 · `CControlObjectTreeCombinedPresence.SetConfigData` at `0xaa0384`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**11.0.4.29** already distinguishes minimum sound level for presence from the alarm threshold (32300–32303). The interval at 14–15 reports minimum and maximum volume. Config accepts 1–3600 seconds or 0 to disable these reports. **12.0.2.24** adds the matched brightness interval and presence limit. Bytes 44–47 limit presence maintained by sound alone after the last motion. Zero disables this limit (62494–62495).

Config **11.0.4.29** is the earliest sampled executable containing `CControlObjectTreeCombinedPresence`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 11.0.4.29 | 1858 | 32300 | Presence Volume Threshold |
| 11.0.4.29 | 1859 | 32302 | Sound Level Alarm Volume Threshold |
| 11.0.4.29 | 1860 | 32306 | Overrun Time Presence |
| 11.0.4.29 | 1861 | 32304 | Volume Transmission Cycle |
| 11.0.4.29 | 1350 | 15293 | Sensitivity |
| 12.0.2.24 | 1431 | 62198 | Overrun time motion |
| 12.0.2.24 | 1075 | 15291 | Brightness transmission cycle |
| 12.0.2.24 | 1969 | 62494 | Presence duration without motion |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.3.7.30, 10.5.2.19, 10.5.4.21, 11.1.9.1, 11.2.12.11, 12.4.1.31, 14.4.8.9, 15.0.5.21, 15.6.4.9, 16.1.7.8, 17.1.5.12, 17.4.12.14

The `0xEE` comparison at `0x24D6` in **17.4.12.14** checks a buffer index, independently of the fragmented command.

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
