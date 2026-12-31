# Tree settings in Loxone Config

[Tree device pages](LoxoneLinkNATTreeDevices.md) · [Server message layouts](LoxoneLinkNATTreeServer.md) · [Analog Relay Controller](LoxoneLinkNATTreeAnalogRelayController.md)

The local collection contains 13 Windows installers and a separate **14.4.9.25** application. The comparison uses the executable file versions and English string resources. The installer named `10000924C` contains executable **10.0.9.24**. No installer was run.

## Reading the evidence

- [Class catalog](../csv/TreeConfigClasses.csv) lists C++ type names found in each Config executable. The class column omits `CControlObjectTree`. SHA-256 hashes cover the complete executable including its certificate table. Offsets refer to the extracted executable with the installer’s instruction filter reversed.
- [Property matches](../csv/TreeConfigProperties.csv) joins a numeric property ID and label resource ID stored by Config to the same pair on the matching Gen 1 server. The server class identifies the owner. A pair may be shared by multiple products. All matching desktop stores are listed as candidates. Property numbers are decimal editor identifiers, separate from protocol tags.
- [Option matches](../csv/TreeConfigOptions.csv) gives a stricter subset where Config loads the label ID and stores the same immediate numeric option as the server. It excludes register-only value stores. The individual pages also use named server getters, setters, XML keys and option builders to interpret the English resources. A missing row does not prove a feature was absent.
- All offsets are hexadecimal file offsets. Server labels and offsets refer to the matching [Gen 1 build](../csv/TreeMiniserverEvidence.csv). The version beside a change is the earliest sampled positive observation unless a later build is explicitly cited for the interpretation. Receiver firmware versions are listed separately on each page. The comparison is static and cannot establish negotiated runtime behaviour.

## Changes that affect decoding

| Config | Change | Device |
| --- | --- | --- |
| 11.0.4.29 | Motion overrun is separate from brightness reporting | [Motion Sensor](TreeDevices/LoxoneLinkNATTreeMotionSensor.md#loxone-config), [LED Ceiling Light](TreeDevices/LoxoneLinkNATTreeLEDCeilingLight.md#loxone-config) |
| 16.0.6.3 | Standard force moves from 0 to 4, Gentle uses 0 | [Valve](TreeDevices/LoxoneLinkNATTreeValveActuator.md#loxone-config) |
| 16.1.11.6 | Regional supervision settings accompany the meter tags | [Energy Meter](TreeDevices/LoxoneLinkNATTreeEnergyMeter.md#loxone-config) |
| 17.1.6.30 | Transmission cycle in seconds on several fixed-layout devices | [Touch](TreeDevices/LoxoneLinkNATTreeTouch.md#loxone-config) |
| 17.3.12.11 | Auto sensor type 10 alongside 0 and 1 | [Temperature Reader](TreeDevices/LoxoneLinkNATTreeTemperatureReader.md#loxone-config) |
| 17.3.12.11 | Analog indices 4–7 identify time limits and anchors | [Silent Gliss Curtain](TreeDevices/LoxoneLinkNATTreeSilentGlissCurtain.md#loxone-config) |
| 17.3.12.11 | Send interval property changes from 1075 to 3233 while retaining tag `0x41` | [Touch Pure Display](TreeDevices/LoxoneLinkNATTreeTouchPureDisplay.md#loxone-config) |

## Coverage

| Config | Tree class names | Matched property registrations | Direct option matches |
| --- | ---: | ---: | ---: |
| 10.0.9.24 | 24 | 24 | 11 |
| 11.0.4.29 | 36 | 64 | 11 |
| 11.0.5.5 | 36 | 64 | 11 |
| 12.0.2.24 | 37 | 79 | 11 |
| 13.0.7.26 | 37 | 84 | 24 |
| 14.0.3.28 | 39 | 92 | 43 |
| 14.4.9.25 | 39 | 90 | 46 |
| 15.1.8.5 | 40 | 94 | 53 |
| 16.0.6.3 | 44 | 116 | 70 |
| 16.1.11.6 | 44 | 123 | 72 |
| 17.1.6.30 | 49 | 151 | 50 |
| 17.1.7.19 | 49 | 151 | 50 |
| 17.1.7.27 | 49 | 151 | 50 |
| 17.3.12.11 | 50 | 160 | 61 |

Config **17.1.6.30** includes the Wall Washer Tree label (10858). No distinct receiver or unique payload was established from that label. See [receive callback metadata](LoxoneLinkNATTreeConfiguration.md#receive-callback-metadata) and the [keypad feedback word](TreeDevices/LoxoneLinkNATTreeKeypad.md#keypad-feedback-word) for the firmware and Miniserver evidence. No new command number was assigned solely from a menu name.
