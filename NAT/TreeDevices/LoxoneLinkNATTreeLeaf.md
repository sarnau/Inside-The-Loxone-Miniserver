# Leaf Tree (0x8014)

| Type    | Index   | Name             | Dir | Description |
| ------  | ------- | ---------------- | --- | ----------- |
| Digital | 0x00    | Flags            | S→E | Bit 0:Confirm Filter Changed, Bit 1:Alarm (Config 11.0.4.29 onward) |
| Digital | 0x00    | Error Flags      | S←E | Bit 0:Filter Warning active, Bit 1:Fan Fault, Bit 2:Aperture Fault, Bit 3:Sensor Fault |
| Analog  | 0x00    | Mode             | S→E | Operation mode (0=off, 1=Airing phase, 2=Supply fresh air, 3=Exhaust) |
| Analog  | 0x01    | Speed            | S→E | Speed of the fan in % (0-100). |


Configuration revision 1 from firmware 10.0.7.25

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|  8…11    |  2200 | Filter change interval in hours |
| 12…15    |     0 | Delay before reversing direction in alternating mode, seconds |
|   16     |     0 | Direction group index (`DirIdx`) |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**15.5.3.13 · Config 17.3.12.11 record 170** (fixed revision 1, 21 bytes, registration at `0x180a`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

All sampled records register revision 1. The initializer at 0x2600 writes 2200, 0 and 0 at offsets 8, 12 and 16. The `0x81` receiver maps mode values above 3 on index 0 to 0 and limits index 1 to 100 (0x2516–0x2544). Reports also use indices 0–3 with flags `0x15` and index 4 (0x140C–0x1478).

### Receive audit

All sampled images distinguish `0x0C` on the second address path. In **17.4.12.16** it consumes the time word, while ordinary `0x81` reads both index and value. The two configuration words occupy 8–15. The remaining byte 16 needs a verified mapping between stored numbers and groups.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.0.9.12, 10.3.11.11, 15.5.3.13, 17.4.12.16 | 1/21 | 80–81 | 0C | — | — |

## Miniserver evidence

**17.3.12.11** confirms two independent words through `SetFilterChangeInterval` (`0x9C9FB0`) and `SetTimeOffset` (`0x9CA030`) at offsets 8 and 12. Byte 16 is initialized separately. The numeric group assignment remains unverified. Revision 1 is already present on **10.0.9.24**.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 21 | 1 | `0x403210` |

Server 17.3.12.11 · `CControlObjectTreeLeaf.GetConfigData` at `0x9c9f6c`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**10.0.9.24** already includes `FilterChange` and `TimeOffset`. Properties 1359 and 1360 use resources 28892–28893 and 28898–28899. Bytes 8–11 count hours per filter interval. Bytes **12–15** delay direction changes in alternating operation by the specified number of **seconds**. In **17.3.12.11** `XmlDataSerialize` (`0x9CA4E8`) maps byte 16 to `DirIdx`. Config describes A/B groups for paired ventilation (28894–28897). The numeric A/B assignment is unverified.

**11.0.4.29** (`0x4C0090`) through **17.3.12.11** (`0x9CA86C`) use the same component labels. The digital outputs in `CreateComponents` are filter reset and alarm (28981 and 28667). The fourth digital input is sensor fault (28986). The analog inputs pair 28601 and 28602 with 28989 and 28990.

| Command | Direction | Config channel mapping |
| --- | --- | --- |
| `0x80` | Server → device | Bit 0 reset filter warning, bit 1 alarm |
| `0x80` | Device → server | Bits 0–3 filter warning, fan error, aperture error, sensor fault |
| `0x81` | Device → server | Indices 0–3 supply temperature, supply humidity, exhaust temperature, exhaust humidity |
| `0x81` | Device → server | Indices 4 and 5 are labelled Test Data 1 and 2. Only index 4 of this pair was observed in the sampled transmitter. |

These assignments use Config channel order. The physical response to the alarm bit has not been tested.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeLeaf`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1359 | 28892 | Filter Change Interval |
| 10.0.9.24 | 1360 | 28898 | Offset Duration |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

**17.4.12.16** (SHA-256 `8d11ef92…`) checks `0xEE` at `0x4724`. The check returns a Boolean. No large-update receiver was identified.

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.0.9.12, 10.3.11.11, 15.5.3.13

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
