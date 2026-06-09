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

from pydownload import Scratch_Download_MC602P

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


class SerialBytes:
    def __init__(self) -> None:

        self.head_cmd = b"\x77\x68"
        self.head1 = b'\x77'
        self.head2 = b'\x68'
        self.rear = b'\x0a'

        self.cmd_arr = bytearray(256)
        self.cmd_arr[0] = 0x77
        self.cmd_arr[1] = 0x68

    @staticmethod
    def check_sum(data, lenght):
        i = 2
        sum = 0
        while i< lenght-1:
            sum += data[i]
            i += 1
        sum = 255 - (sum % 256)
        return sum
    
    def set_bytes_start(self):
        self.index_now = 3

    def set_bytes(self, bytes_info=None):
        if bytes_info is not None:
            # for 迭代循环，带有数字标号的
            count = 1
            if isinstance(bytes_info, int):
                self.cmd_arr[5] = bytes_info
            else:
                for index, byte in enumerate(bytearray(bytes_info)):
                    self.cmd_arr[index+self.index_now] = byte
                    count = index
            # 标号位置根据数据变化
            self.index_now += count

    # 补充完成
    def get_bytes_whole(self):
        self.cmd_arr[2] = self.index_now + 1
        self.cmd_arr[self.index_now] = 0x0A
        return bytes(self.cmd_arr[:self.index_now+1])
    
    def get_bytes_frame(self, bytes_tmp):
        bytes_len = (len(bytes_tmp) + 4).to_bytes(1, 'big')
        return self.head_cmd + bytes_len + bytes_tmp + self.rear

    def __repr__(self) -> str:
        return str(bytes(self.cmd_arr[:self.index_now+1]))


