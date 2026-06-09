#!/usr/bin/python3
# -*- coding: utf-8 -*-

import math
import time
import numpy as np
import json
import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))) 
# 导入自定义log模块
from log_info import logger
from vehicle import ServoPwm

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
# from json_wrap import read_json, save_json

def get_path_relative(*args):
    
    local_dir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(local_dir, *args)

# 保存json文件
def save_json(data_name, data_j):
    with open(data_name, "w", encoding="utf-8") as fp:
        json.dump(data_j, fp, ensure_ascii=False)


def read_json(json_path:str)->dict:
    with open(json_path, encoding='utf-8', mode='r') as f:
        f_read = f.read()  # f_read是字符串
    json_data = json.loads(f_read)
    return json_data

class RobotArm:
    def __init__(self):
        self.servo_rotate = ServoPwm(1)
        self.servo_bigger = ServoPwm(2)
        self.servo_litter = ServoPwm(3)
        self.servo_grab = ServoPwm(4)

        cfg_path = get_path_relative("arm_cfg.json")
        cfg = read_json(cfg_path)
        self.angle_init = cfg["init"]

        self.angle_start = self.angle_init.copy()
        self.angle_now = [0, 10, 70, -20]
        self.coordinates_now = [0., 0., 0.]
        self.point_start = np.array([0, 150, 0])
        self.servos = [self.servo_rotate, self.servo_bigger, self.servo_litter, self.servo_grab]

        self._stop_flag = False
        self.angle_now[0] = 45
        self.arm_init()

        self.release()


    def arm_init(self):
        self.set_dis_xy(0.08, 0.04, 40)
        self.delay(0.5)
        self.set_rotate_angle(0, 0.8)
        

    def set_grab(self, grab_angle, speed):
        self.set_servo_single_relative(grab_angle, speed, 3)
        time.sleep(0.001)

    def set_arm_servo(self, angle_rotate, angle_bigger, angle_smaller, speed):
        self.servo_rotate.set_angle(angle_rotate, speed=speed)
        self.servo_bigger.set_angle(angle_bigger, speed=speed)
        self.servo_litter.set_angle(angle_smaller, speed=speed)
    
    def set_grab_servo(self, angle_grab, speed):
        self.servo_grab.set_angle(angle_grab, speed=speed)

    def arm_stop(self):
        self._stop_flag = True

    def arm_start(self):
        self._stop_flag = False

    def grab(self):
        if self._stop_flag:
            return
        self.set_servo_single_relative(10, 100, 3)

    def release(self):
        if self._stop_flag:
            return
        self.set_servo_single_relative(-30, 100, 3)

    def set_servo_single_relative(self, servo_angle, speed, servo_index):
        self.angle_now[servo_index] = int(servo_angle)
        if servo_index == 0:
            self.servo_rotate.set_angle(self.angle_init[servo_index] - servo_angle, speed=speed)
        elif servo_index == 1:
            self.servo_bigger.set_angle(self.angle_init[servo_index] - servo_angle, speed=speed)
        elif servo_index == 2:
            self.servo_litter.set_angle(self.angle_init[servo_index] - servo_angle, speed=speed)
        elif servo_index == 3:
            self.servo_grab.set_angle(self.angle_init[servo_index] + servo_angle, speed=speed)

    def set_servo_relative_three(self, motion_angle, speed=None):
        if speed is None:
            speed = [50, 50, 50]
        for i in range(3):
            self.angle_now[i] = int(motion_angle[i])
        self.servo_rotate.set_angle(self.angle_init[0] - motion_angle[0], speed=speed[0])
        self.delay(0.001)
        self.servo_bigger.set_angle(self.angle_init[1] - motion_angle[1], speed=speed[1])
        self.delay(0.001)
        self.servo_litter.set_angle(self.angle_init[2] - motion_angle[2], speed=speed[2])
        self.delay(0.001)

    def set_servo_relative_four(self, motion_angle, speeds=None):
        if speeds is None:
            speeds = [50, 50, 50, 50]
        # print(speeds)
        # print(motion_angle)
        self.set_servo_relative_three(motion_angle[:3], speeds[:3])
        
        self.angle_now[3] = int(motion_angle[3])
        self.servo_grab.set_angle(self.angle_init[3] + motion_angle[3], speeds[3])
        self.delay(0.001)

    def play_motion(self, motions, speed=100, offset=[0,0,0,0]):
        try:
            error_angle = [0, 0, 0, 0]
            speeds = [0, 0, 0, 0]
            motion_tmp = [0,0,0,0]
            for motion in motions:
                if self._stop_flag:
                    return
                if motion == [0, 0, 0, 0, 0]:
                    break
                # print(motion)
                time_t = float(motion[4]) / 1000
                for i in range(4):
                    motion_tmp[i] = motion[i] + offset[i]
                    error_angle[i] = abs(motion_tmp[i] - self.angle_now[i])
                    if i==0:
                        speeds[i] = error_angle[i] / time_t / 3.5 *1.5 *1.3
                    else:
                        speeds[i] = error_angle[i] / time_t / 3.5 *1.3
                self.set_servo_relative_four(motion_tmp, speeds)
                # print(motion[0])
                # self.angle_now = motion[0]
                # print(self.angle_now)
                self.delay(time_t + 0.05)
        except Exception as e:
            logger.error(e)
            # print(e)

    def to_angle(self, angles):
        time_tmp = angles[4]
        if self._stop_flag:
                return
        error_angle = [0, 0, 0, 0]
        for i in range(4):
            error_angle[i] = abs(angles[i] - self.angle_now[i])
        
        error_angle[0] = abs(angles[0] - self.angle_now[0]) * 1.8

        speed =  [50, 50, 50, 50]
        if time_tmp != 0:
            for i in range(4):
                speed[i] = error_angle[i] / time_tmp
        self.set_servo_relative_four(angles, speed)
        # print(time_tmp)
        self.delay(time_tmp + 0.05)

    def do_motions(self, order):
        self.play_motion(self.motions_t[order])

    '''
    ***************
    * *  腰1      *
    *   *         *
    *     *       *
    *       *  腰2*
    *         *   *
    *        底 * *
    ***************
    '''

    # 更新坐标到角度
    @staticmethod
    # 单位mm
    def update_angle(_x, _y, _z):

        if _x == 0:
            _x = 0.0000001
        # _dis = _dis / 1.5
        # 等腰三角形底边一半与腰比 0.16m
        k_t = math.sqrt((_x * _x) + (_y * _y) + (_z * _z)) / 2 / 0.16
        k_t = float(max(-1,min(k_t, 1)))   # 值限制-1~1
        angle_arm_bigger = math.acos(k_t) * 180 / math.pi  # 等腰三角形角度值
        # print(angle_arm_bigger)
        angle_arm_smaller = 180 - angle_arm_bigger * 2  # 获取等腰三角形顶角
        # print(angle_arm_smaller)
        angle_arm_xz = math.atan((_z / math.sqrt(((_x * _x) + (_y * _y))))) * 180 / math.pi  # 抓手下侧面形成的直角三角形底角
        # print(angle_arm_yz)

        angle_servo1 = (math.atan((_y / _x)) * 180 / math.pi)
        # / 1.73    # 180舵机值转270舵机值/1.73
        if angle_servo1 > 0 > _y:
            angle_servo1 = 0 - (angle_servo1 - 180) / 1.73
        elif angle_servo1 < 0 < _y:
            angle_servo1 = 0 - (180 + angle_servo1) / 1.73
        else:
            angle_servo1 = 0 - angle_servo1 / 1.73
        angle_servo2 = 90 - (angle_arm_bigger + angle_arm_xz)

        angle_servo3 = angle_arm_smaller - (180 - (angle_arm_bigger + angle_arm_xz))

        return [angle_servo1, angle_servo2, angle_servo3]

    @staticmethod
    def update_xyz(angles):
        x_z_angle = angles[0] * 1.73
        dis_m = 0.16    # 0.16m
        dis_n = 0.16    # 0.16m
        dis_m_x = dis_m * math.sin(float(angles[1]) / 180 * math.pi)
        # print(dis_m_y)
        dis_m_z = dis_m * math.cos(float(angles[1]) / 180 * math.pi)
        dis_n_x = dis_n * math.cos(float(angles[2]) / 180 * math.pi)
        dis_n_z = dis_n * math.sin(float(angles[2]) / 180 * math.pi)
        _x_end = dis_m_x + dis_n_x
        _x = _x_end * math.cos(x_z_angle / 180 * math.pi)    # 单位m
        # print(_y_end)
        _z_end = dis_m_z + dis_n_z
        _z = _z_end  # 单位m 
        _y = 0-_x_end * math.sin(x_z_angle / 180 * math.pi)  # 单位m
        dis_xy = math.sqrt((_x * _x) + (_y * _y))

        # print("x:", _x, "y:", _y, "z:", _z, "dis_xy:", dis_xy)
        return _x, _y, _z, dis_xy

    def delay(self, time_t):
        start_time = time.time()
        while True:
            if time.time() - start_time > time_t:
                break
            if self._stop_flag:
                return

    # 设置机械手目标位置的坐标值(x, y, z)
    def set_xyz(self, _x, _y, _z, _time):
        _x = _x
        _y = _y
        _z = _z
        if self._stop_flag:
            return
        angle_servo = self.update_angle(_x, _y, _z)
        speed = [0] * 3
        for i in range(3):
            error_angle = abs(angle_servo[i] - self.angle_now[i])
            speed[i] = error_angle / 2.5 / _time
            # print(speed[i])
        self.set_servo_relative_three(angle_servo, speed)
        self.delay(_time + 0.1)

    # 设置机械手目标位置的在原有的位置上移动(_x, _y, _z)向量 _time控制速度
    def set_xyz_offset(self, _x=0, _y=0, _z=0, _time=0.1):
        if self._stop_flag:
            return
        # a_x, a_y, a_z, _ = self.angle_now
        _ret = self.update_xyz(self.angle_now)
        # print(_ret)
        dir_x = _ret[0] + _x
        dir_y = _ret[1] + _y
        dir_z = _ret[2] + _z
        # print(dir_x, dir_y, dir_z)
        angle_servo = self.update_angle(dir_x, dir_y, dir_z)
        speed = [0, 0, 0]
        for i in range(3):
            error_angle = abs(angle_servo[i] - self.angle_now[i])
            if i == 0:
                speed[i] = error_angle / 2.5 / _time * 1.5 * 1.2
            else:
                speed[i] = error_angle / 2.5 / _time * 1.2
        self.set_servo_relative_three(angle_servo, speed)
        # 更新位置
        self.update_pos()
        self.delay(_time + 0.1)
        # print(angle_servo, speed)

    # 设置xy面距离和_z轴高度
    def set_dis_xy(self, dis_xy, _z, speed=100):
        # dis_xy = float(dis_xy)
        # _z = float(_z) / 1000
        if self._stop_flag:
            return
        if dis_xy == 0:
            dis_xy = 1e-9
        try:
            # _dis = _dis / 1.5
            # 等腰三角形底边一半与腰比 腰的长度0.16m
            k_t = math.sqrt((dis_xy * dis_xy) + (_z * _z)) / 2 / 0.16
            # print(k_t)
            angle_arm_bigger = math.acos(k_t) * 180 / math.pi  # 等腰三角形角度值
            # print(angle_arm_bigger)
            angle_arm_smaller = 180 - angle_arm_bigger * 2  # 获取等腰三角形顶角
            # print(angle_arm_smaller)
            angle_arm_yz = math.atan(_z / dis_xy) * 180 / math.pi  # 抓手下侧面形成的直角三角形底角

            angle_servo2 = 90 - (angle_arm_bigger + angle_arm_yz)
            angle_servo3 = angle_arm_smaller - (180 - (angle_arm_bigger + angle_arm_yz))
            self.set_servo_single_relative(angle_servo2, speed, 1)
            self.set_servo_single_relative(angle_servo3, speed, 2)

            self.update_pos()
            # print(self.angle_now)
        except Exception as e:
            # print(e)
            logger.error(e)
            logger.error("设置xy面距离和_z轴高度失败,超出范围")
        # self.coordinates_now = self.update_xyz(self.angle_now[0], self)

    def update_pos(self):
        _x, _y, _z, dis_xy = self.update_xyz(self.angle_now)
        self.coordinates_now[0] = _x
        self.coordinates_now[1] = _y
        self.coordinates_now[2] = _z

    # 设置选择舵机角度值
    def set_rotate_angle(self, _angle, _time):
        if self._stop_flag:
            return
        error_a = abs(_angle - self.angle_now[0])
        if error_a == 0:
            return
        _speed = error_a / 2.5 / _time * 1.5 * 1.2
        self.set_servo_single_relative(_angle, _speed, 0)
        # 更新位置
        self.update_pos()
        # self.delay(_time + 0.1)

    # 设置当前位置的xy面移动的距离， 时间控制速度
    def set_dis_xy_offset(self, dis_xy_offset, _z_offset=0, time_hold=0.5):
        if self._stop_flag:
            return
        _ret = self.update_xyz(self.angle_now)
        dis_xy = _ret[3] + dis_xy_offset
        dis_xy = dis_xy
        # print(dis_xy)
        _z = _ret[2] + _z_offset
        if dis_xy == 0:
            dis_xy = 1e-9
        # _dis = _dis / 1.5
        # 等腰三角形底边一半与腰比
        k_t = math.sqrt((dis_xy * dis_xy) + (_z * _z)) / 2 / 0.16
        # print(k_t)
        k_t = -1 if k_t < -1 else 1 if k_t > 1 else k_t

        angle_arm_bigger = math.acos(k_t) * 180 / math.pi  # 等腰三角形角度值
        # print(angle_arm_bigger)
        angle_arm_smaller = 180 - angle_arm_bigger * 2  # 获取等腰三角形顶角
        # print(angle_arm_smaller)
        angle_arm_xz = math.atan(_z / dis_xy) * 180 / math.pi  # 抓手下侧面形成的直角三角形底角

        angle_servo2 = 90 - (angle_arm_bigger + angle_arm_xz)
        angle_servo3 = angle_arm_smaller - (180 - (angle_arm_bigger + angle_arm_xz))
        error_angle = abs(angle_servo2 - self.angle_now[1])

        speed2 = error_angle / 2.5 / time_hold * 1.2
        # if speed2 < 30:
        #     speed2 = 30
        error_angle = abs(angle_servo3 - self.angle_now[2])
        speed3 = error_angle / 2.5 / time_hold * 1.2

        self.set_servo_single_relative(angle_servo2, speed2, 1)
        self.set_servo_single_relative(angle_servo3, speed3, 2)
        # 更新位置
        self.update_pos()
        self.delay(time_hold + 0.1)
        # self.set_servo_relative_three([angle_servo1, angle_servo2, angle_servo3], 50)
        # print(angle_servo2, angle_servo3)

    def get_tar_params(self, _x, _y, _z):
        tar_dis_xy = math.sqrt((_x * _x) + (_y * _y))
        tar_angle = self.update_angle(_x, _y, _z)
        return tar_angle, tar_dis_xy

    def catch_box(self, _x, _y, _z):
        if self._stop_flag:
            return
        angle_tar, dis_tar = self.get_tar_params(_x, _y, _z)
        _time = abs(angle_tar[0] - self.angle_now[0]) / 2.5 / 50
        self.set_rotate_angle(angle_tar[0], _time)
        self.set_dis_xy(dis_tar - 0.02, _z, speed=40)
        self.delay(0.3)
        self.set_dis_xy(dis_tar + 0.04, _z, speed=30)
        self.delay(0.4)
        self.set_dis_xy(dis_tar + 0.02, _z, speed=30)
        self.delay(0.3)
        self.grab()
        self.delay(0.3)
        self.set_dis_xy(dis_tar-0.03, _z + 0.1, speed=30)
        self.delay(0.3)
        # self.arm_init()

    def do_motion_file(self, filename, offset=[0,0,0,0]):
        self.delay(0.1)
        action_list = None
        file_path = get_path_relative("actions", filename)
        with open(file_path, 'r') as f:
            action_list = json.load(f)
            f.close()
        self.play_motion(action_list, offset=[0,0,0,0])

    def release_box(self, _x, _y, _z):
        if self._stop_flag:
            return
        angle_tar, dis_tar = self.get_tar_params(_x, _y, _z)
        _time = abs(angle_tar[0] - self.angle_now[0]) / 2.5 / 50
        self.set_rotate_angle(angle_tar[0], _time)
        self.set_dis_xy(dis_tar - 0.02, _z + 0.03, speed=40)
        self.delay(0.3)
        self.set_dis_xy(dis_tar + 0.01, _z + 0.01, speed=40)
        self.delay(0.3)
        self.release()
        self.delay(0.3)
        self.set_dis_xy(dis_tar, _z + 0.03, speed=40)
        self.delay(0.3)
        # self.arm_init()


