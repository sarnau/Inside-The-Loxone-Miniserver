# Tree firmware comparison by device

[Receive audit through 17.4.12.22](LoxoneLinkNATTreeConfiguration.md#receive-audit) · [Per-image commands and tags](../csv/TreeReceiveAudit.csv) · [Display subtypes](../csv/TreeDisplaySubtypes.csv)

[Tree large firmware updates with 0xEE](LoxoneLinkNATTreeLargeUpdate.md) · Gen1 **17.1.6.30–17.3.12.11**, Touch Pure Display Tree and Wallbox V2.

[Tree firmware updates with 0xEF and 0xF3](LoxoneLinkNATTreeFirmwareUpdate.md) · Gen1 **10.2.3.26** selects EF by hardware revision. See the request layouts, F3 replies and repair sequence.

[Config properties and option values across 14 builds](LoxoneLinkNATTreeConfig.md) · [Analog Relay Controller sender](LoxoneLinkNATTreeAnalogRelayController.md)

[Miniserver senders and configuration fields across 20 builds](LoxoneLinkNATTreeServer.md) · [Server evidence by version](../csv/TreeMiniserverEvidence.csv)

Config **17.3.12.11** contains multiple firmware generations. Each cell gives the embedded firmware version followed by the command patterns found in that image. See the [protocol history](LoxoneLinkNATTreeHistory.md) for field layouts, evidence and limits.

| Mark | Evidence |
|---|---|
| M | Device constructs a master request and tests for a reply near discovery dispatch. |
| A2 | A comparison with `0xA2` near `0x94` in the receive path. |
| EF | Comparisons with `0xEF` and `0xF3` in the same dispatch sequence. |
| EE | Two matching fragmented dispatch sequences for `0xEE`, `0xEF` and `0xF3`. The [callback trace](LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) determines whether a receiver is installed. |
| · | None of these instruction patterns matched. Different compilers can produce different code. |
| — | No direct comparison image. |

The 11.1.9.3 column is a product-level reference. It can repeat across hardware variants. The 14.4.9.25 comparison requires both the product ID and the full package suffix to match. The index identifies the zero-based file record in the 17.3.12.11 installer. Family names follow the [device inventory](LoxoneLinkNATTreeDevices.md). A shared ID alone cannot distinguish the listed models.

| ID | Family | Index | 11.1.9.3 | 14.4.9.25 | 17.3.12.11 | Compared with 14.4 |
|---|---|---:|---|---|---|---|
| `0x13` | TreeBase | 182 | 11.1.7.28 EF | 13.3.1.24 EF | 15.0.6.20 EF | Same master reply |
| `0x8001` | ValveTree / ValveTree_V2 | 172 | 10.3.11.18 · | 14.4.8.18 M A2 EF | 16.3.2.10 M A2 EF | Binary changed |
| `0x8001` | ValveTree / ValveTree_V2 | 199 | 10.3.11.18 · | — | 17.1.6.9 M A2 EF | No match |
| `0x8002` | PIRTree | 351 | 11.1.7.6 · | 11.1.7.6 · | 16.2.12.18 M A2 EF | Added M, A2, EF |
| `0x8003` | TouchTree | 202 | 11.1.7.6 · | 12.4.3.10 A2 EF | 16.3.3.2 M A2 EF | Added M |
| `0x8005` | TouchPureTree | 271 | 11.1.7.6 · | 12.4.6.8 A2 EF | 16.3.3.2 M A2 EF | Added M |
| `0x8006` | CorridorLightTree | 198 | 10.5.4.6 · | 13.3.1.15 M A2 EF | 15.1.6.18 M A2 EF | Binary changed |
| `0x8007` | CeilingSpotRgbwTree | 279 | 10.3.11.11 · | 13.3.1.15 M A2 EF | 13.3.1.15 M A2 EF | Byte-identical |
| `0x8008` | DownlightSpotRgbwTree | 200 | 10.3.11.11 · | 10.3.11.11 · | 10.3.11.11 · | Byte-identical |
| `0x8009` | KeypadTree | 226 | 11.1.7.15 · | 14.3.8.7 M A2 EF | 17.3.9.16 M A2 EF | Binary changed |
| `0x800A` | WeatherStationTree | 328 | 11.1.7.8 · | 11.2.12.2 · | 16.2.12.18 M A2 EF | Added M, A2, EF |
| `0x800B` | DigitalInputTree | 318 | 10.3.11.14 · | 10.3.11.14 · | 17.1.7.23 M A2 EF | Added M, A2, EF |
| `0x800C` | RgbwDimmerTree | 282 | 10.3.11.11 · | 13.3.3.15 M A2 EF | 15.2.9.11 M A2 EF | Binary changed |
| `0x800D` | TouchStoneTree / TouchStoneTree_V2 | 216 | 10.5.4.20 · | 12.4.2.24 A2 EF | 12.4.2.24 A2 EF | Byte-identical |
| `0x800D` | TouchStoneTree / TouchStoneTree_V2 | 224 | 10.5.4.20 · | — | 17.1.4.9 M A2 EF | No match |
| `0x800E` | CeilingSpotWwTree | 361 | 10.3.11.11 · | 13.3.1.15 M A2 EF | 13.3.1.15 M A2 EF | Byte-identical |
| `0x800F` | DownlightSpotWwTree | 367 | 10.3.11.11 · | 10.3.11.11 · | 10.3.11.11 · | Byte-identical |
| `0x8010` | RoomsensorTree | 184 | 11.1.7.6 · | 13.1.10.20 A2 EF | 16.2.12.17 M A2 EF | Added M |
| `0x8011` | PendantLightRgbwTree | 305 | 10.3.11.11 · | 13.3.1.15 M A2 EF | 13.3.1.15 M A2 EF | Byte-identical |
| `0x8012` | NoisemakerTree | 185 | 10.3.11.14 · | 10.3.11.14 · | 10.3.11.14 · | Byte-identical |
| `0x8013` | DamperTree | 253 | 10.5.3.10 · | 12.0.3.6 · | 16.1.9.4 M A2 EF | Added M, A2, EF |
| `0x8014` | LeafTree | 170 | 10.3.11.11 · | 10.3.11.11 · | 15.5.3.13 M A2 EF | Added M, A2, EF |
| `0x8015` | WindowIntegralTree | 316 | 10.3.11.11 · | 10.3.11.11 · | 10.3.11.11 · | Byte-identical |
| `0x8016` | RdsSpotRgbwTree | 323 | 10.3.11.11 · | 13.3.1.15 M A2 EF | 17.1.5.27 M A2 EF | Binary changed |
| `0x8017` | RdsSpotWwTree | 217 | 10.3.11.11 · | 13.3.1.15 M A2 EF | 13.3.1.15 M A2 EF | Byte-identical |
| `0x8018` | PowerTree | 337 | 10.3.11.25 · | 10.3.11.25 · | 10.3.11.25 · | Byte-identical |
| `0x8019` | Nano2RelayTree / Nano2RelayTree_V2 | 180 | 11.1.7.6 · | 13.3.3.20 M A2 EF | 17.1.6.9 M A2 EF | Binary changed |
| `0x8019` | Nano2RelayTree / Nano2RelayTree_V2 | 286 | 11.1.7.6 · | 13.1.7.21 A2 EF | 16.1.9.30 M A2 EF | Added M |
| `0x801A` | PresenceSensorTree | 331 | 11.1.9.1 · | 14.4.8.9 M A2 EF | 17.1.5.12 M A2 EF | Binary changed |
| `0x801B` | SmokePresenceTree_EU / SmokePresenceTree_US | 240 | — | — | 17.3.10.14 M A2 EF | No match |
| `0x801B` | SmokePresenceTree_EU / SmokePresenceTree_US | 241 | — | — | 16.1.8.22 M A2 EF | No match |
| `0x801C` | NFCCodeTouchTree | 314 | — | 14.3.8.7 M A2 EF | 17.3.9.16 M A2 EF | Binary changed |
| `0x801E` | NanoMotorControllerTree | 186 | 11.1.7.29 · | 12.2.11.22 A2 EF | 17.1.6.26 A2 EF | Header only |
| `0x801F` | TouchFlexTree / TouchFlexTree_V2 | 219 | — | — | 17.3.11.4 M A2 EF EE | No match |
| `0x801F` | TouchFlexTree / TouchFlexTree_V2 | 233 | — | 13.3.1.16 A2 EF | 17.3.11.4 M A2 EF EE | Added M, EE |
| `0x8020` | BelimoTree | 284 | — | 14.2.6.6 M A2 EF | 16.2.12.15 M A2 EF | Binary changed |
| `0x8021` | PowerUnitTree | 243 | — | 13.1.10.18 A2 EF | 17.2.8.27 M A2 EF EE | Added M, EE |
| `0x8022` | TouchPureCo2Tree | 211 | — | 13.1.10.27 A2 EF | 16.3.3.2 M A2 EF | Added M |
| `0x8023` | WallboxTree | 178 | — | 14.3.8.3 M A2 EF | 17.3.10.8 M A2 EF EE | Added EE |
| `0x8024` | EnergyMeterTree | 306 | — | — | 17.3.10.23 M A2 EF EE | No match |
| `0x8025` | WDLightTree | 181 | — | 14.4.8.24 M A2 EF | 17.3.9.29 M A2 EF EE | Added EE |
| `0x8026` | ModbusTree | 312 | — | — | 16.3.1.8 M A2 EF | No match |
| `0x8027` | ACControlTree | 254 | — | — | 17.2.9.2 M A2 EF EE | No match |
| `0x8028` | HoermannTree | 196 | — | — | 16.3.1.20 M A2 EF | No match |
| `0x8029` | FanControlTree | 194 | — | — | 16.1.9.4 M A2 EF | No match |
| `0x802A` | TouchFlexUSTree | 322 | — | — | 17.1.8.20 M A2 EF | No match |
| `0x802C` | CeilinglightTree | 353 | — | — | 17.3.9.29 M A2 EF EE | No match |
| `0x802D` | SpotlightTree | 324 | — | — | 17.3.9.29 M A2 EF EE | No match |
| `0x802E` | DownlightTree | 260 | — | — | 17.3.9.29 M A2 EF EE | No match |
| `0x8033` | TemperatureReaderTree | 292 | — | — | 17.3.9.9 M A2 EF EE | No match |
| `0x8034` | PendulumTree | 236 | — | — | 17.3.9.29 M A2 EF EE | No match |
| `0x8035` | SpotlightWWTree | 311 | — | — | 17.3.9.29 M A2 EF EE | No match |
| `0x8036` | SilentGlissTree | 215 | — | — | 17.3.11.10 M A2 EF EE | No match |
| `0x8037` | SilentGlissCurtainTree | 375 | — | — | 17.3.11.10 M A2 EF EE | No match |

“Added” compares detected patterns in matched binaries. It does not date the original release or establish that a feature was enabled. “Binary changed” means that the bytes differ but these patterns did not change. The two container-based modules below use different code layouts.

| Module | Index | Component version | Observations |
|---|---:|---|---|
| WallboxTree_V2.upd | 168 | 17.3.12.3 | Master request at 0x544F2. Both fragmented dispatchers test EE, EF and F3 at 0x223A and 0x22E8. |
| TouchPureDisplayTree.mo | 193 | 17.3.11.18 | Bundled in 17.3.11.23. Named master, A2 and EE handlers. The two inspected fragmented handlers test F3 and EE without an EF case. |

Index 360 shares ID 0x0013 with TreeBase. Its 12.4.5.31 → 16.1.9.16 package differs from index 182 and lacks the verified gateway signature. It is excluded from wired Tree conclusions. The 0x801E firmware 12.2.11.22 → 17.1.6.26 differs only in the checksum and version words at 0x1C4 and 0x1CC.
