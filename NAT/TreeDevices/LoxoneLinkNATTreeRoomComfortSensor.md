# Room Comfort Sensor Tree (0x8010)

The RoomsensorTree communicates with an SCD30-compatible sensor: it uses I²C address `0x61` and commands `0x0300`, `0x5403`, and `0x5306`, matching Sensirion's [SCD30 driver](https://github.com/Sensirion/embedded-scd/blob/master/scd30/scd30.c). The [SCD30](https://sensirion.com/products/catalog/SCD30) measures CO2 using infrared detection and also reports temperature and humidity.

| Type | Index | Name | Dir | Reporting |
| ---- | ----- | ---- | --- | --------- |
| Analog | `0x00` | Temperature | S←E | At the configured interval or a change of at least 0.2 °C |
| Analog | `0x01` | Humidity | S←E | At the configured interval or a change of at least 2 percentage points |
| Analog | `0x02` | CO2 | S←E | At the configured interval or a change of at least 20 ppm |

The change thresholds are relative to the last reported measurements.
The reporting path sends the enabled measured analog values together using the protocol's ÷10 scaling flag. For CO2, the flag field is `0x08`.

The image is linked at `0x08000800`. Its sensor read routine at `0x08002596` issues `0x0300` and checks the response CRCs. The routine at `0x08002148` decodes three floating-point values, and the reporting calls at `0x080023BA`, `0x080023D0`, and `0x080023E6` send analog indexes 0, 1, and 2.

Configuration version 1:

| Offset | Value | Description |
| ------ | ----- | ----------- |
| 8…11 | Nonzero | Reporting interval in seconds; for example, `15` means 15 seconds |
| 8…11 | `0` | Fallback interval of 900 seconds (15 minutes) |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.2.12.17 · Config 17.3.12.11 record 184** (fixed revision 1, 20 bytes, registration at `0x17fa`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The `0x81` flags are `0x18` for indices 0 and 1 and `0x08` for index 2. Revision 1 also contains an enable mask at 12–15. The initializer at 0x1838 sets the 32-bit interval to 15 and the mask to `0xFFFFFFFF`. The bit test at 0x185C determines which channels are reported.

### Receive audit

The 20-byte revision 1 record leaves exactly two device words, at 8 and 12. Both are read in **17.4.12.15**. The ordinary and fragmented callback entries in that build return without selecting an application command. Sensor reports are outbound.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.3.11.11, 10.5.1.15, 11.1.7.6, 12.4.4.1, 13.1.10.20, 15.0.5.21, 16.2.12.17, 17.4.12.15 | 1/20 | — | — | — | — |

## Miniserver evidence

**17.3.12.11** separates the reporting cycle at 8–11 (`SetSensorSendCycle`, `0x96BCC8`) from the analog-input use mask at 12–15 (`SetConfigData`, `0x96BD4C`). The same 20-byte revision 1 allocation is already present in **10.0.9.24**. The server decodes flags `0x18` as signed tenths and `0x08` as unsigned tenths.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 20 | 1 | `0x3c74f0` |

Server 17.3.12.11 · `CControlObjectTreeRoomsensor.SetConfigData` at `0x96bd4c`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.1.6.30** through **17.3.12.11** associate the reporting cycle with Config resources 18054–18055. The unit is seconds. The transmission cycle controls periodic reports. The separate input-use mask selects the enabled measurements.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeRoomsensor`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 17.1.6.30 | 3233 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.3.11.11, 10.5.1.15, 11.1.7.6, 12.4.4.1, 13.1.10.20, 15.0.5.21, 16.2.12.17, 17.4.12.15

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
