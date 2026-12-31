# Documentation audit through Config 17.3.12.11

[Documentation index](README.md) · [Earlier Tree comparison](NAT/LoxoneLinkNATTreeHistory.md)

The audit covered the 75 existing Markdown pages for internal links, table structure and references to firmware. The deeper comparisons below use local images, named Gen1 routines, the supplied parsers and format arithmetic. A version range refers to the sampled builds only. The first observation in this archive may postdate the actual change.

## Corrections that affect decoders

| Chapter | Finding | Evidence |
| --- | --- | --- |
| [Modbus](Legacy/LoxoneLinkLegacyExtensionModbus.md) | Gen1 10.0.9.24–17.3.12.11 writes `0xFEEDBEEF` and sends 28 + 8N bytes. Device 15.0.3.20 changes `0x61` and `0x62` and allows `0x63`. | [Sender fields](csv/ExtensionFields.csv), [receiver offsets](csv/LegacyFirmware.csv) |
| [1-Wire](Legacy/LoxoneLinkLegacyExtension1Wire.md) | Same Gen1 sample uses `0xFEEDFEED` and 14 + 10N bytes. A full record has 32 entries. | [Variable-length uploads and fragment limit](csv/LegacyServer.csv) |
| [RS232](Legacy/LoxoneLinkLegacyExtensionRS232.md) and [RS485](Legacy/LoxoneLinkLegacyExtensionRS485.md) | Both V2 receivers parse `0x7C`. Device 10.5.4.16 adds the pause at B5–B6. First observed Gen1 writer is 11.0.4.29. | [Serial writers](csv/LegacyPayloads.csv) |
| [DMX](Legacy/LoxoneLinkLegacyExtensionDMX.md) | Composite `0x13` has 10 bytes and a 12-bit time count. The 14-byte `0x1A` sender appears by Gen1 14.0.3.28. | [Payload bytes and call offsets](csv/LegacyPayloads.csv) |
| [Extension](Legacy/LoxoneLinkLegacyExtension.md) and [Relay](Legacy/LoxoneLinkLegacyExtensionRelay.md) | Corrected the fourth 10-bit field, output numbering and the distinction between 8 and 14 relays. | [Local emulator](Code/LoxoneLink.py) and [V2 translation](csv/LegacyFirmware.csv) |
| [AI](NAT/Extensions/LoxoneLinkNATExtensionAI.md), [AO](NAT/Extensions/LoxoneLinkNATExtensionAO.md), [DI](NAT/Extensions/LoxoneLinkNATExtensionDI.md) | AI and AI V2 both use revision 1 with 52 and 96 bytes respectively. AO bytes 8–11 come from the Link Lost value. DI uses 20 bits. | [Server objects](csv/ExtensionServer.csv) and [device registrations](csv/ExtensionFirmware.csv) |
| [TreeBase](NAT/Extensions/LoxoneLinkNATTreeExtension.md) | Revision 2 in 9.3.3.5 gives way to revision 3 by 10.3.10.22. Bytes 8 and 9 gate forwarding. | [Branch loads](csv/ExtensionFirmware.csv) |
| [SD format](LoxoneSDCardFormat.md) | Corrected file and volume names, sector units, inclusive record boundaries, allocation rounding and transaction offsets. The Python 3 example reproduced the 18,030,228-byte Gen1 17.3.12.11 image. | [Filesystem functions](csv/FilesystemServer.csv) and [parser](Code/parseLoxoneSD.py) |

## Gen1 weather and push follow-up

