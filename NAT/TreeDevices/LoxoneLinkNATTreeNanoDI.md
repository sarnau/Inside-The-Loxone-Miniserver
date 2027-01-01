# Nano DI Tree (0x800b)

This device works like the [DI Extension](../Extensions/LoxoneLinkNATExtensionDI.md), but with only 6 inputs instead of 20.

| Type    | Index   | Name        | Dir | Description |
| ------  | ------- | ----------- | --- | ----------- |
| Digital | 0x00    | Inputs      | S←E | Bitmask with the 6 possible inputs  |

Configuration Version 1:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|   8…9    |     0 | Bitmask for frequency-enabled inputs |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.1.7.23 · Config 17.3.12.11 record 318** (fixed revision 2, 20 bytes, registration at `0x1448`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

15.0.3.15 still uses the 14-byte record. 17.1.4.13 already registers revision 2. In the current initializer (0x1514) bytes 8–9 hold the six frequency enables, 10–11 hold `SendC` and 12–15 hold the analog input mask. Defaults are 0, 0 and `0xFFFFFFFF`. The diagnostic at 0x1B24 names the latter fields. The mask is tested at 0x1B90.

10.3.11.14 has digital and frequency reports at 0x4AFA and 0x4D40. These remain at 0xFAC and 0x158A. `0x85` carries an index, zero flags and a 32-bit value. The current `0x81` calls at 0x1256 and 0x1268 multiply readings by 100 and use indices 0 and 1 with flags `0x15`.

### Receive audit

**17.4.12.15** still registers revision 2 at `0x1474`. The `0x85` builder stores an index, clears flags and writes a 32-bit value before the send at `0x8B5A`. The local receive callbacks do not supply a corresponding input command. The device-specific area changed from two to eight bytes with revision 2.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.3.11.14, 15.0.3.15 | 1/14 | — | — | — | — |
| 17.1.4.13, 17.1.7.23, 17.4.12.15 | 2/20 | — | — | — | — |

## Miniserver evidence

**17.1.6.30** is the first sampled server with revision 2. In **17.3.12.11** `SetSensorSendCycle` (`0x9443EC`) resolves `SendC` as a 16-bit sensor reporting cycle at 10–11. `SetConfigData` (`0x944B68`) writes the analog-input use mask at 12–15 and iterates six digital sensors to set the corresponding frequency bits at 8–9.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 14 | 1 | `0x3a9f70` |
| 17.1.6.30 | 20 | 2 | `0x81445c` |

Server 17.3.12.11 · `CControlObjectTreeDigitalInput.SetConfigData` at `0x944b68`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.1.6.30** through **17.3.12.11** associate the reporting cycle with Config resources 18054–18055. The unit is seconds. The transmission cycle controls periodic reports. The separate input-use mask selects the enabled measurements.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeDigitalInput`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 17.1.6.30 | 1096 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.3.11.14, 15.0.3.15, 17.1.4.13, 17.1.7.23, 17.4.12.15

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
