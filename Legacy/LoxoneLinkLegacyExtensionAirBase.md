

<!-- extension-header-audit -->
# Air Base Extension (`0x0C`)

The older Air Base images use reset vector `0x080011E5`. Several Air peripherals share it. The matches below also contain `AirMac`, `TimeoutPerHop` and `TxBufOldPacketsDropped`, with a consistent Link receive table. The comparison excludes `TreeToAir` and `AirBase_V2`.

The **10.0.9.19** table dispatches `0x00`, `0x08`, `0x0E`, `0x0F`, `0x1A`, `0x1B`, `0x1F`, `0x21`, `0x34`, `0x35`, `0x37`, `0x3A`, `0x44`, `0x54`, `0x57` and `0x67`. Two additions persist through the last build.

* **10.3.11.5** adds `0x4A`. In **17.3.9.11** the handler at `0x10124` converts B0 to a Boolean. The Gen1 sender identifies this as monitor control.
* **17.1.5.26** adds `0x3F`. Both **17.1.5.26** (`0x11908`) and **17.3.9.11** (`0x11D2C`) reassemble a message using the layout below.

| B0 | B1 | B2–B6 |
| --- | --- | --- |
| Zero | Saved separately as a handler argument | First five message bytes. B3 is the declared message length. |
| Nonzero | First continuation byte | Remaining five continuation bytes |

The start frame resets the accumulated count to five. Each continuation appends six bytes when the previous count is at most 79. The receiver tests for completion after appending, when the count reaches or exceeds message byte 1. It passes the buffer, declared length and saved B1 to the next routine. This stage only tests B0 for zero. The Gen1 update sender identifies the saved B1 as the target selector.

Diagnostic strings first appear in **12.1.4.28** (`RadioChannel`), **13.1.9.5** (`GetLinkQuality`, `SetTxPower`), **15.5.3.11** (`Reconnects`), **17.1.5.26** (`RadioWakeUpChannel`, `TechReport`) and **17.3.9.11** (`DumpAirMasterNat`). These strings alone do not establish new wire commands.

| AirBase firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 10.0.9.19 | 10.0.9.24 | 0x10BDA | Initial set above |
| 10.2.2.17 | 10.2.3.26 | 0x10D06 | No change |
| 10.3.11.5 | 10.3.11.11 | 0x11472 | Adds 0x4A |
| 10.3.11.11 | 10.3.11.25 | 0x11656 | No change |
| 10.5.4.23 | 11.0.4.29 | 0xF8A6 | No change |
| 11.1.8.25 | 11.1.9.3 | 0xFA06 | No change |
| 12.1.4.28 | 13.0.7.26 | 0xFA1E | No change |
| 13.1.9.5 | 14.0.3.28 | 0xFB8A | No change |
| 15.5.3.11 | 16.0.6.3 | 0xFBEA | No change |
| 17.1.5.26 | 17.1.6.30 | 0xFD26 | Adds 0x3F |
| 17.3.9.11 | 17.3.12.11 | 0xFFDE | No change |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)

## Miniserver command and payload history

The [Gen1 handler inventory](../csv/ExtensionServerHandlers.csv) covers the original 20 Gen1 images from **10.0.9.24 through 17.3.12.11**. Filter by `AirBase` for the paired device firmware, function offsets and selected instructions. Introduction versions refer to the first observed builds in this sample. B0 follows the Link command. Multibyte Link fields are little-endian. Incoming commands are shown with the direction bit cleared.

### Link control messages

| First Gen1 sample | Command | Meaning and payload |
| --- | --- | --- |
| 10.0.9.24 | `0x1A` | Frequency-change search. The server writes the channel being examined in B0 and 1 in B1. |
| 10.0.9.24 | `0x1B` | `AirSendParam` writes command in B0, device NAT index in B1, selector in B2 and the 32-bit data word in B3–B6. The log prints NAT before command. |
| 10.0.9.24 | `0x1F` | Original over-the-air update packet transport. See below. |
| 10.0.9.24 | `0x21` | Learning beacon burst. B0 request ID, B1 stop flag, B2 zero, B3–B4 beacon count, B5–B6 interval in milliseconds. |
| 10.0.9.24 | `0x35` | `SendLogLevel` clears B0–B2 and writes the low eight bits of the requested log level as a word at B3–B6. |
| 10.0.9.24 | `0x67` | Scheduled radio channel change. B0 new channel, B3–B6 countdown in seconds. B1 gains the RDC channel in **17.1.6.30**. |
| 10.3.11.11 | `0x4A` | `SendMonitorInfo` writes Boolean B0 and zeroes B1–B6. Paired Air Base **10.3.11.5** adds the receive case. |
| 17.1.6.30 | `0x3F` | Large over-the-air update packets, first paired with Air Base **17.1.5.26**. |

