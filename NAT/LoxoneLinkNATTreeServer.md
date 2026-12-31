# Tree messages from the Miniserver

[Tree large firmware updates with 0xEE](LoxoneLinkNATTreeLargeUpdate.md) · Gen1 **17.1.6.30–17.3.12.11**, Touch Pure Display Tree and Wallbox V2.

[Tree firmware updates with 0xEF and 0xF3](LoxoneLinkNATTreeFirmwareUpdate.md) · Gen1 **10.2.3.26** selects EF by hardware revision. See the request layouts, F3 replies and repair sequence.

[Config properties and option values across 14 builds](LoxoneLinkNATTreeConfig.md) · [Analog Relay Controller sender](LoxoneLinkNATTreeAnalogRelayController.md)

[Individual device pages](LoxoneLinkNATTreeDevices.md) · [Device configuration](LoxoneLinkNATTreeConfiguration.md) · [Server routine catalog](../csv/TreeMiniserverEvidence.csv)

The comparison covers 20 distinct **Gen 1 Miniserver applications** from the 13 Config installers and loose updates in the local archive. Numbers on this page refer to server builds. Device firmware and hardware revisions have separate timelines. The first occurrence is the earliest positive observation here. Code in a server build can predate a compatible device.

File offsets are hexadecimal offsets in the expanded Gen 1 application. The comparison uses the embedded C++ function names, ARM call sites, virtual dispatch tables and data stores. No server or device was run. Gen 2 and Compact application contents were protected and are outside the verified code comparison. No live capture was available to confirm runtime selection.

## Configuration delivery

All 20 versions call `CLinkHandler.SendToLinkFragmented` with command `0x11`. Through **12.0.2.24** the sampled `CControlObjectTreeDevice.SendConfigData` uses a fixed record. From **13.0.7.26** it also calls `CDeviceConfigData.GetConfigDataForSend`. In **17.3.12.11** the tagged call to the Link sender is at `0x8D6DCC` and the fixed call at `0x8D6F24`. Fixed length comes from byte 0. For the other path the sender uses the generated array’s length.

`GetNatIdxForSend` (`0x253780`, **17.3.12.11**) adds one to the device index, then sets bit 6 on the left branch. The Link extension address remains a separate argument. The same branch selection appears in both configuration paths.

