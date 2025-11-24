import serial.tools.list_ports

import serial
import struct
import time
import controller



def find_stlink():
    ports = serial.tools.list_ports.comports()
    for p in ports:
        print(p.description)
        if "STLink" in p.description:
            return p.device
    return None


ser_port = find_stlink()
if ser_port is None:
    print("ST-LINK not found!")
else:
    ser = serial.Serial(ser_port, 115200)


def send_packet(x: float, y: float, theta:float, left:float, right:float, slide:float, door:bool, intakeOn:bool, intakeReverse:bool):
    packet = bytearray()
    packet.append(0xAA)
    packet.append(0x01) 

    packet += struct.pack('<f', x)
    packet += struct.pack('<f', y)
    packet += struct.pack('<f', theta)
    packet += struct.pack('<f', left)
    packet += struct.pack('<f', right)
    packet += struct.pack('<f', slide)

    packet += struct.pack('<b', door)
    packet += struct.pack('<b', intakeOn)
    packet += struct.pack('<b', intakeReverse)

    checksum = sum(packet[2:]) & 0xFF
    packet.append(checksum)
    ser.write(packet)
    print("sent packet:", packet)

def read_packet():
    while True:
        if ser.in_waiting < 15:  
            return None

        start = ser.read(1)
        if start[0] != 0xAA:
            continue 

        packet_type = ser.read(1)[0]
        if packet_type != 0x02:
            print("Bad packet type")
            continue
        print(ser.in_waiting)
        if ser.in_waiting < 12 + 1:
            
            print("Not enough data")
            continue

        payload = ser.read(12)
        checksum = ser.read(1)[0]

        if (sum(payload) & 0xFF) != checksum:
            print("Checksum error")
            continue 

        x, y, theta = struct.unpack('<fff', payload)
        return x, y, theta


def send():
    while True:
        try:
            send_packet(0, 0, controller.state.lefty+80, 0, 0, 0, True, False, False)
    
        except Exception as e:
            print("Error:", e)

        # time.sleep(1)
        # try:
        #     send_packet (0, 0, 0, 0, 0, 0, False, True, False)
        # except Exception as e:
        #     print("Error:", e)
        # time.sleep(1)

def receive():
    while True:
        try:
            res = read_packet()
            # print(res)
            if res:
                print("Got packet :", res)
        except Exception as e:
            print("Error:", e)
        time.sleep(0.01)