#!/usr/bin/python3
# -*- coding: utf-8 -*-
# 开始编码格式和运行环境选择

import os
from queue import Queue
from serial.tools import list_ports
from threading import Lock, Thread
from multiprocessing import Process 
import serial
import time
import struct
import io
import numpy as np
import sys
# 添加上两层目录
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
# 添加上本地目录
sys.path.append(os.path.abspath(os.path.dirname(__file__))) 
# mc601
from controller1 import *
# mc602
from controller2 import *

# 获取devid
ctl_id = serial_wrap.dev_id
# 导入自定义log模块
# print(e)
try:
    from log_info import logger
except Exception as e:
    import logging
    logger = logging.getLogger("this")
    logger.addHandler(logging.StreamHandler())
    logger.setLevel(logging.DEBUG)
    logger.info("set this logger")

class NoneDev:
    def __init__(self) -> None:
        pass
    
    def not_support(self):
        logger.info("dev not support")
        while True:
            time.sleep(1)
    
    def read(self, *args, **kwargs):
        self.not_support()

    def get_stick(self, *args, **kwargs):
        self.not_support()

    def set_light(self, *args, **kwargs):
        self.not_support()

    def set_angle(self, *args, **kwargs):
        self.not_support()
    
    def show(self, *args, **kwargs):
        self.not_support()

    def reset(self, *args, **kwargs):
        self.not_support()

    def set_speed(self, *args, **kwargs):
        self.not_support()

    def rings(self, *args, **kwargs):
        self.not_support()

    def set_number(self, *args, **kwargs):
        self.not_support()

    def set_speed(self, *args, **kwargs):
        self.not_support()


class Beep():
    def __init__(self) -> None:
        self.beep1 = Buzzer_1() 
        self.beep2 = Beep_2()

    def rings(self):
        funcs = [self.beep1.rings, self.beep2.rings]
        funcs[ctl_id]()

    def rings_2(self, freq=200, time=0.25):
        self.beep2.rings(freq=freq, time=time)


class Motor():
    def __init__(self, port_id=None, id=1, reverse=1) -> None:
        self.motor_1 = Motor_1(driver_id=id, port=port_id)
        self.motor_2 = Motor_2(port_id=port_id)
        self.reverse = reverse
    
    def set_dir(self, reverse):
        self.reverse = reverse
    
    def set_speed(self, speed):
        speed = speed * self.reverse
        fucs = [self.motor_1.rotate, self.motor_2.set_speed]
        fucs[ctl_id](speed)
    
class AnalogInput():
    def __init__(self, port_id=None) -> None:
        self.sensor_1 = AnalogInput_1(port_id)
        self.sensor_2 = AnalogInput_2(port_id)
    
    def read(self):
        funcs = [self.sensor_1.read, self.sensor_2.read]
        # 模拟量的结果转为浮点数单位 m
        return float(funcs[ctl_id]())/1000

# 红外传感器
class Infrared():
    def __init__(self, port_id=None) -> None:
        self.infrared_1 = Infrared_1(port_id)
        self.infrared_2 = Infrared_2(port_id)
    
    def read(self):
        funcs = [self.infrared_1.read, self.infrared_2.read]
        return funcs[ctl_id]()

class NixieTube():
    def __init__(self, port_id=None) -> None:
        self.nixie_tube_1 = NixieTube_1(port_id)
        self.nixie_tube_2 = NixieTube_2(port_id)
        
    def set_number(self, number):
        funcs = [self.nixie_tube_1.set_number, self.nixie_tube_2.set_number]
        return funcs[ctl_id](number)
    
class BluetoothPad():
    def __init__(self) -> None:
        # 调用父对象初始化
        self.blue_pad_1 = NoneDev()
        self.blue_pad_2 = BluetoothPad_2()

    def read(self):
        funcs = [self.blue_pad_1.get_stick, self.blue_pad_2.get_stick]
        return funcs[ctl_id]()

