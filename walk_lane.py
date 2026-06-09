#!/usr/bin/python

# -*- coding: utf-8 -*-
import time
from car_wb import Car

car = Car()
#加点注释的都是动作
#取水
#car.lane_time(0.3, 2)#取水的
'''
car.lane_time(0.2,3.2)
car.move([0, 0.12, 0], time_hold=1)
car.delay(1)  
car.move([0, -0.07, 0], time_hold =0.5)
car.delay(3)
car.move([0, -0.13,0], time_hold =0.6)

car.lane_time(0.1,0.6)

#加第一个放左
car.lane_advance(0.1, value_l=0.007,value_h=0.025,times=2,sides=1)

car.lane_time(0.1,0.36)
car.move([0, -0.15, 0], time_hold=0.3)
car.delay(0.5)


car.arm.do_motion_file("555.json")
car.move([0, 0.15, 0], time_hold=0.3)
car.lane_time(0.1,0.4)
#加第二个放右
car.lane_advance(0.1, value_l=0.007,value_h=0.025,times=1,sides=1)
car.lane_time(0.1,0.36)
car.move([0, -0.15, 0], time_hold=0.3)
car.delay(3)
car.arm.do_motion_file("666.json")
car.move([0, 0.15, 0], time_hold=0.3)
#car.delay(3)
car.lane_time(0.1,0.5)
#加第三个放左
#car.move([0, -0.15, 0], time_hold=0.3)
car.lane_advance(0.1, value_l=0.007,value_h=0.025,times=1,sides=1)
car.lane_time(0.1,0.36)
car.move([0, -0.15, 0], time_hold=0.3)
car.delay(3)
car.arm.do_motion_file("抓食物2.json")
car.move([0, 0.15, 0], time_hold=0.3)
car.delay(10)


#第一个台
car.lane_cross(0.2) #|
car.crossing(0.2)   #|
#car.lane_turn(1,0.6)

car.lane_advance(0.2, value_l=0.01,value_h=0.02,times=1,sides=1)

car.lane_time(0.1,0.4)



car.arm.do_motion_file("zhuiqv.json")

car.delay(1)
#夹第二个台

car.lane_cross(0.2) #|
car.crossing(0.2)   #|
#car.lane_turn(-1, 1.2)



car.lane_cross(0.2)
car.crossing(0.2)   #|
car.lane_cross(0.2)
car.lane_turn(1, 1.2)
car.delay(1)


car.arm.do_motion_file("左边取食物.json")


car.delay(1)
#掉头到第一个路口右转

#car.lane_time(0.3,2.8)

#car.lane_turn(-1.1, 0.55)

#第三个太

car.lane_cross(0.2)
car.crossing(0.2)
car.lane_turn(-1,0.6)
car.lane_cross(0.2)
car.crossing(0.2)


car.lane_advance(0.2, value_l=0.01,value_h=0.015,times=1,sides=0)

car.lane_time(0.1,0.1)



car.arm.do_motion_file("左边取食物放右.json")


car.delay(1)

#路口左转救人

car.lane_cross(0.2)
car.crossing(0.2)

car.lane_turn(1.1, 0.55)

car.lane_advance(0.15, value_l=0,value_h=0.02,times=1,sides=0)

car.lane_time(0.1,0.6)



car.arm.do_motion_file("yityuanjiuren.json")


car.delay(1)
#送医院

#car.armset_grab(16, 60)
car.delay(1)
car.lane_cross(0.2)

car.lane_time(0.2,4.5)#医院
car.delay(1)


car.arm.do_motion_file("dingmentou.json")


#在路口左转

car.lane_cross(0.2)

car.crossing(0.2)

car.lane_turn(1.1, 0.55)

#在路口右转

car.lane_cross(0.3)

car.lane_time(0.3,1)

car.lane_turn(-1.1, 0.55)

#加水坝

car.lane_advance(0.3, value_l=0.01,value_h=0.015,times=1,sides=1)

car.lane_time(0.1,0.2)

car.arm.do_motion_file("water_door.json")
'''

#跑圈
car.delay(1)
car.lane_cross(0.1)
car.crossing(0.1)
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

car.delay(1)


#若是食物放此处那就用左边取食物加水这个动作即可
#car.lane_time(0.1,2)
car.lane_cross(0.1)
car.lane_turn(1,1.2)
#car.delay(2)
car.lane_cross(0.1)
car.crossing(0.1)
car.lane_turn(-1,0.5)
car.lane_cross(0.2)
car.crossing(0.2)
#此处粒旗帜点2
#car.domotion()
#car.domotion()
car.lane_turn(-1,0.5)
#从圈出来了
car.lane_time(0.2,4.5)
car.lane_turn(-1.2,0.6)
car.delay(2)
#car.lane_time(0.3,2.8)
