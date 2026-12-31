# Inside Loxone Miniserver, Extensions and Devices

FYI: I no longer have a Loxone server. But I threw my AI systems onto it to hopefully answer the open questions and add more details about the changes in Loxone Config over the years. Let me know, if this helps!

I talk about three different device types in this document:

  - Miniserver: the server hardware. At least one is required for a home.
  - Extensions: connected to the Miniserver via the Loxone Link bus.
  - Devices connect through Tree branches or an Air radio interface. The available interfaces depend on the Miniserver and installed extensions.

The protocol chapters separate legacy Link from NAT. Some extensions translate commands internally, so choose the chapter by the observed wire format.

I am also providing a collection of Python scripts for the Miniserver, feel free to look into them, to see if they are helpful for you.

- [Documentation audit and version evidence](DocumentationAudit.md)
- Hardware
    - [Loxone Miniserver Hardware](LoxoneMiniserverHardware.md)
    - [Loxone Miniserver Go Hardware](LoxoneMiniserverGoHardware.md)
    - [Loxone Extensions and devices debug connectors](LoxoneDebugConnectors.md)
- Miniserver Firmware
    - [Loxone SD Card Hardware](LoxoneSDCards.md)
    - [Loxone SD Card Format](LoxoneSDCardFormat.md)
- Network/Internet communication
    - [Loxone Miniserver Networking](LoxoneMiniserverNetworking.md)
- Loxone Link Protocol
    - [Loxone Link Hardware](LoxoneLinkHardware.md)
    - [Loxone Link Protocol Introduction](LoxoneLinkProtocolIntro.md)
    - [Loxone Link Legacy Protocol](./Legacy/LoxoneLinkLegacyProtocol.md)
        - [Loxone Extension](./Legacy/LoxoneLinkLegacyExtension.md)
        - [Loxone Relay Extension](./Legacy/LoxoneLinkLegacyExtensionRelay.md)
        - [Loxone Dimmer Extension](./Legacy/LoxoneLinkLegacyExtensionDimmer.md)
        - [Loxone RS232 Extension](./Legacy/LoxoneLinkLegacyExtensionRS232.md)
        - [Loxone RS485 Extension](./Legacy/LoxoneLinkLegacyExtensionRS485.md)
        - [Loxone DMX Extension](./Legacy/LoxoneLinkLegacyExtensionDMX.md)
        - [Loxone 1-Wire Extension](./Legacy/LoxoneLinkLegacyExtension1Wire.md)
        - [Loxone Modbus Extension](./Legacy/LoxoneLinkLegacyExtensionModbus.md)
        - [Loxone EnOcean Extension](./Legacy/LoxoneLinkLegacyExtensionEnOcean.md)
        - [Loxone IR Extension](./Legacy/LoxoneLinkLegacyExtensionIR.md)
        - [Loxone Modbus RS232 Extension](./Legacy/LoxoneLinkLegacyExtensionModbus232.md)
        - [Loxone Fröling Extension](./Legacy/LoxoneLinkLegacyExtensionFroeling.md)
        - [Loxone Air Base Extension](./Legacy/LoxoneLinkLegacyExtensionAirBase.md)
        - [Loxone DALI Extension](./Legacy/LoxoneLinkLegacyExtensionDALI.md)
    - [Loxone Link NAT Protocol](./NAT/LoxoneLinkNATProtocol.md)
        - [NAT Extensions](./NAT/LoxoneLinkNATExtension.md)
        - [Weather Station Air and Tree comparison](NAT/AirDevices/LoxoneLinkNATAirWeatherStation.md)
        - [Tree Devices](./NAT/LoxoneLinkNATTreeDevices.md)
        - [Tree protocol changes through Config 17.3.12.11](./NAT/LoxoneLinkNATTreeHistory.md)
        - [Tree firmware updates with 0xEF and 0xF3](./NAT/LoxoneLinkNATTreeFirmwareUpdate.md)
        - [Tree large firmware updates with 0xEE](./NAT/LoxoneLinkNATTreeLargeUpdate.md)
        - [Tree firmware versions by device](./NAT/LoxoneLinkNATTreeVersions.md)

## Code Examples

The commands below assume you are running them from the repository root.

- `unpackLoxoneMiniserverFirmwareUpdate.py` - Unpacks a Miniserver `*.upd` file, including its firmware and filesystem update. Run `python Code/unpackLoxoneMiniserverFirmwareUpdate.py path/to/update.upd`; output is created beside the input as `update_<version>` or `update_ms2_<version>`.
- `analyzeLoxoneExtensionUpdates.py` - Analyzes extension/device firmware updates, reporting firmware filename, CPU, ROM/RAM ranges, category, version, and product where recognized. Run `python3 Code/analyzeLoxoneExtensionUpdates.py path/to/unpacked-update`; pass the unpacked directory or its `update` subdirectory. Any `*_Miniserver.upd` files in the unpacked directory are also analyzed.
- `unpackLoxoneExtensionUpdates.py` - Extracts extension updates and writes `inventory.csv`. Run `python Code/unpackLoxoneExtensionUpdates.py path/to/unpacked-update path/to/new-output`; the output directory must not already exist. Standalone `.bin` images retain their vector tables and embedded metadata. Multi-file updates are unpacked, including LZ4-compressed entries. Firmware checksums are verified where recognized; container checksums are listed but not verified. CPU identification and load addresses are heuristic. Unknown formats and checksum failures are reported with a nonzero exit status.
- `generateNATOverviews.py` - Updates the marked inventory tables in the NAT extension and Tree device overviews. Run `python Code/generateNATOverviews.py path/to/inventory.csv`. Only entries with reported IDs are listed, sorted numerically. Names sharing an ID are merged into one row. Air-labelled records, known Nano IO Air variants, and records with an unknown or missing device family are excluded.

