#!/usr/bin/python3
# -*- coding: utf-8 -*-
# 开始编码格式和运行环境选择

import math
import numpy as np

from simple_pid import PID
from threading import Thread
import yaml, os, sys

import time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))) 
# 导入自定义log模块
from log_info import logger

# 把该文件夹目录加入环境变量
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from controller_wrap import *


def limit_val(val, min_val, max_val):
    return max(min(val, max_val), min_val)

class MotoConvert:
    def __init__(self, perimeter=None) -> None:
        # 编码器一圈的编码值
        self.encoder_resolution = 2016
        # 编码速度转换值
        self.speed_rate = 100
        if perimeter is None:
            perimeter = 0.06*math.pi
        self.dis_resolution = perimeter / self.encoder_resolution
     
    def set_perimeter(self, perimeter):
        self.dis_resolution = perimeter / self.encoder_resolution
        # print(self.dis_resolution)
    
    def set_diameter(self, diameter):
        self.dis_resolution = diameter * math.pi / self.encoder_resolution
    
    def sp2virtual(self, speed):
        # 速度转为encoder输出
        speed_encoder = speed / self.dis_resolution
        # encoder转为控制器设置值
        speed_out = int(speed_encoder / self.speed_rate)
        speed_out = limit_val(speed_out, -100, 100)
        return int(speed_out)
    
    def dis2true(self, encoder_dis):
        dis_out = encoder_dis * self.dis_resolution
        return dis_out
    
    def sp2true(self, speed):
        # 控制器速度转为encoder输出
        speed_encoder = int(speed * self.speed_rate)
        speed_out = speed_encoder * self.dis_resolution
        return speed_out
    
    def encoder2dis(self, encoder_dis):
        dis_out = encoder_dis * self.dis_resolution
        return dis_out
    
    def dis2encoder(self, dis):
        encoder_out = dis / self.dis_resolution
        return encoder_out


def get_path_relative(file_name):
    local_dir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(local_dir, file_name)

class VehicleBase:
    def __init__(self) -> None:
        self.buzzer = Beep()
        wheel_perimeter = 0.06*math.pi
        self.wheel_convert = MotoConvert(wheel_perimeter)
        self.base_moto = Motor4()

    def beep(self):
        self.buzzer.rings_2(200, 10)

    def run2(self, speed_l, speed_r):
        speed_l = self.wheel_convert.sp2virtual(speed_l)
        speed_r = self.wheel_convert.sp2virtual(speed_r)
        # print(speed_l, speed_r)
        self.base_moto.set_speed(speed_l, 0-speed_r, speed_l, 0-speed_r)
    
    def run4(self, *speeds):
        # print(speeds)
        dir = -1
        if isinstance(speeds[0], list):
            sp_tar = speeds[0]
        else:
            sp_tar = list(speeds)
        for i in range(4):
            dir = dir * -1
            sp_tar[i] = int(dir*self.wheel_convert.sp2virtual(sp_tar[i]))
        # print(sp_tar)
        self.base_moto.set_speed(*sp_tar)


class Odometry:

    def __init__(self) -> None:
        self.pos_start = np.array([0, 0, 0])
        # 车子起始位置相对世界坐标系
        self.odom_x = 0
        self.odom_y = 0
        self.odom_theta = 0
        # 车子整体前进的路程变量
        self.dis_traveled = 0
        
        # 编码器初始化
        self.last_encoders = [0, 0, 0, 0]
        self.odom_update_flag = True
        self.last_time = time.time()

        self.odom_thread = Thread(target=self.odom_update, args=())
        self.odom_thread.daemon = True
        self.odom_thread.start()
        time.sleep(0.1)
        
    def odom_update(self):
        while self.odom_update_flag:
            # 获取编码器值
            encoders = self.base_moto.get_encoders()
            if not encoders:
                continue
            # 获取当前时间
            now_time = time.time()  
            # 计算时间间隔
            time_interval = now_time - self.last_time
            # 计算编码器位移
            encoder_dis = [0, 0, 0, 0]
            for i in range(4):
                encoder_dis[i] = encoders[i] - self.last_encoders[i]
            # 计算编码器速度
            encoder_speed = [0, 0, 0, 0]
            for i in range(4):
                encoder_speed[i] = encoder_dis[i] / time_interval
                
            # 计算车子的位移
            car_dx = (encoder_dis[0] + encoder_dis[1] + encoder_dis[2] + encoder_dis[3])/4.0  # 车x方向位移速度
            car_dy = (0 - encoder_dis[0] + encoder_dis[1] + encoder_dis[2] - encoder_dis[3])/4.0;  # 车y方向位移速度
            car_domega = (0 - encoder_dis[0] + encoder_dis[1] - encoder_dis[2] + encoder_dis[3]) / self.radius1 # 车角速度
            # 计算车子的位移
            self.dis_traveled = self.dis_traveled + np.array([car_dx, car_dy, car_domega]) * time_interval
            # 计算世界坐标系下的位移
            car_dx, car_dy, car_domega = self.mecanum_forward(encoder_dis)
            # 计算世界坐标系下的位移
            self.odom_x = self.odom_x + car_dx
            self.odom_y = self.odom_y + car_dy
            self.odom_theta = self.odom_theta + car_domega
            # 更新编码器值
            self.last_encoders = encoders
            # 更新时间
            self.last_time = now_time
            # 更新位置
            self.pos_start = np.array([self.odom_x, self.odom_y, self.odom_theta])
            # 更新位移
            self.dis_traveled = np.array([car_dx, car_dy, car_domega])
            # 更新位置
            self.pos_start = self.pos_start + self.dis_traveled


