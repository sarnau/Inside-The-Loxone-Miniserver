# Room Comfort Sensor Tree (0x8010)

The RoomsensorTree communicates with an SCD30-compatible sensor: it uses I²C address `0x61` and commands `0x0300`, `0x5403`, and `0x5306`, matching Sensirion's [SCD30 driver](https://github.com/Sensirion/embedded-scd/blob/master/scd30/scd30.c). The [SCD30](https://sensirion.com/products/catalog/SCD30) measures CO2 using infrared detection and also reports temperature and humidity.

| Type | Index | Name | Dir | Reporting |
| ---- | ----- | ---- | --- | --------- |
| Analog | `0x00` | Temperature | S←E | At the configured interval or a change of at least 0.2 °C |
| Analog | `0x01` | Humidity | S←E | At the configured interval or a change of at least 2 percentage points |
| Analog | `0x02` | CO2 | S←E | At the configured interval or a change of at least 20 ppm |

The change thresholds are relative to the last reported measurements.
The reporting path sends the enabled measured analog values together using the protocol's ÷10 scaling flag. For CO2, the flag field is `0x08`.

The image is linked at `0x08000800`. Its sensor read routine at `0x08002596` issues `0x0300` and checks the response CRCs. The routine at `0x08002148` decodes three floating-point values, and the reporting calls at `0x080023BA`, `0x080023D0`, and `0x080023E6` send analog indexes 0, 1, and 2.

Configuration version 1:

| Offset | Value | Description |
| ------ | ----- | ----------- |
| 8…11 | Nonzero | Reporting interval in seconds; for example, `15` means 15 seconds |
| 8…11 | `0` | Fallback interval of 900 seconds (15 minutes) |
