# Tree firmware updates with 0xEF and 0xF3

**The Miniserver selects the request format by hardware revision. Replies use `0xF3` in both cases.** In the ordinary page updater, revisions 0 and 1 receive `0xF3`. Higher revisions receive `0xEF`, which inserts a revision byte and three zero bytes before the page field. The device checks the revision, removes four bytes and runs its existing `0xF3` handler. The [large-image updater](LoxoneLinkNATTreeHistory.md#large-update-layout-in-touch-pure-display-tree-1731118) uses a separate `0xEE` path.

## When the format appeared

| Firmware | Observation in the archive |
| --- | --- |
| Gen1 Miniserver **10.0.9.24** | `SendUpdateImage` at `0x118E68` and `SendVerifyPacket` at `0x118190` send F3 directly. Page and CRC retries already exist. |
| Gen1 **10.2.3.26** through **17.3.12.11** | All 20 later applications have the selector. The first is `SendUpdatePacket` at `0x1258CC`, selecting EF at `0x1258F0` or F3 at `0x125930`. Config **10.2.3.26** still bundles TreeBase **9.3.3.5**. |
| TreeBase **9.3.3.5** → **10.3.10.22** | First matched gateway wrapper at `0x4478`, calling `0x4420`. |
| Valve Tree family `0x8001` **12.2.9.10** | Earliest matched endpoint in this sample. Wrapper `0xC0B0` calls `0xC03C`. |
| Nano Motor Controller **11.1.7.29** → **12.2.11.22**, Touch **11.1.7.6** → **12.4.3.10** | EF joins F3 on both receive paths. See the [device comparisons](LoxoneLinkNATTreeHistory.md). |
| PowerUnit **17.2.8.27**, WallboxTree_V2 **17.3.12.3** | EE, EF and F3 coexist. In the Wallbox module, EF calls at `0x2278` and `0x2324` reach `0x542DC`, which checks product and revision and calls `0x54288` after removing four bytes. Verification at `0x54208` uses the F3 reply builder at `0x541C8`. Touch Pure Display Tree **17.3.11.18** has EE and F3 without the EF case. |

These dates bound observations in individual binaries. Config release, Miniserver build, device firmware and hardware revision are separate values.

## Request bytes

Offsets start at the **reassembled inner payload**. The [NAT transport](LoxoneLinkNATProtocol.md) puts the inner command, 16-bit length and transport CRC in `0xF0`, followed by `0xF1` fragments carrying up to seven bytes each. The command itself is outside the payload. All multi-byte fields below are little-endian.

| EF offset | F3 offset | Width | Meaning |
| --- | --- | --- | --- |
| 0 | 0 | 1 | Total payload length including this byte |
| 1 | 1 | 1 | Operation |
| 2 | 2 | 2 | Product ID |
| 4 | 4 | 4 | Target firmware version word |
| 8 | absent | 1 | Target hardware revision |
| 9–11 | absent | 3 | Zero in the sender |
| 12 | 8 | 2 | Page number, first page or number of pages, depending on operation |
| 14 | 10 | 2 | Block index for data, otherwise zero |
| 16 onward | 12 onward | variable | Data or CRC words |

| Operation | EF / F3 bytes | Page field and body |
| --- | --- | --- |
| `01` data | 80 / 76 | Zero-based page and block index 0–31. Exactly 64 bytes at image offset `2048 × page + 64 × index`. |
| `02` CRC table | 16 + 4n / 12 + 4n | First page followed after the zero index by n consecutive 32-bit page CRCs, 1–16 per packet. Derive n from length. |
| `03` verify | 16 / 12 | Page count N. Check pages 0 through N−1 in order. No body. |
| `04` verify and reboot | 16 / 12 | Same count and checks. A mismatch still produces a failure reply. |

In Gen1 **17.3.12.11**, `UpdateCanGrpDevice` stores the revision at object offset `0x698`. `InitPacketData` writes the EF form. `SendUpdatePacket` tests the revision against 1 at `0x4BA7A4`. For F3 it moves bytes `[12, length)` to offset 8 and subtracts four from byte 0. Both branches reach `SendToLinkFragmented` at `0x4BA7CC`.

In Touch **16.3.3.2**, the two EF comparisons at `0xB826` and `0xB8B8` lead to `0x105E0`. The wrapper compares the product and local revision, compacts the packet in place and calls `0x1056C` at `0x1062E`. The shared handler requires the matching product and a strictly newer version. The local revision getter at `0x7964` masks to five bits. Across the matched images 174 use a low-five-bit getter and 42 compare a byte directly. Dispatcher state and hardware checks can precede this wrapper. The sender's revision rule alone does not establish which unsolicited forms a receiver accepts.

## Transaction and recovery

1. **Distribute data.** The normal group transfer broadcasts operation 01 for the image, in 64-byte blocks. In Gen1 **17.3.12.11**, `GenerateNextDataPacket` computes each full page CRC at block index zero (`0x4B9CF8–0x4B9D10`). The data builder uses `FF` padding for a short block. There is no per-block acknowledgement in this transaction.
2. **Distribute expected CRCs.** Operation 02 supplies the table in groups of up to 16 pages. Each CRC covers a full 2048-byte page. See the [STM32 calculation and test vectors](LoxoneLinkNATProtocol.md#verification-crc-for-fragmented-0xf3). The transport CRC protects a different byte range.
3. **Verify each target directly.** Send 03. Touch **16.3.3.2** skips the check and sends no reply for counts above 63 (`0x104C2`). This bound is device-specific. A matching `80` reply completes verification. A valid `81` schedules a repair for this device, followed by another check. Silence alone gives no page number.
4. **Activate directly.** Send 04. On failure the same repair paths are available. On success the device requests reset without sending `80`. The server checks the reported device version against the target. Silence alone cannot confirm installation.

### Replies and the repair decision

Every observed verification reply is a 16-byte fragmented **F3** payload. Byte 0 is `10` hex, byte 1 is status, bytes 2–3 contain the product, bytes 4–7 are zero, bytes 8–9 contain the page, bytes 10–11 are zero and bytes 12–15 contain the computed CRC. There is no revision field.

| Status | Returned page and CRC | Gen1 action |
| --- | --- | --- |
| `80` | Page zero, CRC of the last page checked | Mark verified. |
| `81`, computed CRC differs from the server's CRC | First mismatching page and its actual CRC | Resend the page with operation 01, indices 0–31. |
| `81`, computed CRC equals the server's CRC | Same fields. The device's expected table disagrees with the server even though page contents pass the server's check. | Resend operation 02 starting at `16 × floor(page / 16)`, limited to the remaining pages or 16 words. |

Gen1 **10.0.9.24–17.3.12.11** checks source and product and ignores a failure page outside the image. An in-range failure clears the verification retry counter. In **17.3.12.11** the two pending page fields are written at `0x4B9318` (data) and `0x4B9348` (CRC). The resend routines share a repeated-page counter and return failure above 15.

In **17.3.12.11**, `VerifyDeviceUpdate` calls `SendVerifyPacket` at `0x4BC0B0` and `0x4BC28C`. The loops sleep in 100 ms increments. The 03 countdown reloads at 500 ms and the send counter exits above 20. The 04 countdown reloads at 7000 ms and its counter exits above 10. These are local loop limits. Repairs, version reports and cancellation affect actual timing. They do not establish a universal five-attempt limit for whole updates.

### Worked two-page example

Synthetic product `0x8003`, target word 17041222 (**17.4.12.22**), revision 3. Page 0 contains `00…FF` eight times and page 1 contains 2048 copies of `A5`. Hex below omits the fragmentation envelope. The first line shows only the header of the first of 64 data messages.

```text
EF  50 01 03 80 46 07 04 01 03 00 00 00 00 00 00 00  [64 bytes 00…3F]
EF  18 02 03 80 46 07 04 01 03 00 00 00 00 00 00 00  2F DB 06 7B B5 E1 61 BB
EF  10 03 03 80 46 07 04 01 03 00 00 00 02 00 00 00
F3  10 80 03 80 00 00 00 00 00 00 00 00 B5 E1 61 BB
EF  10 04 03 80 46 07 04 01 03 00 00 00 02 00 00 00
```

If the device has the wrong expected CRC for page 1, the reply becomes `F3 10 81 03 80 00 00 00 00 01 00 00 00 B5 E1 61 BB`. The returned CRC still matches the server, so the repair sends the two CRC words starting at page 0. A different returned CRC for page 1 selects its 32 data blocks instead.

## Evidence and limits

- [Gen1 applications](../csv/TreeEFServers.csv) lists 21 builds including **10.3.11.21**, SHA-256 and file offsets. Offline ARM tests stopped at the fragmented send call with memory copies modeled and logging skipped. Each selector passed four operations at revisions 0, 1, 2 and 31. Each reply handler passed six cases covering success, both repair branches, an out-of-range page, another product and another source.
- [Device images](../csv/TreeEFDevices.csv) lists 317 endpoint images and 14 product `0x13` candidates. Of these, 207 endpoints and nine gateway images matched the EF wrapper across 47 product IDs through **17.4.12.22**. Another 111 images have an F3 reply signature without the matched EF wrapper. Four `0x13` candidates have neither signature. Blank offsets indicate unmatched code. Modular images such as Wallbox above are separate.
- For each of the 216 matches, six offline Thumb tests entered the wrapper with modeled identity and revision 3. Four operations reached the shared handler with the exact shortened bytes. Wrong revision and wrong product returned without changing the packet. Separate tests entered the verifier with the two pages above and a modeled CRC peripheral. Both 03 and 04 produced the recorded first-mismatch replies for pages 0 and 1. Successful 03 returned the recorded `Success` bytes. Successful 04 reached the processor reset request in all 216 images. `Op4Call` and `Op4Target` locate the call on this path. Touch **16.3.3.2** calls `0xA0AC` at `0x1053E` and requests reset at `0x9D7A`. These tests stop before a physical reset and do not verify flash persistence or boot success.
- [Gen2 images](../csv/TreeEFGen2.csv) inventories 33 builds from **10.3.11.21** through **17.4.12.22**. None exposes the four searched plaintext updater names. The Gen2 application remains unlocated. These scans cannot establish Gen2 command selection, timing or retry policy. The sequence above combines Gen1 code and Tree device code, without a live bus capture.
