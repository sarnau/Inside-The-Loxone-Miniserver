# Various LED devices

All LED devices seem to share the same protocol, so I document them all in one document.

- LED Surface Mount Spot RGBW Tree (0x8007)
- LED Surface Mount Spot WW Tree (0x800e)
- LED Spot RGBW Tree Gen 1 (0x8008)
- LED Spot WW Tree Gen 1 (0x800f)
- LED Spot RGBW Tree (0x8016)
- LED Spot WW Tree (0x8017)
- LED Pendulum Slim RGBW Tree (0x8011)

The dimming is updated at a fixed frequency between 123Hz and 1kHz. It seems the frequency can not be changed, but the software would support that.


|           Type | Dir | Description |
| -------------- | --- | ----------- |
|           RGBW | S→E | 4 bytes (RGBW) in value32 for standard devices |
| Composite RGBW | S→E | 4 bytes (RGBW) in value32 for smart devices |

Standard Device with two actuators:
Dimmer RGB: RGB=RGB from value32, WW=0
Dimmer WW: RGB=0, WW=W from value32

Standard Device with 4 individual channels:
Changes in the same cycle will be transmitted as one message!

Smart Device have a fade time, which is managed by the device. The fade time is either in 1/10s (bit 14=0) or in seconds (bit 14=1). The standard devices always use the fade rate, but it can be disabled by setting bit 0 to bit 3 in `B1` (for the four RGBW components). If any of the bits 0-2 are set, fading is disabled for RGB. If bit 3 is set, it is disabled for white. So, it can strangely be disabled independently.


Configuration Version 1:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|        8 | 0…101 | Red: Loss of connection value in % (101% = Retain Last State) |
|        9 | 0…101 | Green: Loss of connection value in % (101% = Retain Last State) |
|       10 | 0…101 | Blue: Loss of connection value in % (101% = Retain Last State) |
|       11 | 0…101 | White: Loss of connection value in % (101% = Retain Last State) |
|       12 | 0…100 | Red: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       13 | 0…100 | Green: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       14 | 0…100 | Blue: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |
|       15 | 0…100 | White: Fade Rate in % (0%=Jump), Bit 7: Gamma/Perception correction active |

Smart devices do not use the fade rate from the configuration (it is set to "Jump" and perception correction is always active), because the fade is transmitted with each command.

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

### CeilingSpotRgbwTree · `0x8007`

