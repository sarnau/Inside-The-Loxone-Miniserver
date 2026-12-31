# Loxone Miniserver Networking
 
The Miniserver allows connections from other computers and can talk to other systems. These historical captures describe particular installations. Host providers, ports and service availability may have changed.

Whenever I need to mention the 6-byte serial number of the Miniserver, I will use `504F11223344` as the serial number. You obviously need to use your own serial number.

## Known external Loxone Servers

| Server name | Description | Loxone Documentation Link |
| ----------- | ----------- | :------------------------- |
| <https://www.loxone.com> | Their main website, also hosts the News Feed. | <https://www.loxone.com> |
| `dns.loxonecloud.com` | Gen1 Cloud DNS publication (UDP 7700) | <https://www.loxone.com/enen/kb/dns-service/> |
| `mail.loxonecloud.com` | Loxone Mailer Service to send emails | <https://www.loxone.com/enen/kb/mailer-service/> |
| `push.loxonecloud.com` | Push Notifications Service | <https://www.loxone.com/enen/kb/push-notifications/> |
| `weather.loxone.com` | The subscription-based Loxone Weather Service | <https://www.loxone.com/enen/kb/weather-service/> |
| `caller.loxone.com` | The subscription-based Caller Service for text-to-speech callbacks for notifications | <https://www.loxone.com/enen/kb/caller-service/> |
| `update.loxone.com` | Update server for the hardware | <https://www.loxone.com/enen/kb/installing-updates/> |
| `monitorserver.loxone.com` | Historical Gen1 Monitor settings over HTTP (10.0.9.24 and 10.2.3.26) | <https://www.loxone.com/enen/kb/loxone-monitor/> |
| `log.loxone.com` | Default Gen1 destination for startup and crash reports (UDP 7707) | |

Historical DNS observations grouped several services on shared hosts. Firmware references to a hostname cannot establish its current operator, location or IP address. Treat the names above as service identifiers.

### Firmware evidence for DNS, Mailer and Update Server

Version ranges below cover the available samples. A first observation can fall later than the actual introduction of a change.

- [21 Gen1 binaries](csv/NetworkServicesGen1.csv) from 10.0.9.24 to 17.3.12.11. Hex offsets identify instructions referencing a string, constant or call, or a named function entry. `mailHost` is a string offset, `ports443` counts port loads and `tags` lists selected parser strings. Empty cells indicate no matching evidence in the checked path.
- [14 Config executables](csv/NetworkServicesConfig.csv) from 10.0.9.24 to 17.3.12.11. Offsets identify the first exact byte sequence for each encoding. A match can occur inside a longer string.
- [19 expanded Gen2 images](csv/NetworkServicesGen2.csv) from 10.3.11.21 to 17.4.12.22. All seven exact ASCII and UTF-16LE marker counts were zero. The application executable remains unidentified in these images, so the Gen1 behavior below is unverified on Gen2.

## Known used ports of the Miniserver

