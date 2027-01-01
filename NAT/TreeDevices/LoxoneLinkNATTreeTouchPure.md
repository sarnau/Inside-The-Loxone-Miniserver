# Touch Pure Tree (0x8005)

| Type    | Index   | Name             | Dir | Description |
| ------  | ------- | ---------------- | --- | ----------- |
| Digital | 0x00    | Touch            | S←E | Button touched, 5-bits for the 5 different touch zones (1:Top-Left, 2:Top-Right, 4:Center, 8:Bottom-Left, 16:Bottom-Right), multiple buttons are possible.  |
| Digital | 0x00    | Backlight/Buzzer | S→E | Bit 0:Backlight output on/off, Bit 1:Buzzer on/off |
| Analog  | 0x00    | Temperature      | S←E | Temperature in Celsius, sent periodically and after startup. Signed value multiplied by 1000.0 (scaling factor 5). |
| Analog  | 0x01    | Humidity         | S←E | Humidity in Percent, sent periodically and after startup. Signed value multiplied by 1000.0 (scaling factor 5). |

Configuration Version 2:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|  8…11    |     1 | Reporting interval (seconds in Config 17.1.6.30 and later) |
|   12     |   1/0 | Audible Acknowledgement on/off |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.3.3.2 · Config 17.3.12.11 record 271** (fixed revision 3, 23 bytes, registration at `0x140c`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The word at 13–16 fits from 11.1.7.6. Revision 3 first appears here in 16.1.8.28. Bytes 17–18 default to zero (0x15EE) and the mask at 13 gates reports (0x1614). `0x81` indices 0 and 1 use `0x15` (0xFFA, 0x100C). Touch-style button rotation remains unverified on this model.

### Receive audit

The sampled ordinary callback adds `0x81` in **10.2.4.25**. The second path distinguishes `0xFD` by **11.3.1.19** and also `0x17` by **15.0.4.17**. In **17.4.12.14** the two ordinary value paths read offset 8 of the internal frame. No model-specific use of configuration bytes 17–18 was established.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.30 | 2/17 | 80 | — | — | — |
| 10.2.4.25, 10.3.11.11, 10.3.12.10 | 2/17 | 80–81 | — | — | — |
| 11.1.7.6 | 2/21 | 80–81 | — | — | — |
| 11.3.1.19, 12.4.6.8 | 2/21 | 80–81 | FD | — | — |
| 15.0.4.17 | 2/21 | 17, 80–81 | 17, FD | — | — |
| 16.1.8.28, 16.3.3.2, 17.4.12.14 | 3/23 | 17, 80–81 | 17, FD | — | — |

## Miniserver evidence

**17.3.12.11** uses bytes 8–11 for the sensor reporting cycle, byte 12 for acoustic acknowledgement and 13–16 for the analog-input use mask. The 23-byte revision 3 first appears on the server in **16.1.11.6**. The server allocates 17–18 but the model-specific initializer leaves them zero. The named orientation setter belongs to Touch. Rotation on this model remains unconfirmed.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 17 | 2 | `0x37ae8c` |
| 11.1.9.3 | 21 | 2 | `0x456738` |
| 16.1.11.6 | 23 | 3 | `0x768ab4` |

Server 17.3.12.11 · `CControlObjectTreeTouchPure.SetConfigData` at `0x8f2d40`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.1.6.30** through **17.3.12.11** expose the sensor transmission cycle in seconds (3233, resources 18054–18055). Bytes 8–11 take that value directly. In **17.3.12.11**, the setter stores the word without converting it to minutes. Property 1361 controls audible acknowledgement at byte 12. No matching rotation property 3196 was found for this class. Keep bytes 17–18 reserved pending confirmation.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeTouchPure`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1361 | 15840 | Audible acknowledgement |
| 17.1.6.30 | 3233 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.2.1.30, 10.2.4.25, 10.3.11.11, 10.3.12.10, 11.1.7.6, 11.3.1.19, 12.4.6.8, 15.0.4.17, 16.1.8.28, 16.3.3.2, 17.4.12.14

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
