

<!-- extension-header-audit -->
# DALI Extension (`0x0D`)

The older `LoxDALI` family uses the marker at `0x1C0`, reset vector `0x080012D1` and zero at `0x1D0`. Filtering on product `0x0D` misses all 13 builds.

**9.3.3.9 through 10.3.11.8** use a table ending at `0x6D`. In **9.3.3.9**, `0x64` at `0x129E` tests B1. Zero forwards the command and payload. Nonzero converts B0 to a Boolean and calls `0x6A50`. Commands `0x6C` and `0x6D` share a forwarding path at `0x12BA`.

**10.5.2.27** is the first sampled build with explicit `0x47` and `0x70` cases alongside `0x6C` and `0x6D`. All four forward the frame starting at the command byte (`0x1036`). The same four cases remain through **17.1.8.5**. In the latter, `0x64` tests B1 at `0x102A`. Zero selects mode 1 and rejoins the forwarding path via `0x112C`. Nonzero selects mode 0 and passes Boolean B0 to `0x50B8`. The Miniserver builders below distinguish the four operations.

The seven separate product `0x0D` images have firmware **12.4.1.14, 13.3.2.23, 14.2.6.5, 14.7.2.8, 15.3.12.9, 16.3.3.2 and 17.1.8.5**. Some numbers coincide. Use the reset vector and hash to distinguish the images. The offsets below belong only to `LoxDALI` and switch from table base to first device comparison in **10.5.2.27**.

| LoxDALI firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 9.3.3.9 | 10.0.9.24 | 0x1126 | 0x64 0x6C 0x6D |
| 10.2.1.22 | 10.2.3.26 | 0x111A | No change |
| 10.3.10.7 | 10.3.11.11 | 0x111E | No change |
| 10.3.11.8 | 10.3.11.25 | 0x1142 | No change |
| 10.5.2.27 | 10.5.3.31 | 0x1032 | Adds 0x47 0x70 |
| 11.0.5.7 | 11.1.9.3 | 0x1006 | No change |
| 12.3.12.15 | 13.0.7.26 | 0x1006 | No change |
| 13.3.2.23 | 14.0.3.28 | 0x100A | No change |
| 14.2.6.5 | 14.4.9.25 | 0x100A | No change |
| 14.7.2.8 | 15.1.8.5 | 0x100C | No change |
| 15.3.11.12 | 16.0.6.3 | 0x100C | No change |
| 16.3.3.2 | 17.1.6.30 | 0x100C | No change |
| 17.1.8.5 | 17.3.12.11 | 0x100C | No change |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)

## Miniserver command and payload history

The [Gen1 handler inventory](../csv/ExtensionServerHandlers.csv) covers all 20 local Miniserver images from **10.0.9.24 through 17.3.12.11**. Filter by `DALI` for the paired device firmware, function offsets and selected instructions. Introduction versions refer to the first observed builds in this sample. B0 follows the Link command. Multibyte Link fields are little-endian. Incoming commands are shown with the direction bit cleared.

### Server to extension

| First Gen1 sample | Paired DALI | Command | Payload |
| --- | --- | --- | --- |
| 10.0.9.24 | 9.3.3.9 | `0x64` | B1 = 0 for discovery, with search arguments in B2 and B3. B1 = 1 for monitor control, with enable in B0. |
| 10.0.9.24 | 9.3.3.9 | `0x6C` | B0 destination, B1–B2 arc power level. The normal level builder caps the value at 254. |
| 10.0.9.24 | 9.3.3.9 | `0x6D` | Change short address from B0 to B1. |
| 10.5.3.31 | 10.5.2.27 | `0x47` | RGBW output. B0 destination, B1–B2 fade word, B3 white, B4 blue, B5 green, B6 red. |
| 10.5.3.31 | 10.5.2.27 | `0x70` | Tunable white. B0 destination, B1–B2 fade word, B3 brightness and B4–B5 colour temperature. Read B6 only as part of the full packed value when the producer defines it. |

