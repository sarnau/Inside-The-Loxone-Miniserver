# Tree configuration and device messages

[Config properties and option values across 14 builds](LoxoneLinkNATTreeConfig.md) · [Analog Relay Controller sender](LoxoneLinkNATTreeAnalogRelayController.md)

[Miniserver senders and configuration fields across 20 builds](LoxoneLinkNATTreeServer.md) · [Server evidence by version](../csv/TreeMiniserverEvidence.csv)

[Tree devices](LoxoneLinkNATTreeDevices.md) · [Protocol](LoxoneLinkNATProtocol.md) · [Transport history](LoxoneLinkNATTreeHistory.md) · [Package matches](LoxoneLinkNATTreeVersions.md)

Device pages give **firmware versions from image headers**. The installer number identifies the distribution. A version is the first observation in this archive unless a narrower comparison is stated. Gaps between builds and different hardware variants limit dating. Equal lengths do not establish equal field semantics. A record number identifies an image within Config 17.3.12.11, independent of the product ID. Hexadecimal code locations are file offsets in that device image unless indicated. Configuration offsets are decimal and include the header.

## Fixed records

After reassembly of `0x11`, a nonzero first byte gives the total size. Byte 1 is the layout revision. The [common header](LoxoneLinkNATProtocol.md#configurations-in-devices) occupies bytes 0–7. Device fields start at 8. The size includes the conventional four-byte trailer. Use both revision and length. For example, the dimmer has three revision 1 sizes.

Touch 16.3.3.2 (`0xA3D4–0xA474`) handles a revision mismatch separately. For a shorter accepted record of the same revision it initializes defaults and copies the incoming size minus five bytes starting at byte 1. This preserves defaults for the missing tail. The full-size copy uses local size minus one. This describes this receiver, not a universal compatibility guarantee.

## Tagged records

PowerUnitTree 12.4.5.27 already has a tag callback. In SilentGlissCurtainTree 17.3.11.10 the fragmented `0x11` dispatch is at `0x8F7E` and the length checks at `0x10160–0x1017C`.

| Offset | Meaning |
| --- | --- |
| 0 | Zero selects the variable-length format |
| 1 | Format 2 in the checked parser |
| 2–3 | Total byte count **big-endian**, including four header bytes. The parser accepts 5–512. Outer transport limits may be smaller. |
| 4 onward | Repeated one-byte tag, one-byte value length and that many value bytes |

The parser at `0xFFE0–0x100C2` reserves tags through `0x3F` for shared handling. Tag `0x01` feeds the blink-position getter and `0x02` the timeout getter. Shared channel tags `0x05–0x08` can reach device logic. Tags from `0x40` pass to the device callback with tag, length, value pointer and a last-field indicator in this build. Short scalars use little-endian order. A byte or halfword on a device page describes the portion consumed, not a required encoded length.

For example, the illustrative bytes `00 02 00 0A 02 04 84 03 00 00` describe a ten-byte record containing just tag 2 with the value 900. This is a decoding example, not a captured complete device configuration.

## Command numbers and data offsets

For an ordinary eight-byte NAT data block, byte 0 is the device address, byte 1 the index, bytes 2–3 the flags and 4–7 the little-endian value. In the older documentation `B0` starts after the address. Fragment offsets in the new notes start at the first byte of the reassembled body.

Newer applications receive translated **events**. The following mapping is from SilentGlissCurtainTree 17.3.11.10 at `0x10274`. Check the translator before applying it to another build. An event comparison alone does not establish a new wire command.

| Wire command | Application event |
| --- | --- |
| `0x14` | `0x32` |
| `0x80`, `0x81` | `0x80`, `0x82` |
| `0x84`, `0x85` | `0x83`, `0x88` |
| `0x88`, `0x8A`, `0x8B` | `0x8E`, `0x9B`, `0xB0` |
| `0x8C`, `0x8E` | `0x9D`, `0x81` |
| `0xA6`, `0xA7`, `0xA9` | `0x9A`, `0x9C`, `0xB1` |

## Config 17.1.7.27 to 17.3.12.11

Of 53 standalone Tree images in the later installer, **34 match byte for byte**, 14 differ under previously seen product IDs and five belong to IDs absent in 17.1.7.27. Those five are TouchFlexUS 17.1.8.20, TemperatureReader 17.3.9.9, SpotlightWW 17.3.9.29 and the two Silent Gliss products 17.3.11.10. The count excludes Tree Base and the two container modules. A byte-identical image can still receive different commands from a newer server.

Every product present in both installers retains its configuration format and, for fixed records, its size and revision. The device pages distinguish changed field handling from a different record length. In particular [Touch Flex](TreeDevices/LoxoneLinkNATTreeTouchFlex.md#payload-changes) retains six event cases, while the [Energy Meter](TreeDevices/LoxoneLinkNATTreeEnergyMeter.md) adds an eight-byte event path.

## Archive coverage

The [image catalog](../csv/TreeDeviceFirmware.csv) lists every standalone firmware hash, source, layout and device page. Offsets point to fixed registration calls or to the receive and configuration callbacks for tagged records. The translator column identifies exact code matches to the routines in SilentGlissCurtainTree 17.3.11.10 and SmokePresence record 241 firmware 16.1.8.22. A blank indicates no such match. The older translator does not include the `0xA9` conversion.

The group word has **different positions** in the two lighting implementations. The fixed RGBW dimmer 15.2.9.11 reads it at 8–11 in the reassembled body. Spotlight 17.3.9.29 and WDLight 17.3.9.29 read it at 0–3 in the application event body. Check any intervening conversion before comparing those offsets with a trace.

The device tables cover 249 distinct standalone Tree images for 48 IDs, including older loose updates and the installers below. Identical images were counted once by SHA-256. Counts exclude Tree Base and the two separately packaged modules. The comparison uses static firmware analysis. It cannot establish which optional messages the server emits in a live installation.

| Config installer | Distinct standalone Tree images |
| --- | ---: |
| 10.0.9.24C | 22 |
| 11.0.4.29 | 25 |
| 11.0.5.5 | 25 |
| 12.0.2.24 | 26 |
| 13.0.7.26 | 32 |
| 14.0.3.28 | 34 |
| 15.1.8.5 | 38 |
| 16.0.6.3 | 40 |
| 16.1.11.6 | 42 |
| 17.1.6.30 | 48 |
| 17.1.7.19 | 48 |
| 17.1.7.27 | 48 |
| 17.3.12.11 | 53 |

## Receive callback metadata

The receive callback gets a translated event and a separate local descriptor. In builds that classify reception, **byte +2 of the descriptor is 0 for addressed traffic and 1 for the broadcast path**. Neither the class nor the queue flag adds bytes to a Tree frame. In the six-byte layout, +3 must be zero to reach the normal command switch in the examined handler. These offsets are unrelated to the configuration tag callback.

### WDLight evidence

In **14.4.8.24** the dispatcher clears six bytes at `0x22B8` and calls the receiver at `0x22DC` without copying a class. In **17.3.9.29** the following sequence connects the peripheral to the application.

1. The CAN reader (`0x6046`) extracts the extended identifier by shifting right three bits (`0x6152–0x615E`). FIFO0 queues it unchanged (`0x3ED6`, `0x3F20–0x3F28`). FIFO1 sets `0x20000000` at `0x3FEA` before enqueueing. Bit 29 lies above the 29-bit identifier.
2. The dispatcher (`0x1AE4–0x1AFC`) selects the addressed handler (`0x2520`) when `(queue[3] & 0xE0) == 0x20`. The other branch reaches the broadcast handler (`0x2A90`), which handles discovery among other commands. These names describe the observed firmware routes.
3. At `0x2968–0x296A` the dispatcher zeroes six bytes starting at `sp+0x0C`. At `0x2970–0x297A` it repeats the mask test and writes 1 at `sp+0x0E` only on a mismatch. Thus FIFO1 yields 0 and FIFO0 yields 1. The event starts at `sp+0x14`.
4. Ordinary events pass through `0x2994` and call the receiver at `0x299C`. The `0xF0/0xF1` branch uses `0x28D8` and `0x28E0` after reassembly. The receiver at `0xC68` accepts both classes with +3 zero. A fallback copy uses the halfword at +0 as a length (`0x8C5C–0x8C62`). This does not establish a length for every event.

### Firmware coverage

The [63 identified callback images](../csv/TreeCallbackEvidence.csv) cover 20 device pages. Six clear five bytes and 43 clear six without assigning a class. The remaining 14 clear six and classify receipt. The earliest observed classifier is AC Control **17.2.9.2**. Smoke Presence **17.3.10.14** still clears the descriptor without assigning a class. Firmware version alone cannot select the behaviour.

Eleven of the 14 classifying images accept both values at the initial check. Temperature Reader **17.3.9.9**, Silent Gliss **17.3.11.10** and Silent Gliss Curtain **17.3.11.10** require zero at both +2 and +3. Passing this check does not imply support for every command.

### Descriptor length and the zero check

| Cleared bytes | Images | Fallback copy length | First check | Next check |
|---|---:|---|---|---|
| 5 | 6 | unsigned byte +0 | +2 equals 0 | +1 equals 0 |
| 6 | 43 | little-endian halfword +0–1 | +3 equals 0 | +2 equals 0 |
| 6 | 14 | little-endian halfword +0–1 | +3 equals 0 | +2 checked against the supported classes |

For each image the [evidence table](../csv/TreeCallbackEvidence.csv) locates both indirect calls, the two translator length reads and the first guard load. The length is used for a fallback copy. Commands with their own translation can use fixed sizes. The observed change in the length field explains the one-byte shift in the checks. In WDLight **13.3.3.1** the ordinary translator uses `LDRB` at `0x7F32`. In **14.4.8.24** it uses `LDRH` at `0x82DC`. This change predates receive classification.

Treat +3 as a **must-be-zero guard for normal Tree dispatch** only in the six-byte layout. The dispatcher clears it on both paths. The queue classifier changes +2 alone. A nonzero +3 bypasses this handler’s command switch, which need not end processing by other delegates. For example, Ceilinglight **17.3.9.29** calls `0x4508` and then `0x108BC` from `0x169C`. The [Wallbox V2 diagnostic](#fragment-crc-failure) identifies the intended error condition.

### Fragment CRC failure

[Wallbox V2 **17.3.12.3**](TreeDevices/LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata) names the nonzero +3 case `FragmentedCrcFail`. [Touch Pure Display **17.1.7.27**](TreeDevices/LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) independently logs the same name for +3. This is the earliest explicit diagnostic identified in the sampled Tree builds. The same interpretation is likely for the 57 six-byte standalone descriptors. In the six earlier five-byte images the corresponding first guard is at +2. Its name is inferred from the matching control flow and the change in length width.

All 63 standalone images, four Touch Pure Display modules and the separate Wallbox V2 module distinguish the reassembler's status from the callback flag. A mismatch returns 4. The caller bypasses the callback on any nonzero status, including incomplete reception. A successful reassembly reaches the callback with the flag clear. For example, WDLight **17.3.9.29** compares the CRC at `0x1DFA`, returns 4 at `0x1DFE` on mismatch, and branches around `0x28E0` at `0x28C8`. The [per-image evidence](../csv/TreeCallbackEvidence.csv) identifies these instructions and the first instruction reached for a nonzero guard. No alternate producer setting the flag was identified. The field is local callback metadata.