class SensorTof():
    def __init__(self, port_id=None) -> None:
        self.tof_1 = NoneDev()
        self.tof_2 = SensorTof_2(port_id=port_id)

    def read(self):
        funcs = [self.tof_1.read, self.tof_2.read]
        return funcs[ctl_id]()

class BoardKey():
    def __init__(self) -> None:
        self.board_key_1 = NoneDev()
        self.board_key_2 = BoardKey_2()
    
    def read(self):
        funcs = [self.board_key_1.read(), self.board_key_2.read]
        return funcs[ctl_id]()

class LedLight():
    def __init__(self, port_id=None) -> None:
        self.led = [LedLight_1(port_id), LedLight_2(port_id)]
    
    def set_light(self, led_id, r, g, b):
        return self.led[ctl_id].set_light(led_id, r, g, b)

class Key4Btn():
    def __init__(self, port_id=None) -> None:
        self.key4btn_1 = ButtonAll_1(port_id)
        self.key4btn_2 = Key4Btn_2(port_id)
        # self.key4btn = [ButtonAll_1(port_id), Key4Btn_2(port_id)]

    def read(self):
        funcs = [self.key4btn_1.get_btn, self.key4btn_2.get_btn]
        return funcs[ctl_id]()

class Motor4():
    def __init__(self) -> None:
        self.motor4_1 = Motor4_1()
        self.motor4_2 = Motor4_2()
    
    def set_speed(self, speeds):
        funcs = [self.motor4_1.set_speed, self.motor4_2.set_speed]
        return funcs[ctl_id](speeds)

class EncoderMotor():
    def __init__(self, port_id) -> None:
        self.encoder_1 = NoneDev()
        self.encoder_2 = EncoderMotor_2(port_id)
    
    def get_encoder(self):
        funcs = [self.encoder_1.read, self.encoder_2.get]
        return funcs[ctl_id]()
    
    def reset(self):
        funcs = [self.encoder_1.reset, self.encoder_2.reset]
        return funcs[ctl_id]()
    
class EncoderMotors():
    def __init__(self) -> None:
        # 控制器mc601没有编码器，软件模拟，只是用来兼容，不能闭环控制使用
        self.encoders_1 = encoder4_sim_ctl1
        self.encoders_2 = EncoderMotors_2()

    def get_encoder(self):
        funcs = [self.encoders_1.get, self.encoders_2.get]
        return funcs[ctl_id]()

    def reset(self):
        funcs = [self.encoders_1.reset, self.encoders_2.reset]
        return funcs[ctl_id]()

class ServoPwm():
    def __init__(self, port_id=None, mode=None) -> None:
        self.servo_1 = ServoPwm_1(port_id)
        self.servo_2 = ServoPwm_2(port_id)

    def set_angle(self, angle, speed=100):
        funcs = [self.servo_1.set_angle, self.servo_2.set_angle]
        return funcs[ctl_id](angle, speed)

class ServoBus():
    def __init__(self,port_id=None) -> None:
        self.servo_bus_1 = ServoBus_1(port_id)
        self.servo_bus_2 = ServoBus_2(port_id)

    def set_angle(self, angle, speed=100):
        funcs = [self.servo_bus_1.set_angle, self.servo_bus_2.set_angle]
        return funcs[ctl_id](angle, speed)

    def set_speed(self, speed):
        funcs = [self.servo_bus_1.set_speed, self.servo_bus_2.set_speed]
        return funcs[ctl_id](speed)


class ScreenShow():
    def __init__(self) -> None:
        self.screen_1 = NoneDev()
        self.screen_2 = ScreenShow_2()
        self.screen = [NoneDev(), ScreenShow_2()]
    
    def show(self, args):
        return self.screen[ctl_id].show(args)
    

class Battry():
    def __init__(self) -> None:
        self.battry = [NoneDev(), Battry_2()]
    
    def read(self):
        return self.battry[ctl_id].read()

