import serial.tools.list_ports

import serial
import struct
import time



def find_controller():
    ports = serial.tools.list_ports.comports()
    for p in ports:
        print(p.description)
        if "F710" in p.description:
            return p.device
    return None

ser_port = find_controller()
if ser_port is None:
    print("Controller not found!")
else:
    print("contr")
    
