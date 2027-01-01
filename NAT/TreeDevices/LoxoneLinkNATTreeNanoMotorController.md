# NanoMotorControllerTree (0x801e)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.1.6.26 · Config 17.3.12.11 record 186** (fixed revision 1, 44 bytes, registration at `0xc9b0`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

11.1.7.29 registers 35 bytes. By 11.3.2.18 revision 1 has grown by nine bytes, extending the application area through offset 39. In 12.2.11.22 and 17.1.6.26 the analog and digital send sites are identical at 0xC7FC (`0x81`) and 0xC810 (`0x80`). No new payload follows from the firmware number change alone.

### Receive audit

**11.1.7.29** selects `0x8C` in both ordinary and reassembled callbacks. The latter reads byte 3. This case is absent in the sampled **11.3.2.18–17.4.12.15** callbacks. The `0x00` comparisons lead to no-ops. In **17.4.12.15** the ordinary `0x8A` branch reads beyond the first eight data bytes. Its complete input layout needs a caller trace. The configuration body is also passed by pointer, limiting direct offset evidence.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 11.1.7.29 | 1/35 | 80–81, 84, 88, 8A, 8C | 00 | 8C | — |
| 11.3.2.18 | 1/44 | 80–81, 84, 88, 8A | 00 | — | — |
| 12.2.11.22, 17.1.6.26, 17.4.12.15 | 1/44 | 80–81, 84, 88, 8A | — | — | — |

## Miniserver evidence

**11.1.9.3** uses a 35-byte `Hbridge` record. **12.0.2.24** introduces the 44-byte `NanoMotorController` builder. In **17.3.12.11** `SetConfigData` at `0xB182FC` calls `CNanoMotorControllerCommon.GetCommonCfgDataStruct` at `0xB1C8D8` with a destination eight bytes into the record.

| Offset | Meaning in 17.3.12.11 |
| --- | --- |
| 8, 9 | Digital link-loss states for channels 1 and 2 |
| 10, 11 | Analog link-loss states for channels 1 and 2 |
| 14–15 | PWM frequency, forced to 400 in mode 3 |
| 16–17, 18–19 | Rising and falling slew rates, one byte per channel. Dimmer mode uses a common rate. |
| 22 | Low byte of the analog-input use mask |
| 24–25, 26–27 | Current thresholds for channels 1 and 2 |
| 28–29, 30–31 | Overcurrent values for channels 1 and 2 |

The remaining motor fields are not assigned physical units here.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 12.0.2.24 | 44 | 1 | `0x5ccb48` |

Server 17.3.12.11 · `CControlObjectTreeNanoMotorController.SetConfigData` at `0xb182fc`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

In **17.3.12.11** the project serializer (`0xB1AFC0`) and common record writer (`0xB1C8D8`) identify additional fields. Bytes **12–13** are `BlTim`, the pause on direction reversal (35094–35095). Bytes 16–19 are `SLRRCH1`, `SLRRCH2`, `SLRFCH1`, `SLRFCH2` in order. Bytes 20 and 21 take the low bytes of `MCH1` and `MCH2`. Byte 23 takes the low byte of `OCTH`. Bytes 32–33 and 34–35 are initialized to 1000 each. `DSPCH1` and `DSPCH2` are separate default-speed properties. The writer does not copy them into those two constants.

Config **12.0.2.24** is the earliest sampled executable containing `CControlObjectTreeNanoMotorController`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 12.0.2.24 | 1946 | 35152 | Operating mode |
| 12.0.2.24 | 1945 | 35096 | PWM frequency |
| 12.0.2.24 | 1950 | 35108 | Current flow threshold B |
| 12.0.2.24 | 1953 | 35131 | Overcurrent threshold B |
| 12.0.2.24 | 1947 | 35155 | Speed up |
| 12.0.2.24 | 1947 | 35101 | Speed up channel A |
| 12.0.2.24 | 1948 | 35103 | Speed up channel B |
| 12.0.2.24 | 1979 | 35154 | Slow down channel B |
| 12.0.2.24 | 1977 | 35151 | Default speed B |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

**17.4.12.15** (SHA-256 `930fe4ae…`) checks `0xEE` at `0x115e6`. The check returns a Boolean. No large-update receiver was identified.

No matching `0xEE` dispatcher was found in the following firmware.

- 11.1.7.29, 11.3.2.18, 12.2.11.22, 17.1.6.26

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
