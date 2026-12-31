# Tree large firmware updates with 0xEE

**Both directions use fragmented `0xEE`.** The Miniserver offers a package, asks which images each target needs, transfers those images in chunks, verifies and stages each image, then requests execution. A device can request individual missing 64-byte fragments. The [EF/F3 page updater](LoxoneLinkNATTreeFirmwareUpdate.md) uses different framing, CRCs and replies.

## Which devices implement 0xEE?

Two Tree families have a confirmed receiver in the archive. Both have code for all nine requests, including verification, staging and execution. This finding concerns firmware support. No physical update was attempted.

| Family | Firmware tested | How the request reaches the receiver |
| --- | --- | --- |
| [Touch Pure Display Tree](TreeDevices/LoxoneLinkNATTreeTouchPureDisplay.md#large-firmware-updates) | **17.1.6.18–17.3.12.2**, 15 distinct modules in 16 packages | Both receive paths load the relocated entry for `LargeUpdateDevice_OnReceiveUpdatePacket`. |
| [Wallbox V2](TreeDevices/LoxoneLinkNATTreeWallboxV2.md#large-firmware-updates) | **17.1.9.2–17.3.12.3**, six images | Startup copies an initialized function pointer from flash into RAM. The wrapper follows that pointer. |

For every [package](../csv/TreeEEPackages.csv), `EECompare` gives the two command checks. `ReceiverLoad` gives the display's relocation loads or the Wallbox calls into the wrapper. Offline ARM tests modeled the display's local identity and entered the relocated receiver. Thumb tests ran the Wallbox startup data copy and initializer before entering the wrapper. All **198 dispatch checks** reached the expected operation case and stopped there. Repeated packages count separately. The [Gen1 sender](../csv/TreeEEServers.csv) independently selects these two products.

### Standalone images

The [per-image survey](../csv/TreeEEDevices.csv) distinguishes three outcomes among 317 standalone Tree endpoints. The 14 additional product `0x13` candidates all lack a matched dispatcher and are excluded from these counts.

| Result | Images | Interpretation |
| --- | ---: | --- |
| Null callback | 45 | Both dispatch paths reach a wrapper, but the initialized callback is zero. |
| Command check | 7 | A Boolean check recognizes `0xEE`. No matching receive wrapper or nine-operation handler was found. |
| No matched dispatcher | 265 | No matching command dispatch was identified. This alone cannot exclude another implementation. |

For each of the 45 wrappers, the startup routine at file offset `0x26A` clears the range `[ZeroStart, ZeroEnd)`. The initializer calls a getter for a RAM table and saves its address in `TablePointer`. The wrapper reads that pointer and tests the first word of the table (`Slot`). `Callback` in the CSV is the indirect branch instruction's file offset. It does **not** give a target address.

The tests started with nonzero bytes in the pointer and slot, ran the zeroing routine and initializer, and verified the stored table address and zero first word. Both receive paths reached the wrapper and returned before the indirect branch in all 45 images. A separate control with a simulated nonzero slot reached the branch with the original payload pointer. The table address has a single literal reference in each image, in the getter. No later registration was identified. These tests cover the observed initialization sequence, without assuming the slot can never change at runtime.

For example, [PowerUnit **17.2.8.27**](TreeDevices/LoxoneLinkNATTreePowerUnit.md#large-firmware-updates) calls `0x7A60` from `0x68F4`. The getter at `0x7A58` returns `0x20002F50`, inside the cleared range `0x2000030C–0x200034BF`. The wrapper at `0x7A7C` therefore skips `BLX` at `0x7A88`. Likewise, [Wallbox **17.3.10.8**](TreeDevices/LoxoneLinkNATTreeWallbox.md#large-firmware-updates) leaves `0x20008FC4` zero. The V2 firmware for the same product ID uses an initialized callback instead.

## Version history

| Firmware in the archive | Evidence |
| --- | --- |
| Gen1 **10.0.9.24–16.1.11.6** | No matching large-update builder and reply-handler family in 17 applications. |
| Gen1 **17.1.6.30**, **17.1.7.19**, **17.1.7.27** | `SendUpdateImage` selects the large path for product `0x802B` (Touch Pure Display Tree). All nine request builders and seven reply selectors are present. Timeouts change in **17.1.7.19**. |
| Gen1 **17.3.12.11** | `IsDeviceLargeCanGrp` at `0x4BA378` accepts `0x802B` and adds `0x8023` (Wallbox Tree) **only for hardware revision 2**. This build also handles prerequisite stages and changes zero-mask repair. |
| Touch Pure Display Tree **17.1.6.18–17.3.12.2** | The same nine request cases occur in 16 packages, from package **17.1.6.26** in build **17.1.6.30** through package **17.4.12.17** in build **17.4.12.22**. Packages **17.3.11.11** and **17.3.11.12** share the same **17.3.11.11** module. |
| WallboxTree_V2 **17.1.9.2**, **17.3.9.14**, **17.3.9.30**, **17.3.11.6**, **17.3.11.23**, **17.3.12.3** | All six initialized callbacks lead to the nine-case receiver. The earliest appears in the **17.3.9.16** server package. |

These are first and last observations in the local archive. Intermediate Gen2 packages supply device images even where the corresponding Gen1 application is unavailable.

## Wire format

Use the [NAT fragmentation envelope](LoxoneLinkNATProtocol.md) with inner command `EE`. Offsets below start at the reassembled payload. Selectors are hexadecimal, lengths and offsets decimal. Multi-byte integers are little-endian. The transport CRC is independent of the update checksums.

| Offset | Bytes | Requests | Replies |
| ---: | ---: | --- | --- |
| 0 | 1 | Operation | Response selector |
| 1 | 1 | Total bytes including header | 16 or 24 |
| 2 | 2 | Product ID | Local product ID |
| 4 | 4 | Target package or prerequisite version | Local firmware version in the display response builders |
| 8 | 1 | Hardware revision | Local hardware byte |
| 9 | 1 | Image index | Receiver's current image |
| 10 | 1 | Chunk index within image | Receiver's current chunk |
| 11 | 1 | Zero in the Gen1 builders | Reserved, zero in the traced builders |

Indices start at zero. Interpret them in the context of the operation. In **17.3.12.11**, `InitLargeUpdatePacketHeader` at `0x4B9DEC` clears 80 bytes and writes offsets 0–10. `SendLargeUpdatePacket` at `0x4BAAD4` supplies the inner command separately. The display **17.3.11.18** checks product and the low five bits of local hardware revision. Its initial offer requires a newer version, nonzero image count and nonzero size word. Subsequent requests refer to the active version. A rejected request can be silent.

### Requests

| Op | Bytes | Fields after the 12-byte header | Reply |
| --- | ---: | --- | --- |
| `01` Update information | 20 | +12 image count, +13–15 zero, +16 package size word (u32) | `02` |
| `03` Image information | 76 | +12 chunk count, +13 compression flag, +14–15 zero, +16–75 image metadata below | `04` |
| `05` Chunk information | 16 | +12 page count in this chunk, +13 fragment count **in the last page**, +14–15 zero | `06` |
| `07` Page fragment | 16 + n | +12 page within chunk, +13 fragment within page, +14 n (1–64), +15 zero, +16 exactly n bytes | None per fragment |
| `08` Page CRC | 20 | +12 page, +13–15 zero, +16 CRC of that page (u32) | None per page |
| `09` Verify chunk | 16 | +12 CRC of the current chunk (u32) | `0A` |
| `0B` Verify image | 16 | +12 CRC of the complete stored image (u32) | `0C` |
| `0D` Stage image | 12 | Header only | `0E` |
| `0F` Execute update | 12 | Header only | `10` |

### From package to image information

The 16-byte package header starts with `EF BE ED FE`. This file magic is unrelated to inner command `0xEF`. Package +4 gives the image count, +5 contains flags, +8 gives the package version and +12 supplies the word sent at `01` +16. The size word counts **expanded bytes of the main firmware components**. The [package table](../csv/TreeEEPackages.csv) lists every contributing name and length.

- All 16 display packages count the final four images, `TouchPureDisplayApp.mo`, `TouchPureDisplayTree.mo`, `TouchPureDisplayWifi.bin` and `TouchPureDisplayOS.bin`. Earlier assets and the test tool are excluded even when compressed. For package **17.3.11.23** this gives 2,149,684 + 367,396 + 1,314,816 + 1,029,088 = **4,860,984**. The full set of 41 bodies totals 3,989,624 stored bytes and 5,480,790 expanded bytes.
- All six Wallbox packages count the application, QCA firmware and PIB. For **17.3.12.3** the sum is 416,664 + 408,388 + 9,796 = **834,848**. The prerequisite offer overrides the version and count while retaining this size word.

Each image has a 64-byte descriptor followed by the stored body. Gen1 copies descriptor bytes 4–63 to `03` +16–75. It replaces the descriptor's first byte with the calculated chunk count and copies the compression flag from byte 1.

| `03` offset | Descriptor offset | Bytes | Meaning |
| ---: | ---: | ---: | --- |
| 16 | 4 | 4 | Individual image version |
| 20 | 8 | 4 | Expanded byte count |
| 24 | 12 | 4 | Expanded CRC |
| 28 | 16 | 4 | Stored byte count used for transfer |
| 32 | 20 | 4 | Stored CRC, also sent by `0B` |
| 36 | 24 | 40 | Image path, NUL-terminated in the samples |

Flag 0 denotes uncompressed data and 1 denotes LZ4 in the examined packages. Display **17.3.11.18** checks for a terminator within 40 bytes, flag 0 or 1 and a positive expanded length no greater than `0x03FC0000`. Example `/TouchPureDisplayTree.mo` in package **17.3.11.23** has version **17.3.11.18**, stored length 214,054 and CRC `ED15AC30`, expanded length 367,396 and CRC `DC3C2F77`.

## Transaction

1. **Offer the update.** Send `01` to each target and wait for `02`. Track responses by source, product and expected selector. The Gen1 receiver does not require the reply version to echo the target.
2. **Offer each image.** Start with chunk zero. `04` status 3 means update needed. Status 4 means already current and advances the display's expected image. When no target needs the image, the sender skips its stored bytes. Keep the per-device result when a group contains both responses.
3. **Announce each chunk.** Split the stored body into chunks of at most 262,144 bytes, each containing up to 128 pages of 2,048 bytes. Each page contains up to 32 fragments of 64 bytes. Send `05` and collect `06`. Counts round up. A full final page has 32 fragments.
4. **Transfer pages.** For each page send its `07` messages followed by one `08`. The sender can distribute this stream to a group. The byte offset within the stored body is `chunk × 262144 + page × 2048 + fragment × 64`. Send only the remaining bytes in a short last fragment.
5. **Verify the chunk per device.** Send `09`, handle `0A` and repair as described below. Repeat for subsequent chunks. A successful chunk check allows progress to the next chunk.
6. **Verify and stage each required image.** Send `0B` and expect `0C` success before `0D`. Wait for `0E`. Then continue with the next image. In **17.3.12.11**, `SendUpdateImage` calls `VerifyImageCrc` at `0x4BF68C` and `StageImage` at `0x4BF6B0`.
7. **Execute.** `TriggerUpdate` invokes the separate execution path. The device can return `10` before restarting. Gen1 `ExecDeviceUpdate` also polls the reported version against the target. An acknowledgement alone does not establish that the new firmware booted.

### Device-specific staging and execution

The [Touch Pure Display Tree](TreeDevices/LoxoneLinkNATTreeTouchPureDisplay.md#staging-and-execution) records progress for each file. Its **17.2.8.10** module is the first sampled build to silently ignore an unverified stage or premature execute. Earlier modules return status 2 in these tests. [Wallbox V2](TreeDevices/LoxoneLinkNATTreeWallboxV2.md#staging-and-execution) returns status 2 in all six builds and adds a deferred application write in **17.3.12.3**.

Both devices acknowledge a duplicate stage without incrementing the completed count again. On execution they write and read back the offered version before sending the success response and requesting reboot. A later version report is needed to confirm activation.

After an interruption, [Touch Pure Display Tree](TreeDevices/LoxoneLinkNATTreeTouchPureDisplay.md#interrupted-updates-and-power-loss) can finish staged files at startup. [Wallbox V2](TreeDevices/LoxoneLinkNATTreeWallboxV2.md#interrupted-updates-and-power-loss) clears its transfer state and checks component versions on a fresh offer.

### Replies and repairs

The normal 16-byte response (`02`, `04`, `06`, `0C`, `0E`, `10`) carries status at +12 and three zero bytes. Status 1 denotes success and 2 rejection. Image information uses the additional values 3 and 4 above. A zero in the server's pending state means no response yet.

**Chunk response `0A` is 24 bytes.** At +12 status 1 means verified, 2 requests page repair and 6 reports failure without a repairable page in the traced display path. Byte +13 identifies the page, +14–15 are reserved, +16 is a 32-bit missing-fragment mask and +20 is the page CRC supplied with `08`. The last word comes from the receiver's saved expected CRC. It is not a freshly computed CRC over the received bytes.

- The Gen1 handler checks page bounds, chunk and image for `0A`. For `0C` and `0E` it checks the image. A set bit i requests fragment i. The sender transmits the selected `07` packets in ascending order, then `08`, then checks the chunk again. For example, mask `00000005` requests fragments 0 and 2.
- Display **17.3.11.18** tracks missing fragments, accumulated bytes, the advertised page CRC and verification state separately. If all fragments and the CRC arrived but rechecking the page fails, it rebuilds the mask for the whole page, respecting a short final page. If only the CRC is missing, the mask can be zero.
- **17.1.6.30, 17.1.7.19 and 17.1.7.27** compare +20 against the sender's saved page CRC when status is 2 and the mask is zero. Equality changes the mask to `FFFFFFFF` and resends all valid fragments plus `08`. A difference resends only `08`.
- **17.3.12.11** uses the returned mask directly. Zero requests only `08`, regardless of +20. The page and fragment retry paths share a repeated-page counter and stop above 30. A repair request resets the chunk verification retry counter.

### Timing changes

These are countdown reloads in the Gen1 per-device loops, in seconds. Scheduling, queue waits, cancellation, repairs and version changes affect elapsed time. The loops test the send counter against 4 and exit above it.

| Gen1 build | `01`, `03`, `05` | `09` | `0B` | `0D` | `0F` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **17.1.6.30** | 1 | 25 | 10 | 10 | 10 |
| **17.1.7.19**, **17.1.7.27**, **17.3.12.11** | 20 | 60 | 60 | 360 | 60 |

The first build polls information replies in 200 ms steps and later builds use 2 s. The verification, stage and execute loops use 2 s steps. In particular, 25 s is a counter value, not an exact observed bus interval.

### Wallbox prerequisite stage

Gen1 **17.3.12.11** checks package byte +5 bit 0 in `GetPrereqStage` at `0x4BC774`. When set, the tail is `UPDX` and one little-endian version word per image. Zero means no boundary. Nonzero boundaries must increase, stay below the final version and precede the last image. The first boundary above the installed version selects a prefix of images and a temporary target version. `SendUpdateImage` substitutes these values in the offer. This selection uses the same EE operations.

WallboxTree_V2 **17.3.12.3** contains `55 50 44 58 21 E0 03 01 00 00 00 00 00 00 00 00`. For a device below **17.3.12.1**, the prerequisite is the first image with target **17.3.12.1**. The full offer has three images and target **17.3.12.3**. The earlier five Wallbox packages have no such trailer.

## CRC and worked example

Gen1 `CRC32Update` uses a byte-at-a-time, high-bit-first table with polynomial **`0x04C10DB7`**, initial value zero and no final XOR. The spelling of this polynomial matters. It differs from the STM32 page algorithm used by EF/F3. For each byte `b`, update `crc = ((crc << 8) & 0xFFFFFFFF) ^ table[(crc >> 24) ^ b]`. Table entry 1 is `0x04C10DB7`. Generate entry i by starting at `i << 24` and shifting left eight times, XORing the polynomial whenever the outgoing high bit is set and keeping 32 bits. ASCII `123456789` gives `0x889A9615`.

Use the actual stored bytes, without padding, and start afresh for each page, chunk and stored image. In Wallbox **17.3.12.3**, the first file `/WallboxTree_V2.upd` has 416,664 bytes. Its first chunk contains 128 full pages. Its second chunk has 154,520 bytes, 76 pages and 15 fragments in its last page. The last fragment carries 24 bytes. The following reconstructed payloads assume a full offer on hardware revision 2 and omit the outer command and fragmentation headers.

```text
01 14 23 80 23 E0 03 01 02 00 00 00 03 00 00 00 20 BD 0C 00
05 10 23 80 23 E0 03 01 02 00 00 00 80 20 00 00
08 14 23 80 23 E0 03 01 02 00 00 00 00 00 00 00 B2 0B E6 64
09 10 23 80 23 E0 03 01 02 00 00 00 A4 D0 60 50
05 10 23 80 23 E0 03 01 02 00 01 00 4C 0F 00 00
0B 10 23 80 23 E0 03 01 02 00 01 00 2D FC 63 EB
```

These are selected messages. The first page CRC is `64E60BB2`, the first chunk CRC is `5060D0A4` and the complete first image CRC is `EB63FC2D`.

## Evidence and limits

- [Gen1 application offsets and checks](../csv/TreeEEServers.csv) cover 21 distinct applications. Each of the four positive builds passed nine offline ARM builder checks and twelve reply-handler checks, including both zero-mask CRC cases. The tests modeled memory copies, source data and logging and stopped before transport. They do not measure physical timing.
- [Package and module evidence](../csv/TreeEEPackages.csv) covers 22 distinct Tree packages from 19 builds, with 21 distinct receiver binaries. All 608 stored CRCs and 608 expanded CRCs matched. Offsets are relative to the extracted module, including the display module prefix. `Selectors` maps each request to its case. Display **17.3.11.18** builds ordinary replies at `0x22A10` and chunk replies at `0x22B60`. For Wallbox **17.3.12.3**, initialization at `0x4AE38` obtains the table at `0x24000384`. Startup copies its first pointer from file offset `0x65678`. The callback at `0x4AE88` therefore reaches `0x5324C`, with the matching dispatch table at `0x532A0`.
- [Standalone device survey](../csv/TreeEEDevices.csv) covers 317 endpoint images and 14 product `0x13` candidates. The 45 null callbacks span 17 product IDs. See [the callback traces](#which-devices-implement-0xee) for the distinction between command recognition and an installed receiver.
- [Gen2 image survey](../csv/TreeEEGen2.csv) covers 33 builds from **10.3.11.21** through **17.4.12.22**. No plaintext match for the four named routines was found. The Gen2 application remains unlocated. Gen2 sender policy, physical installation and live bus timing remain unverified.