The [weather cache](LoxoneMiniserverNetworking.md#gen1-weather-cache) has four packed layouts. The first sampled changes are **11.1.9.3** (PM2.5), **15.1.8.5** (hazard warning) and **16.0.6.3** (gust). [21 firmware comparisons and emulated checks](csv/WeatherCacheGen1.csv) distinguish the initial 200-record allocation from the validator's acceptance criteria. [14 Config resource sets](csv/WeatherFieldLabels.csv) establish field names and units.

The [push comparison](csv/PushGen1.csv) dates the base URL change to **17.1.6.30** and the separate Live Activity registration code to **17.3.12.11** in this archive. [Gen2 marker counts](csv/WeatherPushGen2.csv) include **17.4.12.22** and do not establish application behavior.

## Reading the evidence

The archive search covered 13 Config ZIPs plus local update folders and the 14.4.9.25 package. The extension comparison includes 25 legacy and 21 NAT images from the documented families. Matching used the image header and size, reset address, product ID and SHA-256. That initial comparison targeted the STM32 header at byte 448. A second [older-header comparison](Legacy/LoxoneLinkLegacyProtocol.md#older-extension-images) recovered 47 images with a marker at byte 28 and 13 zero-product DALI images at byte 448. The [60-image inventory](csv/OlderExtensionFirmware.csv) includes the previously documented original Extension, Relay V1 and Dimmer V1 builds. All 25 and 21 hashes from the initial inventories were found again. The search covers recognized formats in the local archive.

The older images place the first observed [RS485 V1 additional settings](Legacy/LoxoneLinkLegacyExtensionRS485.md#older-firmware-comparison) at **10.5.4.16**, [Modbus on-demand reads](Legacy/LoxoneLinkLegacyExtensionModbus.md#older-firmware-comparison) at **12.4.6.20** in both generations and [DMX V1 extended composite reception](Legacy/LoxoneLinkLegacyExtensionDMX.md#older-firmware-comparison) at **13.1.9.21**. [DALI](Legacy/LoxoneLinkLegacyExtensionDALI.md) adds two forwarding cases in **10.5.2.27**. [Air Base](Legacy/LoxoneLinkLegacyExtensionAirBase.md) adds cases in **10.3.11.5** and **17.1.5.26**.

The four Gen1 protocol tables cover 20 builds. The [filesystem table](csv/FilesystemServer.csv) includes **10.3.11.21** and covers 21 builds. Server offsets refer to decompressed Gen1 images. Device offsets are relative to the update image. In the payload table, `10 @ 0x4458bc` means a ten-byte payload at that call instruction. A blank cell indicates no matching pattern. It cannot prove the feature was absent. Source labels beginning with `record` refer to Config 17.3.12.11. Versions in the device column come from the image header.

The [Tree inventory](csv/TreeDeviceFirmware.csv) retains 249 image records across 42 pages. The [callback evidence](csv/TreeCallbackEvidence.csv) is a subset. Page and version checks supplement the earlier analysis. They do not independently establish every sensor interpretation.

## Limits

The original board descriptions and network captures lack consistent version metadata. Their corrections concern component capacities, mismatched references, terminology and internal contradictions. No release date was assigned to those edits. The [network chapter](LoxoneMiniserverNetworking.md) records historical observations. Live services, electrical pinouts and bus timing were not tested.

## Timing and configuration follow-up

* [TreeBase revision 3](NAT/Extensions/LoxoneLinkNATTreeExtension.md#branch-termination) uses +10 and +11 for left and right termination from device **10.3.10.22** in this collection.
* [Alive timing](NAT/LoxoneLinkNATProtocol.md#alive-timing) changes between Gen1 **10.2.3.26** and **10.3.11.11**. The [20 server builds](csv/TimingServer.csv) and [270 device images](csv/AliveDeviceTiming.csv) cover different sides of the exchange.
* [DMX bit 15](Legacy/LoxoneLinkLegacyExtensionDMX.md#fade-time-basis) selects the fade time basis in all four sampled images from **10.1.12.19** through **16.3.3.17**.
* [AO Extension](NAT/Extensions/LoxoneLinkNATExtensionAO.md#link-loss-while-powered) **10.0.9.5**, **10.5.1.15**, **15.0.4.17** and [original Extension](Legacy/LoxoneLinkLegacyExtension.md#analog-output-link-loss) **9.0.8.22**, **10.3.11.7**, **14.7.2.14** retain the commanded target while the powered Link is silent. The ramp can continue. The original Extension reports the target in `0x30`. Terminal voltage remains unmeasured.

The [paired inventory](csv/AnalogOutputComparison.csv) matches 20 Gen1 builds to both device images. This follow-up adds three original Extension images with the header at byte 28 to the earlier STM32 survey. Device code offsets are relative to the image start. The first sampled bundle is a version boundary in this collection only.

## Digital output comparison

The [20 paired builds](csv/DigitalOutputComparison.csv) include three [original Extension](Legacy/LoxoneLinkLegacyExtension.md#digital-output-link-loss) images, two [Relay V1](Legacy/LoxoneLinkLegacyExtensionRelay.md#relay-v1) images and four [Relay V2](Legacy/LoxoneLinkLegacyExtensionRelay.md#relay-v2) images. The three families retain the commanded selection during powered bus silence. V2 echoes the request even when thermal shutdown inhibits the outputs. The two V1 Relay images have headers at byte 28 and distinct hashes from original Extension images bearing the same version numbers.

## Overheating protection

The [Dimmer comparison](Legacy/LoxoneLinkLegacyExtensionDimmer.md) covers six device commands, input and output reports, local settings, identification and [Link Lost](Legacy/LoxoneLinkLegacyExtensionDimmer.md#link-lost). The [20-build inventory](csv/DimmerFirmware.csv) records the first sampled wave packet sender in Gen1 **16.0.6.3**, paired with Dimmer V2 **15.2.10.3**. V1 **10.3.11.7** remains in the same bundles. Dimmer V2 **12.2.11.11** and **15.2.10.3** share the [same 101 phase-control values](csv/DimmerV2Curve.csv). Neither image applies the received range or correction selection to that table. The [V2 field analysis](Legacy/LoxoneLinkLegacyExtensionDimmer.md#v2-output-scaling) also distinguishes the initializer-only record word at `+0x28` from the mode command.

The [thermal inventory](csv/OverheatingFirmware.csv) lists 15 distinct firmware images across 20 Config versions. The [configuration comparison](Legacy/LoxoneLinkLegacyExtensionDimmer.md#history-of-offset-0x28) recovered V2 **9.2.12.14** and **11.1.6.9** from the first ten bundles using their older header format. The early four-byte slew area at `+0x28` was superseded by an initializer-only word in **12.2.11.11** and **15.2.10.3**. [Temperature reporting](Legacy/LoxoneLinkLegacyProtocol.md#overheating-protection) links to the product-specific comparisons, counters and recovery routines. The original Extension, Relay V1 and Dimmer V1 request a reset on cooling. Relay V2 restores its saved selection. [Dimmer V2](Legacy/LoxoneLinkLegacyExtensionDimmer.md#dimmer-v2) **9.2.12.14 and 11.1.6.9** use 75.0 / 65.0 °C and request a reset on recovery. **12.2.11.11 and 15.2.10.3** use 70.0 / 60.0 °C and release the inhibits without a thermal reset. All six Dimmer images retain their targets during ordinary [Link silence](Legacy/LoxoneLinkLegacyExtensionDimmer.md#link-lost). Offsets are relative to the update image. These results cover firmware logic only.

## Other limitations

The Modbus table describes firmware serialization. Captures would independently confirm the terminal output. The [Gen1 image parser](Code/parseLoxoneSD.py) reads six-word headers and applies the [metadata recovery rules](csv/LXFRFlushGen1.csv) observed in **10.0.9.24–17.3.12.11** before following links. Its [regression tests](Code/tests/test_sd_image.py) use synthetic sectors. The archived 2 GB disk independently yielded 160 reachable files, 25 directories and 2,362 allocated clusters.
