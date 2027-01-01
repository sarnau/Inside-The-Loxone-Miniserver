# WindowIntegralTree (0x8015)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**10.3.11.11 · Config 17.3.12.11 record 316** (fixed revision 1, 12 bytes, registration at `0x433e`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The 12-byte record contains the common header and trailer with no intervening application fields. A digital report uses `0x80` (0x43A0). Miniserver 17.3.12.11 interprets the digital value as a [state code](#miniserver-evidence) dependent on mounting orientation.

### Receive audit

Both **10.0.7.25** and **10.3.11.11** register 12 bytes. The common header and trailer exhaust the record. The callback scan found no device-specific inbound case. The installation position is a server interpretation of the outbound digital report.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.3.11.11 | 1/12 | — | — | — | — |

## Miniserver evidence

**10.0.9.24** already has `GetWindowState`. In **17.3.12.11**, `SetDigitalInValue` (`0x9B0B48`) checks index 0 and passes the little-endian value word to `GetWindowState` (`0x9B0AA0`). Mounting position 1 preserves codes 1, 2 and 3. Other mounting positions swap 1 and 2 and preserve 3. All other codes map to 0. This conversion happens in the server. It does not require an extra byte in the device record.

Server 17.3.12.11 · `CControlObjectTreeWindowIntegral.GetWindowState` at `0x9b0aa0`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**10.0.9.24** and **17.3.12.11** map installation position 1 to normal (bottom edge) and 2 to inverted (top edge), resources 28887–28890. The labels change from Standard and Rotated in **12.0.2.24** to Normal and Inverted in **13.0.7.26**. The numeric values stay the same. For digital command `0x80`, index 0, normal preserves 1/2/3 and inverted swaps 1 and 2. The setting affects server decoding. The 12-byte device record has no position field.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeWindowIntegral`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1358 | 28889 | Installation Position |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.3.11.11

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
