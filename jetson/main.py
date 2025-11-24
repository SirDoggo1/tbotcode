import stm32
import controller

import threading
import serial
import time

t1 = threading.Thread(target=stm32.send)
t1.start()

t2 = threading.Thread(target=stm32.receive)
t2.start()

t3 = threading.Thread(target=controller.controller_loop)
t3.start()

try:
    while True:
        time.sleep(1)


finally:    
    stm32.ser.close()
    exit()