**10.0.9.24–10.3.11.27** use the `0x6C` template in `SetDevice`. The early `SendData` rejects destinations above `0x4F`. Short addresses occupy 0–63 and group g uses `0x40 + g` for g = 0–15. **17.3.12.11** additionally accepts `0xFF` in the broadcast path. The search and monitor distinction comes from `CBusHandler.SearchExtensionDevices` and `SetMonitor`. On **9.3.3.9**, the search routine reads B3 at `0x68EC`.

The address order is confirmed independently. `ChangeDaliAddresse` emits the last address argument first. On **9.3.3.9**, `0x695E–0x6966` passes B0 then B1 to `0x568C`. Its diagnostic at `0x56C0` prints those arguments as source then destination. Starting with **15.1.8.5**, the server also builds a separate gateway payload with the arguments in reverse order. Use the Link order above for the legacy frame.

### Composite output history

**10.5.3.31–14.4.9.25** construct the colour frames in `CBusLoxDaliHandler.SetAnalogOutValue`. In **11.0.4.29** the three command assignments are at +0x300, +0x484 and +0x59C for tunable white, RGBW and arc power respectively. **15.1.8.5** moves the builder to `CBusGateWayProtocolDali.GetCustomOutputData`. **16.0.6.3–17.3.12.11** use `GenerateDaliCmd`. The latter diagnostics explicitly label the colour components and distinguish address from group.

In **17.3.12.11**, the fade count occupies bits 0–11. The ordinary device path divides milliseconds by 100, retains the low 12 bits and sets bit 15. The packing helper at `0x3CD818` maps bits 30 and 29 of the upper source word to bits 15 and 14 respectively. Bit 14 set denotes whole seconds. With bit 14 clear the count is in tenths of a second. The server diagnostic divides by ten using integer division, so fractional seconds disappear in the display. For example, a two-second fade with bit 15 set and bit 14 clear has word `0x8014`, sent as `14 80`.

### Fragment transport

In **10.0.9.24–17.3.12.11** the extension handler routes fragment types `0x07` and `0x08` to `AddSearchData` with flags zero and one respectively. Type `0x28` carries the device log. **15.1.8.5** adds type `0x1B`. All seven sampled builds from that point use the same dispatch slots in `HandleFragmentedData` at +0xB4, +0xE0 and +0x100.

Inside `0x1B`, byte 0 is the inner payload length, byte 1 must equal 2 for DALI, byte 2 is the gateway input type and data starts at byte 3. This explains how the extended gateway events below reach the server. For inner `0x6F`, the handler maps state 5 to zero and other states to one for its local busy flag.

### Replies and gateway events

* **10.0.9.24–14.4.9.25** handle `0x6B` in the extension class. B3–B6 supply the device lookup value. **15.1.8.5–17.3.12.11** pass this to the DALI gateway, which tests B0 bit 0 for an error and uses B3–B6 as the reported address. The seven payload bytes follow the normalized command in the gateway buffer.
* The `0x6F` state handler reads B0–B3 as a 32-bit state. In **17.3.12.11** the gateway treats state 5 as idle internally while the diagnostic retains the reported state.
* **15.1.8.5–17.3.12.11** distinguish `0x6E` (seven monitor bytes), `0x72` (variable-length monitor data), `0x15` and `0x16` (search results with different flags), `0x17` (event), and `0x18` and `0x2E` (queue level) in the gateway input table. The event data begins with address, instance and a little-endian 16-bit event. These are gateway input types and can arrive through different transports.

The following status codes belong to the gateway input table. They should not be applied indiscriminately to raw Link command bytes.

