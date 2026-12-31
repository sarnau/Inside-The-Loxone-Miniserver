# Analog Relay Controller Tree

[Config comparison](LoxoneLinkNATTreeConfig.md) · [Tagged records](LoxoneLinkNATTreeServer.md#configuration-delivery)

Config **17.1.6.30** already contains `CControlObjectTreeAnalogRelayController` and resource 10860. No corresponding standalone receiver was identified in the firmware inventory. The following describes the sender. A product ID is unconfirmed.

| Config and server | Tag | Size | Meaning |
| --- | --- | ---: | --- |
| 17.1.6.30, 17.1.7.19, 17.1.7.27 | `0x40` | 4 | 0 for 0–10 V, 1 for 1–10 V |
| 17.3.12.11 | `0x40` | 4 | Config now explicitly describes 0 as an active source and 1 as a passive sink |
| 17.3.12.11 | `0x41` | 4 | Application selector |

The first three `CAnalogRelayControllerCommon.LoadDeviceConfiguration` routines start at `0xB9193C`, `0xB9AFB8` and `0xB9D8E0` respectively. In **17.3.12.11** the Tree wrapper at `0xB8B7D0` calls `0xB89B38`. Each source byte is expanded to a four-byte value. The initializer at `0xB899A0` sets mode 1 and application 0. The mode and application getters read offsets 4 and 5.

Property 3247 uses resource 34200. **17.3.12.11** adds 3265 (application). Its option builder at `0xB8AC58` defines 0 universal, 1 recirculating fan coil with stepper motor, 2 recirculating fan coil with EC motor, 3 fresh-air fan coil and 4 analog lighting control. Available choices can depend on the variant.