For `0x21`, `HandleAirLearn` prepares 31 beacons at 250 ms. **14.0.3.28** adds a second 19-beacon path at the same interval. Both remain in **17.3.12.11**. `StopCurrentLearnBeaconBurst` sends `00 01 00 00 00 FA 00`. Air Base **17.3.9.11** branches on B1 at `0x10192` and otherwise reads the two halfwords and B0.

For `0x67`, the older **10.0.9.24–16.1.11.6** sender assigns only the primary channel and countdown. **17.1.6.30, 17.1.7.19, 17.1.7.27 and 17.3.12.11** also write B1. Do not infer a defined B2 from stack contents. The same four builds have the large-update sender.

### Two distinct over-the-air update formats

`CBusHandler.SendOtauPacket` numbers frames in B0 starting at zero. It sends six stream bytes in B1–B6 per frame. The first stream byte is a target device index, so the first frame contains that index followed by five packet bytes. Subsequent frames carry six packet bytes. Use the packet length to discard unused final bytes. The target is separate from the packet length.

In **17.3.12.11**, `COtauServer.Start` +0x1D8–0x224 selects the Air device index or the group value `0xFF`. The large-update state machine can iterate individual targets even for a group. Air Base **17.3.9.11** accepts an indexed target or the special `0xFF` path at `0x11B4E–0x11B76`.

| Link transport | Gen1 builder | Length within the reassembled packet | Gen1 limit excluding target |
| --- | --- | --- | --- |
| `0x1F` | `COtauServer.SendToLinkLegacy`, **10.0.9.24–17.3.12.11** | 16-bit at +2, first frame B4–B5 | 84 bytes in **17.3.12.11** |
| `0x3F` | `COtauServer.SendLargeUpdatePacket`, **17.1.6.30–17.3.12.11** | Byte at +1, first frame B3 | 80 bytes |

On Air Base **17.3.9.11**, compare receive routines `0x11CAC` and `0x11D2C`. They use independent buffers and the same final forwarding routine at `0x11B04`. In Gen1 **17.3.12.11** the two calls to `SendOtauPacket` occur at +0x64 and +0x6C of the respective builders.

### Large-update packet types

All four sampled **17.x** servers use a 12-byte common header. `InitLargeUpdatePacketHeader` writes type at +0, total bytes at +1, a zero-extended byte as a halfword at +2, a word at +4 and three single-byte fields at +8 through +10. Byte +11 starts at zero. The data portion starts at +12. The internal names of the fields at +2 through +10 have not all been established.

| Type | Packet purpose from the Gen1 builder | Total bytes |
| --- | --- | ---: |
| `0x01` | Update information | 20 |
| `0x03` | Image information | 76 |
| `0x05` | Chunk information | 16 |
| `0x07` | Page fragment, byte count at +14 and data at +16 | 16 + count |
| `0x08` | Page CRC | 20 |
| `0x09` | Chunk CRC | 16 |
| `0x0B` | Image CRC | 16 |
| `0x0D` | Stage image | 12 |
| `0x0F` | Execute update | 12 |

## Air Learn and channel diagnosis

All 11 Air Base images from **10.0.9.19** through **17.3.9.11** handle both commands. The first five Config executables (**10.0.9.24–13.0.7.26**) lack the matching monitor labels. All nine from **14.0.3.28** through **17.3.12.11** map `0x57` to `Air Learn`, `0x3A` to `Air Channel diagnosis` and `0x2F` separately to `Air channel utilization`. The monitor supplies the names. The payloads below come from the extension. The Gen1 sender audit below separates direct calls from packet forwarding. The forced-route message inside an Air container has a separate command space.

| Config | Monitor table | `0x57` branch | `0x3A` branch |
| --- | --- | --- | --- |
| 14.0.3.28 | `0x8B2D94` | `0x8B2803` | `0x8B2243` |
| 17.3.12.11 | `0x10959C0` | `0x10953E2` | `0x1094C7D` |

### `0x57` Air Learn

