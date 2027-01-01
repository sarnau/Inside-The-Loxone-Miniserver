# Nano2RelayTree, Nano2RelayTree_V2 (0x8019)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.1.6.9 · Config 17.3.12.11 record 180** (fixed revision 1, 20 bytes, registration at `0x8bd4`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The timer comparison reads a 32-bit value at 8 (0x90E0). A separate mode byte at 14 is read at 0x8AD8 and 0x9026. Byte 15 is initialized at 0x91B4. The `0x80` receiver at 0x91E0 uses bits 0 and 1 of `val32` for the two outputs when configuration byte 14 bit 2 is clear. Setting bit 2 selects a combined two-bit command.

**16.1.9.30 · Config 17.3.12.11 record 286** (fixed revision 1, 20 bytes, registration at `0x522a`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

This image also registers 20 bytes, but accesses individual bytes 8–10 at 0x5712–0x571A and output settings starting at 12 (0x561C). It reads mode byte 14 at 0x565E. The two images should be distinguished when interpreting the first four application bytes. The `0x80` receiver at 0x582C uses bits 0 and 1 of `val32` for the two outputs when configuration byte 14 bit 2 is clear. Setting bit 2 selects a combined two-bit command.

### Receive audit

All 13 images, **10.2.2.26–17.4.12.15**, have a separate fragmented `0x8C` branch. It passes body byte 3 and a pointer to byte 4 to a helper. In the **17.4.12.15** image with receiver `0x986C`, the helper at `0x162C` caps positive counts at five. The meaning of the leading three bytes and the complete item encoding remain open. Both latest variants also accept ordinary `0x80`.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.2.2.26, 10.3.5.31, 10.5.2.13, 11.1.7.6, 12.1.4.1, 12.2.11.16, 13.1.7.21, 13.3.3.20, 15.5.1.16, 16.1.9.30, 17.1.6.9, 17.4.12.15 | 1/20 | 80 | — | 8C | — |

## Miniserver evidence

**10.2.3.26** already has `SetAutoLearn`. In **17.3.12.11** byte 14 bit 0 enables automatic learning and bit 1 inverts direction (`0xA6E2C8`, `0xA6E364`). When bit 2 is set, `SetConfigData` at `0xA6E804` clears the individual output settings at 12 and 13. Byte 15 receives the low byte of the analog-input mask.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.2.3.26 | 20 | 1 | `0x46181c` |

Server 17.3.12.11 · `CControlObjectTreeNano2Relay.SetConfigData` at `0xa6e804`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**11.0.4.29** already registers property 1847 with resource 18325. In **17.3.12.11** the property points to `0x250` (`0xA6ED90`), eight bytes after the record base. The word at **8–11** is the current detection threshold in mA, initially 100. Help 18326 describes the combined current of both outputs. The two receiver variants still access these bytes differently. In combined mode, `0x80` carries one two-bit command.

Config **11.0.4.29** is the earliest sampled executable containing `CControlObjectTreeNano2Relay`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 11.0.4.29 | 1876 | 62246 | Application |
| 11.0.4.29 | 1427 | 62446 | Automatically set drive times |
| 11.0.4.29 | 1428 | 33389 | Inverted Direction |
| 11.0.4.29 | 1847 | 18325 | Threshold for current detection [mA] |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.2.2.26, 10.3.5.31, 10.5.2.13, 11.1.7.6, 12.1.4.1, 12.2.11.16, 13.1.7.21, 13.3.3.20, 15.5.1.16, 16.1.9.30, 17.1.6.9, 17.4.12.15

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
