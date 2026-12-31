# Modbus Extension (`0x09`)

The extension converts Link commands to Modbus RTU over RS485. The following tables describe the firmware builders. A serial capture is still needed to verify the bytes at the terminals.

## Write commands

`B0` is the target address. The Link register number is little-endian in `B1–B2`. The extension puts `B2 B1` on the serial line. The table shows the remaining bytes before the RTU CRC, which is appended low byte first.

[Device firmware offsets and hashes](../csv/LegacyFirmware.csv) · [Gen1 sender offsets](../csv/ExtensionFields.csv)

**Earlier V2 group** covers **10.2.1.27, 10.3.11.8, 12.4.6.20, 13.0.7.7 and 14.4.8.7**. The first changed image in the archive is **15.0.3.20**.

| Link | RTU function | Earlier group | 15.0.3.20 |
| --- | --- | --- | --- |
| `0x5D` | `05` single coil | `B3 B4` | Same |
| `0x5E` | `06` single register | `B3 B4` | Same |
| `0x5F` | `10` multiple registers | `00 01 02 B3 B4` | Same |
| `0x60` | `10` multiple registers | `00 02 04 B3 B4 B5 B6` | Same |
| `0x61` | `06` single register | `B3 B4 B5 B6` | `B3 B4` |
| `0x62` | `10` multiple registers | `00 01 04 B3 B4 B5 B6` | `00 01 02 B5 B6` |
| `0x63` | `0F` multiple coils | Excluded by the ordinary receive dispatcher | `B6 B5 01 B4` if B5 ≤ 8, otherwise `B6 B5 02 B3 B4` |