| Gen1 firmware | Code | Interpretation |
| --- | --- | --- |
| 15.1.8.5–17.3.12.11 | `0x01–0x04` | No reply after address change, collision, occupied address, verification failure, respectively |
| 15.1.8.5–17.3.12.11 | `0x05–0x07` | Missing serial, no serial reply, serial request failed |
| 15.1.8.5–17.3.12.11 | `0x08–0x0B` | Bus short, offline, online, slave found |
| 15.1.8.5–17.3.12.11 | `0x0C`, `0x0F` | Parameter write and read failures |
| 17.3.12.11 | `0x10` | Frame timeout. The preceding **17.1.7.27** table still routes this case to default. |

In **17.3.12.11** the write-failure handler at +0x9AC uses parameter selectors 0–7 for system failure level, power-on level, minimum, maximum, fade time, fade rate, groups 0–7 and groups 8–15.

## Fade bit 15 in Config and the extension

For `0x47` and `0x70`, read B1–B2 as a little-endian word. **Bit 15 describes the time basis in Config.** The sampled DALI selectors discard it when selecting an ordinary fade code.

| Bit 15 | Config display for count 20 with bit 14 clear | Interpretation |
| --- | --- | --- |
| 0 | `2.0sec/100%` | Time for a full-scale change |
| 1 | `2.0sec` | Duration of the requested transition |

The shared `FadingTime=%.1fsec%s` formatter in all nine Config samples **14.0.3.28–17.3.12.11** masks the low 12 bits, applies bit 14 and selects the suffix from bit 15. See the sign test and conditional move at **14.0.3.28** `0x2A8405–0x2A841B` and the bit test and conditional move at **17.3.12.11** `0x427A5F–0x427A71`. The earlier five samples **10.0.9.24–13.0.7.26** lack this formatter signature. The DALI actor monitor in **17.3.12.11** (`0x1096564–0x1096617`) displays the destination and colour bytes without decoding B1–B2. The suffix therefore establishes the shared display convention only.

### Receiver comparison

Each offset below points to the low-12-bit extraction in the fade selector, in firmware order within each row. The original four `LoxDALI` builds **9.3.3.9–10.3.11.8** predate these composite commands.

| Family | Firmware | File offsets |
| --- | --- | --- |
| LoxDALI | 10.5.2.27, 11.0.5.7, 12.3.12.15 | `0x534A`, `0x539A`, `0x588A` |
| LoxDALI | 13.3.2.23, 14.2.6.5, 14.7.2.8 | `0x570A`, `0x5702`, `0x39FC` |
| LoxDALI | 15.3.11.12, 16.3.3.2, 17.1.8.5 | `0x3A00`, `0x3A00`, `0x3A30` |
| V2, product `0x0D` | 12.4.1.14, 13.3.2.23, 14.2.6.5, 14.7.2.8 | `0xCD22`, `0xC0D2`, `0xC0AC`, `0xA6D8` |
| V2, product `0x0D` | 15.3.12.9, 16.3.3.2, 17.1.8.5 | `0xB81C`, `0xB864`, `0xB87C` |

In **LoxDALI 17.1.8.5**, `0x3A2A` shifts left by 17 to test bit 14 through the sign flag. Bit 15 shifts out. The selector multiplies the count by ten if bit 14 is set. The inclusive upper bounds in tenths of a second for codes 0 through 14 are **5, 9, 12, 17, 24, 34, 48, 68, 96, 136, 193, 273, 386, 546, 772**. Larger values select code 15. Thus `0x0014` and `0x8014` both select code 4. No distance-dependent adjustment follows from bit 15 in this selector.

**V2 15.3.12.9, 16.3.3.2 and 17.1.8.5** have separate standard and extended paths. Both receive the low 12 bits and the high byte masked with `0x40`. On the standard path the bit-14 multiplier here is 100, versus 10 in the earlier V2 rows. Preserve the full word until special values have been checked. In **V2 17.1.8.5** the comparison at `0xB870` sends `0xFFFF` directly to `0xB95E`, returning `0xFF`. This is a whole-word sentinel. The downstream write paths are detailed below.

