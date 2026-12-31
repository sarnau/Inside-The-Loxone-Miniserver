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

The original account described the operations below. The [standard command definitions](https://github.com/torvalds/linux/blob/master/include/linux/mmc/mmc.h) distinguish single and multiple block transfers. No per-build SD bus trace accompanies this sample.

- Single-block read (`CMD17`) or multiple-block read (`CMD18`)
- Single-block write (`CMD24`) or multiple-block write (`CMD25`)
- Erasing blocks by simply writing empty blocks
- Repair after errors: power cycle the SD card and reinitialize the card (just as when the server is booting)

There are three different types of SD Card errors possible:

- Hardware errors during reading/writing. They occur within the low-level communication with the SD card itself. In this case a repair is automatically tried.
- CRC error. The Loxone filesystem has checksums over each block. If they don't match, it is an error – this could potentially happen, if the SD card is defect. But the software also tries to do a repair.
- SD card is full. The Miniserver tries to write data, but there is no more space on the SD card.
