# coding:utf-8
import numpy as np
import cv2
import tkinter as tk
from tkinter import ttk
from  PIL import Image, ImageTk,ImageShow
# import PIL.ImageShow
import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))) 
from log_info import logger
# 添加本文件目录
sys.path.append(os.path.abspath(os.path.dirname(__file__))) 
from lane_gui import *


def get_path_relative(*args):
    # 获取当前文件所在目录的绝对路径
    local_dir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(local_dir, *args)

class ColorConfig:
    def __init__(self):

        self.config = get_path_relative("cfg", "color_conf.npz")
        try:
            np_wrap_params = np.load(self.config)
            # print(np_wrap_params)
            self.color_params = np_wrap_params["threshold"]  # 颜色阈值

        except Exception as e:
            logger.info(e)
            self.color_params = np.array([[[170, 100, 50], [180, 255, 255]], 
                                          [[0, 100, 50], [10, 255, 255]]])
            # HSV阈值低
            # HSV阈值高
            # self.lane_info = np.array([40, 38, 4])

    def get_color_params(self):
        return self.color_params

    def save_config(self, color_params):
        np.savez(self.config, threshold=color_params)


class ColorSegSetGui:
    def __init__(self):
        self.color_conf = ColorConfig()

        # self.lower, self.upper = self.color_conf.get_color_params()
        self.color_threshold = self.color_conf.get_color_params()
        # print(self.color_threshold)
        self.lower = self.color_threshold[0][0]
        self.upper = self.color_threshold[0][1]
        # print(self.lower, self.upper)
        self.color_detect = ImageColorSeg(self.color_threshold)

        self.hue_min_bar = "HueMin"
        self.hue_max_bar = "HueMax"
        self.sat_min_bar = "SatMin"
        self.sat_max_bar = "SatMax"
        self.val_min_bar = "ValMin"
        self.val_max_bar = "ValMax"
        # self.r_rect = np_wrap_params["e"]
        # self.top_width, self.height_t = self.r_rect
        # 新建一个tkinter的底层
        
        self.root_win = tk.Tk()
        # self.colorset_win.geometry("660x370")
        self.color_frame = tk.LabelFrame(self.root_win, text="color")
        self.color_frame.config(width=330, height=400)
        self.color_frame.grid(row=0,column=0, padx=10, pady=10)
        
        self.color_select_index = 0
        self.scale_cor_list = []
        self.colorset_init()
        
        
        # self.colorset_win.withdraw()
        # self.colorset_win = tk.Toplevel()
        # width, height = 320, 240
        # # 新建一个空白图片
        # self.blank_image = Image.new('RGB', (width, height), "black")
        # self.image_color_seg = ImageTk.PhotoImage(self.blank_image)
        # self.blank_image2 = Image.new('RGB', (width, height), "black")
        # self.image_tmp = ImageTk.PhotoImage(self.blank_image2)

    @staticmethod
    def get_b_list(self, list_length):
        list_tab = []
        for i in range(list_length):
            list_tab.append(str(i+1))
    
        return list_tab
    
    def colorset_init(self):
        # 在self.colorset_win上用tk放置6个滑动条
        label_tile1 = ["色相", "对比度", "亮度"]
        btn1 = tk.Button(self.color_frame, text="保存", width=10, height=2, command=self.save)
        btn1.grid(row=0, column=0)
        # 创建一个下拉框
        select_value = tk.StringVar()
        b_list = ttk.Combobox(self.color_frame, textvariable=select_value, state="readonly")

        self.b_list_value = ["hsv1", "hsv2"]
        b_list["values"] = tuple(self.b_list_value)

        b_list.grid(row=0, column=1)
        # b_list 创建选择事件
        b_list.bind("<<ComboboxSelected>>", self.select_color)
        for i in range(3):
            for j in range(3):
                if j == 0:
                    label = tk.Label(self.color_frame, text=label_tile1[i], width=5, height=2)
                    label.grid(row=i+1, column=j, padx=2)
                else:
                    
                    to = 255
                    if i == 0:
                        to = 180
                    scale = tk.Scale(self.color_frame, from_=0, to=to, orient=tk.HORIZONTAL, width = 10)
                    if j==1:
                        scale.set(value=self.lower[i])
                    else:
                        scale.set(value=self.upper[i])
                    scale.grid(row=i+1,column=j, padx=3)
                    self.scale_cor_list.append(scale)
                    
        # 新建一个image控件
        # 新建一个空白图片大小320*240
        # 创建一个空白图像
        width, height = 320, 240
        # 新建一个空白图片
        self.blank_image1 = Image.new('RGB', (width, height), "black")
        self.image_color_seg = ImageTk.PhotoImage(self.blank_image1)
        self.image_label = tk.Label(self.color_frame, image=self.image_color_seg)
        self.image_label.grid(row=4, column=0, columnspan=3, padx=2, pady=2)
        # self.canvas_color = tk.Canvas(self.colorset_win, bg='#CDC9A5', height=240, width=320)
        # self.canvas_color.grid(row=3, column=0, columnspan=3, padx=2, pady=2)
    
    def select_color(self, event):
        # 获取event事件的参数
        self.color_select_index = self.b_list_value.index(event.widget.get())
        # print(self.color_threshold[self.color_select_index])
        for i in range(3):
            for j in range(2):
                self.scale_cor_list[i*2+j].set(value=self.color_threshold[self.color_select_index][j][i])

    def save(self):
        logger.info("save ok")
        self.color_conf.save_config(self.color_threshold)


    def do_none(self, a):
        pass

    def get_color_bar(self):
        h_min = self.scale_cor_list[0].get()
        h_max = self.scale_cor_list[1].get()
        s_min = self.scale_cor_list[2].get()
        s_max = self.scale_cor_list[3].get()
        v_min = self.scale_cor_list[4].get()
        v_max = self.scale_cor_list[5].get()
        return np.array([h_min, s_min, v_min]), np.array([h_max, s_max, v_max])

    def color_dis(self, image):
        self.image_color_seg = ImageTk.PhotoImage(image)
        self.image_label.config(image=self.image_color_seg)

    def display(self, image):

        self.lower, self.upper = self.get_color_bar()
        self.color_threshold[self.color_select_index] = [self.lower, self.upper]
        # print(lower, upper)
        mask = self.color_detect.get_mask(image, self.color_threshold)
        test = Image.fromarray(mask)
        # ImageShow显示图片
        # ImageShow.show(test)
        self.color_dis(test)
        key_v = None
        return key_v

    def update(self):
        image = self.image_update()
        self.display(image)
        self.root_win.after(50, self.update)

    def set_image_func(self, func):
        self.image_update = func

    def work(self):
        self.update()
        self.root_win.mainloop()
        # tk.mainloop()

    def close(self):
        pass


