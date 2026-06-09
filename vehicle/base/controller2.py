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
# from pydownload import Scratch_Download_MC602P
from serial_wrap import serial_wrap, SerialBytes

serial_mc602 = serial_wrap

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


class StructData():
    def __init__(self, format=None) -> None:
        if format is None:
            format=''
        self.format = '<b'+ format
        self.size = struct.calcsize(self.format)
        self.len = len(self.format)-1
        
    def set_fortmat(self, format):
        self.format = '<b'+ format
        self.size = struct.calcsize(self.format)
        self.len = len(self.format)-1
        
    def __sizeof__(self) -> int:
        return self.size
    
    def unpack_data(self, data, index_start):
        try:
            s = index_start
            e = index_start + self.size
            
            # print(data[s:e])
            re_list = list(struct.unpack(self.format, data[s:e]))
        except Exception as e:
            pass
            return []
        return re_list

    def pack_data(self, data):
        bytes_t = struct.pack(self.format, *data)
        return bytes_t

    # 定义len函数的定义
    def __len__(self):
        return self.len



class DevInterface:
    def __init__(self, dev_id = None, port_id=None, mode=None) -> None:
        
        self.ser = serial_mc602
        # self.data_structs = []
        # self.data_structs.append(StructData())
        self.data_struct = StructData()
        self.dev_id = dev_id
        self.mode = mode
        self.port_id = port_id
        self.time_out = 0.2
        self.last_data = None
        self.data = None
        self.s = 1
        
    def set_ser(self, ser):
        self.ser = ser

    def set_time_out(self, time_out):
        self.time_out = time_out

    def set_port(self, port_id):
        self.port_id = port_id

    def get_data(self):
        start_time = time.time()
        while True:
            if time.time() - start_time > self.time_out:
                return None
            if self.data is not None:
                self.last_data = self.data
                self.data = None
                return self.last_data

    
    def get_bytes(self, *args, mode=None, port_id=None):
        
        data = []
        # print(args)
        data.append(self.dev_id)
        self.s = 3

        if mode is not None:
            data.append(mode)
        elif self.mode is not None:
            data.append(self.mode)
        else:
            self.s -= 1
            data.append(0)
        # print(data)
        if port_id is not None:
            data.append(port_id)
        elif self.port_id is not None:
            data.append(self.port_id)
        else:
            self.s -= 1
        d_len = len(self.data_struct) - len(data)
        args_list= list(args)
        # print(d_len)
        # print(args_list)
        # 根据情况去除参数或者补齐参数
        while True:
            if len(args_list) > d_len:
                args_list.pop(0)
            elif len(args_list) < d_len:
                args_list.append(0)
            else:
                break
        data = data + args_list
        # print(data)
        return self.data_struct.pack_data(data)
    
    @staticmethod
    def get_bytes_frame(bytes_tmp):
        bytes_len = (len(bytes_tmp) + 4).to_bytes(1, 'big')
        return b'\x77\x68' + bytes_len + bytes_tmp + b'\x0a'
    
    def get_result(self, bytes_all, index):
        self.data = self.data_struct.unpack_data(bytes_all, index)[self.s:]
        # print(self.data)
        if len(self.data) == 1:
            self.data = self.data[0]
        return self.data
    
    def send_get(self, bytes_tmp):
        bytes_tx = self.get_bytes_frame(bytes_tmp)
        # print(bytes_tx.hex())
        # self.ser.write(bytes_tx)
        ret, bytes_rx = self.ser.get_answer(bytes_tx, self.time_out)
        if ret:
            # print(bytes_rx.hex())
            self.last_data = self.get_result(bytes_rx, 3)
            return self.last_data
        return self.last_data
    
    def act_mode(self, *args, mode=None, port_id=None):
        data_bytes = self.get_bytes(*args, mode=mode, port_id=port_id)
        return self.send_get(data_bytes)
    
    def reset(self, port_id=None):
        data_bytes = self.get_bytes(mode=3,port_id=port_id)
        return self.send_get(data_bytes)
    
    def start(self, port_id=None):
        data_bytes = self.get_bytes(mode=4,port_id=port_id)
        return self.send_get(data_bytes)
    
    def stop(self, port_id=None):
        data_bytes = self.get_bytes(mode=5,port_id=port_id)
        return self.send_get(data_bytes)
    
    def set(self, *args, port_id=None):
        data_bytes = self.get_bytes(*args, mode=2, port_id=port_id)
        # print(data_bytes.hex())
        return self.send_get(data_bytes)
    
    def get(self, *args, mode=None, port_id=None):
        data_bytes = self.get_bytes(*args, mode=1, port_id=port_id)
        return self.send_get(data_bytes)
    
    def read(self, port_id=None):
        data_bytes = self.get_bytes(port_id=port_id)
        # print(data_bytes)
        return self.send_get(data_bytes)
    
    def act_default(self, *args, port_id=None):
        data_bytes = self.get_bytes(*args, port_id=port_id)
        return data_bytes

