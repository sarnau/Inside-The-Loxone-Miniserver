# AI Extension (0x16)

This page covers both `0x16` and `0x19`. Analog reports use `0x81` alongside common NAT management commands.

The analog inputs are send back whenever the values changes. Values are between 0V (0) and 10V (10000), they have a 12-bit resolution. The scaling factor is 5 (see the general NAT Protocol documentation), which means the Miniserver divides it by 1000 to generate an analog value from 0.0V to 10.00V.

They are either send back, when forced or when a value changes. The amount of changes needed is determined by the configuration: delta between the current value and the last send value has to be larger then the threshold value. If that is the case, it is throttled to send only one change per "Minimal Time Space".

Alternatively it is possible to average values over time by setting the "Mean Value Calculation Time". In this case a value is sampled at 100Hz and every n seconds it is divided by the number of samples to generate an average.

Like all NAT extensions, it does send the current state of the inputs back to the Miniserver after a NAT was received.

## AI (0x16)

**10.0.9.5, 10.5.1.15** register a 52-byte revision 1 record. See [firmware offsets](../../csv/ExtensionFirmware.csv) and [Gen1 sender evidence](../../csv/ExtensionServer.csv).

| Offset   | Zero fallback | Description |
| -------- | ----- | ----------- |
|   8…23   |     1 | 4 32-bit Threshold values in mV |
|  24…39   |     1 | 4 32-bit Minimal Time Space values in ms |
|  40…47   |     0 | 4 16-bit Mean Value Calculation Times in seconds |
| 48…51 | 0 | Common trailer |

Gen1 **17.3.12.11** substitutes 1 for a zero threshold or interval in `LoadAnalogInConfigData` at `0x4D86E4`. The averaging selector maps to 0, 1, 5, 10, 30, 60, 300, 600, 1800 or 3600 seconds.

## AI V2 (0x19)

**11.2.12.10, 12.3.12.17, 14.1.4.12, 17.1.7.24** register a 96-byte revision 1 record. See [firmware offsets](../../csv/ExtensionFirmware.csv) and [Gen1 sender evidence](../../csv/ExtensionServer.csv).

| Offset | Meaning |
| --- | --- |
| 0–7 | Common header |
| 8–39 | Eight 32-bit thresholds |
| 40–71 | Eight 32-bit minimum intervals |
| 72–87 | Eight 16-bit averaging times |
| 88–91 | 32-bit used-input mask, one bit per channel starting at bit 0 |
| 92–95 | Common trailer |

The named mask writer first appears in the sampled Gen1 builds at **12.0.2.24**. In **17.3.12.11**, `UpdateTimingsAndThresholds` at `0x4D8AA8` and `UpdateAnalogIsUsedMask` at `0x4D8C28` write relative to object +0x6F0. The latter sets bits at object +0x748. The handler accepts channel indices 0–7. Both hardware types use revision 1, so select the layout by type and size.
