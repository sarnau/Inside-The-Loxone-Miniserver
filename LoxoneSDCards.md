# Loxone MicroSD Cards

## Card identity and endurance

[Loxone's SD card guidance](https://www.loxone.com/enus/kb/sd-card/) describes its cards as industrial grade and recommends Loxone media. The available evidence does not establish NAND type, SLC or pseudo-SLC mode, write endurance or a common supplier across production years. [Issue #21](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/21) asks specifically about the card identification register (CID).

| Sample | Observation | Missing evidence |
| --- | --- | --- |
| Original 4 GB SDHC account | The accompanying diagnostic excerpt reports manufacturer ID 2 and March 2016. The firmware and purchase date were not recorded. | No full part number, matched redacted CID or endurance specification |
| [Gen1 board photograph](img/LoxoneMiniserver.jpg), 28 July 2018 | The exposed card edge reads `8GB` and only part of the brand is visible. | No reliable product, revision, purchase date or link to the 4 GB sample |
| [2 GB filesystem example](LoxoneSDCardFormat.md) | Separate layout example | No evidence identifying the physical flash |

**SLC mode remains unknown for every sample.** The date in a CID is a manufacturing date. Card performance, reported capacity, usage percentage and filesystem images cannot settle the endurance question. An exact part number and revision matched to a manufacturer specification would support a claim for that sample only.

### Recording a redacted CID

Use a native SD reader that exposes the card registers. With Linux, collect only the non-unique attributes `manfid`, `oemid`, `name`, `hwrev`, `fwrev` and `date` from the relevant device under `/sys/bus/mmc/devices/` when available. Do not publish `serial`, an unredacted `cid`, or identifying markings in a photograph. Record the capacity, part marking and approximate purchase date separately. See [Linux card attributes](https://kernel.org/doc/html/v5.19/driver-api/mmc/mmc-dev-attrs.html) and the [SD CID decoder](https://github.com/torvalds/linux/blob/master/drivers/mmc/core/sd.c).

| CID bits | Field | Treatment |
| --- | --- | --- |
| 127–120, 119–104 | MID manufacturer and OID application/OEM | Retain both |
| 103–64, 63–56 | PNM product name and PRV revision | Retain the five-character name and both revision nibbles |
| 55–24 | PSN unique product serial | Remove all eight hex digits |
| 19–8 | MDT manufacturing year and month | Year starts at 2000. Retain the month and year. |

### Diagnostic formats by firmware

The [Gen1 inventory](csv/Gen1BoardEvidence.csv) lists every binary, its hash, file offset and diagnostic format string. **10.0.9.24** and **10.2.3.26** contain the throughput and usage format shown below. In the 19 samples from **10.3.11.11 through 17.3.12.11**, the matching `ManufactorerID` format instead starts with sector timing and an error count. Both include manufacturer and date. Neither prints the complete CID, product revision, flash type or endurance rating. This dates the format only. It cannot date the example card. The [19 Gen2 image scans](csv/Gen2ServiceMarkers.csv) found no matching literal. Gen2 behavior is unresolved.

The following example comes from “Detailed Device Info” in Loxone Config.

> SD-Test: SD performance read=403kB/s write=345kB/s no error (0 0), ManufactorerID 2 Date 2016/3 CardType 2 Blocksize 512 Erase 0 MaxtransferRate 25000000 RWfactor 2 ReadSpeed 22222222Hz WriteSpeed 22222222Hz MaxReadCurrentVDDmin 3 MaxReadCurrentVDDmax 5 MaxWriteCurrentVDDmin 5 MaxWriteCurrentVDDmax 1 Usage:1.71%

The following notes describe the older diagnostic example.

- `read` = measured data read performance in kB/s after 1MB of reading a test file
- `write` = measured data write performance in kB/s after 1MB of writing a test file
- `no error` (0 0) = number of errors with this SD card (first number/error code = 0: no error, 1: read error, 2: verify error, second number: number of errors)
- `ManufactorerID` = manufacturer identifier reported in the diagnostic. This field alone cannot identify the card model.
- `Date` = Manufacturing date of the card
- `CardType` = 0 = unknown, 1 = SDv2, 2 = SDHC, 3 = SDv1 - detected during initialization
- `Blocksize` = 512 bytes in this example
- `Erase` = `DATA_STAT_AFTER_ERASE` from the SCR register. Defines the data status after erase.
- `MaxtransferRate` = `TRAN_SPEED` from the CSD register. Maximum data transfer rate per one data line in bit/s
- `RWfactor` = `R2W_FACTOR` from CSD register (0 = 1, 1 = 2 (write half as fast as read) , 2 = 4, 3 = 8, 4 = 16, 5 = 32)
- `ReadSpeed` = 133333333 / (2 * ((133333333 / (2 * `MaxtransferRate`)) + 1))
- `WriteSpeed` = 133333333 / (2 * ((133333333 / (2 * `MaxtransferRate`)) + 1)) (always identical to ReadSpeed)
- `MaxReadCurrentVDDmin` = `VDD_R_CURR_MIN` from CSD register (0=0.5mA; 1=1mA; 2=5mA; 3=10mA; 4=25mA; 5=35mA; 6=60mA; 7=100mA)
- `MaxReadCurrentVDDmax` = `VDD_R_CURR_MAX` from CSD register (0=1mA; 1=5mA; 2=10mA; 3=25mA; 4=35mA; 5=45mA; 6=80mA; 7=200mA)
- `MaxWriteCurrentVDDmin` = `VDD_W_CURR_MIN` from CSD register (0=0.5mA; 1=1mA; 2=5mA; 3=10mA; 4=25mA; 5=35mA; 6=60mA; 7=100mA)
- `MaxWriteCurrentVDDmax` = `VDD_W_CURR_MAX` from CSD register (0=1mA; 1=5mA; 2=10mA; 3=25mA; 4=35mA; 5=45mA; 6=80mA; 7=200mA)
- `Usage` = How much of the SD card is used by data

 
The earlier account reported a 16 GB limit without a firmware version. Check the supported card for the exact device before replacing media.

## Block operations

The [Gen1 SD driver survey](csv/FilesystemServer.csv) records the call sites in `CSD.MoveToTransferState` and the read, write and repair paths. These are firmware observations. The archive has no SD bus captures. The [standard command definitions](https://github.com/torvalds/linux/blob/master/include/linux/mmc/mmc.h) provide the command names.

| Operation | Gen1 firmware evidence |
| --- | --- |
| Read | **10.0.9.24 – 17.3.12.11** select `CMD17` for one block and `CMD18` for multiple blocks. |
| Write | The same 21 builds have a path through `ACMD23` and `CMD25`, including one-block requests. No separate `CSD.Cmd24` handler was found. The driver also calls `CMD12` to stop transfers. |
| Erase | `CSD.EraseBlock` uses a 512-byte buffer and calls `WriteBlock` one sector at a time. This is a logical overwrite. |
| Recovery | The read and write paths can call `CSD.Repair`, which cycles SD power with `CBSP.SDPower` and calls `CSD.Init`. A retry can still fail. |
| Health | **10.0.9.24** lacks the later health path. All 20 builds from **10.2.3.26 through 17.3.12.11** have `CSD.ReadHealth` and a `CMD56` branch. The routine checks an internal 16-bit field against `0x5344` before requesting a block. This does not establish that all cards supply health data. |

### Interpreting errors

Distinguish a failed SD transfer from a metadata CRC mismatch or a full filesystem. The first can trigger card reinitialization. For a CRC mismatch, inspect the [LXF metadata copies and transaction journal](LoxoneSDCardFormat.md#system-records). LXF stores CRCs for metadata. Ordinary file contents do not have equivalent LXF checksums. For a full volume, check the [allocation bitmap](LoxoneSDCardFormat.md#allocation-record) against the LXF cluster count. FAT32 free space outside `LOXONE1.FS` does not measure free LXF space.
