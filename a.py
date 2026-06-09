#!/usr/bin/python
# -*- coding: utf-8 -*-
import time
from car_wb import Car

car = Car()
#跑圈
car.lane_cross(0.2)
car.crossing(0.2)
car.lane_turn(-1,0.5)
#car.lane_advance(0.3, value_l=0.01,value_h=0.015,times=1,sides=0)#此处粒旗帜点位1
#car.lane_time(0.2,5)
#car.lane_time(0.3,10)
#是否去右边不去注释
#car.lane_time(0.1,3)
car.lane_cross(0.2)
#car.lane_turn(-1,0.2)
car.crossing(0.2)
car.lane_turn(-1,0.5)
#若是食物放此处那就用左边取食物加水这个动作即可
car.lane_cross(0.2)
car.lane_turn(1,1.2)

car.lane_cross(0.2)
car.crossing(0.2)
car.lane_turn(-1,0.5)
car.lane_cross(0.2)
car.crossing(0.2)
#此处粒旗帜点2
#car.domotion()
#car.domotion()
car.lane_turn(-1,0.5)
#从圈出来了
car.lane_time(0.2,5)
car.lane_turn(-1.2,0.6)
car.lane_time(0.3,2.8)