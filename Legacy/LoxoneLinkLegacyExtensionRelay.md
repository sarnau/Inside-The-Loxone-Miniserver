# Relay Extension (`0x0B`)

The Relay Extension controls 14 relays. The [original Extension](LoxoneLinkLegacyExtension.md#digital-output-link-loss) controls eight.

| Command | Phase    | Dir | B0 | val16 | val32 | Description |
| ------- | -------- | --- | -- | ----- | ----- | ----------- |
|  0x60   |          | S↔E | | configuration version on send | bits 0–13 | Write relay mask. Reply `0xE0` has different semantics on V1 and V2. |
|  0x53   | Idle | S←E | | B2 thermal flag | raw ADC on V1, tenths °C on V2 | [Temperature report](#overheating-protection) |

## Digital output Link loss

Both hardware generations keep the last relay selection under ordinary Link silence while powered. The traced code contains no communication-loss write of an all-off mask or configurable fallback. Thermal protection has its own output path. Reset, power loss and a new command after reconnection are separate events. This is a firmware finding without a physical contact test.

[All 20 Gen1 builds](../csv/DigitalOutputComparison.csv) from **10.0.9.24** through **17.3.12.11** initialize B1–B2 from the same configuration version as the original Extension. `CBusLoxRELHandler.SetDigitalOutValue` updates B3–B6 using `GetOutputValue`. Only bits 0–13 drive channels, starting with relay 1 at bit 0. Neither Relay decoder uses B1–B2 as a fallback mask.

### Relay V1

| Firmware | First sampled Config | `0x60` call → mask setter | Thermal zero call | State word in RAM | Reapply stored mask |
| --- | --- | --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | `0x14F0` → `0x3254` | `0x0BE2` | `0x20003668` | `0x3496` |
| 10.3.11.7 | 10.3.11.25 | `0x1762` → `0x34C8` | `0x09C2` | `0x20003730` | `0x370A` |

Each mask setter has the three direct callers shown above. The `0x60` handler reads the resulting software mask back for its `0xE0` reply (`0x14F4` and `0x1766` respectively). With thermal shutdown active the effective mask is zero. The periodic channel countdown manages relay drive. In **10.3.11.7** an on command loads 100 at `0x34F0`. Expiry updates drive masks at `0x3678–0x36AA` without clearing the relay state word.

### Relay V2

[Relay V2 firmware](../csv/LegacyFirmware.csv) **10.0.9.18, 10.2.1.23, 10.3.11.8 and 12.4.5.25** translate legacy `0x60` internally into digital value `0x80`, preserving the output word. The conversion in **12.4.5.25** is at `0x4196–0x41A8`. The legacy wire opcode remains `0x60`.

| Firmware | First sampled Config | Internal `0x80` check | On / off helpers | Thermal off / restore calls | Reply builder |
| --- | --- | --- | --- | --- | --- |
| 10.0.9.18 | 10.0.9.24 | `0x417A` | `0x405C` / `0x40F0` | `0x43AA` / `0x43EA` | `0x3DE4` |
| 10.2.1.23 | 10.2.3.26 | `0x4202` | `0x40E4` / `0x4178` | `0x4432` / `0x4472` | `0x3E6C` |
| 10.3.11.8 | 10.3.11.25 | `0x433A` | `0x421C` / `0x42B0` | `0x44D8` / `0x4582` | `0x3FA4` |
| 12.4.5.25 | 13.0.7.26 | `0x3E6E` | `0x3D4C` / `0x3DE0` | `0x400C` / `0x40B6` | `0x3AD8` |

All four V2 images pass the **requested word** to the reply builder after iterating over 14 bits. The on and off helpers have two direct callers each, the command loop and thermal recovery or shutdown. The separate drive timer changes an energized channel from state 1 to holding drive. In **12.4.5.25** the counter test at `0x40F2` leads to `0x3ECC`, which writes state 4 at `0x3F0C`. The off helper instead writes state 0 at `0x3E1A`.

During thermal shutdown V2 saves the relay selection and switches the outputs off. Incoming commands update the saved selection while the outputs remain inhibited. Recovery reapplies the saved on bits. In **12.4.5.25** the inhibit flag is at `0x20001E40` and the 14 saved bytes start at `0x20001DF8`. The reply path at `0x3EB8` reloads the request and `0x4770` selects `0xE0`. For example, a request for `0x0005` can receive `0x0005` while relays 1 and 3 are both inhibited. Check the separate temperature report when interpreting a trace.

The [local emulator](../Code/LoxoneLink.py) models a zero reply during thermal shutdown, consistent with V1. A V2 acknowledgement cannot establish physical contact position.

## Overheating protection

### V1 thresholds and reboot

**9.0.8.22 and 10.3.11.7** follow the [original Extension counter](LoxoneLinkLegacyExtension.md#overheating-protection). ADC ≤275 increments the counter to a maximum of 3, ADC ≥343 decrements it to a minimum of 0, and 276–342 leave it unchanged. At 3 the firmware clears all 14 relays and inhibits new on commands. The first reading ≥343 after shutdown reduces the counter to 2 and requests a reboot. There is no saved-mask replay on that path.

| Firmware | Hot / cool compares | All off | Recovery call | Reset register write |
| --- | --- | --- | --- | --- |
| 9.0.8.22 | `0x0B1E` / `0x0B42` | `0x0BE2` | `0x0BF4` | `0x0714` |
| 10.3.11.7 | `0x08FE` / `0x0922` | `0x09C2` | `0x09D4` | `0x06F4` |

### V2 thresholds and restoration

The four [V2 images](../csv/OverheatingFirmware.csv) initialize `CriticalTemp` and `OkTemp` to **87 °C and 72 °C** at RAM `0x20000078` and `0x2000007C`. These are named parameters. The comparisons use their runtime values. All four builds use whole degrees internally.

* While running, each reading ≥87 increments the hot count and clears the cool count. The second qualifying reading saves the selection and switches off all relays.
* While inhibited, each reading ≤72 increments the cool count and clears the hot count. The second qualifying reading reenables the drivers and restores the saved selection, including changes requested during shutdown.
* Intervening readings leave accumulated progress intact. For example, 87, 80, 87 trips from a fresh running state. Then 72, 80, 72 releases it. There is no reboot on this path.

| Firmware | Default pair in image | Hot / cool threshold loads | Hot / cool count tests | Wire `0xD3` |
| --- | --- | --- | --- | --- |
| 10.0.9.18 | `0x91A8` | `0x42A8` / `0x430E` | `0x42C8` / `0x4338` | `0x46A8` |
| 10.2.1.23 | `0x9640` | `0x4330` / `0x4396` | `0x4350` / `0x43C0` | `0x4A18` |
| 10.3.11.8 | `0xA6F0` | `0x4468` / `0x44FA` | `0x4488` / `0x45E4` | `0x4B6C` |
| 12.4.5.25 | `0xB1E8` | `0x3F9C` / `0x402E` | `0x3FBC` / `0x4118` | `0x4798` |

The periodic routine tests its divider against 149 and samples when the incoming count exceeds 149. The qualification counters each test for a value above 1. The [command reply](#relay-v2) echoes the request even during inhibition. Use B2 of the [temperature report](LoxoneLinkLegacyProtocol.md#overheating-protection) to distinguish that state.

<!-- extension-header-audit -->
## Older firmware comparison

The two V1 images match the existing thermal and output comparison. Both receive the relay mask on `0x60`. **10.3.11.7** adds fragment reception relative to **9.0.8.22**. This does not change the 14-bit mask. See [overheating protection](#overheating-protection) for how the acknowledgement differs from V2.

**10.3.11.7** is the first V1 sample here with both shared fragment types `0x18` and `0x19`. The paired comparisons start at `0x13DC`. These are inner types carried by the fragment transport.

| LoxCREL firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | 0x13FC | 0x60 |
| 10.3.11.7 | 10.3.11.25 | 0x1648 | Adds 0x44 0x45 0x46 |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)