The fixed Touch timeout changes from 900 seconds in **10.0.9.24** and **10.2.3.26** to 720 in **10.3.11.11**. The [server contact check and device countdown](LoxoneLinkNATProtocol.md#alive-timing) run independently. On the tagged path, `LoadCommonConfiguration` in **17.3.12.11** writes tag 1 as one blink-position byte and tag 2 as two bytes containing 720 (`D0 02`). A device can override these. Silent Gliss supplies a four-byte 86400. Fixed header byte 3 is model-specific on the Valve revision 3 path.

**17.3.12.11** reserves tag 0 with length 2, appends the entries, then patches the complete byte count at offsets 2–3, high byte first (`0xB77A44–0xB77A8C`). Thus `00 02` is the encoded header entry. Subsequent tags have one byte of length each. Do not apply the fixed record’s four-byte trailer rule to this stream.

## Channel records

In **17.3.12.11** the configuration builder visits selected child I/O objects after loading the device settings (`0xB77920`). Each I/O tag can contain several consecutive channel records. `CTLVIoEntry.GenerateByteArray` (`0xB7692C`) concatenates them. `CTLVIoValue.GetValueArray` (`0xB766E8`) serializes each one.

| Tag | Direction from device perspective | Server writer |
| --- | --- | --- |
| `0x05` | Analog output controlled by server | `CControlObjectAnalogOut` at `0x623718` |
| `0x06` | Analog input reported to server | `CControlObjectAnalogIn` at `0x5E492C` |
| `0x07` | Digital output controlled by server | `CControlObjectDigitalOut` at `0x62C554` |
| `0x08` | Digital input reported to server | `CControlObjectDigitalIn` at `0x6198B8` |

| Offset inside one channel record | Meaning |
| --- | --- |
| 0 | I/O index |
| 1 | Total record length including index, length and flags |
| 2 | Flags |
| 3 onward | If bit 6 is set, one slew-rate byte comes first. If bit 5 is set, a link-loss value follows. Bit 7 selects four bytes instead of one for that value. |

The expected record size is `3 + (bit6 ? 1 : 0) + (bit5 ? (bit7 ? 4 : 1) : 0)`. Advance by the declared size within the outer tag. A device callback can receive an expanded structure with the fallback at a fixed offset. The packed offset depends on bit 6.

The server’s `GetAnalogRxValue` (`0x8D03E4`, **17.3.12.11**) reads the little-endian word at data bytes 4–7, tests flag `0x10` for signed conversion, and uses the low nibble to select a scale. Codes 1, 2 and 3 multiply by 10³, 10⁶ and 10⁹. Codes 5, 6 and 7 divide by those factors. Code 8 divides by 10. Codes 0 and 4 leave the value unchanged.

## Lighting

Body offsets start at byte 0 of the data passed to the Link sender, including any embedded NAT byte. They differ from the legacy `B0` convention and the translated callback layout.

| Command | First server sample | Body layout verified in 17.3.12.11 |
| --- | --- | --- |
| `0x84` | 10.0.9.24 | Standard RGBW, channel bytes at 4–7 |
| `0x88` | 10.0.9.24 | Fade at 2–3, R, G, B and W at 4–7 |
| `0x8A` | 10.0.9.24 | **14 bytes**. Four levels at 2–5. Four little-endian fades at 6, 8, 10 and 12. The sender passes 14 at `0x4CD13C` and the log reads the fields at `0x4CD23C–0x4CD2A8`. |
| `0x8B` | 10.0.9.24 | Grouped RGBW, 12 bytes |
| `0xA8` | 13.0.7.26 | Tunable white. Fade at 2–3, temperature in kelvin at 4–5 and brightness at 6–7. |
| `0xA9` | 17.1.6.30 | Grouped tunable white, 12 bytes |

`CControlObjectLightgroup.SendToLink` sends `0x8B` in **10.0.9.24** (`0x38EBE8`). **17.3.12.11** (`0x90F7A8`) selects `0xA9` when bit 27 of the upper source word is set and `0x8B` otherwise. Both use extension and device addresses `0xFF`. The flag selects the command and is not part of the four-byte lighting value.

| Wire body | Normalized device event body | Field |
| --- | --- | --- |
| 0 | Removed | `0xFF` |
| 1 | 4 | No explicit write to this byte in the observed group sender. Do not assume zero. |
| 2–3 | 5–6 | Fade word |
| 4–7 | 7–10 | RGBW bytes or two little-endian words for colour temperature and brightness |
| 8–11 | 0–3 | Little-endian group ID |

The event offsets follow the comparison and output reads in WDLight and Spotlight **device firmware 17.3.9.29**. The fixed dimmer **15.2.9.11** reads the wire order directly. See [dimmer configuration](TreeDevices/LoxoneLinkNATTreeRGBW24VDimmer.md#miniserver-evidence).

## Date and time

The addressed `0xA6` sender appears by **13.0.7.26**. A separate broadcast sender appears by **17.1.6.30**. In **17.3.12.11**, `SendDateTimePacket` (`0x4CC124`) and `SendDateTimeToAllDevices` (`0x4CACBC`) use 14 bytes. In **17.3.12.11** the 900000 ms timer in `BusDeviceMainLoop` +0x798 calls the date/time broadcaster. The broadcast zero-fills the buffer and sets byte 0 to `0xFF`. Bytes 1–5 of the broadcast remain zero.

| Body offset | Encoding |
| --- | --- |
| 6–7 | Year, LE16 |
| 8 | Month |
| 9 | Day |
| 10–13 | LE32 milliseconds since midnight, computed as `1000 × (3600 × hour + 60 × minute + second) + subsecond counter` |

[Energy Meter](TreeDevices/LoxoneLinkNATTreeEnergyMeter.md#miniserver-evidence) receives the final eight bytes in the translated event. The event number `0x9A` is internal.

## Custom data

**14.0.3.28** adds the `0xD0` paths in `CBusTrinkHandler.SendData`. In **17.3.12.11** the outgoing buffer at `0x4CD428–0x4CD46C` starts with the device NAT byte, zero, payload length, then two one-byte selectors. The payload begins at offset 5. Lengths 0–2 use the standard sender. Lengths 3–148 use the fragmented sender with total length `5 + payload length` (`0x4CD77C–0x4CD800`). Larger payloads take the logging and skip path. This limit belongs to this custom sender only.

## Build evidence

The [routine catalog](../csv/TreeMiniserverEvidence.csv) records image hashes and selected function offsets. Its tag column lists direct numeric device keys in hexadecimal at recognized calls. Computed keys, child I/O writers and delegated functions require following the calls. Empty cells do not establish lack of support. The device pages list first observations of layout changes and label current field interpretations separately.

| Server | Configuration sender | Light-group sender | Configuration paths |
| --- | --- | --- | --- |
| 10.0.9.24 | `0x371b08` | `0x38ebe8` | Fixed |
| 10.2.3.26 | `0x38f16c` | `0x3ad8a4` | Fixed |
| 10.3.11.11 | `0x3e4bb4` | `0x4075d4` | Fixed |
| 10.3.11.25 | `0x3eb320` | `0x40eff8` | Fixed |
| 10.3.11.27 | `0x3e9b8c` | `0x40d7bc` | Fixed |
| 10.5.3.31 | `0x405780` | `0x42dbcc` | Fixed |
| 11.0.4.29 | `0x4116fc` | `0x43d210` | Fixed |
| 11.0.5.5 | `0x4116fc` | `0x43d210` | Fixed |
| 11.1.9.3 | `0x441ba8` | `0x46cc18` | Fixed |
| 12.0.2.24 | `0x461e3c` | `0x48bed0` | Fixed |
| 13.0.7.26 | `0x611c64` | `0x63c548` | Fixed and tagged |
| 14.0.3.28 | `0x67c180` | `0x6ab674` | Fixed and tagged |
| 14.4.9.25 | `0x6a92f8` | `0x6d9084` | Fixed and tagged |
| 15.1.8.5 | `0x6f8a58` | `0x7292b0` | Fixed and tagged |
| 16.0.6.3 | `0x736890` | `0x767ddc` | Fixed and tagged |
| 16.1.11.6 | `0x74fb40` | `0x781afc` | Fixed and tagged |
| 17.1.6.30 | `0x7ab9d8` | `0x7dfa1c` | Fixed and tagged |
| 17.1.7.19 | `0x7b0cb0` | `0x7e4cf4` | Fixed and tagged |
| 17.1.7.27 | `0x7b28f0` | `0x7e6934` | Fixed and tagged |
| 17.3.12.11 | `0x8d6d10` | `0x90f7a8` | Fixed and tagged |
