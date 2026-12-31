# Weather Station Air

[Weather Station Tree](../TreeDevices/LoxoneLinkNATTreeWeatherStation.md) · [Firmware by Config and update version](../../csv/WeatherStationFirmware.csv)

## Rain sensor heater

**Air firmware 12.3.11.26 and 12.4.3.9** use byte 8 for dry-state rain sensor heater duty and byte 9 for wet-state duty. The defaults are 20% and 80%. These are pulse-width modulation (PWM) settings. The rain input is sampled independently. [Loxone’s Weather Station Air documentation](https://www.loxone.com/enus/kb/weather-station-air/) describes the heater and explains that it is disabled on battery power.

The two fields align with **Tree bytes 12 and 13**. The first four Air versions store the same defaults but the enabled rain paths examined use a fixed nominal 50% in both states. The table gives offsets in each unpacked device image.

| Air firmware | Revision 2 size | Registration call | Heater defaults | Enabled rain output |
|---|---:|---|---|---|
| 10.0.9.3 | 15 | `0x14FFA` | `0x14996`, `0x1499C` | 50 at `0x1799E`, `0x179E8`, multiplied by 10 at `0x1794C–0x17950` |
| 10.3.11.5 | 15 | `0x131E6` | `0x12D76`, `0x12D7E` | 500 at `0x15540`, `0x15558` |
| 11.1.8.25 | 19 | `0x1224A` | `0x12102` | 500 at `0x142EC`, `0x14308` |
| 11.3.2.3 | 19 | `0x1219A` | `0x12052` | 500 at `0x1474C`, `0x14768` |
| 12.3.11.26 | 19 | `0xE58` | `0x1280` | Dry/wet selection, PWM writer `0xA8A8` |
| 12.4.3.9 | 19 | `0xE58` | `0x1280` | Dry/wet selection, PWM writer `0xA8C4` |

The 10.x initializers store single bytes. The two 11.x initializers store the word `0xFF235014` at +8, which puts `14 50 23 FF` in memory. Both 12.x initializers store `0x5014` at +8 and 35 at +10. Byte numbering starts at the device configuration record, independent of transport framing.

## Configuration alignment

| Air offset | Tree offset | Meaning |
|---|---|---|
| 4–5 | 8–9 | Reporting interval. Air multiplies by 60 for scheduling. Tree uses seconds. |
| 6–7 | 10–11 | Sunshine threshold, scaled by 1000 for the brightness comparison |
| 8 | 12 | Dry heater duty, default `0x14` (20%) |
| 9 | 13 | Wet heater duty, default `0x50` (80%) |
| 10 | 14 | Storm warning setting, default `0x23` (35) |
| 11–14 | 15–18 | Input-use mask where present |

For example, **11.1.8.25** reads the reporting interval near `0x12144`, sunshine at `0x11F66`, storm at `0x12A7E` and the mask after `0x12116`. The four-byte offset difference applies to the fields above. The devices have different headers and record sizes.

## How the two percentages are used

The following instruction offsets apply to **12.3.11.26** and **12.4.3.9** unless distinguished in the firmware table.

1. Registration at `0xE52–0xE58` uses RAM base `0x20000390`, length 19 and revision 2. At startup `0xFFE–0x101A` reads the pair as a halfword and swaps the bytes for the driver. Its own defaults at `0x21C2–0x21D0` are `0x1450`, placing 80 before 20 in driver order.
2. On configuration update, `0x14E4` reads +9 and calls `0x23AC` to store the wet setting at driver +0x2E. Then `0x14EE` reads +8 and calls `0x23BC` to store the dry setting at +0x2F. Each setter caps its unsigned byte at 100. The following code handles wind and sunshine separately.
3. The rain input read at `0x22E2` returns zero or one. A transition to zero selects +0x2F at `0x22F0`. A transition to one selects +0x2E at `0x2316`. Re-enabling the output selects the same values at `0x2370` and `0x2380`. The reported rain state supplies bit 0 at `0x1A66–0x1A84`, where the storm state adds bit 1.
4. The output routine at `0x2168` checks availability and enable state. When disabled it requests zero. For 0–99 the PWM writer computes `floor(timer_reload × duty / 100)`. For 100 it writes `timer_reload + 1`. This establishes the percentage unit and distinguishes output drive from a rain detection threshold.

## Version coverage

The first sampled Config installer with the percentage-driven Air implementation is **13.0.7.26** (firmware **12.3.11.26**). **14.0.3.28** is the first sample with **12.4.3.9**. Both installers also contain **11.3.2.3**. In Config **17.3.12.11** record 340 still carries **11.3.2.3** and record 341 carries **12.4.3.9**. Select the behaviour by device firmware. The [image inventory](../../csv/WeatherStationFirmware.csv) lists every sampled package version and image hash.