class SerialWrap(serial.Serial):
    def __init__(self):
        super(SerialWrap, self).__init__()
        self.dev_list = {1:'mc602', 0:'mc601'}
        self.dev_id = None
        self.dev=None
        self.port = None
        self.last_port = self.port
        # self.baudrate = 115200
        self.baudrate = 1000000
        self.bytesize = serial.EIGHTBITS
        self.parity = serial.PARITY_NONE
        self.stopbits = serial.STOPBITS_ONE
        self.timeout = 0.1
        self.xonxoff = False
        self.rtscts = False
        self.dsrdtr = False

        self.rts = False
        self.dtr = False

        self.connect_flag = False
        
        self.lock = Lock()

        self.protocol = SerialBytes()
        while True:
            res =  self.ping_port()
            if res is not None:
                logger.info("ping:{} ok, controller is :{}".format(self.port,self.dev))
                break
            logger.critical("未接控制器或者控制器没有开机,或者程序运行错误!")
            while True:
                time.sleep(1)

    def set_bps(self, bps):
        self.baudrate = bps

    def set_port(self, port):
        if self.connect_flag:
            self.close()
            self.connect_flag = False
        self.port = port
        
    def open(self):
        try:
            if self.port is None:
                return False
            self.connect_flag = True
            super(SerialWrap, self).open()
            return True
        except Exception as e:
            # print(e)
            # logger.critical("open error")
            self.connect_flag = False
            return False

    
    def get_answer(self, bytes_tmp, time_dur=0.1):
        # 加锁, 不加锁会如果多线程会导致资源竞争，操作就会很慢
        self.lock.acquire()

        self.write(bytes_tmp)
        if self.connect_flag is False:
            return None
        # ret = None
        data = b''
        # data_tmp  = b''
        ret = False
        start_time = time.time()
        len_res = 0
        
        while True:
            if time.time() - start_time > time_dur:
                # 释放锁
                self.lock.release()

                return None, None
            if len_res==3:
                break
            res = self.read(3-len_res)
            # print(res)
            len_res = len(res)

        length = res[2]

        data = res + self.read(length-3)
        if data[-1] == 0x0a:
            ret = True
        # 释放锁
        self.lock.release()
        return ret, data
    
    def get_answer1(self, data):
        if self.connect_flag is False:
            return None
        self.lock.acquire()
        try:
            # 清空输入
            self.reset_input_buffer()
            self.write(data)
            # print(data)
            self.flush()   # 直到发送完毕
            res = self.readline()
            for i in range(10):
                if res[:2] == b'wh' and res[-2:] == b'\r\n':
                    # print(self.res)
                    break
                else:
                    res = res + self.readline()
        except ZeroDivisionError as e:
            print('except:', e)
        finally:
            # print("serial.write_finally\n")
            self.lock.release()
        return res
    
    def get_serial_list(self):
        port_list = list_ports.comports()
        # for port in port_list:
        #     print(port)
        #     print('端口号：' + port[0] + '   端口名：' + port[1])
        port_list = [port for port in port_list if "CH340" in port[1] or "USB" in port[1]]

        return port_list
    
    def ping_mc601(self):
        logger.info("ping mc601")
        self.set_bps(380400)
        for i in range(3):
            self.reset_input_buffer()
            self.write(bytearray([0x77, 0x68, 0x06, 0x00, 0x01, 0xCA, 0x01, 0x0A]))
            self.flush()   # 直到发送完毕
            res = self.read(11)
            if res[:3] == bytes.fromhex('77 68 04') and res[-3:] == bytes.fromhex('01 0D 0A'):
                # 关闭mc601省电模式
                self.write(bytes.fromhex('77 68 03 00 02 67 0A'))
                return True
        return False
    
    # ping 602 program protocol
    # 检测是否进入程序协议
    def ping_mc602_rx_protocol(self):
        self.reset_input_buffer()
        self.reset_output_buffer()
        bytes_tmp = SerialBytes()
        bytes_tmp.set_bytes_start()
        tx = bytes_tmp.get_bytes_whole()
        for i in range(10):
            self.write(tx)
            ret = self.read(4)
            # print(ret)
            if ret==b'wh\x04\n':
                # logger.info("ping:{} ok, res:{}".format(self.port,ret))
                return True
            time.sleep(0.05)

        
    def ping_cm602(self):
        logger.info("ping mc602")
        self.set_bps(1000000)
        is_mc602 = False
        # ping gui 这里是gui界面
        if self.ping_mc602_rx_protocol():
            return True
        self.reset_input_buffer()
        self.reset_output_buffer()
        # 发送进入debug界面
        self.write(bytearray([0x55, 0xAA, 0x00, 0x01, 0x08, 0x00, 0x00, 0xF7]))
        ret = self.read(11)
        # print(ret)
        if ret == b'f\xbb\x01\x01\n\x00Z\x02\x00v':
            is_mc602 = True
            # 启动控制器加载程序
            time.sleep(0.2)
            self.write(bytearray([0x55, 0xAA, 0x00, 0x40, 0x0B, 0x00, 0x00, 0xD0, 0x00, 0x08, 0xDD]))
            time.sleep(1)
        if self.ping_mc602_rx_protocol():
            return True
        if is_mc602:
            # 下载程序并进入program程序
            self.close()
            result, msg = Scratch_Download_MC602P("RunA", isrun=True)
            self.open()
            if self.ping_mc602_rx_protocol():
                return True
        return is_mc602

    def ping_port(self):
        ping_funcs = [self.ping_mc601, self.ping_cm602]
        ch340_list = self.get_serial_list()
        if len(ch340_list) == 0:
            logger.error("未找到串口,查看是否插入了串口,或者查看下位机是否开机")
            while True:
                time.sleep(1)
        for serial in ch340_list:
            try:
                # print(list(serial))
                self.set_port(serial[0])
                time.sleep(0.02)
                self.open()
                # 从后往前检测
                for i in range(len(ping_funcs)-1, -1, -1):
                    # logger.info(i)
                    self.reset_input_buffer()
                    self.reset_output_buffer()
                    time.sleep(0.01)
                    if ping_funcs[i]():
                        # logger.info(i)
                        self.dev_id = i
                        self.dev = self.dev_list[i]
                        return i
                self.close()
            except Exception as e:
                logger.error(e)
        logger.error("未找到支持的设备")
        return None
    
    def reset_buffer(self):
        self.reset_input_buffer()
        self.reset_output_buffer()

    def assert_dev(self, dev_nam):
        if self.dev in dev_nam or dev_nam in self.dev:
            return True
        else:
            logger.error(f"dev is not {dev_nam}")
            while True:
                time.sleep(1)

serial_wrap = SerialWrap()


if __name__ == "__main__":
    print(serial_wrap.dev)
    # serial_wrap.ping_port()
    # beep_test()
    # motor_test()
    # sensor_ai_test()
    # sensor_tof_test()
    # show_test()
    # key_test()
    # servo_bus_test()
    # servo_pwm_test()