| B0 | B1 | B2 | B3–B6 | Action |
| --- | --- | --- | --- | --- |
| 0 | Ignored | Ignored | Destination bytes 0–3 | Save first half and return |
| Nonzero | 1 | Ignored | Destination bytes 4–7 | Complete the destination and request directed learning |
| Nonzero | Other | Ignored | Destination bytes 4–7 | Store second half and take the beacon-stop path |

Byte numbers refer to assembly order in memory. The receiver tests B0 only for zero. See **10.0.9.19** at `0x10D84` and **17.3.9.11** at `0x10158`. In the latter, the two writes target `0x200039F8` and `0x200039FC`. The learn path uses the same address conversion as indexed updates before building a type 5 radio record at `0xE66C`. The other path at `0xE598` clears the counter also used by `0x21` beacon control.

### `0x3A` Air Channel diagnosis

| Direction | B0 | B1 | B2 | B3–B6, little-endian |
| --- | --- | --- | --- | --- |
| Request | Unused by measurement routine | Channel | Unused by measurement routine | Requested duration in ms |
| Reply | Occupancy, integer percent | Measured channel | 0 | Measured duration in ms |

The request routines in **10.0.9.19** (`0x14894`) and **17.3.9.11** (`0x12FF0`) convert milliseconds to sample counts. Channels 0 and 100–102 use 320 µs per sample. All others use 128 µs. The count is `min(65535, floor(ms × 1000 / sample_us))` for durations whose product fits the 32-bit multiply.

In **17.3.9.11**, the callback at `0x12EFC` sums six unsigned 16-bit bins. For a nonempty measurement B0 is `floor(100 × (bin[3] + bin[4] + bin[5]) / total)`. The reply builder at `0xF2BC` receives `floor(total × sample_us / 1000)`. For example, 1000 ms at 128 µs requests 7812 samples. If all are counted, the reply reports 999 ms.

[Config versions, executable hashes and file offsets](../csv/ConfigTimingEvidence.csv) · The 14 samples comprise 13 installers and the separate **14.4.9.25** executable. Blank cells indicate no matching reference. String references point to the address operand on x86 and the address-loading instruction on x64.

## Gen1 sender audit for 0x57 and 0x3A

**No dedicated Gen1 builder was found for either command.** The Config monitor table identifies received frame types. Its labels alone cannot identify the originating program. The [per-version call sites](../csv/Gen1AirIRPaths.csv) cover the 20 Gen1 binaries in [the handler inventory](../csv/ExtensionServerHandlers.csv). Offsets are absolute file offsets of ARM instructions.

In **17.3.12.11**, `CBusHandler.SendDataPacket` at `0x41B6D8` writes the command from R2 at +0x1C and copies seven payload bytes from R3. `SendNoDataPacket` at `0x41B750` uses the same command register and clears the payload. Following direct ARM branches to these two methods gives the following counts per image.

| Gen1 samples | `0x1A` | `0x21` | `0x67` | Total calls with data |
| --- | --- | --- | --- | --- |
| 10.0.9.24–13.0.7.26 (11) | 5 | 2 | 1 | 8 |
| 14.0.3.28–17.3.12.11 (9) | 5 | 3 | 1 | 9 |

* The five `0x1A` sites are `HandleFrequencyChangeSearch`, `SendRollingCounter`, `SetAliveRequestFlag`, `StartNextDevice` and `WakeUpDevice`. `HandleAirFrequencyChange` sends `0x67`.
* `HandleAirLearn` and `StopCurrentLearnBeaconBurst` use `0x21`. In **17.3.12.11** the two start calls are at `0x425180` and `0x425254` and the stop call at `0x4249DC`. None sends the two halves required by `0x57`.
* All 66 direct calls to the no-data method use `0x39`, including `HandleLinkDiagnosis` in every image. In **14.4.9.25** the `0x3A` immediate at `0x2D4814` after `HandleAirLearn` is an argument to `CSystem.Sleep` at `0x2D481C`. In **17.3.12.11** `0x462D84` belongs to `AppendForcedRoutePacket` inside an Air container.

The lower-level `SendToLinkLegacy` takes an assembled frame. In **17.3.12.11** it copies 12 bytes and can forward them to the CAN controller or a Link tunnel. The direct-call counts do not cover every possible runtime frame through these paths. The actual origin of `0x57` and `0x3A` remains open.

## Config requests and Air Base command origins

**The traced Config controls do not generate legacy Air Learn (`0x57`) or Air Channel diagnosis (`0x3A`).** The Gen1 tunnel can transmit either value if a caller has already supplied it. The 14 Config executables and 20 Gen1 images establish the following distinction.

