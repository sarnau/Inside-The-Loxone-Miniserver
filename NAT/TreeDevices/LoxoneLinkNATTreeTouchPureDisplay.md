# Touch Pure Display Tree

## Large firmware updates

The nine request cases appear in **17.1.6.18** through **17.3.12.2**. In **17.3.11.18** the receive handler is at ELF offset `0x22C78`, with ordinary and chunk reply builders at `0x229CC` and `0x22B1C`. Add 68 bytes for the file offsets in the [package table](../../csv/TreeEEPackages.csv). The display can skip current images and request individual missing fragments. See [0xEE transaction and payloads](../LoxoneLinkNATTreeLargeUpdate.md).

Both fragmented paths resolve through the ELF relocation for `LargeUpdateDevice_OnReceiveUpdatePacket`. All nine operations reached their expected cases in simulation. These offsets include the 68-byte prefix. The same **17.3.11.11** module occurs in two packages. See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee).

| Package | Module firmware | EE comparisons | Receiver |
| --- | --- | --- | --- |
| 17.1.6.26 | 17.1.6.18 | `0x1ea94 0x1f338` | `0x20318` |
| 17.1.7.19 | 17.1.7.19 | `0x1dbdc 0x1e480` | `0x1f3d8` |
| 17.1.7.27 | 17.1.7.27 | `0x1f4ac 0x1fd50` | `0x20d30` |
| 17.1.8.4 | 17.1.8.3 | `0x1f6ec 0x1ff90` | `0x20f70` |
| 17.2.8.10 | 17.2.8.10 | `0x1e570 0x1ee14` | `0x1fd6c` |
| 17.2.8.21 | 17.2.8.21 | `0x1f204 0x1faa8` | `0x20a00` |
| 17.2.8.26 | 17.2.8.26 | `0x1e6b8 0x1ef5c` | `0x1feb4` |
| 17.3.9.3 | 17.3.9.3 | `0x1e8d8 0x1f17c` | `0x200d4` |
| 17.3.9.28 | 17.3.9.24 | `0x1ec70 0x1f514` | `0x2046c` |
| 17.3.10.16 | 17.3.10.13 | `0x1f448 0x1fcec` | `0x20c44` |
| 17.3.11.5 | 17.3.10.28 | `0x1f900 0x201a4` | `0x210fc` |
| 17.3.11.9 | 17.3.11.6 | `0x1faf0 0x20394` | `0x212ec` |
| 17.3.11.11 | 17.3.11.11 | `0x214c8 0x21d6c` | `0x22cc4` |
| 17.3.11.12 | 17.3.11.11 | `0x214c8 0x21d6c` | `0x22cc4` |
| 17.3.11.23 | 17.3.11.18 | `0x214c0 0x21d64` | `0x22cbc` |
| 17.4.12.17 | 17.3.12.2 | `0x1ff50 0x2079c` | `0x21548` |

### Staging and execution

The [per-package traces](../../csv/TreeEEStageDisplay.csv) cover 16 packages and 15 distinct Tree modules from **17.1.6.18** through **17.3.12.2**. The Tree module and display OS have separate versions. Offsets in this section include the module's 68-byte prefix. OS offsets start at the expanded OS image.

**Stage (`0D`)** applies to one verified image. The request is the 12-byte EE header with the active version and current image index. The receiver requires an in-range index, an image requested for transfer (decision 3) and successful image verification. A successful stage sets the staged flag, increments the completed-image count once and sends `0E` with status 1. Repeating the same stage while that image is still current returns success without repeating the work. An already-current image (decision 4) advances during image information and needs no stage request.

**Execute (`0F`)** applies to the package. It requires a nonzero image count, the active version, the final zero-based image index and a completed count equal to the offered count. An accepted request runs `UpdateHandler_OnReceiveExecUpdate`, calls `LxDrvDeviceBranding_SetFwVersion(0, target)` and checks `LxDrvDeviceBranding_ReadFwVersion()` against the target. Only then does it send `10` with status 1 and call `UpdateHandler_Reboot`. This releases the image buffer if present and hands off to the OS `DoReboot` function. The acknowledgement precedes the reboot.

| Tree module | Unverified `0D` or wrong stage version | Premature `0F` or wrong final index |
| --- | --- | --- |
| **17.1.6.18, 17.1.7.19, 17.1.7.27, 17.1.8.3** | `0E` status 2 | `10` status 2 |
| **17.2.8.10–17.3.12.2** | Silent | Silent |

