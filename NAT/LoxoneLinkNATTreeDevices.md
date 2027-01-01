# Tree Devices

[Receive audit through 17.4.12.22](LoxoneLinkNATTreeConfiguration.md#receive-audit) · [Per-image commands and tags](../csv/TreeReceiveAudit.csv) · [Display subtypes](../csv/TreeDisplaySubtypes.csv)

[Large firmware update support](LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) is confirmed for Touch Pure Display Tree and Wallbox V2. The individual pages list the sampled firmware versions and callback results.

[Config properties and option values across 14 builds](LoxoneLinkNATTreeConfig.md) · [Analog Relay Controller sender](LoxoneLinkNATTreeAnalogRelayController.md)

[Miniserver senders and configuration fields across 20 builds](LoxoneLinkNATTreeServer.md) · [Server evidence by version](../csv/TreeMiniserverEvidence.csv)

See the [Tree protocol changes](LoxoneLinkNATTreeHistory.md) and the [firmware comparison by device](LoxoneLinkNATTreeVersions.md) for the versions distributed through Config 17.3.12.11.

Tree devices communicate through a [Tree Base Extension](Extensions/LoxoneLinkNATTreeExtension.md).


[Configuration formats and firmware evidence](LoxoneLinkNATTreeConfiguration.md) explains the record lengths, tags and event numbers used on the individual pages. Two additional packages are documented separately under [Wallbox V2](TreeDevices/LoxoneLinkNATTreeWallboxV2.md) and [Touch Pure Display](TreeDevices/LoxoneLinkNATTreeTouchPureDisplay.md).

<!-- inventory:start -->
Names and IDs come from the firmware inventory. Only reported IDs are listed;
names sharing an ID are combined in one row.
Air-labelled firmware, known Nano IO Air variants, and records without a known family are excluded.

| Name | ID |
| --- | --- |
| [ValveTree](TreeDevices/LoxoneLinkNATTreeValveActuator.md), [ValveTree_V2](TreeDevices/LoxoneLinkNATTreeValveActuator.md) | `0x00008001` |
| [PIRTree](TreeDevices/LoxoneLinkNATTreeMotionSensor.md) | `0x00008002` |
| [TouchTree](TreeDevices/LoxoneLinkNATTreeTouch.md) | `0x00008003` |
| [TouchPureTree](TreeDevices/LoxoneLinkNATTreeTouchPure.md) | `0x00008005` |
| [CorridorLightTree](TreeDevices/LoxoneLinkNATTreeLEDCeilingLight.md) | `0x00008006` |
| [CeilingSpotRgbwTree](TreeDevices/LoxoneLinkNATLED.md) | `0x00008007` |
| [DownlightSpotRgbwTree](TreeDevices/LoxoneLinkNATLED.md) | `0x00008008` |
| [KeypadTree](TreeDevices/LoxoneLinkNATTreeKeypad.md) | `0x00008009` |
| [WeatherStationTree](TreeDevices/LoxoneLinkNATTreeWeatherStation.md) | `0x0000800A` |
| [DigitalInputTree](TreeDevices/LoxoneLinkNATTreeNanoDI.md) | `0x0000800B` |
| [RgbwDimmerTree](TreeDevices/LoxoneLinkNATTreeRGBW24VDimmer.md) | `0x0000800C` |
| [TouchStoneTree](TreeDevices/LoxoneLinkNATTreeTouchSurface.md), [TouchStoneTree_V2](TreeDevices/LoxoneLinkNATTreeTouchSurface.md) | `0x0000800D` |
| [CeilingSpotWwTree](TreeDevices/LoxoneLinkNATLED.md) | `0x0000800E` |
| [DownlightSpotWwTree](TreeDevices/LoxoneLinkNATLED.md) | `0x0000800F` |
| [RoomsensorTree](TreeDevices/LoxoneLinkNATTreeRoomComfortSensor.md) | `0x00008010` |
| [PendantLightRgbwTree](TreeDevices/LoxoneLinkNATLED.md) | `0x00008011` |
| [NoisemakerTree](TreeDevices/LoxoneLinkNATTreeAlarmSiren.md) | `0x00008012` |
| [DamperTree](TreeDevices/LoxoneLinkNATTreeDamper.md) | `0x00008013` |
| [LeafTree](TreeDevices/LoxoneLinkNATTreeLeaf.md) | `0x00008014` |
| [WindowIntegralTree](TreeDevices/LoxoneLinkNATTreeWindowIntegral.md) | `0x00008015` |
| [RdsSpotRgbwTree](TreeDevices/LoxoneLinkNATLED.md) | `0x00008016` |
| [RdsSpotWwTree](TreeDevices/LoxoneLinkNATLED.md) | `0x00008017` |
| [PowerTree](TreeDevices/LoxoneLinkNATTreePower.md) | `0x00008018` |
| [Nano2RelayTree](TreeDevices/LoxoneLinkNATTreeNano2Relay.md), [Nano2RelayTree_V2](TreeDevices/LoxoneLinkNATTreeNano2Relay.md) | `0x00008019` |
| [PresenceSensorTree](TreeDevices/LoxoneLinkNATTreePresenceSensor.md) | `0x0000801A` |
| [SmokePresenceTree_EU](TreeDevices/LoxoneLinkNATTreeSmokePresence.md), [SmokePresenceTree_US](TreeDevices/LoxoneLinkNATTreeSmokePresence.md) | `0x0000801B` |
| [NFCCodeTouchTree](TreeDevices/LoxoneLinkNATTreeNFCCodeTouch.md) | `0x0000801C` |
| [NanoMotorControllerTree](TreeDevices/LoxoneLinkNATTreeNanoMotorController.md) | `0x0000801E` |
| [TouchFlexTree](TreeDevices/LoxoneLinkNATTreeTouchFlex.md), [TouchFlexTree_V2](TreeDevices/LoxoneLinkNATTreeTouchFlex.md) | `0x0000801F` |
| [BelimoTree](TreeDevices/LoxoneLinkNATTreeBelimo.md) | `0x00008020` |
| [PowerUnitTree](TreeDevices/LoxoneLinkNATTreePowerUnit.md) | `0x00008021` |
| [TouchPureCo2Tree](TreeDevices/LoxoneLinkNATTreeTouchPureCo2.md) | `0x00008022` |
| [WallboxTree](TreeDevices/LoxoneLinkNATTreeWallbox.md) | `0x00008023` |
| [EnergyMeterTree](TreeDevices/LoxoneLinkNATTreeEnergyMeter.md) | `0x00008024` |
| [WDLightTree](TreeDevices/LoxoneLinkNATTreeWDLight.md) | `0x00008025` |
| [ModbusTree](TreeDevices/LoxoneLinkNATTreeModbus.md) | `0x00008026` |
| [ACControlTree](TreeDevices/LoxoneLinkNATTreeACControl.md) | `0x00008027` |
| [HoermannTree](TreeDevices/LoxoneLinkNATTreeHoermann.md) | `0x00008028` |
| [FanControlTree](TreeDevices/LoxoneLinkNATTreeFanControl.md) | `0x00008029` |
| [TouchFlexUSTree](TreeDevices/LoxoneLinkNATTreeTouchFlexUS.md) | `0x0000802A` |
| [CeilinglightTree](TreeDevices/LoxoneLinkNATTreeCeilinglight.md) | `0x0000802C` |
| [SpotlightTree](TreeDevices/LoxoneLinkNATTreeSpotlight.md) | `0x0000802D` |
| [DownlightTree](TreeDevices/LoxoneLinkNATTreeDownlight.md) | `0x0000802E` |
| [TemperatureReaderTree](TreeDevices/LoxoneLinkNATTreeTemperatureReader.md) | `0x00008033` |
| [PendulumTree](TreeDevices/LoxoneLinkNATTreePendulum.md) | `0x00008034` |
| [SpotlightWWTree](TreeDevices/LoxoneLinkNATTreeSpotlightWW.md) | `0x00008035` |
| [SilentGlissTree](TreeDevices/LoxoneLinkNATTreeSilentGliss.md) | `0x00008036` |
| [SilentGlissCurtainTree](TreeDevices/LoxoneLinkNATTreeSilentGlissCurtain.md) | `0x00008037` |
<!-- inventory:end -->
