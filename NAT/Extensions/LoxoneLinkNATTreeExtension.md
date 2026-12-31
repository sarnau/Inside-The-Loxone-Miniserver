# Tree Base Extension (0x13)

TreeBase **13.3.1.24** and **15.0.6.20** answer the [master identity request](../LoxoneLinkNATTreeHistory.md#master-identity-on-a-tree-branch) on the receiving branch. The device sends `0x110FF021` and the extension queues `0x112FF022` locally. A Link trace can miss this exchange.

## Branch configuration

Firmware **9.3.3.5** registers 12 bytes, revision 2. The eight sampled firmwares from **10.3.10.22** through **15.0.6.20** register 16 bytes, revision 3. All eight read bytes 8 and 9 in forwarding code. See [each version and instruction offset](../../csv/ExtensionFirmware.csv).

| Offset | Revision 3 |
| --- | --- |
| 0–7 | Common fixed header |
| 8 | Suppress forwarding to the left branch when 1 (device NAT bit 6 set) |
| 9 | Suppress forwarding to the right branch when 1 (bit 6 clear) |
| 10 | Left branch termination (1 enabled, 0 disabled) |
| 11 | Right branch termination (1 enabled, 0 disabled) |
| 12–15 | Common trailer |

For ordinary unicast in **15.0.6.20**, `0x1C06` tests `0x40`. The paths at `0x1C0E` and `0x1C54` XOR the selected flag with 1 before deciding whether to enqueue. Zero allows forwarding. The broadcast path checks the branches separately. The [NAT protocol](../LoxoneLinkNATProtocol.md) describes the addressing rules.

## Branch termination

Revision 2 (**9.3.3.5**) has no separate termination fields. Offsets 10–11 fall within the trailer. Revision 3 uses one Boolean per branch, independent of the forwarding flags at +8 and +9. The firmware inverts each Boolean before driving its output, so enabled corresponds to a low pin.

The [Gen1 senders](../../csv/TimingServer.csv) in **10.0.9.24** and **10.2.3.26** lack the two `CControlObjectTreeBranch.IsTerminationUsed` calls. All 18 builds from **10.3.11.11** through **17.3.12.11** query the branches separately and store normalized results. In **10.3.11.11** the record starts at +0x688 and the stores use +0x692 and +0x693. In **17.3.12.11** these offsets are +0x830, +0x83A and +0x83B respectively.

| TreeBase firmware | First +10 read | GPIO routine |
| --- | --- | --- |
| 10.3.10.22 | `0x1A42` | `0x5018` |
| 10.3.11.25 | `0x1ADA` | `0x3280` |
| 10.5.3.10 | `0x1BDA` | `0x3374` |
| 10.5.4.15 | `0x1D42` | `0x3518` |
| 11.1.7.28 | `0x1D4E` | `0x3524` |
| 11.2.11.10 | `0x1D5E` | `0x3534` |
| 13.3.1.24 | `0x1E62` | `0x309C` |
| 15.0.6.20 | `0x208E` | `0x333C` |

In **15.0.6.20** both flags default to zero (`0x19C6`, `0x19C8`). The reads at `0x208E` and `0x20AA` select PC14 (left, mask `0x4000`) and PC13 (right, `0x2000`). The firmware retains each setting at branch offset +0x1B03 and reapplies it at `0x4D72`. The diagnostic string at `0xB8D0` reads `Tree %s termination %s`.
