# DMX Extension (`0x04`)

A full DMX frame carries the start code `0x00` followed by 512 one-byte channel values. A DMX device can have multiple channels (RGBW needs 4). From an electrical standpoint DMX is an RS485 bus with a fixed 250kbit baudrate.

The DMX Extension also uses DMX RDM to find Loxone 24V RGBW Dimmers automatically.

It is up to the DMX extension to handle the fading (via the slewrate) and applies and optional gamma correction, called 'Perception Correction' in Loxone Config. The gamma correction is quite simple:

    result=(value*value)/255


## Additional commands

[DMX V2 firmware](../csv/LegacyFirmware.csv) **10.1.12.19, 10.3.11.8, 13.1.10.24 and 16.3.3.17** dispatch `0x64` and `0x74` separately.

| Command |      Phase    | Dir | B0 | val16 | val32 | Description |
| ------- | ------------- | --- | -- | ----- | ----- | ----------- |
|  0x08   | Loxone Config | S→E |    |       |       | Identity LED. `val16` contains the Manufacturer Id, `val32` the Device Id, which allows identifying DMX devices. If one of the values is 0, then the DMX Extension will identify itself. |
|  0x64   |               | S→E |    |       |       | Search for DMX devices (see below) |
|  0x74   |               | S→E |    |       |       | Learn DMX, Channel:`B0+(B1<<8)` (1-512), Value:`B2` (0xFF:full brightness, Loxone Config only uses this value) |

## Searching for DMX devices

On request from Loxone Config DMX devices can be search automatically. This is done via DMX RDM, which is vendor agnostic, but the Loxone DMX extension only reports devices with their own manufacturer id (0x2637). Loxone Config does not have that restriction, so a different DMX extension could detect other vendors as well.

The extensions sends back one package per detected DMX device with the DMX UID in the first 6 bytes (`B0-B3` = DeviceId, `B4-B5` = Manufacturer ID). `B6` contains the low byte of the (DMX channel - 1). DMX channels are numbered from 1–512, but reported back as 0-511.

| Command | Description |
| ------- | ----------- |
|  0x12   | DMX device with a channel <= 256 |
|  0x13   | DMX device with a channel <= 256, no more devices |
|  0x64   | DMX device with a channel > 256 |
|  0x65   | DMX device with a channel > 256, no more devices |

If no DMX devices are detect at all, a `0x65` command is send back with an empty package (`B0-B6` are all `0x00`)

## Setting a DMX device

In [20 Gen1 builds from 10.0.9.24 through 17.3.12.11](../csv/LegacyServer.csv), `SendActorValue` passes fragment types `0x0D` and `0x0E` and `InitRdmDevice` passes `0x0F`. Gen1 **17.3.12.11** also sends type `0x13` in `SendCompositeActorValue` at `0x445588 + 0x334`. These values identify the inner payload.

The DMX devices are all controlled via fragmented messages, as described in the legacy extension protocol document.

| fragment type | Name |
| :-----------: | :---------- |
|       `0x0D`  | DMX Send Actor |
|       `0x0E`  | DMX Send Dimming |
|       `0x0F`  | DMX Init RDM Device |
|       `0x13`  | DMX Send Composite Actor (10 bytes) |
| `0x1A` | Extended composite actor (14 bytes) |

### Actor Types

The type is in most set package and has the following values:

|   Type | Name |
| -----: | :---------- |
|      0 | Standard White (1 channel) |
|      1 | Standard RGB (3 channels) |
|      2 | Standard RGBW (4 channels) |
|      3 | Standard Lumitech |
|      8 | Smart White (1 channel) |
|      9 | Smart RGB (3 channels) |
|     10 | Smart RGBW (4 channels) |
|     11 | Smart Lumitech |

### Send Actor Package (Standard Actors)

This package is send for standard actors only.

| Offset | Name |
| -----: | :---------- |
|      0 | Type (see above) |
|      1 | Slewrate (0…100: in %/s), Bit 7:Gamma is active |
|    2-3 | Channel minus 1 (range:0-511) |
|    4-7 | Data for up to 4 DMX channels |

Data contains the following, all are scaled in the range 0 (0%) to 255 (100%).

- Standard White : Data[0] = white value
- Standard RGB : Data[0]=red, Data[1]=green, Data[2]=blue
- Standard RGBW : Data[0]=red, Data[1]=green, Data[2]=blue, Data[3]=white
- Standard Lumitech is more complicated, because it supports two modes: RGB and Dual-White. They always use 4 DMX channels.

    Data[0] = 20 => Lumitech Dual White
    Data[1] = Brightness
    Data[2] = Colour temperature in kelvin (scaled from 0=2700K to 255=6500K)
    Data[3] = unused

    Data[0] = 101 => Lumitech RGB
    Data[1] = Red
    Data[2] = Green
    Data[3] = Blue

Because all values are scaled by the Miniserver into the 0-255 range, it can be tricky to send specific values to a DMX device, which might be necessary to select a specific function. There is an undocumented trick: select the source value high to 777777 and the destination value also to 777777 in Loxone Config. With these magic values, the Miniserver will send the value as-is in Data[0]! As you can see this only withs with a Standard White actor, because multiple channels are not supported.

### Send Dimming Package (Standard Actors)

This function is identical to "Send Actor", except that the Device Id is tested. If the top 4 bits are `0xD`, then the Slewrate is reset to 0. Current Loxone 24V RGBW Dimmers have `0xE` in the top 4 bits. I can only assume that at some point a dimmer without support for a Slewrate existed.

| Offset | Name |
| -----: | :---------- |
|    0–7 | Send Actor Package (see above) |
|   8-11 | Device Id |

### Init RDM Device