The earlier `0x61` and `0x62` forms differ from [standard Modbus §§6.6 and 6.12](https://www.modbus.org/docs/Modbus_Application_Protocol_V1_1b3.pdf). The earlier builder already contains a case for `0x63`, but the receive check stops at `0x62`. **15.0.3.20** raises the limit at `0x5512`. Its dispatch tables start at `0x5204` and `0x5232`. The `0x62` path shifts the Link value right by 16 bits at `0x5270`. The `0x63` path selects the count and packed data at `0x5308–0x5352`. For example, a quantity of eight uses B4 alone.

All 20 sampled Gen1 senders (**10.0.9.24–17.3.12.11**) distinguish `0x60` from `0x62`. In **17.3.12.11**, `GenerateAnalogOutValue` selects `0x60` when flag `0x20` is set and `0x62` otherwise for function 16 with type codes 2–4. A sender supporting a command does not establish receiver support.

## Reading registers

The Modbus extension calls the Modbus read function automatically and sends the values back to the Miniserver. It has to be configured for that. This is done by uploading the configuration via a fragmented package of type `0x06` (config). In [20 Gen1 builds from 10.0.9.24 through 17.3.12.11](../csv/LegacyServer.csv), `CBusLoxC485MHandler.SendConfig` passes **28 + 8 × N bytes** to `SendCfgData` on the configuration upload path. One entry produces 36 bytes. Gen1 17.3.12.11 clears `0x810` bytes in `Reset`. That buffer size does not determine the transmitted length.

| Offset |  Type  | Description |
| -----: | :----: | :---------- |
|      0 | 32-bit | `0xFEEDBEEF` (bytes `EF BE ED FE`), written by all 20 sampled Gen1 initializers |
|      4 | 16-bit | Settings revision 1. The six sampled receivers check revision and the `0x810` upper bound |
|      6 |  8-bit | 0:automatic timing (based on the baudrate), !=0:manual timing flag (timing pause and timing timeout are used) |
|      7 |  8-bit | 0x00, unused filler |
|      8 | 32-bit | baudrate (2400,4800,9600 or 19200 are typical) |
|   0x0C |  8-bit | wordlength (5,6,7,8, Modbus requires 8) |
|   0x0D |  8-bit | parity (0=no parity, not in the Modbus specification, but very common) |
|   0x0E |  8-bit | one/two stop-bits (0=one stop-bit) |
|   0x0F |  8-bit | protocol == 3 (Modbus?) |
|   0x10 | 32-bit | timing pause, default: 10ms between packages |
|   0x14 | 32-bit | timing timeout, default: 1000ms for a response |
|   0x18 | 32-bit | number of entries in the following table |
|   0x1C | N × 8 bytes | Read requests, with N from `0x18` |

The transmitted record ends after the last entry. Do not expect a fixed filler at `0x80C`.

Description of a single 8-byte entry:

| Offset | Description |
| -----: | :---------- |
|      0 | Device address byte. Zero denotes broadcast and is unsuitable for a read requiring a reply. |
|      1 | Function in bits 0–4. Bits 5–7 carry the low three bits of the source flags |
|      2 | 16-bit register number |
|      4 | 32-bit polling cycle and flags |

Gen1 **10.0.9.24–13.0.7.26** packs the request in `SendConfig`. In **14.0.3.28–17.3.12.11** the matching code is in `BusDeviceMainLoop`. For **17.3.12.11**, offsets `0x448FD8 + 0x70…0xE4` show that function and flags share byte 1. The source flag bits 5–7 also become polling word bits 13–15. Counts above 4095 are divided by 10 with truncation and bit 12 set. Modbus firmware **15.0.3.20** masks the function with `0x1F` at `0x4EBC` and `0x4EEC`.

The polling word uses these fields.

| Bit(s) | Description |
| -----: | :---------- |
|   0…11 | polling cycle |
|     12 | 0:100ms, 1:1000ms; factor for the polling cycle to have the delay in ms |
|     13 | Request two registers for one 32-bit value, subject to the 15.0.3.20 check below |
|     14 | register order (0:low/high, 1:high/low) |
|     15 | byte order (0:MSB, 1:LSB) |

The Modbus extension enforces a minimal 5s polling interval. A custom Modbus extension may not enforce it.

### Adjacent requests and register width

**Each selected entry produces its own request** in the tested Modbus Extension builders. Adjacent addresses and equal intervals did not increase the quantity. A two-register read represents one configured value. In [#34](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/34) the reporter observed that a healthy adjacent sensor remained available when the other failed. The firmware version for that observation is unknown.

| Extension firmware | Two adjacent 16-bit entries, FC03 or FC04 | One entry with polling word `0x2064` | One entry with `0x6064` |
| --- | --- | --- | --- |
| V1 **9.0.8.22, 10.2.1.26, 10.3.11.7, 12.4.6.20, 14.4.8.7** | One register each | 2 registers | 2 registers |
| V2 **10.2.1.27, 10.3.11.8, 12.4.6.20, 13.0.7.7, 14.4.8.7** | One register each | 2 registers | 2 registers |
| V1 and V2 **15.0.3.20** | One register each | **1 register** | 2 registers |

**15.0.3.20** first checks whether either bit 6 or 7 of entry byte 1 is set (V1 file offsets `0x48EC…0x4902`, V2 `0x4F58…0x4F62`). If both are clear the quantity is one. Otherwise polling bit 13 selects one or two. With the Gen1 flag copies described above, FC03 byte `23` and word `2064` yield one, while `63/6064` and `A3/A064` yield two. These flags also affect ordering. The test does not establish which combinations Config offers.

The [12 firmware traces](../csv/ModbusRequests.csv) give file offsets, hashes and RTU bytes at the CRC routine, before CRC16. The offline emulator selected each entry in turn, entering the older inline builders after index selection. A and B use unit `11` and consecutive addresses `1234` and `1235` (hex). The first two FC03 entries in Link configuration `0x06` were `11 03 34 12 64 00 00 00` and `11 03 35 12 64 00 00 00`. Mixed polling replaces the second `64` with `C8`.

| Input to the extension | RTU result in all 12 builds, hex |
| --- | --- |
| FC03 at 10 s / 10 s or 10 s / 20 s | `11 03 12 34 00 01` and `11 03 12 35 00 01` |
| Adjacent coils, discrete inputs or input registers at 10 s | Same starts and quantity 1 each, function `01`, `02` or `04` respectively |
| Independent Link writes `5D` or `5E` to A and B | FC05 with `FF 00` or FC06 with `56 78`, one addressed item per command |
| Independent `5F` writes to A and B | FC10 starting at each address with `00 01 02 56 78` |
| One `60` write at A | `11 10 12 34 00 02 04 56 78 9A BC`, one command spanning both registers |

The [simulated responder](../Code/tests/test_priority2.py) rejects any span containing B with exception `02`. A alone returns `11 03 02 56 78`, B alone returns `11 83 02`, and a two-register read at A returns `11 83 02` with no partial value. Single-item writes at A succeed independently of B. The two-register write at A returns `11 90 02`. These are simulated RTU responses. The tests do not exercise Link error translation, retries, scheduler timing, queue contention, Config object selection or physical serial traffic.

### RTU read frames

For read coils (1) and read discrete inputs (2):

    `address` `function code` `MSB register number` `LSB register number` 0x00 0x01 CRC16-Modbus
    
For read holding registers (3) and read input register (4):

    `address` `function code` `MSB register number` `LSB register number` 0x00 0x01/0x02 CRC16-Modbus

See [register width by version](#adjacent-requests-and-register-width) for the quantity selection.

For any other function code:

    `address` `function code` `MSB register number` `LSB register number` CRC16-Modbus

The reply is parsed (based on the function code and the bits in the polling cycle flags) and send back to the Miniserver. If an error occurs, an error command is reported back:

| Command |             B0 | B1/B2 |      B2/B3      |     B4/B6    | Description |
| ------- | -------------- | ----- | --------------- | ------------ | ----------- |
|  0x1C   | Modbus address |   0   | Value Low       |  Value High  | Confirmation from a write function (Write Single Coil, Write Single Register, Write Multiple Coils, Write Multiple Registers) with the new value |
|  0x1C   | Modbus address |   1   | Modbus register | following 2 bytes after Modbus register | No response from the Modbus device |
|  0x1C   | Modbus address |   2   | Modbus register |    0x0000    | Package had a CRC error |
|  0x1C   | Modbus address |   3   | Modbus register | 16-bit value | Invalid response, e.g. from a different Modbus device or just garbage with a correct CRC |
|  0x1C   | Modbus address |   4   | Modbus register |    0x0000    | Invalid package length |
|  0x1C   | Modbus address |   5   | Modbus register | 16-bit value | Unexpected error, e.g. an unknown function code |
|  0x1C   | Modbus address |   6   |        ?        |       ?      | TX queue overrun (not sure if this one can happen) |
|  0x5C   | Modbus address |   0   | Value Low       |   Value High | The non-error reply contains the requested 32-bit value |

The value is send as a 32-bit value, it is extracted from the Modbus package in this way. `pkt` is the received Modbus package as specified in the Modbus documentation.

- read coils (1), read discrete inputs (2) simply return `pkt[3]`
- read exception status (7) returns `pkt[2]`
- read holding registers (3), read input register (4) checks if combine two registers (bit 13) is set. If so it takes a 32-bit value from `pkt[3-6]`. If the register order (bit 14) is set, then the upper/lower 16-bit are swapped. Then the byte order (bit 15) is applied. If a single 16-bit register is read (bit 13 is cleared), then a 16-bit from `pkt[3-4]` is read and only the byte order (bit 15) need to be applied.

<!-- extension-header-audit -->
## Older firmware comparison

### On-demand read from the Miniserver (`0x5C`)

**12.4.6.20** is the first sampled receiver with this separate request in both generations. The earlier V1 and V2 write dispatchers start at `0x5D`. Distinguish the request below from the value reply above.

| Link field | Request meaning |
| --- | --- |
| B0 | RTU address |
| B1 bits 0–4 | Function code |
| B1 bits 5–7 | Read flags. For functions 3 and 4, bit 5 requests two registers when set. See the 15.0.3.20 exception below. |
| B2–B3 | Little-endian register number, emitted as B3 then B2 |
| B4–B6 | Not copied by this handler |

The V1 handler queues one request and ignores another while that slot is occupied. In **12.4.6.20** the scheduler tests the flag at `0x32E6`, calls the read builder at `0x331C` and clears the flag. The builder splits B1 at `0x320E`, writes the RTU header at `0x31F4` and selects the register count at `0x327A`. For example, `0x5C 11 23 34 12 00 00 00` requests `11 03 12 34 00 02` before CRC (hex).

| Firmware | V1 queue routine | V2 command check |
| --- | --- | --- |
| 12.4.6.20 | `0x31A4` | `0x5358` |
| 13.0.7.7 | No V1 sample | `0x537C` |
| 14.4.8.7 | `0x35DC` | `0x5498` |
| 15.0.3.20 | `0x474C` | `0x550C` |

**15.0.3.20 on-demand exception.** Both generations use the configured count `N` as the index for the additional width check (V1 `0x4840…0x4844`, V2 `0x4EFA…0x4EFC`). They read `config[0x1D + 8*N]`, the function byte of the slot following the active entries. That byte lies outside the uploaded `28 + 8*N` bytes. In both emulated builders, with `N=1` and the same `5C 11 23 34 12 00 00 00` request, setting this byte to `00` gave quantity 1 and `40` gave quantity 2. Its value after a real configuration change remains unverified.

### V1 write and configuration history

The first five V1 versions below use four data bytes for `0x61` and `0x62`. **15.0.3.20** matches the changed V2 column above. The V1 builder selects two bytes at `0x4ED4`, shifts the `0x62` value by 16 at `0x4EE8` and handles `0x63` at `0x4F80`. Earlier internal builder tables include a seventh slot, but the Link dispatcher stops at `0x62`. All six configuration loaders check revision 1 at +4 and a maximum of `0x810` bytes (2064).

**10.3.11.7** is the first V1 sample here with both shared fragment types `0x18` and `0x19`. The paired comparisons start at `0x1330`. These are inner types carried by the fragment transport.

| LoxModbus485 firmware | First Config | Dispatch | Length check | Selected receive cases and changes |
| --- | --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | 0x1514 | 0x45BC | 0x44 0x45 0x46 0x5D 0x5E 0x5F 0x60 0x61 0x62 |
| 10.2.1.26 | 10.2.3.26 | 0x1514 | 0x45CC | No change |
| 10.3.11.7 | 10.3.11.25 | 0x15A0 | 0x4658 | No change |
| 12.4.6.20 | 13.0.7.26 | 0x115A | 0x3800 | Adds 0x5C |
| 14.4.8.7 | 14.4.9.25 | 0x113E | 0x2EAC | No change |
| 15.0.3.20 | 15.1.8.5 | 0x1760 | 0x5000 | Adds 0x63 |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)
