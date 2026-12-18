#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Print configuration object sizes from a Miniserver filesystem.

``sys/Sizes.bin`` contains the size in bytes of each configuration object,
measured by initializing the object and checking its memory usage. Index 1,
for example, represents the Document object.

Run from the filesystem root containing ``sys/Sizes.bin``, using the path to
this script:
    python /path/to/Code/loadSizes.py
"""

import struct

f = open('./sys/Sizes.bin', 'rb')
data = f.read()
f.close()

for val in range(0,len(data),4):
    print('#%3d : %d bytes' % (val/4,struct.unpack('<I', data[val:val+4])[0]))
