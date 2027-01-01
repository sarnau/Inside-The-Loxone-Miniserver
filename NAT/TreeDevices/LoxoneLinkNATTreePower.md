# PowerTree (0x8018)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**10.3.11.25 · Config 17.3.12.11 record 337** (fixed revision 2, 20 bytes, registration at `0x51e8`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

Revision 2 accesses a word at 8, a halfword at 12 and a byte at 15. The reporting code includes `0x80` at 0x4BBA and analog `0x81` indices 1–6. The physical units of those six channels remain unresolved.

### Receive audit

The additional **10.3.11.11** image also registers 20 bytes, between **10.2.1.9** and **10.3.11.25**. All three distinguish `0x80` and `0x81`. Byte 14 has no isolated direct read in the latest sample. The server’s larger allocation cannot establish its meaning or the units of analog channels 1–6.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.2.1.9, 10.3.11.11, 10.3.11.25 | 2/20 | 80–81 | — | — | — |

## Miniserver evidence

**10.2.3.26** allocates 20 bytes. **11.1.9.3** allocates 24 at the same revision. In **17.3.12.11**, `Init` at `0xA63784` sets battery capacity at 8–11 to 18000 and maximum charge current at 12–13 to 2000. Both getters divide by 1000. Offset 15 selects power-adapter use. The added word at 16–19 is the analog-input mask (`0xA62B28`). The archived device still registers 20 bytes. Distinguish the sender’s length from the receiver’s allocation.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.2.3.26 | 20 | 2 | `0x45d12c` |
| 11.1.9.3 | 24 | 2 | `0x5371ac` |

Server 17.3.12.11 · `CControlObjectTreePower.SetConfigData` at `0xa62b28`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**11.0.4.29** already pairs 1840 and 1841 with 33551 and 33553. **17.3.12.11** describes capacity per battery in the series string and charging current in amperes. With the server’s factor of 1000, the initial values at 8–11 and 12–13 represent 18 Ah and 2 A. The analog mask length discrepancy above still applies.

Config **11.0.4.29** is the earliest sampled executable containing `CControlObjectTreePower`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 11.0.4.29 | 1844 | 33563 | Use as power supply |
| 11.0.4.29 | 1840 | 33551 | Battery Capacity |
| 11.0.4.29 | 1841 | 33553 | Maximum charging current in A |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.2.1.9, 10.3.11.11, 10.3.11.25

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