In both groups, failure **inside** an invoked stage or execute handler returns status 2. A failed version write or mismatching readback also returns `10` status 2 without requesting reboot. The table describes matched products and hardware revisions. It does not assign a reply to every malformed packet.

#### Which files change at each step

The behavior below was reproduced in every sampled module. In **17.3.11.18**, stage starts at `0x181D4`, execute at `0x184C8` and reboot at `0x18C0C`.

| Image | Stage `0D` | Execute `0F` |
| --- | --- | --- |
| Ordinary resource, tested with `/styles.json` | Rename `path.new` to `path` and record status 3 | Skip the completed entry |
| `/TouchPureDisplayTree.mo` and `/TouchPureDisplayApp.mo` | Leave the verified `.new` file in place and record status 2 | Rename to the final path and record status 3 |
| `/TouchPureDisplayOS.bin` | Record status 2. OS flash write and readback belong to image verification | Advance to status 3 without renaming a file |
| `/TouchPureDisplayWifi.bin` | Call `StageEspUpdate` before recording status 2 | Call `ExecEspUpdate`, then rename the Wi-Fi `.new` file and record status 3 |

The filename test matters. In **17.3.11.18** the deferred module list also includes `/TouchPureDisplayAir.mo`. It is not a general test for the `.mo` extension.

#### Persistent progress in /OtauStatus.bin

The file contains 68-byte records. The stage helper builds one record, while execute reads the list, skips status 3, requires status 2 for remaining work and writes the updated list after each completed entry. Status 1 in an entry fails the tested execution path. The OS recovery path treats 1 as pending. These are file states, separate from the EE reply status.

| Offset | Bytes | Content |
| ---: | ---: | --- |
| 0, 1 | 1 each | Image index and compression flag |
| 2–3 | 2 | Zero in the staged record |
| 4 | 4 | Individual image version |
| 8, 12 | 4 each | Expanded byte count and CRC |
| 16, 20 | 4 each | Stored byte count and CRC |
| 24–63 | 40 | Image path |
| 64 | 1 | Status |
| 65–67 | 3 | Zero in the staged record |

**Failure ordering matters.** A resource rename can succeed before the status write fails. For Wi-Fi, the ESP execution call can succeed before the rename fails. An execution failure therefore does not establish that every prior change was undone. In **17.3.11.18** the entry helper is at `0x15894` and the file writer at `0x1579C`. Detailed stage and execution error messages first appear in the sampled **17.3.11.11** Tree module.

#### OS handoff and recovery

- **OS 17.1.6.26–17.4.12.14** uses a separate 1024-byte transfer to the ESP from `/TouchPureDisplayWifi.bin.new`. `StageEspUpdate` starts the transfer, sends blocks, checks the byte count and ends the transfer. `ExecEspUpdate` separately requests activation. These blocks are internal to the display. Tree still carries at most 64 data bytes per `07`.
- **OS 17.1.7.19** adds retry loops with 500 ms waits to the sampled ESP stage and execute paths. **OS 17.1.8.4** adds explicit fallback paths for toggling ESP `CHIP_PU` and requesting a PMIC reset if the system remains running. The CSV's `PowerFallback` marks this code. The last sampled package **17.4.12.17** combines Tree module **17.3.12.2** with OS **17.4.12.14**.
- Recovery diagnostics are present throughout the OS sample. In **OS 17.3.11.23**, the branch at `0x5FE90` checks the OS record. Status 2 enters staged completion. Status 1 requires the expected version to match the running OS. A pending mismatch, missing OS entry or other status returns to normal boot. Successful recovery can request another reboot. This is a separate startup path from receipt of `0F`.

The offline checks ran 30 handler cases and 12 receiver cases per package. They modeled file operations, status persistence, ESP calls, version storage and the reboot handoff. The staging and reboot paths in the OS were traced statically. The tests did not power-cycle a display or establish persistence after power loss.

### Interrupted updates and power loss

The display has two ways to recover. The OS can finish staged work during startup, before another Tree offer. If the Miniserver offers the package again, the Tree module checks individual files. Neither path restores a partially received `07` stream at its last byte. The [recovery traces](../../csv/TreeEERecoveryDisplay.csv) cover all 16 packages, **17.1.6.26–17.4.12.17**, with 15 distinct OS images and 15 distinct Tree modules.

#### What startup can finish

In **OS 17.1.6.26–17.4.12.14**, startup reads `/OtauStatus.bin` as a nonempty sequence of whole 68-byte records. A missing file, invalid length, failed read or missing `/TouchPureDisplayOS.bin` record leaves startup on the normal boot path. The OS entry controls whether the other staged entries run.

