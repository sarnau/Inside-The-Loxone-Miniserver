# Inside the Loxone Miniserver
 
This chapter covers the original ARM-based Miniserver. The processor rating below and the CAN controller clock describe separate components.

The Miniserver is ARM based. The CPU is booting from a 512KiB flash memory. This code then loads the actual operating system from the SD Card into the additional 64MiB of memory and executes it from there.

## Hardware id

Follow the [Wireshark discovery walkthrough](LoxoneMiniserverNetworking.md#find-the-gen1-hardware-id-in-wireshark) to read the Gen1 revision. For example, firmware **10.2.3.26** reports `HwId:A0000` in the sample reply. Look up `a0000` below. A firmware version alone cannot identify the board.

- ` 40000` - first known version
- ` 60000` - KNX and Ethernet changes with different reset support
- ` 80000` - unknown changes
- ` a0000` - some SD card change, new Ethernet chip, [KSZ8081RNB][4b]
- ` c0000` - 128MiB of SRAM (twice the amount of older versions)
- `100000` - Miniserver Go (based on the `a0000` Miniserver)


## CPU, Flash Memory, SRAM

The CPU is an Atmel [AT91SAM9G20][1] from Microchip. It is a 3,3V 400MHz ARM926 with 32KiB internal SRAM and 64KiB internal ROM. It is paired with a serial interface Flash memory ([AT25DF041A][2] from Adesto Technologies), which is updatable by Loxone – it is one of two chips mounted on the back of the board. This flash memory also contains non-volatile memory used by the Miniserver, like encryption keys, which are not stored on the SD card. The other important chips are two SD RAM chips ([H57V2562GTR][3] from SK Hynix) as additional memory with 256MBit each adding another 64MiB of memory.

## Function of the AT25 FLASH memory

The archived AT25 flash contains Gen1 loader build `6011021` (**6.1.10.21**). It reads three microSD image headers, prefers the newer of the second and third images and uses the first as a fallback. It decompresses the selected payload into RAM at `0x20000000` and jumps there after checking the expanded length. [Formatting in Loxone Config](LoxoneSDCardFormat.md#gen1-card-formatting-in-loxone-config) writes all three images in order, including the fallback. In **10.0.9.24–17.3.12.11**, the running Gen1 application updates and repairs only the second and third images. See [Gen1 boot order and fallback](LoxoneSDCardFormat.md#gen1-boot-order-and-fallback) for tie handling, retries and the separate application update policy observed in **10.0.9.24–17.3.12.11**.

And while it is 512KiB large it only uses about 12KiB of its capacity. 10.25KiB are reserved for the boot loader, followed by 256 bytes for an XML file with the hardware serial numbers and a 1.5KiB area with the private encryption key.

The XML contains the SSDP `modelNumber` as the `Type`; the UUID, also used for SSDP; the MAC or serial number of the Miniserver and the production date.

    <?xml version="1.0" encoding="utf-8"?>
    <Serial Version="10">
        <Type>1</Type>
        <UUID>aabbccdd-eeff-0011-2233-445566778899</UUID>
        <MAC>50:4F:11:22:33:44</MAC>
        <Date>01.01.2018 01:23:45</Date>
    </Serial>


## Ethernet

The Ethernet is connected with another Chip from Microchip, the [KSZ8051RNL][4a] or [KSZ8081RNB][4b]. Which is a 10BASE-T/100BASE-TX Automotive Physical Layer Transceiver. It doesn't offer a lot, so most of the load for the different protocols TCP/IP and UDP, ARP, DHCP, etc. are all handled by the CPU.

## SD Card

The SD Card is accessed with some logic gates directly. Nothing special here.

## RTC Clock

The Miniserver has a battery backed CMOS Real-Time Clock (RTC) via a [PCF2123][5] from NXP Semiconductors. This allows the system to run without an internet connection, while still having a valid time. During boot it is set if possible by testing various NTP servers.

## Relays / Digital Out

The Relays are [HF33024-HLT][6], which are isolated from the CPU by two [ADuM3401][7] from Analog Devices.

## Analog Out

[Miniserver Gen1](https://www.loxone.com/enen/kb/miniserver-gen-1/) has four 0–10 V outputs. The published board photograph identifies an [AD5724][8]. This member of the family is a **12-bit**, four-channel DAC in a 24-lead TSSOP. The related AD5734 and AD5754 have higher resolutions. For one example, the data sheet gives VOUTA on pin 3. Mapping that pin to a numbered terminal requires a continuity check.

## Analog In

The four 0–10 V inputs are associated with a [TI TLV1544][9], a four-channel 10-bit SAR converter. The earlier label `TV1544` in the photograph omits the L. The package appears to have eight leads per side. In the 16-lead D/PW pinout, A0–A3 are pins 6–9. The 20-lead variant has a different pinout. The component legend obscures the original marking, so the exact installed suffix remains unconfirmed.

### Gen1 analog board evidence

![Annotated front and rear analog regions and proposed channel paths](img/Gen1Analog.svg)

[Open the SVG](img/Gen1Analog.svg) · [Full front and rear photograph](img/LoxoneMiniserver.jpg) · [Issue #15](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/15)

| Photograph or revision | Visible evidence | Limits |
| --- | --- | --- |
| Gen1 rear marked `PCB-001-01-04`, front and rear composite dated 28 July 2018 | Analog terminal groups, reported converters A and B, eight-lead part C, four repeated three-lead packages D | No recorded discovery `HwId` ties this photo to a specific firmware or hardware ID. Rear view reverses left and right. |
| Hardware IDs `40000`, `60000`, `80000`, `a0000`, `c0000` | See the [revision list](#hardware-id) | No separately identified matching analog close-ups were found for these revisions. |
| Miniserver Go and separate Extension photographs | Different products | Excluded from the Gen1 channel drawing. No identified AI or AO Extension board establishes these nets. |

**C.** The contributor reported `C25R`. TI lists that marking for the [SN74LVC2G125 in DCU](https://www.ti.com/lit/ds/symlink/sn74lvc2g125.pdf), an eight-pin dual digital buffer with three-state outputs. Its inputs are pins 2 and 5, outputs 3 and 6, and enables 1 and 7. The marking and package suggest a candidate. The photo does not establish a connection to either converter.

**D.** The rear marking was reported as `CL4 A6`. Four similar packages are visible. No unique manufacturer, pinout or protective function has been established. The dashed paths show the direction of signal flow only. Divider ratios, RC values, cutoff frequency, clamp paths and output protection remain unresolved. The next useful evidence is a matched pair of unobscured macro photographs with the same terminal and via landmarks, plus an unpowered continuity map for one channel of each kind.

The [Gen1 software inventory](csv/Gen1BoardEvidence.csv) locates `CSPS.SetAnalogInput`, `CAnalogOutHandler.MainLoop` and `SetData` in every sampled build from **10.0.9.24 through 17.3.12.11**. In **17.3.12.11** the offsets are `0x3315EC`, `0x42BC64` and `0x42C33C`. These software paths cannot identify physical filters or component revisions. The [Gen2 marker survey](csv/Gen2ServiceMarkers.csv) supplies no physical board evidence.

## Digital In

The digital inputs are read by a [HVS882][10] from Texas Instruments. It is an 8-channel digital input serializer, which can handle up to 34V at the inputs with a flexible current limiter – it therefore also protects the CPU from damage. This is the other chip, which is mounted on the back of the board.

## Loxone Link

The Loxone Link bus is standard [CAN bus][11] connected via a CAN controller ([MCP2515][12], also Microchip) to the CPU. It is using a standard CAN Transceiver ([SN65HVD232D][13] from Texas Instruments) for the physical CAN interface. The Miniserver also has a 120Ω resistor built-in, so it has to be on the end of the CAN bus. The CAN bus is operated at 125 kbit/s (which allows up to 500m of cable length for the Loxone Link bus).

All packages are using the extended frame format. The identifier is therefore always 29-bit (0…0x1FFFFFFF) and the data package is always 8 bytes long. A compatible monitor must support the Link bit rate and extended identifiers.

The Loxone Link bus is a strict Master-Slave bus. The Miniserver as the master talks to the extensions, the extensions send data to the Miniserver. Extensions never talk to each other. The Miniserver can either multicast to all extensions or to specific extensions via direct commands. In the update case, it can send the update to all extensions of a certain type at the same time.

## Photo with Labels of the Mainboard

![Loxone Miniserver Mainboard](./img/LoxoneMiniserver.jpg)

 [1]: https://www.microchip.com/wwwproducts/en/AT91SAM9G20
 [2]: https://www.adestotech.com/wp-content/uploads/doc3668.pdf
 [3]: https://www.skhynix.com/eolproducts.view.do?pronm=SDR+SDRAM&srnm=H57V2562GTR&rk=01&rc=consumer
 [4a]: http://ww1.microchip.com/downloads/en/devicedoc/00002310a.pdf
 [4b]: http://ww1.microchip.com/downloads/en/devicedoc/ksz8081mnx-rnb.pdf
 [5]: https://www.nxp.com/docs/en/data-sheet/PCF2123.pdf
 [6]: http://www.hongfa.com/pro/pdf/HF33F_en.pdf
 [7]: http://www.analog.com/media/en/technical-documentation/data-sheets/ADUM3400_3401_3402.pdf
 [8]: https://www.analog.com/media/en/technical-documentation/data-sheets/ad5724_5734_5754.pdf
 [9]: https://www.ti.com/lit/ds/symlink/tlv1544.pdf
 [10]: http://www.ti.com/lit/ds/symlink/sn65hvs882.pdf
 [11]: https://de.wikipedia.org/wiki/Controller_Area_Network
 [12]: http://ww1.microchip.com/downloads/en/DeviceDoc/21801d.pdf
 [13]: http://www.ti.com/lit/ds/symlink/sn65hvd230.pdf
