# Weather Station Tree (0x800a)

The Weather Station collects certain local weather information and forwards them to the server.

For the Brightness and Sunshine it uses a Max44009 just like the Motion Sensor Tree. Temperature is measured with a STS21. Rain via a circuit that detects moisture. Wind is done via a counter, which measures the rotation speed.

| Type    | Index   | Name        | Dir | Description |
| ------  | ------- | ----------- | --- | ----------- |
| Digital | 0       | Warnings    | S←E | Bit 0:Rain, Bit 1:Storm, Bit 2:Sunshine |
| Analog  | 0       | Brightness  | S←E | Value in Lx |
| Analog  | 1       | Windspeed   | S←E | Value in km/h |
| Analog  | 2       | Temperature | S←E | Value in C |

Configuration Version 2:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
| 8–9 | 300 | Sensor send cycle in Miniserver 17.3.12.11 |
|  10–11   |   28  | Brightness Sunshine Threshold in 1000Lx |
|    12    |   20  | Dry rain sensor heater duty, 20% (inferred from Air, fixed output on Tree) |
|    13    |   80  | Wet rain sensor heater duty, 80% (inferred from Air, fixed output on Tree) |
|    14    |   35  | Storm Warning Threshold (0…150km/h) |

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.2.12.18 · Config 17.3.12.11 record 328** (fixed revision 2, 23 bytes, registration at `0xdcc`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

11.1.7.8 adds space for a word at 15–18 while keeping revision 2. The current `0x81` reports use index 0 with scale 5, index 1 with flags `0x05` and index 2 with `0x15` (0x11FE, 0x120A, 0x121E). The digital report uses `0x80` at 0x1240.

### Receive audit

The **17.4.12.15** image retains the 23-byte revision 2 layout. The direct scan finds stores to bytes 12–13 and reads at 8, 10, 14 and 15. It adds no evidence for a historical sensor value at 12–13. The ordinary receive results say nothing about the weather reports sent in the opposite direction.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.3.11.11 | 2/19 | — | — | — | — |
| 11.1.7.8, 11.2.12.2, 16.2.12.18, 17.4.12.15 | 2/23 | — | — | — | — |

## Miniserver evidence

**17.3.12.11** identifies 8–9 as the sensor send cycle (`0x9318D8`). The initializer stores 300 there, 28 as a halfword at 10–11, 20 and 80 at 12 and 13, and 35 at 14. `SetWindWarnSpeedInDocUnit` updates byte 14. The word at 15–18 added by **11.1.9.3** is the analog-input use mask. In **17.3.12.11**, `GetAnalogInUsedMask` (`0x9328E8`) starts with the base input mask and also sets bit 0 for sunshine, bit 1 for the wind speed system variable and bit 2 for the outside temperature system variable when each is in use.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 19 | 2 | `0x39bda0` |
| 11.1.9.3 | 23 | 2 | `0x47d728` |

Server 17.3.12.11 · `CControlObjectTreeWeatherStation.SetConfigData` at `0x93196c`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**10.0.9.24** already registers the sunshine and storm warning settings. In **17.3.12.11** the sunshine correction runs from −30% to +30% in 5-point steps (19383–19395, `0x933090`). The setter writes object offset `0x25C` outside the fixed record (`0x244–0x25A`). The correction adjusts the sun-angle threshold on the server. It cannot be used to name bytes 12 and 13 or replace the fixed value at 10–11.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeWeatherStation`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1252 | 19372 | Sunshine Threshold |
| 10.0.9.24 | 1355 | 19195 | Storm Warning Threshold |
| 17.1.6.30 | 3233 | 18054 | Transmission cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Fixed defaults at bytes 12 and 13

Preserve `14 50` (hex) at offsets 12–13 when building a default record. Both endpoints initialize these bytes independently. The [20 Miniserver builds](../../csv/TreeKeypadWeatherEvidence.csv) from **10.0.9.24** to **17.3.12.11** write decimal 20 and 80 in `Init`. The last build uses `0x931BA4` and `0x931BAC`. The device stores below persist across the change in record length.

| Device firmware | Record bytes | Store 20 at +12 | Store 80 at +13 |
|---|---:|---|---|
| 10.0.7.25 | 19 | `0x47C0` | `0x47C4` |
| 10.3.11.11 | 19 | `0x5500` | `0x5504` |
| 11.1.7.8 | 23 | `0x5544` | `0x5548` |
| 11.2.12.2 | 23 | `0x55B4` | `0x55B8` |
| 16.2.12.18 | 23 | `0x152A` | `0x152E` |

No individual Tree setter, serialized project property or direct runtime read was found for either byte. In **16.2.12.18** the sunshine calculation loads the halfword at 10 (`0xFC6`) and the storm calculation reads byte 14 (`0x13EC`). Neither operation consumes 12–13. See [Rain sensor heater duty](#rain-sensor-heater-duty) for the corresponding Air fields. Preserve observed values on round trips.


### Checks for overlapping reads

In all 20 sampled Gen1 builds from **10.0.9.24** to **17.3.12.11**, the only direct register-relative accesses found in `TreeWeatherStation` methods overlapping 12–13 were two single-byte stores in `Init`. The search included wider loads starting before offset 12. From **11.1.9.3** the sampled `SetConfigData` implementations update 15–18. In **17.3.12.11** these stores are at `0x931988–0x9319A0`. They leave the pair unchanged.

The table lists the device loads bracketing the pair and the number of literal pointers to the record base in each image. No literal points directly to byte 12 or 13. The halfword read ends at 11 and the next byte read starts at 14.

| Firmware | Record base | Base literals | Load +10–11 | Load +14 |
|---|---|---:|---|---|
| 10.0.7.25 | `0x20001F88` | 4 | `0x4256` | `0x466A` |
| 10.3.11.11 | `0x20002138` | 4 | `0x4F96` | `0x53AA` |
| 11.1.7.8 | `0x20002188` | 5 | `0x4FB6` | `0x5408` |
| 11.2.12.2 | `0x20002180` | 5 | `0x5052` | `0x5478` |
| 16.2.12.18 | `0x200001AC` | 6 | `0xFC6` | `0x13EC` |

This bounds the direct accesses visible in the sampled code. Bulk record copies and computed pointers may still carry both bytes. The percentage unit is established by the Air driver.

### Record copying and checksum coverage

Bytes 12 and 13 are **two separately initialized bytes carried in the revision 2 configuration**. Their verified role is in the stored record and its checksum. The matching Air fields identify the likely design purpose. Preserve both on a round trip, including when a value differs from the defaults.

| Device firmware | Record copy call | Checksum word count | Word reader | Brightness bounds | Rain input |
|---|---|---|---|---|---|
| 10.0.7.25 | `0xB4A` | `0xB80` | `0x23FC` | `0x41A6` | `0x4B8E` |
| 10.3.11.11 | `0xB22` | `0xBE8` | `0x30A8` | `0x4EE6` | `0x58D2` |
| 11.1.7.8 | `0xB70` | `0xC40` | `0x3168` | `0x4EF6` | `0x58FA` |
| 11.2.12.2 | `0xB38` | `0xC08` | `0x3150` | `0x4F92` | `0x58DA` |
| 16.2.12.18 | `0x698E` | `0x7070` | `0xBCE8` | `0xF06` | `0x1852` |

**10.0.7.25** copies an equal-size, matching-revision record. **10.3.11.11** accepts a matching revision at least as large as the local record and copies from offset 1. **11.1.7.8**, **11.2.12.2** and **16.2.12.18** initialize defaults before copying a shorter matching revision. For a 19-byte record received by a 23-byte implementation, the copy covers offsets 1–14. Both bytes therefore survive the size transition.

The local checksum calculation clears the trailing four bytes and processes `floor((size − 1) / 4)` words from offset zero. Both record sizes include the fourth word at offsets 12–15. Its first two bytes are the pair under investigation. This establishes that changing them can change the checksum even without a separate sensor read.

### Sensor checks and historical evidence

All five images compute the light sensor's lower and upper bounds from the current reading minus and plus 1000, with boundary handling. The rain routine samples a digital input with mask `0x20` and tracks its state. In **10.0.7.25** the sunshine comparison at `0x42AE–0x42BA` uses the halfword at 10 and the light sensor bounds are updated separately at `0x42BE`. Rain is sampled at `0x4532`. The same paths appear in **16.2.12.18** at `0x101E`, `0x102E` and `0x12A2` respectively. These paths provide no support for labelling 12–13 as light or rain thresholds.

The archived Config **10.0.9.24** Weather Station IDA database labels the pair `field_C_20` and `field_D_80`. The local `LoxBusTreeWeatherStation` emulator for **10.3.11.11** likewise uses `field_c` and `field_d`. These are historical analysis labels. They give no units or original manufacturer names. No revision 1 Weather Station Tree image was identified in the collection.

### Weather Station image coverage

The installer sweep and loose update folders yield five distinct [Tree firmware images](../../csv/TreeDeviceFirmware.csv). All use revision 2 and initialize the pair to decimal 20 and 80. The earliest image already has both values.

| Firmware | Config or update versions carrying the image |
|---|---|
| 10.0.7.25 | 10.0.9.24, 10.2.3.26, 10.3.11.11 |
| 10.3.11.11 | 10.3.11.27, 10.5.3.31, 11.0.4.29, 11.0.5.5 |
| 11.1.7.8 | 11.1.9.3 |
| 11.2.12.2 | 12.0.2.24, 13.0.7.26, 14.0.3.28, 14.4.9.25, 15.1.8.5, 16.0.6.3, 16.1.11.6 |
| 16.2.12.18 | 17.1.6.30, 17.1.7.19, 17.1.7.27, 17.3.12.11 |

## Rain sensor heater duty

**Bytes 12 and 13 most likely reserve the dry and wet rain sensor heater duty settings, respectively.** The corresponding [Weather Station Air fields](../AirDevices/LoxoneLinkNATAirWeatherStation.md#how-the-two-percentages-are-used) are active in **12.3.11.26** and **12.4.3.9**. Air byte 8 supplies 20% when dry and byte 9 supplies 80% when wet. The settings control heater output. Rain detection uses a separate digital input.

The field order is consistent across the families. Early revision 2 defaults at Air +4 and Tree +8 are `05 00 1C 00 14 50 23`. The two percentages fall between the sunshine halfword and the storm byte. Later versions of both records add a four-byte mask immediately after the storm byte. This alignment and the Air driver's explicit use of the values support the Tree interpretation. [Loxone’s Tree documentation](https://www.loxone.com/enus/kb/weather-station-tree/) confirms the heater’s role in preventing condensation and drying the sensor.

### Actual Tree behaviour

All five sampled Tree builds configure a timer reload of 1000 and load 500 for the compare register at initialization and on either rain transition. This gives a nominal **50% duty in both states**. No sampled Tree build uses the 20% and 80% bytes to select the output. Preserve the stored defaults when constructing the record. Changing them has no demonstrated effect on the Tree heater.

| Tree firmware | Reload 1000 | Initial 500 | Wet 500 | Dry 500 |
|---|---|---|---|---|
| 10.0.7.25 | `0x4B22` | `0x4B78` | `0x4BAE` | `0x4BC8` |
| 10.3.11.11 | `0x5866` | `0x58BC` | `0x58F2` | `0x590C` |
| 11.1.7.8 | `0x588E` | `0x58E4` | `0x591A` | `0x5934` |
| 11.2.12.2 | `0x586E` | `0x58C4` | `0x58FA` | `0x5914` |
| 16.2.12.18 | `0x17E6` | `0x183C` | `0x1872` | `0x188C` |

Offsets locate the immediate loads in each device image. Each 500 is written to `0x4000003C`. The nominal duty is inferred from firmware, without an electrical measurement. See the [paired Air and Tree inventory](../../csv/WeatherStationFirmware.csv) for the image hashes and package versions.

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.3.11.11, 11.1.7.8, 11.2.12.2, 16.2.12.18, 17.4.12.15

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