| Config request | Gen1 samples | Destination and result |
| --- | --- | --- |
| `0x57` | 10.0.9.24–17.3.12.11 | `CDeviceDiscovery.StartSearch` and a Config reply tagged `0x1057`. No two-part Air destination is assembled here. |
| `0x3A` | 10.0.9.24–15.1.8.5 | Builds a gateway information array inline and replies with `0x103A`. |
| `0x3A` | 16.0.6.3–17.3.12.11 | Calls `CLoxoneConfigServer.SendGatewayInfo` for the same reply. |
| `0x35 / 0x36` | 10.3.11.11–17.3.12.11 | `SendMonitorInfo` for Air Base, Link `0x4A` with B0 = 1 or 0. |
| `0x69` | 10.0.9.24–17.3.12.11 | `HandleCanDiagnosis` uses serial zero for Link diagnosis and family `0x13` for Tree diagnosis. Air Base family `0x0C` takes neither path. |
| `0x9A / 0x9B` | 14.0.3.28–17.3.12.11 | Enable or disable the Link monitor feed. No Link frame is supplied with the toggle. |

The first column is the low 12 bits of the Config request header. A legacy Link command occupies byte +4 of a separate 12-byte frame. In **17.3.12.11** the `ProcessRequest` table at `0x27AD80` starts with request 2. Request `0x57` enters at `0x27B628` and `0x3A` at `0x27BD6C`. The earlier **10.0.9.24** entries are `0x4FA24C` and `0x4FA954`. These numeric matches do not establish a Link sender.

### Learning, monitoring and diagnosis

In all 20 Gen1 images `CBusHandler.SetMonitor` calls `StartAirLearn` for the Air Base start path. In **17.3.12.11** Config request `0x43` passes the selected serial and an enable value to `SetMonitor` at `ProcessRequest +0x1740`. The family check at `0x419ECC` selects the Air branch. The call at `0x419F70` starts the learning state machine whose beacon sender uses `0x21`. Request `0x44` takes the disable path. This is separate from the Air monitor toggle above.

For diagnosis, **17.3.12.11** calls `HandleCanDiagnosis` at `0x27D27C`. The family comparison at `0x41B814` returns success for a nonzero Air Base serial without scheduling a measurement. A successful request alone therefore does not imply a `0x3A` transmission.