| OS record | Result |
| --- | --- |
| 1, pending, running OS version differs | Continue normal boot without executing staged entries |
| 1, pending, running OS version matches | Process other status-2 entries. With none, leave the OS pending and continue boot |
| 2, staged | Process staged entries without the pending-version test. The OS itself counts as work even if it is the only entry |
| 3, completed, or other value | Continue normal boot |

The loop skips pending and completed entries. For a staged module or resource it checks the expanded data against the length and CRC at +8 and +12. If `path.new` opens, the CRC must match and the rename must succeed. If it cannot open `path.new`, it checks the final file instead. This handles a cut **after rename but before recording completion**. A bad CRC in an available `.new` file takes the error path without trying the final file.

Each successful non-OS entry gets a status-3 write attempt immediately. A failure allows later entries to run but prevents the final OS completion and recovery reboot. With work counted and no recorded error, startup requests status 3 for the OS last and calls `DoReboot`. In **OS 17.3.11.23**, `0x5F2A0` finds a record by path, seeks back, writes 68 bytes and checks the flush. The callers at `0x600F0` and `0x5FEE4` do not test a return value. A reboot alone cannot confirm that those writes survived.

**Wi-Fi has a separate recovery path.** A matching ESP version advances the record without a transfer or rename. A different version requires a valid Wi-Fi `.new` file, `StageEspUpdate` and `ExecEspUpdate`. After both succeed the OS calls rename but ignores its result and advances the record even on rename failure. A failed version query, CRC check or ESP operation counts as an error. **OS 17.1.6.26** makes one query in the staged Wi-Fi branch. **17.1.7.19–17.4.12.14** reuse a known version and try up to three queries there if it is unknown. These counts exclude earlier startup queries.

#### What a fresh Tree offer can reuse

With an empty receiver state, replaying `0D` or `0F` gave status 2 in **Tree 17.1.6.18–17.1.8.3** and no response in **17.2.8.10–17.3.12.2**. Offer the package and image information again. In every sampled module the image check made these decisions with matching image metadata.

| State at the next offer | Decision |
| --- | --- |
| Final module file matches expanded size and CRC, status still 2 | Update the record to 3 and return 4, skipping transfer |
| Final module file has the wrong length, valid `.new` and status 2 | Return 4 and preserve the staged file for execution |
| Same case with short or corrupt `.new`, or status 1 | Open the temporary file with `wb` and return 3 for a fresh transfer |
| Staged Wi-Fi file passes size and CRC | Return 4 if the ESP version also matches, otherwise restart transfer with 3 |

The CSV records 19 startup cases, seven image checks and two empty-state requests per package. Startup columns list calls in order. `C` checks CRC, `R` renames, `Q` queries the ESP, `S` stages it, `E` executes it, digits identify record write attempts (OS is 0), and `B` requests reboot. Blank means none of those calls. `mixed` uses a bad file followed by a good one. `Offer_` columns start with the decision, followed by `C` for CRC, `W` for opening for overwrite or `U` for a status update. The offline runs used synthetic records and modeled file, CRC and ESP services. They start at the OS status test or Tree handler. They cannot establish which OS boots after an interrupted flash write or guarantee power-loss durability.

### Bootloader evidence and OS slot selection

**The updater preserves a valid alternative when one exists. Which copy the bootloader starts remains unknown.** The [16 package traces](../../csv/TreeEEBootDisplay.csv) cover Tree **17.1.6.18–17.3.12.2** and OS offers **17.1.6.26–17.4.12.14**. The reset entry in the CSV belongs to the expanded OS. Execution of its startup recovery code already assumes that an earlier stage has loaded an OS.

#### How the Tree receiver chooses a destination

The Tree module reads 448 bytes at offset `+0x40` in each of two 2 MiB flash slots. Slot 1 starts at `0x020000` and slot 2 at `0x220000`. Relative to the image start, `+0x40` contains `0xFEEDBEEF`, `+0x44` the version and `+0x4C` the byte count. The slot check tests the magic, accepts lengths from 4096 through 2097152 inclusive, reads the image and checks its signature. A readable version word alone does not establish validity.

The following decisions were the same in all sampled Tree modules. They occur during image information, before the OS write and before `0D` or `0F`.

| Slot checks and offer | Result |
| --- | --- |
| Either valid slot matches both offered version and expanded byte count | Decision 4. Reuse the image without erasing either slot |
| Neither valid | Decision 3. Erase in slot 1 |
| Only one valid, no match | Decision 3. Erase in the other slot |
| Both valid, no match | Decision 3. Erase in the lower-version slot, choosing slot 2 on a tie |

