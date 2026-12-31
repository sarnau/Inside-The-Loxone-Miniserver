

<!-- extension-header-audit -->
# IR Extension (`0x08`)

The [local product mapping](../Code/analyzeLoxoneExtensionUpdates.py) associates both images with IR. `LoxI485` is distinct from the serial [RS485 Extension](LoxoneLinkLegacyExtensionRS485.md) named `LoxC485`. Each image has one version, so these are separate targets with no observed upgrade sequence.

### LoxIR

| LoxIR firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 6.4.5.12 | 10.0.9.24 | — | Unassigned |

**6.4.5.12** has reset vector `0x1101`. A direct Link command dispatcher has not been identified. Do not assign the other image’s commands to this target.

### LoxI485

**7.5.6.6** has reset vector `0x2101`. Its dispatch table at `0x10EE` routes `0x14–0x18` and the following cases. The encoded words below are internal arguments to the same routine at `0x2F4C`.

| Command | Offset | Behavior |
| --- | --- | --- |
| `0x64` | `0x1292` | Passes `0x01000000` |
| `0x6A` | `0x1288` | Uses the low 24 bits of B3–B6. Sets the top byte to 3 for B0 zero and 2 otherwise. |
| `0x6C` | `0x11F6` | Looks up the same 24-bit field. On success combines tag 4, the lookup result shifted by 16 and little-endian B1–B2. |
| `0x6F` | `0x1200` | Tests the low nibble of B0 against zero and a stored selector |
| `0x79` | `0x11E2` | Calls `0x3284` then `0x3234` |

The Miniserver handlers below identify the corresponding Link operations.

| LoxI485 firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 7.5.6.6 | 10.0.9.24 | 0x10EE | 0x14 0x15 0x16 0x17 0x18 0x64 0x6A 0x6C 0x6F 0x79 |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)

## Miniserver command and payload history

The [Gen1 handler inventory](../csv/ExtensionServerHandlers.csv) covers all 20 local Miniserver images from **10.0.9.24 through 17.3.12.11**. Filter by `IR` for the paired device firmware, function offsets and selected instructions. Introduction versions refer to the first observed builds in this sample. B0 follows the Link command. Multibyte Link fields are little-endian. Incoming commands are shown with the direction bit cleared.

### Learning, output and discovery

The server class is `CBusLoxC485IHandler`. Its command templates match **LoxI485 7.5.6.6** in every bundle. The server sees the Link endpoint. The separate **LoxIR 6.4.5.12** image cannot be assigned a second copy of this Link interface from these calls.

| Command | Direction | Meaning throughout 10.0.9.24–17.3.12.11 |
| --- | --- | --- |
| `0x64` | Server to extension | `SearchExtensionDevices` requests discovery. The bridge issues internal operation 1. |
| `0x6A` | Server to extension | `LearnIR` passes the learning flag in B0 and the module identifier in B3–B6. The bridge takes the low 24 bits. Nonzero B0 selects operation 2, zero operation 3. |
| `0x6B` | Extension to server | Decoded IR input. B3–B6 identify the module. B1–B2 hold the code. Bit 15 takes the input-clear path. |
| `0x6C` | Server to extension | Send a stored code. B1–B2 hold the selected code and B3–B6 the module identifier. The bridge resolves its low 24 bits to a local slot. |
| `0x6D` | Extension to server | Multipart learned IR data, detailed below |
| `0x6F` | Server to extension | Send variable-length IR data, detailed below |
| `0x79` | Server to extension | `CBusHandler.RequestChecksum` requests the configuration checksum. No data field is assigned by this builder. |

In **17.3.12.11**, `LearnIR` +0x34 writes the Link command. Its Air device branch uses another transport. The first `SendActor` overload at `0x447464` compares the requested code with the previously sent code. When they match and an alternate code is nonzero, it sends the alternate and remembers that selection. Thus repeated requests can alternate codes. B0 is not assigned by this overload.

The second `SendActor` at `0x44761C` writes the four-byte identifier at the start of the supplied buffer, rounds its length up to a multiple of six, then sends six bytes per frame in B1–B6. B0 packs total frame count in the high nibble and zero-based index in the low nibble. A 13-byte buffer yields B0 values `30 31 32` (hex). The receiver checks the low nibble at `0x1200`.

