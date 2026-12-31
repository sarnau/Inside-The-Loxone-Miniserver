# DI Extension (0x14)

Input reports use Digital Value `0x80` and Frequency Value `0x85`. Common NAT management messages also apply.

The 20 digital inputs are send back up to 50x per second, whenever one of the input changes. Each input can be configured to measure frequencies instead. Frequency values are measured in Hz and are simply counting flank changes per second (0→1). They are reported once per second, if the frequency is != 0 Hz. 0Hz is only send once.

Like all NAT extensions, it does send the current state of the inputs back to the Miniserver after a NAT was received. The frequency inputs are not send, because they are send every second anyway.

**9.2.11.22, 10.2.2.28, 10.3.11.8** register a 16-byte revision 1 record. See [firmware offsets](../../csv/ExtensionFirmware.csv) and [Gen1 sender evidence](../../csv/ExtensionServer.csv).

| Offset   | Value | Description |
| -------- | ----- | ----------- |
|   8…11   |     0 | Frequency mask, bit 0 for input 1 through bit 19 for input 20 |
| 12…15 | 0 | Common trailer |

Gen1 **17.3.12.11** initializes 16 bytes at `0x4D3908 + 0x4C`. The loop in `BusDeviceMainLoop` at `0x4D3D08–0x4D3D38` clears the mask and sets one bit per enabled channel. `SendConfigData` passes the size byte to fragmented command `0x11`.
