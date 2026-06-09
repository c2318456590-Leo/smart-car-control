# coding:utf-8

import os
import time
import platform


from ctypes import cdll, CDLL, c_ubyte, c_int, c_float, Structure, POINTER, create_string_buffer, sizeof
if platform.system() == "Windows":
    from ctypes import WinDLL

from typing import Tuple, List
# from scipy.stats import linregress
import cv2
import math
import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))) 
from log_info import logger
from camera import Camera
# 添加本文件目录 
sys.path.append(os.path.abspath(os.path.dirname(__file__))) 
from lane_gui import *


def get_path_relative(*args):
    # 获取当前文件所在目录的绝对路径
    local_dir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(local_dir, *args)

def cv_test(img_t):
    cv2.namedWindow('test', 0)
    cv2.resizeWindow("test", 320, 240)
    cv2.imshow("test", img_t)
    cv2.waitKey(1)


class LaneArg(Structure):
    _fields_ = [("num", c_int), ("point", c_ubyte * 60), ("gradient", c_float), ]

class CrossArg(Structure):
    _fields_ = [("cross_num", c_int), ("cross_line", c_int*5), ("point", c_ubyte*5),
                ("dis", c_ubyte*5), ("gradient", c_float*5)]
    
class LineArg(Structure):
    _fields_ = [("num", c_int), ("start_row", c_int), ("point", c_ubyte*60)]
    
class LinesArg(Structure):
    _fields_ = [("line_num", c_int), ("lines", LineArg*20)]

class CrossDataArg(Structure):
    _fields_ = [("cross_num", c_int), ("lines", LinesArg*10)]

class LaneInfo1:
    def __init__(self, lane_arg_p, cross_arg_p):

        self.lane_num = lane_arg_p[0].num
        self.lane_gradient = lane_arg_p[0].gradient
        self.lane_point = lane_arg_p[0].point[0]
        self.cross_num = cross_arg_p[0].cross_num
        self.cross_num_buf = cross_arg_p[0].cross_line
        self.cross_grad_buf = cross_arg_p[0].gradient
        self.cross_dis_buf = cross_arg_p[0].dis
        self.cross_point_buf = cross_arg_p[0].point

    def print(self):
        print("lane: line num:", self.lane_num, "grad:", self.lane_gradient, "point:", end="")
        print(self.lane_point)
        print("cross: cross num:", self.cross_num)
        for i in range(self.cross_num):
            print("cross:", i, "line num:", self.cross_num_buf[i], "cross dis:", self.cross_dis_buf[i],
                  "cross point:", self.cross_point_buf[i], "cross grad:", self.cross_grad_buf[i])

# 线处理类LineProcess
class LineProcess:
    def __init__(self, line_arg_p):
        self.num = line_arg_p.num
        self.start_row = line_arg_p.start_row
        self.line_point_y = np.array(line_arg_p.point)[:self.num]
        self.line_point_x = np.arange(self.start_row, self.start_row + self.num, 1)
    
    # 拟合结果函数和导数
    def get_line_func(self):
        degree = 1
        # 线性拟合
        '''
        slope, intercept, r_value, p_value, std_err = linregress(self.line_point_x, self.line_point_y)
        r_squared_linear = r_value**2
        if std_err < 0.015:
            degree = 1
        '''
        
        # 二次多项式拟合或者一次多项拟合, 根据degress进行拟合
        coefficients = np.polyfit(self.line_point_x[3:13], self.line_point_y[3:13], degree)
        # print(coefficients)
        # print(self.line_point_x,self.line_point_y)
        # 根据拟合方法函数得到函数和导数函数
        poly_func = np.poly1d(coefficients)
        dploy_func = np.poly1d(coefficients).deriv()
        return poly_func, dploy_func

    def get_line_d(self):
        # slope, intercept, r_value, p_value, std_err = linregress(self.line_point_x, self.line_point_y)
        # 系数
        coefficients = np.polyfit(self.line_point_x, self.line_point_y, 1)
        # print(coefficients)
        # print(self.line_point_x,self.line_point_y)
        # 根据拟合函数得到函数和导数函数
        poly_func = np.poly1d(coefficients)
        # dploy_func = np.poly1d(coefficients).deriv()
        # x坐标， 系数转角度， y坐标
        return self.line_point_x, np.arctan(coefficients), poly_func(self.line_point_x)

    def get_line_fit(self):
        poly_func, dpoly_func = self.get_line_func()
        x_fit = np.linspace(0, 80, 80)
        y_fit = poly_func(x_fit)
        dy_fit = dpoly_func(x_fit)
        return y_fit, np.arctan(dy_fit)
    
    def draw_line(self):
        import matplotlib.pyplot as plt
        poly_func = self.get_line_func()
        # 生成拟合曲线数据
        x_fit = np.linspace(0, 80, 80)
        y_fit = poly_func(x_fit)
        # 绘制原始数据点和拟合曲线
        plt.plot(x_fit, y_fit, label='Quadratic Fit')
        plt.legend()
        # 显示图形
        plt.show()
    
    def __str__(self) -> str:
        return "x:"+str(self.line_point_x) + ",y:"+str(self.line_point_y) + "\n"
    
    def __repr__(self) -> str:
        return self.__str__()

