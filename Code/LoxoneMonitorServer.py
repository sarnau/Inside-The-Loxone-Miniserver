"""Receive Loxone Monitor logs over UDP. Use --proxy for the optional HTTP service."""

import argparse
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from ipaddress import IPv4Address
from pathlib import Path
import re
import socket
import struct
import sys
import threading

HEADER = struct.Struct('<HHBBHHHIIII')
EPOCH = datetime(2009, 1, 1)
strDict = {}


def load_strings(path):
    with path.open(encoding='utf-8-sig') as source:
        for line in source:
            match = re.search(r'<String IDV="([0-9]+)" Text="(.*?)"/>', line)
            if match:
                strDict[int(match[1])] = match[2]


# Optional diagnostic decoders. The UDP logger only displays text events.
cycleDeltaTime = 0
def parsePackageSystem(pkg):
    global cycleDeltaTime
    _,version,CoSw,CSint,Max,Heap,taskDeltaTime,cycleDeltaTime,f1C,Wdog,currentTime,SystemTimerHandlerCounter,CAN_irq_handlerCounter,EMAC_HandlerCounter,Emac_TxP,Emac_TxE,Emac_collisions,Emac_Exhau,Emac_Urun,Emac_RxP,Emac_EOF,Emac_OVR,Emac_BNA,Emac_Sof,Emac_Frag,BusPar_0,BusPar_1,BusPar_ErrorCount,BusPar_RXOverflow_Counter,LinkErrorsTX,LinkErrorsRX,numberOfTasks,f7C,f80 = struct.unpack('<HH32I', pkg[28:28+33*4])
    if version != 3:
        print('Unknown version #%d' % version)
    else:
        print('-' * 30)
        print('CPU  stats: Usage %3.1f%%' % (100-taskDeltaTime*100.0/cycleDeltaTime if cycleDeltaTime else 0), end=' ')
        print('Heap %dkB' % ((Heap+511)/1024), end=' ')
        print('Max %dkB' % ((Max+511)/1024), end=' ')
        print('Wdog %08x' % Wdog, end=' ')
        print('CoSw %d' % CoSw, end=' ')
        print('CSint %d' % CSint, end=' ')
        print('Time %d' % currentTime) # since boot in ms
        print('LAN  stats: TxP %d / TxE/c %d/%d / Exhau/Urun %d/%d / RxP %d / EOF/Ovrun %d/%d / NoBuf/Sof %d/%d / Frag %d' % (Emac_TxP,Emac_TxE,Emac_collisions,Emac_Exhau,Emac_Urun,Emac_RxP,Emac_EOF,Emac_OVR,Emac_BNA,Emac_Sof,Emac_Frag))
        print('Link stats: Sent %d / Rcv %d / Err/OvE %d/%d' % (BusPar_0,BusPar_1,BusPar_ErrorCount,BusPar_RXOverflow_Counter), end=' ')
        print('TEC %d / REC %d' % (LinkErrorsTX,LinkErrorsRX), end=' ')
        print('Ticks %d' % SystemTimerHandlerCounter, end=' ')
        print('Lnk %d' % CAN_irq_handlerCounter, end=' ')
        print('EMAC %d' % EMAC_HandlerCounter)
        #print('Other     : Tasks #%d' % numberOfTasks)
        # Missing:
        # Usage: ?/3385/318
        print(taskDeltaTime,cycleDeltaTime,f1C,f7C,f80)
def parsePackageHardware(pkg):
    header,version = struct.unpack('<HH', pkg[28:32])
    if version != 2:
        print('Unknown version #%d' % version)
        return
    #print(binascii.hexlify(pkg), end='  ')
    digitalIn,relays = struct.unpack('<HH', pkg[32:32+4])
    analog1In,analog1Out = struct.unpack('<HH', pkg[32+0x80*1:32+0x80*1+4])
    analog2In,analog2Out = struct.unpack('<HH', pkg[32+0x80*2:32+0x80*2+4])
    analog3In,analog3Out = struct.unpack('<HH', pkg[32+0x80*3:32+0x80*3+4])
    analog4In,analog4Out = struct.unpack('<HH', pkg[32+0x80*4:32+0x80*4+4])
    print("Digital In %04x, Relays %04x" % (digitalIn,relays), end=' ')
    print("Analog In %6.3fV,%6.3fV,%6.3fV,%6.3fV" % (analog1In*10.0/4095,analog2In*10.0/4095,analog3In*10.0/4095,analog4In*10.0/4095), end=' ')
    print("Analog Out %6.3fV,%6.3fV,%6.3fV,%6.3fV" % (analog1Out*10.0/4095,analog2Out*10.0/4095,analog3Out*10.0/4095,analog4Out*10.0/4095))
    pass
