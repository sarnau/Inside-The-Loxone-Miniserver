# Tree protocol changes through Config 17.3.12.11

[Tree large firmware updates with 0xEE](LoxoneLinkNATTreeLargeUpdate.md) · Gen1 **17.1.6.30–17.3.12.11**, Touch Pure Display Tree and Wallbox V2.

[Tree firmware updates with 0xEF and 0xF3](LoxoneLinkNATTreeFirmwareUpdate.md) · Gen1 **10.2.3.26** selects EF by hardware revision. See the request layouts, F3 replies and repair sequence.

[Config properties and option values across 14 builds](LoxoneLinkNATTreeConfig.md) · [Analog Relay Controller sender](LoxoneLinkNATTreeAnalogRelayController.md)

[Miniserver senders and configuration fields across 20 builds](LoxoneLinkNATTreeServer.md) · [Server evidence by version](../csv/TreeMiniserverEvidence.csv)

The samples show a gradual rollout. A device can keep its old CAN framing while adding a master check or a new firmware transfer command. Use the **embedded device version** and hardware variant when interpreting a trace. For example, Config 17.3.12.11 still ships Downlight Spot RGBW **10.3.11.11**, Touch **16.3.3.2** and Wallbox **17.3.10.8**.

[Device and version table](LoxoneLinkNATTreeVersions.md) · [NAT command reference](LoxoneLinkNATProtocol.md) · [Tree devices](LoxoneLinkNATTreeDevices.md)

## What changed

Versions in this chapter are observations from the available builds. An arrow gives the last compared baseline and a later build with the feature. Releases between the two may also implement it. Offsets are hexadecimal file offsets from the start of the named image, including its header.

| Firmware evidence | Difference | How to read a capture |
|---|---|---|
| TreeBase 11.1.7.28, Nano Motor Controller 11.1.7.29 → 12.2.11.22, Touch 11.1.7.6 → 12.4.3.10 | The gateway already handles EF and F3 in 11.1.7.28. Both endpoint comparisons add an EF dispatch alongside F3 and a separate A2 case. | Decode the inner command before choosing a payload layout. |
| Ceiling Spot WW 10.3.11.11 → 13.3.1.15, TreeBase 11.1.7.28 → 13.3.1.24 | A device checks the master and the gateway answers locally. | Look on the physical Tree branch for 110FF021 and 112FF022. |
| WDLight 14.4.8.24 → 17.3.9.29 | The receive path changes how it records broadcast activity while waiting for the master. | A frame can affect local state even when its command and payload are unchanged. |
| PowerUnit 13.1.10.18 → 17.2.8.27, Wallbox 14.3.8.3 → 17.3.10.8, WDLight 14.4.8.24 → 17.3.9.29, TouchFlex index 233 13.3.1.16 → 17.3.11.4 | Both fragmented receive paths gain EE alongside EF and F3. | All four standalone receivers leave the [EE callback](LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) zero. Wallbox V2 has a separate implementation. |
| Touch Pure Display Tree module 17.3.11.18 | The module names the EE handler and its operations. Its two dispatchers include EE and F3 with no EF case. | Select the large-update layout below only for the corresponding message family. |

## Earlier changes in the local archive

| Embedded firmware | Observed change | Evidence |
|---|---|---|
| TreeBase 9.3.3.5 → 10.3.10.22 | EF joins F3 in both fragmented receive paths. FB, FD and F0/F1 already exist in 9.3.3.5. | 0xEBE and 0xEE0 → 0xF46 and 0xF96. The 9.3.3.5 image is byte-identical in the 9.3.3.26 and 10.2.3.26 folders. |
| Touch 10.0.7.25 → 10.2.1.30 | The broadcast dispatcher adds 1E (group identify) alongside F3. | 0xF44 → 0x107A. At 0x1084–0x10AE the receiver reads a 16-bit count at offset 0, scans serials at 8 + 6 × index and passes the 16-bit field at offset 2 on a match. |
| Touch 10.2.1.30 → 10.3.10.23 | A 9B dispatch case appears. The target in 10.3.10.23 returns immediately, so this alone does not demonstrate a working exchange. | 0x12E6 → 0x11EC, 0x1216 and 0x11D0. |
| Touch 10.3.10.23 → 10.3.11.14 | The fragmented unicast dispatcher now distinguishes 9C and 9D. | 0x11EC → 0x122E–0x124C. This dates the sampled Touch dispatcher only. |
| Config 11.0.4.29 and 11.0.5.5 | Both distribute Touch 10.3.12.10 and TreeBase 10.5.4.15. The TreeBase EF/F3 pair persists. | Touch 0x110A and 0x1236, TreeBase 0x1028 and 0x108A. |

