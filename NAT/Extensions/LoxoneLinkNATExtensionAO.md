# AO Extension (0x17)

The four outputs receive analog values via `0x81`. Gen1 **17.3.12.11** calls `GetAnalogTxValue` at `0x4D8EC8` and sends the result via `SendAnalogPacket`. Decode the [scale flags](../LoxoneLinkNATProtocol.md) before interpreting the value.

The nominal range is 0–10 V. The earlier raw example of 1000 for 10 V lacked the corresponding flags. The server sends values on change and after NAT assignment.

**10.0.9.5, 10.5.1.15, 15.0.4.17** register a 24-byte revision 1 record. See [firmware offsets](../../csv/ExtensionFirmware.csv) and [Gen1 sender evidence](../../csv/ExtensionServer.csv).

| Offset   | Initial value | Description |
| -------- | ----- | ----------- |
|   8…11   |     0 | Low byte of each channel’s shared Link Lost value. No use as a timeout target found |
|  12…15   |     0 | 4 8-bit values with the slew rate in %/s (0 = Jump) |
| 16…19 | 0 | Four one-byte gamma / perception correction flags |
| 20…23 | 0 | Common trailer |

**Gen1 10.0.9.24 through 17.3.12.11** write three arrays at +8, +12 and +16 in all 20 `LoadAnalogOutConfigData` implementations. The first two source fields match `GetLinkLostRed` and `GetSlewrate`. The separate state type is at object +0x408 in 17.3.12.11, while the copied value comes from +0x40C. The colour name belongs to the shared object. The loader does not serialize the separate state type.

## Link loss while powered

**10.0.9.5, 10.5.1.15 and 15.0.4.17** retain the commanded target on ordinary Link timeout while powered. The ramp routine continues to run, so an active fade can finish after the last packet. A settled channel keeps its target. The firmware does not apply the four Link Lost bytes as fallback voltages on this path. This conclusion covers software state during bus silence. Actual terminal voltage, reboot and power loss were not tested.

| AO firmware | Record in RAM | Channel loop | Timeout call → state handler |
| --- | --- | --- | --- |
| 10.0.9.5 | `0x20001EAC` | `0x3D72` | `0x0BFE` → `0x109C` |
| 10.5.1.15 | `0x20001ED8` | `0x311E` | `0x0C04` → `0x1080` |
| 15.0.4.17 | `0x20001D68` | `0x32BA` | `0x0EA2` → `0x14FC` |

All three loops apply slew and gamma from +12 and +16. In **10.5.1.15** the pointer initially at +11 advances before the first load, so that load reads +12. I found no channel read of +8…11 or write to the output target on expiry.

In **15.0.4.17** expiry enters state 1, updates the indicator (`0x1548–0x1554`) and initiates address recovery (`0x15C8`). The periodic output routine still has its own call at `0x31D0`. The ordinary analog command reaches the target setter at `0x3500` through `0x31DE–0x3204`. The timeout path has no corresponding call.

The `AO loader` column in [ExtensionServer.csv](../../csv/ExtensionServer.csv) identifies `LoadAnalogOutConfigData`, which fills the channel arrays. The [timeout table](../../csv/TimingServer.csv) identifies `LinkDeviceLoadConfigData`, which initializes the record. It sets 900 s in **10.0.9.24** and **10.2.3.26**, then 720 s from **10.3.11.11** through **17.3.12.11**. See [Alive timing](../LoxoneLinkNATProtocol.md#alive-timing) for the distinction between local expiry and server offline detection.

### Target and ramp during recovery

| AO firmware | First Config in sample | Command call → setter | Target array | Current level array | Periodic dispatch → ramp routine |
| --- | --- | --- | --- | --- | --- |
| 10.0.9.5 | 10.0.9.24 | `0x3DB4` → `0x4018` | `0x20001F20` | `0x20001EFC` | `0x131C` → `0x4134` |
| 10.5.1.15 | 10.5.3.31 | `0x315E` → `0x3378` | `0x20001F48` | `0x20001F24` | `0x12C4` → `0x3490` |
| 15.0.4.17 | 15.1.8.5 | `0x3204` → `0x3500` | `0x20001DDC` | `0x20001DB8` | `0x15D4` → `0x362C` |

Each setter has one direct caller, the received analog command handler. The periodic dispatch column follows the wrapper to the ramp routine. In **10.0.9.5** the state-1 branch at `0x1322` rejoins dispatch at `0x131C`. In **10.5.1.15** the corresponding call at `0x12C0` falls through to `0x12C4`. In **15.0.4.17** the branch at `0x158A` rejoins at `0x15D0` and calls callback +0x10 (`0x31D0`). The ramp code reads the direction and steps the current level toward the stored target. This explains why retaining a target can still produce a changing voltage.

### Comparison with the original Extension

The [original Extension](../../Legacy/LoxoneLinkLegacyExtension.md#analog-output-link-loss) also separates the target from the ramp level. Its `0x31` command carries only correction and slew. Gen1 writes an additional four bytes to the AO record, but this difference in serialization does not establish a different response to bus silence. Neither receiver showed a timeout path that selects a replacement target.

[Config and firmware pairs](../../csv/AnalogOutputComparison.csv) lists both device versions, image hashes and sender offsets for every sampled Gen1 build. For example, **17.3.12.11** still bundles original Extension **14.7.2.14** and AO **15.0.4.17**.