def parsePackageTasks(pkg,strType):
    global cycleDeltaTime
    print()
    for offset in range(28,len(pkg),40):
        contextSwitches,stackSize,usedStackSize,stackRelated,timeoutCounter,state,priorityState,taskRunningStatus,_,taskID,eventID,strType,strValue,taskDeltaTime,mem,numberMem = struct.unpack('<IHHIIBBBBHHHHIII', pkg[offset:offset+40])
        thread = 'Thread%d' % taskID
        if 560 <= taskID <= 567 and 560 in strDict:
            thread = strDict[560] % (taskID - 560)
        elif taskID in strDict:
            thread = strDict[taskID]
            if '%' in thread:
                thread = thread % 0
        if cycleDeltaTime == 0:
            cpuLoad = 0
        else:
            cpuLoad = taskDeltaTime*100.0/cycleDeltaTime
        timeoutStr = 'endless'
        if timeoutCounter != 0xFFFFFFFF:
            timeoutStr = '%d' % timeoutCounter
        stateStr = '%d' % state
        if state == 0:
            stateStr = 'Running'
        elif state == 4:
            stateStr = 'Ready'
        elif state & 2:
            stateStr = 'Wait'
            if strType in strDict:
                str = strDict[strType]
                if '%' in str:
                    str = str % strValue
                stateStr += ' ' + str
        print('%10s %5.2f %8s %5d/%-5d %10d %d %-16s %d %d' % (thread, cpuLoad, timeoutStr, usedStackSize*4,stackSize*4, contextSwitches, priorityState,stateStr, mem,numberMem))
    pass

class FrameError(ValueError):
    """The frame boundary is known but its payload cannot be decoded."""


def parsePackageLogging(pkg, strType, parameterCount):
    offset = HEADER.size

    def take(size):
        nonlocal offset
        if size > len(pkg) - offset:
            raise FrameError(f'truncated parameter at byte {offset}')
        offset += size
        return pkg[offset-size:offset]

    values = []
    for _ in range(parameterCount):
        kind = take(1)[0]
        if kind == 1:
            end = pkg.find(b'\0', offset)
            if end < 0:
                raise FrameError('unterminated string')
            raw = take(end - offset + 1)[:-1]
            try:
                value = raw.decode('utf-8')
            except UnicodeDecodeError:
                value = raw.decode('latin-1')
        elif kind == 2:
            length = int.from_bytes(take(2), 'little')
            value = take(length).hex()
        elif kind == 3:
            value = int.from_bytes(take(4), 'little')
        elif kind == 4:
            value = str(IPv4Address(take(4)))
        elif kind == 5:
            value = ':'.join(f'{octet:02X}' for octet in take(6))
        elif kind == 6:
            ack, flags = struct.unpack('<IB', take(5))
            value = f'{ack} {flags:02x}'
        else:
            raise FrameError(f'unknown parameter type 0x{kind:02X}')
        values.append(value)

    template = strDict.get(strType)
    if template is None:
        return ' '.join(map(str, values)) or f'Event {strType}'
    count = template.replace('%%', '').count('%')
    try:
        text = template % tuple(values[:count])
    except (ValueError, TypeError, OverflowError):
        return f'Event {strType} {values!r}'
    return ' '.join([text] + [str(v) for v in values[count:]])


def parsePackageContent(pkg):
    _, _, _, count, event, _, millis, seconds, *_ = HEADER.unpack_from(pkg)
    if event >= 0xFFF0:
        return
    message = parsePackageLogging(pkg, event, count)
    timestamp = EPOCH + timedelta(seconds=seconds, milliseconds=millis)
    print(timestamp.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3], message, flush=True)


