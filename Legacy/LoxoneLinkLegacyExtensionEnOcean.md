

<!-- extension-header-audit -->
# EnOcean Extension (`0x03`)

The two builds have the same device command groups. **10.3.11.7** adds the shared fragment commands `0x44–0x46`. The following offsets identify the calls or the start of the argument setup. B0 follows the command byte.

| Command | 9.0.8.22 | 10.3.11.7 | Handler inputs |
| --- | --- | --- | --- |
| `0x21`, `0x23` | `0x1472`, `0x147A` | `0x16D0`, `0x16D8` | Separate full-frame handlers |
| `0x22` | `0x14A2` | `0x1700` | B0 and little-endian B3–B6 |
| `0x25–0x27` | `0x1492` | `0x16F0` | Shared full-frame handler |
| `0x29–0x2B` | `0x1482` | `0x16E0` | Index 0–2 from command minus `0x29`, then pointer to B0 |
| `0x60–0x62` | `0x149A` | `0x16F8` | Second shared full-frame handler |
| `0x64` | `0x14AC` | `0x170A` | B0 only |

The server comparison below separates the three bitmap groups and decodes the common telegram fields.

**10.3.11.7** is the first V1 sample here with both shared fragment types `0x18` and `0x19`. The paired comparisons start at `0x136C`. These are inner types carried by the fragment transport.

| LoxCENO firmware | First Config | Dispatch | Selected receive cases and changes |
| --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | 0x1380 | 0x21 0x22 0x23 0x25 0x26 0x27 0x29 0x2A 0x2B 0x60 0x61 0x62 0x64 |
| 10.3.11.7 | 10.3.11.25 | 0x15C4 | Adds 0x44 0x45 0x46 |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)

## Miniserver command and payload history

The [Gen1 handler inventory](../csv/ExtensionServerHandlers.csv) covers all 20 local Miniserver images from **10.0.9.24 through 17.3.12.11**. Filter by `EnOcean` for the paired device firmware, function offsets and selected instructions. Introduction versions refer to the first observed builds in this sample. B0 follows the Link command. Multibyte Link fields are little-endian. Incoming commands are shown with the direction bit cleared.

### Output configuration and changes

All 20 servers initialize the same command sequence in `CBusLoxCENOHandler.SetDevice` or `SetBusDevice`. Both **9.0.8.22** and **10.3.11.7** implement it. A digital output index i from 0 to 127 selects bank `i // 56`, payload byte `(i % 56) // 8` and bit `i % 8`. The last bank uses B0–B1 only. For example, output index 57 is bank 1, B0 bit 1.

| Command | Server operation | Payload and device behavior |
| --- | --- | --- |
| `0x29–0x2B` | `SetDigOutUsed` and `SendConfig` | Configured-output masks, banks 0–2. The receiver copies 7, 7 and 2 bytes. |
| `0x25–0x27` | `InitDigOut` | Initial state bitmaps. Apply each configured output even when its value is zero. |
| `0x60–0x62` | `SetDigitalOutValue` | Runtime state bitmaps. The receiver compares against its saved state and processes changed bits. |
| `0x21` | `SetEnoceanBaseId` | B0 = 0. B3–B4 contain `(baseID >> 7) & 0xFFFF`. The device reconstructs `0xFF800000 + (word << 7)`. |
| `0x22` | `GetCANNatData` | B0 is the table index and B3–B6 the serial number at that index. |
| `0x23` | `LearnEnocean`, `LearnEnoceanValve`, `SetEnoceanValve`, `SetAnalogOutValue` | B0 telegram type, B1 sender index, B2 status, B3–B6 data. |
| `0x64` | `SetMonitor` | B0 enable flag and B1 = 1. The extension stores Boolean B0. |

In **17.3.12.11** the command templates start at `SetBusDevice` +0x144. `SendConfig` sends the three usage masks, the serial entries and then `0x78` with seven bytes from handler +0x30. The digital writers use template indices starting at 3, 6 and 9 respectively. In **9.0.8.22** compare the mask copy at `0x3BB8`, initial mask test at `0x3A2A` and runtime XOR at `0x3968`.

### Telegram payloads

In **9.0.8.22**, `0x23` at `0x3708` maps type 5 to `0xF6`, 6 to `0xD5` and 7 to `0xA5`. A direct `0xA5` is also accepted. This four-byte form puts B6, B5, B4, B3 on the radio in that order. The one-byte path uses B3. The sender ID combines the base with the low seven bits of B1. B2 supplies the status byte.

The **10.0.9.24–17.3.12.11** valve output path sends `A5 index 00 08 00 00 value`, with value clamped to 0–100. The valve learning path in **17.3.12.11** sends `A5 index 00 xx 00 08 80`, where xx is `F0` for a zero mode argument and `00` otherwise. Other profiles have different application data.

### Sensor and monitor replies

The **9.0.8.22** and **10.3.11.7** senders use `0xA4` on the wire for an ordinary mapped sensor report (logical `0x24`). B0 is the radio telegram type, B1 the configured index, B2 the status and B3–B6 the data. A5 data is reversed into Link order. For D5 and F6 the single byte is repeated four times.

Monitor mode adds the sender serial and signal information. See **9.0.8.22** `0x32AC` and **10.3.11.7** `0x3508`. All sampled Gen1 `SetMonitorData` handlers check the pair before forwarding it.

| Wire command | Logical command | Fields |
| --- | --- | --- |
| `0xF5` | `0x75` | Same seven fields as the ordinary report, with the lookup result truncated to one byte |
| `0xF6` or `0xF7` | `0x76` or `0x77` | B0 CRC8, B1 radio metadata byte, B3–B6 sender serial. B2 is excluded from the check. |

A nonnegative serial lookup selects `0x76`, a negative result `0x77`. The 14 checked bytes are the logical first command and its seven payload bytes, then the logical second command, its B1 and B3–B6. In **17.3.12.11** `SetMonitorData` +0x94–0x11C reconstructs this sequence and `0x76` also feeds the mapped sensor path. The unit of the radio metadata byte and the full set of profile-specific values remain unconfirmed.