Configures DMX device via RDM by sending a SET 'DMX START ADDRESS'. Only sends to the Loxone Manufacturer ID. The extension tries to send this RDM command 3 times. The Miniserver does not get a response from this command.

| Offset | Name |
| -----: | :---------- |
|    0-3 | Slewrate (ignored) |
|    4-7 | Gamma (ignored) |
|   8-11 | RGBW (ignored) |
|  12-13 | Channel |
|  14-17 | Device Id |

### Send Composite Actor (Smart Actors)

The [20 Gen1 senders](../csv/LegacyPayloads.csv) from **10.0.9.24 through 17.3.12.11** send exactly 10 bytes for type `0x13`. The earlier table included two extra bytes. The base unit is reported as 100 ms. Bit 14 multiplies the duration by ten.

| Offset | Name |
| -----: | :---------- |
|    0–7 | Send Actor Package (see above) |
| 8–9 | Time. Bits 0–11 contain the count (`0x0FFF`). Bit 14 selects ×10. Bit 15 selects the [fade time basis](#fade-time-basis). |

The 12-bit extraction is at `0x4F46` in **10.1.12.19**, `0x51B0` in **10.3.11.8**, `0x4DBE` in **13.1.10.24** and `0x4E72` in **16.3.3.17**. Bits 12 and 13 contribute nothing to this count.

### Extended composite actor (0x1A)

The first sampled Gen1 sender using this type is **14.0.3.28**, following **13.0.7.26**. The 14-byte path remains present through **17.3.12.11**. The latter builds the record in `SendCompositeActorValue` at `0x445588` and sends it at `0x445B8C`. Device firmware **13.1.10.24** and **16.3.3.17** already contain the corresponding time extraction at `0x4F60` and `0x501C`.

| Offset | Gen1 17.3.12.11 |
| --- | --- |
| 0 | Actor type `0x18` |
| 1 | Initialized to zero |
| 2–3 | Channel minus one |
| 4–5 | Low half of the source value, clamped to the limits below |
| 6–7 | High half of the source value |
| 8–9 | Lower limit |
| 10–11 | Upper limit |
| 12–13 | Time, same count and bits 14–15 as 0x13 |

### Fade time basis

**10.1.12.19, 10.3.11.8, 13.1.10.24 and 16.3.3.17** use bit 15 to choose what distance the programmed time covers. **Clear** means time per full scale (255 steps). **Set** means time for the requested change. The target stays the same. This applies to `0x13` and, in the last two images, `0x1A`.

Compute the duration in milliseconds as `D = (time & 0x0FFF) * 100` and multiply by 10 if bit 14 is set. Let `M` be the largest absolute difference between current and target levels in the group. Zero duration or `M ≤ 6` copies the targets immediately. Otherwise each changing channel with absolute difference `d` uses the following step interval in milliseconds.

| Bit 15 | One channel | Multiple channels |
| --- | --- | --- |
| 0 | `D / 255` | `(D * M) / (255 * d)` |
| 1 | `D / d` | `D / d` |

Division truncates and the interval saturates at 65535. The code uses a minimum divisor distance of 1 for unchanged channels. For a single channel going from 0 to 51, `0x0033` gives 20 ms per step (about 1.02 s total). With `0x8033` the same change takes 100 ms per step (about 5.1 s).

| DMX V2 firmware | Signed high byte | Set division | Clear division, group |
| --- | --- | --- | --- |
| 10.1.12.19 | `0x4CD8` | `0x4D1A` | `0x4D62` |
| 10.3.11.8 | `0x4F50` | `0x4F92` | `0x4FDA` |
| 13.1.10.24 | `0x4B5C` | `0x4B9E` | `0x4BE6` |
| 16.3.3.17 | `0x4C10` | `0x4C52` | `0x4C9A` |

In **16.3.3.17** both callers (`0x4FFC`, `0x5112`) use the helper at `0x4B94`. It tests the largest change at `0x4BF8` and stores the interval at `0x4CAC`. [All 20 Gen1 builds](../csv/TimingServer.csv) test the high byte's top bit. **17.3.12.11** adds `/100%` to its diagnostic only when the bit is clear (`SendCompositeActorValue` +0x27C).

<!-- extension-header-audit -->
## Older firmware comparison

All four V1 builds handle `0x64` and `0x74` separately. The changes occur inside the fragment receiver. **9.0.9.15** already has the short composite handler (`0x112A` table, `0x13` → `0x1142`). **10.3.11.7** adds the shared `0x18` and `0x19` types at `0x11D2`. Neither table reaches `0x1A`.

**13.1.9.21** introduces the extended composite receiver in this sample. Its table at `0x13B8` sends `0x13` to `0x1408` and `0x1A` to `0x1414`. **16.3.3.17** retains both at `0x13B0` and `0x13BC` (table `0x1360`). V2 first shows the extended form in **13.1.10.24**. Config **14.0.3.28** contains the first sampled Gen1 sender.

The V1 fade calculation already distinguishes the two time bases. In table order the high-byte masks are at `0x3A88`, `0x3AFC`, `0x495C` and `0x48CC`. The set-bit divisions use channel distance at `0x3AD4`, `0x3B48`, `0x497A` and `0x48EA`. The shared firmware number **16.3.3.17** identifies different binaries on V1 and V2.

| LoxCDMX firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 9.0.9.15 | 10.0.9.24 | 0x139C | 0x44 0x45 0x46 0x64 0x74 · fragments 0x0D–0x0F, 0x13 |
| 10.3.11.7 | 10.3.11.25 | 0x145C | No change · adds fragments 0x18–0x19 |
| 13.1.9.21 | 14.0.3.28 | 0x16D0 | No change · adds fragment 0x1A |
| 16.3.3.17 | 17.1.6.30 | 0x1674 | No change · same fragments |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)