[Config versions, executable hashes and file offsets](../csv/ConfigTimingEvidence.csv) · The 14 samples comprise 13 installers and the separate **14.4.9.25** executable. Blank cells indicate no matching reference. String references point to the address operand on x86 and the address-loading instruction on x64.

## Effect on the queued DALI commands

**Changing only bit 15 leaves the ordinary fade setting unchanged.** This applies to the composite-output paths in the nine `LoxDALI` and seven V2 images listed above. Hold the destination, previous state, colour, bit 14 and count fixed. The receiver has no separate full-scale versus transition-duration selection at the fade write. A complete word of `0xFFFF` needs separate handling.

### Legacy queue

In **LoxDALI 17.1.8.5**, `0x5816–0x5828` tests bit 14 and extracts the low 12 bits for the duration calculation. The original word (`0x61EC`) and recalculated word (`0x5CAC`) converge at `0x5CAE`. The selector result is ORed with `0xA300` at `0x5CE6`. The following queue entry combines the destination shifted left nine places with `0x012E` at `0x5D10`. The split between `0x70` and the other colour path comes later at `0x5D28`.

For a direct fade with no override, both `14 00` and `14 80` give code 4. For short address 3 both queue **`A3 04` followed by `07 2E`** (load DTR0, then set fade time). This example shows DALI byte order. The incoming Link word is little-endian.

| Receiver | Firmware in order | Destination and `0x012E` instruction offsets |
| --- | --- | --- |
| LoxDALI | 10.5.2.27, 11.0.5.7, 12.3.12.15 | `0x5478`, `0x54C4`, `0x5A1A` |
| LoxDALI | 13.3.2.23, 14.2.6.5, 14.7.2.8 | `0x5A98`, `0x5A54`, `0x5DD0` |
| LoxDALI | 15.3.11.12, 16.3.3.2, 17.1.8.5 | `0x5DEA`, `0x5CDA`, `0x5D10` |
| V2 | 12.4.1.14, 13.3.2.23, 14.2.6.5, 14.7.2.8 | `0xCEE0`, `0xC31C`, `0xC3FC`, `0xC840` |

### V2 standard and extended paths

The three direct callers in each newer V2 image pass **zero** as the selector's second argument. This chooses the standard branch. Setting bit 15 does not enable the extended branch.

| V2 firmware | Selector | Direct calls | Return `0xFF` for `0xFFFF` | Fade writer |
| --- | --- | --- | --- | --- |
| 15.3.12.9 | `0xB808` | `0xC8D4`, `0xC932`, `0xC998` | `0xB8FE` | `0xC7F4` |
| 16.3.3.2 | `0xB850` | `0xC974`, `0xC9D2`, `0xCA38` | `0xB946` | `0xC894` |
| 17.1.8.5 | `0xB868` | `0xC9B8`, `0xCA16`, `0xCA8C` | `0xB95E` | `0xC8D8` |

In **V2 17.1.8.5**, the writer skips `0xFF` and suppresses a write when the cached code already matches (`0xC8D8–0xC8EE`). Otherwise the standard path queues `0xA300 + code` and command `0x2E` at `0xC934–0xC942`. A repeat with only bit 15 changed therefore need not generate another fade write.

For `0xFFFF`, the caller at `0xC94C` checks the full word before conversion. For a short address it retrieves the stored high nibble at `0xC9DE–0xC9EC`. The group path scans members. For broadcast the same caller requests code zero at `0xC9D4–0xC9D8`. The equivalent broadcast calls are `0xC8F4` in **15.3.12.9** and `0xC994` in **16.3.3.2**. Callers that pass `0xFFFF` directly to the selector instead receive `0xFF`. Consequently `0x7FFF` and `0xFFFF` are an exception to the ordinary bit-toggle rule.

These results describe the firmware queue. Actual light output and elapsed ramp time were not measured on a ballast.
