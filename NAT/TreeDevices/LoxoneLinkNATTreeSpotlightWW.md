# SpotlightWWTree (0x8035)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.9.29 · Config 17.3.12.11 record 311** (tagged configuration at `0xFC8`, receive callback at `0xC8C`)

Config 17.1.7.27 contains no standalone image for this ID.

Wire command → receive event via the translator at `0x8940`. `0x84 → 0x83`, `0x88 → 0x8E`, `0x8A → 0x9B`, `0x8B → 0xB0`. In the `0x8B` event body, bytes 0–3 carry the comparison word, 5–6 the fade and 10 the output level. The RGBW dimmer reads its comparison word from the reassembled body at 8–11. The two offsets refer to different processing stages.

The receiver selects `0x83`, `0x8E`, `0x9B` and `0xB0`. The grouped path checks the leading four bytes against the identifier. A zero fade becomes 1. `0x40` stores the low 16 bits at 0x1032–0x1038, matching the [WD light](LoxoneLinkNATTreeWDLight.md) layout.

| Layout | Total bytes | Device firmware observed |
| --- | ---: | --- |
| Tagged | Variable | 17.3.9.29 |

Only one firmware version was found for this ID. Its introduction date is unknown.

## Miniserver evidence

**10.0.9.24** already builds grouped `0x8B`. **17.3.12.11** confirms the [broadcast layout](../LoxoneLinkNATTreeServer.md#lighting). Bytes 2–3 are fade, byte 7 is white and 8–11 hold the group ID. These correspond to event-body offsets 5–6, 10 and 0–3. The server’s byte 0 is absent from that normalized body. The device compares the group with a narrowed 16-bit identifier. A separate named server writer for this product was not established, so the Gen 3 pair layout cannot be assumed.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.3.12.11** is the first sampled Config listing Spot WW Tree as resource 10864. The older LED Spot WW names at 10826 and 10834 identify different catalog entries. The old 24-byte fixed record cannot be inferred from that name. The `0x8B` translation above is confirmed by the 17.3.9.29 receiver.

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.9.29** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts class 0 (addressed) and class 1 (broadcast) when +3 is zero.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 17.3.9.29 | `0xc8c` | 6 | `0x29c8` | `0x404a` | `0x29d0` | `0x8CBC` | +3 at `0xC96` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 17.3.9.29 | `0x1DA4` | `0x1E5E` | `0x2928` | +3 → `0xE76` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.3.9.29 | `908c7ded` | `0x38ac` | `0x38c8` | `0x2000210c` |
| 17.4.12.17 | `71119ce7` | `0x80b0` | `0x80cc` | `0x200025c0` |

No matching `0xEE` dispatcher was found in the following firmware.

- 17.1.4.22, 17.1.7.9

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
