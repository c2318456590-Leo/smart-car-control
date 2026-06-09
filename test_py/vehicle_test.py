#!/usr/bin/python3
# -*- coding: utf-8 -*-
# 添加上层目录
import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
# print(sys.path)
from car_wb import Car
# 创建一个MecanumBase对象
car = Car()

# 设置车轮速度
car.move([0.3, 0, 0], 1)
# car.set_pos_offset([0.2, 0.2, 0.5], 1)
print(car.get_odom())
car.close()