**13.3.1.15 · Config 17.3.12.11 record 279** (fixed revision 1, 24 bytes, registration at `0x1084`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The receive dispatcher at 0x10D4 selects `0x84` and `0x88`. The 24-byte revision 1 record retains the four channel defaults at 8–11, fade settings at 12–15 and actuator fields at 16–19. The presence of four slots does not imply four physical outputs.

#### Receive audit

All seven IDs select ordinary `0x84` and `0x88` and reassembled `0x8B` on the other address path. The sampled firmware versions differ by product. The common 24-byte layout leaves bytes 8–19 for device data. Per-channel reads can use indexing, so a missing direct load for an individual colour does not establish that the channel is absent.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.25, 10.3.11.8, 10.3.11.11, 13.3.1.15 | 1/24 | 84, 88 | — | — | 8B |

### DownlightSpotRgbwTree · `0x8008`

**10.3.11.11 · Config 17.3.12.11 record 200** (fixed revision 1, 24 bytes, registration at `0x4c7c`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The receive dispatcher at 0x4D0C selects `0x84` and `0x88`. The 24-byte revision 1 record retains the four channel defaults at 8–11, fade settings at 12–15 and actuator fields at 16–19. The presence of four slots does not imply four physical outputs.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.25, 10.3.11.8, 10.3.11.11, 17.4.12.15 | 1/24 | 84, 88 | — | — | 8B |

### CeilingSpotWwTree · `0x800e`

**13.3.1.15 · Config 17.3.12.11 record 361** (fixed revision 1, 24 bytes, registration at `0x1084`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The receive dispatcher at 0x10D4 selects `0x84` and `0x88`. The 24-byte revision 1 record retains the four channel defaults at 8–11, fade settings at 12–15 and actuator fields at 16–19. The presence of four slots does not imply four physical outputs.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.25, 10.3.10.28, 10.3.11.11, 13.3.1.15, 17.4.12.15 | 1/24 | 84, 88 | — | — | 8B |

### DownlightSpotWwTree · `0x800f`

**10.3.11.11 · Config 17.3.12.11 record 367** (fixed revision 1, 24 bytes, registration at `0x4c7c`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The receive dispatcher at 0x4D0C selects `0x84` and `0x88`. The 24-byte revision 1 record retains the four channel defaults at 8–11, fade settings at 12–15 and actuator fields at 16–19. The presence of four slots does not imply four physical outputs.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.25, 10.3.10.28, 10.3.11.11, 17.4.12.15 | 1/24 | 84, 88 | — | — | 8B |

### PendantLightRgbwTree · `0x8011`

**13.3.1.15 · Config 17.3.12.11 record 305** (fixed revision 1, 24 bytes, registration at `0x1088`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The receive dispatcher at 0x10D8 selects `0x84` and `0x88`. The 24-byte revision 1 record retains the four channel defaults at 8–11, fade settings at 12–15 and actuator fields at 16–19. The presence of four slots does not imply four physical outputs.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.25, 10.3.11.8, 10.3.11.11, 13.3.1.15, 17.4.12.15 | 1/24 | 84, 88 | — | — | 8B |

### RdsSpotRgbwTree · `0x8016`

**17.1.5.27 · Config 17.3.12.11 record 323** (fixed revision 1, 24 bytes, registration at `0x10e0`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The receive dispatcher at 0x1134 selects `0x84` and `0x88`. The 24-byte revision 1 record retains the four channel defaults at 8–11, fade settings at 12–15 and actuator fields at 16–19. The presence of four slots does not imply four physical outputs.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.25, 10.3.11.8, 10.3.11.11, 13.3.1.15, 17.1.5.27, 17.4.12.15 | 1/24 | 84, 88 | — | — | 8B |

### RdsSpotWwTree · `0x8017`

**13.3.1.15 · Config 17.3.12.11 record 217** (fixed revision 1, 24 bytes, registration at `0x1088`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The receive dispatcher at 0x10D8 selects `0x84` and `0x88`. The 24-byte revision 1 record retains the four channel defaults at 8–11, fade settings at 12–15 and actuator fields at 16–19. The presence of four slots does not imply four physical outputs.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.1.25, 10.3.10.28, 10.3.11.11, 13.3.1.15 | 1/24 | 84, 88 | — | — | 8B |

## Miniserver evidence

The seven fixed-layout writers use 24-byte revision 1 records in **17.3.12.11**. The server already sends RGBW `0x84`, composite RGBW `0x88` and composite white `0x8A` in **10.0.9.24**. The shared sender adds tunable white `0xA8` by **13.0.7.26**. This dates the sender, not support in every lamp. See [lighting payloads](../LoxoneLinkNATTreeServer.md#lighting).

| Server class | 17.3.12.11 initializer |
| --- | --- |
| CeilingSpotRGBW | `0x964c44` |
| DownlightSpotRGBW | `0x969b1c` |
| CeilingSpotWW | `0x965418` |
| DownlightSpotWW | `0x96a310` |
| PendantLightRGBW | `0x96c890` |
| RdsSpotRGBW | `0x96af7c` |
| RdsSpotWW | `0x96b76c` |


[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

In **17.3.12.11** the analog-output property menu (`0x624E64`) distinguishes retain, on, off and an explicit value. In the fixed percentage fields, 101 means retain. The `0x8B` group selector is a separate identifier. Status LED suppression and brightness values should be decoded independently.

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- `0x8007` · 10.0.7.25, 10.2.1.25, 10.3.11.8, 10.3.11.11, 13.3.1.15
- `0x8008` · 10.0.7.25, 10.2.1.25, 10.3.11.8, 10.3.11.11, 17.4.12.15
- `0x800e` · 10.0.7.25, 10.2.1.25, 10.3.10.28, 10.3.11.11, 13.3.1.15, 17.4.12.15
- `0x800f` · 10.0.7.25, 10.2.1.25, 10.3.10.28, 10.3.11.11, 17.4.12.15
- `0x8011` · 10.0.7.25, 10.2.1.25, 10.3.11.8, 10.3.11.11, 13.3.1.15, 17.4.12.15
- `0x8016` · 10.0.7.25, 10.2.1.25, 10.3.11.8, 10.3.11.11, 13.3.1.15, 17.1.5.27, 17.4.12.15
- `0x8017` · 10.0.7.25, 10.2.1.25, 10.3.10.28, 10.3.11.11, 13.3.1.15

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