The erase length is the offered expanded size rounded up to 4096 bytes. An interrupted write can therefore leave the other valid image available. At the next offer a failed validity check makes the incomplete copy a replacement candidate. A fully written, valid copy can be reused even if power failed before execution. Reuse says nothing about which copy is running. A matching version with a different length fails the reuse test.

The OS also contains a separate file updater for `/TouchPureDisplayOS.bin`. In **OS 17.3.11.23**, the call at `0x61BE8` enters `0x63080`, checks both slots at `0x626B4` and selects a destination after `0x631B4`. It skips the write if a valid slot has an equal or newer version. The Tree image check in **17.3.11.18** at `0x15D44` uses the exact version and length comparison above. Neither destination choice establishes a boot preference.

**Package 17.3.11.5 is an exception to version agreement.** Its OS offer says **17.3.11.5**, while `+0x44` in the expanded 1,027,008-byte image says **17.3.11.4**. All other sampled OS offers agree with their headers. In this image `0x609CC` loads the running header address and `0x60DEC–0x60E14` compares its version with the pending record. If the record still says **17.3.11.5**, that comparison takes the normal-boot path. The status-2 path has no such equality test. This mismatch alone does not demonstrate rollback.

#### Is a bootloader supplied?

| Tree module | Evidence in the OS verification handler |
| --- | --- |
| **17.1.6.18** | No corresponding embedded-loader branch or `/BootloaderVersion.bin` writer found in the Tree handler. OS **17.1.6.26** already has a separate bootloader writer |
| **17.1.7.19–17.3.11.18** | A nonzero OS word at `+0x60` identifies an optional payload offset. The handler checks for `RKSS` there. The successful loader path writes the OS header version from `+0x44` to `/BootloaderVersion.bin` |
| **17.3.12.2** in package **17.4.12.17** | Additional offset and size checks include 4096-byte alignment, at least 4096 payload bytes and a rounded erase length at most `0x1C000` |

In every expanded OS the word at `+0x60` is zero and the declared size equals the full image length. The `RKSS` string in the OS is a comparison literal. No package has a separate bootloader member or trailing payload. The version file records the update path's version value and cannot independently identify the factory loader. No matching standalone loader was identified in the archived updates.

The CSV records 15 offline cases per package using the Tree image check with modeled flash, status writes and slot validity results. `Vx_y` gives slot 1 and 2 test values. Zero means invalid, 11 matches the offer, and 12 represents version 11 with a different size. Other numbers are valid synthetic versions. The first digit of each result is the image decision, `A` or `B` indicates an erase request in slot 1 or 2, and `U` indicates a status update. The cases test selection after validation. They do not execute the bootloader. Reset-time validation, tie-breaking, retry limits, automatic fallback after a failed start and behavior with two invalid copies remain unconfirmed.

## Receive audit

All [16 package tables](../../csv/TreeDisplaySubtypes.csv) use protocol type 6 at byte 1 of the buffer passed to `TouchDisplayProtocol_RxHandler`. Byte 0 supplies the length, byte 2 selects the subtype and the body starts at 3. These are inner selectors. The EE updater has its own command numbering.

| Inner selector | Meaning | First sampled Tree module |
| --- | --- | --- |
| `0x30`, `0x33` | Text event and text command | 17.1.6.18 |
| `0x34`, `0x35` | Binary event and binary command | 17.1.6.18 |
| `0x31`, `0x32`, `0x38` | Generic byte data, acknowledgement and negative acknowledgement | 17.1.6.18 |
| `0x36`, `0x37`, `0x39` | Fetch response data, acknowledgement and negative acknowledgement | 17.1.6.18 |
| `0x3A`, `0x3B`, `0x3C` | Large event data, acknowledgement and negative acknowledgement | 17.1.7.19 |

The names come from the **17.2.8.21** diagnostic build. Its fetch and large-event data paths log sequence at byte 3 and fragment number at 4. In all sampled modules each three-way transfer maps to internal operations `0xC2`, `0xC3` and `0xC5` respectively. The switch ends at `0x39` in **17.1.6.18** and at `0x3C` from **17.1.7.19** through **17.3.12.2**. The first module already has the text and binary cases. The event-specific body schemas and full channel map remain open. `TouchDisplayProtocol_ConfigDataReceived` alone does not decode the tagged settings.

## Firmware 17.3.11.18

