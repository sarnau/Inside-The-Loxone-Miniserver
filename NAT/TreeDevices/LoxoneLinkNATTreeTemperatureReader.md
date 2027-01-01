# TemperatureReaderTree (0x8033)

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**17.3.9.9 · Config 17.3.12.11 record 292** (tagged configuration at `0x624`, receive callback at `0x592`)

Config 17.1.7.27 contains no standalone image for this ID.

Wire command → receive event via the translator at `0xAC28`. `0x80 → 0x80`, `0x81 → 0x82`.

Events include `0x80` and `0x82`. Only three of the 22 entries in the scalar switch at 0x684 lead to specific handlers. `0x40` uses the low 16 bits and replaces zero with 1. Tags `0x49` and `0x53` select channels 0 and 1 respectively and accept values 0 or 1. Other entries branch to 0x772.

### Receive audit

In **17.3.9.9** events `0x08`, `0x0C`, `0x12` and `0x60` reach no-ops at `0x5DC–0x5E8`. Events `0x80` and `0x82` only form local body pointers before return. No actuator action follows in this callback. The three scalar tag cases are separate from these event tests.

Hex values are internal events and configuration tags. A branch can be a no-op or a shared range check. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv).

| Device firmware | Receive events | Tag branches |
| --- | --- | --- |
| 17.3.9.9 | 08, 0C, 12, 60, 80, 82 | 40, 49, 53 |

Only one firmware version was found for this ID. Its introduction date is unknown.

## Miniserver evidence

**17.1.6.30** already includes the common writer. In **17.3.12.11** `ResistanceTemperatureReaderCommon.LoadDeviceConfiguration` at `0xC7DAD8` passes four-byte scalars. `0x40` is the update cycle. The first sensor uses `0x49` for type and `0x4A` for its alpha coefficient. The second uses `0x53` and `0x54` respectively. The additional `0x4B` and `0x55` words read the reference resistance of each input separately. The sampled device switch only consumes the cycle and type tags directly.

`SetAnalogInValue` at `0xC7FC50` forwards index 2 to `HandleErrorValue` after analog conversion. This index reports diagnostic information.

Server 17.3.12.11 · `CControlObjectTreeTemperatureReader.LoadDeviceConfiguration` at `0xc7fb78`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**17.1.6.30** through **17.1.7.27** list 0 for PT100 and 1 for PT1000. **17.3.12.11 adds 10 for Auto** to the options used for `0x49` and `0x53` (Config resource 34110 at `0x8CE682`, server `0x5ECCE0`). The update cycle `0x40` is in seconds.

Tags **`0x4B` and `0x55`** carry the respective sensor’s reference resistance in ohms (34106–34107). `ConfigureSensor` sets 100 for type 0 and 1000 for type 1. Each child has its own field at `0x200` in **17.1.6.30** (`0xB923EC`) and `0x20C` in **17.3.12.11** (`0xC7D868`). No resistance is assigned in this routine for Auto.

Config **17.1.6.30** is the earliest sampled executable containing `CControlObjectTreeTemperatureReader`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 17.1.6.30 | 3243 | 34108 | Update cycle |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Receive callback metadata

In **17.3.9.9** the dispatcher sets byte +2 from the local CAN receive queue. The callback accepts only class 0 (addressed) when +3 is zero.

See [receive class derivation](../LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and [image hashes](../../csv/TreeCallbackEvidence.csv). Offsets locate instructions in the device image. A dash means initial zero with no class assignment.

The guard column locates the first byte check in the receive handler or its delegate. With six bytes cleared, the copy length occupies +0–1 and the handler checks +3 before +2. A nonzero +3 skips the normal command switch in this handler. No nonzero source was found on the ordinary or reassembled Tree path. The length column gives the ordinary translator’s fallback length read.

| Firmware | Callback | Bytes cleared | First clear | FIFO1 flag | Class mask | Length read | First guard |
|---|---|---:|---|---|---|---|---|
| 17.3.9.9 | `0x592` | 6 | `0x4ed0` | `0x657e` | `0x4ed8` | `0xB09E` | +3 at `0x59A` |

### Fragment failure handling

The first guard matches the fragment CRC failure checks in [Touch Pure Display 17.1.7.27](LoxoneLinkNATTreeTouchPureDisplay.md#fragment-crc-failure) and [Wallbox V2 17.3.12.3](LoxoneLinkNATTreeWallboxV2.md#receive-callback-metadata). This assignment is inferred from the shared layout and control flow. The field is at +3 in each listed image. The receiver exits this handler on a nonzero flag. On the observed Tree path the reassembler returns 4 for a CRC mismatch and the caller skips the callback on any nonzero result. The return code is separate from the flag.

| Device firmware | Reassembler | Return 4 | Skip callback | Nonzero guard path |
|---|---|---|---|---|
| 17.3.9.9 | `0x400C` | `0x40C6` | `0x4E30` | +3 → `0x5EA` |

## Large firmware updates

**No active `0xEE` receiver found.** Startup clears the callback slot. The initializer stores its address and leaves the function pointer zero. Both fragmented receive paths returned at the null check in offline tests.

| Firmware | SHA-256 prefix | Initializer | Receive wrapper | Empty RAM slot |
| --- | --- | --- | --- | --- |
| 17.3.9.9 | `68ad4289` | `0xcaac` | `0xcadc` | `0x20004a60` |

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