## Baseline and compatibility

**Touch 11.1.7.6, 12.4.3.10 and 16.3.3.2.** The broadcast handlers at 0x148C, 0x9B4C and 0xB68C still recognize search FB, index offer FD and identify-unknown F4. The older two dispatchers have no 22 case. Version 16.3.3.2 adds it at 0xB6A8. In 11.1.7.6 the filter mask is already 0x1F2FF000 at 0x2600 and the fragment receiver at 0x4574 distinguishes F0 from F1.

**WDLight 14.4.8.24 and 17.3.9.29.** The receivers at 0x16F4 and 0x1D54 still copy up to seven bytes per F1. The F0 headers at 0x1750 and 0x1DB0 use B0 for the inner command, B1–B2 for little-endian length and B3–B6 for the 32-bit check value. The search paths at 0x254A and 0x2C1A still send FC. The FD paths at 0x23F2 and 0x2AB8 compare the serial, take the NAT from B0 and test bit 0 of B1 for parking. These comparisons give no evidence for a new bus-wide frame format. The presence of code for a command does not establish how often the Miniserver uses it.

## Master identity on a Tree branch

**Ceiling Spot WW 13.3.1.15 and TreeBase 13.3.1.24.** The device constructs the query at 0xD370 and consumes the reply at 0x6310 and 0x63FC. TreeBase checks family and command at 0x7C7C and queues the answer at 0x7CE4. **TreeBase 15.0.6.20** retains this path at 0x80D4–0x8144. Its caller at 0x1C74–0x1C9E selects the receiving branch and returns before the normal Link forwarding call.

| Direction | Extended CAN ID | First data byte | B0 | B1–B2 | B3–B6 |
|---|---|---|---|---|---|
| Tree device → branch master | `0x110FF021` | 00 | 00 | 00 00 | 00 00 00 00 |
| Branch master → Tree branch | `0x112FF022` | 00 | Branch byte | Unspecified | Master serial, little-endian |

The first data byte precedes B0 in the [NAT notation](LoxoneLinkNATProtocol.md). Both IDs have NAT FF. Bits 22–21 are **01** in the reply. A decoder checking only bit 22 will miss its origin. Keep the branch byte intact. TreeBase 15.0.6.20 also tests bit 6 of this field at 0x4D20. The reply builder does not initialize B1–B2 explicitly. Neither frame identifies the querying device by serial. These command numbers are independent of reset reasons 21 and 22.

**SilentGlissCurtain 17.3.11.10.** The settings at 0x15490–0x1552F are MasterIdSerialNr, MasterIdTreeBranch, CommissioningModeEn, TreeCommCheckMs and TreeCommTimeoutMs. At 0x9AB0–0x9B74 the enabled check loads TreeCommCheckMs plus a jitter term of 0–1999 ms. Pending time advances in steps of 10 ms. At timeout the staged serial and branch become 0xFFFECAFE and 0xFE. The stored defaults are 0xFFFFCAFE and 0xFF. These are internal values. The reply at 0xA2D8 clears the pending timer and stages B0 and B3–B6. Persistence at 0x999C depends on state 3. The comparison at 0x9880 returns 4 for a matching pair and 3 for a mismatch after special cases.

**WDLight 14.4.8.24 → 17.3.9.29.** In the older path the 22 case sets a received flag at 0x2424–0x2428. In the later path the broadcast dispatcher sets it on entry at 0x2A96–0x2A9A, before the command comparison. The specific 22 handler at 0x2B10 still clears the pending flag and timer and reads the same fields. This is a state change. It does not imply that any broadcast supplies a valid master identity.

## Fragmented command changes

**Nano Motor Controller 11.1.7.29 → 12.2.11.22.** The F3 comparisons at 0x4586 and 0x45FC become EF/F3 pairs at 0x432A and 0x43C0. A2 is tested at 0x3E0E. **17.1.6.26** changes exactly eight bytes relative to 12.2.11.22, the checksum and version words. Executable code is identical.

