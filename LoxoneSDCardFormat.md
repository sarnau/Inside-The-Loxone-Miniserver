# Loxone SD Card Format

## Why read this?

Use a full, read-only card image to inspect the firmware slots, filesystem metadata and allocation state. FTP exposes a server-controlled view of files and can be disabled. It cannot preserve the partition layout or transaction history. See [FTP availability by firmware](LoxoneMiniserverNetworking.md#server-modes-and-upgrades).

## Intro

The two generations in the archive have different disk layouts. The Gen1 example uses a FAT32 volume containing `LOXONE1.FS`. The Gen2 **10.3.11.21** example uses GPT with separate firmware and user partitions. The following comparisons use 512-byte logical sectors. An LBA is an absolute sector number on the logical disk. All end positions below are exclusive unless stated otherwise.

| Evidence | Coverage |
| --- | --- |
| [Gen1 filesystem and SD driver](csv/FilesystemServer.csv) | 21 expanded firmware binaries, **10.0.9.24 – 17.3.12.11**, including **10.3.11.21** recovered from an update on the archived Gen2 card. Hex offsets refer to function entries or instructions in the corresponding Gen1 binary. |
| [Gen1 image headers](csv/SDGen1Headers.csv) | The same 21 builds. Sizes, padding, checksum comparison and remaining space in each 8 MiB slot. |
| [Gen1 boot order](csv/Gen1BootOrder.csv) | One AT25 loader, build `6011021` (**6.1.10.21**), tested against the archived card and 12 synthetic cases. |
| [Gen1 decoder](csv/Gen1BootDecode.csv) and [slot maintenance](csv/Gen1BootSlots.csv) | All 21 application versions from **10.0.9.24 through 17.3.12.11**. Application offsets are relative to the expanded binary. |
| [Gen1 formatting](csv/Gen1ConfigSlots.csv) and [standalone formatter](csv/Gen1FormatTrace.csv) | 14 Config versions (**10.0.9.24–17.3.12.11**) and 13 LoxoneFormat executables (**11.0.4.29–17.3.12.11**). Both tables use executable file offsets. |
| [Config and format utilities](csv/SDConfig.csv) | All 14 Config executables contain `LOXONE_SD` and `LOXONE1.FS`. The 13 format utilities examined from **11.0.4.29 through 17.3.12.11** contain `LOXONE-SD2` and `LXUSER`. Columns show first byte matches in the respective binaries. A label alone cannot establish geometry. |
| [Gen2 sector survey](csv/SDGen2.csv) | 19 expanded images, **10.3.11.21 – 17.4.12.22**, including the Test package. Counts require all three FSInfo signatures or an LXF type prefix and matching sector CRC at 512-byte boundaries. |
| [Gen2 partition 2](csv/Gen2Partition2.csv) | 19 package inventories and image extents projected onto the **10.3.11.21** card layout. |
| [Gen2 reader tests](csv/Gen2ReadTests.csv) | 96 simulated reads covering RK Boot **1.32** and **1.33**, both address modes and all three starting sectors. |

Two full disk examples were examined. The version tables describe code and image contents. They do not imply that a physical card was available for every version.

## Miniserver 2 firmware images

The [18-image index](csv/Gen2FirmwareLayout.csv) covers **10.3.11.21–17.3.12.11**. It records update lengths, image sizes, timestamps and hashes. The FAT32 and `LOXONE1.FS` layout below describes Gen1. On the archived Gen2 disk, the firmware copies occupy a separate partition.

### Locating the Gen2 image

Offsets in this table start at the first record of the Miniserver 2 update, even when it is embedded inside a Config installer. All multibyte integers are little-endian.

| Offset | Size | Meaning across all 18 packages |
| --- | --- | --- |
| `0x00` | 4 | File record marker `0x9181A2B3` |
| `0x04` | 4 | Stored length N of the complete LZMA file, including its 13-byte header |
| `0x08` | 4 | Zero, indicating no additional record-level compression |
| `0x0C` | 38 | NUL-terminated path `/temp/update/NNNNNNNN_Miniserver2.bin` with the eight-digit build number |
| `0x32` | 1 | LZMA-Alone properties byte `0x5D` |
| `0x33` | 4 | Dictionary size `0x01000000` (16 MiB) |
| `0x37` | 8 | Expanded image size S |
| `0x3F` | variable | Compressed stream |

Pass the N bytes beginning at `0x32` to an LZMA-Alone reader. The next update record starts at `align4(0x32 + N)`. In **17.3.12.11**, N is 60,271,441, S is 62,588,416 and the next record begins at `0x0397AB84`. The remainder of the update includes independent extension and resource files. The [Air Base inventory](csv/Gen2AirBaseEvidence.csv) identifies the receiver in each package.

### Inside the expanded image

| Image offset | Size | Observation |
| --- | --- | --- |
| `+0x00` | 4 | `0xFEEDFEED` |
| `+0x04` | 4 | Decimal build number matching the filename in every sample |
| `+0x08` | 4 | Consistent with Unix seconds. The UTC month and day match the build number in the original 18 samples. The additional **17.3.11.11** build crosses midnight UTC. The event that set this time is unknown. |
| `+0x0C` | 4 | Constant `0x00043201`. Its meaning is unconfirmed. |

For **10.3.11.21**, the time converts to `2019-11-21T15:30:05Z`. For **17.3.12.11**, it converts to `2026-12-11T11:08:25Z`. Every expanded length is a multiple of 512 bytes. These observations identify the first four words only. Neither `+0x10` nor the next sector is a verified executable boundary.

On the archived **10.3.11.21** disk, partition `05.DOS_FAT` in the DMG listing contains three matching 36,065,792-byte copies at partition-relative offsets `0`, `0x08000000` and `0x10000000`. The 128 MiB spacing agrees with the [partition-size calculation](#loxoneformatexe-and-the-three-gen2-copies) in **11.0.4.29–17.3.12.11**. The archive has no formatter for **10.3.11.21** to establish how this particular disk was made. The Gen2 update from the separate `LXUSER` volume expands to the same SHA-256 digest as each copy.

### Gen2 partition 2 selection, updates and repair

**The verified write order during formatting is 0 → 1 → 2. The boot order remains unknown.** Copy numbers identify increasing disk addresses. The [PreBoot choice between two flash copies](#board-flash-and-preboot-131) concerns RK Boot itself. The [Gen1 fallback to slot A](#gen1-boot-order-and-fallback) concerns a different loader and disk layout.

| Operation | Verified behavior | Limits of the evidence |
| --- | --- | --- |
| Card creation, **11.0.4.29–17.3.12.11** | All 13 [standalone formatters](#loxoneformatexe-and-the-three-gen2-copies) write one image at offsets 0, one third and two thirds of partition 2. A failed write stops the sequence. | This establishes the Windows formatter's order only. |
| Startup, RK Boot **1.32** and **1.33** | The [sector reader](#gen2-reader-error-handling) takes a start sector from its caller and reports success or failure. | The first payload chosen, version comparison, tie breaker and response to a rejected image are unresolved. |
| Return from `+0x840`, RK Boot **1.32** and **1.33** | Both callers [request a global software reset](#rk-boot-startup-and-reset) on a normal return, without testing the return value. | The archive does not show whether an image failure causes a return or which copy a subsequent boot would try. |
| Server update, **10.3.11.21–17.4.12.22** | Each package supplies one server image. The **10.3.11.21** card holds three exact copies of the expanded update. | The archive does not show which copy a running server replaces first, how many it writes or when it commits a new build. |
| Repair, same 19 releases | The only complete Gen2 disk has three matching headers and payloads. The visible reader issues no repair writes. | Automatic repair remains unconfirmed. There is no observed source selection, retry limit or rollback sequence. |

#### What the three copies contain

The [version table](csv/Gen2Partition2.csv) covers 4,365 records across 19 packages, including the **17.4.12.22** Test package. Each contains one `/temp/update/NNNNNNNN_Miniserver2.bin`. Each expanded image has exactly one sector-aligned `0xFEEDFEED` marker, at offset zero. The [extended bootloader inventory](csv/Gen2Bootloaders.csv) includes 14 additional intermediate packages and dates the removal to **17.3.11.11**. A package version alone cannot identify the installed RK Boot version.

For copy `k` on the sampled card, the inclusive final LBA is `0x8800 + k × 0x40000 + ImageSectors − 1`. The table applies that geometry to every release. Only the **10.3.11.21** row is a disk observation. For example, **17.3.12.11** would occupy 122,243 sectors per copy and **17.4.12.22** would occupy 122,627. The unused count measures space beyond the image in each region, regardless of earlier contents.

On **10.3.11.21**, all 70,441 sectors in each copy match the expanded package, including every byte in the first and last sectors. Of the 191,703 remaining sectors per region, copies 1 and 2 have only zeros. Copy 0 has exactly 3,042 nonzero sectors, all [CRC-valid LXF records](#does-gen2-use-the-residual-lxf-filesystem). This accounts for every sector of partition 2. No separate nonzero active-copy flag, retry counter or repair log was found in the unused space. Identical images could result from the initial format alone.

To distinguish boot policies, a trace would need to associate the three build numbers with the first **payload** read and the next payload read after a failure. Reading headers in ascending order alone cannot establish priority. A before-and-after image or write trace spanning an update and the following boot would distinguish update writes from later repairs.

### Gen2 bootloader and firmware selection

The bootloader and the server application have independent versions. The flash dump establishes which boot code was installed on the sampled board. An update package establishes which boot code was distributed. The [per-release bootloader inventory](csv/Gen2Bootloaders.csv) covers 33 builds, including the 18 in the [firmware layout index](csv/Gen2FirmwareLayout.csv), [14 intermediate packages](csv/Gen2FlasherTransition.csv) and the **17.4.12.22** Test package.

| Source | Boot components | Evidence |
| --- | --- | --- |
| 512 KiB board dump `miniserver_v2.BIN` | RK PreBoot **1.31** and RK Boot **1.32** | Both headers carry build **10.3.9.11**. Two resident copies of RK Boot match byte for byte. |
| 28 packages from **10.3.11.21** through **17.3.11.10** | RK Flasher **1.51** carrying RK Boot **1.33** | All 28 expanded flasher files are identical. Both headers carry build **10.3.10.30**. |
| **17.3.11.11**, **17.3.11.12**, **17.3.11.23**, **17.3.12.11**, **17.4.12.22** | No matching flasher record found | These packages do not establish which bootloader a previously updated board runs. |

#### RK Flasher removal in 17.3.11.11

**[17.3.11.10](https://updatefiles.loxone.com/bin/17031110_8F6AB916DF16FC7733441B8EAE503565.upd) is the last verified Gen2 package with RK Flasher 1.51. The next build, [17.3.11.11](https://updatefiles.loxone.com/bin/17031111_8F6AB916DF16FC7733441B8EAE503565.upd), omits it.** This dates the package change by build number. It does not date deployment to a particular Miniserver.

| Gen2 build | Total records | Under `/update/` | RK Flasher 1.51 | `/sys/firewall.json` |
| --- | ---: | ---: | --- | --- |
| 17.3.11.5 | 292 | 209 | Present | Absent |
| 17.3.11.10 | 292 | 209 | Present | Absent |
| 17.3.11.11 | 292 | 208 | Absent | Present |
| 17.3.11.12 | 292 | 208 | Absent | Present |
| 17.3.11.23 | 292 | 208 | Absent | Present |

The [intermediate inventory](csv/Gen2FlasherTransition.csv) records the source URL, package SHA-256, record counts and expanded server header time for each of 14 downloads. Each record walk consumed the entire file. Each expanded `Miniserver2.bin` identified the same build as its filename and package path. Interpreted as Unix seconds, the **17.3.11.11** header time is **2026-11-12 00:26:44 UTC**. The build identifier is independent of the UTC day. The [Config changelog](https://www.loxone.com/enen/support/changelog-config/) lists **17.3.11.10** and **17.3.11.12**. The intervening Gen2 package is direct evidence even without a separate Config release note.

##### Update manifest and payload comparison

**17.3.11.11 drops RK Flasher from both the update manifest and the package.** In **17.3.11.10**, line 149 of `/sys/UpdateInfo.xml` lists project `3FF18A1F48036E19301A257E2E3B6C3501032A383CB0660456D14F6B44670B84` with `MinVersion="10031030"` and `enc="1"`. Its name matches the update filename after removing the server build prefix and extension. The minimum version matches the **10.3.10.30** build in RK Flasher **1.51** and RK Boot **1.33**. In **17.3.11.11**, the project and its 57,216-byte payload are both absent.

The [manifest history](csv/Gen2UpdateManifest.csv) covers 16 Gen2 packages from **17.1.8.4 through 17.4.12.22**. All 11 samples through **17.3.11.10** carry the same flasher minimum version and payload. The five later samples starting with **17.3.11.11** carry neither. This rules out a missing file still listed by the manifest. The archive cannot distinguish a release policy decision from a change to the inputs used to generate both files.

The current image entry retains `need="05490304"` and the XML format remains version 10. Its project count falls from 224 to 223. No project was added. Besides the server build number and the flasher deletion, the only XML changes are five `MinVersion` values.

| Project name prefix | 17.3.11.10 | 17.3.11.11 | Corresponding package contents |
| --- | --- | --- | --- |
| `0A6882CF`, `00517233` | `17030930` | `17031106` | Wallbox Air V2 and Tree V2 |
| `22EA8006`, `B48B737C` | `17031109` | `17031111` | Two `allsvg.lxa` resources |
| `D1E608C8` | `InternalV2/3149910` | `InternalV2/3166310` | No matching update file in either package. This project predates the removal and its purpose remains unconfirmed. |

**Accounting for all 292 records in each package.** Matching paths after removing the build prefix and retaining duplicate occurrences gives 261 unchanged records, 30 changed records and one removal paired with one addition. The [complete difference table](csv/Gen2PackageDelta.csv) gives offsets, expanded sizes and SHA-256 values for the 32 affected paths. For `Miniserver2.bin` the digest covers the expanded server image.

* Of 208 retained `/update/` records, 204 payloads match byte for byte. The other four correspond to the Wallbox and SVG rows above. No new `/update/` path appeared.
* The only new path is `/sys/firewall.json`, a 2,075-byte JSON document containing profiles and signal scores. The 25 changed `/sys/` records comprise `UpdateInfo.xml`, `addons.json`, the icon library and 22 language archives. Both add-on catalogs contain the same 23 IDs. Only `Fronius` and `LoxoneConfigMcpServer` changed. The ZIP members in each build comprise 626 SVG files, 111 XML files and one version file.
* The remaining change is the server image. Both LZMA streams end exactly at the record boundary. The [size and content comparison](#the-64-kib-increase-in-1731111) examines whether the removed file moved into that image.

##### The 64 KiB increase in 17.3.11.11

**The size increase is consistent with the existing pattern of Gen2 image sizes. There is no byte-for-byte copy of RK Flasher 1.51 in the expanded 17.3.11.11 image.** A differently encoded component or equivalent functionality compiled into the server remains possible.

| Gen2 build | Stored `Miniserver2.bin` bytes | Expanded bytes | Expanded size expressed in 64 KiB units plus remainder | Separate RK Flasher |
| --- | ---: | ---: | --- | --- |
| 17.3.11.10 | 59,948,561 | 62,330,368 | 951 × 65,536 + 5,632 | 1.51 |
| 17.3.11.11 | 60,030,540 | 62,395,904 | 952 × 65,536 + 5,632 | Absent |
| 17.3.11.12 | 59,720,567 | 62,064,128 | 947 × 65,536 + 1,536 | Absent |

The stored stream grew by 81,979 bytes. Only the expanded length grew by exactly 65,536 bytes (128 sectors). That would accommodate the 57,216-byte flasher with 8,320 bytes left over, but there is no verified insertion offset. No aligned 512-byte sector in **17.3.11.10** matches any aligned sector in **17.3.11.11**. Comparing only the final 64 KiB would assume that all earlier bytes kept their positions and contents.

**Content test.** The reference was the separate **17.3.11.10** flasher record, both its 35,801-byte stored payload and its 57,216-byte expansion including RK Boot **1.33**. A sliding comparison of every 32-byte window at every byte offset found zero matches in either expanded server image. This excludes an unchanged copy in either known form, even with a different filename, alignment or edited header that leaves at least 32 consecutive reference bytes intact. The comparison cannot identify recompressed or otherwise transformed content.

**Size controls.** The [33-build size table](csv/Gen2ImageSizes.csv) compares successive samples in version-number order. Of 32 transitions, 10 retained the same length and 19 changed by a nonzero multiple of 64 KiB. Exactly five grew by one such unit.

* **10.5.3.31 → 11.0.4.29**, **17.2.8.28 → 17.2.10.21** and **17.3.9.16 → 17.3.9.29** retained the separate flasher.
* **17.3.11.10 → 17.3.11.11** removed it.
* **17.3.11.23 → 17.3.12.11** lacked it in both packages.

##### The 331,776-byte decrease in 17.3.11.12

**The decrease occurred one build after RK Flasher 1.51 disappeared.** The [17.3.11.11](https://updatefiles.loxone.com/bin/17031111_8F6AB916DF16FC7733441B8EAE503565.upd) and [17.3.11.12](https://updatefiles.loxone.com/bin/17031112_8F6AB916DF16FC7733441B8EAE503565.upd) packages both lack the flasher file and its manifest entry. The separate file contributed zero bytes to either package. Removing that record cannot account for this later change inside `Miniserver2.bin`.

The [size comparison](csv/Gen2ImageDecrease.csv) separates the expanded image, its LZMA stream and the complete download. The last three columns of evidence in the CSV give the expanded sector count, flasher match count and SHA-256 of the expanded image.

| Measurement in bytes | 17.3.11.11 | 17.3.11.12 | Change |
| --- | ---: | ---: | ---: |
| Expanded server image | 62,395,904 | 62,064,128 | −331,776 |
| Stored LZMA stream | 60,030,540 | 59,720,567 | −309,973 |
| Complete update package | 97,086,800 | 96,794,512 | −292,288 |

The expanded image lost 648 sectors, equivalent to five 64 KiB units plus 4 KiB. The remainder after division by 64 KiB changed from 5,632 to 1,536 bytes. It stayed at 1,536 in **17.3.11.23**, **17.3.12.11** and **17.4.12.22**. In **17.3.11.23** the image grew by 458,752 bytes, exceeding **17.3.11.11** by 126,976 bytes while the flasher remained absent. These are total lengths. They do not identify an internal allocation unit or the location of removed data.

**Package accounting.** Including record headers and four-byte alignment, the server record shrank by 309,972 bytes. The `/update/` records grew by 8,596 bytes and `/sys/` grew by 9,088 bytes. All remaining groups were unchanged in size. Together these changes account for the entire 292,288-byte download decrease.

**File and manifest checks.** Both packages have the same 292 paths after removing build prefixes and counting repeated paths separately. Of those, 264 stored payloads match. The 28 changes comprise the server image, two `allsvg.lxa` resources, 22 language archives, the icon library, `addons.json` and `UpdateInfo.xml`. The firewall configuration is unchanged. The manifest retains the same 223 project names. Four `MinVersion` values change.

| Project prefix | 17.3.11.11 | 17.3.11.12 | Package evidence |
| --- | --- | --- | --- |
| `22EA8006`, `B48B737C` | `17031111` | `17031112` | The two SVG resources |
| `810FC851` | `20533658` | `20537815` | No matching update file in either build |
| `52B0F5D4` | `17031110` | `17031112` | No matching update file in either build |

**Limits of the image comparison.** Both LZMA streams consumed their entire declared payloads. No aligned 512-byte sector in one expanded image matched any aligned sector in the other, so a deleted range cannot be located by matching surrounding sectors. The same sliding 32-byte test used above found zero matches in both builds against either form of RK Flasher **1.51** from **17.3.11.10**. There is no evidence of a second flasher removal. The reason for the internal size reduction remains unknown.

**Reason and replacement status.** The evidence establishes removal of the separately listed bootloader update. No replacement project, renamed payload or new standalone updater was found. [Loxone’s Config changelog](https://www.loxone.com/enen/support/changelog-config/) describes the application firewall in **17.3.11.12** but gives no rationale for withdrawing the flasher. The new JSON file provides no evidence of a bootloader function. The packages do not establish whether the running server changed its internal update logic or can still stage an older flasher.

##### Comparison with 17.3.12.11 and 17.4.12.22

The [record changes](csv/Gen2FlasherChanges.csv) compare complete paths after removing only the eight-digit build prefix and underscore under `/update/` and `/temp/update/`. Counts retain duplicate paths. A retained path can carry different data. For removals the CSV gives the offset in the earlier package, and for additions the offset in the later one.

| Gen2 package | Total records | Retained from preceding sample | Added | Removed |
| --- | ---: | ---: | ---: | ---: |
| 17.1.7.27 | 275 | — | — | — |
| 17.3.12.11 | 292 | 274 | 18 | 1 |
| 17.4.12.22 | 301 | 292 | 9 | 0 |

The flasher was the **only removed path** in the first comparison. **17.3.12.11** added 15 microcontroller images, two Wallbox packages and `/sys/firewall.json`. **17.4.12.22** added seven microcontroller images and two Radar Presence packages. Both package walks reached the exact end of the file, including the records after `/update/`. The downloaded **17.3.12.11** package also matches the Config installer copy. These checks rule out a truncated local extraction.

**Checking for a renamed or repurposed file.** All expanded `/update/` records, including retained paths, fall into the following groups. The vector-table classification uses a first word in `0x20000000–0x20FFFFFF` and an odd second word in the `0x08xxxxxx` range or equal to `0x1101` or `0x2101`.

| Expanded record signature | 17.3.12.11 | 17.4.12.22 |
| --- | ---: | ---: |
| Microcontroller vector table | 204 | 211 |
| `/WallboxAir_V2.upd` or `/WallboxTree_V2.upd` | 2 | 2 |
| `/allsvg.lxa` | 2 | 2 |
| `17031210_RadarPresence_info.bin` | 0 | 2 |
| Total | 208 | 217 |

The named containers begin with `0xFEEDBEEF` at offset zero and identify their contents at `+0x28`. RK Flasher **1.51** has its marker at `+0x20`. A marker search alone would misclassify these files. Neither newer package yielded the RK banners, the known marker/build pair or the flasher filename prefix in expanded record contents, including the expanded server image.

**Other delivery paths.** The archived [firmware catalog](#gen2-firmware-downloads-and-root-image-selection) points both LatestRelease and Beta to the same **17.3.12.11** Gen2 file and Test to **17.4.12.22**. Neither catalog snapshot identifies a separate RK bootloader download.

##### Scope of the 17.3.11.23 update hardening

**The 17.3.11.23 release note concerns Wall Display. It provides no evidence that Gen2 replaced RK Flasher 1.51.** In [Loxone’s Config changelog](https://www.loxone.com/enen/support/changelog-config/), the entry appears under **Devices → Wall Display**. It covers the display’s firmware update process, offline package upload and verification of the Miniserver certificate. The same group describes cleanup of offline packages and screenshots. The Miniserver is the certificate subject in this check. The note does not describe a change to the Miniserver’s own bootloader.

The separate **Security** section mentions file transfers between Config and the Miniserver. Neither entry specifies a new Gen2 package format, a replacement flash writer or a change to PreBoot. The [archived update catalog](LoxoneMiniserverNetworking.md#wall-display-and-gen2-update-channels) lists separate products and package locations.

The **17.3.11.23** Gen2 package retains the omission already observed in **17.3.11.11**. This distribution change alone cannot establish whether installed boards still accept the old flasher.

#### Board flash and PreBoot 1.31

Offsets in this table are **board flash byte offsets**. The SD-card images occupy a different address space.

| Flash offset | Contents |
| --- | --- |
| `0x00000` | `LOADER` marker |
| `0x0F000` | PreBoot entry. Header at `0x0F020`, banner at `0x10018`. |
| `0x18000` | Resident RK Boot copy 0, length `0x8100` |
| `0x30000` | Resident RK Boot copy 1, length `0x8100` |
| `0x48000` | Optional update area. The header region at `0x48020` is erased in this dump. |

PreBoot compares **bootloader builds**. The following instruction offsets are relative to `0x0F000`.

1. At `+0x09C–0x11C` PreBoot reads the update header. At `+0x128–0x204` it reads 64 bytes from each resident slot into `0x1F020000`. The resident header has the little-endian marker `0xFEEDBEEF` at +32, build at +36 and image length at +44. The resident length limit is `0x18000` bytes.
2. At `+0x224–0x2B4` the comparison skips zero and all-ones build values. The largest unsigned build wins. Equal builds retain the first copy, so the two **1.32** images tie in favor of copy 0.
3. At `+0x2B8–0x300` a strictly newer update takes priority. Otherwise `+0x304–0x340` reads the selected resident length into RAM at `0x1F000000`. A failed integrity check removes the resident candidate from consideration on the next pass. The caller also has a branch for a zero read result, but the [flash reader](#preboot-and-flasher-header-handoff) returns one whenever its loop completes. On success `+0x3F4–0x3F8` transfers control to `0x1F000000`.

This trace establishes which flash copy runs. It does not establish which of the three SD firmware copies RK Boot selects.

#### Staging RK Flasher in board flash

**The distributed files contain zero at both header words. The values written to board flash by the running Gen2 Miniserver remain unknown.** The available evidence covers package extraction and PreBoot's later read. The archive has no capture of the intervening write to `0x48000`.

1. **Distribution.** All 28 sampled packages from **10.3.11.21 through 17.3.11.10** contain a separate record named `/update/NNNNNNNN_3FF18A1F48036E19301A257E2E3B6C3501032A383CB0660456D14F6B44670B84.upd`, where the prefix is the server build. The stored 35,801 bytes expand to the same 57,216-byte RK Flasher **1.51** carrying RK Boot **1.33**. Both components have build **10.3.10.30**. The [version inventory](csv/Gen2Bootloaders.csv) lists record offsets, hashes and both file values. Blank header fields for the five sampled builds starting with **17.3.11.11** indicate an absent record.
2. **Files on disk.** The **10.3.11.21** file extracted from `LXUSER/update` and the **14.4.9.25** file in Config's `SDcard/update` directory each match the expanded record byte for byte. The former is a filesystem copy on the archived card. The latter is a distribution file. Neither records a board flash transaction.
3. **Staging writer.** No executable routine responsible for copying that file to board flash was identified. Exact byte searches across the original 19 expanded server images found none of `/dev/mtd`, `/dev/spidev`, `RK Flasher`, the uppercase filename prefix `3FF18A1F48036E19` or the eight-byte flasher marker/build pair. These searches cannot exclude a writer inside the unresolved server image.
4. **Consumer.** PreBoot **1.31 (10.3.9.11)** reads the first 64 bytes at `0x48000` and selects the update by marker and build. A qualifying update causes a read of the entire 98,304-byte staging area, even though the file occupies only 57,216 bytes. In the sole board dump all 98,304 bytes are `0xFF`. The [flasher cleanup](#rk-flasher-151-callers-and-staging-cleanup) targets this entire range. An erased area cannot distinguish a completed update from one never staged.

| Header word | Expanded file offset | Expected board flash offset for a direct copy | File value | Observed during staging |
| --- | --- | --- | --- | --- |
| RK Flasher 1.51 `+0x08` | `0x28` | `0x48028` | 0 | Unknown |
| Embedded RK Boot 1.33 `+0x08` | `0x5D68` | `0x4DD68` | 0 | Unknown |

The two flash offsets assume the file begins at `0x48000` with no extra prefix. A board flash snapshot taken after staging and before PreBoot runs would distinguish changes made during staging from changes during subsequent installation. The [isolated page writer replay](#rk-flasher-151-page-programming) concerns the later transfer to a resident location. It does not test the Miniserver's staging writer.

#### PreBoot and Flasher header handoff

**PreBoot 1.31 (10.3.9.11) carries the stored word at header `+0x08` into RAM unchanged.** RK Flasher **1.51** and its embedded RK Boot **1.33** (both **10.3.10.30**) already contain separate zero words in the distributed file. The [page writer](#rk-flasher-151-page-programming) preserves its input. The value supplied by the installer remains unverified.

| Component | Location of header `+0x08` | Stored value | Evidence |
| --- | --- | --- | --- |
| PreBoot 1.31 | Board flash `0x0F028` | `0x1058` | Matches the PreBoot image length. Its header layout differs from RK Boot. |
| RK Boot 1.32, copies 0 and 1 | Board flash `0x18028` and `0x30028` | 0 in both | Identical resident images, build **10.3.9.11** |
| RK Flasher 1.51 | Expanded file `0x28` | 0 | This is the flasher's own startup field. |
| RK Boot 1.33 | Expanded file `0x5D68` | 0 | Embedded image begins at `0x5D40`. The word is at RAM `0x1F005D68` while staged. |

**Candidate tables.** PreBoot reads the update build and length from header `+0x04` and `+0x0C`. The stores at PreBoot `+0x0E4` and `+0x0F8` use displacement `+8` because the update occupies index 2 in two arrays of 32-bit words. Their bases are PreBoot-relative `+0x1038` and `+0x1048`. The resident entries use indices 0 and 1 at `+0x198` and `+0x1B0`. None of these stores targets a firmware header.

**Flash reader.** PreBoot `+0x72C` splits reads into chunks of at most `0x2000` bytes. The calls at `+0x7A8` and `+0x7BC` submit the command and receive the data. The loop advances both addresses without testing those return values and returns one at `+0x7FC`. A completed transfer alone cannot establish that the received image is valid.

**Handoff tests.** Two offline AArch64 simulations ran the compiled selector from `+0x09C` up to the transfer to `0x1F000000`, with simulated flash transfers and stubbed console and indicator calls.

* With the original flash contents, PreBoot selected resident copy 0. Of its `0x8100` bytes, only the four-byte integrity field at image `+0x30` (header `+0x10`) was cleared, at PreBoot `+0x384`.
* With the archived flasher staged in a simulated update area, PreBoot requested `0x18000` bytes from flash `0x48000` and branched from PreBoot `+0x2F0` to the flasher entry at `0x1F000000`. All 57,216 packaged bytes matched RAM, including both headers. The physical dump's update area is erased.

**Installation boundary.** Flasher startup clears RAM from `0x1F005B40` up to but excluding `0x1F005D40`. This ends exactly where the embedded image begins. The flasher's header pointer at file `+0x5440` addresses `0x1F000020`, so the [startup comparisons](#header-word-and-startup-threshold) read its own word. The visible call at `+0xBD0` enters `+0x1C0`. The two PreBoot tests stop at flasher or resident entry. The [page writer test](#rk-flasher-151-page-programming) starts separately inside the flasher.

##### RK Flasher 1.51 page programming

**The page writer transmits header `+0x08` unchanged. Whether the installer changes that word before calling the writer remains unknown.** All 28 [matching packages](csv/Gen2Bootloaders.csv) from **10.3.11.21 through 17.3.11.10** contain the same RK Flasher **1.51** and embedded RK Boot **1.33**, both build **10.3.10.30**. The following offsets are relative to the expanded flasher file.

| Offset | Observed operation |
| --- | --- |
| `+0x2620` | Transfer routine takes flash address, RAM buffer, direction and byte count. A zero direction selects the reader at `+0x2390`. |
| `+0x2674–0x26D8` | Write loop takes up to 256 bytes, calls write enable (`+0x24EC`), programs the page (`+0x246C`) and waits for readiness (`+0x2340`). |
| `+0x26DC–0x270C` | Subtracts the transmitted length and advances both the flash address and buffer pointer by that length. |
| `+0x24C8`, `+0x24DC` | Sends opcode `0x02` and the three-byte flash address, then passes the original data pointer and count to the SPI transfer routine. |
| `+0x27F8`, `+0x2804` | Loads each source byte and writes it to the transmit FIFO at `0xFF190400`. There is no header-specific branch or substitution. |

**Offline replay.** Three consecutive little-endian words at `+0xE8` are `0x5D40`, `0x30000` and `0x8240`. They match the packaged image start, the second resident location on the sampled board and the exact image length. The test used these as inputs to the compiled writer, with the original buffer at `0x1F005D40`, simulated ready status and a memory-backed SPI controller. These inputs are an inferred layout, not captured arguments from an installation.

The writer sent 130 full pages and one 64-byte page. The 33,344 data bytes matched the packaged RK Boot image byte for byte, and the source buffer remained unchanged. The first page placed four zero bytes at simulated flash `0x30028–0x3002B` (image `+0x20` plus header `+0x08`). The last page started at `0x38200`. The concatenated data had SHA-256 `7d8bee4e5c42a1403884a4fd07acfe478a50ddfb552be4f337ab7227e364af4c`.

##### RK Flasher 1.51 callers and staging cleanup

**No caller of `+0x2620` was identified in the stored flasher.** The 28 packages from **10.3.11.21 through 17.3.11.10** provide one distinct RK Flasher **1.51** (build **10.3.10.30**). The following table accounts for all eight direct calls to the SPI transfer routine at `+0x2720` in its declared `0x5B40` bytes. Offsets are relative to the flasher entry.

| SPI call sites | Operation | Caller evidence |
| --- | --- | --- |
| `+0x2318`, `+0x2330` | Read status (`0x05`) | Status polling |
| `+0x240C`, `+0x2420` | Fast read (`0x0B`) | Read branch at `+0x266C` |
| `+0x24C8`, `+0x24DC` | Page program (`0x02`) and payload | Only direct call to the page helper at `+0x246C` comes from `+0x26B0` inside the writer |
| `+0x2534` | Write enable (`0x06`) | Both program and erase paths |
| `+0x2608` | Block erase | Calls at `+0xBEC` and `+0xBF8` enter `+0x2544` |

The scan checked all 5,840 aligned words for direct branches into `[+0x2620, +0x2720)` from outside that range. The preceding instruction at `+0x261C` returns. No ordinary `BR` or `BLR` instruction was found in the stored extent. Neither `0x2620` nor its load address `0x1F002620` occurs as a little-endian 32-bit literal. No `ADR` or `ADRP` followed within eight instructions by a matching unshifted `ADD` identified a pointer into the writer. These checks cover common reference forms and cannot exclude an address computed at runtime.

**Limit of the installation trace.** In RK Flasher **1.51 (10.3.10.30)**, the call at `+0xBD0` targets `+0x1C0`. The AArch64 disassembler did not recognize any of the first four aligned words at that entry in the stored image. All 28 matching packages contain the same bytes. This is a static observation. It establishes neither what executes at runtime nor whether the callee reaches `+0x2620`. In particular, there is no observed value for RK Boot **1.33** header `+0x08` at the point of programming.

**If the call returns normally**, the visible code prints `***Success` without testing a return value. An offline replay from `+0xBE0` to the reset routine at `+0xC00`, with simulated ready status and SPI registers, captured `06`, `52 04 80 00`, `06`, `D8 05 00 00`. Under the AT25SF041 datasheet §7.2 these request a 32 KiB erase at `0x48000` and a 64 KiB erase at `0x50000`. Together they cover exactly the `0x18000` bytes PreBoot reads for a staged update. Neither erase overlaps the resident images. The caller proceeds to reset without checking either erase result.

**Implication for RK Boot 1.33 (10.3.10.30).** The package contains zero at header `+0x08` and the isolated writer preserves that input. The cleanup trace supplies no evidence about the buffer before programming. The connection from `+0x1C0` to the writer remains unverified, so neither the success message nor the replay establishes the installed value. The only resident flash dump contains **1.32 (10.3.9.11)**.

#### Update file and Linux handoff

The expanded **RK Flasher 1.51** file is 57,216 bytes. Its own length word at +44 is `0x5B40`. The embedded **RK Boot 1.33** starts at file offset `0x5D40`, with a second `0xFEEDBEEF` marker at `0x5D60`. Its length is `0x8240` bytes, ending exactly at the end of the file. The 512-byte difference between the flasher length word and the embedded image offset is observed in this file. It is not a general rule for server images.

**RK Boot 1.32** and **1.33** share the following compiled environment. Offsets here are relative to each RK Boot entry.

| Offset | Value | Interpretation |
| --- | --- | --- |
| `+0x185` | `booti ${kernel_addr_r} - ${fdt_addr_r}` | Linux kernel handoff with a device tree and no separately named initial RAM disk |
| `+0x1CA` | `fdt_addr_r=0x3df07000` | Device tree RAM address |
| `+0x1E0` | `kernel_addr_r=0x02080000` | Kernel RAM address |
| `+0x7E38` in 1.32, `+0x7F60` in 1.33 | `root=/dev/mmcblk0p` | Root-device prefix. The partition number is absent from the literal. |

These are compiled defaults. No boot log confirmed the final kernel command line. In particular, `0x02080000` is not a verified offset into `Miniserver2.bin` or an application entry point.

#### SD layout in the 10.3.11.21 disk archive

The GPT uses 512-byte sectors. Partition numbers below count GPT entries from one. The DMG listing also includes metadata entries, so its numeric prefixes differ.

| GPT | Start LBA | Length | Contents verified in this disk |
| --- | --- | --- | --- |
| 1 | `0x800` | 16 MiB | FAT volume `LOXONE-SD2` |
| 2 | `0x8800` | 384 MiB | Three matching server images, spaced 128 MiB apart |
| 3 | `0xC8800` | 256 MiB | Zero-filled |
| 4 | `0x148800` | 256 MiB | Zero-filled |
| 5 | `0x1C8800` | 256 MiB | Zero-filled |
| 6 | `0x248800` | 6,721,372,160 bytes | ext3 volume `LXUSER` with update files, projects and resources |

The three image starts are absolute LBAs `0x8800`, `0x48800` and `0x88800`. Compare only the expanded image length at each start. The first 128 MiB region also contains LXF sector records beginning at partition-relative `0x031EE600`, beyond the server image. A whole-region comparison would incorrectly report different firmware. The archived `LXUSER` copy of the flasher has the same SHA-256 digest as the packaged **1.51** file.

#### Does Gen2 use the residual LXF filesystem?

**The 10.3.11.21 card contains stale LXF metadata.** Its update directory cannot supply the files stored on the card. The ext3 volume `LXUSER` contains update packages with matching names and intact headers. Across the 19 available Gen2 images (**10.3.11.21–17.4.12.22**), there is no evidence that the server depends on this LXF layout. A boot or I/O trace would still be needed to exclude an occasional probe or a migration reader.

The first region contains **3,042 CRC-valid LXF sectors** from partition-relative byte `0x031EE600` (disk LBA `0x21773`) through the sector starting at `0x0349A400`. Taking the transaction pair as sectors 0–1 puts the root at 32–33 and 124 allocation pairs at 64–311. Neither of the other two slots nor any [expanded Gen2 image](csv/SDGen2.csv) contains a matching sector.

To check the contents, select the newest CRC-valid sector of each pair. The root links to `update` at relative sector 608. All 114 children point back to 608 and have names beginning with `10031121_`. Following the file and extension lists yields 3,317 distinct 16 KiB data clusters. Add each sector reference to LBA `0x21773` to locate it on the disk.

* 3,255 clusters lie entirely within partition 6. One crosses its end and 61 lie beyond it. Every referenced sector inside the partition reads as zero. The ext3 allocation bitmaps for groups 49 and 50 mark **all 13,024 intersecting 4 KiB blocks free**.
* Partition 6 ends just before LBA `0xECD800`. The following DMG extent has no stored payload. Exclude it from the zero count. Of the 114 entries, 104 have enough pointers to cover their entire declared length within partition 6. All 104 yield only zeros.

Three matching filenames from `LXUSER` illustrate why a valid metadata CRC cannot establish that the referenced data survived. Sizes are bytes. The prefixes below follow `10031121_`.

| LXF sector | Name prefix | LXF size | ext3 size | Comparison |
| --- | --- | ---: | ---: | --- |
| 1984 | `1D563B4E` | 106,812 | 106,812 | Same length. The ext3 file starts with `00 14 00 20` and the LXF data is zero. |
| 3936 | `8F6AB916` | 43,517,256 | 43,471,272 | The LXF chain supplies only 1,931 references, the first 16 outside partition 6. The ext3 Gen2 package starts with `B3 A2 81 91`. |
| 5120 | `F2DE2A42` | 13,656,544 | 13,657,104 | All 834 LXF clusters are zero. The ext3 Gen1 package starts with `AC 01 C1 C2`. |

The [first-slot comparison](csv/Gen2LXFOverlap.csv) places each expanded image at LBA `0x8800` on this specific layout and compares each complete LXF sector it covers. No covered sector retains identical bytes. This models a full write to slot one. It does not establish which slot an actual update selects.

| Available Gen2 builds | LXF sectors covered out of 3,042 |
| --- | ---: |
| 10.3.11.21–13.0.7.26 | 0 |
| 14.0.3.28 | 1,088 including both transaction and root copies and all allocation pairs |
| 14.4.9.25 | 1,564 |
| 15.1.8.5 | 2,264 |
| 16.0.6.3 | 2,808 |
| 16.1.11.6–17.4.12.22 | 3,042 |

For the original DMG, apply the `blkx` extent mapping before comparing offsets. In this archive partition 2 begins at byte `0x28E00` in the DMG data fork and at byte `0x1100000` on the logical disk. Seeking directly to the GPT byte offset in the DMG gives the wrong contents.

The board dump and archived disk are separate samples. The available evidence does not pair them to a particular running unit, identify a live root partition or establish the path of a Linux userspace executable.

#### Gen2 firmware downloads and root image selection

**The Gen2 update path skips separate root image extraction.** In all 13 Gen2-capable Config builds examined, the device selector maps `Miniserver2` to mode 1. The staging code reads the boot image from the update and then branches past the second reader call. The [companion file check](#how-config-finds-the-root-image) still runs later. Its presence does not establish a separate Gen2 download.

The [download trace by Config version](csv/Gen2DownloadPaths.csv) lists file offsets in `LoxoneConfig.exe`. String references identify the address operand on x86 and the RIP-relative instruction on x64. Branch and call offsets identify the instruction start. Blank cells mean no corresponding site was identified. Mode numbers below are local to the Config staging code.

| Config builds | Modes enabling the separate root image step | Gen2 result |
| --- | --- | --- |
| 10.0.9.24 | No matching Gen2 path | Catalog reference only |
| 11.0.4.29, 11.0.5.5 | 2, 4 | Mode 1 skips |
| 12.0.2.24, 13.0.7.26, 14.0.3.28, 14.4.9.25 | 2, 3 | Mode 1 skips |
| 15.1.8.5, 16.0.6.3, 16.1.11.6 | 2, 3, 5 | Mode 1 skips |
| 17.1.6.30, 17.1.7.19, 17.1.7.27 | 2, 3, 5, 6, 7 | Mode 1 skips |
| 17.3.12.11 | 2, 3, 5, 6, 7, 8 | Mode 1 skips |

**17.3.12.11 download and staging trace**

1. Config references the [firmware catalog](https://update.loxone.com/updatecheck.xml) at `0x3E01EF`. Its package manager references `updatecheck.xml` at `0x5C78D1` and the [Config resources catalog](https://update.loxone.com/updatecheck_config.xml) at `0x5C782E`. The latter snapshot contains planning and other Config resources. The Gen2 record is in the firmware catalog under `type="ms2"`. Its `Path` attribute supplies the package URL. No separate `.rfc` or `.rfs` URL appears in either snapshot.
2. The package manager uses `Updates\data.xml` and the cache template `%sUpdates\%08d_%s.upd` at `0x5C829B` and `0x5C6525`. The Gen2 lookup constructs a path under `SDcard\update\` at `0x15F7A0`. The successful existence check branches at `0x15F916` over the `Updates\` fallback at `0x15F9C0`. Both candidates use the `Miniserver2` identifier, build number and `.upd` extension.
3. Jump table entry 1 selects `Miniserver2` at `0x3DB824`. The comparison at `0x3DA9AD` leaves the separate root extraction flag clear for this mode. The call at `0x3DAE84` requests `.bin`. The branch at `0x3DAE8C` goes to `0x3DB422`, skipping the `.rfc` request at `0x3DAED1`. The later filesystem check can still accept an existing companion file.
4. The catalog identifier `4346bd49f3482f` maps to `MiniserverCompactFull` at `0x5C69D3–0x5C69E6`. Its 1,903,662,703-byte **17.3.12.11** package belongs to Compact. The identifier first appears in the sampled builds at **13.0.7.26**.

**Public package verification.** The catalog is mutable. These rows describe the retrieved snapshot, without assuming the historical catalogs were identical. Both downloads used HTTPS on the listed host and path. Each matched its catalog size and CRC32. The record walk consumed the entire file in each case.

| Catalog channel | Gen2 version | Bytes | CRC32 | Records | Root image result |
| --- | --- | ---: | --- | ---: | --- |
| LatestRelease and Beta | [17.3.12.11](https://updatefiles.loxone.com/bin/17031211_8F6AB916DF16FC7733441B8EAE503565.upd) | 97,454,496 | `071709EC` | 292 | Byte-for-byte identical to the Config installer package. No root image record. |
| Test | [17.4.12.22](https://updatefiles.loxone.com/bin/17041222_8F6AB916DF16FC7733441B8EAE503565.upd) | 100,370,388 | `26B54CC3` | 301 | No root image record. This additional download is outside the 18 local builds. |

Both packages contain only one `/temp/update/` record, the build-specific `Miniserver2.bin`. The expanded **17.4.12.22** image is 62,785,024 bytes and yielded no literal ELF signature, `/sbin/init`, `root=` or `/dev/mmcblk`. The download trace establishes no separately retrievable Gen2 filesystem, live root partition or Miniserver executable path. It leaves the on-device installation process unresolved.

#### How Config finds the root image

**The shared formatter checks for a companion file beside the staged boot image.** The [Gen2 download path](#gen2-firmware-downloads-and-root-image-selection) skips the optional extraction step that could create one. For a staged `name.bin` it tests `name.rfc` first. Beginning with **12.0.2.24** in this collection it also tests `name.rfs` when the first lookup fails. If neither exists, Config clears the root path. The [Config call-site index](csv/Gen2RootImageSources.csv) gives instruction RVAs in `LoxoneConfig.exe` relative to the PE image base.

| Config samples | Root image selection |
| --- | --- |
| 10.0.9.24 | No matching Gen2 selector or formatter launch found. |
| 11.0.4.29, 11.0.5.5 | Compressed `.rfc` candidate only. A failed existence check clears the path. |
| 12.0.2.24, 13.0.7.26, 14.0.3.28, 14.4.9.25, 15.1.8.5, 16.0.6.3, 16.1.11.6 | The archive reader recognizes `.rfc` and `.rfs`. The path check prefers `.rfc`. |
| 17.1.6.30, 17.1.7.19, 17.1.7.27, 17.3.12.11 | The x64 Config builds retain the same priority and pass a separate optional root path to the formatter. |

**17.3.12.11 source and request trace.** The following Config addresses are file offsets in the extracted executable. Add `0xC00` for the corresponding RVAs in the index.

1. The staging routine at `0x3DA900` constructs temporary paths using `LoxoneConfig_temp_%d`. Its update-record reader at `0x1399C0` accepts markers `0x9181A2B3` and `0x9181A2B4`, advances on four-byte boundaries and selects `.bin` or `.rfc` by a flag. The archive loop separately checks member names for `.bin`, `.rfc` and `.rfs` at `0x3DB2D7`, `0x3DB336` and `0x3DB3A9`. Extraction depends on the selected input mode. These are input capabilities, not a list of files present in every update.
2. The caller at `0x3D9F6B` receives the staged boot path. It replaces the final three characters with `rfc` at `0x3D9FAB` and, if necessary, `rfs` at `0x3DA035`. Both successful checks branch to `0x3DA0A2`. Failure clears the root string at `0x3DA09D`.
3. At `0x3DA357` the boot and root paths travel in RDX and R8. The next call at `0x13A155` passes them to the request builder at `0x135110`. Starting at request offset `+0x18`, five consecutive NUL-terminated strings carry the temporary image path (`temp.img`), boot image, root image, optional extra filesystem and file list. An empty third string preserves the positions of the following fields.
4. In **LoxoneFormat.exe 17.3.12.11** (RVAs), `0x3C59–0x3C63` converts the empty root field to a null pointer. The test at `0x67F0` then skips the root copy. This differs from supplying a filename that cannot be opened, which reports a missing root image.

**File contents.** In **11.0.4.29** and **17.3.12.11** the compressed path reads the low 32 bits of the expanded byte count at `+5`. It passes five properties bytes to an LZMA-style decoder and tries payload offset `+0x0D`, retrying at `+0x11` on failure. In **17.3.12.11** the decoder calls are at formatter RVAs `0x57AA` and `0x57EF`. The `.rfs` fallback uses the file bytes directly. No matching sample was available to identify the filesystem format or explain the four extra bytes in the retry case.

**Available images.** None of the 4,064 record paths in the 18 Gen2 packages (**10.3.11.21–17.3.12.11**) contains `.rfc` or `.rfs`. A separate search of the source tree, unpacked installer streams and standalone updates found no identifiable companion file. The uppercase `.RFS` sequence in the **14.4.9.25** Compact update lies inside the compressed `MiniserverCompact.bin` data. It is not a record name. These checks cover visible names and cannot exclude an image inside another container. The empty root field explains how a card can be formatted with three empty slots. The **10.3.11.21** archive provides no record of the formatter inputs used for that card. Neither a live root mount nor the Miniserver executable path can be assigned from these samples.

#### How Config populates partitions 3–5

**GPT 3, 4 and 5 are three destinations for the same optional root filesystem image.** The Windows SD-card formatter establishes their intended role. The active Linux root on a running Miniserver depends on a separate boot decision. The [release inventory](csv/Gen2UpdatePartitions.csv) records the package counts and formatter call sites for each build. Addresses in this section are PE relative virtual addresses in `LoxoneFormat.exe`.

| Config versions examined | Evidence |
| --- | --- |
| 11.0.4.29, 11.0.5.5, 12.0.2.24 | The copy routine opens partitions 3, 4 and 5. All three writes use the same source buffer and sector count. In 11.0.4.29 the test at `0x5E41` skips the copy at `0x5EAA` when the source pointer is null. |
| 13.0.7.26, 14.0.3.28, 14.4.9.25, 15.1.8.5, 16.0.6.3, 16.1.11.6 | The three root destinations remain. A second call and a seven-partition GPT template appear for an optional extra data image. The 14.4.9.25 sample comes from the unpacked Config directory. |
| 17.1.6.30, 17.1.7.19, 17.1.7.27, 17.3.12.11 | The formatter distinguishes boot, rootFS, dataFS and file list inputs. It supports direct ext3 formatting of partition 6 as `LXUSER`. The root image and optional partition 7 data image have separate copy calls. |

**17.3.12.11 trace.** After the boot image step, the null test at `0x67F0` skips to `0x68B4` if no root image was supplied. Otherwise `0x6887` calls `0x54E0` with one source and three partition starts in 512-byte sectors. The routine opens destinations 3, 4 and 5 at `0x556F`, `0x5593` and `0x55AA`. The loop submits each buffer to the same writer at `0x58AC`, `0x58D0` and `0x58E8` before advancing. Equal destination starts select a single write, as used for the optional partition 7 call at `0x6915`. A missing file at a supplied root path triggers a separate error.

The **17.3.12.11** sizing helper at `0xC600` returns 256 MiB for input sizes below 256 MiB, 512 MiB for 256 to under 512 MiB, 1,536 MiB for 512 to under 704 MiB and 2,176 MiB from 704 MiB upward. The no-source path passes zero. A 256 MiB allocation alone therefore cannot establish that an image was installed.

**What an update contains.** The 18 Gen2 packages from **10.3.11.21 through 17.3.12.11** contain 4,064 records in total. Each has one `/temp/update/` record for `Miniserver2.bin`. The remaining records are under `/update`, `/sys`, `/prog`, `/web` or `/versions`. No separate root filesystem image or partition writer is identified by those paths. The adjacent Compact package in **17.3.12.11** starts a different record sequence. For **10.3.11.21, 10.3.11.25, 10.3.11.27, 10.5.3.31 and 11.1.9.3** only the Gen2 package was available for this comparison. The formatter evidence begins at **11.0.4.29**.

**What was actually written.** In the **10.3.11.21** archive each of GPT 3–5 contains exactly 268,435,456 zero bytes. Each is a full copy extent in the DMG block map, so this observation does not depend on filling omitted sectors with zeros. Partition 6 records `/lx` in the ext3 last-mounted field at superblock offset `0x88`. That historical field gives no live mount information. The archive is consistent with the optional root copy being skipped, but does not establish how this particular card was created. It contains no populated root slot from which to read an init service or Miniserver executable. The formatter trace leaves open when a running unit might populate or switch slots during an update.

#### SD reads in RK Boot 1.32 and 1.33

**Both readers take a sector number, a destination pointer and a sector count.** The reader does not rank the three firmware copies. The code that chooses the first sector and destination for the firmware load remains unidentified. PreBoot's highest-build rule above applies only to the bootloader in board flash.

The offsets below are hexadecimal byte offsets from the **RK Boot entry**. For **1.32** (build **10.3.9.11**) add `0x18000` or `0x30000` to locate a routine in the board dump. For **1.33** (build **10.3.10.30**) add `0x5D40` to locate it in the expanded RK Flasher **1.51** file. The [release inventory](csv/Gen2Bootloaders.csv) identifies the 28 packages containing that flasher. Neither **17.3.12.11** nor **17.4.12.22** contains a matching flasher record.

| Function or operation | RK Boot 1.32 | RK Boot 1.33 |
| --- | --- | --- |
| SD initialization entry | `0x5B0C` | `0x5D54` |
| Card operating-condition negotiation | `0x5938` | `0x5B84` |
| ACMD41 polling loop | `0x644C` | `0x66A4` |
| Card identification, CMD2 / CMD3 / CMD9 | `0x5FAC` | `0x6204` |
| CSD format check | `0x60F8` | `0x6350` |
| Set block length to 512, CMD16 | `0x5C90` | `0x5EE8` |
| Read by sector count | `0x662C` | `0x6884` |
| Read by byte count | `0x651C` | `0x6774` |
| Submit controller command | `0x52C8` | `0x5514` |
| Read a word from the SDMMC FIFO | `0x587C` | `0x5AC8` |

**Initialization changes.** At `0x5940`, **1.32** starts with an operating-conditions mask of `0x00300000`. At `0x5B8C`, **1.33** uses `0x003C0000`, adding bits 18 and 19. Both intersect the mask with the card response. For a nonzero request the ACMD41 loop tests response bit 31 for readiness and allows up to 100 attempts. The **1.32** caller at `0x5C64` proceeds directly to identification. The **1.33** caller at `0x5EAC` checks the return value and exits initialization on failure before issuing CMD2.

**Read sequence.** The following behavior is shared by both versions.

1. The sector wrapper passes W0 (first sector) and X1 (destination) through and shifts W2 (sector count) left nine places. The inner routine uses a block size of 512 bytes and selects CMD17 for one block or CMD18 for more than 512 bytes.
2. The CSD parser sets flag `0x02` for structure value 1. With that flag set, the read command uses the sector number unchanged. Otherwise it shifts the sector number left nine places to obtain the byte address.
3. The transfer loop takes the FIFO occupancy from bits 17–29 of the SDMMC status register at `0xFF500048`. It reads 32-bit words from `0xFF500200` and advances the destination four bytes per word. The controller base agrees with the SDMMC entry in the local RK3328 TRM Part 1 memory map.
4. After the data transfer, CMD13 uses the card's relative address shifted left 16 bits. The reader repeats the status query until response bit 8 is set. Command errors return zero and success returns one.

**What the archived disk can establish.** For **10.3.11.21**, a one-sector read at any of the following locations yields the same header. All 70,441 sectors of each expanded image match. The byte addresses are relative to the beginning of the SD card.

| Copy | First sector (block addressing) | Byte address | Expanded build |
| --- | --- | --- | --- |
| 0 | `0x08800` | `0x01100000` | 10.3.11.21 |
| 1 | `0x48800` | `0x09100000` | 10.3.11.21 |
| 2 | `0x88800` | `0x11100000` | 10.3.11.21 |

These are calculated addresses, not a recorded sequence of reads. In the static images the sector wrappers call the byte readers at `0x6654` and `0x68AC` respectively. No direct AArch64 branch to either sector wrapper was identified. The identical copies cannot distinguish a fixed order, a newest-build choice or a fallback policy. No verified trace connects an SD read to the kernel RAM address or to a Linux executable path.

#### Gen2 reader error handling

The [96 reader tests](csv/Gen2ReadTests.csv) ran the compiled AArch64 sector wrapper and byte reader with a simulated SD controller command routine. For each loader, the inputs covered all three starting LBAs, block and byte addressing, one sector and a synthetic full **10.3.11.21** image request of 70,441 sectors. The tests supplied each starting LBA explicitly. They do not measure actual boot transfer sizes or order.

| Simulated response | Controller commands in order | Wrapper result |
| --- | --- | --- |
| Ready immediately | CMD17 or CMD18, CMD13 | 1 |
| Busy once, then ready | CMD17 or CMD18, CMD13, CMD13 | 1 |
| Data command fails | CMD17 or CMD18 | 0 |
| First status command fails | CMD17 or CMD18, CMD13 | 0 |

In **1.32** the read and status calls are at `+0x65B0` and `+0x65FC`. In **1.33** they are at `+0x6808` and `+0x6854`. The wrapper returns the reader's result unchanged. Only the busy response repeats a command in these cases. No case rereads the payload or changes its starting address. Any fallback after a reported error must occur above this interface.

Each stored RK Boot image has 12 direct calls to the SD command routine. One forwards an application command after CMD55. Its three visible callers supply ACMD51, ACMD6 and ACMD41. None of the traced calls submits the SD block-write commands CMD24 or CMD25. This bounds the visible loader code only. The [startup trace](#startup-paths-to-the-bl31-wrappers) stops at `+0x840`, and the running Linux updater has not been located.

The diagnostic string beginning `P%d %dms %x %d (read %dms)` occurs at `+0x7E10` in **1.32** and `+0x7F38` in **1.33**. **1.33** also contains `C0 %d, C1 %d, V0 %d, V1 %d, K%d` at `+0x7FA8`. No verified argument trace maps these fields to the three SD copies. The archived `LXUSER` file `log/def.log` is empty.

#### Indirect calls in RK Boot 1.32 and 1.33

**No verified caller supplies the starting firmware sector in either build.** The one ordinary register-indirect call in each static image takes its target from the enclosing routine's first argument. Its parameter block matches the [BL31 interface](#bl31-handoff-in-rk-boot-132-and-133). It does not show a call to the sector reader.

All offsets below are relative to the RK Boot entry, using the same bases as the [SD read routines](#sd-reads-in-rk-boot-132-and-133).

| Evidence | RK Boot 1.32, build 10.3.9.11 | RK Boot 1.33, build 10.3.10.30 |
| --- | --- | --- |
| Sector wrapper | `0x662C` | `0x6884` |
| Direct call from wrapper to byte reader | `0x6654 → 0x651C` | `0x68AC → 0x6774` |
| Routine containing the indirect call | `0x6F3C` | `0x7194` |
| Parameter builder | `0x6C5C` | `0x6EB4` |
| Save incoming X0, then copy to local slot | `0x6F44`, `0x6F50–0x6F54` | `0x719C`, `0x71A8–0x71AC` |
| Reload target into X2 and call `BLR X2` | `0x6F78`, `0x6F84` | `0x71D0`, `0x71DC` |

The enclosing routine saves the original X0 at frame offset `+0x28` and copies it to `+0x38`. It passes the original X1 and X2 to the parameter builder. The builder writes the original X1 into a descriptor at +8 and writes `0x3C9` at +16. At the indirect call, X0 points to the parameter block, X1 holds the original X2 and X2 holds the target address. The sector wrapper instead expects a sector number in W0, a buffer in X1 and a sector count in W2. There is no recovered target assignment connecting these paths.

A four-byte-aligned scan of the **33,024-byte 1.32** image and **33,344-byte 1.33** image checked direct branches, including conditional branches into the reader bodies, and ordinary `BR` and `BLR` instructions. It also checked literal pointers at the known load base `0x1F000000`, image-relative words, `ADR` and `ADRP` followed by an immediate `ADD` within eight instructions. No reference to either sector wrapper was found. This check cannot rule out addresses computed at runtime or instructions absent from the static view.

The two `BR X9` sites in **PreBoot 1.31** at `+0x2F0` and `+0x3F8` both use the literal `0x1F000000` at `+0xC10`. They enter RK Boot at its start. Neither selects an SD sector. The three identical **10.3.11.21** copies give no evidence for the order of reads, selection on a version mismatch or fallback after an SD read error.

For a running system, an SD read trace identifying the first sector and subsequent reads of each copy would test the order. Identifying the Linux application separately requires evidence such as a matching root filesystem and startup service definition, or the running process's executable path. The compiled Linux kernel address alone gives neither the process path nor a firmware file offset.

#### BL31 handoff in RK Boot 1.32 and 1.33

**The two indirect calls pass a boot-stage entry point supplied at runtime.** The layout matches the version 1 `bl31_params_t` interface in the [Trusted Firmware-A v1.2 definitions](https://chromium.googlesource.com/chromiumos/third_party/arm-trusted-firmware/%2B/v1.2/include/common/bl_common.h). In this interface BL31 runs the secure monitor and BL33 is the non-secure image. The [U-Boot SPL implementation](https://android.googlesource.com/platform/external/u-boot/%2B/d58779cb6425416074fce00f36066d76dc6d850b/common/spl/spl_atf.c) illustrates the same parameter layout and CPU identifier convention. The comparison identifies the interface. It does not identify the exact upstream release or the contents of BL33.

Let `A`, `B` and `C` be X0, X1 and X2 on entry to the enclosing routine. Both builds call `A(P, C)` via `BLR X2`, where `P` is the BL31 parameter block. The builder stores `B` as the BL33 program counter. No caller supplying concrete values for these three inputs was recovered. In particular, the trace does not establish that `C` points to a device tree or that `B` equals the compiled kernel address.

| Trace point | RK Boot 1.32 (10.3.9.11) | RK Boot 1.33 (10.3.10.30) |
| --- | --- | --- |
| Entry → indirect call, RK Boot offsets | `0x6F3C → 0x6F84` | `0x7194 → 0x71DC` |
| Parameter block `P` in RAM at load base `0x1F000000` | `0x1F008238` | `0x1F008388` |
| BL33 entry descriptor in RAM (`P+0x78`) | `0x1F0082B0` | `0x1F008400` |
| Store first BL33 argument, `MPIDR_EL1 & 0xFFFF` (offset) | `0x6E98` | `0x70F0` |
| Store `B` at `P+0x80` (offset) | `0x6EA4` | `0x70FC` |
| Store saved processor state `0x3C9` (EL2h, offset) | `0x6EB0` | `0x7108` |

Both builders clear `0x180` bytes. The header at `P` has type 3, version 1, size `0x30` and attributes 0. Pointers at `P+0x10` and `P+0x18` reference BL32 entry and image information at `P+0xD0` and `P+0x48`. Pointers at `P+0x20` and `P+0x28` reference BL33 entry and image information at `P+0x78` and `P+0x60`. The BL33 entry header has type 1, version 1, size `0x58` and non-secure attribute 1. Its PC, saved processor state and first argument occupy descriptor offsets `+8`, `+0x10` and `+0x18`. The PC slots are at `0x1F0082B8` and `0x1F008408` respectively. Their contents depend on the caller.

**Root filesystem evidence for 10.3.11.21.** The archived card contains two literal `/dev/mmcblk` matches. These offsets refer to the unzipped DMG container. For GPT 2–6 add `0x010D7200` to obtain the logical SD byte address. At DMG byte `0x4EC5DAA0`, `root=/dev/mmcblk0p` ends with a NUL. The surrounding bytes match RK Boot 1.33 from `+0x7300` through `+0x823F`. The second match at `0x51843466` lies in the packed update record beginning at `0x5183AB04` (expanded length 57,216 bytes) alongside the same UART strings. Neither supplies a partition number. The raw scan found no flattened device tree magic, `bootargs`, `rootfstype=`, `/sbin/init` or `ExecStart=`. This scan cannot exclude content inside packed images.

GPT entries 3–5 are empty in this archive. The `LXUSER` directory listing on GPT 6 contains no identifiable Linux startup tree. A runtime root mount and the Miniserver executable remain unverified. A booted unit's `/proc/self/mountinfo` entry for `/` would identify the mounted root, while `/proc/<pid>/exe` for the running Miniserver would identify its executable. The [bootloader inventory](csv/Gen2Bootloaders.csv) ties 1.33 to the flasher in **10.3.11.21–17.3.11.10**. **17.3.12.11** supplies no matching flasher from which to infer this handoff.

#### RK Boot startup and reset

**RK Boot 1.32 (10.3.9.11)** comes from the board dump. **RK Boot 1.33 (10.3.10.30)** comes from RK Flasher **1.51** in 28 server packages from **10.3.11.21 through 17.3.11.10**. Neither **17.3.12.11** nor **17.4.12.22** supplies that flasher. These observations describe the stored instructions in two loader builds. There is no recorded boot of the archived SD card.

Both builds enter the startup routine, clear working RAM and run initialization calls. An early conditional path can request a reset before reaching `+0x840`. On the path that calls `+0x840`, the very next instruction calls the same reset routine unconditionally. The caller neither tests a return code nor tries another partition 2 address there.

| Control flow, offsets from RK Boot entry | 1.32 | 1.33 |
| --- | --- | --- |
| Early check of the unsigned word at header `+8` against `0x2705` | `+0x18E8–0x18F4` | `+0x1C38–0x1C44` |
| Peripheral identification when the word is at most `0x2705` | `+0x18F8 → +0x4308` | `+0x1C58 → +0x465C` |
| Reset call if identification returns zero | `+0x1918 → +0x1C20` | `+0x1C78 → +0x1F80` |
| Startup continues if the word is larger or the check returns nonzero | `+0x191C` | `+0x1C7C` |
| Reset call on return from `+0x840` | `+0x1AE0 → +0x1C20` | `+0x1E40 → +0x1F80` |
| Global reset register write, then branch to self | `+0x1C64`, `+0x1C68` | `+0x1FC4`, `+0x1FC8` |

##### Header word and startup threshold

**Header `+0x08` selects a startup path that includes a peripheral identification read.** The word is an unsigned 32-bit value at RK Boot image offset `+0x28` (RAM `0x1F000028`). The loader build occupies header `+0x04` and the image length occupies `+0x0C`. The similarly positioned word in a partition 2 server image belongs to a different header.

Both resident copies of **1.32** and the packaged **1.33** contain zero here. On the resident path, PreBoot **1.31** clears header `+0x10` during its integrity check and leaves `+0x08` intact in the visible handoff sequence. No write assigning a different value to `+0x08` was identified before the early comparison.

The unsigned comparison includes `0x2705` (9,989) in the group that performs the check. The first value in the other group is 9,990. The threshold itself never requests reset. **1.33** also moves two setup calls inside this condition, whereas **1.32** makes the corresponding calls before the comparison.

| Instruction, relative to each component entry | RK Boot 1.32 (10.3.9.11) | RK Boot 1.33 (10.3.10.30) | RK Flasher 1.51 (10.3.10.30) |
| --- | --- | --- | --- |
| First unsigned comparison | `+0x18F0` | `+0x1C40` | `+0x0AB8` |
| Second unsigned comparison | `+0x1934` | `+0x1C94` | `+0x0B90` |
| Comparison in a separate helper | `+0x40D0` | `+0x4430` | `+0x31D0` |

The [flasher and loader headers](#preboot-and-flasher-header-handoff) are independent. In **RK Flasher 1.51**, a nonzero result from the call at `+0xBA4` leads to the diagnostic `no security chip?` and a self-branch at `+0xBBC`. This ties the cutoff to peripheral handling in the flasher as well as RK Boot. It does not show that the chip supplies the header word. The archive contains no named field or contrasting nonzero sample that identifies its units, explains the choice of 9,989 or establishes a hardware revision, production range or counter. The comparisons do not rank SD firmware copies.

##### Peripheral identification and early resets

The peripheral exchange matches Microchip's CryptoAuthentication command format. First the loader requests [revision information](https://onlinedocs.microchip.com/oxy/GUID-E8090678-FB6F-4FDB-B2FD-C019408533ED-en-US-2/GUID-4FC46CBF-F416-4833-8821-BE9C98F0D739.html) (opcode `0x30`, mode zero). The outer helper issues the next read without testing the returned revision. It requests 32 bytes from configuration address zero (opcode `0x02`) and joins bytes 0–3 and 8–12. Those nine bytes match the [documented device serial number layout](https://onlinedocs.microchip.com/oxy/GUID-0D9D3905-C601-42C6-96F8-E8127F9AD3FA-en-US-1/GUID-DB0AF53C-95E3-4461-93ED-538A6D0F7717.html). The layout alone cannot identify the precise chip model.

| Operation, RK Boot offsets | 1.32 | 1.33 |
| --- | --- | --- |
| Revision request helper | `+0x42EC` | `+0x4640` |
| Configuration read call | `+0x4298 → +0x7A58` | `+0x45EC → +0x7B74` |
| Collect four bytes then five bytes on success | `+0x42B4–0x42E0` | `+0x4608–0x4634` |
| Shared transaction calls wake routine | `+0x74A4 → +0x6F94` | `+0x76FC → +0x71EC` |
| First and second wake attempts | `+0x6F9C`, `+0x6FB8` | `+0x71F4`, `+0x720C` |
| Reset after two wake mismatches | `+0x6FD8 → +0x1C20` | `+0x7230 → +0x1F80` |

There are two distinct early failure paths in both versions.

1. **Wake response failure.** The wake routine compares four received bytes with `04 11 33 43`. A mismatch returns status `0xD0` from the attempt. The caller delays and tries once more. Two consecutive mismatches cause it to print `!!` and call the reset routine directly. This can happen during either transaction.
2. **Configuration read failure.** A nonzero status from the 32-byte read becomes a Boolean zero in the identification helper. Startup then calls the delay helper with 500,000 and requests reset. A zero read status leads to the nine-byte copy and a Boolean one. The early caller tests success of the read and performs no comparison against an expected serial number.

##### Global software reset

Both loader versions write `0xFDB9` to `0xFF44009C`. The Rockchip *RK3328 Technical Reference Manual*, Part 1, revision 1.1, §2.8.4 and the CRU register table identify this as `CRU_GLB_SRST_FST_VALUE` at CRU offset `0x9C`. The write requests the first global software reset. The following self-branch waits there if execution continues.

Six AArch64 simulations started at the instruction following the call to `+0x840`, with X0 set to zero, one or `0xFFFFFFFF` in each build. With the delay helper stubbed and register writes captured in memory, all six reached the self-branch after writing the reset value. These tests cover the return path only. They neither execute the callee nor model a physical reset.

**What this establishes about fallback.** The [SD reader](#gen2-reader-error-handling) reports errors to its caller. The startup code requests reset if `+0x840` returns normally. No traced path connects those events. The archive leaves open whether the loader retries the same image, tries another copy before returning, or retains any selection state across a reset. It also leaves open whether the highest build wins, how equal builds are ordered and whether one copy is reserved for recovery.

#### Startup paths to the BL31 wrappers

**Both builds contain a startup path that calls RK Boot `+0x840`.** The stored first instruction there does not decode as AArch64 in either build. This is the point where the forward trace stops. No verified edge connects `+0x840` to either [BL31 wrapper](#bl31-handoff-in-rk-boot-132-and-133).

| RK Boot offset or range | 1.32 (10.3.9.11) | 1.33 (10.3.10.30) |
| --- | --- | --- |
| Entry branch and startup branch | `+0 → +0x64`, `+0x80 → +0x1850` | `+0 → +0x64`, `+0x80 → +0x1BB0` |
| Pointer to the header at RAM address `0x1F000020` | `+0x7D90` | `+0x7EB0` |
| Region described by header fields `+0x28` and `+0x2C`, end excluded | `[0x570, 0x1610)` | `[0x570, 0x1970)` |
| Direct call into that region | `+0x1ADC → +0x840` | `+0x1E3C → +0x840` |
| Path if the call returns | `+0x1AE0 → +0x1C20`, loops at `+0x1C68` | `+0x1E40 → +0x1F80`, loops at `+0x1FC8` |
| Wrapper searched for incoming branches, inclusive | `+0x6F3C–0x6F90` | `+0x7194–0x71E8` |

At load base `0x1F000000`, the common call destination is `0x1F000840`. The header fields are absolute RAM bounds, shown above after subtracting the base. Neither field supplies the BL31 or BL33 entry address.

**Register state on entry to `+0x0840`.** The startup loop clears a separate RAM area in eight-byte stores. It includes the later BL31 parameter block and BL33 PC slot in both builds. The loop cannot account for changes at `0x1F000840`, which lies outside both cleared ranges.

| Observation | RK Boot 1.32 (10.3.9.11) | RK Boot 1.33 (10.3.10.30) |
| --- | --- | --- |
| Clear loop including setup, RK Boot offsets | `+0x1858–0x1890` | `+0x1BB8–0x1BF0` |
| Cleared RAM, end excluded | `[0x1F0080F0, 0x1F008490)` | `[0x1F008240, 0x1F0085E0)` |
| Header pointer loads and final header write | `+0x1AB8–0x1AD8` | `+0x1E18–0x1E38` |
| Link register after the call at the usual load base | `0x1F001AE0` | `0x1F001E40` |

Immediately before the call, both sequences load the header pointer `H` (initially `0x1F000020`) into X0 and X1. They read the 32-bit word at `H+0x30`, clear its upper four bits and store the result back. At the call, X0 still holds `H` and X1 holds the zero-extended result. The stored instructions do not establish which values the callee consumes. Assigning these values to BL31 and BL33 would apply the later wrapper's calling convention at the wrong call site.

The forward walk followed direct calls, their possible return paths and both outcomes of conditional branches from offset zero. Treating the header-defined region as opaque left only one unresolved destination, `+0x840`, in each walk. A separate scan of every aligned instruction in each stored image found no direct branch into the wrapper ranges. Neither wrapper entry appears as a little-endian 32-bit offset or load address anywhere in its image. The sole ordinary register-indirect call in each image is inside the wrapper itself.

Consequently, the source of incoming X0 (BL31) and X1 (BL33) remains unknown. The trace cannot establish whether the wrapper runs, which root partition Linux mounts or where the Miniserver executable resides. A runtime trace showing the caller and incoming registers at wrapper entry would resolve the address question. The mount and process evidence described above would still be needed to identify the filesystem and executable independently.

### Application search

The package license lists name Linux **4.19.76** in **11.0.4.29–12.0.2.24** and **4.19.241** in **13.0.7.26–17.3.12.11**. These entries identify listed software versions only. No corresponding entry was found in the four older packages. The shared boot dump identifies `MiniserverV2` and a Linux kernel boot command. A kernel load address does not give a file offset for the Miniserver process.

No expanded image contains an ELF signature or a validated standard Linux filesystem or kernel header in the formats checked. Three short matches illustrate why a magic value alone is insufficient.

| Firmware | File offset of match | Reason for excluding it |
| --- | --- | --- |
| 11.1.9.3 | `0x349072` | The apparent ARM64 Image header declares a size greater than the remaining image. |
| 16.1.11.6 | `0x2B02BAE` | The apparent big-endian SquashFS header gives an invalid block size and version. |
| 17.1.7.19 | `0x10DB005` | The apparent cramfs header declares 1,560,682,761 bytes, exceeding the image, and lacks the expected signature string. |

**Cross-check across 18 builds (10.3.11.21–17.3.12.11).** Every expanded image matched its SHA-256 entry in the [firmware index](csv/Gen2FirmwareLayout.csv). Exact ASCII and UTF-16LE searches found none of `root=`, `/dev/mmcblk`, `/sbin/init`, `ExecStart=`, `/bin/miniserver`, `/usr/bin/loxone`, `Kernel command line:` or `VFS: Mounted root`. These checks cover literal strings in the expanded images only. The separately extracted **10.3.11.27** and **11.1.9.3** flasher files match the same RK Flasher **1.51** byte for byte. Both contain the incomplete `root=/dev/mmcblk0p` prefix already attributed to RK Boot **1.33**.

The application location and internal packaging remain unresolved. No Gen2 instruction addresses can be assigned to the [Air Base senders](Legacy/LoxoneLinkLegacyExtensionAirBase.md#gen2-evidence-for-0x57-and-0x3a) from these headers.

## FAT32 container

The archived `LOXONE_SD.cdr` is a **2,002,714,112-byte** Gen1 disk with **10.0.9.24** and **10.2.3.26** firmware headers. Its FAT32 boot sector is at LBA 0. The BPB specifies 3,911,551 sectors, 32 reserved sectors, one 955-sector FAT and 32 sectors per FAT cluster. The FAT cluster size and the LXF allocation unit are independent even though both are 16 KiB here.

| Disk LBA interval | Contents |
| --- | --- |
| `[0, 32)` | Reserved FAT sectors. The boot sector at 0 matches its backup at 6. |
| `[32, 987)` | FAT. |
| `[987, 1019)` | FAT root directory with volume label `LOXONE_SD` and the contiguous file `LOXONE1.FS`. |
| `[1019, 1024)` | First five sectors of the file. Sector 1019 matches FSInfo sector 7, followed by four zero-filled sectors. |
| `[0x400, 0x10405)` | Firmware area. |
| `[0x10405, 0x3BAF05)` | LXF volume, 3,844,864 sectors or 120,152 clusters. |
| `[0x3BAF05, 0x3BAF3B)` | 54 sectors remaining inside the file. A further 68 sectors follow the file on the disk. |

The file spans `0x3BAB40` sectors (2,002,157,568 bytes). Sectors 1, 7 and 1019 have identical private layout words. The FAT free-count and next-free words at `0x1E8` and `0x1EC` differ between sector 1 and the other two copies.

## Finding the firmware and volume

In **10.0.9.24 – 17.3.12.11**, `CLxFsHardware.Init` first reads LBA 1. It checks three little-endian 32-bit signatures at offsets `0x000` (`0x41615252`), `0x1E4` (`0x61417272`) and `0x1FC` (`0xAA550000`). If the sector is readable but the signatures fail, it reads LBA 0, copies the first MBR entry’s start and length at `0x1C6` and `0x1CA`, and checks partition start plus one. The routine has no search through later partitions or backup FSInfo sectors. A failed initial sector read returns failure directly. This describes the Gen1 filesystem driver, independently of bootloader policy.

| FSInfo offset | Little-endian word | Archived value |
| --- | --- | --- |
| `0x1CC` | File start relative to FAT volume | `0x3FB` |
| `0x1D0` | Image area relative to file start | `5` |
| `0x1D4` | LXF start relative to image area | `0x10005` |
| `0x1D8` | Exclusive LXF end relative to image area | `0x3BAB05` |
| `0x1DC` | Matches sectors per cluster. Gen1 `Mount` derives cluster count by shifting the sector count right five bits. | `0x20` |
| `0x1E0` | Transaction mode passed to `Mount`. Mode 2 selects 16 pairs, other values select one. | `0` |

    file_LBA  = volume_LBA + word[0x1CC]
    image_LBA = file_LBA + word[0x1D0]
    LXF_LBA   = image_LBA + word[0x1D4]
    LXF_count = word[0x1D8] - word[0x1D4]

### Reading a Gen1 archive

Run [parseLoxoneSD.py](Code/parseLoxoneSD.py) from a directory containing `LOXONE_SD.cdr.zip` with member `LOXONE_SD.cdr`. It prints firmware headers, journal fragments, reachable metadata and absolute allocation ranges. It models metadata recovery in memory before following links. It never writes to the image or extracts file contents.

The parser follows the [Gen1 recovery paths](csv/LXFRFlushGen1.csv) in all 21 sampled builds from **10.0.9.24 through 17.3.12.11**. The journal listing includes CRC-valid fragments from inactive pairs. Only the selected pair affects traversal.

1. Mode 0 uses sectors 0–1. Mode 2 examines the first sector of each of 16 pairs. Among `LXFT` tags the largest 16-bit sequence wins, with the earliest pair winning a tie and pair 0 the default when no sequence exceeds zero. This comparison uses ordinary unsigned order, independently of metadata versions.
2. Selection precedes CRC validation. Read up to 98 references per fragment and stop at the first zero. Only a full first list requires a second fragment. If a required fragment has the wrong type or CRC, the parser warns and discards all pending cleanup for this journal. It does not fall back to another pair.
3. For each distinct zero-flag reference, `Recovery: exclude version …` identifies the pair and the transaction version to ignore. The version comes from the first fragment even for references in the second. Nonzero flags require no rollback of data sectors.
4. Before following a link, reject CRC-invalid copies and copies matching the pending version for that pair. Compare any remaining copies using the [metadata read rule](#system-records). A committed size change remains visible once the pending list has been cleared.

The reader stops on an invalid metadata reference or a reachable pair with no surviving copy. It does not attempt repair, journal clearing, formatting or restoration of overwritten file data. The [synthetic regression tests](Code/tests/test_sd_image.py) cover fixed and rotating lists, interrupted updates, checksum failures and version comparisons.

For the archived disk, the reachable tree has **25 directories including the root**, **160 files**, 375 directory extension pairs and 2,400 file extension pairs. An independent scan of the full LXF area found 238 CRC-valid file pairs. The 78 additional pairs were outside the root traversal. A valid checksum establishes neither current membership nor recoverability.

## Firmware image area

### Gen1 boot order and fallback

**The archived AT25 loader tries the newer of B and C first, chooses C on a tie and uses A as the last resort.** A, B and C are labels used here for the three positions in ascending LBA order. The loader reads all three headers in that order before choosing a payload. A higher build number in A never gives it priority.

| Slot | Sector relative to image area | Header LBA on archived card | Archived build | Loader mask |
| --- | ---: | ---: | --- | ---: |
| A | `0` | `0x400` | 10.0.9.24 | `1` |
| B | `0x4000` | `0x4400` | 10.2.3.26 | `2` |
| C | `0x8000` | `0x8400` | 10.2.3.26 | `4` |

The 8 MiB spacing is fixed in the sampled code. The base depends on FSInfo. The sector at relative `0xC000` is zero on this card and the selector never examines it as a fourth header.

**Scope.** The 12 KiB AT25 file matches the prefix of the 512 KiB dump. They provide one loader sample. At flash offset `0x20` it carries `0xFEEDBEEF` followed by decimal build `6011021` at `0x24`, rendered **6.1.10.21** using the Miniserver build convention. The offsets below are file offsets in that dump. The separate [application survey](csv/Gen1BootSlots.csv) covers **10.0.9.24–17.3.12.11**. It cannot identify the installed flash revision on each board.

#### Selection and validation in loader 6.1.10.21

1. At `0x083C–0x09F4` the loader initializes the card and reads LBA 1. If its three FSInfo signatures fail, it reads the first partition start from MBR `+0x1C6`, rejects values above 500,000 sectors and checks the partition's sector 1. An initial read failure returns immediately. The image base is the volume start plus FSInfo words `+0x1CC` and `+0x1D0`.
2. At `0x09F8–0x0AC4` it reads the three headers into a shared buffer, copies seven words per slot and replaces the seventh word in RAM with the slot mask. The header calls do not branch on the read result. The subsequent tests use the buffered magic and a nonzero payload sector count. A header I/O error therefore cannot be assumed to exclude a slot cleanly.
3. At `0x0AC8–0x0D68` it compares the unsigned build words only when both B and C qualify. If B is strictly newer, the order is B → C → A. Otherwise it is C → B → A. If only one of B and C qualifies, it precedes A. Each payload begins one sector past its header.
4. At `0x06D0–0x082C` a payload read error or a mismatch of the full-sector XOR rejects that candidate. The loader can try the next slot in the same pass. A successful read places the compressed bytes at `0x21000000`.
5. At `0x0E94–0x0EF0` it calls the decoder at `0x0134` with the compressed byte length and output address `0x20000000`. A length mismatch records the slot mask and starts a fresh selection pass. On a match, control returns to `0x00CC`, which jumps to `0x20000000`.

The mask at `0x00201E44` is cleared at startup (`0x00AC–0x00C0`). During retries, mask values `0x02` and `0x04` suppress B and C by clearing their local counts. The A test ignores mask value 1. If all payloads fail, the outer loop goes through its delay and repeats. With persistent failures and unchanged headers, the loader keeps trying A. This is a RAM retry state. The trace establishes no persistent failure counter or automatic rollback after the application has started.

#### Checks against the archive

With the archived card supplying the sectors, the emulated loader read LBAs 1, `0x400`, `0x4400` and `0x8400`, then loaded 6,905 payload sectors from `0x8401`. The output matched **10.2.3.26** byte for byte. Simulating a read error at `0x8401` selected B and produced the same binary. A second read error at `0x4401` selected A and reproduced **10.0.9.24**. The emulator stopped before executing the application.

The [12 synthetic cases](csv/Gen1BootOrder.csv) use deliberately small build numbers with A always newest. `empty` means zero payload sectors, `magic` a different header tag, `read` a payload I/O error, `xor` a checksum mismatch and `length` a decoded size mismatch. Payload attempts exclude header reads. The two retry cases stop after three passes for observation. The loader has no such three-pass limit. Card I/O, peripheral initialization and delays were simulated. No live board was tested.

### Gen1 card formatting in Loxone Config

**Formatting writes slot A first. Reformatting can replace its firmware, even if A already contains a newer build.** All [14 Config executables](csv/Gen1ConfigSlots.csv) from **10.0.9.24 through 17.3.12.11** use the same buffer for A, B and C without comparing the existing builds at this stage. No separate A-only update was found. The archived card's **10.0.9.24** in A and **10.2.3.26** in B and C are consistent with a format followed by an application update and copy repair. The card alone cannot establish that history.

1. Config computes the image base in 512-byte sectors relative to the FAT volume by adding the FSInfo fields at `+0x1CC` and `+0x1D0`. In **17.3.12.11**, the code at file offset `0x13AE6F` rounds the file start up to a 64-sector boundary and records the difference in the second field. Add the volume start once to obtain the disk LBA.
2. Config prepares one [header and compressed payload](#gen1-firmware-header). In **17.3.12.11**, compression starts at buffer offset `0x200` (call at `0x13AFA9`). The header includes the build and the XOR over the padded payload. The writer takes the payload sector count at `+4` **plus one** for the header.
3. For every archived Gen1 image the destinations are the base, base `+0x4000` and base `+0x8000`. Each call writes only the image's sector count. A failed call stops the sequence. There is no rollback in this block, so a failed B or C write can leave A already replaced.

The three calls are at `0xC3B38`, `0xC3B76` and `0xC3BB1` in **10.0.9.24** and `0x13B122`, `0x13B165` and `0x13B1A8` in **17.3.12.11**. In the latter, `0x13B390` converts sector positions and lengths to bytes before `SetFilePointer` and `WriteFile`. The table gives the magic literal's file offset, three call sites, writer entry and both I/O calls for each version.

**Size boundary.** Config switches to a stride of `0x20000` sectors only when the sector-aligned image including its header exceeds 16 MiB. This test uses the stored size. Even **17.3.12.11** takes only 15,396 sectors including the header despite expanding to over 17 MiB. All [21 archived images](csv/SDGen1Headers.csv) fit the ordinary 8 MiB spacing. The alternate branch provides no evidence that loader **6.1.10.21** supports larger slots.

The compiled write sequences ran with simulated sector I/O in all 14 versions. Six cases per version covered 2 KiB, exactly 16 MiB and 16 MiB plus one sector, then a failure at each of the three calls using the small image. The tests checked the buffer address, sector count, destinations, order and exit path. The large cases tested address arithmetic only. No SD card was written.

#### LoxoneFormat.exe and the three Gen2 copies

The [13 standalone formatters](csv/Gen1FormatTrace.csv) from **11.0.4.29 through 17.3.12.11** contain a DiskPart script for an MBR primary partition and a quick FAT32 format labelled `LOXONE-SD`. Config itself constructs the Gen1 headers and writes the slots. The **10.0.9.24** archive supplies Config alone for this comparison.

The standalone three-copy routine opens **partition 2** and divides its byte size by three, then shifts right nine bits to get a sector stride. It writes the same image at partition-relative sectors zero, one stride and two strides, checking each result before continuing. On the archived Gen2 layout, 384 MiB gives a 128 MiB stride (`0x40000` sectors). Applying that formula to the Gen1 image area would give incorrect addresses.

In **11.0.4.29** and **11.0.5.5** the calls are at file offsets `0x558E`, `0x559D` and `0x55AF`. **12.0.2.24** is the first sampled version with a `0xFEEDFEED` comparison in this path. In **17.3.12.11** the partition number is at `0x4594`, the divisor at `0x45AC`, the comparison at `0x4692` and the writes at `0x47BA`, `0x47CE` and `0x47E5`. The table records the MBR script reference operand separately from this partition writer. Blank comparison entries indicate that the comparison was absent.

### Gen1 application updates and copy repair

All [21 Gen1 application builds](csv/Gen1BootSlots.csv) from **10.0.9.24 through 17.3.12.11** have separate routines for installing an incoming image and maintaining a second copy of the running build. Both read A, B and C. Neither routine selected A as a write destination. The [Config formatting path](#gen1-card-formatting-in-loxone-config) writes all three slots independently of these routines.

#### Choosing the update destination

`DoUpdateMiniserver` passes the incoming build at header `+8` to `FindBootImageForWrite`. The following rules are evaluated from top to bottom. Comparisons use the stored build numbers, including before the magic tests.

| First matching condition | Update action |
| --- | --- |
| B and C both newer than incoming | Clear C's 512-byte header, then select B. |
| Only B newer than incoming | Select B. |
| Only C newer than incoming | Select C. |
| C equals incoming or C has the wrong magic | Select C. |
| B equals incoming, B has the wrong magic, or B is older than C | Select B. |
| Otherwise | Select C. This includes two equally old valid copies. |

For **17.3.12.11**, see the selector at `0x3CFC84` and its call at `0x3E8AB0`. The update path writes the selected range from the header through the final payload sector twice, first with a clearing buffer (`0x3E8B48`), then from the update file (`0x3E8CB8`). It reads back sectors at `0x3E8E00` and compares 512 bytes at `0x3E8E24`. This installation order differs from the maintenance copy below.

#### Maintaining the second copy

`MainLoop` calls `HandleBootImages` at two sites (`0x3F5598` and `0x3F6868` in **17.3.12.11**). A recognized header newer than the running build in **any** of the three positions causes the routine to report the newer build and skip copying. Otherwise, when exactly one of B and C contains the running build with a nonzero sector count, it can supply the other slot. Two matching builds need no copy. With no matching B or C, A is never promoted by this routine.

The maintenance routine writes a temporary destination header with `0xDEADBEEF` at `+0` and the incremented attempt count at `+4`. It copies payload sectors 1 through the recorded count, writes the source header last, then compares source and destination from sector 0 through the final payload sector. A simulated comparison failure restored the temporary marker. Stored counts 0, 1 and 2 allowed attempts 1, 2 and 3. Count 3 stopped further copying. **This limit applies to copy repair only.**

In **17.3.12.11** the four write sites are `0x3E9C28` (marker), `0x3E9D28` (payload), `0x3E9E14` (header) and `0x3E9FF8` (restore marker). The version table lists equivalent sites for each build. Tests ran the compiled selector and maintenance routines with simulated sector I/O, two-sector payloads, different build orderings, missing headers, retry counts and comparison failures. A matching build number alone does not establish that the loader has checked the payload on that card.

### Gen1 firmware header

In all [21 Gen1 headers](csv/SDGen1Headers.csv), the payload count is the compressed byte length rounded up to sectors. The 512-byte header is additional. **17.3.12.11** has 7,881,918 compressed bytes in 15,395 sectors, leaving 322 bytes of padding and 988 unused sectors in the slot. The stream expands to 18,030,228 bytes.

The first six little-endian 32-bit words of the header sector describe the image.

| Offset | Description |
| -----: | :---------- |
| 0x000  | Magic value, always `0xC2C101AC`. Used to validate the header. |
| 0x004  | Payload sectors, rounded up to 512 bytes, excluding the header in all 21 samples. |
| 0x008  | Decimal firmware build number, e.g. `10020326` for **10.2.3.26**. |
| 0x00C  | XOR of all 128 little-endian words in every payload sector, including padding. The header itself is excluded. |
| 0x010  | Size of the compressed firmware in bytes. Used for decompressing the data. |
| 0x014  | Size of the uncompressed firmware in bytes. Used after decompression to validate the success of the decompression. |

The sector count governs reading and XOR. The compressed byte count governs decoding. All [21 packaged payloads](csv/Gen1BootDecode.csv) from **10.0.9.24 through 17.3.12.11** had zero-filled padding and matched the full-sector XOR. Running the **6.1.10.21** decoder at the original input and output addresses reproduced each expanded application byte for byte, including the 18,030,228-byte **17.3.12.11** image. This tests the decoder independently of board initialization and application startup.

### Compression of the firmware

The following Python 3 example decodes a valid compressed byte stream.

    def FDecompress(compressedData):
      destBuffer = bytearray()
      index = 0
      while index < len(compressedData):
        packageHeaderByte = compressedData[index]
        index += 1
        if packageHeaderByte > 0x1F:
          byteCount = packageHeaderByte >> 5
          if byteCount == 7:
            byteCount += compressedData[index]
            index += 1
          byteCount += 2
          byteOffset = ((packageHeaderByte & 0x1F) << 8) + compressedData[index]
          index += 1
          backindex = len(destBuffer) - byteOffset - 1
          while byteCount > 0:
            destBuffer.append(destBuffer[backindex])
            backindex += 1
            byteCount -= 1
        else:
          while packageHeaderByte >= 0:
            destBuffer.append(compressedData[index])
            index += 1
            packageHeaderByte -= 1
      return destBuffer


## Loxone File System (LXF)

The Gen1 filesystem uses checksummed metadata and a transaction journal. The observations below apply to the sampled Gen1 firmware **10.0.9.24 through 17.3.12.11** unless a specific card or release is named.

### Clusters

One cluster is 32 sectors (16 KiB). LXF sector references are relative to the LXF base, even for cluster-aligned data. To locate sector `s` on the card, use `(LXF_LBA + s) × 512`. To locate cluster `c`, substitute `32 × c` for `s`.

#### Reserved Clusters

| Cluster | LXF sectors | Function |
| --- | --- | --- |
| 0 | 0–31 | Transaction journal. In mode 0 the first two sectors are active. Mode 2 rotates among 16 pairs. |
| 1 | 32–63 | Root directory pair at 32–33 followed by directory extensions. |
| 2 onward | Starting at 64 | Allocation pairs rounded up to whole clusters. The archived 2 GB card reserves clusters 2 and 3. |

The allocation bitmap and the linked records determine where files and directories reside. A scan that assumes all metadata precedes all file data can miss records.

### System records

A system record is one 512-byte sector. The header uses little-endian words. For example, the numeric type `0x4C584646` is displayed as `LXFF` and stored as bytes `46 46 58 4C` (`FFXL`).

|   Offset    | Description |
| ----------- | :---------- |
| 0x000-0x003 | 32-bit type, which defines what the sector contains. 7 types are defined. |
| 0x004-0x007 | Upper 32 bits of the version for this sector |
| 0x008-0x00B | Lower 32 bits of the version for this sector |
| 0x00C-0x00F | Link to the next sector, following this sector |
| 0x010-0x1FB | Data, depending on the sector type |
| 0x1FC-0x1FF | CRC32 over sector bytes `0x000–0x1FB` inclusive |

Ordinary metadata uses pairs at even LXF sector `s` and `s + 1`. The version is `(high << 32) | low`, with the **high word first**. Each word individually uses little-endian byte order. Validate each copy independently, then compare versions as described below. A zero link terminates a chain. Transaction sectors have different rules because a transaction can span both halves of a pair.

**Choosing a copy for a read.** Across the 21 Gen1 and 14 Config builds (**10.0.9.24–17.3.12.11**), two valid copies with equal nonzero versions selected the even sector. A nonzero version won over zero. For nonzero versions the comparison uses the sign of a 32-bit subtraction of the high words, then of the low words if the high words match. On Gen1 **17.3.12.11**, see `CompareSectorVersion` at `0x30E4D8` and the read branch at `0x30F334`.

The [archive parser](Code/parseLoxoneSD.py) matches the observed read choices in [Gen1](csv/LXFRFlushGen1.csv) and [Config](csv/LXFRFlushConfig.csv) from **10.0.9.24 through 17.3.12.11**. For high/low `1/0` versus `0/0xFFFFFFFF`, the first copy wins. With both high words zero and low words 1 and `0xFFFFFFFE`, the first copy also wins because the low-word subtraction wraps to 3. At a difference of exactly `0x80000000` the sign bit is set in either direction, so the second copy wins. Preserve the even/odd operand order.

The CRC is the value returned by `binascii.crc32(sector[:508])`, stored little-endian. Raw file data has no corresponding per-sector LXF header or CRC.

| Type | Name | Description |
| ---- | ---- | :---------- |
| LXFF | File | First record of a file, 86 cluster references (1.34375 MiB). |
| LXFE | File Extension | 123 more cluster references per extension (1.921875 MiB). |
| LXFD | Directory | First record of a directory with up to 44 entries. |
| LXFC | Directory Extension | Additional records to add up to 61 entries to a directory |
| LXFT | Transaction | Journal sectors with up to 98 entries each |
| LXFA | Allocation | Large bitmaps used to track if a cluster is used or free |
| LXFR | File with restricted allocation | The write path accepts overwrites within existing capacity. `AddFileCluster` rejects additional clusters. |

### How LXFR differs from LXFF

All [21 Gen1 builds](csv/LXFRGen1.csv) from **10.0.9.24 through 17.3.12.11** have the same distinction. `LXFR` (`0x4C584652`, bytes `52 46 58 4C`) describes a file that can be read using its existing allocation. The firmware refuses to add clusters. Treat the record as a file when extracting data and preserve its type.

| Gen1 operation | Result | 17.3.12.11 binary offsets |
| --- | --- | --- |
| `Check` and `GetFileCluster` | Both types pass the file test and share the timestamp, size and cluster lookup paths. | `0x31136C`, `0x3106F0` |
| `LoadInfo` | Clears the first word of the returned information structure. `LXFF` sets it to 1. `LXFR` leaves it zero and joins the same successful file path. This flag is in memory. | `0x3104E8`, `0x310540–0x310548` |
| `AddFileCluster` | `LXFF` enters the allocation path. `LXFR` branches directly to a zero return. | `0x313BCC`, `0x313C70` |
| `CreateFile` | Supplies `LXFF` for a new file. | `0x314D7C` |

A search for literal `LXFR` misses two of these decisions. Both `LoadInfo` and `AddFileCluster` construct the tag by adding 12 to `LXFF`. The [14 Config executables](csv/LXFRConfig.csv) from **10.0.9.24 through 17.3.12.11** also compare both tags. The Config offsets point to the `LXFR` immediate in the executable file.

#### Where the record type comes from

Across all [21 Gen1 builds](csv/LXFRWrite.csv) and [14 Config executables](csv/LXFRConfigWrite.csv) from **10.0.9.24 through 17.3.12.11**, the shared creation routine takes a type argument. Each binary has two identified direct callers. One supplies `LXFF` for a file and the other supplies `LXFD` for a directory. Neither supplies `LXFR`. The tables give binary file offsets for each version, including calls implemented as tail jumps.

| Binary | File caller | Directory caller | Shared routine and primary tag store |
| --- | --- | --- | --- |
| Gen1 17.3.12.11 | `0x314D80` | `0x314D38` | `CreateDirOrFile` at `0x314858` saves R2 in R9 and writes its four bytes starting at `0x314AF0`. |
| Config 17.3.12.11 | `0x153BE6` | `0x153BD6` | `0x1539B0` saves R8D in R13D and stores it at record offset zero at `0x153AAC`. |

The extension records initialized here are `LXFE` for files and `LXFC` for directories. No conversion of an existing file to `LXFR` was identified. The original producer and the meaning of the letter `R` remain unknown. Neither archived card yielded a valid example.

#### Can an existing LXFR file be overwritten?

**Yes, at the filesystem write layer.** The same tests produced identical sector contents for `LXFR` and `LXFF` within existing capacity in every Gen1 and Config build above. The distinction matters when a write needs another cluster. The tests used the compiled routines with synthetic records because no example was available on disk.

On Gen1, `CFileHandle.Open` checks an existing descriptor with `IsDir`, which tests for `LXFD`. A missing file can be created with flag `0x1000`. For an existing file, `(flags & 0x3000) == 0x1000` sets the size to zero and `0x2000` selects a seek to the end. `CFileHandle.Write` requires a descriptor, a filesystem and a nonzero `flags & 3`. The `LoadInfo` flag above does not gate this write. On **17.3.12.11**, see `0x30AE84–0x30AF54` and `0x30B06C–0x30B0B4`.

The initial write-only emulation used a 512-byte file and one 16,384-byte cluster at relative sector 256. Its simulated cache used 32 as a placeholder descriptor. On a formatted card sector 32 belongs to the root directory. Write four bytes at the indicated zero-based position. Offsets in the last column are absolute within the metadata sector.

| Position | Data transaction for LXFR | Cached file size (`+0x9C`) and capacity (`+0xA0`) |
| ---: | --- | --- |
| 508 | Replaces bytes 508–511 of sector 256. | 512 and 16,384, unchanged |
| 20 | Replaces bytes 20–23 of sector 256. Other buffered bytes survive. | **24** and 16,384. The old tail lies beyond the new logical end. |
| 512 | Writes bytes 0–3 of sector 257 in the same cluster. | 516 and 16,384 |
| 16,384 | Allocation fails. The write returns zero and queues only metadata. | **16,388 and 32,768** despite the failure |

**An interior write can shorten the file.** The size passed to `SetFileSize` is the write position plus the requested length. On the failure path, Gen1 **17.3.12.11** saves the allocation result at `0x313F7C`, updates both cached fields and calls `AddTransaction` at `0x313FDC` before returning failure. A larger cached maximum therefore cannot establish that the corresponding data clusters exist.

The offline emulation entered Gen1 at `CFileHandle.Write` with a prepared handle and Config at its filesystem write routine. It ran the size, allocation decision, cluster lookup and partial-sector write logic. The test supplied a cache miss for the data buffer, simulated sector reads, memory and runtime services, and captured transaction requests. In **17.3.12.11** the read, copy and queue calls are `0x313DF0`, `0x313E14`, `0x313E3C` on Gen1 and `0x156496`, `0x1564D0`, `0x1564E0` in Config. The following tests continue from the write call through close, flush and a fresh metadata read.

#### What survives a completed flush?

**Both the overwrite and the erroneous size increase survive a successful flush and reload in the sector model.** The result was identical in [all 21 Gen1 builds](csv/LXFRFlushGen1.csv) and [all 14 Config executables](csv/LXFRFlushConfig.csv) from **10.0.9.24 through 17.3.12.11**. A failed allocation can leave a CRC-valid record whose size and stated capacity exceed the space described by its cluster list.

The flush tests used a synthetic file metadata pair at sectors 128 and 129, outside the reserved root cluster. The initial copies had versions 9 and 8. The active transaction used version 10 and journal sector 0. Each run started with the same 512-byte file and one allocated cluster at sector 256. The table shows the order of sector writes requested by the compiled routines, using LXF-relative sector numbers. The two writes to sector 0 publish the pending list and then clear it.

| Four-byte write position | Sector write order | Result after clearing the cache and reading the pair again |
| ---: | --- | --- |
| 508 | 0 → 256 → 129 → 0 | New final four bytes, size 512. The close timestamp causes a metadata write even though the length stayed constant. |
| 20 | 0 → 129 → 256 → 0 | New bytes at 20–23, size 24. Bytes 24–511 remain in the sector beyond the logical end. |
| 512 | 0 → 129 → 257 → 0 | New first four bytes in sector 257, size 516, capacity 16,384. |
| 16,384 | 0 → 129 → 0 | Write returned zero. Size 16,388 and capacity 32,768 survived. The second cluster pointer was still zero. No data sector was written. |

The tests executed the binaries against an in-memory sector store. They used the compiled cache lookup, version comparison, transaction, CRC and flush code with simulated device I/O, runtime services and containers. Each run checked the journal and metadata CRCs, discarded the cached pair and read both copies back through the binary's cache routine. It selected sector 129 at version 10. The data checks compared the emitted 512-byte sectors with the expected contents. No physical SD card, controller cache or power-loss behavior was tested.

On Gen1 a write that reaches `WriteFile` sets the handle's dirty flag even when zero bytes are returned. Both `CFileHandle.Flush` and `CFileHandle.Close` can dispatch a dirty handle to the filesystem close routine. It updates the modification timestamp, queues the metadata and calls `Flush`. A repeated request for the same sector with the same buffer pointer, including a null metadata pointer, does not add a second entry. This explains why the unchanged-length case writes data first and the size-changing cases write metadata first. The Config tests invoked the corresponding filesystem close routine explicitly. The timing of that call in individual Config workflows was outside the test.

| Path in 17.3.12.11 | Gen1 binary offset | Config executable offset |
| --- | --- | --- |
| Queue routine | `0x312478` | `0x152940` |
| Close calls flush | `0x3154FC` | `0x153069` |
| Flush starts | `0x311D70` | `0x154060` |
| Write pending journal | `0x311ED8` | `0x1541B1` |
| Write selected metadata copy | `0x312094` | `0x1542E6` |
| Clear first journal sector | `0x3121E0` | `0x154404` |

Across the sampled versions the Gen1 sector writer calls `CSD.WriteBlock`. The Windows writer uses `SetFilePointer` and `WriteFile`. In **17.3.12.11** the respective call sites are `0x315A54`, `0x156EC6` and `0x156F11`. These downstream calls were traced statically. The two CSVs list the offsets for each version, including alternative sector-write sites within flush.

**A device write error is a separate failure.** In all 35 binaries, returning failure from the simulated sector writer and dropping either the data write at position 508 or the metadata write at position 20 or 16,384 still led to a journal-clear request. An empty journal alone cannot confirm successful storage. The failed-allocation result in the table assumes the subsequent metadata write succeeded.

The [19 expanded Gen2 images](csv/SDGen2.csv) (**10.3.11.21–17.4.12.22**) and [13 available LoxoneFormat executables](csv/SDConfig.csv) (**11.0.4.29–17.3.12.11**) yielded no literal `RFXL`, `FFXL` or `LXFR` byte sequences. This scan cannot rule out computed tags or code inside packaged components. The Gen2 application write path remains unverified.

The following type-specific tables use **payload offsets** from sector byte `0x010`. The 492-byte payload ends at relative `0x1EB`. See [Gen1 filesystem evidence](csv/FilesystemServer.csv) and [the parser](Code/parseLoxoneSD.py).

### File record

|      Offset |          Name | Description |
| ----------- | ------------- | :---------- |
| 0x000-0x07F | name      | 128-byte name field. `CreateDirOrFile` limits the name to 127 bytes. |
| 0x080-0x083 | parent sector | Parent directory’s LXF sector. Children of the root store `0x20`. The root itself has no parent and stores zero. |
| 0x084-0x087 | creation timestamp | Creation time in seconds since 2009-01-01. |
| 0x088-0x08B | modification timestamp | Seconds since 2009-01-01. The close path calls `GetCurDateTimeForFS` and `Flush`. The filesystem also has an explicit `SetFileTime` operation. |
| 0x08C-0x08F | file size     | Size of the file in bytes |
| 0x090-0x093 | maximum file size | Capacity used for the allocation check, typically rounded up to 16 KiB. After a failed allocation, check actual cluster pointers before relying on this field. |
| 0x094-0x1EB | cluster list  | 86 little-endian sector numbers pointing to the starts of data clusters. |

### File extension record

The header link at sector offset `0x0C` points to the next metadata pair. The first 86 data references are in the primary `LXFF` or `LXFR` record. For a zero-based cluster index `k ≥ 86`, use `divmod(k - 86, 123)` to obtain the extension index and slot. The 16 pairs in one metadata cluster can describe `86 + 15 × 123 = 1,931` clusters, or **30.171875 MiB**. This is a capacity per metadata cluster. Follow the links for longer chains. The 2 GB card has all 15 extension pairs linked even for small files, so use the file size for the logical end of data.

|      Offset |          Name | Description |
| ----------- | ------------- | :---------- |
| 0x000-0x1EB | cluster list  | 123 little-endian sector numbers pointing to the starts of data clusters. |

### Directory record

A directory doesn't have data, but is instead a list of file and directory references. It is similar to files with a record and extension records. The file system starts with a root directory, which does not have a parent sector. This root always starts at sector 32.

|      Offset |          Name | Description |
| ----------- | ------------- | :---------- |
| 0x000-0x07F | name      | 128-byte name field. `CreateDirOrFile` limits the name to 127 bytes. |
| 0x080-0x083 | parent sector | Parent directory’s LXF sector. Children of the root store `0x20`. The root itself has no parent and stores zero. |
| 0x084-0x087 | creation timestamp | Creation time in seconds since 2009-01-01. |
| 0x088-0x137 | name hash     | 44 hash values over the names of the file/directory to allow quicker access |
| 0x138-0x1E7 | child sectors | 44 sector references to file or directory metadata pairs. |

The two arrays have matching indexes. A zero child reference denotes an unused entry. Check the full name after a hash match. The hash uses the stored name bytes up to the first NUL, excluding the terminator.

    hash = (CRC32(name_bytes) & 0xFFFFFF) | (len(name_bytes) << 24) | (isDirectory << 31)

Bits 0–23 hold the low CRC bits, bits 24–30 hold the byte length and bit 31 marks a directory. All **184 occupied entries** on the Gen1 card matched this calculation. Converting the name to lowercase first matched only 60. The last four payload bytes at `0x1E8–0x1EB` are outside both arrays.

### Directory extension record

One metadata cluster holds 44 primary entries plus 15 extensions of 61 entries each, for **959 entries**. The final four payload bytes are outside the arrays here as well.

|      Offset |          Name | Description |
| ----------- | ------------- | :---------- |
| 0x000-0x0F3 | name hash     | 61 hash values over the names of the file/directory to allow quicker access |
| 0x0F4-0x1E7 | child sectors | 61 sector references to file or directory metadata pairs. |


### Allocation record

The allocation chain begins at LXF sector 64. Each record describes a consecutive range of clusters.

|      Offset |          Name | Description |
| ----------- | ------------- | :---------- |
| 0x000-0x003 | available clusters | available clusters in this record |
| 0x004-0x1EB | bitmap        | 122 32-bit values used as a bitmap |

Each `LXFA` pair covers 122 × 32 = 3,904 clusters (61 MiB). Cluster `c` uses record `c // 3904`, word `(c % 3904) // 32` and bit `c % 32`, counted from the least significant bit. A set bit marks an allocated cluster. Include bit 31 of every word.

Across all 21 Gen1 builds, `Mount` divides the sector count by 124,928 and adds one even for exact multiples. It rounds the two sectors per record up to whole clusters.

    cluster_count = sector_count // 32
    record_count = sector_count // (32 * 3904) + 1
    allocation_clusters = (2 * record_count + 31) // 32

For `0x3AAB00` sectors, 31 pairs occupy LXF sectors 64–125, with sectors 126–127 left over. Only **3,032** of the final bitmap’s 3,904 bits address real clusters. It has 2,443 zero bits but only **1,571 free clusters**. Exclude the 872 out-of-range bits before checking the free count.

The archived card’s 120,152 clusters reconcile exactly. There are 117,790 free and 2,362 allocated. The latter comprise 2,174 file-data clusters, 185 file and directory metadata clusters including the root, two allocation clusters and one journal cluster.

### Transaction record

`CLxFsFileSystem.Mount` selects one transaction pair for the archived mode 0. Mode 2 selects 16 pairs. A pair holds up to **196 entries** in two sectors. A new distinct entry arriving with 196 already queued triggers a flush before insertion. The second sector can still contain an older list after the first has been cleared.

| Payload offset | Size | Description |
| --- | ---: | --- |
| `0x000–0x187` | 392 | 98 little-endian sector references. Zero terminates the active list. |
| `0x188–0x1E9` | 98 | One byte per reference. `AddTransaction` stores 1 for a non-null buffer and 0 otherwise. `InitTransaction` queues the zero-flag entries for cleanup. |
| `0x1EA–0x1EB` | 2 | Pair sequence at sector offset `0x1FA`, distinct from the 64-bit version at sector offsets 4 and 8. |

**The terminator can require a second sector.** The following boundaries were tested in all 21 Gen1 and 14 Config builds (**10.0.9.24–17.3.12.11**) by queueing distinct metadata references. Counts below describe the pending journal before any file-sector writes.

| Entries | First sector | Second sector |
| ---: | --- | --- |
| 97 | 97 references and a zero | Untouched |
| 98 | 98 references | Starts with zero |
| 99 | 98 references | One reference and a zero |
| 195 | 98 references | 97 references and a zero |
| 196 | 98 references | 98 references, no room for a terminator |

For an empty queue, `Flush` returns without publishing a journal. With pending entries, flag 1 directs flush to the buffered data sector. Flag 0 directs it to the metadata pair. The list stores references and flags, with no backup of the previous data bytes.

### Transaction sequence and recovery

In all 21 Gen1 builds, `CreateNewVersion` increments the low word and carries into the high word on wrap. When the low 12 bits of the incremented value equal `0xFFF`, it calls `CreateNewRootOffset`. With only one pair this returns immediately. With multiple pairs it advances cyclically, copies 1,024 bytes, increments the 16-bit sequence and maps `0xFFFF` to 1. This rotates the transaction location. The filesystem’s root directory stays at sector 32.

`CreateRootOffset` examines the first sector of each candidate pair and compares the sequence of records tagged `LXFT`. `InitTransaction` seeds the in-memory version from the selected first sector plus one **before** checking its CRC. It also checks the type, so arbitrary bytes do not necessarily supply a version. On successful initialization `Mount` calls `CreateNewVersion` again before `InitAllocation`. A failed CRC alone does not determine which file data survived.

#### Interrupted transactions on Gen1

Across **10.0.9.24–17.3.12.11**, `InitTransaction` collects each zero-flag reference together with the high and low version words from the **first** journal sector. In a synthetic two-sector journal, 97 references followed by zero prevented a stale second list from being read. With 98 references in the first sector, a CRC-valid second sector tagged `LXFT` was processed even when its version was 8 and the first sector's was 10. Cleanup still compared against version 10.

`EraseSector` checks both copies independently. It requests a one-sector erase for **each copy with a bad CRC or a version equal to the pending transaction**. A CRC-valid copy with a different version survives. Both copies can qualify. On **17.3.12.11** the recovery call is at `0x311A34` and the two erase calls are at `0x30E964` and `0x30E9AC`. `CLxFsHardware.EraseSectors` converts the range to inclusive card LBAs and calls `CSD.EraseBlock`, which uses `CSD.WriteBlock`. The [Gen1 trace](csv/LXFRFlushGen1.csv) lists the call sites by build.

Replaying the complete-sector prefixes of the four flush sequences above through Gen1 `InitTransaction` produced the following results in all 21 builds.

* Before sector 129 was written, neither valid metadata copy matched the pending version. Both survived.
* After sector 129 was written and before the journal was cleared, recovery requested erasure of sector 129. Sector 128 retained the old size. Recovery issued no request to restore overwritten file data.
* After the final clear, recovery left the new copy alone. This included the enlarged record following allocation failure.

These tests model interruption between complete sector writes and capture erase requests. They do not model torn sectors. `Mount` also has a format-and-retry branch controlled by its arguments. Preserve the original image before attempting recovery.

On the **10.0.9.24 / 10.2.3.26** card, transaction sector 0 has version 1,715 and an empty list. Sector 1 has version 1,705 and still contains references. Concatenating the two lists without stopping at the first zero would revive stale entries.