class DevListWrap:
    def __init__(self, dev_list=None) -> None:
        if dev_list is None:
            self.dev_list = []
        else:
            self.dev_list = dev_list

    def append(self, dev):
        self.dev_list.append(dev)

    def send_all(self, args):
        bytes_all = b''
        for i in range(len(self.dev_list)):

            bytes_all += self.dev_list[i].act_default(args[i])

        bytes = DevInterface.get_bytes_frame(bytes_all)
        ret, res = serial_mc602.get_answer(bytes)
        data_ret = []
        if ret:
            index = 3
            for i in range(len(self.dev_list)):
                data = self.dev_list[i].get_result(res, index)
                index += self.dev_list[i].data_struct.size
                data_ret.append(data)

        return data_ret


    def __getattr__(self, name):
        return getattr(self.dev_list, name)
    
class Beep_2(DevInterface):
    def __init__(self) -> None:
        super().__init__(dev_id=10)
        self.data_struct.set_fortmat('BBB')
    
    def rings(self, freq=200, time=0.2):
        # 音调x2 时间1/8 * 20
        return self.set(int(freq/2), int(time*64))
    
class Motor_2(DevInterface):
    def __init__(self, port_id=None, reverse=1) -> None:
        super().__init__(2, port_id=port_id)
        self.data_struct.set_fortmat('bbb')
        self.reverse = reverse
    
    def set_dir(self, reverse):
        self.reverse = reverse
        
    def set_speed(self, *args):
        args = list(args)
        if len(args) == len(self.data_struct):
            args[1] = args[1] * self.reverse
        else:
            args[0] = args[0] * self.reverse
        return self.set(*args)
    
    def act_default(self, *args, port_id=None):
        return super().act_default(*args, port_id=port_id)
    
class AnalogInput_2(DevInterface):
    def __init__(self, port_id=None) -> None:
        super().__init__(dev_id=7, mode=0, port_id=port_id)
        self.data_struct = StructData('bbH')

# 红外传感器
class Infrared_2(DevInterface):
    def __init__(self, port_id=None) -> None:
        super().__init__(dev_id=7, mode=1, port_id=port_id)
        self.data_struct = StructData('bbH')

class TestBytes(DevInterface):
    def __init__(self, ser_obj=None) -> None:
        super().__init__(ser_obj)
        self.bytes = SerialBytes(1)
        self.data_struct = StructData(5, '<b')


class BluetoothPad_2(DevInterface):
    def __init__(self) -> None:
        # 调用父对象初始化
        super().__init__(dev_id=9)
        self.data_struct = StructData('BBBBi')

        self.throsheld_mid = [97, 97, 97, 97, 0]
        self.stick_min = 40
        self.stick_max = 160
        self.divisor_min = [42, 42, 42, 42]
        self.divisor_max = [56, 56, 56, 56]
        
        self.margin = 6

    def calibrate(self):
        info_tmp = self.read()

        # print(info_tmp)
        for i in range(4):
            if abs(info_tmp[i] - self.throsheld_mid[i]) < 10:
                self.throsheld_mid[i] = info_tmp[i]
        # logger.info(str(self.throsheld_mid))
        for i in range(4):
            self.divisor_max[i] = self.stick_max - self.throsheld_mid[i] - self.margin
            self.divisor_min[i] = self.throsheld_mid[i] - self.stick_min - self.margin

    def get_stick(self):
        data = self.read()
        re_data = []
        tmp = 0.0
        for i in range(4):
            tmp = data[i] - self.throsheld_mid[i]
            if abs(tmp) < self.margin:
                tmp = 0
            if tmp > 0:
                tmp = (tmp-self.margin) / self.divisor_max[i]
            elif tmp<0:
                tmp = (tmp+self.margin) / self.divisor_min[i]
            tmp = min(1, max(-1, tmp))
            re_data.append(tmp)
        if data[4] == 49152:
            self.calibrate()
        re_data.append(data[4])
        return re_data


class SensorTof_2(DevInterface):
    def __init__(self, port_id=None) -> None:
        super().__init__(dev_id=7, port_id=port_id, mode=11)
        self.data_struct.set_fortmat('bbH')

class BoardKey_2(DevInterface):
    def __init__(self, port_id=None) -> None:
        super().__init__(dev_id=13)
        self.data_struct.set_fortmat('bbb')
    
    def read(self):
        return super().read()[1:]