**Touch 11.1.7.6 → 12.4.3.10 → 16.3.3.2.** Compare 0x11AE and 0x12DA with 0x9C7E and 0x9D14, then 0xB826 and 0xB8B8. EF and F3 coexist in both later builds. A2 appears at 0x9762 and 0xAF6E. **Touch Pure Display Tree 17.3.11.18** identifies A2 as an NFC Miniserver ID message through the function named CryptoCan_NfcMiniserverIdPacketHandler at the call path 0x21ED4 → 0x22280. This identifies the handler in that module. The exact payload and use on non-NFC devices remain unknown.

**PowerUnit 13.1.10.18 → 17.2.8.27.** At 0x5D7A and 0x5F9A the old image checks EF and F3. At 0x66EC and 0x694E the new one also checks EE. **WDLight 14.4.8.24 → 17.3.9.29** shows the same change at 0x1F30 and 0x218C versus 0x25B4 and 0x2816. The new EE paths skip state 2 and call a conditional callback. The matching pattern occurs in 15 of the 53 standalone device records. Callback registration and actual use are separate questions.

## Large update layout in Touch Pure Display Tree 17.3.11.18

Config 17.3.12.11 record 193 contains the 17.3.11.23 package. Its LZ4 member TouchPureDisplayTree.mo has version **17.3.11.18**. All offsets here include the module's 68-byte prefix. The broadcast and unicast handlers compare EE at 0x214C0 and 0x21D64. Both skip state 2. ELF relocations at the call sites 0x215BC and 0x21DD8 resolve through the same table slot to LargeUpdateDevice_OnReceiveUpdatePacket. The same module independently confirms the two master IDs at 0x334C8 and 0x33530.

Offsets below start at the **reassembled EE payload**. The first two bytes are in the opposite order to the older F3 layout. The receiver at 0x22CBC checks the product and hardware fields before selecting a subcommand.

| Offset | Bytes | Meaning in 17.3.11.18 |
|---:|---:|---|
| 0 | 1 | Operation selector |
| 1 | 1 | Declared message length, including header |
| 2 | 2 | Product ID, little-endian |
| 4 | 4 | Version word, little-endian. Initial update information is compared with the installed version. Later operations compare against the active transfer. |
| 8 | 1 | Hardware revision compared with the low five bits of the local hardware field |
| 9–10 | 2 | Image and chunk indices where applicable |
| 11 | 1 | Reserved. All four sampled Gen1 EE builders leave this byte zero. |

The dispatch table at 0x4A3E0 selects the following receive cases. Lengths are decimal bytes. The table covers messages received by this module. A missing selector here says nothing about the reverse direction.

| Selector | Length | Operation | Case offset |
|---|---:|---|---|
| 0x01 | 20 | Update information | 0x22FF8 |
| 0x03 | 76 | Image information | 0x22D3C |
| 0x05 | 16 | Chunk information | 0x232A8 |
| 0x07 | 16 + payload[14] | Page fragment | 0x23508 |
| 0x08 | 20 | Verify page CRC | 0x230D0 |
| 0x09 | 16 | Verify chunk CRC | 0x231F0 |
| 0x0B | 16 | Verify image CRC | 0x23438 |
| 0x0D | 12 | Stage image | 0x23638 |
| 0x0F | 12 | Execute update | 0x22F34 |

**WallboxTree_V2 17.3.12.3** checks EE, EF and F3 at 0x223A and 0x22E8. Both EE paths reach the wrapper at 0x4AE68. Its initialized callback enters 0x5324C. The table at 0x532A0 selects the same nine operations. See the [request and response layouts, CRCs and repair paths](LoxoneLinkNATTreeLargeUpdate.md).

## Evidence and limits

The comparison uses the local 9.3.3.26 TreeBase file, 10.x and 11.x update directories, the 11.0.4.29 and 11.0.5.5 installers, all three 14.4.9.25 packages and the 17.3.12.11 installer. The three 14.4 packages yield the same set of standalone image hashes for the selected IDs. Repeated copies count once per comparison. Of 53 standalone Tree device images, 34 match 14.4 by product and package suffix. Ten are byte-identical, one differs only in the header and 23 have further differences. The other 19 lack a direct match. See the [version table](LoxoneLinkNATTreeVersions.md) for all 53, the gateway and the two additional modules.

The evidence is static. No live branch or Link traces were available. The analysis does not establish the exact first release between samples, which commands the server enables, the behavior of built-in Tree ports, or every device-specific configuration and sensor payload. A paired branch and Link capture with recorded device versions would test forwarding, branch encoding and runtime command selection.