class LaneInfo:
    def __init__(self, error_y:List[float]=[0], error_angle:List[float]=[0], lane_side:int=0):
        self.error_y = error_y
        self.error_angle = error_angle
        self.lane_side = lane_side
        self.lane_side_last = self.lane_side
    
    def var_class_init(self):
        self.error_y_last = self.error_y
        self.error_angle_last = self.error_angle
        self.lane_side_last = self.lane_side
    
    def set_lane(self, error_y:List[float]=[0], error_angle:List[float]=[0], lane_side:int=0):
        if lane_side != 0:
            self.error_y = error_y
            self.error_angle = error_angle
            self.lane_side = lane_side
        else:
            self.lane_side = self.lane_side_last

    def result(self)->Tuple[List[float], List[float], int]:
        return self.error_y[0], self.error_angle[0], self.lane_side
    
    def __str__(self) -> str:
        return "lane err_y:{:.3f} err_angle:{:.3f} side:{}; ".format(self.error_y[0], self.error_angle[0], self.lane_side)

    def __repr__(self) -> str:
        return self.__str__()
    
class LinesProcess:
    def __init__(self, lines_arg_p=None):

        self.lines:List[LineProcess] = []
        if lines_arg_p is None:
            self.line_num = 0
        else:
            self.line_num = lines_arg_p.line_num
            for i in range(self.line_num):
                self.lines.append(LineProcess(lines_arg_p.lines[i]))
        self.lane_info = LaneInfo()

    def set_lines(self, lines_arg_p):
        self.line_num = lines_arg_p.line_num
        self.lines.clear()
        for i in range(self.line_num):
            self.lines.append(LineProcess(lines_arg_p.lines[i]))

    def get_lines(self)->List[LineProcess]:
        return self.lines
    
    def __str__(self) -> str:
        info_str = "line_num:" + str(self.line_num)
        i = 1
        for line in self.lines:
            info_str = info_str + "\nl"+str(i) + ":" + str(line)
            i = i + 1
        return info_str
    
    def y_info(self) -> str:
        y_info_str = ""
        for line in self.lines:
            y_info_str = y_info_str + str(line.line_point_y) + ","
        return y_info_str

    def process_cross(self):
        grad_list = []
        dis_list = []
        pos_list = []
        for line in self.lines:
            dis, ceo, pos = line.get_line_d()
            grad_list.append(ceo[0])
            dis_list.append(dis[0])
            pos_list.append(pos[0])
        return np.mean(pos_list), np.arctan(np.mean(grad_list)), np.mean(dis_list), len(self.lines)

    def get_lane(self):
        grad_list = []
        pos_list = []
        for line in self.lines:
            yfit, dyfit = line.get_line_fit()
            grad_list.append(dyfit)
            pos_list.append(yfit)
        return grad_list, pos_list
    
    def line2lane(self, lane_mid, lane_width, lane_dis)->LaneInfo:
        left_line = None
        right_line = None
        middle_line = None
        lane_side = 0
        
        if len(self.lines) == 0:
            self.lane_info.set_lane(lane_side=lane_side)
            return self.lane_info
        # 检测首先的是左线还有右线
        if self.lines[0].line_point_y[0] > lane_mid:
            right_line = self.lines[0].get_line_fit()
        else:
            left_line = self.lines[0].get_line_fit()

        # 根据获取的结果进行提取左右线
        for i, line in enumerate(self.lines, lane_mid):
            if i == 0:
                continue
            if right_line is not None and left_line is not None:
                break
            if line.line_point_y[0] < lane_mid and right_line is not None:
                tmp = line.get_line_fit()
                if lane_width * 0.7 < right_line[0][0] - tmp[0][0] < lane_width * 1.5:
                    left_line = tmp

            elif line.line_point_y[0] > lane_mid and left_line is not None:
                tmp = line.get_line_fit()
                if lane_width * 0.7 < tmp[0][0] - left_line[0][0] < lane_width * 1.5:
                    right_line = tmp

        # 根据左右线进行中线求解
        if left_line is not None and right_line is not None:
            x_arr = ((right_line[0] + left_line[0]) / 2 - lane_mid) * lane_dis
            anglar_arr = (right_line[1] + left_line[1]) / 2
            lane_side = 3
        elif right_line is not None:
            width = lane_width / math.cos(abs(right_line[1][0]))
            # width = self.lane_width
            x_arr =  (right_line[0] - width/2 - lane_mid + 1) * lane_dis
            anglar_arr = right_line[1]
            lane_side = 2
        elif left_line is not None:
            width = lane_width / math.cos(abs(left_line[1][0]))
            x_arr = (left_line[0] + width/2 - lane_mid + 1) * lane_dis
            anglar_arr = left_line[1]
            lane_side = 1
        middle_line = x_arr, anglar_arr, lane_side
        self.lane_info.set_lane(*middle_line)
        # 获取到的摄像头偏移值转为实际值
        return self.lane_info

    def print(self):
        print("line: line num:", self.line_num, end="")
        for line in self.lines:
            print(line)