class LedLight_2(DevInterface):
    def __init__(self, port_id=None) -> None:
        super().__init__(dev_id=14, port_id=port_id)
        self.data_struct.set_fortmat('bbBBBB')
    
    def set_light(self, led_id, r, g, b, port_id=None):
        return super().set(led_id, r, g, b, port_id=port_id)
    
    def set(self, *args, port_id=None):
        return super().set(*args, port_id=port_id)

class Key4Btn_2(AnalogInput_2):
    btn_sta = []
    btn_sta_last = []
    state = []
    state_read = []
    limit = 0.5
    bak_time = 0.0
    last_time = 0.0
    long_time = 0.7
    def __init__(self, port_id=None) -> None:
        super().__init__(port_id=port_id)
        self.key_map = {3:355,1:1366,2:2137, 4:2988}
        self.threshold = 0.1

        for i in range(5):
            # 按键状态  按下时间  最后一次按下的时间
            self.btn_sta.append([False, 0.0, 0.0])

    def key_map_btn(self, val):
        r_key = 0
        diff = 1
        for key, value in self.key_map.items():
            try:
                tmp = abs(value - val) / value
                if tmp < self.threshold and tmp < diff:
                    r_key = key
                    diff = tmp
            except:
                pass
        return r_key
    
    def get_key(self, port_id=None):
        val = self.read(port_id=port_id)
        return self.key_map_btn(val)
    
    def get_btn(self, port_id=None):
        self.event()
        if len(self.state) > 0:
            key_v, key_state = self.state[0][0], self.state[0][1]
            del self.state[0]
            return key_v + 1 + (key_state-1)*4
        else:
            return 0

    def event(self):
        self.bak_time = time.time()
        index = 0
        # print(self.state)
        # 如果超时未读取，删除临时保存状态
        while index < len(self.state):
            if self.bak_time - self.state[index][2] > self.limit:
                del self.state[index]
                continue
            index = + 1
        button_num = self.get_key()
        if button_num != 0:
            # print(button_num)
            for i in range(4):
                if i == button_num - 1:
                    # 对应的按键按下，更新对应按键状态
                    tmp_time = self.btn_sta[i][1]
                    self.btn_sta[i][0] = True
                    self.btn_sta[i][1] += (self.bak_time - self.last_time)
                    self.btn_sta[i][2] = self.bak_time
                    # 该状态上传长按一次
                    if tmp_time < self.long_time < self.btn_sta[i][1]:
                        self.state.append([i, 2, self.btn_sta[i][2]])
                    # 该状态上传长按连续
                    elif tmp_time > self.long_time :
                        self.state.append([i, 3, self.btn_sta[i][2]])
                elif button_num != 0:
                    self.btn_sta[i][0] = False
                    self.btn_sta[i][1] = 0.0
            self.btn_sta[4][0] = False
            self.btn_sta[4][1] = 0.0
        else:
            for i in range(4):
                if self.btn_sta[i][0]:
                    if self.btn_sta[i][1] < self.long_time:
                        self.state.append([i, 1, self.btn_sta[i][2]])
                    self.btn_sta[i][0] = False
                    self.btn_sta[i][1] = 0.0
            self.btn_sta[4][0] = True
            self.btn_sta[4][1] += (self.bak_time - self.last_time)
        self.last_time = self.bak_time
        time.sleep(0.02)
        
class NixieTube_2(DevInterface):
    def __init__(self, port_id=None) -> None:
        super().__init__(dev_id=15, port_id=port_id)
        self.data_struct.set_fortmat('bbi')
        
    def set_number(self, num, port_id=None):
        return super().set(num, port_id=port_id)
    
class Motor4_2(DevInterface):
    def __init__(self) -> None:
        super().__init__(dev_id=1)
        self.data_struct.set_fortmat('bbbbb')
    
    def set_speed(self, speeds):
        return super().set(*speeds)

class Motors_2():
    def __init__(self, ports) -> None:
        self.moto_ports = ports
        self.motors = []
        for i in ports:
            self.motors.append(Motor_2(i))
    
    # 设置速度
    def set_speed(self, speeds):
        bytes_all = b''
        for i in range(len(self.moto_ports)):

            bytes_all += self.motors[i].get_bytes(speeds[i], mode=2)
        bytes_tmp = DevInterface.get_bytes_frame(bytes_all)
        ret, res = serial_mc602.get_answer(bytes_tmp)
        if ret:
            index = 3
            ret = []
            for motor in self.motors:
                if motor.dev_id == res[index]:
                    data_res = motor.get_result(res, index)
                    index += motor.data_struct.size
                    ret.append(data_res)