def beep_test():
    beep = Beep()
    for i in range(10):
        beep.rings()
        time.sleep(1)

def motor_test():
    motor = Motor(2)
    for i in range(10):
        motor.set_speed(40)
        time.sleep(1)
        motor.set_speed(0)
        time.sleep(1)

def motor4_test():
    motors = Motor4()
    for i in range(10):
        motors.set_speed([40, 40, 40, 40])
        time.sleep(1)
        motors.set_speed([0, 0, 0, 0])
        time.sleep(1)
        motors.set_speed([-40, -40, -40, -40])
        time.sleep(1)
        motors.set_speed([0, 0, 0, 0])
        time.sleep(1)

def battary_test():
    battary = Battry()
    while True:
        print(battary.read())
        time.sleep(1)

def encoder_test():
    encoder = EncoderMotor(1)
    while(1):
        print(encoder.get_encoder())
        time.sleep(1)

def encoders_test():
    encoders = EncoderMotors()
    while(1):
        vals = encoders.get_encoder()
        print(vals)
        time.sleep(1)

def sensor_infred_test():
    sensor1 = AnalogInput(1)
    while(1):
        print(sensor1.read())
        time.sleep(1)

def sensor_tof_test():
    tof = SensorTof(2)
    while(1):
        print(tof.read())
        time.sleep(1)

def board_key_test():
    key = BoardKey()
    while True:
        res = key.read()
        print(res)
        time.sleep(0.1)

def show_test():
    show = ScreenShow()
    show.show("my_test\n\nok")

def servo_bus_test():
    servo_bus = ServoBus(2)
    while(1):
        servo_bus.set_angle(80, 80)
        time.sleep(1)
        servo_bus.set_angle(0, 80)
        time.sleep(1)

def servo_speed_test():
    servo_bus = ServoBus(2)
    while(1):
        servo_bus.set_speed(50)
        time.sleep(1)
        servo_bus.set_speed(0)
        time.sleep(1)
        servo_bus.set_speed(-50)
        time.sleep(1)
        servo_bus.set_speed(0)
        time.sleep(1)

def servo_pwm_test():
    servo_pwm = ServoPwm(2)
    while(1):
        servo_pwm.set_angle(70, 50)
        time.sleep(1)
        servo_pwm.set_angle(50, 50)
        time.sleep(1)

def key_test():
    flag = False
    key = Key4Btn(1)
    show = NixieTube(3)
    last_time = time.time()
    index = 1
    index_all = 10
    while True:
        val_key = key.read()
        now = time.time()
        try:
            fps = (1 / (now - last_time))
        except ZeroDivisionError:
            fps = 100
        last_time = now
        # print("fps:", fps)
        if val_key != 0:
            logger.info("key:{}".format(val_key))
        if val_key == 2:
            index = (index + 1) % index_all
            show.set_number(index)
        elif val_key == 4:
            index = (index - 1 + index_all) % index_all
            show.set_number(index)

def light_test():
    led = LedLight(6)
    while(1):
        led.set_light(1, 255, 0, 0)
        time.sleep(1)
        led.set_light(1, 0, 255, 0)
        time.sleep(1)
        led.set_light(1, 0, 0, 255)
        time.sleep(1)
        led.set_light(1, 0, 0, 0)
        time.sleep(1)

def nixie_test():
    nixie = NixieTube(3)
    while(1):
        nixie.set_number(1234)
        time.sleep(1)
        nixie.set_number(0)
        time.sleep(1)

if __name__ == "__main__":
    pass
    # serial_wrap.ping_port()
    # beep_test()
    # motor_test()
    # motor4_test()
    # encoder_test()
    # encoders_test()
    # sensor_analog_input()
    # sensor_tof_test()
    # board_key_test()
    # key_test()
    # show_test()
    # key_test()
    # servo_bus_test()
    # servo_speed_test()
    # battary_test()
    light_test()
    # nixie_test()
    # servo_pwm_test()

