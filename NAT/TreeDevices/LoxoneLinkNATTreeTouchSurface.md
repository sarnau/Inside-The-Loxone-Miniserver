# Touch Surface Tree (0x800d)

Like a Touch Pure Tree, but with an additional input and options (Activation required, use activation LEDs, a timeout [1-20s, 5s] and a calibration, controlled via WebRequests, like 'GetCalibration/60')

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**12.4.2.24 · Config 17.3.12.11 record 216** (fixed revision 2, 22 bytes, registration at `0x2250`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The 22-byte revision 2 layout is unchanged in size since 10.0.7.25. Initialization writes bytes 12, 14 and 16 at 0x22D4–0x22E0. The input logic reads bytes 13, 15 and 17 separately (0x1F2C, 0x15B6, 0x1708).

**17.1.4.9 · Config 17.3.12.11 record 224** (fixed revision 2, 22 bytes, registration at `0xbc22`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The second image retains revision 2. It also reads bytes 12 and 16 (0xBFF2, 0xBE48). Digital reports use `0x80` at 0xBA80, 0xBAF2 and 0xBCC6. Miniserver 17.3.12.11 sets the activation requirement in configuration byte 16.

### Receive audit

Both **17.4.12.14** and **17.4.12.16** retain revision 2, 22 bytes and an ordinary `0x80` value path. The latter reads the value word at `0xBD74`. The receive scan does not determine the material from calibration values or associate a new material with either version.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.3.11.14, 10.5.3.24, 10.5.4.20, 11.3.1.19, 12.4.2.24, 17.1.4.9, 17.4.12.14, 17.4.12.16 | 2/22 | 80 | — | — | — |

## Miniserver evidence

**10.0.9.24** already exposes the timeout setting. In **17.3.12.11** the server initializes 8–11 to 15 and 12–17 to `01 05 0F 01 01 00`. The named setters assign 12 to acoustic acknowledgement, 13 to timeout, 15 to use of the LEDs and 16 to activation required. `SetUseLeds` normalizes nonzero to 1. See [Calibration storage and commands](#calibration-storage-and-commands).

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 22 | 2 | `0x3c11c4` |

Server 17.3.12.11 · `CControlObjectTreeTouchStone.GetConfigData` at `0x9634b0`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

In **17.3.12.11** `XmlDataSerialize` (`0x963E84`) stores 12–17 as `AC`, `TT`, `TS`, `AL`, `AN`, `MT`.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeTouchStone`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1361 | 15840 | Audible acknowledgement |
| 10.0.9.24 | 1365 | 15391 | Activation required |
| 10.0.9.24 | 1366 | 15393 | Use LEDs for Activation Timer |
| 10.0.9.24 | 1367 | 15899 | Timeout |
| 10.0.9.24 | 1364 | 19379 | Calibration |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Calibration storage and commands

The 22-byte revision 2 record supplies defaults for two persistent settings. The six signed adjustments live separately. The firmware reports them in the order `VirginTouch`, `Material`, `MaterialThickness[mm]`, `T1` through `T6`.

| Setting | Record fallback | Persistent key |
|---|---|---|
| Material selector | 17 (`MT`), default 0 | `0x2030` |
| Thickness in mm | 14 (`TS`), default 15 | `0x2031` |
| T1–T6 | None, initially zero | `0x2032` through `0x2037` in order |

All seven images contain `GetCalibration`, `SetCalibration` and `EraseCalibration`. Each setter accepts eight or nine parsed values. The first eight are material, thickness and T1–T6. The last column locates the setter's load of key `0x2030`.

| Firmware | Load material | Load thickness | Setter key |
|---|---|---|---|
| 10.0.7.25 | `0x4714` | `0x4722` | `0x48C2` |
| 10.3.11.14 | `0x5470` | `0x547E` | `0x561E` |
| 10.5.3.24 | `0x54D4` | `0x54E2` | `0x5682` |
| 10.5.4.20 | `0x54D4` | `0x54E2` | `0x5682` |
| 11.3.1.19 | `0x1E7C` | `0x1E8A` | `0x202A` |
| 12.4.2.24 | `0x1708` | `0x1716` | `0x18B6` |
| 17.1.4.9 | `0xAD0E` | `0xAD1E` | `0xB49C` |

**12.4.2.24** subtracts T1–T6 from `6, 6, 5, 6, 6, 7` respectively and writes the results to driver offsets `0E, 0C, 0D, 0F, 0B, 10` (hex, `0x174A–0x1778`). The setter narrows each adjustment to a signed byte (`0x18DC`) and readback sign-extends it (`0x198E–0x19AC`). The optional ninth value supplies a timer in seconds. The low byte is multiplied by 1000 at `0x193C`. The getter uses the same scale at `0x19C6`.

**17.1.4.9** retains the signed setter and optional timer (`0xB474`, `0xB4C2`, `0xB4FE`). Thickness tuning distinguishes 1–10, 11–20 and 21–30 mm (`0xAD50–0xAD62`). Values outside 1–30, including 0, use 20 mm for this calculation (`0xADE2`).

### Desktop calibration requests

All 14 Config executables list 0–30 mm and adjustments from −5 to +5 (resources 15390 and 10293). Positive adjustments increase sensitivity. In **17.3.12.11** the four labels load in order at `0x4CB308–0x4CB341` (20768–20771). See [Material selector values](#material-selector-values) for the numeric conversion.

**10.0.9.24 through 17.1.7.27** contain `GetCalibration/60` and `SetCalibration/%d/%d/%d/%d/%d/%d/%d/%d/%d`. This matches the nine-argument firmware path with slash-separated decimal values. The count describes the request after parsing, independent of CAN frame size.

**17.3.12.11** changes the desktop templates to `GetCalibration/%1` and `SetCalibration/%1/%2/%3/%4`. The four placeholders do not establish a four-value device command. The grouping of the six adjustments in this formatter remains unverified. Both device images bundled with that release still accept eight or nine parsed values.

| Config | Encoding | Getter file offset | Setter file offset |
|---|---|---|---|
| 10.0.9.24 | ASCII | `0x89e2c0` | `0x89e1d0` |
| 11.0.4.29 | ASCII | `0xe5ff20` | `0xe5ffd0` |
| 11.0.5.5 | ASCII | `0xe605b8` | `0xe6065c` |
| 12.0.2.24 | ASCII | `0xfa3660` | `0xfa36b0` |
| 13.0.7.26 | ASCII | `0x1151010` | `0x1150fa4` |
| 14.0.3.28 | ASCII | `0x10b758c` | `0x10b75a0` |
| 14.4.9.25 | ASCII | `0x117e548` | `0x117e584` |
| 15.1.8.5 | ASCII | `0x12df0b0` | `0x12df180` |
| 16.0.6.3 | ASCII | `0x13ec92c` | `0x13ec870` |
| 16.1.11.6 | ASCII | `0x141485c` | `0x14147cc` |
| 17.1.6.30 | ASCII | `0x1604c60` | `0x1604d20` |
| 17.1.7.19 | ASCII | `0x160f200` | `0x160f288` |
| 17.1.7.27 | ASCII | `0x161d4d0` | `0x161d460` |
| 17.3.12.11 | UTF-16LE | `0x1884be8` | `0x1884c10` |

### Material selector values

| Byte 17 (`MT`) / key `0x2030` | Material | English resource |
|---|---|---|
| 0 | Stone | 20768 |
| 1 | Wood | 20769 |
| 2 | Ceramic | 20770 |
| 3 | Glass | 20771 |

The first 13 sampled Config executables compare the chosen label with resources `0x5120` through `0x5123` and subtract `0x5120` to form the selector. The byte store uses the equivalent low-byte subtraction. For example, **10.0.9.24** subtracts `0x20` at `0x2C16F1` and **17.1.7.27** uses `0x38953D`. This establishes the zero-based mapping independently of the English display order.

**17.3.12.11** builds the four entries in the same order at `0x4CB308–0x4CB3D9` and passes that list to the control at `0x4C9EE2–0x4C9EF2`. Both bundled device builds retain the same material key. Continuity in this editor is supported by list order and the device code. The older subtraction loop is absent.

| Config | First label in selection loop | Selector subtraction |
|---|---|---|
| 10.0.9.24 | `0x2C1685` | `0x2C16D5` |
| 11.0.4.29 | `0x385E05` | `0x385E55` |
| 11.0.5.5 | `0x385DC5` | `0x385E15` |
| 12.0.2.24 | `0x3A5EA5` | `0x3A5EF5` |
| 13.0.7.26 | `0x398EF5` | `0x398F45` |
| 14.0.3.28 | `0x39AD99` | `0x39ADDA` |
| 14.4.9.25 | `0x3A13C9` | `0x3A140A` |
| 15.1.8.5 | `0x3BA6E9` | `0x3BA72A` |
| 16.0.6.3 | `0x3B1549` | `0x3B158A` |
| 16.1.11.6 | `0x3B4C69` | `0x3B4CAA` |
| 17.1.6.30 | `0x3887F8` | `0x388843` |
| 17.1.7.19 | `0x3894F8` | `0x389543` |
| 17.1.7.27 | `0x3894D8` | `0x389523` |

### Device material branches

These offsets identify internal tuning paths. The selector in byte 17 remains 0–3. In the first six images wood writes `0x60` and glass writes `0xE0` at driver offset `+0x15`. Stone and ceramic share the default path. The driver values do not belong in the Tree record.

| Firmware | Compare wood | Compare glass | Wood branch | Glass branch |
|---|---|---|---|---|
| 10.0.7.25 | `0x47A6` | `0x47AA` | `0x47E6` | `0x4802` |
| 10.3.11.14 | `0x5502` | `0x5506` | `0x5542` | `0x555E` |
| 10.5.3.24 | `0x5566` | `0x556A` | `0x55A6` | `0x55C2` |
| 10.5.4.20 | `0x5566` | `0x556A` | `0x55A6` | `0x55C2` |
| 11.3.1.19 | `0x1F0E` | `0x1F12` | `0x1F4E` | `0x1F6A` |
| 12.4.2.24 | `0x179A` | `0x179E` | `0x17DA` | `0x17F6` |

**17.1.4.9** checks the material against 3 at `0xAF8E`. The table at `0xAF98` sends 0, 2 and 3 to `0xAFAC`. Only 1 (wood) goes to `0xB0B0`, where thickness selects the 1–10, 11–20 or 21–30 mm path. Larger selector values leave this routine at `0xB0AA`. Config **17.3.12.11** contains both this variant and **12.4.2.24**, so the Config version alone cannot identify the tuning behaviour.

## Large firmware updates

**17.4.12.16** (SHA-256 `debe0993…`) checks `0xEE` at `0xd688`. The check returns a Boolean. No large-update receiver was identified.

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.3.11.14, 10.5.3.24, 10.5.4.20, 11.3.1.19, 12.4.2.24, 17.1.4.9, 17.4.12.14

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
