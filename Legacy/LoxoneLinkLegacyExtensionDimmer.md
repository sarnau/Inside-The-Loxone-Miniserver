# Dimmer Extension (`0x02`)

The Dimmer has four outputs and eight digital inputs. Both hardware generations use legacy Link product `0x02`. The [version inventory](../csv/DimmerFirmware.csv) pairs each of the 20 Gen1 builds with its bundled device firmware, SHA-256 and offsets in the Gen1 image. All 20 bundles contain a V1 and a V2 image. The first ten V2 images use an older header with zero at `+0x1D0` and a size field at `+0x1C8` that is 342 less than the file length. Their version at `+0x1CC` and full image hashes match the named `LoxDIMM_V2.upd` files. Version boundaries below refer to the available samples.

| Generation | Device firmware | Config / Gen1 builds | Distinguishing behavior |
| --- | --- | --- | --- |
| V1 | 9.0.9.4 | 10.0.9.24 – 10.3.11.11 | Four spans applied locally, no range echo |
| V1 | 10.3.11.7 | 10.3.11.25 – 17.3.12.11 | Same Dimmer frames, adds common fragment reception (`0x44–0x46`) |
| V2 | 9.2.12.14 | 10.0.9.24 – 11.0.5.5 | Eight 32-bit intervals and three four-byte arrays. Range scaling in the driver |
| V2 | 11.1.6.9 | 11.1.9.3 – 12.0.2.24 | Same record layout and scaling, relocated in RAM |
| V2 | 12.2.11.11 | 13.0.7.26 – 15.1.8.5 | Range echo, whole-percent targets, duration-only composite fades |
| V2 | 15.2.10.3 | 16.0.6.3 – 17.3.12.11 | Finer targets, two fade interpretations, wave packet control and timed channel identification |

## Command reference

All six images implement the following six device commands. B0 through B6 follow the command byte. `val16` is B1–B2 and `val32` is B3–B6, both little-endian. The table gives actual wire bytes, including bit 7 on replies. Replies assume the extension is online and able to transmit.

| Miniserver → Dimmer | Payload | Dimmer → Miniserver |
| --- | --- | --- |
| `0x2C` | B0–B3 output spans in channel order | No direct echo on V1 or V2 through 11.1.6.9. V2 from 12.2.11.11 echoes `0xAC` |
| `0x28` | Four modes, correction settings and slew or period codes | `0xA8` echo |
| `0x30` | Four packed targets | `0xB0` target confirmation |
| `0x47` | B0 channel, `val16` fade, `val32` target | No direct `0xC7` reply found |
| `0x40` | Four packed input intervals for DI1–4 and a mask | Starts the usual acknowledgement group |
| `0x41` | Four packed input intervals for DI5–8 and a mask | `0x84` for the completed group |

