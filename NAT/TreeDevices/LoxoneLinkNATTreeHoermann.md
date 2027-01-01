# HoermannTree (0x8028)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**16.3.1.20 · Config 17.3.12.11 record 196** (tagged configuration at `0x990`, receive callback at `0x774`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

Wire command → receive event via the translator at `0xEBA4`. `0x80 → 0x80`, `0x8C → 0x9D`.

15.6.4.11 and 16.3.1.20 both select events `0x80` and `0x9D`. Tag `0x40` becomes a Boolean. `0x41` and `0x42` supply separate 32-bit values which are compared against previous settings (0x9DA–0xA50).

### Receive audit

In **17.4.12.16** both event branches depend on runtime state. The `0x80` path dereferences a state pointer before reading the digital word. With state above 4 it tests bit 0 at `0x7BC`. The offline sweep stopped at the pointer in both branches. The complete `0x9D` body and state transitions need additional evidence.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 15.6.4.11, 16.3.1.20, 17.4.12.16 | 80, 9D | 40–42 |

## Miniserver evidence

**16.0.6.3** already has the three-key writer. In **17.3.12.11** `IHoermannCommon.LoadDeviceConfiguration` at `0xBB39C0` emits four-byte scalars. `0x40` enables automatic movement-duration calculation. `0x41` is upward travel time and `0x42` downward travel time. The server stores tenths of a second and multiplies by 100 for transmission, giving milliseconds.

Server 17.3.12.11 · `CControlObjectTreeHoermann.LoadDeviceConfiguration` at `0xbb864c`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**16.0.6.3** through **17.3.12.11** distinguish automatic travel learning (2017), complete opening time (3059) and complete closing time (3060). Tags `0x41` and `0x42` therefore carry full-stroke durations. For example, 12.3 seconds becomes 12300 ms, sent as `0C 30 00 00`.

Config **16.0.6.3** is the earliest sampled executable containing `CControlObjectTreeHoermann`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 16.0.6.3 | 2017 | 38000 | Automatically learn travel durations |
| 16.0.6.3 | 3059 | 32611 | Opening duration |
| 16.0.6.3 | 3060 | 32613 | Closing duration |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

The dispatcher does not copy a receive class on the examined path.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 15.6.4.11 | `0x774` | 6 | `0x81ec` | `0x9b26` | — | `0xEE58` | +3 at `0x77E` |
| 16.3.1.20 | `0x774` | 6 | `0x832c` | `0x9c66` | — | `0xEFA0` | +3 at `0x77E` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 15.6.4.11 | `0x7350` | `0x740A` | `0x814C` | +3 → `0x822` |
| 16.3.1.20 | `0x7490` | `0x754A` | `0x828C` | +3 → `0x822` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.4.12.16 | `9b433e8b` | `0x13fc8` | `0x13ff8` | `0x20003dfc` |

No matching `0xEE` dispatcher was found in the following firmware.

- 15.6.4.11, 16.3.1.20

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