class CrossInfo:
    def __init__(self):
        self.cross_num = 0
        self.crosses = []
    
    def set(self, err_x, err_y, err_angle, line_num):
        self.cross_num = self.cross_num + 1
        self.crosses.append([err_x, err_y, err_angle, line_num])

    def result(self)->List[List[float]]:
        return self.crosses

    def get_cross(self, index)->Tuple[float, float, float, int]:
        try:
            return self.crosses[index]
        except:
            return None

    def __str__(self) -> str:
        info_str = "cross num:" + str(self.cross_num)
        for i, cross in enumerate(self.crosses):
            info_str = info_str + "\n" + "cross:" + str(i) + " err_x:{:.3f} err_y:{:.3f} err_angle:{:.3f} line_num:{}; ".format(cross[0], cross[1], cross[2], cross[3])
        return info_str

    def __repr__(self) -> str:
        return self.__str__()

class CrossProcess:
    def __init__(self, cross_arg_p=None):
        self.crosses:List[LinesProcess] = []
        if cross_arg_p is None:
            self.cross_num = 0
        else:
            self.cross_num = cross_arg_p.cross_num
            for i in range(self.cross_num):
                self.crosses.append(CrossInfo(cross_arg_p.crosses[i]))

    def set_cross(self, cross_arg_p):
        self.cross_num = cross_arg_p.cross_num
        self.crosses.clear()
        for i in range(self.cross_num):
            self.crosses.append(LinesProcess(cross_arg_p.lines[i]).process_cross())

    def get_cross(self) -> List[LinesProcess]:
        return self.crosses

    # 线集合转为路口的结果
    def line2cross(self, lane_mid, cross_dis)->CrossInfo:
        cross_res = CrossInfo()
        if len(self.crosses) == 0:
            return cross_res
        
        for cross in self.crosses:
            cross_y = (cross[0] - lane_mid) * cross_dis 
            cross_anglar = cross[1]
            cross_x = cross[2] * cross_dis
            cross_line_num = cross[3]
            cross_res.set(cross_x, cross_y, cross_anglar, cross_line_num)
        return cross_res

    def __str__(self) -> str:
        info_str = "cross_num:" + str(self.cross_num)
        i = 1
        for cross in self.crosses:
            info_str = info_str + "\ncross"+str(i) + ":" + cross.y_info()
            i = i + 1
        return info_str

    
