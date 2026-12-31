# Open issue plan

Reviewed 31 December 2026 against commit `485163c`. The [GitHub issue list](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues?q=is%3Aissue%20is%3Aopen) contained **13 open issues and 42 comments**. [#35](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/35) was already closed. This is a proposed work order. No issue status has changed.

Start with the monitor parser because two reports show a stopped logger. In parallel, request the missing evidence in the last section. For each change, record the tested firmware, Config build, hardware revision or Python version as applicable. Keep synthetic examples distinct from device observations. Link the merged change and test result in the relevant issue before closing it.

## 1. Restore reliable tools

**Local implementation status** — The original triage notes below describe the starting point. [Regression tests](Code/tests/test_priority1.py) cover #19’s parser failure, #18’s independent UDP startup and optional proxy, and #11’s analyzer. See the [monitor instructions](LoxoneMiniserverNetworking.md#running-the-python-monitor) and [verified product identification](README.md#checking-unpacked-extension-updates). Both directory forms produced 109 identical rows for 10.3.11.27. The reported 13.1.10.6 product is Shading Actuator Air V2. A live multi-host monitor run and replay of the original failing datagram are still unverified. No GitHub status was changed.

### [#19](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/19) Monitor logger crashes on a string parameter

[The parser](Code/LoxoneMonitorServer.py) still indexes `pkg[offset]` while searching for a string terminator. The trace establishes the failing read. The original packet is missing. There is also a separate progress problem when a declared frame is longer than the datagram and the outer loop receives the same bytes again.

- Separate parsing from socket startup. Check frame size, type-specific minimums, parameter counts and remaining bytes before reading. Stop on an unknown parameter whose length cannot be determined. Report the reason and discard only the affected frame when its boundary is trustworthy.
- Test valid and concatenated frames, missing terminators, short fields, zero and oversized lengths, unknown types and bad checksums. Request a redacted failing datagram only if the historical failure remains unexplained.
- **Done when** every parse consumes bytes or stops, malformed data produces a bounded diagnostic and the next valid datagram is logged.

### [#18](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/18) Monitor setup and the later crash

The thread resolved the original Python invocation and identified a direct logging route. The last report has the same stack as #19. An Audioserver-specific cause remains unconfirmed.

- Extend the [monitor instructions](Code/LoxoneMonitorServer.py) and [README](README.md) with Python 3, the working directory for `sys/sys_ENG/ENG.xml`, and separate roles for the Miniserver, logger host and Config workstation. Explain local binding, UDP 7777, the optional HTTP proxy on TCP 80, port conflicts and restoring the previous logging destination.
- Let the logger run independently of the proxy. Reuse #19’s parser tests and document one verified start-to-first-message example with anonymized addresses.
- **Done when** a clean setup receives a log with Config on another host, a busy HTTP port has a clear outcome and the later crash is covered by #19. Keep the setup thread separate until then.

### [#11](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/11) Extension analyzer compatibility and unknown products

[PR #42](https://github.com/sarnau/Inside-The-Loxone-Miniserver/pull/42) changed [the analyzer](Code/analyzeLoxoneExtensionUpdates.py). The current CLI accepts a directory, guards the filename conversion and uses integer division. The follow-up about product `0x0033` in **13.1.10.6** remains a separate identification question.

- Run Python 3 regression tests against the local **10.3.11.27** unpacked directory and its `update/` subdirectory. Compare the extension rows. Include ordinary names, opaque names, malformed filenames and an unknown product. Ensure one unsupported file cannot silently hide other results.
- Compare the reported ID with the original header and [Tree inventory](NAT/LoxoneLinkNATTreeVersions.md). Establish the device family before assigning a name. The entry for `0x8033` alone cannot establish `0x0033`.
- **Done when** both supported invocations work without the historical hard-coded file, unknowns retain their numeric IDs, and the identification is either demonstrated or tracked separately with the missing sample specified.

## 2. Answer questions using existing evidence

**Local results** — [#26 discovery](LoxoneMiniserverNetworking.md#find-the-gen1-hardware-id-in-wireshark) covers 21 Gen1 builds. [#34 Modbus](Legacy/LoxoneLinkLegacyExtensionModbus.md#adjacent-requests-and-register-width) covers 12 extension builds, including the **15.0.3.20** width check. [#22 verification](NAT/LoxoneLinkNATProtocol.md#verification-crc-for-fragmented-0xf3) covers 334 firmware images. Run `python3 -B -m unittest discover -s Code/tests` to replay the [recorded results](Code/tests/test_priority2.py). The Modbus scheduler and live error propagation still need a paired Link and RTU capture. The CRC results cover positive two-page verification through `0xF3`. The original triage notes follow. No GitHub status changed.

### [#26](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/26) Find a Gen1 hardware revision

The [discovery example](LoxoneMiniserverNetworking.md#udp-broadcast) already shows `HwId:A0000`. The [hardware table](LoxoneMiniserverHardware.md#hardware-id) uses lowercase. The last question asks which tool shows it.

- Add a short Wireshark walkthrough for an authorized local Config discovery, with a display filter for UDP 7070 and 7071. Highlight the reply field, distinguish it from the firmware version and link the two sections both ways.
- **Done when** a reader can map the existing **10.2.3.26** example to `a0000` and knows how to report an unlisted ID. This is the best first documentation-only fix.

### [#34](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/34) Does Modbus combine adjacent requests?

[The extension tables](Legacy/LoxoneLinkLegacyExtensionModbus.md) describe supported frames. The reporter observed independent failures for adjacent sensors. Neither establishes the scheduling policy for every configuration.

- Document that observation now. Test two adjacent 16-bit values at the same interval, a single 32-bit value, different polling intervals and adjacent coils. Test reads and writes separately on a simulator. Compare Link requests with RTU function, start address, quantity and exception handling.
- **Done when** a versioned table distinguishes combining independent objects from transferring one multiregister value, and shows what happens to the healthy sensor when its neighbor fails. Flag untested cases explicitly.

### [#22](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/22) Define the NAT verification CRC

[The NAT update table](NAT/LoxoneLinkNATProtocol.md) describes per-page CRCs and the `0x80`/`0x81` replies but leaves the returned value’s coverage ambiguous.

- Collect a known image, page table and matching success and failure replies from existing logs or a simulator. Compare page, complete-image and table calculations with the bytes returned. Record initialization, word order, padding, final processing and wire byte order.
- **Done when** a small reproducible test vector predicts the returned bytes and page number for each verified reply. Keep any unverified failure behavior open. Distinguish the firmware check from the transport checksum.

## 3. Establish the weather format before changing providers

**Local results** — [#17](LoxoneMiniserverNetworking.md#missing-precipitation-and-field-order) now has a Python 3 simulator, an Open-Meteo adapter and [offline tests](Code/tests/test_weather.py). The [21 Gen1 results](csv/WeatherServiceGen1.csv) cover the XML numeric reader and CSV tokenizer. [19 Gen2 image scans](csv/WeatherServiceGen2.csv) did not expose a parser. [#37](LoxoneMiniserverNetworking.md#evidence-still-needed-for-a-genuine-response) remains open for a sanitized vendor response with corresponding device readings. The [two complete synthetic responses](LoxoneMiniserverNetworking.md#complete-offline-examples-and-simulator) are comparison fixtures. The [twentieth station field](LoxoneMiniserverNetworking.md#gen1-weather-cache) is PM2.5 from **11.1.9.3**. Full format 2, physical device acceptance and Gen2 HTTPS behavior remain unverified. The original triage notes follow.

### [#37](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/37) Provide a complete weather response

[Networking](LoxoneMiniserverNetworking.md) already contains shortened XML and mixed XML/CSV examples. The author needs a complete, accepted response to compare with their implementation.

- Obtain a shareable, sanitized response from an authorized service user. Preserve framing, encoding, line endings, timestamps, units and field order. Record format, generation and firmware. Remove identifying fields and recalculate any affected lengths.
- **Done when** the full fixture parses and its expected readings can be compared with a known device or reference output. Document the second format separately. A synthetic fixture can support #17 but cannot establish vendor provenance.

### [#17](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/17) Replace the weather provider and handle missing readings

[The weather script](Code/LoxoneWeather.py) originally contained Dark Sky-specific mappings. The compatibility question was whether absent rain should become zero or be omitted.

- Use #37 to specify an hourly internal model and separate provider input from XML and CSV output. Evaluate the community implementation linked in the thread and a maintained provider for coverage, units, licensing and forecast horizon before selecting one.
- Test missing versus measured-zero rain, absent optional fields, time-zone changes and partial forecasts. Keep CSV positions stable and document observed XML handling.
- **Done when** offline fixtures exercise both formats and the documented missing-data policy matches verified client behavior. Explain which generations and transport modes were tested.

## 4. Request evidence early and close only the supported scope

**Local results** — The archive yielded [21 Gen1 service comparisons](csv/Gen1ServiceEvidence.csv), [board and SD diagnostics](csv/Gen1BoardEvidence.csv), [14 Config resource sets](csv/ConfigIButton.csv) and [19 Gen2 marker scans](csv/Gen2ServiceMarkers.csv). The Gen2 application remains unidentified. No issue status changed.

| Issue | Documented result | Remaining evidence |
| --- | --- | --- |
| [#33](LoxoneMiniserverNetworking.md#gen1-caller-result-handling) | 509 is the Caller monitor message ID from **10.2.3.26** in the sample. Response processing changes in **14.0.3.28** and **16.1.11.6**. | Matched licensed observations for the 2021 failure |
| [#30](LoxoneMiniserverNetworking.md#assigning-an-ibutton-to-a-user) | Config workflow, project storage and API scope for **16.0** and **17.3** | Config-generated comparison with a populated array |
| [#7](LoxoneMiniserverNetworking.md#webservice-authentication-by-version) | Versioned troubleshooting and criteria for reopening | Propose closure for insufficient information unless a sanitized reproduction is supplied |
| [#21](LoxoneSDCards.md#card-identity-and-endurance) | 4 GB account distinguished from 8 GB photograph and 2 GB layout | Exact part and redacted CID with matching endurance data |
| [#15](LoxoneMiniserverHardware.md#gen1-analog-board-evidence) | [Annotated PCB-001-01-04 and channel diagram](img/Gen1Analog.svg) | Unobscured channel images, trace continuity and component values |

The original triage notes follow.

### [#33](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/33) Caller Service response and error 509

[The Caller section](LoxoneMiniserverNetworking.md#cloud-service-caller-callerloxonecom) generalizes from a 2018 example. A 2021 report of error 509 makes the claim that the response can be ignored too broad. It does not isolate the cause.

- Qualify the sentence immediately. Request firmware version, service entitlement state, sanitized response status and timing, and corresponding monitor events from a consenting licensed operator. Compare documented success and failure cases without sharing phone numbers, serials or callback tokens.
- **Done when** the text separates transport, service acceptance and callback completion and identifies what is known about 509. Leave the causal claim open if no comparable observations exist.

### [#30](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/30) Assign iButtons to users

The thread raises two distinct possibilities, project deployment and a supported user-management API. Config being able to save an assignment does not establish a public endpoint.

- Check versioned vendor API documentation and compare two disposable offline projects differing only in one synthetic assignment. Document whether Config stores it in the project. Compare documented capabilities for iButtons, NFC and keycodes in [Networking](LoxoneMiniserverNetworking.md).
- **Done when** the reply cites a supported operation for a named version or states the scope searched and documents the supported Config workflow. Do not publish live access identifiers.

### [#7](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/7) Webservice authentication

The report consists of a forum link. It gives no client, server version, failing operation or current reproduction.

- Ask for generation, firmware and client versions, the documented operation, expected outcome and sanitized error. Check the matching vendor API documentation. Add a versioned reference and troubleshooting note to [Networking](LoxoneMiniserverNetworking.md) if a documentation gap is confirmed.
- **Done when** a supported client workflow or documented compatibility limit answers the question. If the reporter cannot supply a reproduction, propose closure as insufficient information with explicit reopening criteria. Never request credentials, tokens or private keys.

### [#21](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/21) SD card identity and endurance

[The SD card article](LoxoneSDCards.md) describes a 4 GB sample. Its interface observations do not establish flash technology or endurance.

- Ask for a redacted CID from a native card reader, card markings and approximate purchase date. Separate manufacturer, product and revision fields from the unique serial. Compare each sample with manufacturer documentation for that exact part.
- **Done when** a per-sample table separates observed identifiers from documented endurance claims. State explicitly if SLC mode remains unknown. A single card cannot establish the entire supply history.

### [#15](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/15) Gen1 analog input and output circuitry

[The hardware page](LoxoneMiniserverHardware.md) identifies major converters. The thread adds markings `C25R` and `CL4 A6` but leaves component roles, filtering and protection unresolved.

- Inventory existing board photographs by revision. Request aligned front and rear macro images of the same channels where traces are obscured. Verify markings, packages and pinouts against manufacturer references before drawing connections.
- **Done when** annotated images and a proposed SVG for one input and one output identify supported signal paths, mark uncertain nets, and leave unreadable component values unspecified. Link separate AI/AO Extension evidence only where the board identity is clear.
