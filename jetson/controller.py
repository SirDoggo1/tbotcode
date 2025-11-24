import usb.core
import usb.util
from dataclasses import dataclass
import threading
#todo: make a deadzone if i really need it


def drive_curve(val):

    norm = (val / 127.5) - 1    
    curved = norm ** 3    
    return curved * 100

# Example usage:
for v in [0, 64, 127, 191, 255]:
    print(v, drive_curve(v))

@dataclass
class ControllerState:
    leftx: float = 0.0
    lefty: float = 0.0
    rightx: float = 0.0
    righty: float = 0.0
    lb: bool = False
    rb: bool = False
    lt: bool = False
    rt: bool = False
    y: bool = False
    b: bool = False
    a: bool = False
    x: bool = False
    dpadup: bool = False
    dpadright: bool = False
    dpaddown: bool = False
    dpadleft: bool = False


state = ControllerState()


def parse_controller_data(data) -> ControllerState:
    #check if the mode is right
    if data[7] != 116:
        if data[7] == 84 or data[7] == 92: raise Exception("stop using it as a vibrator you freak")
        else: raise Exception("hint: press the mode button dumbass")
        return

    leftx = (data[1]/127.5-1)*100
    rightx = (data[3]/127.5-1)*100
    lefty = drive_curve(data[2])
    righty = drive_curve(data[4])

    lb = bool(data[6] & 1)
    rb = bool(data[6] & 2)
    lt = bool(data[6] & 4)
    rt = bool(data[6] & 8)

    d5=data[5]

    if d5 >= 128: y = True; d5 -= 128 
    else: y = False
    if d5 >= 64: b = True; d5 -= 64 
    else: b = False
    if d5 >= 32: a = True; d5 -= 32 
    else: a = False
    if d5 >= 16: x = True; d5 -= 16 
    else: x = False

    if d5 == 0: dpadup = True; dpadright = False; dpaddown = False; dpadleft = False
    if d5 == 1: dpadup = True; dpadright = True; dpaddown = False; dpadleft = False
    if d5 == 2: dpadup = False; dpadright = True; dpaddown = False; dpadleft = False
    if d5 == 3: dpadup = False; dpadright = True; dpaddown = True; dpadleft = False
    if d5 == 4: dpadup = False; dpadright = False; dpaddown = True; dpadleft = False
    if d5 == 5: dpadup = False; dpadright = False; dpaddown = True; dpadleft = True
    if d5 == 6: dpadup = False; dpadright = False; dpaddown = False; dpadleft = True
    if d5 == 7: dpadup = True; dpadright = False; dpaddown = False; dpadleft = True
    if d5 == 8: dpadup = False; dpadright = False; dpaddown = False; dpadleft = False


    if abs(leftx) < 1: leftx = 0
    if abs(lefty) < 1: lefty = 0
    if abs(rightx) < 1: rightx = 0
    if abs(righty) < 1: righty = 0



    return ControllerState(leftx, lefty*-1, rightx, righty*-1, lb, rb, lt, rt, y, b, a, x, dpadup, dpadright, dpaddown, dpadleft)

dev = usb.core.find(idVendor=0x046d, idProduct=0xc219)
if dev is None:
    raise ValueError("controller not found")
print(f"controller on bus {dev.bus} device {dev.address}")

cfg = dev.get_active_configuration()
intf = cfg[(0, 0)]

if dev.is_kernel_driver_active(intf.bInterfaceNumber):
    dev.detach_kernel_driver(intf.bInterfaceNumber)

endpoint = None
for ep in intf.endpoints():
    if usb.util.endpoint_direction(ep.bEndpointAddress) == usb.util.ENDPOINT_IN:
        endpoint = ep
        break

if endpoint is None:
    raise ValueError("no input endpoint found")

lock = threading.Lock()

def controller_loop():
    while True:
        try:
            data = dev.read(endpoint.bEndpointAddress, endpoint.wMaxPacketSize, timeout=10)
            s = parse_controller_data(data)
            with lock:
                global state
                state = s
        except usb.core.USBError as e:
            if e.errno == 110:  
                continue
            else:
                raise