# SilentGlissCurtainTree (0x8037)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.11.10 · Config 17.3.12.11 record 375** (tagged configuration at `0x1160`, receive callback at `0x1138`)

Config 17.1.7.27 contains no standalone image for this ID.

Wire command → receive event via the translator at `0x10274`. `0x80 → 0x80`, `0x81 → 0x82`, `0x8E → 0x81`.

The receiver at 0x5E44 keeps the low 16 bits of the value. Event `0x82` retains the index. Events `0x80` and `0x81` use `0xFF`. Like [Silent Gliss](LoxoneLinkNATTreeSilentGliss.md), `0x46`, `0x47` and `0x48` consume a word, halfword and byte respectively. Additional tags `0x49` and `0x4A` pass words to 0x3358 with selectors 1 and 0 (0x11E8–0x11FE).

### Receive audit

**17.1.4.22** already has the two extra Curtain tags `0x49` and `0x4A`. They persist through **17.3.11.25**. The shared event trio does not distinguish the Curtain model from the other motor handler. The device-specific meaning of `0x46` remains open.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 17.1.4.22, 17.2.9.14, 17.2.9.22, 17.2.10.4, 17.3.11.10, 17.3.11.25 | 80–82 | 46–4A |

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
| 17.3.11.10 | `0x1138` | 6 | `0xa130` | `0xc35a` | `0xa138` | `0x106EA` | +3 at `0x1142` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 17.3.11.10 | `0x9280` | `0x933A` | `0xA090` | +3 → `0x1156` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.1.4.22 | `b44e30fd` | `0x107a0` | `0x107d0` | `0x2001b258` |
| 17.2.9.14 | `4e377340` | `0x11688` | `0x116b8` | `0x2001b358` |
| 17.2.9.22 | `a68e50a2` | `0x117b4` | `0x117e4` | `0x2001b360` |
| 17.2.10.4 | `662cfe07` | `0x118d4` | `0x11904` | `0x2001b368` |
| 17.3.11.10 | `2cb26ca9` | `0x12188` | `0x121b8` | `0x2001b3e8` |
| 17.3.11.25 | `c7649a08` | `0x121ac` | `0x121dc` | `0x2001b3e8` |

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
