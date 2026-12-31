# Loxone Link Legacy protocol

The CAN object identifier is 29 bits long and follows a simply scheme for the legacy extensions: the lower 24 bits are a unique serial number (not equal 0), as represented by the letter `a`, 4 bits are the device type `tttt` and bit 28 is the sending direction `d` (0 = sent _from_ the extension, 1=sent _to_ an extension):

    dtttt.aaaaaaaa.aaaaaaaa.aaaaaaaa

The command is the first byte in the 8 byte data package. The remaining 7 bytes are payload data, which depend on the command. Bit 7 in the command byte is set by extensions when sending a command, while the Miniserver sends commands with bit 7 cleared. That said, it seems the Miniserver and the Extensions filter it out and ignore its phase.

The following extensions are known to follow the legacy protocol:

| Type | Extension Name / Type |
| ---- | ---- |
|  0x0 | Broadcast (only used by the Miniserver) and the newer NAT protocol. |
|  0x1 | Extension |
|  0x2 | Dimmer Extension |
|  0x3 | EnOcean Extension |
|  0x4 | DMX Extension |
|  0x5 | 1-Wire Extension |
|  0x6 | RS232 Extension |
|  0x7 | RS485 Extension |
|  0x8 | IR Extension |
|  0x9 | Modbus 485 Extension (This is the shipping one) |
|  0xA | Fröling Extension (used by the Fröling Extension see below) |
|  0xB | Relay Extension |
|  0xC | Air Base Extension |
|  0xD | Dali Extension |
|  0xE | [Modbus RS232 Extension](LoxoneLinkLegacyExtensionModbus232.md) |
|  0xF | Fröling Extension as part of the serial number (Miniserver sends to `0xA` instead, probably because `0x1F` is already reserved for software updates...) |

The Miniserver does not have nor does it need a serial number on the CAN bus. It either sends broadcast messages or sends direct messages to extensions. It also listens to all messages on the bus.

The legacy protocol uses the object identifier in the following ways:

| Object Identifier | Description |
| ------- | ----------- |
| `0x00000000` | multicast to all legacy extensions. Used by the Miniserver to send commands to all extensions on the bus. |
| `0x00______` | Except the all-zero multicast above, unused, because the Miniserver does not have a serial number on the bus. |
| `0x1taaaaaa` | send a command to an extension with the serial number `taaaaaa` with 't' being the type from above. |
| `0x0taaaaaa` | send a command from an extension with the serial number `taaaaaa` with 't' being the type from above. |
| `0x10______` | this is reserved and used for the new NAT protocol (see in its own chapter) |
| `0x0F______` | Outside the normal legacy addressing scheme. The update identifier below has bit 28 set |
| `0x1Fttpppp` | used by the Miniserver to send 8 bytes of updated firmware to all extensions of type `tt` to the package position `pppp`. More information in the update chapter. |

An extension with the serial number `taaaaaa` of type `tt` (only types from 0x00…0x0F are used, because `0x10` represents the sending direction) uses CAN filters to only listen to commands on the bus, which are of relevance to it. These CAN filters allow the extension to ignore every messages, which is of no use for it therefore reducing its CPU load.

| Filter       | Mask         | Description |
| ------------ | ------------ | ------- |
| `0x00000000` | `0x1FFFFFFF` | multicast to all extensions |
| `0x0t000000` | `0x1FFFFFFF` | multicast to all extensions of this type - only used in the software update case. |
| `0x1taaaaaa` | `0x1FFFFFFF` | data send to the extension directly |
| `0x0taaaaaa` | `0x1FFFFFFF` | data send from the extension, technically that is unimportant, because only the extension itself will send this package. The extension can use it to check if a package was actually send out. |
| `0x1Ftt0000` | `0x1FFF0000` | listen to update data for the type of extension, the lower 16 bits contain the package number and are ignored by the filter |


## Legacy Commands

