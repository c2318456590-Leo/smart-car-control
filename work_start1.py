#!/usr/bin/python

# -*- coding: utf-8 -*-

import time

from car_wb import Car, logger



car = Car()
car.lane_advance(0.3, value_l=0.01,value_h=0.02,times=1,sides=1)
car.delay(100)


def first():

    # 前进到左侧检测到东西

    car.lane_advance(0.3, value_h=3)



    car.move([0, 0.2, 0], time_hold=0.5)

    car.move([0, 0.15, 0], time_hold=0.45)

    

    car.delay(0.1)

    car.move([0, -0.1, 0], time_hold =0.3)

    car.delay(1)

    car.move([0, -0.2, 0], time_hold =0.4)



    # return

    # 前进到左侧检测到食物



    for i in range(3):

        car.lane_advance(0.2, value_h=10, dis_offset=0.045)

        car.arm.set_rotate_angle(52, 0.5)

        

        car.delay(0.6)

        car.arm.set_grab(-20, 60)

        car.delay(0.3)

        car.arm.set_xyz(0, -0.14, 0.04, 0.3)

        car.arm.set_xyz(0, -0.14, 0.0, 0.3)

        car.arm.catch_box(0, -0.15, -0.035)

        

        car.arm.set_dis_xy(0.1, 0.06, 40)

        car.delay(0.5)

        car.arm.set_rotate_angle(0, 0.8)

        car.delay(0.8)

        if i==0:

            car.arm.do_motion_file("left_down2.json")

        elif i==1:

            car.arm.do_motion_file("right_down2.json")

        else:

            pass



    car.lane_cross(0.3)

    car.crossing(0.3)

    car.lane_turn(1.2, 1)

    car.lane_advance(0.3, value_h=5,dis_offset=0.045)

    car.arm.set_rotate_angle(52, 0.5)

    car.delay(0.5)

    car.arm.set_xyz(0, -0.13, 0.04, 0.3)

    car.arm.set_xyz(-0.03, -0.18, 0.04, 0.3)

    car.arm.set_xyz(-0.03, -0.18, 0.0, 0.3)

    car.arm.release()



    # 放下一个球

    car.arm.set_dis_xy(0.1, 0.06, 40)

    car.delay(0.5)

    car.arm.do_motion_file("get_ball1.json")

    car.arm.set_xyz(0.02, -0.13, 0.04, 0.3)

    car.arm.set_xyz(0.03, -0.18, 0.04, 0.3)

    car.arm.set_xyz(0.03, -0.18, 0.0, 0.3)

    car.arm.set_grab(-5, 40)

    car.delay(0.3)

    car.arm.set_dis_xy_offset(-0.02, 0, 0.4)

    car.delay(0.4)

    car.arm.arm_init()

    # car.lane_advance(0.3, value_h=8, sides=2)



def second():

    # 

    car.lane_turn(1.2, 1)

    car.lane_cross(0.3)

    car.crossing(0.3, dis_offset=0.03)

    car.lane_turn(1.2, 1)



    car.lane_advance(0.3, value_h=8, sides=-1)

    car.move([0.3, 0, 0.8], time_hold=0.2)

    car.delay(0.1)

    car.arm.do_motion_file("save_peo1.json")



    car.lane_cross(0.3)

    car.arm.set_rotate_angle(50, 1)    # 方向转过去，准备后续任务

    car.crossing(0.3)



    car.lane_advance(0.3, value_h=5)    # 感应到左侧的建筑

    car.lane_time(0.3, 0.73)



    car.arm.set_dis_xy(0.12, 0.06, 40)

    car.delay(0.4)

    car.arm.set_dis_xy(0.12, -0.05, 40)

    car.delay(0.6)

    car.arm.release()

    car.delay(0.5)

    car.arm.set_dis_xy(0.10, 0.1, 40)



    # car.arm.do_motion_file("save_peo2.json")





def third():

    # 越过路口准备后续任务

    car.lane_cross(0.3)

    car.crossing(0.3)

    # 感应到旁边有人

    car.lane_advance(0.3, value_h=8, dis_offset=0.02)

    # 在坐标处搜索人

    x, y, z = car.find_peo(0, -0.15, 0.05, 0.7)

    # 去拿取救生圈

    car.arm.arm_init()

    car.delay(0.3)

    car.arm.set_rotate_angle(-48, 0.3)

    car.delay(0.6)

    car.arm.do_motion_file("get_lifebelt1.json")

    # 到位置附近

    car.arm.set_rotate_angle(48, 0.5)

    car.delay(1)

    # 根据刚才的位置继续找人的位置

    x, y, z = car.find_peo(x, y, z, 0.7)

    # 放下救生圈

    car.arm.release()

    car.delay(0.4)

    # 初始化动作

    car.arm.arm_init()

    

    



