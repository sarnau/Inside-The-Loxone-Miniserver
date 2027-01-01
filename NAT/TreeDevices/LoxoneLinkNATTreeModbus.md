# ModbusTree (0x8026)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.3.1.8 · Config 17.3.12.11 record 312** (tagged configuration at `0x3316`, receive callback at `0x32E0`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

15.1.7.3 and 16.3.1.8 both dispatch `0xD0`. In the latter the decoder at 0x610 receives the bytes after the event number. Configuration tags above `0x53` are grouped in blocks of 20. The handler subtracts `0x54` and computes the remainder modulo 20. At remainder 0 the first value byte selects a handler (0x748–0x7AA). This is a repeated structure, not a series of independent scalar settings.

### Receive audit

**17.4.12.16** still selects `0xD0` and hands the body to `0x4144`. The tag callback delegates at `0x750E` to `0x426C`. Its repeating channel groups need separate decoding. An empty scalar column does not mean there are no configuration fields.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 15.1.7.3, 16.3.1.8, 17.4.12.16 | D0 | — |

## Miniserver evidence

The Tree Modbus wrapper appears by **15.1.8.5**. In **17.3.12.11** it delegates to a child (`0xC35060`). `GetNextConfigDataOffset` (`0xC3127C`) searches from `0x54` in steps of 20. `CLxModbusubdeviceHandler.LoadDeviceConfiguration` (`0xC31D80`) writes the following four-byte values relative to that base.

| Relative tag | Meaning |
| --- | --- |
| +0 | Handler type combined with the caller’s selector shifted left 16 bits |
| +1, +2, +3 | Baud rate, stop bits, parity |
| +4 | Modbus timing mode |
| +5, +6 | Inter-packet pause and reply timeout, each multiplied by 1000 before integer conversion |
| +7 | Constant 16 |

The base identifies a subdevice block. The stride does not imply 20 populated entries. See the [custom data envelope](../LoxoneLinkNATTreeServer.md#custom-data).

Server 17.3.12.11 · `CControlObjectTreeModbus.LoadDeviceConfiguration` at `0xc35060`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

The shared handler already exposes parity and timing in **14.0.3.28**. The Tree wrapper appears in **15.1.8.5**. In **17.3.12.11**, relative tag +3 is parity (0 none, 1 even, 2 odd), +4 is timing (0 auto, 1 manual), +5 is the inter-packet pause and **+6 is the reply timeout**. Both durations are sent in milliseconds. Config help 32809 describes automatic timing as 5 ms below 7000 baud and 50 bit periods otherwise, with a 1000 ms timeout. These are policy defaults, separate from the transmitted manual values.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 14.0.3.28 | 1266 | 14660 | Baud Rate |
| 14.0.3.28 | 1268 | 14664 | Stop Bits |
| 14.0.3.28 | 1269 | 14666 | Parity |
| 14.0.3.28 | 1270 | 32808 | Timing |
| 14.0.3.28 | 1271 | 32812 | Pause |
| 14.0.3.28 | 1272 | 32814 | Timeout |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

The dispatcher does not copy a receive class on the examined path.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 15.1.7.3 | `0x30d4` | 6 | `0x5860` | `0x706a` | — | `0xC31C` | +3 at `0x30DE` |
| 16.3.1.8 | `0x32e0` | 6 | `0x5a6c` | `0x727a` | — | `0xC5DC` | +3 at `0x32EA` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 15.1.7.3 | `0x49C4` | `0x4A7E` | `0x57C0` | +3 → `0x3102` |
| 16.3.1.8 | `0x4BD0` | `0x4C8A` | `0x59CC` | +3 → `0x330E` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.4.12.16 | `b2f235e9` | `0x11e7c` | `0x11eac` | `0x200086dc` |

No matching `0xEE` dispatcher was found in the following firmware.

- 15.1.7.3, 16.3.1.8

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
