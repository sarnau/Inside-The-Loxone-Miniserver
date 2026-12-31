

<!-- extension-header-audit -->
# Fröling Extension

**9.0.8.22** and **10.3.11.7** accept the same six [Modbus write commands](LoxoneLinkLegacyExtensionModbus.md#write-commands). The internal builder tables (`0x439C`, `0x4438`) extend through `0x63`. Both Link dispatchers end at `0x62`. Both loaders check revision 1 at +4 and a `0x810` byte ceiling. Neither has the later Modbus on-demand read case.

The V2 images **10.1.12.19** and **10.3.11.8** also subtract `0x5D` and accept a difference of at most five (`0x445C`, `0x45D0`). Their product field is `0x0F`. See the [address table](LoxoneLinkLegacyProtocol.md) for the distinction between serial number and Link destination.

**10.3.11.7** is the first V1 sample here with both shared fragment types `0x18` and `0x19`. The paired comparisons start at `0x1334`. These are inner types carried by the fragment transport.

| LoxFroeling firmware | First Config | Dispatch | Length check | Selected receive cases and changes |
| --- | --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | 0x1518 | 0x458C | 0x44 0x45 0x46 0x5D 0x5E 0x5F 0x60 0x61 0x62 |
| 10.3.11.7 | 10.3.11.25 | 0x15A4 | 0x4628 | No change |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)