class ImagePerspectiveT:
    WIDTH = 320
    HEIGHT = 240

    def __init__(self, transform_trapezoid, dst_image_size):
        self.transform_trapezoid = None
        self.more_pixel = 50
        self.dst_image_size = dst_image_size
        self.transform_trapezoid = transform_trapezoid

    def transform_set(self, img_t, top_width, height_t):
        bottom_width = 320

        image_width = self.WIDTH
        image_height = self.HEIGHT
        top_left_x = int((image_width - top_width) / 2)
        top_left_y = image_height - height_t
        top_right_x = image_width - top_left_x - 1
        top_right_y = top_left_y
        bottom_left_x = int((image_width - bottom_width) / 2)
        bottom_left_y = image_height - 1
        bottom_right_x = image_width - bottom_left_x - 1
        bottom_right_y = image_height - 1
        pts = [[top_left_x, top_left_y], [top_right_x, top_right_y], [bottom_right_x, bottom_right_y],
               [bottom_left_x, bottom_left_y]]
        test_img, transform_trapezoid, dst_image_size = self.for_point_transform(img_t, pts)
        test_img = cv2.resize(test_img, (320, 240))
        return test_img, transform_trapezoid, dst_image_size

    def for_point_transform(self, image, pts):
        d_rect = np.array([[0, pts[0][1]], [319, pts[1][1]], [319, 239], [0, 239]], dtype="float32")
        rect = np.array([[0, pts[0][1]], [319, pts[1][1]], [pts[1][0], 239], [pts[0][0], 239]], dtype="float32")
        rect = rect + np.array([0, self.more_pixel], dtype="float32")
        self.dst_image_size = [320, 240 + self.more_pixel]
        self.transform_trapezoid = cv2.getPerspectiveTransform(d_rect, rect)  # 梯形转换矩阵
        img_transformed = cv2.warpPerspective(image, self.transform_trapezoid, tuple(self.dst_image_size))
        return img_transformed, self.transform_trapezoid, tuple(self.dst_image_size)

    def image_perspective(self, image):  # 图像透视化处理
        image = cv2.warpPerspective(image, self.transform_trapezoid, tuple(self.dst_image_size))
        image = cv2.resize(image, dsize=(self.WIDTH, self.HEIGHT))
        return image