For `0x6D`, the opening frame has B0–B2 zero and the module ID in B3–B6. Continuations start at B0 = 1 and carry six bytes in B1–B6. `CANReceived` checks the expected sequence before appending. The device ends the transfer with the next sequence, B1–B2 = `0x8000` and B3–B6 zero. The server tests the low 14 bits of B1–B2 for zero. See **7.5.6.6** at `0x30A4`, `0x30D0`, `0x3100` and **17.3.12.11** `CANReceived` +0x5C, +0x114 and +0x348.

### Configuration transfer

Across **10.0.9.24–17.3.12.11**, `SendConfig` allocates a 104-byte base record, appends IR user data and writes the total length at +0. The first seven bytes use command `0x18`. The frame counter advances after that frame, so the next commands are **`0x15`, `0x16`, `0x17`, `0x14`**, repeated. The final copy uses only the remaining length. Ignore trailing bytes outside the declared record. The sender waits 1000 ms after the opening frame and 10 ms after subsequent frames, with separate queue checks at 1024-byte intervals. The diagnostic gives an 8192-byte maximum. The **7.5.6.6** receiver checks the opening command and the low two sequence bits at `0x3490–0x34FA`.

| Record offset | Evidence in Gen1 17.3.12.11 `SendConfig` at `0x447A88` |
| --- | --- |
| +0x00 | Total length including header, written at +0x320–0x33C |
| +0x04, +0x08 | Two words copied from handler +0x30 and +0x34 |
| +0x0C | Optional object field, zero when absent |
| +0x10 | Eight module identifier slots, four bytes each. The same identifiers are used for input matching. |
| +0x50 | Bit i records the `Ext` flag of module i. `CControlObjectIRDevice.XmlDataSerialize` +0x68–0x78 names object field +0x320 |
| +0x54 | 16-bit marker `0xDEAD` |
| +0x56 | 16-bit count of distinct user records, initially zero |
| +0x68 | First user record |

### IR user records

All **20 Gen1 versions** contain `CIRdata.GetUserData`, `CIRdata.XmlSerialize` and `CBusLoxC485IHandler.AddUserData`. The serializer names the fields copied into the record. The **17.3.12.11** writer checks for a matching 16-bit code ID before appending. A repeated code updates the corresponding module mask. It declines an addition if the new configuration would exceed 8192 bytes.

| Offset within record | Field |
| --- | --- |
| +0, +2 | 16-bit module masks for output and input respectively, one bit per module |
| +4 | 16-bit code ID |
| +6, +8 | 16-bit period count N and index byte count M |
| +10, +11 | `CodeType` and `Repeats` |
| +12 | 32-bit packed word, `Frequency` combined with `Protocol` shifted left 24 |
| +16, +18 | 16-bit `TolPeriod` and `TolPulse` |
| +20 | N six-byte period entries, each three little-endian halfwords in the XML order `N`, `P`, `T` |
| +20 + 6N | M bytes from `Ix` |

Round **20 + 6N + M** up to the next multiple of four for the record stride. For example, two periods and five index bytes occupy 37 bytes before padding and 40 after. The properties copied at configuration +4 through +15 and the physical interpretation of `Ext` remain unconfirmed.

## IR timing in Loxone Config

All 14 Config executables from **10.0.9.24** through **17.3.12.11** contain the timing conversion and tolerance defaults. Starting with **12.0.2.24**, the diagnostic also prints the period and pulse in microseconds followed by the occurrence count. The six-byte entry below is distinct from the record header, where N counts entries.

| Entry offset | XML | Meaning |
| --- | --- | --- |
| +0 | `N` | Low 14 bits count carrier cycles in the burst. The high two bits carry flags. |
| +2 | `P` | Burst duration, including all counted cycles |
| +4 | `T` | Total period, including the burst |

Decode P and T independently. Bit 15 selects the tick length in each duration. Clear means 40 ns and set means 5120 ns. Config truncates to integer microseconds with `floor((raw & 0x7FFF) × tick_ns / 1000)`. For example, `0x8064` represents 512 µs.

