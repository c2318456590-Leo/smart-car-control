#!/usr/bin/python
# -*- coding: utf-8 -*-
import time
from car_wb import Car, logger
car = Car()
''''''
#
car.lane_time(0.25, 2.9)
car.delay(400) 
car.lane_advance(0.2, value_l=0.008,value_h=0.02,times=1,sides=1,dis_offset=0.005)
'''car.move([0, 0.21, 0], time_hold=0.5)
car.delay(0.4)  
car.move([0, -0.09, 0], time_hold =0.5)
car.delay(2)
car.move([0, -0.11, 0], time_hold =0.7)
car.lane_time(0.2, 0.3)
car.delay(0.1)
''''''
car.delay(10)
car.lane_advance(0.2, value_l=0.012,value_h=0.018,times=1)   
car.lane_time(0.1, 0.29)
car.delay(1)
car.arm.do_motion_file("zuashiwu.json")
car.arm.set_grab(12, 60)    
car.arm.do_motion_file("left_down2.json")
for i in range(2):
    car.lane_advance(0.1, value_l=0.009,value_h=0.015,times=2)
    car.lane_time(0.3,0.4)
    #car.delay(2)
    #car.delay(0.5) 
    car.arm.do_motion_file("zuashiwu.json")
    car.arm.set_grab(12, 60)
    ''''''
    car.arm.set_rotate_angle(53, 0.5)
    car.delay(0.6)
    car.arm.set_grab(-15, 60)
    car.delay(0.3)
    car.arm.set_xyz(0, -0.11, 0.04, 0.2)
    car.arm.set_xyz(0, -0.11, 0.0, 0.2)
    car.arm.catch_box(0, -0.15, -0.035)''''''
    #car.arm.set_dis_xy(0.1, 0.06, 40)
    #car.delay(0.5)
    #car.arm.set_rotate_angle(0, 0.8)
    #car.delay(0.8)
    if i==0:
        car.arm.do_motion_file("right_down2.json")
    else:
        pass
        
#到达第二个人行道前停下
car.lane_cross(0.25)
car.lane_time(0.3, 1.05)
#左转
car.lane_turn(0.6, 1)
#到达放食物水S
car.lane_advance(0.3, value_l=0.01,value_h=0.02,times=1,sides=1)
car.arm.do_motion_file("33.json")
#到达第二个人行道前停下
car.lane_cross(0.4)
car.lane_time(0.3, 1.05)
# 到达水闸出进行任务
car.lane_advance(0.3, value_l=0.01,value_h=0.02,times=1,sides=1)
car.lane_time(0.3, 0.25)
car.arm.do_motion_file("water_door.json")
car.lane_cross(0.2)
car.lane_turn(0.3,-1)
car.crossing(0.2)
car.lane_time(speed=0.1, time_hold=1, dy_offset=0.25)
car.lane_turn(0.3,-1)
'''
#路口停
car.lane_cross(0.3)
car.lane_time(0.3,1.05)
car.lane_turn(1.2,1)#0.3大概45度，0.6大概90度
car.delay(15)