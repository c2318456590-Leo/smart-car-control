#!/usr/bin/python
# -*- coding: utf-8 -*-
import time
from car_wb import Car, logger
car = Car()

car.lane_advance(0.15, value_l=0,value_h=0.02,times=1,sides=0)

car.lane_time(0.1,0.6)


car.delay(100)
car.lane_cross(0.2)
car.crossing(0.2)
car.lane_turn(-1,0.5)
car.lane_cross(0.2)
car.crossing(0.2)
car.lane_turn(-1,0.5)
car.lane_cross(0.2)
car.lane_turn(1,1.2)
car.lane_cross(0.2)
car.crossing(0.2)
car.lane_turn(-1,0.5)
car.lane_cross(0.2)
car.crossing(0.2)
'''

#car.lane_advance (0.1, dy_offset=0.01, value_h=0.03,sides=0)
#car.lane_time(0.1,0.4)
# 在坐标处搜索人,返回人的坐标
x, y, z = car.find_peo(-0.03, 0.1, 0.05, 0.7)
# 去拿取救生圈
car.arm.set_xyz(0.18, 0.1, 0.1, 0.3)
#car.arm.do_motion_file("get_lifebelt2.json")
car.delay(0.5)
# 根据刚才的位置继续找人的位置
x, y, z = car.find_peo(x, y, z, 0.7)
car.arm.set_xyz(x, y+0.01, z, 0.5)
    # 放下救生圈
car.arm.set_grab(0, 90)
car.arm.release()
car.delay(0.4)
    # 初始化动作
car.arm.arm_init()'''