| Type | Port | Description |
| :--: | :--: | :---------- |
| TCP  | 21   | Default FTP control port when the FTP server is enabled |
| TCP  | 23   | Telnet (stream) |
| TCP  | 80   | HTTP server (also stream) and outbound Gen1 update catalog requests |
| TCP  | 443  | Outbound Gen1 Loxone Mailer HTTPS |
| TCP  | 8080 | HTTP |
| UDP  | 68   | DHCP |
| UDP  | 123  | NTP |
| UDP  | 137  | NetBIOS NS |
| UDP  | 162  | [SNMP traps](https://www.iana.org/assignments/service-names-port-numbers?search=162) (registered service, actual traffic unverified) |
| UDP  | 514  | syslog (stream) |
| UDP  | 1900 | SSDP |
| UDP  | 3671 | EIBnet/IP tunnel protocol |
| UDP  | 5000 | Intercom |
| UDP  | 5353 | mDNS |
| UDP  | 7070/7071 | Miniserver send/answer – used for discovery |
| UDP  | 7072/7073 | Loxone Gateway (from/to ports) |
| UDP  | 7074/7075 | Loxone Gateway (from/to ports) (alternative ports) |
| UDP  | 7076 | Loxone Gateway |
| UDP  | 7077 | Intercom |
| UDP  | 7078 | Bus Handler (unknown) |
| UDP  | 7090 | Keba Wallbox (see <https://www.keba.com/web/downloads/e-mobility/KeContact_P20_P30_UDP_ProgrGuide_en.pdf>) |
| UDP  | 7091 | Loxone Multi Media Server |
| UDP  | 7700 | Loxone DNS Service (send only) |
| UDP  | 7707 | Loxone Log Server (send only) |
| UDP  | 7777 | Default Monitor UDP destination, configurable |
| UDP  | 8110 | Intercom Xl |
| UDP  | 8112 | Intercom SIP |
| UDP  | 55895 | UPnp search |

The historical inbound firewall notes list the configured HTTP and FTP ports (typically 80 and 21), plus 443 and 7091. The outbound service calls documented here do not establish which inbound ports a particular installation permits.

DHCP/NTP/NetBIOS/SSDP/mDNS/UPnp are typical ports to detect or be detected by other network devices. There are no special Miniserver related services being offered by them.

The stream ports are possible destinations for the Loxone configuration, like `/dev/udp`.

UDP 7700 carries Cloud DNS publication and UDP 7707 carries Gen1 diagnostic reports. UDP 7777 is the default Monitor stream port and can point to a local receiver.

The Intercom seems to use a range of ports (5000,7077,8110,8112)


## Finding a Miniserver in the local network

There are two ways to search for a Miniserver in a local network:

1. UDP Broadcast
2. Simple Service Discovery Protocol

To find a Miniserver from outside the local network, you either need to use the DNS service from Loxone or use a VPN setup for your local network.

### UDP Broadcast

#### Find the Gen1 hardware ID in Wireshark

1. On a network you are authorized to inspect, start Wireshark on the interface used by Loxone Config. Apply the display filter `udp.port == 7070 || udp.port == 7071`.
2. Run the Miniserver search in Config. Look for a single zero byte broadcast to UDP 7070, then wait about three seconds for replies to UDP 7071.
3. Select the reply from your Miniserver. In the ASCII column of the packet bytes, find `LoxLIVE:` and read the hexadecimal digits following `HwId:`. Match the sender locally if several servers reply.

For example, this **10.2.3.26** reply identifies hardware **`a0000`**.

    [LoxLIVE: Loxone Miniserver 192.168.178.32:80 504F11223344 10.2.3.26 Prog:2019-04-24 21:08:03 Type:0 HwId:A0000 IPv6:,0c112233:10020217/O]

- `LoxLIVE:` can be used to detect the message
- `Loxone Miniserver` is the name of the Miniserver. You might notice, that it is tricky to detect the length of the string. You need to scan for a valid IPv4 behind it to figure it out.
- `192.168.178.32:80` is the local IPv4 with the HTTP port number.
- `504F11223344` is the serial number of the Miniserver
- `10.2.3.26` is the firmware version of the Miniserver
- `Prog:2019-04-24 21:08:03` is the date of the Loxone Config file.
- `Type:0`
- `HwId:A0000` matches [hardware ID `a0000`](LoxoneMiniserverHardware.md#hardware-id). Hexadecimal case is immaterial. The separate `Type:0` field identifies the type.
- `IPv6:,0c112233:10020217/O` looks like it is supposed to contain the IPv6 of the Miniserver, but because it is not assigned one, it seems to return garbage, which looks like the serial number of a Air Base Extension with its firmware version.

All [21 Gen1 binaries](csv/Gen1Discovery.csv) from **10.0.9.24** through **17.3.12.11** contain a format string with `Type:`, `HwId:` and `IPv6:` in that order. From **10.2.3.26** onward every sampled build also contains a `LoxLIVE: *` form with `HwId:` after `IPv6:`. Search by label. The CSV gives file offsets and exact strings. Their presence does not establish which form each search will trigger.

If the ID is missing from the table, report just the exact `HwId`, firmware version, model and any known board revision. Omit the full packet, serial number, project name and network addresses.

### Simple Service Discovery Protocol

This protocol is used by many different hardware devices, like Sonos. As such the Miniserver uses `NOTIFY` to inform the network via Broadcast.

The Miniserver also responds to a [SSDP](https://en.wikipedia.org/wiki/Simple_Service_Discovery_Protocol) request. It returns a reply like this:

    HTTP/1.1 200 OK
    CACHE-CONTROL:max-age=3600
    ST:upnp:rootdevice
    USN:uuid:aabbccdd-eeff-0011-2233-445566778899::upnp:rootdevice
    EXT:
    SERVER:Loxone Miniserver Loxone Miniserver UPnP/1.0
    LOCATION:http://192.168.178.32:80/upnp.xml

It contains the name after "Loxone Miniserver" and the SSDP UUID, as well as a location of an XML, which provides you with the `LOCATION`, which responds with the following XML code, that looks like this:

    <root xmlns="urn:schemas-upnp-org:device-1-0">
      <specVersion>
        <major>1</major>
        <minor>0</minor>
      </specVersion>
      <device>
        <deviceType>urn:schemas-upnp-org:device:HVAC_System:1</deviceType>
        <friendlyName>Loxone Miniserver</friendlyName>
        <manufacturer>Loxone Electronics GmbH</manufacturer>
        <manufacturerURL>https://www.loxone.com/</manufacturerURL>
        <modelDescription>Loxone Electronics home control (Loxone Miniserver: *4C6F786F6E65204D696E69736572766572 192.168.178.32:80 504F11223344 10.2.3.26 IPv6:,0c112233:10020217/O)</modelDescription>
        <modelName>Loxone Miniserver</modelName>
        <modelNumber>1</modelNumber>
        <modelURL>https://www.loxone.com/help/miniserver</modelURL>
        <serialNumber>504F11223344</serialNumber>
        <UDN>uuid:aabbccdd-eeff-0011-2233-445566778899</UDN>
        <iconList>
          <icon>
            <mimetype>image/png</mimetype>
            <width>16</width>
            <height>16</height>
            <depth>32</depth>
            <url>/images/icon16.png</url>
          </icon>
          <icon>
            <mimetype>image/png</mimetype>
            <width>32</width>
            <height>32</height>
            <depth>32</depth>
            <url>/images/icon32.png</url>
          </icon>
          <icon>
            <mimetype>image/png</mimetype>
            <width>48</width>
            <height>48</height>
            <depth>32</depth>
            <url>/images/icon48.png</url>
          </icon>
          <icon>
            <mimetype>image/png</mimetype>
            <width>64</width>
            <height>64</height>
            <depth>32</depth>
            <url>/images/icon64.png</url>
          </icon>
          <icon>
            <mimetype>image/png</mimetype>
            <width>256</width>
            <height>256</height>
            <depth>32</depth>
            <url>/images/icon256.png</url>
          </icon>
        </iconList>
        <presentationURL>http://192.168.178.32:80/index.html</presentationURL>
      </device>
    </root>


The important entries are:

- `friendlyName` - the user facing name of the Miniserver
- `modelNumber` - is provided just like the serial number and the UUID from the flash memory.
- `modelDescription` - similar to the UDP request. The hex-string after the `*` also contains the name.
- `serialNumber` - serial number of the Miniserver
- `UDN` - UUID for the Miniserver, similar to its serial number, but only used for SSDP.
- `presentationURL` - URL to the webinterface
- `iconList` - the iconList does not work, because the png asserts are not on the Miniserver. Feels like a bug.


## During starting of the Miniserver

The following order comes from a historical startup observation. The services contacted depend on configuration and firmware. The list is not a required startup sequence.

1. SSDP NOTIFY to the local network
2. Send a startup report if Loxone Log is enabled (Gen1 UDP 7707)
3. Cloud DNS publication to `dns.loxonecloud.com` over UDP 7700 when enabled
4. HTTP request for the weather forecast
5. NTP clock requests


## Loxone News Feed (www.loxone.com)
The Loxone Smart Home application, but also the webinterface to show ads for Loxone products. These can't be disabled!

The web application is requesting

    https://www.loxone.com/loxone-feed.php?channel=app&lang=dede?_=123456789

which requests the annoying advertisements shown in the top-right corner of the app. The `_` parameter is just a random number (actually a timer value) to avoid caching of the data, it could be omitted. The returned data is a JSON block, which looks like this:

    HTTP/1.1 200 OK
    Date: Mon, 01 May 2018 00:11:22 GMT
    Content-Type: application/json
    Transfer-Encoding: chunked
    Connection: close
    Access-Control-Allow-Origin: *
    Expires: 0
    Last-Modified: Mon, 01 May 2018 00:11:22 GMT
    Cache-Control: no-store, no-cache, must-revalidate
    Cache-Control: post-check=0, pre-check=0
    Pragma: no-cache
    Vary: Accept-Encoding
    Expect-CT: max-age=604800, report-uri="https://report-uri.cloudflare.com/cdn-cgi/beacon/expect-ct"
    Server: cloudflare

    [
        {
            "title": "Touch Nightlight: Viel mehr als ein gew\u00f6hnliches Nachtlicht",
            "image": "https:\/\/www.loxone.com\/wp-content\/uploads\/sites\/2\/2019\/03\/Touch_Nightlight_Header_NEU.png",
            "short_text": "Das Touch Nightlight ist weit mehr als ein gew\u00f6hnliches Nachtlicht. Es ist Ambientelicht, Wecker, Bedienger\u00e4t, Alarmgeber und Nachtlicht zugleich. Diese Vielf\u00e4ltigkeit macht es zur perfekten Erg\u00e4nzung f\u00fcr all Ihre Wohn- und Schlafr\u00e4ume. Vom Elternschlafzimmer bis zum Kinderzimmer.",
            "link": "https:\/\/www.loxone.com\/dede\/touch-nightlight-mehr-als-ein-nachtlicht\/",
            "timestamp": 1553592596,
            "location_long": "",
            "location_lat": "",
            "radius": "",
            "partner_status": ""
        },
        ……………
        {
            "title": "iPad Wallmount: Die eleganteste Wandhalterung aller Zeiten",
            "image": "https:\/\/www.loxone.com\/wp-content\/uploads\/sites\/2\/2018\/11\/Wallmount_Article-Header-Landscape-with-Finishing@1x.min_.png",
            "short_text": "Hochwertige Materialien, beste Verarbeitung, hauchd\u00fcnne Abmessungen, ein elegantes sowie zeitloses Design und ein revolution\u00e4re Ladevorrichtung. Diese Attribute beschreiben unsere iPad Wallmount. Angebracht an Ihrem Lieblingsort, verwandelt sie Ihr iPad in die eleganteste Smart Home Bedienzentrale aller Zeiten. ",
            "link": "https:\/\/www.loxone.com\/dede\/ipad-wallmount\/",
            "timestamp": 1543914098,
            "location_long": "",
            "location_lat": "",
            "radius": "",
            "partner_status": ""
        }
    ]


<a id="loxone-dns-service-clouddnsloxonecom"></a>

## Loxone DNS Service

Cloud DNS publishes the Miniserver’s external endpoint. Publication, looking up that endpoint and connecting to the advertised web port are separate operations. Registration alone does not establish reachability.

### Publishing the IP address for a Miniserver

All 21 [Gen1 builds](csv/NetworkServicesGen1.csv) from **10.0.9.24 through 17.3.12.11** reference `dns.loxonecloud.com` in `CMainTask.MainLoop` and pass **7700** to UDP `SendTo`. The `80` in the old example is the advertised HTTP port. The other name `clouddns.loxone.com` also occurs in the software. Its presence alone does not identify the publication destination.

The loop checks elapsed time against 59,999 ms, giving a nominal one-minute interval when enabled. DNS resolution and packet generation have separate timers. For example, **17.3.12.11** can reuse a resolved address and calls `IsCloudDnsAllowed` before sending. That check also suppresses publication when `IsExternalAccessDisabledByAutoUpdateMode` returns true.

| Gen1 samples | Publication format |
| --- | --- |
| 10.0.9.24 and 10.2.3.26 | Four comma-separated fields formatted in one pass. |
| 10.3.11.11 – 11.0.5.5 | Same fields. The first format string uses `%%d` so a second pass can insert the HTTP port. |
| 11.1.9.3 – 17.3.12.11 | `CreateCloudDNSPackets` builds a JSON object and processes it through a cryptographic operation and Base64 encoding before transmission. The JSON below shows the internal fields. |

Historical four-field example with a synthetic final value

    504F11223344,80,00000000,AABBCCDDEEFF0011

The fields are the six-byte serial in uppercase hex, the decimal HTTP port, the `WebInterfaceAGZ` version as eight lowercase hex digits and two eight-digit uppercase hex words printed together. The example prefix and trailing value are illustrative. The format does not establish a universal serial prefix or the lifetime of the last field.

Example before encoding in **11.1.9.3 – 17.3.12.11**

    {"snr":"504F11223344","http":80,"webif":"00000000","ts":1700000000,"valid":21600}

`ts` is Unix time in seconds. The builder adds 1,230,768,000 to `GetSecondsSince2009`. It sets `valid` to 21,600 seconds (six hours). A populated cache with a creation time is reused until its age exceeds 20,999 seconds (5 h 50 min at refresh). Consequently, a minute between datagrams need not produce a new timestamp. These values describe the sender. The server’s acceptance policy remains unverified.

### Finding an IP address for a Miniserver

The [Config executables](csv/NetworkServicesConfig.csv) contain two distinct JSON lookup formats. The placement of the question mark changed.

| Config samples | Request template |
| --- | --- |
| 10.0.9.24 – 16.1.11.6 | `/?getip&snr=%s&json=true` |
| 17.1.6.30, 17.1.7.19, 17.1.7.27 and 17.3.12.11 | `/getip?snr=%s&json=true` |

**17.3.12.11** also contains the complete URL `https://connect.loxonecloud.com/getip`. These strings do not establish which host every configuration selects.

The historical browser shortcut `http://dns.loxonecloud.com/504F11223344` redirected to a serial-specific hostname. The following 2018 status example used `http://dns.loxonecloud.com/?getip&snr=504F11223344&json=true`.

    {
      "cmd": "getip",
      "IP": "123.123.123.123",
      "Code": 200,
      "LastUpdated": "2018-02-01 00:11:22",
      "PortOpen": true,
      "DNS-Status": "registered"
    }

The corresponding historical reply without `json=true` used XML attributes. Compare the numeric `PortOpen="1"` with the JSON boolean above.

    <Answer cmd="getip" LastUpdated="2018-02-01 00:11:22" PortOpen="1" IP="123.123.123.123" Code="200" DNS-Status="registered"/>


## Mailer / Loxone Mailer Service (mail.loxonecloud.com)

### Gen1 mail delivery

All [21 Gen1 versions](csv/NetworkServicesGen1.csv) from **10.0.9.24 through 17.3.12.11** have two delivery paths.

- **Configured SMTP server.** The client sends `EHLO` and has branches for `STARTTLS` and `AUTH LOGIN`. Support for TLS does not establish that every session negotiated it.
- **Loxone Mailer.** The client uses HTTPS on TCP 443 with `mail.loxonecloud.com`. It requests `/getkey/<serial>` before posting XML to `/sendmail/<serial>`. The two `CHTTP.GetReadPage` calls pass 2,000 and 4,000 respectively in register `r2`. The `Mail` element contains `User`, `Date`, `Auth`, `Sender`, `SenderName`, `Receiver`, `Subject` and `Body` in that order. `Sender` is the six-byte serial formatted as twelve uppercase hex digits. `SenderName` is a separate display field.

The hosted path checks for `200 OK` and handles `429` as a quota condition. It looks for `Expires` and parses a time with `%02d:%02d:%02d`. The firmware does not establish a fixed provider allowance. The ordinary mail failure path in `CSmtp.MainLoop` increments a counter and requeues while the result is at most four. A fifth failure takes the error path. This retry counter is separate from the service quota.

| Gen1 samples | Where to follow delivery |
| --- | --- |
| 10.0.9.24 – 17.1.7.27 | `CSmtp.SendMail` handles SMTP and `CSmtp.Send2Loxone` contains the hosted exchange. |
| 17.3.12.11 | `CSmtpTransport.SendViaSmtpServer` and `SendViaLoxoneMailService` implement the transports. `CSmtp.Send2Loxone` remains a wrapper. `CSmtp.MainLoop` calls `QueueDueRetries` and has a separate login-code mail branch. |

## Push Notification Service (push.loxonecloud.com)
This service allows sending notifications to typically mobile devices, like smartphones. The content is similar to mail, but more limited.

### Gen1 push requests by version

The historical capture used an HTTPS POST to `https://push.loxonecloud.com:443/v1/push`. Its JSON payload included the notification identifier, timestamp, title, message, Miniserver name, recipients, type, optional sound, level and a reference to the configured notification object. Registration is a separate operation. The transport between the Miniserver and the Loxone service must be established independently of the receiving phone's platform.

| Sampled firmware | Evidence in `CCloudService` |
| --- | --- |
| 10.0.9.24–12.0.2.24 | `pushPush` loads `%s://%s:%d/v1/push`. Scheme, hostname and port are substitution values. |
| 13.0.7.26–16.1.11.6 | Same URL template. A separately named `CreatePushPayload` routine is now present. |
| 17.1.6.30, 17.1.7.19, 17.1.7.27 | The send template changes to `%s/push`. The supplied base URL can already include a version prefix. This change alone does not establish a new wire path. |
| 17.3.12.11 | Same send template. `SendLiveActivityRegistration` references `/v1/live-activity/register` and `/v1/live-activity/unregister`. A dedicated `pushLiveActivity` routine is present. |

Across all [21 Gen1 images](csv/PushGen1.csv), `pushRegister` references `/v1/register` and `pushProcessResponse` references `error_code` and `push_errors`. Registration, submission and per-recipient errors should be recorded separately. An HTTP success alone does not establish delivery. In **17.3.12.11**, the regular registration and send template loads are at `0xCB5C98` and `0xCB6CE4`. The Live Activity registration routine starts at `0xCB7884`. These are static observations, without a live push test.

## Weather Service (weather.loxone.com)

Loxone also offers a subscription to weather service. This service seems to be offered via [Meteo Blue](https://www.meteoblue.com), but routed via a Loxone server `weather.loxone.com`, which validates the subscription. When started the weather service some years ago, Loxone used Ubimet as weather service. But this changed some time ago. Loxone does not disclose which service they use nowadays.

### Forecast requests by firmware

The [Gen1 evidence table](csv/WeatherServiceGen1.csv) lists every sampled binary, SHA-256, file offsets and parser results. All 21 contain the base URL `http://weather.loxone.com:6066`. One example using fictional account information is

    GET /forecast/?user=loxone_504F11223344&coord=13.8408,48.6051&asl=200&format=1 HTTP/1.1
    Host: weather.loxone.com:6066

`coord` is **longitude,latitude** in decimal degrees. `asl` is elevation in metres. The account name embeds a serial number. Redact both identity and location before sharing logs.

| Sampled Gen1 firmware | Forecast request suffix | Station row dispatch | Directory passed to the conditional file writer |
| --- | --- | --- | --- |
| 10.0.9.24, 10.2.3.26, 10.3.11.11, 10.3.11.21, 10.3.11.25, 10.3.11.27, 10.5.3.31, 11.0.4.29, 11.0.5.5 | `format=1` | 19 columns | `/data` |
| 11.1.9.3, 12.0.2.24, 13.0.7.26, 14.0.3.28 | `format=1&new_api=1` | 20 columns | `/data` |
| 14.4.9.25 | `format=1&new_api=1` | 20 columns | `/web/data/` |
| 15.1.8.5, 16.0.6.3, 16.1.11.6, 17.1.6.30, 17.1.7.19, 17.1.7.27, 17.3.12.11 | `format=2&new_api=1` | 20 columns | `/web/data/` |

The boundaries are the first builds in this sample. Request templates alone do not identify the reply. Gen1 `HandleLoxoneResult` searches the first 20 characters for `<?xml ` (including the space). Without it the handler calls `HandleMeteoBlueResult`. Start pure XML with its declaration. Leave the declaration off station data. The historical `format=0` XML convention remains available in the simulator. No `format=0` template appeared in the sampled Gen1 forecast paths.

The station reader finds `<station>` and `</station>`, splits lines and reads the offset after `UTC` in the line starting with `;`. The date, weekday and hour occupy the first three columns. **11.1.9.3** adds a numeric twentieth column that feeds field `0x23`. The [field and cache comparison](#gen1-weather-cache) identifies it as **PM2.5 in µg/m³**. A complete vendor `format=2` response remains unavailable. In **17.3.12.11** the dispatch table starts at `0x74B8B8` and the extra case at `0x74C550`. The parser starts its line counter at −2, advances over the opening line and station description, and stops before a data line with index greater than 95 (`0x74B788`, `0x74B7F4`, `0x74C6D0`). With that layout, only the first 96 hourly lines reach the column decoder. A 181-hour response does not imply 181 stored readings.

**Gen2 scope.** The [19 expanded Gen2 images](csv/WeatherServiceGen2.csv) span **10.3.11.21–17.4.12.22**. Counts cover literal ASCII and UTF-16LE matches for each marker in the column headings. None exposed the forecast URL or parser markers. The application remains unidentified in these images. Earlier reports associate Gen2 with HTTPS and certificate checks from Config 16. The exact transition and Gen2 parser behavior remain unverified. The local simulator supports plain HTTP only.

### Missing precipitation and field order

In all 21 Gen1 builds, XML `RR1H` and station column **12** feed hourly precipitation in mm. The CSV column number counts the date as column 1. In **17.3.12.11** the XML name load is at `0x74D8CC` and the CSV case is at `0x74BF6C`. Both paths use field 9. Keep an actual dry reading distinct from an absent observation until serialization.

| Provider reading | XML simulator output | Gen1 numeric XML reader | Station column 12 |
| --- | --- | --- | --- |
| Missing | Omit `RR1H` | 0 | `0` placeholder |
| Measured zero | `<RR1H>0</RR1H>` | 0 | `0` |
| 3 mm | `<RR1H>3</RR1H>` | 3 | `3` |

The offline ARM tests called each firmware’s `CSerialXml.XmlItem` with the numeric type used for rain, a destination initialized to 999999999 and an in-memory parent containing zero or one matching child. Allocation and copying of the supplied text were modeled. The absent tag overwrote the initial value with zero. Omitting it cannot reliably signal unknown rain to this reader. The `CLxStringU.Tokenize` test passed `;72;X` with cursor 0 and delimiter `;`. The cursor advanced to 4, skipping the initial separator and consuming `72`. An empty middle column can therefore put precipitation probability in the rain slot. Use a numeric placeholder for every missing numeric CSV value. These tests cover individual routines. They do not establish GUI behavior or end-to-end acceptance.

### Complete offline examples and simulator

The [XML response](Code/tests/fixtures/weather/xml.http) and [station response](Code/tests/fixtures/weather/station.http) are **synthetic**. Each includes a complete HTTP/1.0 response with CRLF headers, a blank line, UTF-8 body with LF lines, byte-counted `Content-Length` and 181 hourly records. The station body consists of sibling sections and semicolon-delimited text. Parse it separately from the single-root XML format. Both use the same [synthetic input](Code/tests/fixtures/weather/synthetic.json). The simulator uses the final UTC date for `valid_until` solely as a test value.

Reference readings start on **25 October 2026 at 00:00 UTC**. The first hour is 12 °C with 5 m/s wind (18 km/h), direction 270° and precipitation probability 72%. XML transmits direction 90° because the Gen1 XML reader adds 180° modulo 360. The station row uses 270° directly. Rain is missing, then zero, then 1.5 mm. The last timestamp is **1 November 2026 at 12:00 UTC**. These fixed dates are for byte comparisons. A live client can discard stale dates.

Run [LoxoneWeather.py](Code/LoxoneWeather.py) with Python 3.9 or later from the repository root. Start the server in one terminal and run the two requests in another.

```bash
python3 -B Code/LoxoneWeather.py --file Code/tests/fixtures/weather/synthetic.json
```

```bash
curl 'http://127.0.0.1:6066/forecast/?coord=13.41,52.52&asl=38&format=0'
curl 'http://127.0.0.1:6066/forecast/?coord=13.41,52.52&asl=38&format=1'
python3 -B -m unittest discover -s Code/tests
```

The server defaults to loopback. `--file` reads Open-Meteo JSON and replaces the old Dark Sky cache format. `--live` sends coordinates and optional elevation to [Open-Meteo](https://open-meteo.com/en/docs) on each request. The script does not forward the account parameter. Attribute live data to Open-Meteo and identify conversions when redistributing. The [free API terms](https://open-meteo.com/en/terms) restrict use to noncommercial applications and specify CC BY 4.0 for data. Check provider limits before deployment.

The adapter requests 181 hourly UTC timestamps with metric units. It keeps gaps, drops hours without temperature, and never repeats daily values to fill a forecast. UTC avoids ambiguous local hours at daylight-saving transitions. XML uses m/s and omits unavailable optional tags. Station wind and gusts use km/h. The adapter uses total precipitation, mean sea-level pressure, cloud layers, shortwave radiation in W/m² and approximate WMO-to-pictogram mapping. It estimates snow fraction from snowfall in cm divided by 0.7 times total precipitation in mm, bounded to 0…1. Missing CSV readings become zero, including any unknown icon. No additional radiation or warning fields are invented. The simulator returns the 19-column station example for both `format=1` and `format=2`. This fallback omits PM2.5 and weather warnings. A missing PM2.5 value must not be interpreted as measured clean air.

The [community service](https://github.com/jimmycleuren/loxone-weather-service/tree/e18e95ffae7a545d30304a239ffee13da5a7dbfa) is a useful independent CSV implementation. At that revision the [OpenWeatherMap adapter](https://github.com/jimmycleuren/loxone-weather-service/blob/e18e95ffae7a545d30304a239ffee13da5a7dbfa/src/WeatherProvider/OpenWeatherMap.php) combines current, hourly and daily records and defaults missing rain to zero. [Weatherbit](https://github.com/jimmycleuren/loxone-weather-service/blob/e18e95ffae7a545d30304a239ffee13da5a7dbfa/src/WeatherProvider/Weatherbit.php) uses current and daily records. Neither guarantees 181 distinct hourly readings. Both require provider keys. Its [package metadata](https://github.com/jimmycleuren/loxone-weather-service/blob/e18e95ffae7a545d30304a239ffee13da5a7dbfa/composer.json) declares proprietary licensing. This implementation was written independently. One live Open-Meteo query at the example coordinates returned all 181 hours. [Offline tests](Code/tests/test_weather.py) check both output formats and local HTTP handling.

### Evidence still needed for a genuine response

For [#37](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/37), the archive contains shortened examples only. All sampled Gen1 station handlers conditionally pass the response buffer to `CFileWriter.Add` as `meteoblue.xml`. In **17.3.12.11** a state value of 9 selects this path (`0x74B51C…0x74B544`, call `0x74B5DC`). The setting that controls it is unconfirmed. An existing authorized copy in the directory listed above could supply the body, even though its extension says XML. It cannot establish the HTTP headers. A shareable capture still needs generation, firmware, request format, original transport framing and matching time-stamped readings from the device. Sanitize identity and location, preserve encoding, line endings, timestamps and units, and recalculate affected byte counts.

### Historical service examples

If there is no paid subscription, the response will be this:

    HTTP/1.1 200 OK
    Date: Wed, 01 Feb 2018 01:02:34 GMT
    Server: Apache/2.4.7 (Ubuntu)
    Vary: Accept-Encoding
    Content-Length: 153
    Content-Type: text/xml

    <?xml version="1.0"?>
    <ServiceExceptionReport><ServiceException>authentication exception: user is not active</ServiceException></ServiceExceptionReport>

The following historical station response is abbreviated. The original report described 181 entries. `valid_until` indicates subscription expiry.

    <mb_metadata>
    id;name;longitude;latitude;height (m.asl.);country;timezone;utc-timedifference;sunrise;sunset;
    local date;weekday;local time;temperature(C);feeledTemperature(C);windspeed(km/h);winddirection(degr);wind gust(km/h);low clouds(%);medium clouds(%);high clouds(%);precipitation(mm);probability of Precip(%);snowFraction;sea level pressure(hPa);relative humidity(%);CAPE;picto-code;radiation (W/m2);
    </mb_metadata><valid_until>2018-04-25</valid_until>
    <station>
    ;Kollerschlag;13.84°E;48.61°N ;200;;CEST;UTC+2.0;07:06;11:22;
    01.02.2018;Mon;14;  3.3;  2.3; 12;280; 12; 10; 10;  0;  0.0;  0;0.0;1005; 50;    33;4; 200;
    01.02.2018;Mon;15;  5.6;  1.7; 11;244; 12; 71;  6;  0;  0.0;  0;0.0;1005; 54;    78;5; 100;
    …
    10.02.2018;Tue;01;  2.0; -2.0; 30;170; 37; 20; 37; 10;  0.0; 19;0.0;1021; 70;     2;8; 200;
    10.02.2018;Tue;02;  1.9; -1.5; 30;180; 40;  2; 55; 17;  0.0; 17;0.0;1023; 70;    20;5;   0;
    </station>

Here a shortened example for the XML format. I've only shown the first entry. Overall it is 181 entries large.

    <?xml version="1.0"?>
    <metdata_feature_collection p="m" valid_until="2018-04-25">
        <metdata>
            <timepoint>2018-02-01T12:00:00</timepoint>
            <TT>3.3</TT>
            <FF>2.6111111111111</FF>
            <DD>111</DD>
            <RR1H>0.0</RR1H>
            <PP0>1005</PP0>
            <RH>50</RH>
            <HI>0.3</HI>
            <RAD>200</RAD>
            <WW>2</WW>
            <FFX>3.8</FFX>
            <LC>10</LC>
            <MC>10</MC>
            <HC>0</HC>
            <RAD4C>1</RAD4C>
        </metdata>
        …
    </metdata_feature_collection>

The keys for one `metdata` entry are as follows

|       Key | Description |
| --------- | ----------- |
| timepoint | Date/Time for this data point |
|        TT | Temperature in C |
|        TD | Dewpoint in C |
|        FF | Wind Speed in m/s |
|        DD | Wind Direction |
|      RR1H | Hourly precipitation in mm |
|       PP0 | Pressure in hPa |
|        RH | Relative humidity in % |
|        HI | Feel Temperature in C |
|        WW | Weathertype (picto-code) |
|       FFX | Gusts in m/s |
|        LC | Low Clouds in % |
|        MC | Medium Clouds in % |
|        HC | High Clouds in % |
|       RAD | Absolute solar irradiance in W/m² |
|      RRAD | Relative solar irradiance in % |
|     RAD4C | Solar irradiance class, 0 (low) through 3 (high) |

The picto-codes for the weather icons seem to come from [Meteoblue](https://content.meteoblue.com/en/help/standards/symbols-and-pictograms)

| Picto-Code | Description |
| :--------: | :---------- |
|  1         | Clear, cloudless sky (Loxone: Wolkenlos) |
|  2         | Clear, few cirrus (Loxone: Wolkenlos) |
|  3         | Clear with cirrus (Loxone: Heiter) |
|  4         | Clear with few low clouds (Loxone: Heiter) |
|  5         | Clear with few low clouds and few cirrus (Loxone: Heiter) |
|  6         | Clear with few low clouds and cirrus (Loxone: Heiter) |
|  7         | Partly cloudy (Loxone: Heiter) |
|  8         | Partly cloudy and few cirrus (Loxone: Heiter) |
|  9         | Partly cloudy and cirrus (Loxone: Wolkig) |
| 10         | Mixed with some thunderstorm clouds possible (Loxone: Wolkig) |
| 11         | Mixed with few cirrus with some thunderstorm clouds possible (Loxone: Wolkig) |
| 12         | Mixed with cirrus and some thunderstorm clouds possible (Loxone: Wolkig) |
| 13         | Clear but hazy (Loxone: Wolkenlos) |
| 14         | Clear but hazy with few cirrus (Loxone: Heiter) |
| 15         | Clear but hazy with cirrus (Loxone: Heiter) |
| 16         | Fog/low stratus clouds (Loxone: Nebel) |
| 17         | Fog/low stratus clouds with few cirrus (Loxone: Nebel) |
| 18         | Fog/low stratus clouds with cirrus (Loxone: Nebel) |
| 19         | Mostly cloudy (Loxone: Stark bewölkt) |
| 20         | Mostly cloudy and few cirrus (Loxone: Stark bewölkt) |
| 21         | Mostly cloudy and cirrus (Loxone: Stark bewölkt) |
| 22         | Overcast (Loxone: Bedeckt) |
| 23         | Overcast with rain (Loxone: Regen) |
| 24         | Overcast with snow (Loxone: Schneefall) |
| 25         | Overcast with heavy rain (Loxone: Starker Regen) |
| 26         | Overcast with heavy snow (Loxone: Starker Schneefall) |
| 27         | Rain, thunderstorms likely (Loxone: Kräftiges Gewitter) |
| 28         | Light rain, thunderstorms likely (Loxone: Gewitter) |
| 29         | Storm with heavy snow (Loxone: Starker Schneeschauer) |
| 30         | Heavy rain, thunderstorms likely (Loxone: Kräftiges Gewitter) |
| 31         | Mixed with showers (Loxone: Leichter Regenschauer) |
| 32         | Mixed with snow showers (Loxone: Leichter Schneeschauer) |
| 33         | Overcast with light rain (Loxone: Leichter Regen) |
| 34         | Overcast with light snow (Loxone: Leichter Schneeschauer) |
| 35         | Overcast with mixture of snow and rain (Loxone: Schneeregen) |

### Gen1 weather cache

**Choose the record size from the firmware that wrote the file.** The Gen1 routines refer to `/web/data/weatheru.bin`, historically exposed as `/data/weatheru.bin`. The [per-build comparison](csv/WeatherCacheGen1.csv) records the station and XML allocation and copy sites, field stores, validator results and image hashes. Offsets in the CSV refer to the uncompressed firmware. The record offsets below are decimal byte positions within a single packed record.

| Sampled Gen1 firmware | Bytes per record | Initial allocation | Added station data |
| --- | ---: | ---: | --- |
| 10.0.9.24, 10.2.3.26, 10.3.11.11, 10.3.11.21, 10.3.11.25, 10.3.11.27, 10.5.3.31, 11.0.4.29, 11.0.5.5 | 108 | 21,600 | Common layout |
| 11.1.9.3, 12.0.2.24, 13.0.7.26, 14.0.3.28, 14.4.9.25 | 116 | 23,200 | PM2.5 |
| 15.1.8.5 | 120 | 24,000 | Hazard warning |
| 16.0.6.3, 16.1.11.6, 17.1.6.30, 17.1.7.19, 17.1.7.27, 17.3.12.11 | 128 | 25,600 | Wind gust |

Both parsers allocate space for 200 records, then size the buffer to the data processed. The station path copies the parsed rows. The XML path also has a branch that loads the previous file and appends its contents **after skipping the first old record**. In **17.3.12.11** see `0x74E020–0x74E04C` for this branch and `0x74E0F4–0x74E100` for direct replacement. Treat the file as a forecast cache. Its size does not reliably count downloads. A named `BackupData` routine first appears in **12.0.2.24** in this sample. **17.3.12.11** also references `/backup/weatheru.bin`.

#### Packed record layout

The table describes the station writer. Some values are converted before storage. For example, the **17.3.12.11** gust path divides the station value in km/h by 3.6, rounds, clamps negative values and calls the unit converter before storing the result. Do not assume every number retains the provider's original units. The XML parser uses the same record sizes but may leave station-only fields unpopulated.

| Offset | Little-endian type | Meaning |
| ---: | --- | --- |
| 0 | uint32 | Loxone timestamp in seconds from 2009, aligned to the hour |
| 4, 8, 12, 16 | Four 32-bit integers | Weather pictogram, wind direction, solar irradiance class, relative humidity |
| 20, 28, 36 | Three binary64 values | Temperature, perceived temperature, dew point |
| 44, 52, 60 | Three binary64 values | Hourly precipitation, wind speed, sea-level pressure |
| 68, 72, 76, 80 | Four 32-bit integers | Low, medium and high cloud cover, then precipitation probability |
| 84, 92, 100 | Three binary64 values | Absolute solar irradiance, snow fraction, CAPE |
| 108 | binary64 from **11.1.9.3** | PM2.5 concentration from station column 20 |
| 116 | uint32 from **15.1.8.5** | Hazard warning value for this hour |
| 120 | binary64 from **16.0.6.3** | Gust from station column 8 |

**Particulate matter and warnings.** The twentieth column is passed to weather field `0x23` (35). In **17.3.12.11**, `GetTypeOptions` loads resource 3095 at `0x744E34` and assigns type 35 at `0x744E8C`. The store at `0x74C55C` writes offset 108. The [Config labels](csv/WeatherFieldLabels.csv) identify PM2.5 and its unit through resources 3095 and 14645, first available in the **12.0.2.24** resource sample. The corresponding firmware mapping is already present in **11.1.9.3**.

From **15.1.8.5**, field `0x24` (36) instead uses resources 3096 and 14646. The separate `<weather_warnings>` section supplies start time, end time and a warning value in a 12-byte internal entry. The **17.3.12.11** reader initializes offset 116 to zero, compares the hour with the warning interval and copies the matching entry's third word (`0x74C590–0x74C6A8`). There is no need to shift station columns to account for warnings. The meaning of individual warning codes remains unverified.

**Solar irradiance.** In **17.3.12.11** the station reader divides absolute irradiance by 13.67 to obtain a relative percentage. The four classes are 0 below 20%, 1 from 20% to below 40%, 2 from 40% to below 60%, and 3 from 60% upward. An isolated ARM run of `0x74C378–0x74C530` with field publication skipped returned `0,0,1,1,2,2,3,3` for relative values `0,19,20,39,40,59,60,99`. The names `RAD`, `RRAD` and `RAD4C` distinguish absolute irradiance, relative irradiance and this class. None of these fields is a UV index.

#### Reading and checking a cache

Python's `<` format prefix selects little-endian sizes without alignment padding. This example reads a cache with a known record size and rejects partial records.

```python
import struct

def weather_records(data, stride):
    suffix = {108: "", 116: "d", 120: "dI", 128: "dId"}[stride]
    record = struct.Struct("<I4i6d4i3d" + suffix)
    if not data or len(data) % record.size:
        raise ValueError("Empty cache or incomplete weather record")
    for row in record.iter_unpack(data):
        if row[0] % 3600:
            raise ValueError("Timestamp is off the hour")
        yield row
```

For each image, `CheckBinData` ran in an ARM emulator with a synthetic byte array, a cleared validity flag and auxiliary string updates skipped. The [results](csv/WeatherCacheGen1.csv) record whether it set that flag. Empty input, one byte short, one extra byte and timestamps `[3600, 7201]` all left it clear. Ordered `[3600, 7200]`, reversed `[7200, 3600]`, duplicate zero timestamps and 201 identical hour-aligned records all set it. The validator checks divisibility and hour alignment. It cannot establish chronological order, freshness or the writer's allocation limit. An all-zero buffer divisible by multiple strides is ambiguous.

**Gen2 scope.** The [19 expanded Gen2 images](csv/WeatherPushGen2.csv) from **10.3.11.21 through 17.4.12.22** contained no literal matches for the listed weather cache and push markers in ASCII or UTF-16LE. The application executable remains unidentified. The Gen1 layouts and request paths are unverified on Gen2.

## Cloud Service Caller (caller.loxone.com)

[Caller](https://www.loxone.com/enus/kb/caller/) can deliver an announcement and send a caller's response to the Miniserver. Track three separate events when diagnosing [#33](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/33).

| Stage | What to check | What remains unproven |
| --- | --- | --- |
| HTTP transaction | Did the request complete, and what status and elapsed time were recorded? | Service acceptance |
| Caller service | Did the service report acceptance or an error? Did the Miniserver raise or clear message 509? | Whether the phone rang or a person answered |
| Callback | Did the intended input change after the recipient responded? | A missing callback alone cannot distinguish delivery, user action and return-path problems |

### Gen1 Caller result handling

The [per-build evidence](csv/Gen1ServiceEvidence.csv) records image hashes and file offsets. From **10.2.3.26** through **17.3.12.11**, all 20 sampled `OnCallerResult` routines load `0x1FD` (509) immediately before calling `CCloudServiceMonitor.HandleCloudServiceMessage`. **509 is a Miniserver system message ID.** The status line carries the separate HTTP code. A 509 log entry by itself does not identify a service error or its cause.

| Sampled firmware | Result handling |
| --- | --- |
| 10.0.9.24 | The Caller URL is present. No matching named result handler was located. Response handling remains unresolved. |
| 10.2.3.26–13.0.7.26 | The handler examines HTTP status text, service error text and response length. It distinguishes an empty response from a nonempty error. The speech-start marker is used when processing diagnostic text. |
| 14.0.3.28–16.0.6.3 | The same handler also references the service spam-check message. |
| 16.1.11.6–17.3.12.11 | `HandleCallerResult` separates response parsing from notification. It examines HTTP status text, error text, spam checks and HTML line breaks. In **17.3.12.11**, the helper starts at `0x7063F0` and the monitor call is at `0x7068AC`. |

The historical example below shows HTTP 200 and service progress text. Its header and body give different years (2019 and 2018), and it has no firmware label. The **23 November 2021** issue report describes a redirected request, an immediate inactive-service notification and `Critical 509 QUITTED`. It lacks a complete response paired with the event. Neither observation establishes why that installation reported 509. Do not equate `QUITTED` with a failed HTTP request.

For a comparable pair of licensed observations, record generation, firmware, entitlement state, request time, elapsed time, HTTP status, a sanitized service outcome, monitor transitions, call delivery and whether the callback input changed. Remove phone numbers, serials, announcement text, addresses, identifiers and callback URLs or tokens.

### Historical Caller exchange

The following example illustrates an older request.

`http://caller.loxone.com:80/cgi-bin/loxlive/call.pl?extip=http://dns.loxonecloud.com/504F11223344/dev/sps/io/caller/11389406-009a-2bdf-ffff1402153adf25/&loxid=504F11223344&tel=004912345678&text=Schalter%20aus`

You can see the following parameters in the request:

- `extip`=`http://dns.loxonecloud.com/504F11223344/dev/sps/io/caller/11223344-5566-7788-99aabbccddeeff00` - `11223344-5566-7788-99aabbccddeeff00` is the object ID for the Caller Service in the Loxone Config file.
- `loxid`=`504F11223344` - serial number of the Miniserver, the Miniserver needs to have a paid subscription of the  Cloud Service Caller.
- `tel`=`004912345678` - phone number, which need to be called
- `text`=`Schalter%20aus` - the text which will be said to you via text-to-speech

The response excerpt shows service progress. It is incomplete and its chunk lengths should not be used as a replay fixture.

    HTTP/1.1 200 OK\r\n
    Date: Mon, 20 Feb 2019 00:11:22 GMT\r\n
    Server: Apache/2.4.7 (Ubuntu)\r\n
    X-Powered-By: PHP/5.5.9-1ubuntu4.14\r\n
    Vary: Accept-Encoding\r\n
    Transfer-Encoding: chunked\r\n
    Content-Type: text/html\r\n
    \n\r\n
    4a\r\n == Length of following line without the \r\n suffix
    2018-02-20 01:11:22:11.22.33.44:-----------------------------------<br>\n\r\n
    3b\r\n
    2018-02-20 01:11:22:11.22.33.44:TEXT2SPEECH START...<br>\n\r\n
    46\r\n
    2018-02-20 01:11:22:11.22.33.44:MINISERVER 504F11223344 ACTIVE.<br>\n\r\n
    3d\r\n
    2018-02-20 01:11:22:11.22.33.44:CALL TO 4912345678.<br>\n\r\n

In the historical example, the recipient could enter a code after hearing the announcement. The return request used the supplied callback URL with the selected code appended. The example uses `1`. `http://dns.loxonecloud.com/504F11223344/dev/sps/io/caller/11223344-5566-7788-99aabbccddeeff00/1`

The Miniserver will reply accordingly, if the change was accepted:

    GET /dev/sps/io/caller/11223344-5566-7788-99aabbccddeeff00/1 HTTP/1.1\r\n
    Host: 11.22.33.44\r\n
    Accept: */*\r\n
    \r\n
    HTTP/1.1 200 OK\r\n
    Access-Control-Allow-Origin: \r\n
    Access-Control-Allow-Credentials: true\r\n
    Content-Type: text/xml\r\n
    Content-Length: 131\r\n
    Keep-Alive: timeout=10, max=1000\r\n
    Connection: Keep-Alive\r\n
    \r\n
    <?xml version="1.0" encoding="utf-8"?>
    <LL control="dev/sps/io/11223344-5566-7788-99aabbccddeeff11/pulse" value="1" Code="200"/>\r\n

The excerpt uses plain HTTP. It does not establish the transport, caller validation or callback lifetime for another firmware release. Treat callback data as sensitive.

## Loxone Update Server (update.loxone.com)

### Gen1 catalog requests

All 21 Gen1 builds from **10.0.9.24 through 17.3.12.11** set `update.loxone.com` as the HTTP host on TCP 80, call `CHTTP.ReadFile` and check for `200 OK`. This retrieves a catalog. Selecting a package, downloading it and scheduling installation are separate steps. The catalog URL does not determine the transport for a package listed inside it.

| Gen1 samples | Request path as formatted by the firmware |
| --- | --- |
| 10.0.9.24 – 17.1.7.27 | `/updatecheck.xml?serial=%02x%02x%02x%02x%02x%02x&version=%08d&reason=%d` |
| 17.3.12.11 | Same path with `&Language=%s` appended using `CSpsCommon.GetLanguageCode`. The capital `L` matters when matching captures. |

The serial is twelve lowercase hex digits. The installed version is a zero-padded decimal number, e.g. `10020326` for **10.2.3.26**. Gen1 supplies an integer reason. The historical example below uses the text `App` and therefore cannot be the output of this Gen1 formatter. The archive does not establish how the server uses these parameters.

    http://update.loxone.com/updatecheck.xml?serial=504F11223344&version=10020326&reason=App

### Catalog parsing by firmware version

Every sampled `CheckForUpdates` references `Miniserversoftware`, `Version`, `certificate`, `Release`, `Beta`, `Patch`, `Test` and `PathMiniserver`. A parser looking for a name does not require every catalog to contain it. The root attribute `Version="10"` identifies the catalog format. An archived catalog with that same attribute lists **17.3.12.11** for both Release and Beta and **17.4.12.22** for Test. The archive starts at firmware 10.0.9.24, so it cannot date the introduction of certificate handling.

| First Gen1 sample | Additional evidence in that and later samples |
| --- | --- |
| 13.0.7.26 | The parser references `InternalV2`. |
| 15.1.8.5 | It also references `ms2`, `msc` and `LatestRelease`. |
| 16.0.6.3 | `LoadUpdateCheckXml` takes over the HTTP request from `CheckForUpdates`. |
| 17.1.6.30 | The parser references `WallDisplay`. |
| 17.3.12.11 | `CheckForUpdates` calls `ParseMsUpdateScheduleTexts` and `ReconcileMsAutoUpdatePlan` and checks the automatic update window. |

All 14 Config executables contain both `updatecheck.xml` and `updatecheck_config.xml`. **17.1.6.30 through 17.3.12.11** contain the complete `https://update.loxone.com/updatecheck.xml` string. **17.3.12.11** also contains `http://update.loxone.com/updatecheck_config.xml`. These desktop strings do not change the Gen1 port above. See [Config package selection and SD card preparation](LoxoneSDCardFormat.md) for the next steps.

### Wall Display and Gen2 update channels

The archived `updatecheck.xml` snapshot lists Wall Display and the Gen2 Miniserver under different `type` values. The versions below are the package versions in that snapshot. The Config changelog groups changes by Config release, which can have a different build number.

| Product type | Channel | Package version | Catalog host and path prefix |
| --- | --- | --- | --- |
| `WallDisplay` | Release | 17.3.11.24 | `mediaupdate.loxonecloud.com/wd/v0/release/` |
| `WallDisplay` | Test | 17.3.12.17 | `mediaupdate.loxonecloud.com/wd/v1/release/` |
| `ms2` | LatestRelease and Beta | 17.3.12.11 | `updatefiles.loxone.com/bin/` |
| `ms2` | Test | 17.4.12.22 | `updatefiles.loxone.com/bin/` |

[Loxone’s changelog](https://www.loxone.com/enen/support/changelog-config/) groups the **17.3.11.23** update and certificate changes under Wall Display. The catalog does not say which display build first implemented them. See [RK Flasher distribution and the scope of the hardening](LoxoneSDCardFormat.md#scope-of-the-1731123-update-hardening) for the comparison with Gen2 server packages.

### Historical catalog excerpt

The following example abbreviates certificate and signature data with placeholders. It illustrates the XML structure and is unsuitable as parser input.

    <Miniserversoftware Version="10" certificate="<CERTIFICATE>">
      <Test Version="10.03.05.04" Path="http://updatefiles.loxone.com/LoxConfig/LoxoneConfigSetup_10030504.zip" signature="<SIGNATURE>"/>
      <Beta Version="10.03.05.04" Path="http://updatefiles.loxone.com/LoxConfig/LoxoneConfigSetup_10030504.zip" signature="<SIGNATURE>"/>
      <Release Version="10.02.03.26" Path="http://updatefiles.loxone.com/LoxConfig/LoxoneConfigSetup_10020326.zip" signature="<SIGNATURE>"/>
      <update Name="WebInterface" type="webif">
        <Test Version="20190503" Path="http://updatefiles.loxone.com/WebInterface/10320190503_commonv2.zip" Filesize="5873496" crc32="4577c078" signature=<SIGNATURE>"/>
        <Beta Version="20190503" Path="http://updatefiles.loxone.com/WebInterface/10320190503_commonv2.zip" Filesize="5873496" crc32="4577c078" signature="<SIGNATURE>"/>
        <Release Version="20190402" Path="http://updatefiles.loxone.com/WebInterface/102520190402_commonv2.zip" Filesize="5844622" crc32="73310bf5" signature="<SIGNATURE>"/>
      </update>
      <update Name="WebInterfaceAGZ" type="webifAGZ">
        <Test Version="20190503" Path="http://updatefiles.loxone.com/WebInterfaceAGZ/10320190503_commonv2.agz" Filesize="6008320" crc32="7bbc65ef" signature="<SIGNATURE>"/>
        <Beta Version="20190503" Path="http://updatefiles.loxone.com/WebInterfaceAGZ/10320190503_commonv2.agz" Filesize="6008320" crc32="7bbc65ef" signature="<SIGNATURE>"/>
        <Release Version="20190402" Path="http://updatefiles.loxone.com/WebInterfaceAGZ/102520190402_commonv2.agz" Filesize="5978624" crc32="899ff065" signature="<SIGNATURE>"/>
      </update>
      <update Name="Loxone Smart Home for Mac" type="Mac OS X">
        <Test Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/macOS/10320190503.dmg" Filesize="14059397" crc32="eb045428" signature="<SIGNATURE>"/>
        <Beta Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/macOS/10320190503.dmg" Filesize="14059397" crc32="eb045428" signature="<SIGNATURE>"/>
        <Release Version="10.2.5 (2019.04.02)" Path="http://updatefiles.loxone.com/macOS/102520190402.dmg" Filesize="14059397" crc32="eb045428" signature="<SIGNATURE>"/>
      </update>
      <update Name="Loxone Smart Home for Linux x64" type="linux-x64">
        <Test Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/linux/10320190503-amd64.deb" Filesize="43394142" crc32="df0a2559" signature="<SIGNATURE>"/>
        <Beta Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/linux/10320190503-amd64.deb" Filesize="43394142" crc32="df0a2559" signature="<SIGNATURE>"/>
        <Release Version="10.2.5 (2019.04.02)" Path="http://updatefiles.loxone.com/linux/102520190402-amd64.deb" Filesize="43394142" crc32="df0a2559" signature="<SIGNATURE>"/>
      </update>
      <update Name="Loxone Smart Home for Linux x86" type="linux-x86">
        <Test Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/linux/10320190503-i386.deb" Filesize="44373068" crc32="8aabec55" signature="<SIGNATURE>"/>
        <Beta Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/linux/10320190503-i386.deb" Filesize="44373068" crc32="8aabec55" signature="<SIGNATURE>"/>
        <Release Version="10.2.5 (2019.04.02)" Path="http://updatefiles.loxone.com/linux/102520190402-i386.deb" Filesize="44373068" crc32="8aabec55" signature="<SIGNATURE>"/>
      </update>
      <update Name="Loxone Smart Home for Linux armv7l" type="linux-armv7l">
        <Test Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/linux/10320190503-armv7l.deb" Filesize="39867056" crc32="19dc7942" signature="<SIGNATURE>"/>
        <Beta Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/linux/10320190503-armv7l.deb" Filesize="39867056" crc32="19dc7942" signature="<SIGNATURE>"/>
        <Release Version="10.2.5 (2019.04.02)" Path="http://updatefiles.loxone.com/linux/102520190402-armv7l.deb" Filesize="39867056" crc32="19dc7942" signature="<SIGNATURE>"/>
      </update>
      <update Name="Loxone Smart Home for Linux arm64" type="linux-arm64">
        <Test Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/linux/10320190503-arm64.deb" Filesize="38808166" crc32="04756263" signature="<SIGNATURE>"/>
        <Beta Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/linux/10320190503-arm64.deb" Filesize="38808166" crc32="04756263" signature="<SIGNATURE>"/>
        <Release Version="10.2.5 (2019.04.02)" Path="http://updatefiles.loxone.com/linux/102520190402-arm64.deb" Filesize="38808166" crc32="04756263" signature="<SIGNATURE>"/>
      </update>
      <update Name="Loxone Smart Home for Windows" type="windows">
        <Test Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/windows/10320190503.exe" Filesize="13155791" crc32="44926439"/>
        <Beta Version="10.3.0 (2019.05.03)" Path="http://updatefiles.loxone.com/windows/10320190503.exe" Filesize="13155791" crc32="44926439"/>
        <Release Version="10.2.5 (2019.04.02)" Path="http://updatefiles.loxone.com/windows/102520190402.exe" Filesize="13155791" crc32="44926439"/>
      </update>
      <update Name="Loxone Smart Home for iOS" type="ios">
        <Test Version="10.3.0 (2019.05.03)"/>
        <Beta Version="10.3.0 (2019.05.03)"/>
        <Release Version="10.2.4 (2019.03.29)"/>
      </update>
      <update Name="Loxone Smart Home for Android" type="android">
        <Test Version="10.3.0 (2019.05.03)"/>
        <Beta Version="10.3.0 (2019.05.03)"/>
        <Release Version="10.2.5 (2019.04.02)"/>
      </update>
      <update Name="Loxone Music Server" type="LoxoneMusicServer">
        <Intern Version="1.3.03.13"/>
        <Beta Version="1.3.03.13"/>
        <Release Version="1.3.03.13"/>
      </update>
      <update Name="LoxLIVE" type="ms">
        <Test Version="10030504" Path="http://updatefiles.loxone.com/bin/10030504_Miniserver.upd" Filesize="11118692" crc32="d76298bf" signature="<SIGNATURE>"/>
        <Beta Version="10020314" Path="http://updatefiles.loxone.com/bin/10020314_Miniserver.upd" Filesize="10990384" crc32="5dd441a" signature="<SIGNATURE>"/>
      </update>
      <update Name="TimeData" type="TimeData">
        <Test Version="20180905" Path="http://updatefiles.loxone.com/Miniserver/20180905_timeData.zip" Filesize="369881" crc32="f592dde6" signature="<SIGNATURE>"/>
        <Beta Version="20180905" Path="http://updatefiles.loxone.com/Miniserver/20180905_timeData.zip" Filesize="369881" crc32="f592dde6" signature="<SIGNATURE>"/>
        <Release Version="20180905" Path="http://updatefiles.loxone.com/Miniserver/20180905_timeData.zip" Filesize="369881" crc32="f592dde6" signature="<SIGNATURE>"/>
      </update>
      <update Name="VenBlindmotorAir" type="air">
        <Test Version="10001009" MsMinVersion="10000924" Path="http://updatefiles.loxone.com/bin/10011009_VenBlindmotorAir.upd" crc32="f8fa38b4" Year="2018" signature="<SIGNATURE>"/>
        <Beta Version="10001009" MsMinVersion="10000924" Path="http://updatefiles.loxone.com/bin/10011009_VenBlindmotorAir.upd" crc32="f8fa38b4" Year="2018" signature="<SIGNATURE>"/>
        <Release Version="10001009" MsMinVersion="10000924" Path="http://updatefiles.loxone.com/bin/10011009_VenBlindmotorAir.upd" crc32="f8fa38b4" Year="2018" signature="<SIGNATURE>"/>
      </update>
      <changelogs>
        <changelog lang="DEU" url="http://www.loxone.com/dede/produkte/software/loxone-config.html"/>
        <changelog lang="ENU" url="http://www.loxone.com/enen/products/software/loxone-config.html"/>
        <changelog lang="CSY" url="http://www.loxone.com/cscz/produkty/software/loxone-config.html"/>
        <changelog lang="ESN" url="http://www.loxone.com/eses/productos/software/loxone-config.html"/>
        <changelog lang="NLD" url="http://www.loxone.com/nlnl/producten/software/loxone-config.html"/>
        <changelog lang="SKY" url="http://www.loxone.com/cscz/produkty/software/loxone-config.html"/>
        <changelogx lang="ENG" url="http://www.loxone.com/enen/products/software/loxone-config.html"/>
        <changelogx lang="FR" url="http://www.loxone.com/frfr/produits/logiciels/loxone-config.html"/>
      </changelogs>
    </Miniserversoftware>


## Loxone Monitor (monitorserver.loxone.com)

**Monitor events and Log Server reports are different protocols.** Monitor events go to a configured stream, commonly a local UDP receiver on port 7777. The historical HTTP service supplied settings for that stream. The [Log Server](#loxone-log-server-logloxonecom) receives a separate binary report on UDP 7707.

### Monitor configuration by Gen1 firmware

| Versions examined | Observed behavior |
| --- | --- |
| 10.0.9.24 and 10.2.3.26 | `CMainTask.MainLoop` contains the HTTP request to `monitorserver.loxone.com` on TCP 80. The XML serializer supports `LogUntil`. |
| 10.3.11.11 – 11.0.5.5 | The sampled binaries no longer contain the Monitor hostname, the old response diagnostics or `LogUntil`. Local `/sys/log.xml` handling continues. |
| 11.1.9.3 – 17.3.12.11 | `CLog.Load` now compares `LogMode` with `off` without regard to case. Device logging adds `DevLog` entries with `dev`, `dest`, `until` and `level`. The device-specific `until` field is distinct from the old global `LogUntil`. |

The Config **10.0.9.24** English resource 10495 describes activating Monitor Server with technical support. None of the 13 later Config resource sets examined, starting at **11.0.4.29**, has that English label. The version boundaries above come from firmware.

### Historical HTTP exchange

In **10.0.9.24 and 10.2.3.26** the request puts the serial directly after the question mark as twelve uppercase hex digits.

    http://monitorserver.loxone.com:80/?504F11223344

The main loop treats an internal deadline of 1 as an immediate request. With a later deadline it checks for elapsed time greater than 299,999 ms, giving a five-minute polling interval. The reply handler requires `<?xml` at a positive offset in the HTTP response. It removes the preceding bytes, saves the XML and reloads the log settings. A missing reply or missing XML declaration increments an error counter. Once the counter exceeds three the handler sets the deadline to 1 and enters the end-of-monitoring check.

Example response body with logging disabled, using lowercase `off` for compatibility with the earlier case-sensitive comparison

    <?xml version="1.0"?>
    <Log Version="10" LogKeep="true" NoIPchange="false">
      <LogMode>off</LogMode>
    </Log>

Example with Common and SPS logging enabled for a local receiver

    <?xml version="1.0"?>
    <Log Version="10" LogKeep="true" NoIPchange="true">
      <LogMode>on</LogMode>
      <LogDest>/dev/udp/192.0.2.50/7777</LogDest>
      <LogLevelCommon>moreinfo</LogLevelCommon>
      <LogLevelSPS>moreinfo</LogLevelSPS>
      <LogLevelProtocol>off</LogLevelProtocol>
      <LogLevelBus>off</LogLevelBus>
      <LogLevelFilesystem>off</LogLevelFilesystem>
      <LogLevelNet>off</LogLevelNet>
    </Log>

### Local log settings

All 21 Gen1 builds from **10.0.9.24 through 17.3.12.11** use `/sys/log.xml`. The `Log` element has attributes and child elements with different roles.

| XML field | Meaning in the Gen1 code |
| --- | --- |
| `Version` attribute | Integer stored with the log settings. The historical value 10 alone does not establish a firmware major-version rule. |
| `LogKeep` attribute | `SetKeepDebugging` updates this flag. When it is false, `Load` clears the active state even if the stored mode is `on`. A true value allows the mode to survive reload. |
| `NoIPchange` attribute | With logging active, `AdjustLog` keeps a non-null destination when true. When false, or when the destination is `/dev/null`, it builds `/dev/udp/%s/%04d` from the supplied IPv4 address and configured port. The caller supplies the address. |
| `LogDest` element | Stream path. The default UDP port is 7777. The disabled path removes the stream and resets the destination to `/dev/null`. |
| `LogMode` element | Use `on` or lowercase `off`. Through **11.0.5.5** the comparison with `off` is case-sensitive, so the historical spelling `Off` can leave logging enabled. |
| `LogStart`, `LogDay` attributes | With active logging and a nonzero start time, the main loop compares elapsed seconds with `LogDay × 86400`. Zero days becomes one in this check. Values above seven are reset to **one** during XML processing. At expiry the firmware disables logging, saves and reloads. |
| `LogUntil` element | Only **10.0.9.24 and 10.2.3.26** parse this date string with `DateTimeFromString`. An empty value clears the remote deadline. |

The six level elements select thresholds independently. `LogLevelCommon` covers general events, `LogLevelSPS` the PLC, `LogLevelProtocol` protocol events, `LogLevelBus` the bus, `LogLevelFilesystem` storage and `LogLevelNet` networking. The lookup table is `0 off`, `1 severe`, `2 serious`, `3 warning`, `4 info`, `5 moreinfo`. The loader lowercases the level names. An unmatched name leaves the threshold at zero.

### Gen1 binary Monitor frames

Across **10.0.9.24 – 17.3.12.11**, `CDebugData.Init` starts the length at 28 bytes. `CDebugData.Send` fills in the sequence, memory usage and checksum. Offsets below are relative to the first byte of a frame. Multibyte integers are little-endian.

| Offset | Bytes | Meaning |
| --- | ---: | --- |
| `0x00` | 2 | Frame identifier. The Python receiver accepts `1F FA`. |
| `0x02` | 2 | Total length including header and parameters, excluding the trailing `1F 1F`. |
| `0x04` | 1 | XOR of bytes from offset 5 through length minus one. |
| `0x05` | 1 | Parameter count. |
| `0x06` | 2 | Event ID. The Python receiver skips events from `0xFFF0` upward. |
| `0x08` | 2 | Low 16 bits of the sequence counter. IDs below `0xFFF0` and IDs at or above it use separate counters. |
| `0x0A` | 2 | Millisecond component. |
| `0x0C` | 4 | Seconds relative to 2009-01-01. The sender calls `ConvertUTC2Local` first, so applying the local offset again shifts the displayed time. |
| `0x10` | 4 | Additional word, meaning unconfirmed. |
| `0x14` | 4 | Used heap at send time, calculated as heap capacity minus free memory. |
| `0x18` | 4 | Remaining header bytes, semantics unconfirmed. |
| `0x1C` | variable | Event parameters. |

### Running the Python monitor

Use [LoxoneMonitorServer.py](Code/LoxoneMonitorServer.py) on a trusted network. Monitor traffic may contain private project data. The logger runs independently of the HTTP service. No source edits are required.

1. Record the current log destination and monitor settings so you can restore them. In this example the Miniserver is `192.0.2.200`, the Python logger is `192.0.2.50` and Config runs on `192.0.2.10`. Replace these example addresses with your own.
2. From the repository root, run `python3 Code/LoxoneMonitorServer.py --bind 192.0.2.50` on the logger. Use an address assigned to that machine. Without `--bind` the script listens only on `127.0.0.1`. The default destination port is UDP 7777. Allow traffic from the Miniserver to this port.
3. For translated log messages, provide `--strings /path/to/ENG.xml` or run from a directory containing `sys/sys_ENG/ENG.xml` using the absolute script path. The file can be extracted from the corresponding `sys/sys_ENG.zip`. Without it, the script prints decoded parameter values or an event ID.
4. Direct the Miniserver's logging to the Python host. On versions supporting the direct route, [the reporter in #18](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/18) used `/dev/sps/log/192.0.2.50` on the Miniserver through an authorized session. This example uses the standard UDP port. The Config workstation can be separate. Confirm that a known event appears at the logger.
5. Restore the saved destination and logging settings when finished. Remove any temporary local overrides and stop the script with Ctrl+C. Stopping the receiver alone does not reset the sender.

**Optional HTTP service.** The `--proxy` option emulates the historical HTTP exchange seen in Gen1 **10.0.9.24 and 10.2.3.26**. Later sampled firmware has no matching poll path. Direct UDP reception works independently of this option. The proxy accepts any serial and advertises the bound logger address and UDP port. Its XML sets `NoIPchange="false"`, so a later call to `AdjustLog` can replace that destination. It needs a specific address. TCP port 80 may already be occupied or require additional permissions. A failed HTTP bind leaves UDP running. Use `--http-port 8080` only if the requesting client can reach that port. A UDP bind failure stops startup. Check the local address and port ownership before retrying.

**Verified loopback example.** From the repository root run `python3 -B -m unittest discover -s Code/tests -p test_priority1.py -v`. The `test_udp_loopback` case starts a separate Python logger on a temporary local port, sends an unterminated string and then a valid synthetic message. It checks the following output, shown here with the variable port abbreviated.

```text
Listening on UDP 127.0.0.1:<port>
Monitor: unterminated string
2009-01-01 00:00:00.000 hello
```

The warning goes to stderr. The date comes from a zero timestamp in the test packet. A bad checksum or malformed parameter skips the declared frame. An invalid length or header discards the remaining datagram because the next boundary is uncertain. Only the first error per datagram is reported. The synthetic case covers the failing read in [#19](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/19). The original capture and a live multi-host run remain unavailable.

## Loxone Log Server (log.loxone.com)

### Startup and crash reports

In **10.0.9.24 through 17.3.12.11**, all 21 Gen1 builds use `LogServer` with a default of `log.loxone.com` and expose `EnableCrashlog`. `CMainTask.SendCrashLog` accepts a configured IPv4 address or resolves the hostname. It passes **982 bytes** (`0x3D6`) to `CUDPsocket.SendTo` on **UDP 7707** and closes the socket. This length excludes the UDP and IP headers.

The startup path checks the enable flag and calls the sender with the restart argument set. It uses a 5,999 ms elapsed-time threshold and an attempt counter initialized to ten. A failed send decrements the counter. Exhaustion produces `Unable to send start entry to crash log server`. A successful local UDP send does not confirm delivery. A report at boot alone provides no proof of a crash.

### Gen1 report layout

`SetCrashLog` uses a 1,024-byte area at `0x00203900`. The standard send begins at `0x0020392A`, skipping 42 bytes. Thus a write to area offset `0x48` appears at payload offset `0x1E`. The initialization path checks for an existing `D4 AA` record before clearing the area. A retained crash record can differ from a freshly initialized restart record.

The following fields are supported by the Gen1 code in **10.0.9.24 – 17.3.12.11** unless a narrower range is given. Offsets refer to UDP payload bytes. Read the 32-bit words little-endian even at unaligned offsets.

| Offset | Bytes | Contents |
| --- | ---: | --- |
| `0x000` | 1 | Record marker `0xD4`. |
| `0x001` | 1 | Fresh record uses 0 or 1 according to whether `GetLastRebootReason` is zero or nonzero. The retained-record check looks for `0xAA` here. |
| `0x002` | 4 | Elapsed seconds calculated from the current and saved time values. |
| `0x006` | 4 | Current Miniserver time at initialization, in seconds since 2009. |
| `0x00A` | 4 | Initialized to 1. Its broader meaning remains unresolved. |
| `0x016` | 4 | Used heap, calculated from capacity minus `GetFreeMemory`. |
| `0x01A` | 4 | Heap capacity calculated from the memory manager’s end and start addresses. |
| `0x01E` | 4 | Firmware build number as an integer, e.g. `17031211` for **17.3.12.11**. |
| `0x032`, `0x056` | 4 each | Current and previous diagnostic values. `SetCrashAddInfo` copies the old value to the second slot before updating the first. |
| `0x04A`, `0x04E`, `0x052` | 4 each | Blocked ports, blocked SYNs and bans respectively, identified from the firewall statistics formatter. |
| `0x062` | 6 | Miniserver serial bytes. |
| `0x2E9` | 1 | Initialized to zero through **16.0.6.3**. From **16.1.11.6** through **17.3.12.11** this is 1 when the last reboot reason equals 13 and 0 otherwise. The meaning of reason 13 remains unresolved. |

**17.3.12.11** also lets the caller supply a different buffer to `SendCrashLog`. The startup call supplies a null pointer and still uses the standard area. The size stays at 982 bytes. The field table describes the standard buffer only.

### What Config tells the user

English resources 18287 and 18288 describe the Loxone Log setting and reboot reporting in all 14 Config versions. **14.0.3.28** is the first sampled Config with a detailed list including the serial, reboot diagnostics, backtrace, task ID, filesystem counters, PicoC usage, heap and stack statistics, watchdog state and network statistics including the last TCP SYN source IP. This list describes possible report content. It does not locate every field in a Gen1 datagram.

The Gen1 main loop calls `CDeviceMonitoring.EnableTelemetry` from **17.1.6.30** onward. Config **17.3.12.11** adds device telemetry to the help text. These observations do not establish that device telemetry travels in the 982-byte packet. The earlier claims about owner name, project coordinates and local IP are unverified for this report. Treat captured reports as identifying data because they include a serial number.

### Monitor and Log Server evidence

- [Gen1 firmware](csv/MonitorLogGen1.csv) covers 21 builds from **10.0.9.24 to 17.3.12.11**. Hex values are file offsets for function entries, instructions or literal references, except `KeepMember` and `NoIPMember`, which are offsets inside `CLog`. Blank entries mean the checked path lacked the corresponding evidence.
- [Config](csv/MonitorLogConfig.csv) covers 14 executables and their English resources from **10.0.9.24 to 17.3.12.11**. `ReportList` records whether the help mentions a backtrace and `TelemetryLabel` whether it mentions telemetry. The remaining marker columns after the hash give first exact matches in ASCII or UTF-16LE when present.
- [The Gen2 evidence table](csv/MonitorLogGen2.csv) covers 19 expanded images from **10.3.11.21 to 17.4.12.22**. All nine exact ASCII and UTF-16LE marker counts were zero. The application executable remains unidentified, so the Gen1 layouts and behavior are unconfirmed on Gen2.

## Miniserver Web-Interface

The Miniserver serves the browser interface and handles requests from apps and other clients. All 21 [Gen1 builds](csv/WebFTPGen1.csv) from **10.0.9.24 through 17.3.12.11** initialize `HTTPport` to TCP 80. Check the installed configuration before assuming a port or scheme. A stored port number alone does not establish that a service is listening.

### Web files and HTTP behavior

`CHTTPserver.Reset2` references `/web/` and `/web/default/`. The browser requests URLs relative to the web root. For example, the file loader references `/web/data/LoxAPP3.json` and the HTTP handler matches `data/LoxAPP3.json`. This JSON describes the project for the app. A successful response does not constitute a complete project backup.

`CApplication.LoadArchives2` registers two archives with `CFSArchiv.AddArchive`. The main interface path stays the same across the two archive combinations.

| Gen1 samples | Main interface | Other archive |
| --- | --- | --- |
| 10.0.9.24 – 13.0.7.26 | `/web/commonv2.agz` | `/web/images.zip` |
| 14.0.3.28 – 17.3.12.11 | `/web/commonv2.agz` | `/sys/IconLibrary.zip` |

The HTTP handler also recognizes `/data/status.xml`, `/data/autopilot.json` and `/data/weatheru.xml`. The statistics handler references `/stats/index.html`. A URL may be generated by a handler or served from an archive, so an FTP directory listing need not contain a matching file.

Across all 21 Gen1 builds, `HttpProcessRequest` recognizes `GET`, `HEAD`, `POST`, `PUT`, `DELETE` and `OPTIONS`. The allowed operations depend on the resource and user permissions. The file handler supports `If-Modified-Since`, `Last-Modified` and `304 Not Modified`. A conditional request can therefore succeed without returning another copy of the file. The code checks `Accept-Encoding` for `gzip` and can send `Content-Encoding: gzip`, including for `LoxAPP3.json`. It also recognizes the WebSocket path `/ws/rfc6455`.

### Changes in the Gen1 web server

The versions below are the first observations in the archive. They do not date changes to unsampled releases.

| First sample | Evidence in this and later samples |
| --- | --- |
| 10.3.11.11 | The `301` redirect to `/admin/index.asp` can format the scheme using `http` or `https`. The first two sampled builds embed `http://` in the redirect. This alone does not establish HTTPS listener support. |
| 10.3.11.21 | The response builder includes `X-Frame-Options: deny`. Header emission can depend on configuration. |
| 11.1.9.3 | The request handler references `description.xml` alongside `upnp.xml`. |
| 13.0.7.26 | `ProcessUploadFile` calls a separate `ProcessUploadFilePartial` routine. This alone does not establish support for resumable transfers. |
| 16.1.11.6 | The configuration serializer adds `HTTPmode` and `FTPmode` alongside the port fields. See [server modes](#server-modes-and-upgrades). |
| 17.1.6.30 | The HTTP error handler has a separate message for a missing web interface. When the browser UI is missing, check the installed web assets as well as the connection. |
| 17.3.12.11 | The request parser sets a flag when it sees `Transfer-Encoding:`. This check alone does not establish support for chunked uploads. The response builder adds `Vary: Origin` and `Access-Control-Expose-Headers: Retry-After`. The latter lets browser code read a returned `Retry-After` header. |

### Server modes and upgrades

The `Version` below belongs to the serialized `Config` object. It is separate from the firmware build number and the web archive version.

| Gen1 firmware | `CreateDefault` version | HTTP and FTP settings |
| --- | ---: | --- |
| 10.0.9.24 – 14.4.9.25 | 18 | `HTTPport` and `FTPport` default to 80 and 21. |
| 15.1.8.5 – 16.0.6.3 | 19 | Same port defaults. No separate `HTTPmode` or `FTPmode` fields found in the serializer. |
| 16.1.11.6 – 17.3.12.11 | 20 | Same port defaults. Fresh settings initialize `HTTPmode` to −1 and `FTPmode` to 0. For a stored version of 19 or earlier the compatibility branch sets `HTTPmode` to −1 and `FTPmode` to 1. |

This explains why two Miniservers on the same release can differ in FTP availability. The Gen1 startup path calls `IsFTPAllowed` before constructing the FTP server. Values −1 and 0 fail that check, while 1 passes. Other controls such as user permissions still apply.

[Config 16.1.11.6 through 17.3.12.11](csv/WebFTPConfig.csv) includes HTTP options for disabled, enabled and enabled with HTTPS redirect, plus FTP options for disabled, enabled and TLS only. These are shared desktop labels. The sampled Gen1 **17.3.12.11** `GetHTTPMode` returns a constant −1. The labels alone cannot establish the numeric mapping or availability of every transport on each generation.

### Webservice authentication by version

[Issue #7](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/7) links to a forum thread but gives no reproducible client operation. A missing resource, failed connection and rejected authentication require separate diagnostics. No failing exchange is available in this archive.

1. Record the Miniserver generation, exact firmware and client release. Verify the configured host, port, HTTP(S) or WebSocket transport, and local or remote context. Confirm that the documented operation applies to that version.
2. Follow the connection discovery and token workflow in [Communicating with the Miniserver 16.0](https://www.loxone.com/wp-content/uploads/datasheets/CommunicatingWithMiniserver.pdf) (connection setup and token sections). Use the server's advertised capabilities, verify certificates on secure transports and check the account's permissions. Record the failing stage separately from the status returned by the requested operation.
3. For older integrations consult the [13.0 guide](https://www.loxone.com/dede/wp-content/uploads/sites/2/2022/06/1300_Communicating-with-the-Miniserver.pdf). The vendor dates JWT introduction to **10.2** and changes to password handling to **10.3**. The **16.0** guide describes a local-connection indicator from **12.1**.

In the [Gen1 survey](csv/Gen1ServiceEvidence.csv), **10.0.9.24** contains `authwithtoken/`. The first sampled `jdev/sys/getjwt` string appears in **10.2.3.26** and remains through **17.3.12.11**. `cfg/api` occurs in all 21 binaries. The contiguous lowercase `cfg/apikey` literal appears only in **17.3.12.11**. Earlier versions may construct paths from separate strings. These are string observations, not live API support tests.

**Triage recommendation for #7.** Close as insufficient information if no reproduction is available. Reopen with the versions, transport, documented operation, expected outcome and sanitized error or status. Omit credentials, keys, tokens, full URLs and request bodies.

### Assigning an iButton to a user

For [#30](https://github.com/sarnau/Inside-The-Loxone-Miniserver/issues/30), use the [vendor's 1-Wire learning procedure](https://www.loxone.com/enen/kb/1-wire-extension/). Select the reader's 1-Wire Extension in Config, start **1-Wire Learn**, present the iButton repeatedly, select the detected item and choose the intended user in Properties. Click **+** and save the program to the Miniserver. Leaving the user unassigned creates a digital input instead.

| User operation | [User Management 16.0, pp. 9–10](https://www.loxone.com/wp-content/uploads/datasheets/UserManagement.pdf) and [17.3, pp. 12–13](https://www.loxone.com/wp-content/uploads/sites/9/2026/11/1703_Usermanagement.pdf) | Gen1 evidence |
| --- | --- | --- |
| Update keycode | `updateuseraccesscode` | Command name present from **10.0.9.24** |
| Pair or remove NFC tag | `addusernfc`, `removeusernfc` | Both names present from **10.2.3.26** |
| Assign 1-Wire iButton | No corresponding public operation found in either edition | User project fields present throughout **10.0.9.24–17.3.12.11** |

**Project storage.** [14 Config resource sets](csv/ConfigIButton.csv) contain the user-assignment and 1-Wire search prompts. Default Gen1 projects from **10.0.9.24, 10.2.3.26, 10.3.11.11, 10.3.11.27, 10.5.3.31, 11.1.9.3 and 14.4.9.25** contain an empty or zero `iBtnArr` attribute on a `User` object. All 21 Gen1 `CControlObjectUser.XmlDataSerialize` routines reference the scalar `iButton` and the array `iBtnArr`. Both array call sites use `XmlItem` through **17.1.7.27**. In **17.3.12.11** they use `XmlSecretItem` at the name loads `0x6FF088` and `0x6FF324`. The scalar read is followed by `AddIButton` at `0x6FEFB4`.

**Offline comparison.** Two disposable copies of the **14.4.9.25** default project differed only by one synthetic scalar attribute on a user. An XML comparison confirmed the single difference. The test supplied the absent and present attribute to each build's numeric `XmlItem` routine in an ARM emulator with modeled allocation and text copying. The table columns `SyntheticAbsent` and `SyntheticPresent` record the outputs for the missing attribute and a dummy value of 3. All 21 returned 0 and 3 respectively. This verifies the attribute reader. The files were edited offline and never deployed. A Config-generated before/after comparison of a populated array and a full save/reload test remain outstanding. Use Config for assignments. Project serialization does not establish a public API.

**Scope of the surveys.** The [Gen1 table](csv/Gen1ServiceEvidence.csv) gives offsets from the start of each binary. Blank offsets mean the named symbol or exact literal was not located. The [19 expanded Gen2 images](csv/Gen2ServiceMarkers.csv) from **10.3.11.21–17.4.12.22** were checked for the listed ASCII and UTF-16LE markers. All counts were zero. The application executable remains unidentified, so these results cannot establish Gen2 service behavior.

## Miniserver FTP-Interface

The Gen1 FTP server uses `FTPport` for the control connection, with TCP 21 as the default. File transfers and directory listings use a separate data connection. Check the [server mode](#server-modes-and-upgrades) and the user's FTP permission separately. All 14 Config resource sets from **10.0.9.24 through 17.3.12.11** describe the group permission in resource 11823. Resource 31541 also describes FTP access from **16.0.6.3** onward.

### Commands and replies by firmware

All 21 Gen1 builds from **10.0.9.24 through 17.3.12.11** dispatch the same **29 distinct command names** in `CFTPserver.ProcessRequest`. The comparisons ignore case. `NOOP` occurs twice in the dispatcher. **17.3.12.11** adds a call to `IsLoginRevokedByTwoStepLogin` during request processing without adding an FTP command.

| Command | Gen1 behavior |
| --- | --- |
| `USER`, `PASS` | Supply the account name and password. The initial server greeting starts with `220 FTP ready`. |
| `QUIT`, `NOOP` | End the session or request a no-op. |
| `SYST` | Returns `215 UNIX Type: L8 emulated`. This describes the FTP presentation. |
| `FEAT` | Advertises only `SIZE` and `UTF8` in a multiline `211` reply. The dispatcher also recognizes commands absent from this list, including `MDTM`. |
| `OPTS`, `REIN` | `ProcessOpts` sets a session flag to 1 without parsing the option text. `ProcessRein` clears that same flag. Both return `200 OK`. The latter handler does not perform a full session reset. |
| `SITE` | Returns `200 OK` directly. The dispatcher does not interpret a site subcommand here. |
| `TYPE` | The first argument character `A` or `a` selects ASCII. Other initial characters select the binary flag. The details of newline conversion remain unverified. |
| `PASV`, `PORT` | Passive mode returns `227 Entering Passive Mode (h1,h2,h3,h4,p1,p2)`. The data port is `256 × p1 + p2`. Active mode accepts the client endpoint and replies `200 Port command successful` on success. |
| `PWD`, `XPWD` | Return the current directory in a quoted `257` reply. |
| `CWD`, `CDUP` | Change directory or move to the parent. |
| `LIST`, `NLST` | Both call `TransferDirectory` with the same arguments. Expect a formatted listing even for `NLST`. The routine formats a type character, fixed `rw-rw-rw-` text, link count, owner and group placeholders, size, month, day, time and name. The successful completion reply is `226`. |
| `MKD`, `XMKD` | Create a directory. |
| `RMD`, `XRMD` | Remove a directory. |
| `SIZE` | Returns `213` followed by the decimal file size. |
| `MDTM` | Returns `213` followed by 14 digits in `YYYYMMDDhhmmss` format. The response contains no time-zone indicator. |
| `RETR`, `STOR` | Retrieve or store a file over the data connection. |
| `RNFR`, `RNTO` | `RNFR` selects the source and returns `350` when ready. `RNTO` supplies the destination and returns `250` after a successful rename. |
| `DELE` | Delete a file. |

The Gen1 dispatcher contains no `AUTH`, `PBSZ` or `PROT` commands for explicit FTP over TLS. The Config label “Enabled - TLS only” does not establish that this dispatcher negotiates TLS. The survey did not test a separate implicit TLS listener.

### Web and FTP evidence

- [Gen1 firmware](csv/WebFTPGen1.csv) lists 21 binary hashes, file offsets for the relevant instructions or function entries, HTTP methods, FTP commands and configuration versions. `OptionMember` is the offset of the shared `OPTS`/`REIN` flag in the FTP object. Blank cells indicate no matching evidence on the inspected path.
- [Config](csv/WebFTPConfig.csv) lists 14 executable hashes, English resource strings by ID and first exact ASCII or UTF-16LE matches. A resource label does not prove that the option is displayed for a given device.
- [The Gen2 survey](csv/WebFTPGen2.csv) lists 19 expanded images from **10.3.11.21 to 17.4.12.22**. All nine exact ASCII and UTF-16LE marker counts were zero. The application executable remains unidentified. Gen2 behavior is unverified.