See [legacy forwarding, tunnel direction and Config monitor dispatch](LoxoneLinkLegacyProtocol.md#config-monitoring-and-legacy-link-forwarding), [Config executable offsets](../csv/ConfigLinkForwarding.csv) and [Gen1 request and routing offsets](../csv/Gen1LinkForwarding.csv). Attribution would require an upstream builder or a trace showing the frame before forwarding. A monitor label or a tunnel copy cannot identify that origin.

## Gen2 evidence for 0x57 and 0x3A

**Sender unresolved for both commands.** All 18 Miniserver 2 releases examined from **10.3.11.21** through **17.3.12.11** bundle a legacy Air Base image with both receive cases. A bundled receiver establishes support for the command. It cannot establish that the Gen2 application issues it.

| Miniserver 2 firmware | Bundled Air Base firmware | `0x57` receiver | `0x3A` receiver |
| --- | --- | --- | --- |
| 10.3.11.21, 10.3.11.25, 10.3.11.27, 10.5.3.31 | 10.3.11.11 | `0x11814` | `0x119E0` |
| 11.0.4.29, 11.0.5.5 | 10.5.4.23 | `0xFA16` | `0xFB44` |
| 11.1.9.3, 12.0.2.24 | 11.1.8.25 | `0xFB76` | `0xFCA4` |
| 13.0.7.26 | 12.1.4.28 | `0xFB8E` | `0xFCBC` |
| 14.0.3.28, 14.4.9.25, 15.1.8.5 | 13.1.9.5 | `0xFCFA` | `0xFE28` |
| 16.0.6.3, 16.1.11.6 | 15.5.3.11 | `0xFD5A` | `0xFE88` |
| 17.1.6.30, 17.1.7.19, 17.1.7.27 | 17.1.5.26 | `0xFE96` | `0xFFD8` |
| 17.3.12.11 | 17.3.9.11 | `0x10158` | `0x1029A` |

The [Gen2 image inventory](../csv/Gen2AirBaseEvidence.csv) identifies each source, image size, SHA-256 digest and update record offset. The offsets above are file offsets in **Air Base firmware**. Each receiver matches a complete image in the [legacy firmware inventory](../csv/OlderExtensionFirmware.csv) by SHA-256. The earlier First Config column refers to the original comparison set. The archived **10.3.11.21** disk now places Air Base **10.3.11.11** before the **10.3.11.25** package.

### What the Gen2 images establish

The comparison follows the `Miniserver2.bin` entry in each Gen2 update and then the extension records in that same package. It excludes the separate Compact and Gen1 updates. Twelve Config installers contained Gen2 updates, five more came from standalone packages and one came from the archived disk. The **10.0.9.24** installer had no matching Gen2 entry.

After LZMA decompression, all 18 server images begin with `0xFEEDFEED` followed by the little-endian decimal build number at +4. The word at +12 is `0x00043201`. None yielded an identifiable ELF executable or readable Link handler symbols in the expanded image. The Gen2 application call sites, command construction and tunnel direction could not be verified. The Gen1 call counts and forwarding rules above apply only to Gen1.

### Gen2 application search

The [Gen2 format analysis](../LoxoneSDCardFormat.md#miniserver-2-firmware-images) and [version index](../csv/Gen2FirmwareLayout.csv) separate the server image from the extension files that follow it. In **17.3.12.11** the server record ends before the next record at package offset `0x0397AB84`. The Air Base update starts at `0x039C50D4`. Its `0x10158` and `0x1029A` offsets belong to the extracted **17.3.9.11** receiver. Neither is a Gen2 transmit site.

Across **10.3.11.21–17.3.12.11**, the application executable has no verified offset. Both a direct builder and a forwarded frame remain possible for each command. A readable Gen2 application with matching build information would allow the command writers to be checked independently of the bundled receiver.

The [Gen2 bootloader and firmware selection](../LoxoneSDCardFormat.md#gen2-bootloader-and-firmware-selection) trace identifies RK Boot **1.32** in board flash and **1.33** in 17 release packages. Both specify a Linux kernel RAM address. Neither identifies a userspace Link sender. **17.3.12.11** has no matching flasher record in the Gen2 package.

The [BL31 handoff trace](../LoxoneSDCardFormat.md#bl31-handoff-in-rk-boot-132-and-133) for RK Boot **1.32 (10.3.9.11)** and **1.33 (10.3.10.30)** identifies a caller-supplied BL33 entry point. The **10.3.11.21** card archive provides no confirmed Linux root mount or Miniserver executable path. In both builds the [startup trace](../LoxoneSDCardFormat.md#startup-paths-to-the-bl31-wrappers) reaches RK Boot `+0x840` without revealing the caller that supplies the two entry addresses. At that earlier call X0 contains the header pointer and X1 contains a masked header word. These calls therefore identify no Gen2 sender for `0x57` or `0x3A`.

### Distinguishing the two 10.3.11.21 updates

The [Gen2 download trace](../LoxoneSDCardFormat.md#gen2-firmware-downloads-and-root-image-selection) shows that mode 1 skips separate root image extraction in all 13 matching Config builds from **11.0.4.29 through 17.3.12.11**. The official **17.3.12.11** download matches the installer package. The additional **17.4.12.22** test download also lacks a named root image or an identifiable Gen2 sender.

The [Config root image trace](../LoxoneSDCardFormat.md#how-config-finds-the-root-image) identifies the optional `.rfc` input in **11.0.4.29** and the `.rfs` fallback from **12.0.2.24** through **17.3.12.11**. Neither appears in the 18 Gen2 package record lists.

The [SD formatter trace](../LoxoneSDCardFormat.md#how-config-populates-partitions-35) identifies GPT 3–5 as root filesystem copy destinations in the 13 available formatters from **11.0.4.29 through 17.3.12.11**. All three are empty on the **10.3.11.21** archive. The Gen2 application path and Air Base sender therefore remain unverified.

The archived disk includes both server generations. The Gen2 update on `LXUSER` expands to 36,065,792 bytes and matches the first 36,065,792 bytes of each slot at `0x00000000`, `0x08000000` and `0x10000000` in partition `05.DOS_FAT`. The standalone Air Base file in the update directory also matches the receiver inside that Gen2 package.

The readable `CBusHandler` symbols on this disk belong to the separate **Gen1 10.3.11.21** update. Its `HandleAirLearn` call at `0xE7AA8` and beacon stop at `0xE67FC` use `0x21`. `HandleLinkDiagnosis` at `0xE83C0` uses `0x39`. This extra Gen1 control sample is outside the earlier 20-image tables. Neither its code nor the presence of the two Air Base receiver branches identifies a Gen2 sender.
