#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Retrieve and print the Miniserver's decoded ``/sys/Secret.txt`` value.

Set the Miniserver IP and credentials below, then run:
    python Code/loadLoxoneSecret.py

The printed value is sensitive; do not share or commit it.
"""

import struct
import ftplib
import sys
import binascii

loxoneMiniServerIP = '192.168.178.200'  # IP address of the Loxone Miniserver
adminUsername = '<<ADMIN USER>>'
adminPassword = '<<ADMIN PASSWORD>>'

ftp = ftplib.FTP(loxoneMiniServerIP)
ftp.login(adminUsername, adminPassword)

data = []
def handle_binary(more_data):
    data.append(more_data)

ftp.retrbinary("RETR /sys/Secret.txt", callback=handle_binary)
print(binascii.a2b_base64(data[0]))

ftp.quit()