Config 17.3.12.11 record 193 bundles this module as `TouchPureDisplayTree.mo` in package 17.3.11.23. Addresses below are ELF symbol values. The extracted member has a 68-byte prefix.

| Device to server | Construction |
| --- | --- |
| `0x80` | `CanGroup_SendDigitalPacketToMaster` at `0x1E4AC` clears the eight-byte data block and writes the digital word at offset 4. |
| `0x81` | `CanGroup_SendAnalogPacketToMaster` at `0x1E5C8` checks the enabled input, sets the index at byte 1, merges the low four scale bits into the flags at 2–3 and writes the value at 4–7. |

`LxConfig_StoreConfigDataFromPacket` at `0x39480` checks the [tagged header](../LoxoneLinkNATTreeConfiguration.md) and a big-endian length of 5–512 bytes. The module has separate accessors for the alive timeout, blink position, hop count and NAT index. The [server writer](#miniserver-evidence) identifies several display tags. The channel names remain unresolved. The fixed Touch Pure offsets are not established for this module.

## Miniserver evidence

**17.1.6.30–17.1.7.27** write the interval at `0x41`, screen saver at `0x42` and timeout at `0x43`. In **17.3.12.11** the common display writer at `0xA07E74` keeps `0x41` but drops those two explicit writes. Tag `0x44` is 1 when acoustic feedback is zero and 0 otherwise. `0x45` is Wi-Fi enabled. The low byte of `0x4F` carries the project date format. New keys include variable-length `0x52` and four-byte `0x53` with value 2. The display handler conditionally loads further settings. These are server version numbers, distinct from module firmware 17.3.11.18.

Server 17.3.12.11 · `CControlObjectTreeTouchDisplay.LoadDeviceConfiguration` at `0xa14ba0`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.1.6.30–17.1.7.27** use property 1075 for the interval. **17.3.12.11** switches to 3233 while retaining resource 28299 and tag `0x41`. The interval applies to temperature, humidity and CO₂ in seconds. Zero selects automatic reporting. The audible acknowledgement setting 1361 now appears in this class and the writer inverts it for `0x44`.

Config **17.1.6.30** is the earliest sampled executable containing `CControlObjectTreeTouchDisplay`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 17.1.6.30 | 1075 | 28299 | Send interval |
| 17.1.6.30 | 3249 | 28311 | Enable Wi-Fi |
| 17.3.12.11 | 3233 | 28299 | Send interval |
| 17.3.12.11 | 1361 | 15840 | Audible acknowledgement |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive queue classification

In **17.3.11.18** the dispatch paths at `0x1EF90` and `0x1F068` compare the upper bits against `0x20` with mask `0xE0`. This matches the [receive queue test](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) in WDLight **17.3.9.29**. The application checks the descriptor separately, as shown below.

## Fragment CRC failure

**17.1.7.27** directly identifies a nonzero byte +3 in the second callback argument as `[TouchDisplay]: FragmentedCrcFail`. The load at `0xDF4C` and test at `0xDF58` branch at `0xDF68` to `0xDFF4`. The instructions at `0xDFF8–0xE004` resolve the string at ELF offset `0x4602C` and call the logger. The other three sampled modules return silently for the same condition. The diagnostic disappears in **17.3.11.18** while the check remains.

| Config | Module firmware | Load +3 | Nonzero path | CRC mismatch returns 4 | Skip callback | Reassembled callback |
|---|---|---|---|---|---|---|
| 17.1.6.30 | 17.1.6.18 | `0xDBAC` | `0xDC2C` return | `0x1D1BC` | `0x1F714` | `0x1F74C` |
| 17.1.7.19 | 17.1.7.19 | `0xDBF8` | `0xDC08` return | `0x1C304` | `0x1E85C` | `0x1E894` |
| 17.1.7.27 | 17.1.7.27 | `0xDF4C` | `0xDFF4` log and return | `0x1DBD4` | `0x2012C` | `0x20164` |
| 17.3.12.11 | 17.3.11.18 | `0xF5E4` | `0xF600` return | `0x1FB38` | `0x22140` | `0x22178` |

The offsets are relative to the embedded ELF. In all four modules `FrgCan_GatherFragments` returns 4 on a CRC mismatch. `TreeDeviceFamily_Main` bypasses the callback on any nonzero return. The log describes what the receiver would do if supplied with a set flag. The standard path does not forward that return code in +3.

With +3 clear, the handler reads +2 independently. Class 1 reaches the `0x9A` test at `0xDC40`, `0xDC68`, `0xDFD8` and `0xF670` respectively. See also [Wallbox V2](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata) for the independently named failure path.