def parsePackage(data, warn=None):
    """Consume one frame. Drop the remainder if the next boundary is unknown."""
    if warn is None:
        warn = lambda reason: print('Monitor:', reason, file=sys.stderr)
    if data.startswith(b'\x1f\x1f'):
        return data[2:]
    if len(data) < 4 or not data.startswith(b'\x1f\xfa'):
        warn('invalid or incomplete header')
        return b''
    size = int.from_bytes(data[2:4], 'little')
    if size < HEADER.size or size > len(data):
        warn(f'invalid frame size {size} with {len(data)} bytes available')
        return b''
    pkg = data[:size]
    checksum = 0
    for octet in pkg[5:]:
        checksum ^= octet
    if checksum != pkg[4]:
        warn('checksum mismatch')
    else:
        try:
            parsePackageContent(pkg)
        except FrameError as error:
            warn(str(error))
    return data[size:]


def parse_datagram(data):
    # Limit diagnostics to the first rejected frame in each datagram.
    reported = False

    def warn(reason):
        nonlocal reported
        if not reported:
            print('Monitor:', reason, file=sys.stderr)
            reported = True

    while data:
        data = parsePackage(data, warn)


class Proxy(BaseHTTPRequestHandler):
    def log_request(self, *args):
        # The request URL contains the device serial number.
        pass

    def do_GET(self):
        if self.path.startswith('/?'):
            self.send_response(200, 'OK')
            self.send_header('Content-type', 'application/xml')
            self.end_headers()
            self.wfile.write(bytes('''<?xml version="1.0"?>
<Log Version="10" LogKeep="true" NoIPchange="false">
  <LogMode>on</LogMode>
  <LogDest>/dev/udp/%s/%d</LogDest>
  <LogLevelCommon>moreinfo</LogLevelCommon>
  <LogLevelSPS>moreinfo</LogLevelSPS>
  <LogLevelProtocol>moreinfo</LogLevelProtocol>
  <LogLevelBus>moreinfo</LogLevelBus>
  <LogLevelFilesystem>moreinfo</LogLevelFilesystem>
  <LogLevelNet>moreinfo</LogLevelNet>
</Log>''' % self.server.destination, 'UTF-8'))
        else:
            self.send_response(404)
            self.end_headers()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bind', type=IPv4Address, default='127.0.0.1',
                        help='local logger IPv4 address (default 127.0.0.1)')
    parser.add_argument('--port', type=int, default=7777, help='UDP port')
    parser.add_argument('--proxy', action='store_true', help='also run the HTTP proxy')
    parser.add_argument('--http-port', type=int, default=80)
    parser.add_argument('--strings', type=Path, help='optional English ENG.xml file')
    args = parser.parse_args(argv)
    if not (1 <= args.port <= 65535 and 1 <= args.http_port <= 65535):
        parser.error('ports must be in the range 1 through 65535')
    if args.proxy and args.bind.is_unspecified:
        parser.error('the proxy needs a specific local IPv4 address')
    path = args.strings or Path('sys/sys_ENG/ENG.xml')
    if args.strings or path.is_file():
        try:
            load_strings(path)
        except (OSError, UnicodeError) as exc:
            parser.error(str(exc))
    address = str(args.bind)
    server = None
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            sock.bind((address, args.port))
        except OSError as exc:
            parser.error(f'cannot bind UDP {address}:{args.port} ({exc})')
        if args.proxy:
            try:
                server = HTTPServer((address, args.http_port), Proxy)
            except OSError as exc:
                print(f'HTTP proxy unavailable on {address}:{args.http_port} ({exc}). '
                      'Continuing with UDP only.', file=sys.stderr)
            else:
                server.destination = sock.getsockname()
                threading.Thread(target=server.serve_forever, daemon=True).start()
                print(f'HTTP proxy on {address}:{args.http_port}')
        try:
            print(f'Listening on UDP {address}:{args.port}', flush=True)
            while True:
                parse_datagram(sock.recvfrom(65535)[0])
        except KeyboardInterrupt:
            return 0
        finally:
            if server:
                server.shutdown()
                server.server_close()


if __name__ == '__main__':
    sys.exit(main())