Because there are 7 data bytes, I use `B0`,`B1`,`B2`,`B3`,`B4`,`B5`,`B6` to identify them individually.

Some common values I have given a name:
`val16` = `B1-B2` is a 16 bit value in the little endian format: `(B1 + (B2 << 8))`
`val32` = `B3-B6` is a 32 bit value in the little endian format: `(B3 + (B4 << 8) + (B5 << 16) + (B6 << 24))`

These integer conventions apply to Link fields. Embedded serial bytes have their own ordering, as the [Modbus write table](LoxoneLinkLegacyExtensionModbus.md#write-commands) shows. Often a 32 bit value is used, even if only a few bits are important. In this case the other bits can be ignored and probably should be 0. If no parameters are mentioned, then the content of the package is irrelevant and often contains random garbage.

Please remember that commands _from_ extensions always have bit 7 in the command byte set, while the server sends commands with bit 7 cleared. There is no technical reason for it, because the object identifier already contains the direction, but it is done that way anyway.

| Command | Phase    | Dir | B0 | val16 | val32 | Description |
| ------- | -------- | --- | -- | ----- | ----- | ----------- |
|  0x00   | Start    | S→E |    |       |       | Identify a known device |
|  0x01   | Update   | S→E | minimum hardware version required for this update | `0xDEAD` => force update, ignore the version | version of this update | Start a firmware update |
|  0x02   | Update   | S→E | 0x00 | `0xDEAD` => force reboot, ignore the version | version of the update | Reboot extension, if necessary |
|  0x03   | Update   | S→E | bit 0==1: enforce update, ignore version number, bit 1==1:verify modules update | number of 1kb pages | version of the update | Verify update |
|  0x04   | Start    | S←E | 0x00 | bitmask of configs | version number of extension | Acknowledge receival of the configuration |
|  0x05   | Update   | S←E | 0x00 | 0x0000 | version number of extension | ACK, Acknowledge the update request of a `0x01` command |
|  0x06   | Update   | S←E | 0x00 | 0x0000 | version number of extension | NAK, Not acknowledge the update request of a `0x01` command, cancel it. |
|  0x07   | Start    | S←E | hardware version of extension | version of FLASH configuration (0=none) | version number of extension | Start command, send after the bus connection was interrupted. |
|  0x08   | Loxone Config | S→E |    |       |       | Identity LED. Makes the LED on the extension flash really fast to identify it. Reset by sending this command as a multicasting command. |
|  0x09   | Idle     | S↔︎E | hardware version | version of FLASH configuration (0=none) | version number of extension | For [Dimmer V2 9.2.12.14 and 11.1.6.9](LoxoneLinkLegacyExtensionDimmer.md#early-v2-link-supervision), see the separate countdown below. The historical Alive request is sent every 6 minutes _plus_ the low 6 bits of the extension serial number in seconds. This avoids that all extensions send this command at the exact same time onto the bus. Parameters are identical to the `0x07` command. The receiver replies with  a `0x0F` command to confirm the communication within 3s after sending this request, otherwise the communication is broken. Typically send _from_ the extension _to_ the Miniserver, but the other direction is possible as well. |
|  0x0A   | Update   | S→E | minimum hardware version required for this update | `0xDEAD` => force update, ignore the version | version of this update | Init update modules. Only implemented in the IR Extension, otherwise ignored. |
|  0x0B   | Start    | S→E |    |       |       | Identify unknown extension. |
|  0x0C   | Start    | S→E |    |       |       | Set an extension offline (multicast command as well). The extension will start blinking orange, but is not muted.  Identical implementation as `0x37`. |
|  0x0D   | Idle     | S→E |    |       | delta time since last heartbeat in ms  | Heartbeat sync send about once per minute, used to synchronize the blinking between all extensions. Can be used by extensions to detect an active CAN bus. |
|  0x0E   | Start    | S→E |    |       | blink position in 6.2ms units | Blink position. This is used to have all LEDs blink out-of-sync. This also triggers an extension to report its status back to the Miniserver after a reboot. |
|  0x0F   | Idle     | S↔︎E |    |       |       | Alive Reply to a `0x09` command to confirm the connection. |
|  0x1D   | Loxone Config | S↔︎E | flag |       | 32-bit value | Return diagnostics data, only implemented in a few extension. flag==2:more data to come, flag==3:data complete. |
|  0x2D   | Idle     | S→E | see right  | see right | time in ms since midnight | Heartbeat sync package with time. `(B0/B1 & 0x7fff)` is the current year. `(((B2 & 7)<<1) + (B1 >> 7))` is the current month. `(B2 >> 3)` the current day. Extensions seems to ignore that command. |
|  0x34   | Update   | S→E | see right | see right | 32 bit word | Write 32 bit word at 24 bit address (B0-B2). If the low-byte of an address is 0x00, the whole page will be erased first. Used if a CRC error was reported back to send certain bytes again. |
|  0x36   |          | S←E |    | settings version | settings CRC32 | Report current settings to the Miniserver. Send during boot, after being identified by the Miniserver. Forces the Miniserver to upload the configuration, if it detects a mismatch. |
|  0x37   | Start    | S→E |    |       |       | Park all devices (multicast command as well). Send to all extensions, which are known, but unused by the Miniserver configuration. Identical implementation as `0x0C`. |
|  0x38   | Loxone Config | S←E | 0x00 | B1:CAN Receiver Errors, B2:CAN Transmitter Errors | CAN error count | Reply package containing the CAN diagnostics. |
|  0x39   | Loxone Config | S→E |    |       |       | Request CAN diagnosis package - send continuously during 'Loxone Link Diagnostics' |
|  0x53   | Idle     | S←E | | B1 format, B2 thermal flag | temperature | [Temperature and shutdown report](#overheating-protection), wire byte `0xD3`. |
|  0x54   | Update   | S→E | 0x00 | page number | CRC32 value | Send page CRC to verify update |
|  0x5B   | Update   | S→E |    |       |       | Mute an extension. The extension will no longer send any messages, not triggered by a specific request (alive messages, overload monitoring, CAN diagnostics) |
|  0x78   | Start    | S↔︎E | see right | see right | see right | Send a 7 byte checksum to the extension, if different: update the checksum and write settings to FLASH. An extension can send back zeros, if there is no valid configuration. |
|  0x79   | Start    | S→E | see right | see right | see right | Request the current configuration checksum. This allows the Miniserver to detect, if the configuration needs to be updated. If the extension doesn't respond this this, it will get a new configuration. |

Interestingly it is possible to send a `0x2D` command as an extension, the Miniserver will  detect it as a DCF77 package and set its internal clock. It seems that Loxone at some point had a DCF77 receiver planned or developed, but eventually decided that NTP is good enough. This command can only be send _once_ after a reboot of the Miniserver.

#### Overheating protection

The [firmware inventory](../csv/OverheatingFirmware.csv) pairs 20 Config builds with 15 distinct device images. The thresholds depend on the product and hardware generation. These are internal sensor readings. They do not specify ambient temperature limits. All comparisons below come from firmware, without physical heating tests.

| Device firmware | Shutdown from normal state | Recovery after shutdown |
| --- | --- | --- |
| [Original Extension](LoxoneLinkLegacyExtension.md#overheating-protection) 9.0.8.22, 10.3.11.7, 14.7.2.14 | Counter reaches 3 at ADC ≤275 | First ADC ≥343 requests reset |
| [Relay V1](LoxoneLinkLegacyExtensionRelay.md#overheating-protection) 9.0.8.22, 10.3.11.7 | Same as original | First ADC ≥343 requests reset |
| [Relay V2](LoxoneLinkLegacyExtensionRelay.md#overheating-protection) 10.0.9.18, 10.2.1.23, 10.3.11.8, 12.4.5.25 | Two readings ≥87 °C by default | Two readings ≤72 °C by default, restore saved relay selection |
| [Dimmer V1](LoxoneLinkLegacyExtensionDimmer.md#dimmer-v1) 9.0.9.4, 10.3.11.7 | Counter reaches 3 at ADC ≤311 | First ADC ≥380 requests reset |
| [Dimmer V2](LoxoneLinkLegacyExtensionDimmer.md#dimmer-v2) 9.2.12.14, 11.1.6.9 | Counter reaches 5 at ≥75.0 °C | Counter returns to 0 at ≤65.0 °C, request reset |
| [Dimmer V2](LoxoneLinkLegacyExtensionDimmer.md#dimmer-v2) 12.2.11.11, 15.2.10.3 | Counter reaches 5 at ≥70.0 °C | Counter returns to 0 at ≤60.0 °C, clear thermal inhibit |

Readings between the two limits leave the counters unchanged. The counts measure qualifying samples. A fixed elapsed delay cannot be inferred without the sampling phase and scheduler timing.

**Decoding `0x53`.** The original Extension and both V1 families send the 10-bit ADC reading in `val32` and the thermal flag in B2. Lower ADC values mean higher temperatures. The historical conversion `°C ≈ (1475 − raw × 2245 / 1024) / 10` gives approximate sensor temperatures. Use the integer ADC comparisons to reproduce the firmware. These routines normally reload a 1000-tick timer. A forced report can trigger an earlier check. A change of more than 22 ADC counts from the previous report can trigger transmission independently of shutdown.

[Dimmer V2](LoxoneLinkLegacyExtensionDimmer.md#dimmer-v2) **9.2.12.14 and 11.1.6.9** send B0 = 0, B1 = 1 and B2 = shutdown flag. Their `val32` encodes a calculated 10-bit ADC-equivalent value. Decode approximately as `°C ≈ 147.5 − 225 × val32 / 1023`.

In the sampled Relay V2 encoders and Dimmer V2 **12.2.11.11 and 15.2.10.3**, B0 is 0, B1 is 2, B2 is the shutdown flag (0 or 1) and `val32` is in tenths of a degree Celsius. The encoder sets the direction bit, giving `0xD3` on the wire. Relay V2 multiplies a whole-degree reading by ten. Dimmer V2 already uses tenths internally. A temperature report alone does not imply shutdown. Inspect B2.

[Relay V2](LoxoneLinkLegacyExtensionRelay.md#relay-v2) **10.0.9.18, 10.2.1.23, 10.3.11.8 and 12.4.5.25** have a recovery routine that reapplies saved outputs after cooling. An acknowledgement can echo a nonzero request during shutdown. Ordinary Link silence does not invoke the thermal shutdown path.


### Fragmented packages

The [20 Gen1 builds from 10.0.9.24 through 17.3.12.11](../csv/LegacyServer.csv) contain the `0x5FA` (1530-byte) limit. In **17.3.12.11**, `CBusHandler.SendFragmented` at `0x41A3F4` selects the large transfer above this size. For [Modbus](LoxoneLinkLegacyExtensionModbus.md), 187 entries give 1524 bytes and 188 give 1532. The [1-Wire](LoxoneLinkLegacyExtension1Wire.md) record fits the short format even with 32 entries.

To send more than 7 bytes of data for a command, the Miniserver sends fragmented packages. They are commonly used to transmit configurations or more complex commands. Two different ways to deal with fragmented packages are implemented in the Miniserver:

1. Command `0x44` with `B0` containing the block number. `B0 == 0` is the start block, which contains in `B1` the type of the block, `B3/B4` the number of bytes to be transferred and in `B5/B6` the unsigned 16 bit sum of all bytes in the data block. Blocks with `B0 > 0` contain 6 bytes of data each (except potentially the last one). With 255 possible blocks of 6 bytes each, it means that this command can transfer up to 1530 bytes. If the configuration settings block is larger, then option 2 is required and used by the Miniserver automatically.

2. Command `0x46` is send first by the Miniserver and it contains the header, identical to `0x44`. After the header block, the server then sends `0x45` blocks with 7 bytes of payload each (the last one block can contain less data, depending on the overall package size).

The fragments are buffered in the extension till all are transmitted and simply ignored silently if e.g. the checksum is wrong. The type of the block is very important for an extension to differentiate between different large packages, e.g. configuration data has a type of `0x06`.

New for Loxone Miniserver 10.3: the Authorization Request is `0x18`, the Authorization Reply is `0x19`. The content of the package and management is explained in the Loxone Link NAT protocol section. It is identical to NAT extensions.

## Communication Phase

There are three specific phases for the communication:
- Starting the Miniserver - during this phase the Miniserver identifies and configures all extensions and devices on the bus based on the Loxone configuration file.
- Running - messages send in a regular interval by the Miniserver and/or the extensions on the bus. Used to check if everything is fine, as well for synchronization.
- Software Update - special phase to update extensions and devices.

Besides these phases extensions and devices can report status changes at any time, like a switch being pressed, temperature changes, etc. In the same way can the Miniserver send device specific commands to devices, like turning a light on, etc. All these commands are device specific, while the communication phases are almost identical between all devices.


### During Miniserver Start

#### Miniserver
1. Miniserver sends multicast "Extensions offline" to the bus twice with a 50ms delay between them. This command is send in the legacy format and in the NAT format. It tells all extensions to not send data onto the bus during the start phase.
2. The Miniserver loads the Loxone Config file and tries to contact every extension in the config file in order. It first sends a command "Identify" to which extension reply with a "Start" command.
    1. If they have a persistent configuration, that package will also contain with the checksum over their configuration data to allow the Miniserver to check if an update of the configuration is needed.
    2. The Miniserver might also manually configure the extension based on its type.
    3. The extension might send back it's current values, e.g. inputs to make sure the server has the current values.
    4. At the end the Miniserver sets the LED blink position.
    5. Because setting the blink position in an extension is the last command by the Miniserver in the start phase to a specific extension, it can also trigger the extension to immediately report its status back to the Miniserver (inputs, sensor data) to allow the Minisever to have current values at the end of the start phase. Which status are reported back depends on the extension.
3. After iterating over all extensions, the Miniserver will then multicast to identify unknown extensions. The Miniserver sends this package twice: once for the legacy format and once for NAT. While they will not work unconfigured, it does allow the Loxone Config application to see them for further configuration.
4. Extensions which are known, but unused will then be send a "park unused extension". This will stop an extension from sending data to the bus and only listen to be configured at some point.
5. After extensions are configured, devices behind a Tree extension will be configured. Because they are always use the NAT protocol, I will document that in the NAT chapter.

#### Extension

An extension on power-on immediately starts sending a "Start" command every second to inform the Miniserver about its existence. The "Extensions offline" or "Park unused extension" from the Miniserver will stop this repeated sending of a message. After that the extension just follows the commands issued by the Miniserver during start. This repeated "Start" command is allowing the Miniserver to detect a reboot of an extension and the need to start it properly, e.g. by configuring it. A common scenario is the firmware update of an extension, but you could also power on an extension after the Miniserver – something Loxone specifically does _not_ recommend.


### Running

#### Miniserver
About once per minute the Miniserver sends several multicast messages:

- a legacy heartbeat "Send Sync Time" with the ms since the last heartbeat. This is used by extensions to detect if the Miniserver is online and that the bus is working. It is also used to synchronize the LED blinking pattern. The blink position is a value in 16ms steps to delay the blinking pattern of the green LED after a heartbeat sync was received. By using different numbers, the LEDs on all extension blink out-of-sync, but in a specific order
- the current date and time in ms since midnight. I have yet to find a legacy extension, which uses this message. The Miniserver sends this package twice: once for the legacy format and once for NAT. All NAT extensions and devices are using it to detect a working bus.

#### Extension
Wired extensions send an "Alive" command about every 6 minutes to the bus. The server replies to this message with an "Alive Reply". Extensions and the Miniserver are using these messages to test that all extensions and devices are working properly. While typically the Extension sends the "Alive" message, extensions also reply to an "Alive" command from the server with an "Alive Reply". If the receiver doesn't reply within 3s to this reply, the bus will be assumed offline and the LEDs are signaling an issue. An extension then starts to send a "Start" command every second to trigger the communication with the server again. The server either responds by setting up the extension or sets the extension offline, if it is not configured via Loxone Config.

[Dimmer V2 **9.2.12.14 and 11.1.6.9**](LoxoneLinkLegacyExtensionDimmer.md#early-v2-link-supervision) use a different Alive schedule. The reload is `300 + (serial & 0xFF)`. Ten countdown intervals separate Alive and the offline transition. Powered Link silence leaves the existing dimmer targets in place.

There is a second way for an extension to detect that the bus is not working, by simply counting the communication errors of the CAN bus. If there are too many, the extension will also switch to an error state.


### Software Update

The software update process a special case, which is a bit more complex. Updates are always send to all extensions of the same type at the same time. An extension stores all data in a separate area of the flash memory and also receives the CRC32 checksums over all packages before applying the update.

The Miniserver receives the firmware version of the extensions during startup and also with an alive ping during idle. If there is a firmware update available, which will have a higher firmware version than the existing one, it will send the firmware to all extensions of the same type at the same time. Only after validation it is being copied into its final position with the booter code in the firmware.

To initiate the update, the Miniserver sends a multicast "Init Update" to the extensions. This package contains the new firmware version and the hardware revision, which the update is targeted for. If the hardware revision is too new, the update will be ignored by the extension, also if the firmware version is already identical (there is a way to force a reinstall by the server). If all is ready, the firmware update flash is erased and the extension awaits the firmware while blinking orange. It also replies with an ACK command to the server confirming the update. If the firmware version already matches, it will send back a NAK command.

It then sends via multicast the firmware to all extensions. The firmware is send in 8 byte packages and the lower word of the CAN object identifier contains the package number. A package number of `FFFF` finishes the upload.

Then the Miniserver – again via multicast – sends CRC32 packages for every 1024 byte page. These CRC32 are just buffered by the extension till a request to actually verify the data.

Then followed by a "Verify Update" multicast command. The extension will use the received CRC32 packages to verify all received package. If a CRC error occurred, it replies with the page number and the wrong CRC. This allows the Miniserver to retransmit this page. The Miniserver can also force a firmware verification, if necessary. This command is tried up to to 10 times.

The final step is a "Reboot" command, which will only execute if the firmware version actually changed (or if enforced by the server)


#### Emulation case for the update
If you try to emulate a device on the CAN bus, you might need to make sure to be at the current version, otherwise the Miniserver will try to update the firmware many times. If the update contains significant protocol changes, then there is nothing you can do, but if it is just a minor bugfix update, you can do the following:

- On "Init Update" reply NAK. The Miniserver seems to ignore it, but it feels like a good practice to tell the server that you don't want the update.
- On "Verify Update" store the provided version number. This is the new version number of the update.
- On "Reboot" check if your version number is different from the new version number. If so, update your version number to the new one and reboot.


## Device specific commands

- [Loxone Extension](LoxoneLinkLegacyExtension.md)
- [Loxone Relay Extension](LoxoneLinkLegacyExtensionRelay.md)
- [Loxone Dimmer Extension](LoxoneLinkLegacyExtensionDimmer.md)
- [Loxone RS232 Extension](LoxoneLinkLegacyExtensionRS232.md)
- [Loxone RS485 Extension](LoxoneLinkLegacyExtensionRS485.md)
- [Loxone DMX Extension](LoxoneLinkLegacyExtensionDMX.md)
- [Loxone 1-Wire Extension](LoxoneLinkLegacyExtension1Wire.md)
- [Loxone Modbus Extension](LoxoneLinkLegacyExtensionModbus.md)

<!-- extension-header-audit -->
## Older extension images

The [firmware inventory](../csv/OlderExtensionFirmware.csv) contains 60 distinct images across 20 Config versions from **10.0.9.24 to 17.3.12.11**. This includes the two previously documented Dimmer V1 images. Repeated copies count once by SHA-256. The first Config column is the earliest local bundle containing that exact image. It gives an upper bound on introduction. Versions between samples are unknown.

| Images | Marker | Reset vector | Identification |
| --- | --- | --- | --- |
| 36 wired images | `0x1C` | `0x2101` or `0x1101` | Named files and matching command and configuration handlers. At `0x2C` the vector table resumes. |
| 11 Air Base images | `0x1C` | `0x080011E5` | Named images, bridge strings and command table |
| 13 DALI images | `0x1C0` | `0x080012D1` | Named images, zero product field and DALI dispatch |

For these groups the little-endian marker `0xFEEDBEEF` is followed at marker +8 by a word count and at +12 by the decimal firmware number. Multiply the count by four for image bytes. For example, 9000822 decodes as **9.0.8.22**. A marker inside another image can produce false matches. Check the initial stack pointer, reset vector and image bounds before assigning a family.

All offsets in the device comparisons are hexadecimal file offsets from the vector table. Dispatch identifies a table base or the first selected comparison. CSV entries pair command and offset with `@`. Length check gives the offset of the comparison. The first row shows selected cases and later rows show changes from the preceding sample. “No change” refers only to these cases. Shared maintenance commands are generally omitted from the page tables. Fragment types inside a transfer are a separate namespace. The CSV lists the selected dispatcher, which can differ from other paths such as broadcast reception.

### Additional device pages

* [EnOcean](LoxoneLinkLegacyExtensionEnOcean.md)
* [IR](LoxoneLinkLegacyExtensionIR.md)
* [Modbus RS232](LoxoneLinkLegacyExtensionModbus232.md)
* [Fröling](LoxoneLinkLegacyExtensionFroeling.md)
* [Air Base](LoxoneLinkLegacyExtensionAirBase.md)
* [DALI](LoxoneLinkLegacyExtensionDALI.md)

## Config monitoring and legacy Link forwarding

The [Gen1 routing table](../csv/Gen1LinkForwarding.csv) lists 20 firmware images. The [Config monitor table](../csv/ConfigLinkForwarding.csv) lists 14 Windows executables. Both give hexadecimal file offsets and SHA-256 hashes. Empty cells indicate no matching implementation identified. Gen1 request columns give the handler entry for each request. The Config columns identify virtual tables, the shared dispatch routine and the getters returning request numbers.

### Config to Gen1

The five Config samples **10.0.9.24–13.0.7.26** lack the paired monitor implementations identified below. All nine from **14.0.3.28–17.3.12.11** implement `CAirMonitor` and `CLinkMonitor` with a shared enable/disable routine. The selected getter returns the request number. The dispatcher supplies zero for both additional arguments.

| Config | Shared routine | Air on / off (`0x35 / 0x36`) | Link on / off (`0x9A / 0x9B`) |
| --- | --- | --- | --- |
| 14.0.3.28 | `0x7C0320` | `0x88B0B0 / 0x88B0C0` | `0x8B4780 / 0x8B4790` |
| 17.3.12.11 | `0xC2EFE0` | `0xFF9590 / 0xFF95A0` | `0x10974F0 / 0x1097500` |

In **14.0.3.28**, the x86 dispatcher calls virtual offsets `+0x58` or `+0x5C` and pushes two zeros and the result. In **17.3.12.11**, the x64 calls at `0xC2F022` and `0xC2F02A` use `+0xA8` or `+0xB0`. The call at `0xC2F03B` passes the result in EDX with R8D and R9D cleared. The command-name table used to display a captured frame is separate from these getters.

Gen1 requests `0x9A / 0x9B` set or clear a flag at Config server object offset `+0x914` in **14.0.3.28–17.1.7.27** and `+0x91C` in **17.3.12.11**. In the latter, `AddLinkMonitorData` at `0x2768FC` allocates 53 bytes. For a supplied frame it writes length 12 at +30 and copies the frame at +40, then enqueues the record. `CBusHandler.MainLoop` passes direction 0 after reception and `SendToLinkLegacy` passes 2 on its monitored CAN transmit path. These records travel toward Config.

### Gen1 routing history

| First observed Gen1 build | Routing evidence |
| --- | --- |
| 10.0.9.24 | `SendToLinkLegacy` copies the assembled 12-byte frame. The first eight builds through **11.0.5.5** have the CAN path without the later legacy tunnel methods. |
| 11.1.9.3 | First of 12 builds with legacy tunnel lookup, unicast, broadcast and a tunnel receive queue. An exact destination of `0x0C000000` can be broadcast to legacy tunnels. |
| 13.0.7.26 | `InitBinaryDataHeader` replaces inline header construction and writes a type-1 sequence counter at +12. |
| 14.0.3.28 | Link monitor copies appear on the receive and transmit paths. |
| 16.0.6.3 | The six builds through **17.3.12.11** include an explicit Air family command `0x37` comparison in `SendToLinkLegacy` for additional tunnel broadcast. It tests a supplied command byte. |

In **17.3.12.11**, `CBusHandler.SendToLinkLegacy` at `0x417E54` copies the frame before adjusting the destination identifier. A registered legacy destination branches to `SendToLegacyLinkTunnel` at `0x417F8C` and returns its result. On the other path the exact Air broadcast can call `BroadcastToLegacyLinkTunnels` at `0x417F9C`. The family-specific `0x37` test is at `0x417F64`. The ordinary CAN call is `CMPC2515.Send` at `0x417EC4`. The two direct callers of `SendToLegacyLinkTunnel` in each tunnel-capable image are `SendToLinkLegacy` and `SendToLinkFwUpdate`.

### Network device tunnel

The tunnel carries a complete frame. In **17.3.12.11** registration reaches `AddLegacyLinkTunnel` from `CLinkMaster.RegisterLinkTunnel` at `0x5307F8`. Unicast lookup at `0x4D2058` and the broadcast loop at `0x4D0FF8` both pass the frame to virtual slot +8. The network client table entry at `0x3D8BC` points to the adjusting stub at `0x528230` and then `CNetworkDeviceClient.SendLinkData` at `0x5280E4`.

| Network record offset | Type-1 Link record, 11.1.9.3–17.3.12.11 |
| --- | --- |
| +0, +4, +8 | Three little-endian words, marker `0xFEEDDEAD`, type 1, payload length 12 |
| +12 | Sequence from **13.0.7.26**. No explicit assignment in the inline builders in **11.1.9.3** and **12.0.2.24**. |
| +16, +20 | Two zero words |
| +24–27 | Link identifier |
| +28 | Existing Link command byte |
| +29–35 | B0–B6 |

In **17.3.12.11**, `SendLinkData` copies 12 bytes to +24 and calls `AddToSendQueue`. In reverse, `HandleReceivedBinaryData` at `0x525544` checks the declared length, type and 12-byte size. It copies from +24 and calls `AddDataFromLinkTunnel` at `0x5256B0`. This feeds the receive queue. `LinkReceive` at `0x41B54C` tries the CAN controller first and then removes a queued frame. This entry point does not automatically transmit the received frame on CAN.

The [Air Base sender audit](LoxoneLinkLegacyExtensionAirBase.md#config-requests-and-air-base-command-origins) distinguishes the two Config request numbers from the similarly numbered legacy Link commands.
