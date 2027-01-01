# Touch Tree (0x8003)

See [Touch protocol changes by firmware version](../LoxoneLinkNATTreeHistory.md#earlier-changes-in-the-local-archive) for group identification in **10.2.1.30**, fragmented commands in **10.3.10.23** and **10.3.11.14**, EF and A2 in **12.4.3.10**, and the branch master check in **16.3.3.2**.

| Type    | Index   | Name        | Dir | Description |
| ------  | ------- | ----------- | --- | ----------- |
| Digital | 0x00    | Touch       | S←E | Button touched, 5-bits for the 5 different touch zones (1:Top-Left, 2:Top-Right, 4:Center, 8:Bottom-Left, 16:Bottom-Right), multiple buttons are possible.  |
| Digital | 0x00    | Buzzer      | S→E | Bit 0:Buzzer on/off |
| Analog  | 0x00    | Temperature | S←E | Temperature in Celsius, sent periodically and after startup. Signed value multiplied by 1000.0 (scaling factor 5). |
| Analog  | 0x01    | Humidity    | S←E | Humidity in Percent, sent periodically and after startup. Signed value multiplied by 1000.0 (scaling factor 5). |

Configuration Version 2:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|  8…11    |     1 | Reporting interval (seconds in Config 17.1.6.30 and later) |
|   12     |   1/0 | Audible Acknowledgement on/off |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.3.3.2 · Config 17.3.12.11 record 202** (fixed revision 3, 23 bytes, registration at `0x1c98`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

11.1.7.6 expands revision 2 with the analog enable mask at 13–16. In 15.6.6.4 revision 3 adds a little-endian rotation angle at 17–18. The 90° and 180° tests are at 0x145E and 0x14CC in that build. In the current image 90°, 180° and 270° map button bit 0 to bits 1, 4 and 3 respectively (0x1458–0x1534). Defaults are interval 0, acknowledgement 1, mask `0xFFFFFFFF` and angle 0 (0x12B0). `0x80` bit 0 controls the buzzer (0x1216). `0x81` reports indices 0 and 1 with flags `0x15` (0x184E, 0x1866).

### Receive audit

The `0x81` branch in **12.4.3.10** reaches a no-op at `0x123C`. From **15.0.4.17** the ordinary callback distinguishes `0x17`. In **17.4.12.14** that branch calls `0x19D4` without consuming the value here. `0x80` reads bit 0 of the value. The rotation field belongs to revision 3.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.30, 10.3.10.23, 10.3.11.14, 10.3.12.10 | 2/17 | 80 | — | — | — |
| 11.1.7.6, 11.3.1.19 | 2/21 | 80 | — | — | — |
| 12.4.3.10 | 2/21 | 80–81 | — | — | — |
| 15.0.4.17 | 2/21 | 17, 80 | — | — | — |
| 15.6.6.4, 16.3.3.2, 17.4.12.14 | 3/23 | 17, 80 | — | — | — |

## Miniserver evidence

**17.3.12.11** uses bytes 8–11 for the sensor reporting cycle, byte 12 for acoustic acknowledgement and 13–16 for the analog-input use mask. The 23-byte revision 3 first appears on the server in **16.1.11.6**. That build has a named `SetTouchOrientation` at `0x767950`. In **17.3.12.11** it writes degrees low byte first at 17–18 (`0x8F1CA0`). The device-side observation in 15.6.6.4 and this server build date different components.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 17 | 2 | `0x37a6a0` |
| 11.1.9.3 | 21 | 2 | `0x45597c` |
| 16.1.11.6 | 23 | 3 | `0x767b0c` |

Server 17.3.12.11 · `CControlObjectTreeTouch.SetConfigData` at `0x8f1c2c`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.1.6.30** through **17.3.12.11** expose the sensor transmission cycle in seconds (3233, resources 18054–18055). Bytes 8–11 take that value directly. In **17.3.12.11**, the setter stores the word without converting it to minutes. Property 1361 controls audible acknowledgement at byte 12. **16.1.11.6** adds property 3196. Config describes clockwise rotation in degrees. The choices 0, 90, 180 and 270 encode at 17–18 as `00 00`, `5A 00`, `B4 00` and `0E 01`.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeTouch`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1361 | 15840 | Audible acknowledgement |
| 16.1.11.6 | 3196 | 22834 | Touch Rotation |
| 17.1.6.30 | 3233 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

**17.4.12.14** (SHA-256 `0a7b5a91…`) checks `0xEE` at `0x920e`. The check returns a Boolean. No large-update receiver was identified.

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.2.1.30, 10.3.10.23, 10.3.11.14, 10.3.12.10, 11.1.7.6, 11.3.1.19, 12.4.3.10, 15.0.4.17, 15.6.6.4, 16.3.3.2

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
