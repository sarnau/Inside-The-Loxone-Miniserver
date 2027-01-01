# Alarm Siren Tree (0x8012)

The Alarm Siren seems to be a modified version of the [Satel SP-4002 R](https://www.satel.pl/en/product/245/SP-4002%20R,Outdoor-siren-with-optical-and-acoustical-signaling-(battery-back-up)) with the added Tree Bus and a temperature sensor.

Tamper contact is a special case, because it not only continuously tests the tamper contact and immediately reports any changes back to the Miniserver, it also sends the current state of the tamper contact back to the server every 30s. If the server notices that the message was missing, it will also trigger an alarm.

The siren also has a STS21 temperature sensor and reports the current temperature back every 5 minutes, but this feature seems currently not being used.

| Type    | Index   | Name        | Dir | Description |
| ------  | ------- | ----------- | --- | ----------- |
| Digital | 0x00    | Tamper Contact | S←E |  |
| Digital | 0x00    | Alarm       | S→E | Bit 0:Strobe Light, Bit 1:Alarm Sound |
| Analog  | 0x00    | Alarm       | S←E | Temperature in °C. For flags `0x15` divide the signed raw value by 1000. |

Configuration Version 1:

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|   8      |    0  | Offline state behavior |
|   9…10   |  120  | Maximum audible alarm duration in seconds (0=no limit, 1-1800s) |

If the Alarm Siren gets offline, e.g. the Tree Bus gets disconnected, it can do the following things, based on the configuration:

- 1: turn on the strobe light
- 2: turn off the strobe light
- 4: turn on the siren (respecting the maximum duration)
- 8: turn off the siren

## Firmware comparison

[Reading the tables](../LoxoneLinkNATTreeConfiguration.md) · [Common protocol changes](../LoxoneLinkNATTreeHistory.md) · [Tree devices](../LoxoneLinkNATTreeDevices.md)

**10.3.11.14 · Config 17.3.12.11 record 185** (fixed revision 1, 15 bytes, registration at `0x572e`)

The same firmware image ships in Config 17.1.7.27 and 17.3.12.11. The device code and layout are byte-identical.

The 15-byte revision 1 record leaves three device bytes at 8–10. Temperature uses `0x81` index 0 with flags `0x15` at 0x564E. Digital reports use `0x80` at 0x58C6 and 0x5964.

### Receive audit

In **17.4.12.15** the `0x80` path reads the value at internal offset 8. Configuration byte 8 and the unaligned halfword at 9 account for all three device bytes. A wider memory load overlapping the trailer does not add another configuration field. The receive test does not identify every reported alarm bit.

Hex values identify receive branches, including empty cases. The two address paths are shown separately. See [method and limits](../LoxoneLinkNATTreeConfiguration.md#receive-audit) and [payload reads by firmware](../../csv/TreeReceivePaths.csv). [Configuration accesses](../../csv/TreeFixedAccess.csv) list byte offsets and widths.

| Device firmware | Revision / bytes | Ordinary | Other address | Reassembled | Other reassembled |
| --- | --- | --- | --- | --- | --- |
| 10.0.7.25, 10.2.2.25, 10.3.11.14, 17.4.12.15 | 1/15 | 80 | — | — | — |

## Miniserver evidence

**17.3.12.11** builds the link-loss byte at offset 8 separately from the duration. `SetMaxAlarmDuration` (`0x995C20`) writes the low and high duration bytes at 9 and 10. The full record remains 15 bytes as in **10.0.9.24**. The server’s analog decoder divides a scale-5 raw value by 1000, so a sensor’s internal measurement increment is not the wire divisor.

| First sampled server with layout | Bytes | Revision | Initializer offset |
| --- | ---: | --- | --- |
| 10.0.9.24 | 15 | 1 | `0x3eb3b8` |

Server 17.3.12.11 · `CControlObjectTreeNoisemaker.SetConfigData` at `0x996384`.

[Server versions and message layouts](../LoxoneLinkNATTreeServer.md) · [Routine offsets by build](../../csv/TreeMiniserverEvidence.csv)

## Loxone Config

**10.0.9.24** already pairs property 1357 with resource 20798. **17.3.12.11** help 20799 confirms the 0–1800 second range for 9–10. Zero removes the duration limit. This setting limits audible output independently of the strobe bit in the digital command.

Config **10.0.9.24** is the earliest sampled executable containing `CControlObjectTreeNoisemaker`.

| First matched Config | Property | Label resource | Setting (latest matched wording) |
| --- | ---: | ---: | --- |
| 10.0.9.24 | 1357 | 20798 | Maximum audible alarm duration [s] |

[Version coverage and method](../LoxoneLinkNATTreeConfig.md) · [Property evidence](../../csv/TreeConfigProperties.csv) · [Option values](../../csv/TreeConfigOptions.csv)

## Large firmware updates

No matching `0xEE` dispatcher was found in the following firmware.

- 10.0.7.25, 10.2.2.25, 10.3.11.14, 17.4.12.15

See [0xEE receiver evidence](../LoxoneLinkNATTreeLargeUpdate.md#which-devices-implement-0xee) and the [per-image survey](../../csv/TreeEEDevices.csv).