class MecanumBase():
    def __init__(self) -> None:
        logger.info("mecanum init")
        # 配置文件存储路径
        self.yaml_name = "config_vehicel.yaml"
        self.yaml_path = get_path_relative(self.yaml_name)
        # 根据路径获取配置信息
        self.get_yaml_config()
        
        self.buzzer = Beep()
        self.base_moto = Motor4()
        self.encoders_motors = EncoderMotors()
        self.encoders_motors.reset()
        # logger.info("mecanum init done")
        # 里程计初始化
        self.odom_init()
    
    def run4(self, *speeds):
        # print(speeds)
        dir = -1
        if isinstance(speeds[0], list):
            sp_tar = speeds[0]
        else:
            sp_tar = list(speeds)
        for i in range(4):
            dir = dir * -1
            sp_tar[i] = int(dir*self.wheel_convert.sp2virtual(sp_tar[i]))
        # print(sp_tar)
        self.base_moto.set_speed(sp_tar)

    def get_encoders(self):
        re_list = self.encoders_motors.get_encoder()
        # print(re_list)
        re_list[1] = re_list[1] * -1
        re_list[3] = re_list[3] * -1
        return re_list

    def get_yaml_config(self):
        try:
            with open(self.yaml_path, 'r') as stream:
                self.config = yaml.load(stream, Loader=yaml.FullLoader)
            # 轮胎直径
            self.pid_cfg_init(self.config)
            self.vehicle_size_init(**self.config["vehicle_size"])
        except Exception as e:
            logger.error(e)

    def pid_cfg_init(self, cfg):
        self.pid_turn = PID(**cfg["pid_turn_params"])
        self.pid_dis_x = PID(**cfg["pid_dis_x_params"])
        self.pid_dis_y = PID(**cfg["pid_dis_y_params"])
        
    def vehicle_size_init(self, wheel_diameter, rx, ry):
        # 根据存储的轮胎直径获取轮胎的周长 
        wheel_perimeter = wheel_diameter * math.pi
        self.wheel_convert = MotoConvert(wheel_perimeter)
        self.radius1 = (rx + ry) / 2

    def save_yaml(self):
        with open(self.yaml_path, 'w') as stream:
            # 保存配置信息按照yaml格式不更改顺序
            yaml.dump(self.config, stream, sort_keys=False)

    def odom_init(self):
        # 初始化位置
        self.pos_start = np.array([0, 0, 0])
        # 车子起始位置相对世界坐标系
        self.odom_x = 0
        self.odom_y = 0
        self.odom_theta = 0
        # 车子整体前进的路程变量
        self.dis_traveled = 0

        # 编码器初始化
        self.last_encoders = self.encoders_motors.get_encoder()
        self.odom_update_flag = True
        self.last_time = time.time()
        
        self.odom_thread = Thread(target=self.odom_update, args=())
        self.odom_thread.daemon = True
        self.odom_thread.start()
        time.sleep(0.05)

    def beep(self):
        self.buzzer.rings()
    
    def run2(self, speed_l, speed_r):
        speed_l = self.wheel_convert.sp2virtual(speed_l)
        speed_r = self.wheel_convert.sp2virtual(speed_r)
        # print(speed_l, speed_r)
        self.base_moto.set_speed([speed_l, 0-speed_r, speed_l, 0-speed_r])
    
    def stop(self):
        self.run2(0, 0)
    
    def mecanum_inverse(self, vx, vy, vomega):
        speed_out = [0, 0, 0, 0]
        speed_out[0] = vx - vy - self.radius1 * vomega
        speed_out[1] = vx + vy + self.radius1 * vomega
        speed_out[2] = vx + vy - self.radius1 * vomega
        speed_out[3] = vx - vy + self.radius1 * vomega
        return speed_out
    
    # 根据四个轮子的位移计算世界坐标系下的位移
    def mecanum_forward(self, d_vect):
        car_dx = (d_vect[0] + d_vect[1] + d_vect[2] + d_vect[3])/4.0  # 车x方向位移速度
        car_dy = (0 - d_vect[0] + d_vect[1] + d_vect[2] - d_vect[3])/4.0;  # 车y方向位移速度
        car_domega = (0 - d_vect[0] + d_vect[1] - d_vect[2] + d_vect[3]) / self.radius1 # 车角速度
        return car_dx, car_dy, car_domega

    def mecanum_wheel(self, speed_vx, speed_vy, speed_vomega):
        speeds = self.mecanum_inverse(speed_vx, speed_vy, speed_vomega)
        self.run4(speeds)
    
    def set_pos(self, pos, time_dur=None, sp=[0.2, 0.2, math.pi/2]):
        start_pos = np.array(self.get_odom())
        tar_pos = np.array(pos)
        
        # 时间参数或者速度参数为空时，使用默认值
        if time_dur is not None:
            sp = (tar_pos - start_pos) / time_dur
            logger.info("set pos speed:{}".format(sp))
        else:
            time_dur = np.max(abs((tar_pos - start_pos) / sp))
            sp = (tar_pos - start_pos) / time_dur

        self.pid_dis_x.setpoint = tar_pos[0]
        self.pid_dis_x.output_limits = (-abs(sp[0]), abs(sp[0]))

        self.pid_dis_y.setpoint = tar_pos[1]
        self.pid_dis_y.output_limits = (-abs(sp[1]), abs(sp[1]))

        self.pid_turn.setpoint = tar_pos[2]
        self.pid_turn.output_limits = (-abs(sp[2]), abs(sp[2]))

        start_time = time.time()
        count_flag_end = 0
        while True:
            current_time = time.time()
            dt = current_time - start_time
            if dt > time_dur + 0.3:
                print("move pos time out")
                break
        
            now_pos = np.array(self.get_odom())
            # print("now_pos:{}".format(now_pos))
            # 获取剩余距离值和角度值
            error_dis = tar_pos - now_pos
            if abs(error_dis[0]) < 0.01 and abs(error_dis[1]) < 0.01 and abs(error_dis[2]) < 0.5:
                count_flag_end += 1
                if count_flag_end > 20:
                    break
            else:
                count_flag_end = 0

            # 根据误差计算世界坐标系下的输出
            out_x = self.pid_dis_x(now_pos[0])
            out_y = self.pid_dis_y(now_pos[1])
            out_omega = self.pid_turn(now_pos[2])
            # 世界坐标系输出转为机器人输出
            angle_robot = now_pos[2]
            # 根据当前角度计算实际运行速度和角度值
            sp_x = math.cos(angle_robot) * out_x + math.sin(angle_robot) * out_y
            sp_y = 0 - math.sin(angle_robot) * out_x + math.cos(angle_robot) * out_y
            sp_omega = out_omega
            self.mecanum_wheel(sp_x, sp_y, sp_omega)
        # print(self.get_odom())
        self.run4([0, 0, 0, 0])

    def set_pos_offset(self, pos, time_dur=None, sp=[0.2, 0.2, math.pi/4]):

        start_pos = np.array(self.get_odom())

        start_angle = start_pos[2]
        dis_x = math.cos(start_angle)*pos[0] - math.sin(start_angle)*pos[1]
        dis_y = math.sin(start_angle)*pos[0] + math.cos(start_angle)*pos[1]
        tar_pos = np.array([dis_x, dis_y, pos[2]]) + start_pos
        self.set_pos(tar_pos, time_dur, sp)

    def odom_update(self):
        self.last_encoders = np.array(self.get_encoders())
        self.last_time = time.time()
        while True:
            if not self.odom_update_flag:
                break
            try:
                # 获取当前编码器值
                current_enc = np.array(self.get_encoders())
                # print("current_enc:", current_enc)
                d_enc = current_enc - self.last_encoders
                # print("d_enc:", d_enc)
                dt = time.time() - self.last_time
                if dt == 0:
                    dt = 0.05
                self.last_time = time.time()
                self.last_encoders = current_enc
                # 计算编码器值变化
                d_dis = self.wheel_convert.dis2true(d_enc)
                # 计算这个瞬间的位移并叠加,四个轮子的位移取平均值
                self.dis_traveled += np.average(d_dis)
                # 计算当车子坐标变化
                car_dx, car_dy, car_domega = self.mecanum_forward(d_dis)
                # 计算车子当前速度
                self.speed_now = np.array([car_dx, car_dy, car_domega]) / dt
                # 根据上一时刻世界坐标和车子速度计算世界位置变化
                dx = car_dx * math.cos(self.odom_theta) - car_dy * math.sin(self.odom_theta)
                dy = car_dx * math.sin(self.odom_theta) + car_dy * math.cos(self.odom_theta)
                domega = car_domega
                # 更新位置信息
                self.odom_x += dx
                self.odom_y += dy
                self.odom_theta += domega
                
            except Exception as e:
                logger.error(e)
            # print("odom x", self.odom_x, "odom y", self.odom_y, "odom theta", self.odom_theta)
            time.sleep(0.05)

    def set_pos_relative(self, pos_src=None):
        if pos_src is None:
            pos_src = self.get_odom()
        self.pos_start = pos_src

    def get_pos_relative(self, pos_dst=None, pos_src=None):
        if pos_dst is None:
            pos_dst = self.get_odom()
        if pos_src is None:
            pos_src = self.pos_start
        pos = np.array(pos_dst) - np.array(pos_src)
        dis_x = pos[0] * math.cos(pos_src[2]) - pos[1] * math.sin(pos_src[2])
        dis_y = pos[1] * math.cos(pos_src[2]) + pos[0] * math.sin(pos_src[2])
        dis_angle = pos[2]
        return dis_x, dis_y, dis_angle
    
    def get_odom(self):
        return self.odom_x, self.odom_y, self.odom_theta
    
    def get_dis_traveled(self):
        return self.dis_traveled
    
    def get_speed_closed(self):
        return self.speed_now
    
    def close(self):
        self.odom_update_flag = False
        self.odom_thread.join()
        self.run4([0, 0, 0, 0])

