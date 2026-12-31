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
