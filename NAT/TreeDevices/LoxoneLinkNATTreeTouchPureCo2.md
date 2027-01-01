# TouchPureCo2Tree (0x8022)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.3.3.2 · Config 17.3.12.11 record 211** (fixed revision 3, 23 bytes, registration at `0x16dc`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

12.4.4.19 through 15.0.4.17 use 21 bytes. Revision 3 makes room for two further bytes at 17–18 in 16.1.8.28. Their meaning is unresolved. The `0x81` send paths include indices 0 and 1 with flags `0x15` (0x10B2, 0x10C4) and index 3 (0x1010). Do not apply the Room Comfort Sensor channel numbering here.

### Receive audit

**13.1.10.27** adds the observed ordinary `0x81` and second-path `0xFD` cases. **15.0.4.17** adds `0x17` on both paths. **17.4.12.14** still has no direct read of revision 3 bytes 17–18 in this scan. Rotation remains unverified on this variant.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 12.4.4.19 | 2/21 | 80 | — | — | — |
| 13.1.10.27 | 2/21 | 80–81 | FD | — | — |
| 15.0.4.17 | 2/21 | 17, 80–81 | 17, FD | — | — |
| 16.1.8.28, 16.3.3.2, 17.4.12.14 | 3/23 | 17, 80–81 | 17, FD | — | — |

## Miniserver evidence

**17.3.12.11** uses bytes 8–11 for the sensor reporting cycle, byte 12 for acoustic acknowledgement and 13–16 for the analog-input use mask. The 23-byte revision 3 first appears on the server in **16.1.11.6**. The server allocates 17–18 but the model-specific initializer leaves them zero. The named orientation setter belongs to Touch. Rotation on this model remains unconfirmed.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 13.0.7.26 | 21 | 2 | `0x82cecc` |
| 16.1.11.6 | 23 | 3 | `0x9effd8` |

Server 17.3.12.11 · `CControlObjectTreeTouchPureCo2.SetConfigData` at `0xbf6f80`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.1.6.30** through **17.3.12.11** expose the sensor transmission cycle in seconds (3233, resources 18054–18055). Bytes 8–11 take that value directly. In **17.3.12.11**, the setter stores the word without converting it to minutes. Property 1361 controls audible acknowledgement at byte 12. No matching rotation property 3196 was found for this class. Keep bytes 17–18 reserved pending confirmation.

Config **13.0.7.26** is the earliest sampled executable containing `CControlObjectTreeTouchPureCo2`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 13.0.7.26 | 1361 | 15840 | Audible acknowledgement |
| 17.1.6.30 | 3233 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 12.4.4.19, 13.1.10.27, 15.0.4.17, 16.1.8.28, 16.3.3.2, 17.4.12.14

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