class EncoderMotor_2(DevInterface):
    def __init__(self, port_id=None) -> None:
        super().__init__(dev_id=4, port_id=port_id)
        self.data_struct.set_fortmat('bbi')

class EncoderMotors_2(DevInterface):
    def __init__(self, port_id=None) -> None:
        super().__init__(dev_id=3, port_id=port_id)
        self.data_struct.set_fortmat('biiii')


class ServoPwm_2(DevInterface):
    def __init__(self, port_id=None, mode=None) -> None:
        super().__init__(5, port_id=port_id, mode=mode)
        self.data_struct.set_fortmat('bbBB')

    def set_angle(self, angle, speed=100):
        self.set(int(speed), int(angle))

class ServoBus_2(DevInterface):
    def __init__(self,port_id=None) -> None:
        super().__init__(6, port_id)
        self.data_struct.set_fortmat('bbbbh')
        self.set_time_out(1)
    
    def set_angle(self, angle, speed=100):
        self.act_mode(1, speed, angle, mode=2)

    def set_speed(self, speed):
        self.act_mode(2, speed, mode=2)

class SerialWireless(DevInterface):
    def __init__(self) -> None:
        super().__init__(40)
        self.data_struct = StructData(5, '<bb')


class ScreenShow_2(DevInterface):
    def __init__(self) -> None:
        super().__init__(11)
        format_t = 'b' * 101
        self.data_struct.set_fortmat(format_t)
    
    def show(self, args):
        if type(args) != str:
            args = str(args)
        int_values = [ord(arg) for arg in args]
        int_values = tuple(int_values)
        self.set(*int_values)
    
class Battry_2(DevInterface):
    def __init__(self) -> None:
        super().__init__(12)
        self.data_struct.set_fortmat('bi')
    
    def read(self):
        res = super().get()
        bat = float(res) / 1000
        return bat

def beep_test():
    beep = Beep_2()
    for i in range(10):
        beep.set(200, 10)
        time.sleep(0.5)

def motor_test():
    motor = Motor_2(1)
    for i in range(10):
        motor.set(40)
        time.sleep(1)
        motor.set(0)
        time.sleep(1)

def motor4_test():
    motor4 = Motor4_2()
    while True:
        motor4.set_speed([30, 30, 30, 30])
        time.sleep(1)
        motor4.set_speed([0, 0, 0, 0])
        time.sleep(1)

def encoders_test():
    encoders = EncoderMotors_2()
    while True:
        res = encoders.get()
        print(res)
        time.sleep(1)

def sensor_anolog_test():
    sensor4 = AnalogInput_2(1)
    while(1):
        print(sensor4.read())
        time.sleep(1)

def sensor_infrared_test():
    infrared1 = Infrared_2(1)
    while(1):
        print(infrared1.read())
        time.sleep(1)

def sensor_tof_test():
    tof = SensorTof_2(4)
    while(1):
        print(tof.read())
        time.sleep(1)

def board_key_test():
    key = BoardKey_2()
    while True:
        res = key.read()
        print(res)
        time.sleep(0.1)

def show_test():
    show = ScreenShow_2()
    show.show("my_test\n\nok")

def nixie_tube_test():
    nixie = NixieTube_2(3)
    nixie.set_number(1111)

def servo_bus_test():
    servo_bus = ServoBus_2(2)
    while(1):
        servo_bus.set_angle(100, 60)
        time.sleep(1)
        servo_bus.set_angle(50, 60)
        time.sleep(1)

def servo_pwm_test():
    servo_pwm = ServoPwm_2(2)
    while(1):
        servo_pwm.set_angle(60, 60)
        time.sleep(1)
        servo_pwm.set_angle(70, 60)
        time.sleep(1)

def key_test():
    flag = False
    key = Key4Btn_2(2)
    import sys
    import subprocess
    show = ScreenShow_2()
    index = 1
    last_time = time.time()
    while True:

        res = key.get_btn()
        if res!= 0:
            print(res)
        now = time.time()
        try:
            fps = (1 / (now - last_time))
        except ZeroDivisionError:
            fps = 100
        last_time = now
        # time.sleep(0.1)
        # print("fps:", fps)
        # print(res)
        # print(res)

if __name__ == "__main__":
    serial_mc602.assert_dev("mc602")
    # board_key_test()
    # beep_test()
    # motor_test()
    # motor4_test()
    # encoders_test()
    # sensor_anolog_test()
    # sensor_infrared_test()
    # sensor_tof_test()
    # show_test()
    # key_test()
    servo_bus_test()
    # nixie_tube_test()
    # servo_pwm_test()

