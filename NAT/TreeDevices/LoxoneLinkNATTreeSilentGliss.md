# SilentGlissTree (0x8036)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.11.10 · Config 17.3.12.11 record 215** (tagged configuration at `0x1144`, receive callback at `0x111C`)

Config 17.1.7.27 contains no standalone image for this ID.

Wire command → receive event via the translator at `0x1059C`. `0x80 → 0x80`, `0x81 → 0x82`, `0x8E → 0x81`.

At 0x645C event `0x82` supplies an index and the low 16 bits of the value. Events `0x80` and `0x81` substitute index `0xFF`. Configuration `0x46` stores a word, `0x47` passes the low 16 bits and `0x48` passes the low byte (0x1188–0x11B8).

### Receive audit

**Earlier package identity.** The update filename suffix `3D0CD04465B450EB88DDD16F69E57135.upd` carries **17.1.4.22** under ID `0x8035` in **17.2.8.10** and **17.2.10.21**. In **17.3.9.16** the same suffix carries **17.2.9.14** under `0x8036`. Both images register callbacks at `0x111C` and `0x1144` and select events `80–82` and tags `46–47`. The suffix still maps to `0x8036` in **17.3.11.23** and **17.4.12.22**. This links the early motor image to the Silent Gliss update family. Its exact retail model remains unverified. The [other 0x8035 image](LoxoneLinkNATTreeSpotlightWW.md#receive-audit) belongs to a separate update.

The earlier **17.2.9.14** and **17.2.9.22** samples distinguish `0x46` and `0x47`. The direction field `0x48` appears by **17.2.10.4**. In **17.3.11.25** the event callback still reads a 32-bit word and keeps its low half. The source of the `0x46` value remains open.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 17.2.9.14, 17.2.9.22 | 80–82 | 46–47 |
| 17.2.10.4, 17.3.11.10, 17.3.11.25 | 80–82 | 46–48 |

## Miniserver evidence

**17.3.12.11** is the first sampled server with `ISilentGlissCommon.LoadDeviceConfigurationSG` (`0xB90E40`). It overrides common tag `0x02` with **86400 seconds** encoded in four bytes. Tag `0x47` contains rounded travel time and `0x48` direction inversion as 0 or 1. The writer also supplies rounded words `0x49` and `0x4A`. Only the Curtain receiver has both cases. The shared writer does not assign `0x46`.

`SetMotorPosition` at `0xB98290` sends `0x81` index 0 with the position multiplied by 1000 and rounded. `SG_SendTravelTimeToFirmware` at `0xB981A0` sends the rounded travel time on index 2. `SetLearnPacket` at `0xB984A8` uses `0x80` with zero index and flags and the learning value in the data word.

Server 17.3.12.11 · `CControlObjectTreeTubeMotor.LoadDeviceConfiguration` at `0xb96bf8`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.3.12.11** contains the project keys `SGTmin`, `SGTmax`, `SGAnchOp` and `SGAnchCl`. `SetAnalogInValue` (`0xB98BF4`) reads the index at byte 1 and the little-endian word at bytes 4–7. `HandleSGAnalogIn` (`0xB910D0`) dispatches the following device-to-server reports.

| `0x81` index | Meaning | Project field |
| ---: | --- | --- |
| 4 | Minimum travel time, divided by 1000 for seconds | `SGTmin` |
| 5 | Maximum travel time, divided by 1000 for seconds | `SGTmax` |
| 6 | Opening anchor, unscaled | `SGAnchOp` |
| 7 | Closing anchor, unscaled | `SGAnchCl` |

`SerializeSG` (`0xB91454`) binds the anchors to offsets `0x24` and `0x2C`. The configuration writer returns the rounded opening anchor as **`0x49`** and closing anchor as **`0x4A`**. Only the Curtain receiver has both cases. Property 3269 describes curtain opening style for the app. It does not identify tag `0x46`.

Config **17.3.12.11** is the earliest sampled executable containing `CControlObjectTreeTubeMotor`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 17.3.12.11 | 3262 | 33317 | Duration of complete movement [s] |
| 17.3.12.11 | 3269 | 62512 | Curtain type |
| 17.3.12.11 | 3268 | 33389 | Inverted Direction |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.11.10** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts only class 0 (addressed) when +3 is zero.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 17.3.11.10 | `0x111c` | 6 | `0xa458` | `0xc682` | `0xa460` | `0x10A12` | +3 at `0x1126` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 17.3.11.10 | `0x95A8` | `0x9662` | `0xA3B8` | +3 → `0x113A` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.2.9.14 | `03ce33d9` | `0x117a4` | `0x117d4` | `0x2001b300` |
| 17.2.9.22 | `1f8b67dd` | `0x11840` | `0x11870` | `0x2001b308` |
| 17.2.10.4 | `51f707f8` | `0x11dac` | `0x11ddc` | `0x2001b328` |
| 17.3.11.10 | `dc8a29b0` | `0x124b0` | `0x124e0` | `0x2001b398` |
| 17.3.11.25 | `97ead2c2` | `0x12b00` | `0x12b30` | `0x2001b3a8` |

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