class Lane:
    HEIGHT = 60
    WIDTH = 80

    def __init__(self):
        # cfg_path = get_path_relative("lane_conf.npz")
        self.init()

    def init(self):
        lane_conf = LaneConfig2()
        # 透视变换参数
        transform_trapezoid, dst_size, r_rect = lane_conf.get_trapezoid_params()
        self.perspective = ImagePerspectiveT(transform_trapezoid, dst_size)
        # 二值化参数
        lower, upper = lane_conf.get_color_params()
        self.color_seg = ImageColorSeg(lower, upper)
        # 道路参数
        self.lane_info = lane_conf.get_lane_params()
        LANE_REAL_WIDTH = 0.3   # 道路实际宽度单位m
        self.lane_mid, self.lane_width = self.lane_info
        # 实际道路宽度转为像素的比例
        self.lane2real_ration = LANE_REAL_WIDTH / self.lane_width
        self.lane_lib_init()
        self.var_class_init()

    def var_class_init(self):
        self.lane_process = LinesProcess()
        self.cross_process = CrossProcess()

    def lane_lib_init(self):
        # 加载动态链接库lib
        lane_lib_name = "lane.so"
        lane_lib_debug_name = "lane_debug.so"
        if platform.system() == "Windows":
            lane_lib_name = "lane.dll"
            lane_lib_debug_name = "lane.dll"
        lane_lib_path = get_path_relative("lane_lib", lane_lib_name)
        lane_debug_lib_path = get_path_relative("lane_lib", lane_lib_debug_name)
        
        if platform.system() == "Windows":
            self.lane_c_lib = WinDLL(lane_lib_path, winmode=0)
            self.lane_c_debug_lib = WinDLL(lane_debug_lib_path, winmode=0)
        else:
            self.lane_c_lib = CDLL(lane_lib_path)
            self.lane_c_debug_lib = CDLL(lane_debug_lib_path)

        # uint8指针定义
        uint8_type = np.ctypeslib.ndpointer(c_ubyte)
        
        # 定义lane_wrap函数输入参数, lane_struct，现已弃用
        lane_buff = create_string_buffer(sizeof(LaneArg) * 1)
        self.lane_struct = POINTER(LaneArg)(lane_buff)

        # lane_wrap函数参数类型定义, 现已不用
        self.lane_c_lib.lane_wrap.argtypes = (uint8_type, POINTER(LaneArg), POINTER(CrossArg))
        self.lane_c_debug_lib.lane_wrap.argtypes = (uint8_type, POINTER(LaneArg), POINTER(CrossArg))
        
        # 定义line_wrap函数输入参数
        line_buf = create_string_buffer(sizeof(LinesArg) * 1)
        self.lane_lines_struct = POINTER(LinesArg)(line_buf)
        cross_buf = create_string_buffer(sizeof(CrossDataArg) * 1)
        self.cross_struct = POINTER(CrossDataArg)(cross_buf)

        # line_wrap函数参数类型定义
        self.lane_c_lib.line_wrap.argtypes = (uint8_type, POINTER(LinesArg), POINTER(CrossDataArg))
        self.lane_c_debug_lib.line_wrap.argtypes = (uint8_type, POINTER(LinesArg), POINTER(CrossDataArg)) 

        # 初始化
        self.lane_init()
    
    # 线宽范围2, 8, 5, 32, 10
    def lane_init(self, line_width:list=[2, 8], line_len_min:int=5):
        lane_width = self.lane_width
        cross_dis = int(lane_width / 7)   # 根据道路宽度5个人行道，加两个道路相除为人行道相距宽度
        self.lane_c_lib.lane_init.argtypes = (c_int, c_int, c_int, c_int, c_int)
        # 线宽小，线宽粗 线最小长度 道路宽 路口线距
        self.lane_c_lib.lane_init(line_width[0], line_width[1], line_len_min, lane_width, cross_dis)
        self.lane_c_debug_lib.lane_init.argtypes = (c_int, c_int, c_int, c_int, c_int)
        # 线宽小，线宽粗 线最小长度 道路宽 路口线距
        self.lane_c_debug_lib.lane_init(line_width[0], line_width[1], line_len_min, lane_width, cross_dis)

    # 获取道路结果，已放弃
    def get_lane_debug(self, mask):
        # cv2.imshow("mask", mask)
        self.lane_c_debug_lib.lane_wrap(mask, self.lane_struct, self.cross_struct)
        return LaneInfo1(self.lane_struct, self.cross_struct)
    
    def get_line(self, img_t):
        self.lane_c_lib.line_wrap(img_t, self.lane_lines_struct, self.cross_struct)
        # 设置对应的线类型存储到类中
        self.lane_process.set_lines(self.lane_lines_struct[0])
        self.cross_process.set_cross(self.cross_struct[0])
        return self.lane_process, self.cross_process
    
    # 线转换成路信息
    def line2lane(self, lane_lines:LinesProcess)->LaneInfo:
        left_line = None
        right_line = None
        middle_line = None
        lines = lane_lines.lines

        if len(lines) == 0:
            return middle_line
        if lines[0].line_point_y[0] > self.lane_mid:
            right_line = lines[0].get_line_fit()
        else:
            left_line = lines[0].get_line_fit()

        # 根据获取的结果进行判断左右线
        for i, line in enumerate(lines):
            if i == 0:
                continue
            if right_line is not None and left_line is not None:
                break
            if line.line_point_y[0] < self.lane_mid and right_line is not None:
                tmp = line.get_line_fit()
                if self.lane_width * 0.7 < right_line[0][0] - tmp[0][0] < self.lane_width * 1.5:
                    left_line = tmp

            elif line.line_point_y[0] > self.lane_mid and left_line is not None:
                tmp = line.get_line_fit()
                if self.lane_width * 0.7 < tmp[0][0] - left_line[0][0] < self.lane_width * 1.5:
                    right_line = tmp

        # 根据左右线进行中线提取
        if left_line is not None and right_line is not None:
            x_arr = ((right_line[0] + left_line[0]) / 2 - self.lane_mid) * self.lane2real_ration
            anglar_arr = (right_line[1] + left_line[1]) / 2
            middle_line = x_arr, anglar_arr, True
        elif right_line is not None:
            width = self.lane_width / math.cos(abs(right_line[1][0]))
            # width = self.lane_width
            x_arr =  (right_line[0] - width/2 - self.lane_mid + 1) * self.lane2real_ration
            anglar_arr = right_line[1]
            middle_line = x_arr, anglar_arr, False
        elif left_line is not None:
            width = self.lane_width / math.cos(abs(left_line[1][0]))
            x_arr = (left_line[0] + width/2 - self.lane_mid + 1) * self.lane2real_ration
            anglar_arr = left_line[1]
            middle_line = x_arr, anglar_arr, False
        # 获取到的摄像头偏移值转为实际值
        return LaneInfo(*middle_line)
    
    
    # 获取道路结果
    def get_lane_result(self, img_t)->Tuple[LaneInfo, CrossInfo]:
        # 转换成 320, 240分辨率
        img_t = cv2.resize(img_t, (320, 240))
        # 俯视图转鸟瞰图
        img_t = self.perspective.transform(img_t)
        # 鸟瞰图根据阈值二值化
        mask = self.color_seg.get_mask(img_t)
        # 分辨率调整到80 60
        mask = cv2.resize(mask, (80, 60))
        # 初步筛取获取道路线和人行道线
        lane_lines, cross_lines = self.get_line(mask)
    
        # print(cross_lines.crosses)
        # 根据人行道线组合获取人行道的结果
        cross_res = cross_lines.line2cross(self.lane_mid, self.lane2real_ration)

        lane_res = lane_lines.line2lane(self.lane_mid, self.lane_width, self.lane2real_ration)
        # 根据道路线组合获取道路组合的结果
        # lane_res = self.line2lane(lane_lines)
        # print(lane_res)
        return lane_res, cross_res