def fourth():

    car.lane_turn(1.2, -1)

    car.lane_time(-0.2,0.65)

    car.arm.do_motion_file("get_left.json")

    car.arm.set_xyz(0.18, -0.03, 0.04, 0.6)

    car.arm.set_xyz(0.18, -0.03, 0.0, 0.3)

    car.arm.release()



    # 放下一个球

    car.arm.set_dis_xy(0.1, 0.06, 40)

    car.delay(0.5)

    car.arm.set_rotate_angle(48, 0.3)

    car.delay(0.6)

    car.arm.do_motion_file("get_ball2.json")

    car.arm.set_rotate_angle(0, 0.3)

    car.delay(0.6)



    car.arm.set_xyz(0.18, 0.02, 0.04, 0.6)

    car.arm.set_xyz(0.18, 0.02, 0.0, 0.3)

    car.arm.set_grab(-5, 40)

    car.delay(0.3)

    car.arm.set_dis_xy_offset(-0.02, 0, 0.4)

    car.delay(0.4)

    car.arm.arm_init()





def fifth():

    # 穿过路右转

    car.lane_cross(0.3)

    car.crossing(0.3)

    car.lane_turn(1.2, -1)

    # 穿过路右转

    car.lane_cross(0.3)

    car.crossing(0.3)

    car.lane_turn(1.2, -1)

    

    car.lane_time(0.3, 1)

    # 到达水闸出进行任务

    car.lane_advance(0.3, value_h=8)

    car.lane_time(0.3, 0.3)

    car.arm.do_motion_file("water_door.json")



def sixth():

    car.lane_cross(0.3)

    car.crossing(0.3)

    car.lane_turn(1.2, -1)

    car.lane_advance(0.3, value_h=5, dy_offset=0.02)

    car.lane_time(0.3, 1, dy_offset=0.02, k_angle=1.15)

    car.arm.do_motion_file("set_flag3.json")

    car.arm.release()



def seventh():

    car.lane_advance(0.3, dy_offset=0.02, value_h=10,sides=-1)

    # 在坐标处搜索人,返回人的坐标

    x, y, z = car.find_peo(0, 0.15, 0.05, 0.7)

    # 去拿取救生圈

    car.arm.do_motion_file("get_lifebelt2.json")

    # 根据刚才的位置继续找人的位置

    x, y, z = car.find_peo(x, y, z, 0.7)

    car.arm.set_xyz(x, y+0.01, z, 0.5)

    # 放下救生圈

    car.arm.release()

    car.delay(0.4)

    # 初始化动作

    car.arm.arm_init()



def eighth():

    car.move([0.3, 0, 0.7], time_hold=1.1)

    car.lane_turn(1.2, -1)

    car.lane_end(0.2)

    car.move([0.2, 0, 0],time_hold=0.4)

    car.lane_turn(1.2, 1)

    car.cross_loc(0.05)



    car.arm.do_motion_file("get_right.json")

    car.arm.set_xyz(0.18, 0, 0.04, 0.6)

    car.arm.set_xyz(0.18, 0, 0.0, 0.3)

    car.arm.release()

    car.arm.arm_init()

    

def ninth():

    car.crossing(0.3, dis_offset=-0.02)

    car.lane_turn(1.2, -1)

    car.lane_cross(0.3,dy_offset=0.02)

    car.crossing(0.3, speed_omage=0.44)

    car.lane_turn(1.2, -1)

    x, y, z = car.find_peo(0.13, 0, 0.05, 0.7)

    car.arm.arm_init()

    car.arm.set_rotate_angle(-48, 0.3)

    car.delay(0.6)

    car.arm.do_motion_file("get_lifebelt3.json")

    car.arm.arm_init()



    car.arm.set_rotate_angle(0, 0.3)

    car.delay(0.6)

    logger.info("x:{}, y:{}, z:{}".format(x, y, z))

    x, y, z = car.find_peo(x, y, z, 0.7)

    car.arm.set_dis_xy_offset(-0.005, 0, 0.1)

    car.arm.delay(0.3)

    car.arm.release()

    car.delay(0.5)

    car.arm.arm_init()

    car.lane_end(0.25)

    car.move([0.25, 0, 0],time_hold=0.9)

    car.move([0.25, 0, 0.44], time_hold=1.1)

    # car.arm.arm_init()



def tenth():

    car.lane_cross(0.3, dy_offset=0.02)

    # car.arm.arm_init()



def eleven():

    time.sleep(1.5)

    programs = [first, second, third, fourth, fifth, sixth, seventh, eighth, ninth]

    for prog in programs:

        prog()



def debug():

    car.debug()



if __name__ == '__main__':



    program_list = [debug, first, second, third, fourth, fifth, sixth, seventh, eighth, ninth, tenth, eleven]

    car.manage(program_list)