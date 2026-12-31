# Extension (`0x01`)

The extension sends the status of its inputs and outputs in a separate thread, so there can be a little delay between setting the e.g. relay outputs and receiving the response.

| Command | Phase    | Dir | B0 | val16 | val32 | Description |
| ------- | -------- | --- | -- | ----- | ----- | ----------- |
|  0x04   | Start    | S←E |    | bitmask | version | Acknowledge the configuration |
|  0x10   | Start    | S→E | top bits | bitmask | lower bits | Set analog input sensitivity for inputs #1 and #2 |
|  0x11   | Start    | S→E | top bits | bitmask | lower bits | Set analog input sensitivity for inputs #3 and #4 |
|  0x20   |          | S←E | top bits | 0x0000 | lower bits | Returns the status of the 4 analog inputs. See 'Analog value package' below for details |
|  0x30   |          | S↔E | top bits | 0x0000 | lower bits | Set or returns the status of the 4 analog outputs. See 'Analog value package' below for details |
|  0x31   | Start    | S→E | unused by decoder | four correction nibbles | four slew codes | Configure outputs 1–4. The acknowledgement uses `0xB1`. |
|  0x40   | Start    | S→E | top bits | bitmask | lower bits | Set digital input configuration for inputs #1-#4 |
|  0x41   | Start    | S→E | top bits | bitmask | lower bits | Set digital input configuration for inputs #5-#8 |
|  0x42   | Start    | S→E | top bits | bitmask | lower bits | Set digital input configuration for inputs #9-#12 |
|  0x50   |          | S←E |    |      | val32 | Return the status of the 12 digital inputs. |
|  0x51   |          | S←E |    |      |       | Return the frequency values of digital inputs. See 'Digital frequency input' |
|  0x60   |          | S↔E | | configuration version on send | bits 0–7 | Set the eight relays or report their software state. See [digital output Link loss](#digital-output-link-loss). |
|  0x53   | Idle | S←E | | B2 thermal flag | raw ADC | [Temperature report](#overheating-protection) |

## Confirm configuration via bitmask
The extension confirms the successful configuration back to the Miniserver. This is controlled by the 16 bit `bitmask` parameter in the commands `0x10/0x11` and `0x40/0x41/0x42`.

The `bitmask` works as follows:
- If bit 15 is set, the lower 14 bits are simply stored in a variable in the extension.
- If bit 15 is cleared, the lower 14 bits are or'ed to this variable.
- If bit 14 is set, a `0x04` configuration acknowledge command will be send with `B1/B2` containing the lower 14 bits of this variable and `B3-B6` containing the firmware version. This allows the Miniserver to validate, that all configuration commands where received by the extension.

This is what actually happens with the current Miniserver:
- `0x10` sends a `0x8001` bitmask
- `0x11` sends a `0x0002` bitmask
- `0x40` sends a `0x0004` bitmask
- `0x41` sends a `0x0008` bitmask
- `0x42` sends a `0x4010` bitmask. This results a bitmask of 0x001F to be send back to the Miniserver.

Triggering sending the `0x04` configuration acknowledge package back is also followed by sending the frequencies, analog input status and digital input status back to provide actual values to the Miniserver.

## Analog value package

The wire format packs four 10-bit values (0–1023). For analog **outputs** the receiver clamps each code to 1000, the nominal 10 V endpoint. Codes 1001–1023 therefore command full scale. None selects a Link Lost action.

value #1: `B3 + ((B0 & 0x03) << 8)`
value #2: `B4 + ((B0 & 0x0C) << 6)`
value #3: `B5 + ((B0 & 0x30) << 4)`
value #4: `B6 + ((B0 & 0xC0) << 2)`

## 10 bit time encoding

Certain parameters allow a time duration or delay. To store a large range in a 10 bit value, the following encoding is used: the top 7 bits are the base value. This value is then multiplied by a factor based on the lower 3 bits. The following factors are possible:

- 0 = `1` (milliseconds)
- 1 = `10` (10 milliseconds)
- 2 = `100` (100 milliseconds)
- 3 = `1000` (seconds)
- 4 = `10*1000` (10 seconds)
- 5 = `60*1000` (minutes)
- 6 = `10*60*1000` (10 minutes)
- 7 = `60*60*1000` (hours)

On encoding Loxone Config tries to match a time as closely as possible to the requested value. With this encoding a 10-bit value can be used from single milliseconds up to 127 hours! It's a bit like a poor man floating point number with the factor being the exponent.

## Analog input configuration

The fourth value uses bits 6–7 of `B0` as bits 8–9. For example, `B0 = 0xC0` and `B6 = 0xFF` give 1023. This follows from the 10-bit format and is independent of firmware version.

2 inputs are configured with one package, so 2 packages are needed to configure all 4 inputs.

- Input #1: p1=`B3 + ((B0 & 0x03) << 8)`, p2=`B4 + ((B0 & 0x0C) << 6)`
- Input #2: p1=`B5 + ((B0 & 0x30) << 4)`, p2=`B6 + ((B0 & 0xC0) << 2)`

Parameter `p1` is the minimal change (0..999 around the read value, equivalent to 0.0…99.9%) _or_ the average (1001:1min, 1002:5min, 1003:10min, 1004:30min, 1005:60min, 1006:1s, 1007:5s, 1008:10s, 1009:30s) - only one option is possible in Loxone Config.

Parameter `p2` is the minimum time interval, encoded as mentioned above in '10 bit time encoding'

## Analog output configuration

The `0x31` decoder in **9.0.8.22**, **10.3.11.7** and **14.7.2.14** ignores B0. B1–B2 hold four nibbles. These bytes do not participate in the configuration acknowledgement bitmask above. Only the low five bits of B3–B6 enter the channel settings.

- Output #1: p1=`(B1 & 0x0F) >> 0`, p2=`B3 & 0x1F`
- Output #2: p1=`(B1 & 0xF0) >> 4`, p2=`B4 & 0x1F`
- Output #3: p1=`(B2 & 0x0F) >> 0`, p2=`B5 & 0x1F`
- Output #4: p1=`(B2 & 0xF0) >> 4`, p2=`B6 & 0x1F`

Parameter `p1` enables the perception correction (4 = off, otherwise on). The perception table is just the input values squared.

Parameter `p2` is the fade rate (0 = Jump, 1…20: in 5% steps, 21=1%, 22=2%, 23…31=undefined, unused).

The `0xB1` acknowledgement copies the received bytes and replaces the command. An echoed bit does not demonstrate that the receiver used it. The command stores are at `0x16CC`, `0x177C` and `0x1334` respectively.

## Analog output Link loss

**9.0.8.22, 10.3.11.7 and 14.7.2.14** retain the last commanded target during ordinary Link silence while powered. A fade in progress continues toward that target while the output task runs. There is no programmable fallback in the traced command paths. This is a firmware result. Terminal voltage during an interruption has not been measured.

The [20 Gen1 senders](../csv/AnalogOutputComparison.csv) from **10.0.9.24** through **17.3.12.11** use `CBusLoxMOREHandler.CfgAnalogOut` to encode correction and slew. The [AO Extension](../NAT/Extensions/LoxoneLinkNATExtensionAO.md#link-loss-while-powered) has a separate array of Link Lost bytes. The original Extension has no equivalent in `0x31`. Its `0x30` receiver takes targets from B0 and B3–B6, ignoring B1–B2.

| Extension firmware | First Config in sample | `0x31` first slew mask → configuration helper | `0x30` target setter | Ramp tick call | Output task call |
| --- | --- | --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | `0x1BFC` → `0x37CC` | `0x37F0` | `0x0406` | `0x4834` |
| 10.3.11.7 | 10.3.11.25 | `0x1E54` → `0x3A24` | `0x3A48` | `0x0446` | `0x4A8C` |
| 14.7.2.14 | 15.1.8.5 | `0x1948` → `0x2ED8` | `0x2EF8` | `0x03B4` | `0x3BC2` |

Each setter has four direct calls, one per output in the value decoder. The startup task clears the target and current arrays once. The periodic ramp code reads the target and changes the current level. No bus-silence path was found that clears these arrays, calls the setter or substitutes another level.

| Firmware | Target array | Current level array | Startup clear | `0x30` status source load |
| --- | --- | --- | --- | --- |
| 9.0.8.22 | `0x20004790` | `0x20004740` | `0x4134` | `0x3DE8` |
| 10.3.11.7 | `0x20004838` | `0x20004808` | `0x438C` | `0x4040` |
| 14.7.2.14 | `0x200047EC` | `0x200050F0` | `0x35FC` | `0x336A` |

**Reading a trace.** The `0x30` status packet reports the target. For example, a reply of 800 during a fade toward nominal 8 V can precede the output reaching 8 V. A matching reply cannot establish what voltage was present when the Link went silent. Power loss, reset and explicit commands on reconnection are separate events.

## Digital output Link loss

**9.0.8.22, 10.3.11.7 and 14.7.2.14** keep the last eight output bits during ordinary Link silence while powered. The receive path applies `val32 & 0xFF` one bit at a time, starting with relay 1 at bit 0. No communication timeout was found that writes a replacement mask. The other direct caller of the mask setter supplies zero during thermal protection. A reset or a new command after reconnection can change the outputs.

| Firmware | First sampled Config | `0x60` call → mask setter | Thermal zero call | State word in RAM | Report command load |
| --- | --- | --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | `0x1C4E` → `0x2190` | `0x0F1A` | `0x200045F8` | `0x3DC6` |
| 10.3.11.7 | 10.3.11.25 | `0x1EA6` → `0x23E8` | `0x0C02` | `0x200046C0` | `0x401E` |
| 14.7.2.14 | 15.1.8.5 | `0x19A2` → `0x1DE4` | `0x0996` | `0x200046B8` | `0x335C` |

### Configuration version and status

In [all 20 Gen1 builds](../csv/DigitalOutputComparison.csv) from **10.0.9.24** through **17.3.12.11**, the original and Relay Extension handlers initialize B1–B2 from the same 16-bit configuration version. `SetDigitalOutValue` reads `GetOutputValue` and writes the four bytes B3–B6. Neither path encodes a per-channel Link Lost setting.

The original Extension applies the relay mask **before** it processes B1–B2. It stores that version and returns it in Start (`0x87`) and Alive (`0x89`). The version loads are at `0x156C` in **9.0.8.22**, `0x1540` in **10.3.11.7** and `0x1110` in **14.7.2.14**. In the last image the CAN error path at `0x1168–0x1174` enters communication recovery through `0x0CAC` without calling the relay setter.

Normal writes schedule a separate `0xE0` report from the software state word. While thermal protection is active the setter forces zero and skips setting the normal report flag. The report does not measure contact position. Compare the [Relay Extension V1 and V2 responses](LoxoneLinkLegacyExtensionRelay.md#digital-output-link-loss). These findings come from firmware traces without a physical disconnection test.

## Digital input configuration

4 inputs are configured with one package, so 3 packages are needed to configure all 12 inputs.

- Input #1: `B3 + ((B0 & 0x03) << 8)`
- Input #2: `B4 + ((B0 & 0x0C) << 6)`
- Input #3: `B5 + ((B0 & 0x30) << 4)`
- Input #4: `B6 + ((B0 & 0xC0) << 2)`

The values are the minimum time interval, encoded as mentioned above in '10 bit time encoding'. The special case is 1023, which means the input is used as a frequency counter.

## Digital frequency input

Technically all 12 digital inputs support frequency measurements. Up to four frequency values can be send in one package.

- `B0`,`B1`,`B2`,`B3` are the frequency in Hz (0…150Hz are supported)

These values are assigned to 4 inputs, which are provided in `(B4 & 0x0F)`, `(B4 >> 4)`, `(B5 & 0x0F)`, `(B5 >> 4)`. The input is 0…11 for the 12 inputs or the value of 15, if the frequency value is unused and should be ignored.

## Overheating protection

**9.0.8.22, 10.3.11.7 and 14.7.2.14** use the same 10-bit ADC limits. A valid sample below `0x114` (0–275) increments a counter up to 3. Above `0x156` (343–1023) it decrements toward 0. Values 276–342 leave it unchanged. The closest qualifying codes correspond to about 87.21 °C and 72.30 °C using the [historical conversion](LoxoneLinkLegacyProtocol.md#overheating-protection).

At count 3 the firmware sets the thermal flag and commands all eight relays off. Subsequent relay writes are forced to zero. The first qualifying cool sample reduces the count to 2 and requests a system reset. The code does not wait for the counter to reach zero. The shutdown call writes the relay mask. It does not call the analog target setter. The subsequent reboot reinitializes the outputs.

| Firmware | Hot / cool compares | Relay zero call | Recovery call | Reset register write |
| --- | --- | --- | --- | --- |
| 9.0.8.22 | `0x0E56` / `0x0E7A` | `0x0F1A` | `0x0F2C` | `0x0728` |
| 10.3.11.7 | `0x0B3E` / `0x0B62` | `0x0C02` | `0x0C14` | `0x06F4` |
| 14.7.2.14 | `0x0924` / `0x097E` | `0x0996` | `0x0978` | `0x0866` |

For example, raw readings `275, 300, 275, 275` produce counts `1, 1, 2, 3` from startup. A subsequent 342 holds shutdown. A 343 initiates reset. These [image versions](../csv/OverheatingFirmware.csv) use a nominal one-second sampling timer with an early-report path. Three qualifying readings need not be consecutive or span three full seconds.

<!-- extension-header-audit -->
## Older firmware comparison

The three original Extension images match the existing output and thermal comparison. **10.3.11.7** adds fragment reception to the **9.0.8.22** command set. **14.7.2.14** retains it. No additional output command appears. The [analog](#analog-output-link-loss) and [digital](#digital-output-link-loss) sections describe behavior behind those commands.

**10.3.11.7** is the first V1 sample here with both shared fragment types `0x18` and `0x19`. The paired comparisons start at `0x18E4`. These are inner types carried by the fragment transport.

| LoxMORE firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | 0x190C | 0x10 0x11 0x30 0x31 0x40 0x41 0x42 0x60 0x79 |
| 10.3.11.7 | 10.3.11.25 | 0x1B44 | Adds 0x44 0x45 0x46 |
| 14.7.2.14 | 15.1.8.5 | 0x160C | No change |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)