if __name__ == '__main__':
    # file = FileObject()
    # cfg = file.get_path("config_arm.yaml")
    # print(cfg)
    # ser = SerialWrap()
    logger.info(time.ctime())
    car = MecanumBase()
    logger.info("init ok")
    # car = MecanumBase()
    
    # car = Car()
    car.beep()
    logger.info("beep ok")
    while True:
        logger.info("run")
        for i in range(10):
            car.run2(0.1, 0.1)
            time.sleep(0.1)
        car.run2(0, 0)
        print(car.get_odom())
        time.sleep(2)
        
        # car.servo_rotate.set_rotate(100)
        # time.sleep(1)
        # car.servo_rotate.set_rotate(0)
        # time.sleep(2)
        # pass
        # car.mecanum_wheel_closed(0.0, 0.1, 0.0)
        # car.mecanum_wheel(0, 0.1, 0)
        # time.sleep(0.05)
    # car.pull_down()
    # arm  = ArmBase(ser)
    # arm.reset()
    # arm.horiz_moto.set(-20)
    # arm.set(-0.15, 0.1, 2)
    # arm.set_by_yourself()
    # vehicle = VehicleBase(ser)
    # vehicle.beep()
    # chasiss = MecanumBase(ser)
    # chasiss.encoders_motors.reset()
    # chasiss.run2(0.1, 0.1)
    # time.sleep(1)
    # last_time =time.time()
    # count = 0
    # chasiss.move_closed([0.25, -0.25, 0], 2.5)
    # chasiss.process_encoder()
    # while True:
    #     chasiss.mecanum_wheel(0.0, -0.3, 0.0)
    #     time.sleep(0.2)
    # time.sleep(5)
    # chasiss.close()
    # print("time cost:", time.time() - last_time)
    # print(count)