**17.3.12.11** at `0x88DE76–0x88DF31` skips counts of two or fewer in the carrier estimate. It first calculates `cycle_us = floor(P_us / cycles)`. For a positive result the estimate is `floor(1000000 / cycle_us)` Hz. For N = 20, P = 13000 and T = 28000, the burst is 520 µs, the period is 1120 µs and the estimate is 38461 Hz.

When `(N & 0xC000) == 0x8000` and the count exceeds two, Config replaces T before estimating frequency. The helper at `0x88F100` scans from the start, skips small counts and stops at the first qualifying entry with that flag pattern. A qualifying entry at index zero seeds the result. Later candidates must match P within their pulse tolerance and have a longer decoded T. The helper returns the selected raw T or zero if none was selected. This explains the handling of an incomplete period. The capture routine below identifies all four flag combinations.

### Matching tolerances

`TolPeriod` at record +16 applies to T and `TolPulse` at +18 applies to P. Both use units of 1/10000. Config substitutes **400 (±4%)** and **1000 (±10%)** respectively when the XML values are zero. The matching window includes both endpoints and uses a half-width of `floor(reference_us × tolerance / 10000)`. For the example above the default ranges are 1076–1164 µs for T and 468–572 µs for P.

Default assignments occur at **10.0.9.24** `0x42B0C4` and `0x42B0D0`, **14.0.3.28** `0x559F0B` and `0x559F16`, and **17.3.12.11** `0x89026A` and `0x890277`. The latter builds the T/P pair at `0x88E056` and `0x88E064` and compares both windows at `0x88E18D–0x88E22C`. These are Config learning and matching rules. The record writer preserves the encoded halfwords.

[Config versions, executable hashes and file offsets](../csv/ConfigTimingEvidence.csv) · The 14 samples comprise 13 installers and the separate **14.4.9.25** executable. Blank cells indicate no matching reference. String references point to the address operand on x86 and the address-loading instruction on x64.

## Capture flags and the end of a learned code

**LoxIR 6.4.5.12** constructs the six-byte entries at `0x2210`. Bits 15–14 of N describe how the capture routine closed the entry. P and T have their own independent scale bits.

| N mask `0xC000` | Condition at capture | Evidence in 6.4.5.12 |
| --- | --- | --- |
| `0x0000` | First completed entry closed by a subsequent edge | `0x2458–0x2476` sees zero prior entries |
| `0x4000` | Subsequent entry closed by a new burst | The same branch sees a nonzero entry count |
| `0x8000` | Timeout ends the capture without a following burst | `0x08F2–0x08F6` passes 1 and `0x224A` sets bit 15 |
| `0xC000` | Capture buffer limit reached, including a coincident timeout | `0x226C–0x229C` forces both bits and ends capture at entry 460 |

The edge handler at `0x24B4` passes zero. With an active burst a gap of **at most 5000** timer ticks continues the cycle count. A larger gap closes the entry. The timeout path in capture mode `0x10` tests for more than 7,499,999 ticks since the start of the active burst (timer value at `0x200016DC`). With the 20 ns timer tick implied by the right shift before 40 ns encoding, the two boundaries are 100 µs and 150 ms. At `0x22BC` the firmware ORs in the cycle count. At `0x23CC` it submits the capture and then clears both counters. The buffer limit applies to the IR capture stage. It does not establish how many entries a Link transfer can deliver.

**LoxI485 7.5.6.6** reads the entry count at buffer +8 and iterates from +10 in six-byte steps (`0x5894–0x58BC`). `0x30D0` copies an entry unchanged into B1–B6. `0x3100` sends a separate terminator with N = `0x8000` and P = T = 0.

All **20 Gen1 builds, 10.0.9.24–17.3.12.11**, test the low 14 bits for zero in `CBusLoxC485IHandler.CANReceived`. See the [mask, copy and AddIRData offsets](../csv/Gen1AirIRPaths.csv). Thus `0x8014` is a timeout entry with 20 cycles and `0xC014` is a buffer-limit entry with 20 cycles. Both carry data. Only a zero count takes the end path. This explains why **Config 17.3.12.11** reconstructs T for the exact `0x8000` flag pattern and why a decoder must test the count separately.
