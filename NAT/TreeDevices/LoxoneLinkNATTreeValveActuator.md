# Valve Actuator Tree (0x8001)

For related position commands, see the [Damper Tree](LoxoneLinkNATTreeDamper.md)

| Type    | Index   | Name        | Dir | Description |
| ------  | ------- | ----------- | --- | ----------- |
| Analog  | 0x00    | Percent     | S←E | Valve position in percent (0…100%) |

Configuration Version 2:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|     8    |   101 | 0…100: Loss of Connection Value, 101:Retain Last State |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.3.2.10 · Config 17.3.12.11 record 172** (fixed revision 2, 14 bytes, registration at `0x9028`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The 13-byte revision 2 layout is still present in 13.3.3.14. By 14.4.8.18 the record grows by one byte without changing revision. The device reads byte 9 at 0x9CC6. In addition to position feedback, the receive path forwards the value of `0x81` at 0x9BA0.

**17.1.6.9 · Config 17.3.12.11 record 199** (fixed revision 3, 14 bytes, registration at `0x8afc`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

This image registers revision 3 at the same length as record 172. On receipt of `0x81` it uses the low byte of `val32` and caps the requested position at 100 (0x8AFC, 0x920E). The two revisions coexist in one installer.

### Receive audit

**10.0.9.19–17.4.12.14** retain the position path `0x81`. Early selector `0x00` reaches a no-op. Both **17.4.12.14** binaries use 14 bytes, one at revision 2 and one at revision 3. A version match alone cannot select the force and start-position interpretation of byte 9.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.9.19, 10.2.2.12 | 2/13 | 00, 81 | 0C | — | — |
| 10.3.11.8, 10.3.11.18, 12.2.9.10 | 2/13 | 00, 81 | — | — | — |
| 13.3.3.14 | 2/13 | 81 | — | — | — |
| 14.4.8.18, 15.0.3.25, 15.1.7.4, 15.5.3.11, 15.5.3.12, 16.1.7.8, 16.3.2.10, 17.4.12.14 | 2/14 | 81 | — | — | — |
| 17.1.6.9, 17.4.12.14 | 3/14 | 81 | — | — | — |

## Miniserver evidence

**14.4.9.25** adds `SetValveForce` and grows the record to 14 bytes. Byte 9 is valve force. **17.1.6.30** adds `SetStartPositionDetectionEnable`. In **17.3.12.11**, `GetConfigData` at `0x8F3B44` selects revision 2 for hardware versions through 1 and revision 3 above 1. Both use byte 8 for loss-of-link position and byte 9 for force. Revision 3 also uses bit 0 of header byte 3 for start-position detection (`0x8F3C8C`). Both records initialize to position 101 and force 0. The setting is independent of the reported position.

**17.3.12.11** maps link-loss type 1 to 100, type 2 to 0 and type 3 to the configured low byte. The default and missing-output cases write 101.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 13 | 2 | `0x37b634` |
| 14.4.9.25 | 14 | 2 | `0x6c2ae8` |
| 17.1.6.30 | 14 | 2 or 3 | `0x7c6c04` |

Server 17.3.12.11 · `CControlObjectTreeValve.SetConfigData` at `0x8f47bc`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

Force is byte **9** in the 14-byte record. Property 3085 uses resource 22644. Its option values changed even though the revision 2 length stayed the same.

| Config and server builds | 0 | 1 | 2 | 4 |
| --- | --- | --- | --- | --- |
| 14.4.9.25 and 15.1.8.5 | Standard | Increased | Maximum | — |
| 16.0.6.3 through 17.3.12.11 | Gentle | Increased | Maximum | Standard |

The Standard option (22646) stores 0 in Config **14.4.9.25** near `0x43D0CD` and 4 in **16.0.6.3** near `0x44FEAA`. **17.3.12.11** still stores 4 near `0x623B0A`. Its server setter (`0x8F3D28`) accepts 3 but the option list gives 3 no label. This dates the editor change. Interpretation of an earlier device’s stored zero depends on its firmware.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeValve`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 11.0.4.29 | 1073 | 11810 | Switch off status LEDs |
| 14.4.9.25 | 3085 | 22644 | Force |
| 17.1.6.30 | 1483 | 11833 | Automatic start position detection |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

**17.4.12.14** (SHA-256 `cfdf7532…`) checks `0xEE` at `0xacd6`. The check returns a Boolean. No large-update receiver was identified.

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.9.19, 10.2.2.12, 10.3.11.8, 10.3.11.18, 12.2.9.10, 13.3.3.14, 14.4.8.18, 15.0.3.25, 15.1.7.4, 15.5.3.11, 15.5.3.12, 16.1.7.8, 16.3.2.10, 17.1.6.9, 17.4.12.14 (`372fd824…`)

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