def main(order):

    arm = RobotArm()
    if order == 0:
        pass
    if order == 1:
        # pass
        arm.set_xyz(0.05, 0.08, 0, 1)
        arm.set_xyz(0.08, 0, 0, 0.8)
        arm.set_xyz(0.12, 0, 0, 0.8)

    elif order == 2:
        arm.set_xyz(0.1, 0.1, 0, 0.8)
        arm.set_xyz(0.1, 0.1, -0.03, 0.3)
        arm.set_dis_xy_offset(0.04, time_hold=0.4)
        arm.grab()
        arm.set_dis_xy_offset(-0.04, time_hold=0.4)
        _ret = arm.update_xyz(arm.angle_now)
        print(_ret)
        arm.set_xyz_offset(_z=0.05, _time=0.5)
        arm.delay(0.5)
        # arm.set_rotate_angle(0, 0.5)
        # arm.set_dis_xy(0.03, 0, 0.04)
        # arm.delay(0.5)
        # arm.release()
        # arm.set_dis_xy(0.04, 0.02, 0.04)
        # arm.delay(0.5)

    elif order == 3:
        arm.set_xyz(0, -0.08, 0.06, 1)
        arm.set_xyz(0, -0.14, 0.06, 0.5)
        arm.catch_box(0, -0.14, -0.05)
        arm.set_dis_xy(0.08, 0.06, speed=35)
        arm.delay(0.5)
        arm.set_rotate_angle(0, 0.5)
        arm.delay(1)
        # arm.delay(0.8)
        arm.do_motion_file("left_down.json")
        # arm.release()

    elif order == 4:
        arm.set_servo_single_relative(10, 20, 1)
        arm.delay(1)
        arm.set_servo_single_relative(0, 20, 1)
        arm.delay(1)
        arm.set_servo_single_relative(10, 5, 1)
        arm.delay(1)
        arm.set_servo_single_relative(0, 5, 1)
        arm.delay(1)

    elif order == 5:
        arm.do_motion_file("water_door.json")



if __name__ == "__main__":
    import sys
    test_ord = 0
    # print(get_path_relative("actions", "get_ball1.json"))
    if len(sys.argv) > 1:
        test_ord = int(sys.argv[1])
    main(test_ord)
