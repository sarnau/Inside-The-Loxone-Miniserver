# Damper Tree (0x8013)

For related position commands, see the [Valve Actuator Tree](LoxoneLinkNATTreeValveActuator.md)

| Type    | Index   | Name        | Dir | Description |
| ------  | ------- | ----------- | --- | ----------- |
| Analog  | 0x00    | Percent     | S←E | Valve position in percent (0…100%) |

Configuration revision 3 from firmware 10.0.7.25

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|     8    |   100 | Loss of connection position. The 17.3.12.11 sender uses 101 for retain or a missing output. Receiver behaviour is unverified. |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.1.9.4 · Config 17.3.12.11 record 253** (fixed revision 3, 13 bytes, registration at `0x1a4a`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

Every archived build from 10.0.7.25 registers revision 3. Byte 8 initializes to 100 (0x1210). The `0x81` receive path for index 0 limits the position to 10–95 (0x121E). This receive limit is distinct from the range of reported positions.

### Receive audit

**17.4.12.16** checks `0x81` at `0x1242`, requires index zero and compares the full value against 95 and 9 before limiting it to 10–95. Revision 3, 13 bytes leaves only byte 8 for device configuration. Do not apply the command limits to the stored default of 100.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.3.11.11, 10.5.3.10, 12.0.3.6, 16.1.9.4, 17.4.12.16 | 3/13 | 81 | — | — | — |

## Miniserver evidence

**10.0.9.24** already allocates 13 bytes at revision 3. **17.3.12.11** writes the fallback through `SetConfigData` at `0x995724` to byte 8. This record has no valve-force byte. The two 14-byte Valve layouts must be decoded separately.

**17.3.12.11** maps link-loss type 1 to 100, type 2 to 0 and type 3 to the configured low byte. The default and missing-output cases write 101.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 13 | 3 | `0x3ea938` |

Server 17.3.12.11 · `CControlObjectTreeDamper.SetConfigData` at `0x995724`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

In **17.3.12.11** the analog output options (`0x624E64`, resources 15315–15318) identify type 0 as retain last state, 1 as on, 2 as off and 3 as a specified value. The corresponding fallback byte is 101, 100, 0 or the specified value. Type 0 and a missing output both produce 101.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeDamper`.

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

**17.4.12.16** (SHA-256 `bbb4c800…`) checks `0xEE` at `0x33a4`. The check returns a Boolean. No large-update receiver was identified.

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.3.11.11, 10.5.3.10, 12.0.3.6, 16.1.9.4

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
