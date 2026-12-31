# RS485 Extension (`0x07`)

This extension shares its serial command layout with the [RS232 extension](LoxoneLinkLegacyExtensionRS232.md).

| Command | Phase    | Dir | B0 | val16 | val32 | Description |
| ------- | -------- | --- | -- | ----- | ----- | ----------- |
|  0x69   | Start    | S→E | config | B1=end character, B2=protocol selector | baud rate | Configure the RS485. config bits 0-1:word length (0:5, 1:6, 2:7, 3:8), bit 2-5: parity (1:even, 2:odd, 3:zero, 4:one), bit 6:stop bits (0:1, 1:2), bit 7:has end character flag |
|  0x71   |          | S→E |    |       |       | Send bytes (see below) |
| 0x7C | Start | S→E | ACK enabled | B1 NAK enabled, B2 ACK byte | B3 NAK byte, B4 checksum mode, B5–B6 pause where supported | Additional serial configuration |

## Firmware differences

[RS232 and RS485 V2 receivers](../csv/LegacyFirmware.csv) **10.1.12.20** and **10.3.11.8** pass B0–B4 to `0x7C`. Both **10.5.4.16** images also store the little-endian halfword at B5–B6. RS485 **15.0.7.10** retains this layout and uses the nonzero value in its transmit delay at `0x4748–0x4756`.

Gen1 **10.0.9.24–10.5.3.31** initializes through B4. The first sampled sender writing the extra pause is **11.0.4.29** (`0x109AF4 + 0xF0`). In **17.3.12.11**, `SetBusDevice` at `0x4438A4` takes the pause from object +0x1DC, shared with the Modbus pause field. It takes `0x69` B2 from +0x184, also used for Modbus protocol byte +15. The V2 firmware stores B2. Its effect on each serial mode remains unverified.

## Sending bytes

Sending up to 255 bytes works as follows:

1.  Send `0x71` with `B0` = `0x00`. `B1` = length of byte stream, `B2` = CRC8 over the byte stream, `B3`…`B6`: first 4 bytes of the package
2.  Send `0x71` with `(B0 * 6 - 2)` being the offset into the byte stream. `B1`…`B6` are the next 6 bytes of the package

Once the last package necessary is received and the CRC8 is validated, the packet is queued for sending. If the CRC8 is not correct, the package is simply ignored.

## Receiving bytes

If an end character is set (e.g. CR), then all received bytes are buffered till this character is detected or the 512 bytes receiving buffer is full. The bytes are sent back as a `0x44` fragmented package (see the description in the general legacy extension document) with the type being `0x0A` (received serial bytes).

Without an end character, bytes are send whenever they are available with a little delay to avoid sending individual bytes all the time.

The shared serial handler `CBusLoxC232Handler.HandleFragmentedData` checks type `0x0A` in [Gen1 10.0.9.24 through 17.3.12.11](../csv/ExtensionServer.csv). The serial type is distinct from the fragment command `0x44`.

<!-- extension-header-audit -->
## Older firmware comparison

**9.0.8.22** and **10.3.11.7** have no `0x7C` entry. **10.5.4.16** adds the entire command including the pause. The V2 receiver already accepts B0–B4 in **10.1.12.20**.

Both `0x69` and `0x71` are present throughout V1. **10.3.11.7** adds fragment reception (`0x44–0x46`). In **10.5.4.16** the `0x7C` handler stores B5–B6 as a little-endian halfword at configuration +0x1C (`0x39F4–0x39F6`). The transmit path skips the extra wait for zero. Otherwise it calculates the deadline as current tick + pause + 1 (`0x370C–0x372A`). Gen1 first fills those bytes in the sampled **11.0.4.29** bundle.

**10.3.11.7** is the first V1 sample here with both shared fragment types `0x18` and `0x19`. The paired comparisons start at `0x11D4`. These are inner types carried by the fragment transport.

| LoxC485 firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | 0x12C4 | 0x69 0x71 |
| 10.3.11.7 | 10.3.11.25 | 0x142C | Adds 0x44 0x45 0x46 |
| 10.5.4.16 | 11.0.4.29 | 0x1438 | Adds 0x7C |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)
