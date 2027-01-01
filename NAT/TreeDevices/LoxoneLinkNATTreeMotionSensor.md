# Motion Sensor Tree (0x8002)

It uses a Max44009 just like the Weather Station Tree to measure the brightness.

| Type    | Index   | Name        | Dir | Description |
| ------  | ------- | ----------- | --- | ----------- |
| Digital | 0       | Motion      | S←E | !=0:Motion detected |
| Analog  | 0       | Brightness  | S←E | Value in Lx |
| Analog  | 1       | LED Color   | S→E | Set the color of the LED (0:off, 1:green, 2:orange, 3:red) |

Configuration Version 2:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|   8-11   |    0  | Brightness reporting interval in seconds in Config 17.1.6.30 and later |
|    12    |    0  | Sensitivity for Motion Detection (0-3:Low,Medium,High,Maximum) |
|    13    |    0  | Unassigned |
| 14–17 | — | Motion overrun in seconds, when present |
| 18–21 | — | Analog input use mask, when present |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.2.12.18 · Config 17.3.12.11 record 351** (fixed revision 2, 26 bytes, registration at `0xfc2`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

Revision 2 grows twice. Bytes 14–17 fit in 10.5.3.25 and 18–21 in 11.1.7.6. The current initializer at 0x1074 clears the interval, bytes 12 and 13 and the word at 14. It sets the mask at 18 to `0xFFFFFFFF`. Motion uses `0x80` (0xDCC), brightness uses `0x81` index 0 with scale 5 (0x118E). The LED receive path takes the low byte of `val32` (0x102C).

### Receive audit

**10.5.3.25** is the first sampled ordinary `0x14` branch alongside `0x81`. In **17.4.12.15** both load the value word. Byte 13 in the 26-byte record has an initialization store but no direct read in the scan. Its independent purpose remains open.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.3.11.14 | 2/18 | 81 | — | — | — |
| 10.5.3.25, 10.5.4.6 | 2/22 | 14, 81 | — | — | — |
| 11.1.7.6, 15.0.5.21, 16.2.12.18, 17.4.12.15 | 2/26 | 14, 81 | — | — | — |

## Miniserver evidence

**17.3.12.11** names the word at 8 the sensor send cycle and byte 12 sensitivity. `SetConfigData` at `0x8F0BA4` copies a separate four-byte setting into 14–17 and the analog-input use mask into 18–21. The former appears in the 22-byte layout by **10.5.3.31**, the latter in the 26-byte layout by **11.1.9.3**. The first word is the motion overrun in seconds.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 18 | 2 | `0x379c38` |
| 10.5.3.31 | 22 | 2 | `0x41612c` |
| 11.1.9.3 | 26 | 2 | `0x454814` |

Server 17.3.12.11 · `CControlObjectTreePresence.SetConfigData` at `0x8f0ba4`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**11.0.4.29** is the first sampled Config with property 1431 (resource 62198) on this class. Bytes **14–17** are the motion overrun in seconds. This is how long the motion input stays high after the last movement. In **17.3.12.11**, the property and XML key `OT` refer to object offset `0x278`. The server copies both halfwords to the record. Help 40200 describes a three-second override when used by an armed alarm. This timer is independent of the brightness reporting cycle.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreePresence`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1350 | 15293 | Sensitivity |
| 11.0.4.29 | 1431 | 62198 | Overrun time motion |
| 17.1.6.30 | 1861 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.3.11.14, 10.5.3.25, 10.5.4.6, 11.1.7.6, 15.0.5.21, 16.2.12.18, 17.4.12.15

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