The Dimmer also sends `0xD0` (logical `0x50`) with DI1–8 in bits 0–7 of `val32`, and `0xD3` (logical `0x53`) for [temperature and shutdown](#overheating-protection). Ignore B0–B2 when decoding input levels. For startup, diagnostics, mute and update traffic see the [shared Link commands](LoxoneLinkLegacyProtocol.md). The Dimmer dispatchers have no separate `0x31` analog configuration, `0x60` digital output or `0x51` frequency report handler.

### Output configuration with `0x2C` and `0x28`

Gen1 `CfgLoxDimm` prepares the span frame before the mode frame. For each channel, apply the configured linear calibration `f(x) = Y1 + (x − X1) × (Y2 − Y1) / (X2 − X1)`. The transmitted byte is `trunc(clamp(f(100) − f(0), 1, 255))` for a valid calibration. Identity calibration gives 100 (`0x64`). In Gen1 **17.3.12.11**, the four doubles X1, Y1, X2 and Y2 are at output object offsets `+0x1D8`, `+0x1E0`, `+0x1E8` and `+0x1F0`. B4–B6 have no decoded range fields.

* **9.0.9.4 and 10.3.11.7** derive an integer ramp factor `floor(2000 / span)`. Zero selects 2000. The factors live outside the saved settings block. The setters at `0x64C8` and `0x66B4` return without a range confirmation.
* **V2 9.2.12.14 and 11.1.6.9** calculate `floor(2000 / span)` after replacing a zero span with 100. Thus zero gives 20. The range handlers at `0x312A` / `0x27C0` call `0x16CC` / `0x1120` four times without a direct echo. The ramp code reads the factors at `0x1904–0x194A` / `0x12FE–0x1326` and multiplies them by six for codes 21 and 22.
* **12.2.11.11 and 15.2.10.3** store the four bytes, reapply configuration and echo all seven payload bytes. Neither V2 image reads the stored spans to scale a level or a ramp. See [V2 output scaling](#v2-output-scaling) for the driver paths.

For `0x28`, number channels `i = 0…3` starting with output 1. Read each group as a little-endian integer before shifting.

| Payload | Extract for channel i | Meaning |
| --- | --- | --- |
| B0–B1 | `(LE16 >> (4*i)) & 15` | Mode |
| B2–B3 | `(LE16 >> (4*i)) & 15` | Perception correction, Gen1 sends 4 disabled or 7 enabled |
| B4–B6 | `(LE24 >> (5*i)) & 31` | Slew code, or period index in V2 wave packet mode |

B6 bits 4–7 are unused by these decoders. V1 stores the correction nibbles. V2 **9.2.12.14 and 11.1.6.9** unpack them but the setters save the argument only on the stack and never read it back. V2 **12.2.11.11 and 15.2.10.3** store them in the settings record. Switching between 4 and 7 leaves the latter pair’s fixed output curve unchanged. An echo confirms the input bytes even if the driver adjusts a setting.

| Mode | Config meaning | Device support in this sample |
| --- | --- | --- |
| 0 | Off | All six |
| 1 | Leading edge | All six |
| 2 | Trailing edge | All six |
| 3 | LED trailing edge | All six |
| 4 | Wave packet control | V2 15.2.10.3 only |
| 5 | LED leading edge | All six |

For example, `28 33 33 44 44 00 00 00` requests LED trailing edge, correction disabled and zero slew on all four outputs.

**Slew.** In all 20 Gen1 builds, 0 requests an immediate change, 1–20 represent 5–100 %/s in steps of 5, and 21 and 22 represent 1 and 2 %/s. V1 **9.0.9.4, 10.3.11.7** and V2 **9.2.12.14, 11.1.6.9 and 15.2.10.3** substitute code 16 for 0 or 17–20 in mode 1. V2 **12.2.11.11** converts 21 and 22 to 1 and 2 and otherwise stores five times the code. Codes 23–31 have no established Gen1 slew setting.

**Wave packet control.** The first sampled `CfgLoxDimm` calling `GetWavePacketControlPeriod` is **16.0.6.3**. All six sampled builds through **17.3.12.11** contain this call. In mode 4 on V2 **15.2.10.3**, the five-bit value selects a period in AC cycles. The setter at `0x5C10` ignores indices above 19. Its 16-bit table starts at `0x109E4`.

| Index in ascending order | Periods in the same order |
| --- | --- |
| 0–9 | 2, 3, 4, 5, 6, 7, 8, 9, 10, 12 |
| 10–19 | 25, 50, 100, 150, 300, 750, 1500, 3000, 6000, 15000 |

Use `0x30` to set wave packet levels. The `0x47` and channel identification paths explicitly skip mode 4. A recent Config version alone does not establish support since V1 **10.3.11.7** still ships alongside V2.

### V2 output scaling

**12.2.11.11 and 15.2.10.3** use the same [101-entry phase-control table](../csv/DimmerV2Curve.csv). The driver selects the table entry independently of both the `0x2C` span and the `0x28` correction nibble. For example, table indices 25, 50 and 75 return 20, 39 and 62 in both images. These are intermediate values. Mode limits, edge selection and timing still affect the final drive signal.

| V2 firmware | Span stores and apply call | Correction stores and apply call | Phase-control lookup |
| --- | --- | --- | --- |
| 12.2.11.11 | `0x51BA–0x51D0` → `0x4628` | `0x518A–0x51A8` → `0x4628` | `0x540C`, byte table at `0xF2A8` |
| 15.2.10.3 | `0x4AF0–0x4B06` → `0x45E0` | `0x4AC0–0x4ADE` → `0x45E0` | `0x4FAE–0x4FB8`, 16-bit table at `0x10770` |

**Range.** In both builds the span bytes at `+0x24–27` have two writers, the default initializer and `0x2C`. The input loop ends at `+0x18`. The four output iterations start there and read mode at `+0x18+i` and slew at `+0x20+i`. Neither loop reaches the spans. The `0xAC` echo copies the incoming payload. Changing only a span from 100 to 50 therefore does not double a V2 ramp factor. Gen1 calibration can still change the target sent to the device. A decoder should retain the span for round trips and avoid applying V1's `2000 / span` calculation to V2.

**Perception correction.** Across all [20 Gen1 builds](../csv/DimmerFirmware.csv), **10.0.9.24–17.3.12.11**, `SetEyeCorrection` stores a double of 0.0 or 2.2. `CfgLoxDimm` encodes zero as 4 and nonzero as 7. The inventory lists the setter and object field offsets for each build. The number 2.2 is a server setting. The two later V2 drivers handle the wire selection as follows.

* **12.2.11.11** skips `+0x1C–1F` entirely. The loop at `0x467A` reads slew and mode, then passes zero to `0x8EFA` at `0x466C–0x4670`, disabling the optional callback. The separate callback installed at `0x4B00` in each channel descriptor at offset `+0x20` still runs at `0x8C0A–0x8C12`. It indexes the table with `floor(level / 1000)` on the internal 0–100000 scale and multiplies the result by 1000.
* **15.2.10.3** loads the correction byte into `r2` at `0x460C`. The callee at `0x5148` replaces `r2` with a pointer at `0x514A` before using the argument. The phase driver converts composite levels to the normal 0–1000 scale, applies the mode threshold, then divides by ten for the table index. The ordinary mode 4 target path branches at `0x5320` to a separate wave packet calculation at `0x5BC0` that uses the selected cycle count.

For example, with mode 3 and a settled target of 500, replacing `44 44` with `77 77` in B2–B3 changes the stored bytes and the echo. Both phase drivers still select index 50 and read 39. This comparison holds the transmitted target constant.

### Output targets and fades

For `0x30`, `0x40` and `0x41`, reconstruct four unsigned ten-bit numbers with `v[i] = B[3+i] + (((B0 >> (2*i)) & 3) << 8)`. B0 holds the high two bits of each number. B1–B2 do not contribute to the values.

**All versions, `0x30`.** The nominal level is 0–1000 for 0–100%. For example, `30 D0 00 00 00 FA F4 E8` requests 0%, 25%, 50% and 100%. V1 repacks the saved input codes after processing the fourth channel and clears B1–B2. V2 echoes the seven received bytes. Gen1 `AnalogConfirm` compares the four targets. A `0xB0` reply does not measure lamp brightness or indicate that a ramp has finished.

**All versions, `0x47`.** B0 selects output 0–3. Gen1 `PrepareCompositeActor` writes a 16-bit fade word and a 32-bit target in the same nominal 0–1000 scale. Bits 0–11 count time units. Bit 14 selects 100 ms when clear and 1 s when set. Bits 12–13 are unused by these decoders. For example, `47 01 14 80 F4 01 00 00` requests output 2 at 50% with a two-second transition.

* **V1 9.0.9.4 and 10.3.11.7, V2 9.2.12.14, 11.1.6.9 and 15.2.10.3** interpret bit 15 set as time for the requested change and clear as time for a full-scale change. With the bit clear a smaller change takes proportionally less time, subject to driver limits. For both target commands, modes 1 and 2 map nonzero `v` to `min(1000, 240 + floor(761 × (v − 1) / 1000))`. Zero remains off.
* **12.2.11.11** divides both target formats by ten using integer division before passing a whole percentage to the driver. Its `0x5374` decoder uses the count and bit 14 only. Both bit-15 values request the decoded duration.

### Input timing and acknowledgement

**All versions.** For each `0x40` or `0x41` value, calculate `(v >> 3) × unit[v & 7]` milliseconds. Unit indices 0–7 select `1, 10, 100, 1000, 10000, 60000, 600000, 3600000` respectively. For example, code `0x50` is 10 ms. V1 and V2 **9.2.12.14 and 11.1.6.9** store 32-bit results. V2 **12.2.11.11 and 15.2.10.3** store the low 16 bits after conversion, so 70,000 ms becomes 4,464 ms.

Gen1 assigns group tags 4 and 8. In a two-frame group, `val16` is `0x8004` then `0x4008`. The reply is `0x84` with mask `0x000C` in `val16` and the firmware version in `val32`. B0 is zero on V1, fixed at 2 in V2 **9.2.12.14 and 11.1.6.9**, and copied from device metadata in V2 **12.2.11.11 and 15.2.10.3**.

* **V1 9.0.9.4 and 10.3.11.7, V2 9.2.12.14 and 11.1.6.9** use bit 15 to replace the accumulated mask, otherwise OR in the low 14 bits. Bit 14 requests the reply.
* **12.2.11.11 and 15.2.10.3** start the mask on `0x40` with bit 15 and OR and reply on `0x41` with bit 14. They apply the timing values independently of those flags.

### Channel identification with shared command `0x08`

V1 **9.0.9.4 and 10.3.11.7** use the common identification indicator. V2 **12.2.11.11** compares `val16` with 1–4 and sets only the matching channel's identify flag (`0x5302`). Other selections clear all four flags. V2 **15.2.10.3** cancels the previous override, converts the same **one-based** selection to an index and loads `val32` as a countdown (`0x4C2E`). The service routine decrements once per call, temporarily selects full output below 50% or zero at and above 50%, then restores the cached target when the countdown expires (`0x577C–0x5826`). The first pending update runs immediately and consumes one count. Further decrements occur every 1,000 service ticks (`0x5964–0x599A`), nominally one second. A count of 1 therefore goes straight to restoration.

## Configuration records

These offsets describe local data, in hexadecimal. The Miniserver sends the separate frames above. Gen1 `InitConfirm` compares seven payload bytes. In Gen1 **17.3.12.11** the prepared `0x28` payload starts at handler offset `+0x631`. The output object supplies the mode at `+0x3F0`, the correction selector at `+0x3F4` and the normal rate at `+0x3FC`. The input object supplies milliseconds at `+0x23C`. On V1 a changed `0x78` checksum causes a settings write (`0x207C` / `0x2248`). The V2 device-specific dispatcher does not show an equivalent checksum write.

### Record layout by firmware

Offsets below are hexadecimal relative to each RAM base. The first two V2 builds retain the V1 layout after removing the 12-byte V1 prefix. Starting with **12.2.11.11**, the eight intervals occupy half as many bytes and the output fields move again.

| Field | V1 9.0.9.4 / 10.3.11.7 | V2 9.2.12.14 / 11.1.6.9 | V2 12.2.11.11 / 15.2.10.3 |
| --- | --- | --- | --- |
| RAM base, in version order | `0x2000081C` / `0x20000854` | `0x200041F0` / `0x2000421C` | `0x200005C8` / `0x200001F8` |
| Initializer, image offset | `0x07DC` / `0x0754` | `0x05EC` / `0x0570` | `0x45F0` / `0x45A0` |
| Prefix | `+00–03` marker `0xFEEDFEED`, `+04–0A` checksum, `+0B` extra byte in word copy | None before DI1 | `+00–07` no Dimmer field identified |
| Eight input intervals | `+0C–2B` 8 × u32, 10 ms | `+00–1F` 8 × u32, 10 ms | `+08–17` 8 × u16, 100 ms |
| Four modes | `+2C–2F` default 0 | `+20–23` default 0 | `+18–1B` raw default 100 |
| Four correction bytes | `+30–33` default 4 | `+24–27` default 4 | `+1C–1F` no explicit default here |
| Four slew bytes | `+34–37` default 0 | `+28–2B` default 0 | `+20–23` converted rates in 12.2.11.11, raw codes in 15.2.10.3 |
| Range | Separate runtime factors | Separate runtime factors | `+24–27` four spans, default 100 |
| Additional word | None | None | `+28–2B` initialized to `0x0000FFFF` |

V2 initializers `0x45F0` and `0x45A0` write 100 to the slew bytes. **15.2.10.3** writes 8 instead when the previous mode byte was 4, before replacing that mode byte. These are initializer values, not the normal Config selections.

### History of offset 0x28

**The earliest V2 record reserves these four bytes for the four slew codes.** In **12.2.11.11** the slew array moves to `+0x20`. The later 32-bit initializer at `+0x28` occupies the same relative position as the old array. No consumer links the constant to a current wire setting.

| Firmware | RAM address of `+0x28` | Evidence |
| --- | --- | --- |
| V1 9.0.9.4 | `0x20000844` | DI8 interval, initialized to 10 at `0x0806`, read at `0x43B8` |
| V1 10.3.11.7 | `0x2000087C` | DI8 interval, initialized to 10 at `0x077C`, read at `0x45A4` |
| V2 9.2.12.14 | `0x20004218` | Four byte stores of zero at `0x064C` in the loop over outputs |
| V2 11.1.6.9 | `0x20004244` | Four byte stores of zero at `0x05AA` in the same loop |
| V2 12.2.11.11 | `0x200005F0` | One word store, `0x461A` → `0x461E`, bytes `FF FF 00 00` |
| V2 15.2.10.3 | `0x20000220` | One word store, `0x45D4` → `0x45D8`, bytes `FF FF 00 00` |

**How the early slots were identified.** In V1 the three arrays follow eight 32-bit intervals. The `0x28` command setters (`0x6324` / `0x6510`) store mode, correction and slew at `+0x2C`, `+0x30` and `+0x34` plus the channel index. Subtracting the V1 prefix gives the exact early V2 offsets `+0x20`, `+0x24` and `+0x28`, with the same defaults 0, 4 and 0. The V1 settings writer saves 56 bytes. In early V2, the next independent RAM variable starts at `+0x2C`.

The early V2 command handlers write **live** mode and slew to separate driver arrays. For **9.2.12.14**, `0x1484` uses `0x200042E0` and `0x200042E4`. For **11.1.6.9**, `0x0F30` uses `0x20004310` and `0x20004314`. Only the interval portion of the early settings block has a traced operational consumer. The field correspondence explains the old layout without implying that the four default bytes tracked live slew.

**What changed in 12.2.11.11.** The eight-byte prefix and sixteen-byte interval array put the output arrays at `+0x18`, `+0x1C` and `+0x20`. The new span array fills `+0x24–27`. Both later builds still initialize through `+0x2B`. Literal pointers into this region address only the base, `+0x08`, `+0x10` and `+0x18`. Following these references and the indexed accesses shows no read of the trailing word or command that updates it. The input acknowledgement mask is separate (`0x200000BC` / `0x200000D0`). The write at `0x8EC0` in **12.2.11.11** targets a mode byte in a different channel descriptor.

For a decoder, keep the later word opaque and preserve it in a dump. The layout supports reuse of the old space. The available builds do not establish why the developers chose `0x0000FFFF` or whether they intended a future use. Do not decode it as four active slew codes or send it with command `0x28`.

## Link Lost

**All six sampled firmware versions retain the existing target during ordinary Link silence while powered.** The timeout paths contain no command to switch off, freeze an active fade or substitute a configured level. Local ramps can continue toward the existing target. No per-channel Link Lost setting was found in the six frames or in the 20 Gen1 Dimmer handlers. A subsequent output frame can change the target normally.

| Device firmware | Timeout and recovery evidence, image offsets |
| --- | --- |
| 9.0.9.4 | `0x0384` checks the enabled counter against 2999. `0x1728` sets communication flags. Receive resumes at `0x1EEC` and clears the offline flag at `0x20BE`. |
| 10.3.11.7 | Equivalent check `0x03D0`, offline routine `0x16A0`, receive `0x20B8`, flag clear `0x228A`. Neither offline routine calls the normal or composite target setters. |
| 9.2.12.14 | `0x3BBA` services the countdown at `0x22C4`. Timeout at `0x2304` and a CAN error path at `0x39FC` call `0x2290`. Receive clears the offline flag at `0x3380`. |
| 11.1.6.9 | `0x309E` services the countdown at `0x1A84`. Timeout at `0x1AB6` and a CAN error path at `0x2F48` call `0x1A5C`. Receive clears the offline flag at `0x2976`. |
| 12.2.11.11 | `0x63EC` counts down to state 1 via `0x641E` → `0x6A58`. Channel service continues at `0x4578`. The delayed callback slot at `0xF0C4 + 0x20` is null. |
| 15.2.10.3 | `0x74A4` counts down to state 1 via `0x74D6` → `0x7B68`. Periodic service at `0x453C` remains active. The delayed callback slot at `0x10638 + 0x20` is null. |

The V1 comparison is against the pre-increment counter. It does not establish a universal delay from the last frame. On V1 the receive routine writes −1 to disable that counter. A separate CAN error path can enter the same offline routine (`0x1D54` / `0x1CCC`).

### Early V2 Link supervision

**9.2.12.14 and 11.1.6.9** start offline with flag `0x20000054` set to 1 and countdown `0x20000058` initialized to 300. Both change communication flags and the indicator on timeout. Neither offline routine writes the four targets or invokes the [thermal shutdown path](#dimmer-v2). The ordinary and composite setters are at `0x1784` / `0x19BC` in **9.2.12.14** and `0x11D0` / `0x13AC` in **11.1.6.9**.

| Event | Behavior in both early V2 builds |
| --- | --- |
| Receive `0x0F` or `0x37` | Reload `N = 300 + (serial & 0xFF)`, from 300 to 555. The low byte comes from the device identifier at `0x200041EC` / `0x20004218`. |
| Receive `0x09` | Reply with `0x8F`. This branch does not reload the countdown. |
| Receive `0x0E` | Report inputs and cached temperature and update the indicator. Unlike later V2 firmware this branch does not reload the countdown. |
| Countdown starts a service call at 10 | Send Alive `0x89` and decrement to 9. |
| Countdown starts at 1 | Decrement to 0. The offline transition occurs on the following call if no reload intervenes. |
| Countdown starts at 0 | Mark offline, then reload N. While offline the communication task periodically sends Start `0x87` with B0 = 2, `val16` = 0 and the firmware version in `val32`. |
| Receive a processed Dimmer command | The receive path clears the offline flag. The six device commands do not reload the countdown. An output command applies its own target. |

The communication task waits five ticks per loop and advances the countdown when the absolute tick difference **exceeds** 1000 (`0x3B90–0x3BBA` / `0x3078–0x309E`). An uninterrupted reload therefore gives Alive on service call `N − 9` and offline on call `N + 1`, ten service intervals after Alive. The offline Start retry counter advances separately in steps of five and sends when greater than 1000 (`0x3AC6–0x3B20` / `0x2FE8–0x3018`). These are scheduler counts, so the exact elapsed time depends on task timing.

### Later V2 Link supervision

On **12.2.11.11 and 15.2.10.3**, the V2 startup routines (`0x5AF8` / `0x6BA4`) initialize the reload value and remaining count to `300 + (serial & 0xFF)`. The common configuration loader can replace the reload value with its word at +4, using 60 for zero on the stored-record path (`0x6220` / `0x72C8`). Legacy commands `0x0E`, `0x0F` and `0x37` copy the reload value into the remaining count. The six device commands do not perform that copy. The timer posts one countdown event per 1,000 ticks (`0x62C8` / `0x736C`), nominally once per second. A remaining count of 1 triggers the offline transition on that event. State 1 also suppresses ordinary payload echoes (`0x5B50` / `0x6BFC`).

These findings describe firmware control flow. They do not predict the output after power loss, mains synchronization failure, reset, a pending identification override or [thermal shutdown](#overheating-protection). No physical disconnect test was performed.

## Receiver offsets

Offsets are relative to the beginning of each device update image. The [Gen1 inventory](../csv/DimmerFirmware.csv) gives the corresponding sender methods. `SetDevice` becomes `SetBusDevice` in the first sampled **13.0.7.26** build.

| Firmware | `0x28` | `0x2C` | `0x30` | `0x40/41` | `0x47` |
| --- | --- | --- | --- | --- | --- |
| 9.0.9.4 | `0x2238` | `0x2396` | `0x21D4` | `0x22DA` | `0x20E6` |
| 10.3.11.7 | `0x2408` | `0x2584` | `0x22C4` | `0x24EC` | `0x24C2` |
| 9.2.12.14 | `0x2FEE` | `0x312A` | `0x2F12` | `0x3160` | `0x2FC4` |
| 11.1.6.9 | `0x26A4` | `0x27C0` | `0x25D8` | `0x27EC` | `0x2664` |
| 12.2.11.11 | `0x50EE` | `0x51B6` | `0x5028` | `0x51EC` | `0x50C4` |
| 15.2.10.3 | `0x4A58` | `0x4AEC` | `0x49B0` | `0x4B18` | `0x4A30` |

## Overheating protection

The [thermal inventory](../csv/OverheatingFirmware.csv) covers both V1 and all four V2 images. Both generations send [temperature reports](LoxoneLinkLegacyProtocol.md#overheating-protection) with command `0x53` (wire byte `0xD3`) and B2 indicating thermal shutdown. The thresholds refer to the internal sensor. They are firmware comparisons, without a physical heating test.

### Dimmer V1

**9.0.9.4 and 10.3.11.7** compare a 10-bit ADC reading. Lower readings mean higher temperatures. The counter starts at zero.

| Raw ADC | Effect of one valid reading |
| --- | --- |
| 0–311 | Increment to a maximum of 3 |
| 312–379 | Keep the count |
| 380–1023 | Decrement to a minimum of 0 |

At 3, the firmware reports overheating and the four channel handlers enter the inhibited state. The first reading of 380 or higher then reduces the count to 2 and requests a system reset. The historical ADC formula puts the nearest qualifying readings at approximately **79.32 °C** and **64.19 °C**. Use raw values for exact boundary checks. The nominal 1000-tick timer also permits forced checks.

| Firmware | First sampled Config | Hot / cool compares | Four channel flag checks, first to last | Recovery call → reset write |
| --- | --- | --- | --- | --- |
| 9.0.9.4 | 10.0.9.24 | `0x165A` / `0x16E6` | `0x586E–0x58CA` | `0x16DE` → `0x15A4` |
| 10.3.11.7 | 10.3.11.25 | `0x12D2` / `0x135C` | `0x5A5A–0x5AB6` | `0x1354` → `0x121C` |

### Dimmer V2

#### 9.2.12.14 and 11.1.6.9

**Shutdown at 75.0 °C and reset after cooling to 65.0 °C** both require counter qualification. Both images copy `EE 02 8A 02 05 00 2C 01` to `0x200000C4` at startup. The first two little-endian words are 750 and 650 in tenths of a degree. The next two bytes are the upper and lower counter limits, 5 and 0. The last word is the periodic report interval of 300 evaluations.

| Internal reading | Effect on the counter and flag |
| --- | --- |
| ≥ 75.0 °C | Increment up to 5. On reaching 5 set the shutdown flag and queue a report. |
| 65.1–74.9 °C | Keep the count and flag. |
| ≤ 65.0 °C | Decrement toward 0. At 0, if shutdown was active, clear the flag, queue a report and request a system reset. |

Starting at zero takes five hot samples to trip. Cooling from five takes five cool samples to reset. Intermediate readings preserve progress and opposite qualifying readings reverse it one step. The task evaluates once before the first 1000-tick wait and then waits 1000 ticks after each evaluation. The report timer starts at zero and reloads to 299. State changes send immediately without restarting that timer. A report queued just before reset may not reach the bus.

| Firmware | Config samples | Parameter block | Monitor → set / clear flag | Channel flag test → inhibit | Recovery → reset register write |
| --- | --- | --- | --- | --- | --- |
| 9.2.12.14 | 10.0.9.24 – 11.0.5.5 | `0xC594` | `0x6944` → `0x6A44` / `0x6A92` | `0x5B68` → `0x5C32` | `0x6B86` → `0x0850` → `0x0530` |
| 11.1.6.9 | 11.1.9.3 – 12.0.2.24 | `0xB374` | `0x5430` → `0x54CA` / `0x54F8` | `0x48DA` → `0x4978` | `0x55DC` → `0x074C` → `0x04DA` |

In both builds each of the four channel handlers checks the common flag and selects state 1 while hot. That state disables the channel's timer output. **9.2.12.14** relies on the channel checks for shutdown. **11.1.6.9** also sets a target inhibit at `0x2000430C` through `0x11B4` and issues a zero target for channel index 0 with saving disabled at `0x55D6`. The ordinary and composite paths force incoming levels to zero while inhibited (`0x11E8` and `0x13BE`). All four channels remain subject to the common thermal flag. Both builds request a reset on recovery, so resumption of the previous level is not guaranteed.

**Temperature payload.** Both early V2 versions send `0xD3` with B0 = 0, **B1 = 1**, B2 = shutdown flag and `val32` containing a calculated ADC-equivalent code. The monitor compares the internal temperature before encoding. With `T` in °C the encoder calculates `trunc((2.7 − (T + 55) / 75) × 1023 / 3) & 1023`. Thus 75.0 °C gives 329 and 65.0 °C gives 375. Use B2 for the actual state since quantization and the counter prevent inferring shutdown from a single code. The converters are at `0x6830` / `0x5338` and the report builders at `0x6B2C` / `0x5570`. Command `0x0E` resends the cached report without advancing the counter (`0x2EE4` / `0x25B4`).

#### 12.2.11.11 and 15.2.10.3

**12.2.11.11 and 15.2.10.3** use the same eight bytes, `BC 02 58 02 05 00 2C 01`. The block is at image offset `0xF200` and `0x10724` respectively. The initialization calls at `0x451A` and `0x4504` pass its address to the temperature monitor.

| Offset | Stored value | Interpretation |
| --- | --- | --- |
| 0–1 | 700 | Increment at or above 70.0 °C |
| 2–3 | 600 | Decrement at or below 60.0 °C |
| 4 | 5 | Counter ceiling and shutdown threshold |
| 5 | 0 | Counter floor and release threshold |
| 6–7 | 300 | Periodic report interval in monitor evaluations |

From zero, five hot samples trip protection. From five, five cool samples clear it. A reading from 60.1 to 69.9 °C preserves the count. An opposite qualifying reading reverses one step. The shutdown flag remains set while the count falls through 4, 3, 2 and 1. Both versions test a divider against 99 before incrementing it, so the monitor runs on every 101st pass from zero. The report interval is independent of shutdown qualification. State transitions trigger reports immediately.

| Firmware | First sampled Config | Monitor call | Set / clear flag | Output callback | Wire `0xD3` |
| --- | --- | --- | --- | --- | --- |
| 12.2.11.11 | 13.0.7.26 | `0x45D2` | `0x9238` / `0x927A` | `0x473C` | `0x5830` |
| 15.2.10.3 | 16.0.6.3 | `0x4588` | `0xA168` / `0xA1AA` | `0x4678` | `0x68DC` |

**12.2.11.11** inhibits all four channel objects through `0x8E78`. After cooling, the channel task checks the overtemperature flag at `0x4CB4` and can clear the inhibit at `0x4CBE` when the channel is eligible. The release path calls `0x8E26`, which reads the stored value at channel offset +0x6C and reapplies it.

**15.2.10.3** sets a common inhibit at `0x2000054C` and issues four zero commands at `0x4694`. Those calls pass zero as the save flag, leaving the saved target array intact. The recovery callback clears the inhibit. The channel task leaves thermal state 1 at `0x6118–0x6122`. Separate output paths can reapply saved values (`0x563E–0x5674`). A command received while inhibited can save a clamped zero (`0x5412–0x5428`), so the pre-trip level is not guaranteed. Neither V2 recovery callback requests a reboot.
