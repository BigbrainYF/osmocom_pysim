#!/usr/bin/env python3

import logging as log
import time
from pySim.transport.modem_atcmd import ModemATCommandLink

#log.root.setLevel(log.DEBUG)

tty = "/dev/ttyUSB2"

# Use old code
tt = time.time()
tp = time.process_time()
modem = ModemATCommandLink(tty)
for i in range(10):
    modem.send_at_cmd_old("ATI")
    modem.send_at_cmd_old("AT+CIMI")
print("Old execution time: {:.6f}s (CPU: {:.6f}s)".format(time.time() - tt, time.process_time() - tp))

# Use new code
tt = time.time()
tp = time.process_time()
modem = ModemATCommandLink(tty)
for i in range(10):
    modem.send_at_cmd("ATI")
    modem.send_at_cmd("AT+CIMI")
print("New execution time: {:.6f}s (CPU: {:.6f}s)".format(time.time() - tt, time.process_time() - tp))

# Use new code for long-term command (i.e. network search)
# tt = time.time()
# tp = time.process_time()
# modem.send_at_cmd("AT+COPS=?", timeout=60)
# print("Network search: {:.6f}s (CPU: {:.6f}s)".format(time.time() - tt, time.process_time() - tp))