def take_photo():
    cap_t = cv2.VideoCapture(0)
    while True:
        _, image = cap_t.read()
        cv2.imshow("img_name", image)
        key = cv2.waitKey(1)
        if key == ord('p'):
            cam_name = time.strftime("%m%d%H%M%S") + ".jpg"
            cv2.imwrite(cam_name, image)


def gui_set_threshold():
    path = get_path_relative("image_data", "0831135850.jpg")
    img_t = cv2.imread(path)
    # cv2.imshow("test1", img_t)
    # cv2.waitKey(0)

    from camera import Camera
    cam = Camera(2)
    
    lane = Lane()
    while True:
        # lane.lane_wrap(img_t).print()
        img_t = cam.read()
        cv2.imshow("test1", img_t)
        key = cv2.waitKey(0)
        if key == ord('q') or key == 27:
            break

        lane_info,cross_info = lane.get_lane_result(img_t)
        # lane_info.result()
        # cross_info.get_info()
        # print(lane_info)
        # print(lane_info)
        # logger.info(lane_info)

        logger.info("lane {}".format(lane_info))
        logger.info("cross:{}".format(cross_info))
        # time.sleep(1)
    cam.close()
    cv2.destroyAllWindows()

def test():
    pass
    # path = get_path_relative("image_data", "0831135850.jpg")
    # img_t = cv2.imread(path)
    # cv2.imshow("test1", img_t)

if __name__ == "__main__":
    gui_set_threshold()