For non-Tree STM32 images with a reported ID, a reset handler in `0x08000800-0x08000FFF` is used as a wired NAT heuristic (inferred load base `0x08000800`). The inventory notes this inference. Other non-Tree STM32 images retain their raw ID but are reported as `Unknown`, without a device-name lookup. In particular, base `0x08001000` is not sufficient to classify an image as Air: wired firmware also uses it.

Overview links are discovered by matching IDs in Markdown headings or device-list items, such as `# Touch Tree (0x8003)`, within the corresponding `Extensions` or `TreeDevices` folder. No firmware-name mapping is required. Multiple pages claiming the same ID cause an error rather than an arbitrary link.

When unpacking multiple Miniserver models with the same update version, use separate input directories or move/rename each extracted output before unpacking the next. Miniserver 2 and Miniserver Compact updates use the same default output folder name.
- `loadLoxoneMiniserverStatistics.py` - Example on how to load the statistics from the Miniserver via FTP and parse the files for further processing.
- `loadMiniserverConfigurationFile.py` - Load the current configuration from the Miniserver and uncompress it, so it can be opened with a text editor. Also describes the load order of configurations.
- [LoxoneMonitorServer.py](Code/LoxoneMonitorServer.py) receives UDP logs with Python 3. See [monitor setup and troubleshooting](LoxoneMiniserverNetworking.md#running-the-python-monitor) for the optional HTTP proxy, destination settings and a loopback check.
- `LoxoneWeather.py` - Python 3.9+ [weather simulator and complete offline examples](LoxoneMiniserverNetworking.md#complete-offline-examples-and-simulator) with XML and station CSV output, local JSON and optional Open-Meteo input.
- [parseLoxoneSD.py](Code/parseLoxoneSD.py) reads a [Gen1 SD card archive](LoxoneSDCardFormat.md#reading-a-gen1-archive) and lists firmware headers, reachable metadata and allocation ranges. It applies Gen1 metadata recovery in memory before traversal and leaves the archive unchanged.
- `decompressMiniserverArchive.py` reads `commonv2.agz` and `images.zip` from the working directory and expands them into `./web/`. This pair matches the [Gen1 web archives](LoxoneMiniserverNetworking.md#web-files-and-http-behavior) in **10.0.9.24 through 13.0.7.26**. From **14.0.3.28 through 17.3.12.11** the loader references `/sys/IconLibrary.zip` alongside `/web/commonv2.agz`. The script still expects `images.zip`. Related web resources include the following files and URLs.

    - `/data/LoxAPP3.json` - a simplified version of the configuration
    - `/data/weatheru.bin` - [Gen1 forecast cache](LoxoneMiniserverNetworking.md#gen1-weather-cache) with 108, 116, 120 or 128 bytes per record depending on firmware.
    - `/stats/index.html` - Dynamic webpage with the server statistics
    - `/stats/styles.css` - CSS for the statistics webpage

- `LoxoneLink.py` - Python sample code to analyze the Loxone Link/Loxone Tree protocol, as well as a sample implementation of many extensions and tree devices. Not intended for production, but for learning. It uses [USBtin](https://www.fischl.de/usbtin/), but you can probably adjust it to other devices with minimal effort.

- LoxLink - STM32 ARM based sample code can be found here https://github.com/sarnau/LoxLink


## Testing the monitor and extension analyzer

Run `python3 -B -m unittest discover -s Code/tests -v` from the repository root. The [regression tests](Code/tests/test_priority1.py) use the standard library, synthetic packets and firmware headers, temporary files and loopback sockets. No Miniserver, firmware download or privileged port is needed.

### Checking unpacked extension updates

Both commands below analyze the same extension files. Substitute the path to your unpacked directory.

```sh
python3 Code/analyzeLoxoneExtensionUpdates.py update_10031127
python3 Code/analyzeLoxoneExtensionUpdates.py update_10031127/update
```

The parent form also checks any `*_Miniserver.upd` there. A `Miniserver.bin` is unnecessary. The local **10.3.11.27** sample produced identical output from both commands, with 109 extension files and no checksum errors under Python 3.9.6. A malformed filename can still yield a header-based row. An invalid image produces a diagnostic on stderr and processing continues. Exit status 1 means at least one file failed or had a checksum mismatch. Status 2 indicates a command-line or input directory problem.

**Product identification for [#11](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/11).** The STM32 header in the reported **13.1.10.6** image from Config **14.4.9.25** has reset vector `0x08001293` at offset `0x04` and product `0x0033` at `0x1D0`. Named `ShadeActuatorAir_V2` samples from **10.3.6.6**, **10.5.1.31** and **11.1.8.28** have the same pair. All four contain `AirStatistics` and `AirTask_task`. Both the analyzer and inventory label this pair **Shading Actuator Air V2**. The [Tree inventory](NAT/LoxoneLinkNATTreeVersions.md) lists `0x8033` separately. Unrecognized IDs remain numeric.