class ImageColorSeg:
    def __init__(self, color_threshold):
        # self.h_low, self.s_low, self.v_low = hsv_low
        # self.h_up, self.s_up, self.v_up = hsv_high
        # self.lower = hsv_low
        # self.upper = hsv_high
        self.color_threshold = color_threshold
        # print(self.lower)
        # print(self.upper)

    def get_mask(self, image, color_threshold = None):
        # print(image.shape)
        hsv_img = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)  # 转换位HSV格式
        if color_threshold is None:
            color_threshold = self.color_threshold
        mask = None
        for lower, upper in color_threshold:
            mask_tmp = cv2.inRange(hsv_img, lower, upper)  # 各颜色通道进行获取mask
            if mask is None:
                mask = mask_tmp.copy()
            else:
                mask = mask + mask_tmp
        # mask = cv2.inRange(hsv_img, lower_params, upper_params)  # 创建mask
        return mask

    def get_rect(self, mask, area_min=1000):
        mask = cv2.erode(mask, None, iterations=2)
        mask = cv2.dilate(mask, None, iterations=2)

        contours = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
        box = []
        # print(contours)
        if len is not None and len(contours) != 0:

            for contour in contours:
                if contour is not None:
                    try:
                        # print("---------------------------")
                        area_value = abs(cv2.contourArea(contour, True))
                        # print(area_value)
                        if area_value > area_min:
                            # cv2.drawContours(image, contour, -1, (0, 0, 255), 2)
                            
                            # 最大外接矩形
                            (x, y, w, h) = cv2.boundingRect(contour)
                            box.append([int(x), int(y), int(w), int(h)])
                            # return int(x), int(y), int(w), int(h)
                            # cv2.rectangle(image, (x, y), (x + w, y + h), (0, 0, 255), 3)
                    except Exception as e:
                        logger.error(e)
                        # print(e)
            return box
        else:
            return box
            # contour = max(contours, key=cv2.contourArea)
            # if contour is not None:
            #     (x, y, w, h) = cv2.boundingRect(contour)
            #     return int(x), int(y), int(w), int(h)
            # else:
            #     return None

    def get_box(self, image, area_min=1000):
        mask = self.get_mask(image)
        boxs = self.get_rect(mask, area_min)
        return boxs
    
    def get_test(self, image):
        mask = self.get_mask(image)
        boxs = self.get_rect(mask, 600)
        if len(boxs) != 0:
            for box in boxs:
        
                # 画方框
                cv2.rectangle(image, (box[0], box[1]), (box[0] + box[2], box[1] + box[3]), (0, 0, 255), 3)
                # print(box[0]+box[2]/2, box[1]+box[3]/2)
        return image
        
class ColorDetect:
    def __init__(self):
        self.color_conf = ColorConfig()
        self.color_threshold = self.color_conf.get_color_params()
        self.color_detect = ImageColorSeg(self.color_threshold)

    def detect(self, image):
        boxs = self.color_detect.get_box(image)
        return boxs


def up_image():
    path = "111.jpg"
    img_t = cv2.imread(path)
    img_t = cv2.resize(img_t, dsize=(320, 240))
    return img_t

from camera import Camera
cam = None
start = 0
def cam_update():
    global start, cam
    if start == 0:
        cam = Camera(4)
        start = 1
    img_t = cam.read()
    return img_t

def gui_set_threshold():
    global cam
    color_gui = ColorSegSetGui()
    color_gui.set_image_func(cam_update)
    color_gui.work()
    if cam is not None:
        cam.close()

import time
def color_test():
    cam = Camera(4)
    # try
    # print(self.lower, self.upper)
    color_detect = ColorDetect()
    while True:
        image_tmp = cam.read()
        boxs = color_detect.detect(image_tmp)
        if len(boxs) != 0:
            for box in boxs:
                # print(box)
                # 画方框
                cv2.rectangle(image_tmp, (box[0], box[1]), (box[0] + box[2], box[1] + box[3]), (0, 0, 255), 3)
        cv2.imshow("red_identify", image_tmp)
        key = cv2.waitKey(1)
        if key == 27 or key == ord('q'):
            break
        time.sleep(0.03)
    cam.close()

if __name__ == "__main__":
    color_test()
    gui_set_threshold()
