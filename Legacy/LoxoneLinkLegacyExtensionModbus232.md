

<!-- extension-header-audit -->
# Modbus RS232 Extension

**9.0.8.22** appears only in Config **10.0.9.24**. No later bundle in the sample contains this image. It has a separate hash from [Modbus RS485](LoxoneLinkLegacyExtensionModbus.md) and [Fröling](LoxoneLinkLegacyExtensionFroeling.md). Its Link dispatcher routes `0x5D–0x62` to one builder. The internal table at `0x4398` also has a `0x63` slot that the ordinary Link dispatcher does not select. The loader requires revision 1 at +4 and limits the configuration to `0x810` bytes. The archive establishes the firmware name, but cannot establish retail availability.

| LoxModbus232 firmware | First Config | Dispatch | Length check | Selected receive cases and changes |
| --- | --- | --- | --- | --- |
| 9.0.8.22 | 10.0.9.24 | 0x1514 | 0x4588 | 0x44 0x45 0x46 0x5D 0x5E 0x5F 0x60 0x61 0x62 |

[Image hashes and all Config versions](../csv/OlderExtensionFirmware.csv) · [Header identification and table conventions](LoxoneLinkLegacyProtocol.md#older-extension-images)
