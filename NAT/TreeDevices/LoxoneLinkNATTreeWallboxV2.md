# WallboxTree_V2

## Large firmware updates

Gen1 **17.3.12.11** selects this path for product `0x8023` at hardware revision 2. All six sampled V2 applications from **17.1.9.2** through **17.3.12.3** initialize a large-update callback. In **17.3.12.3** the wrapper at `0x4AE68` reaches `0x5324C`. The package carries a [prerequisite stage](../LoxoneLinkNATTreeLargeUpdate.md#wallbox-prerequisite-stage) at **17.3.12.1** after the first image. See [0xEE transaction and payloads](../LoxoneLinkNATTreeLargeUpdate.md).

The startup copy and initializer installed a nonzero callback in each image. The wrapper reached the receiver for all nine `0xEE` operations in simulation. The [original Wallbox](LoxoneLinkNATTreeWallbox.md#large-firmware-updates) leaves the slot empty. See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee).

| Firmware | RAM slot | Wrapper | Receiver |
| --- | --- | --- | --- |
| 17.1.9.2 | `0x240001e0` | `0x61b60` | `0x6b3e0` |
| 17.3.9.14 | `0x240001d4` | `0x73fa8` | `0x7dc48` |
| 17.3.9.30 | `0x240001c0` | `0x47480` | `0x4fb08` |
| 17.3.11.6 | `0x24000460` | `0x496a8` | `0x51a2c` |
| 17.3.11.23 | `0x24000384` | `0x4a9c8` | `0x52dc4` |
| 17.3.12.3 | `0x24000384` | `0x4ae68` | `0x5324c` |

### Staging and execution

The [per-firmware traces](../../csv/TreeEEStageWallbox.csv) cover all six Wallbox V2 images. Offsets are relative to the extracted `WallboxTree_V2.upd`. The first two images use base `0x08040000` and the remaining four use `0x08020000`.

| Firmware | Stage callback | Execute callback | Reboot callback |
| --- | --- | --- | --- |
| **17.1.9.2** | `0x1A768` | `0x1A7BC` | `0x1A7D2` |
| **17.3.9.14** | `0x1CCDC` | `0x1CD5C` | `0x1CD74` |
| **17.3.9.30** | `0x1C0A0` | `0x1C120` | `0x1C138` |
| **17.3.11.6** | `0x1E270` | `0x1E2F0` | `0x1E308` |
| **17.3.11.23** | `0x1F57C` | `0x1F5FC` | `0x1F614` |
| **17.3.12.3** | `0x1F9F0` | `0x1FA70` | `0x1FA90` |

#### Stage one verified image

Operation `0D` carries only the 12-byte EE header. The receiver checks the active version, image count, current image index and verified flag. It stages an image requested for transfer (decision 3). An already-current image (decision 4) is counted earlier. Sending `0D` with decision 4 in the modeled state produced no reply.

The stage callback requires an active image handler and calls its fourth function pointer, at table offset `+0x0C`. The three image kinds have different handling.

| Kind | Package member | Work at stage |
| --- | --- | --- |
| 1 | `WallboxTree_V2.upd` | The application stage function returns success. The transfer path has already handled image data. |
| 2 | `QCA7006AQ_FW_*.nvm` | Invoke the QCA finalization routine for the selected firmware image |
| 3 | `QCA7006AQ_PIB_*.pib` | Invoke the same finalization routine with the PIB context |

In **17.3.12.3** the three tables start at `0x5BC14`, `0x5BC24` and `0x5BC34`. The application stage is `0x1F458`. Both QCA entries call `0x1F59E`, which delegates to `0x1478C`. The packages through **17.3.11.23** carry QCA v3.4 filenames. **17.3.12.3** carries v3.6 filenames.

On success, the device clears the active handler, marks the image staged, increments the completed count once and sends `0E` status 1. A repeat for the same staged image returns success without calling the handler again. A missing handler, failed finalization, wrong stage version or missing verification returns `0E` status 2. The failed stage does not increment the count.

#### Execute the offered set

Operation `0F` requires a 12-byte header, a nonempty offer, a matching version, image index `count − 1` and a completed count equal to the offer count. All six builds rejected a premature execute and an incorrect final index with `10` status 2.

- **17.1.9.2–17.3.11.23** use an application execute callback that accepts a non-null context. The common receiver then writes and reads back the target firmware version.
- **17.3.12.3** adds a deferred 32-byte application write. The receive path at `0x1F312` retains the leading bytes of the matching application block in RAM, filling unused bytes with `FF`. The read path at `0x1F3DC` accounts for the retained bytes. Execution at `0x1FA70` calls `0x1F47C`. If a block is pending, it compares the stored bytes with the retained bytes, skips an identical write and otherwise programs and compares again. A failed write or unequal readback returns `10` status 2 before the version is written. With no pending block it proceeds directly to the version step. The trace establishes the ordering. It does not establish the manufacturer's reason for deferring that block.

In **17.3.12.3**, `0x504F0` writes the target version and `0x50510` reads it back. In every build a failed version write or mismatched readback returned `10` status 2. Success produced `10` status 1 **before** entering the reboot callback. For the [prerequisite offer](../LoxoneLinkNATTreeLargeUpdate.md#wallbox-prerequisite-stage), the count is one and the target is **17.3.12.1**. Execution can therefore follow image zero. The full **17.3.12.3** offer ends at image two.

#### Reboot handoff

All six callbacks notify the charging subsystem and poll a busy flag in steps of 10 up to a counter value of 4000 before calling `0xBFC`. The wait can end early. **17.1.9.2–17.3.11.6** also issue a conditional call with arguments `0x4212, 1` when charging. That separate call is absent from this callback in **17.3.11.23** and **17.3.12.3**. Its precise external effect remains unconfirmed.

In **17.3.12.3**, the notification at `0x11B80` includes ISO 15118 and IEC 61851 stop-request paths. The common reboot code at `0xBFC` invokes a configured pre-reset callback and can wait again before the processor reset request at `0x770`. The 4000 counter alone does not give the time until a device reports its new version.

Offline receiver tests covered 14 cases per build and four additional deferred-write cases in **17.3.12.3**. The application stage ran directly. QCA finalization, flash programming, version storage, outgoing replies and reboot were modeled or intercepted. No physical charging session, flash persistence or post-reset activation was tested.

### Interrupted updates and power loss

In all [six application images](../../csv/TreeEERecoveryWallbox.csv), startup clears the EE receiver and active image context. The zero-fill loop at `0x434` covers both addresses in each build. Replaying `0D` and `0F` with an empty context produced `0E 02` and `10 02` respectively. Duplicate-stage success therefore depends on a live session. After restart the sender needs a fresh offer and image decisions. No saved chunk position was found in these paths.

| Firmware | Handling of a repeated package offer |
| --- | --- |
| **17.1.9.2, 17.3.9.14** | Clear the image context. The offer callback has no older-package test |
| **17.3.9.30, 17.3.11.6, 17.3.11.23** | Clear the context and reject a package version below the version read from branding. Equality passes this check |
| **17.3.12.3** | Same version check. A new offer also clears the pending application header flag before checking the version |

#### Which images need retransmission

All six builds decide independently for each valid image offer. The application check reads the running image header at `+0x300`, version word `+0x30C`. QCA firmware and PIB use separate metadata queries (selectors 0 and 1). If the available version is at least the offered image version, the handler returns 4 and the receiver counts that image without retransmission. A newer image or unavailable QCA metadata leads to transfer initialization, returning 3 on success or 2 on failure. A previous QCA stage acknowledgement alone cannot predict the next decision.

The package version is separate. In every build the branding callbacks use key `0x4210`. The write wrapper calls the storage routine and returns zero. The receiver then checks readback before acknowledging execute. The read wrapper supplies the branding version as a default. In **17.3.12.3** these wrappers are at `0x1FB08` and `0x1FB22`. A cut after programming but before readback or the reply can leave the sender uncertain. Check the reported version and the new image decisions after reconnecting.

For example, the **17.3.12.3** application header already says **17.3.12.3** while the [first offer](../LoxoneLinkNATTreeLargeUpdate.md#wallbox-prerequisite-stage) targets **17.3.12.1**. If that application starts and the device reports **17.3.12.1**, Gen1 **17.3.12.11** selects the full offer. The application can then return 4 while the two QCA images are checked separately.

#### Power loss around the application write

**17.1.9.2–17.3.11.23** have no deferred header step in execute. **17.3.12.3** retains 32 bytes at RAM `0x2400BD48` with a pending flag at `0x2400BD68`. The offset calculation at `0x1F468` subtracts the base read at `0x08000204` from `0x08020300`. With base `0x08020000` this selects image offset `+0x300`, including the `0xFEEDBEEF` marker and application version. Startup clears both the buffer and flag. A cut before execute loses the retained bytes even if other blocks reached flash. An old `0F` cannot reconstruct them. A cut after the deferred write can precede the package version update.

The CSV gives image-relative code offsets and absolute RAM addresses. Startup ranges and version decisions were traced statically. The empty-state replies were emulated. These application images do not establish bootloader selection, rollback, QCA persistence or the outcome of a power cut during erase or programming. No hardware power cuts were performed.

### Bootloader evidence and application selection

**All six packages contain an application linked below its staging address.** The [image and checksum traces](../../csv/TreeEEBootWallbox.csv) cover **17.1.9.2–17.3.12.3**. The other two members are QCA firmware and PIB data. Only **17.3.12.3** has the 16-byte `UPDX` trailer. None supplies the controller's initial flash region or an identified standalone controller bootloader.

| Application | Linked base | Reset vector | Staging base | Maximum application bytes |
| --- | --- | --- | --- | ---: |
| **17.1.9.2, 17.3.9.14** | `0x08040000` | `0x0804060F` | `0x08100000` | 786432 |
| **17.3.9.30, 17.3.11.6, 17.3.11.23, 17.3.12.3** | `0x08020000` | `0x0802060F` | `0x08100000` | 917504 |

In each image the reset vector points to Thumb code at application offset `+0x60E`. It sets the stack, calls `+0x630`, writes the linked base to the vector table register `VTOR` at `+0x61A` and branches to `+0x340` for startup. The destination used by the EE image handler is always `0x08100000`. The observed size limit equals the gap between the linked base and staging base. These addresses establish the application's expected execution mapping. They do not distinguish copying from remapping during boot.

The application reads a separate metadata block starting at `0x08000200`, outside every supplied application. In **17.3.12.3** the reader at `+0x4C250` copies the word at `0x08000204` into the RAM structure at `+8`. The deferred-write helper also reads that word directly. The application file's own byte offset `+0x204` belongs to its vector table and cannot supply that value.

#### What can be validated offline

The application carries a second integrity check inside the EE image. All six stored CRCs match the STM32 word-oriented CRC calculated over the bytes from `+0x308` through the declared end of the application, excluding the QCA members and any trailer. The per-version CSV records both values.

| Application offset | Little-endian word |
| --- | --- |
| `+0x300` | `0xFEEDBEEF` |
| `+0x304` | Stored CRC, outside the checked range |
| `+0x308` | Total application size in 32-bit words, including the vector table and header |
| `+0x30C` | Application version |
| `+0x310` | Product `0x8023` |

For **17.3.12.3**, `0x196E6` words give 416,664 bytes and the CRC is `0x4FD5C05B`. The deferred 32-byte write includes all five words. With the expected base, power loss before that write can leave the staged copy without its complete header even when the receiver has verified the data using RAM. In **17.1.9.2–17.3.11.23** the header travels with the application data, so its presence alone cannot confirm that the remaining bytes arrived.

A cut during staging and a cut during activation are different cases. The traced application writes to staging, leaving the linked application region outside that transfer. After reset the available code resumes at the application entry only if the earlier boot stage hands off successfully. The archive does not establish whether that stage checks the CRC, how it chooses between copies, whether it can resume an interrupted installation, or whether failed starts cause rollback. The package version at key `0x4210` and the prerequisite offer do not establish a boot-success flag or retry counter.

## Receive audit

The local switch extends to tag `0x47` in **17.3.11.6**, after the **17.3.9.30** sample ending at `0x46`. The `0x82` event reads the index at body byte 0 and the word at 3–6 with index zero in all six builds. The branch numbers below do not establish wire assignments for `0x10`, `0x12`, `0x9A`, `0xA9` or `0xD0`. The nested decoder, tag `0x45` and physical meanings of the last two tags still need separate evidence.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 17.1.9.2, 17.3.9.14, 17.3.9.30 | 10, 12, 80, 82, 9A, A9, D0 | 40–46 |
| 17.3.11.6, 17.3.11.23, 17.3.12.3 | 10, 12, 80, 82, 9A, A9, D0 | 40–47 |

## Firmware 17.3.12.3

Config 17.3.12.11 record 168 contains a separate application. Its callback table is at `0x57AF8`. The receive callback at `0xF516` delegates to `0x1E5F8`, which selects digital event `0x80`, analog event `0x82` and event `0xD0` among others. Like [WallboxTree](LoxoneLinkNATTreeWallbox.md) it tests the analog index against zero.

The [tagged configuration](../LoxoneLinkNATTreeConfiguration.md) callback at `0xF6AC` delegates first to `0x2970`, then processes a local switch.

| Tag | Local action |
| --- | --- |
| `0x40–0x42` | Three distinct word slots. In particular `0x41` has a handler here, unlike WallboxTree 17.3.10.8. |
| `0x43`, `0x44` | Convert nonzero values to true in two separate byte slots. |
| `0x45` | Length comparison at `0xF7DC`. No independent setting established. |
| `0x46` | Separate processing at `0xF7E4` including a low-byte conversion. |
| `0x47` | Separate processing at `0xF840` including a test for `0xFF`. |

The two applications ship together. This comparison does not date a migration between hardware revisions.

## Miniserver evidence

**14.0.3.28** through **17.1.7.27** show explicit power tags `0x40–0x42`. In **17.3.12.11** `LoadDeviceConfiguration` at `0xBB30E0` also writes `0x46` and conditionally `0x47` for hardware above version 1. `NeedAddChildIoToConfigData` (`0xBB1C1C`) filters V2-only I/O on older hardware.

| Tag | Server encoding in 17.3.12.11 |
| --- | --- |
| `0x40`, `0x41` | Maximum and minimum power respectively, four bytes each |
| `0x42` | Link-loss setting. Type 0 writes `0xFFFFFFFF`, type 1 writes zero and type 2 writes the configured value multiplied by 1000 and converted to an integer. |
| `0x46` | Phase count as a four-byte scalar |
| `0x47` | Validated EVSE identifier, variable length |

The presence of minimum power in a server record does not guarantee processing by the original Wallbox. Its `0x41` case exits. The explicit server writer does not name the two receiver Boolean slots `0x43` and `0x44`.

Server 17.3.12.11 · `CControlObjectTreeWallbox.LoadDeviceConfiguration` at `0xbb30e0`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

The common Wallbox settings in **14.0.3.28** use kW for the user-entered minimum and maximum. The link-loss menu maps 0 to keeping the last state, 1 to stopping and 2 to limiting charging to the configured value. For `0x42` the latter converts kW to W. **17.3.12.11** adds phase configuration 3283 and EVSE ID 3289 to the Tree class. Tag `0x46` selects the phase count. The variable identifier at `0x47` describes a public charging point (62695–62696). The [regional cutoff settings](LoxoneLinkNATTreeEnergyMeter.md#loxone-config) are sent to the meter.

Config **14.0.3.28** is the earliest sampled executable containing `CControlObjectTreeWallbox`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 14.0.3.28 | 1325 | 15313 | Loss of connection |
| 14.0.3.28 | 1330 | 15318 | Value |
| 17.3.12.11 | 3283 | 62683 | Phase configuration |
| 17.3.12.11 | 3289 | 62695 | EVSE ID |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

**17.3.12.3** explicitly identifies nonzero descriptor byte **+3 as a fragmented-message CRC failure**. The receive wrapper at `0xF516` calls `0x1E5F8`. The load at `0x1E602` and branch at `0x1E606` lead to `0x1E766` for any nonzero byte. The handler passes `MSCOM` and `FragmentedCrcFail` to the diagnostic routine at `0x15648` and leaves the switch. With +3 zero it accepts receive classes 0 and 1 at +2.

The literal pointers at file offsets `0x1E7A8` and `0x1E7AC` are `0x0807B7EC` and `0x0807B7F4`. Subtract the image base `0x08020000` to find the strings at `0x5B7EC` and `0x5B7F4`. The receive slot at `0x57B04` points to `0x0802F517` (Thumb wrapper).

### What reaches the callback

The dispatcher clears the six-byte descriptor at `sp+0x210` (`0x17A8–0x17AE`). The event starts at `sp+0x0C`. The ordinary path translates at `0x1866` and calls the wrapper indirectly at `0x1874`.

For `0xF0/0xF1`, the call at `0x17D0` enters `0x53A84`. The CRC comparison at `0x53B3C` returns **4** on mismatch (`0x53B40`) and **0** on completion (`0x53B4A`). The status goes to `sp+0x217`, outside the descriptor. The nonzero branch at `0x17E0` skips the translation and callback at `0x17F4` and `0x1802`.

Thus the diagnostic names the intended failure flag, while this dispatcher filters failures before delivery. No value other than zero was observed being assigned to +3 on these paths. There is no basis for encoding 4 at +3 or adding a byte to a Tree frame. See the [standalone comparison](../LoxoneLinkNATTreeConfiguration.md#fragment-crc-failure).
