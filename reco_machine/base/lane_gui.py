# coding:utf-8
import numpy as np
import cv2
import tkinter as tk
from  PIL import Image, ImageTk,ImageShow
import os, sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from log_info import logger
# 添加本文件目录
sys.path.append(os.path.abspath(os.path.dirname(__file__))) 

def get_path_relative(*args):
    # 获取当前文件所在目录的绝对路径
    local_dir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(local_dir, *args)

class LaneConfig2:
    def __init__(self):
        self.config_path = get_path_relative("cfg", "lane_cfg.npz")
        cfg_params = np.load(self.config_path)
        # 参数获取
        self.get_cfg(**cfg_params)

    def get_cfg(self, hsv_threshold, transform_trapezoid, dst_size, r_rect, lane_info):
        # hsv阈值
        self.hsv_threshold = hsv_threshold
        # 映射变化
        self.transform_trapezoid = transform_trapezoid
        # 目标尺寸
        self.dst_size = dst_size
        # 输入方框
        self.r_rect = r_rect
        # 道路信息
        self.lane_info = lane_info

    def get_trapezoid_params(self):
        return self.transform_trapezoid, self.dst_size, self.r_rect
    
    def get_color_params(self):
        return self.hsv_threshold
    
    def get_lane_params(self):
        return self.lane_info

    def save_config(self, hsv_threshold, transform_trapezoid, dst_size, r_rect, lane_info):

        np.savez(self.config_path, hsv_threshold=hsv_threshold, transform_trapezoid=transform_trapezoid, dst_size=dst_size,
                 r_rect=r_rect, lane_info=lane_info)

    def save_cfg(self):
        np.savez(self.config_path, hsv_threshold=self.hsv_threshold, transform_trapezoid=self.transform_trapezoid, dst_size=self.dst_size,
                    r_rect=self.r_rect, lane_info=self.lane_info)
    
    def __str__(self) -> str:
        return f"hsv_threshold: {self.hsv_threshold}, transform_trapezoid: {self.transform_trapezoid}, dst_size: {self.dst_size}, r_rect: {self.r_rect}, lane_info: {self.lane_info}"
        
class LaneDetectGui:
    def __init__(self):

        self.lane_conf = LaneConfig2()
        self.transform_trapezoid, self.dst_size, self.r_rect = self.lane_conf.get_trapezoid_params()
        self.lane_info = self.lane_conf.get_lane_params()
        self.image_perspective = ImagePerspectiveT(self.transform_trapezoid, self.dst_size)

        self.lower, self.upper = self.lane_conf.get_color_params()
        # self.hsv_threshold = self.lane_conf.get_color_params()
        # print(self.lower, self.upper)
        self.color_detect = ImageColorSeg(self.lower, self.upper)
      
        self.root_win = tk.Tk()
        # self.colorset_win.geometry("660x370")
        
        self.persp_frame = tk.LabelFrame(self.root_win, text="perspective")
        self.persp_frame.config(width=330, height=400)
        self.persp_frame.grid(row=0, column=0, padx=10, pady=10)
        self.scale_pes_list = []
        self.perspect_init()

        self.color_frame = tk.LabelFrame(self.root_win, text="color")
        self.color_frame.config(width=330, height=400)
        self.color_frame.grid(row=0,column=1, padx=10, pady=10)
        self.scale_cor_list = []
        self.colorset_init()
        
    def colorset_bar_name_init(self):
        self.hue_min_bar = "HueMin"
        self.hue_max_bar = "HueMax"
        self.sat_min_bar = "SatMin"
        self.sat_max_bar = "SatMax"
        self.val_min_bar = "ValMin"
        self.val_max_bar = "ValMax"

    def colorset_init(self):
        self.colorset_bar_name_init()
        # 在self.colorset_win上用tk放置6个滑动条
        label_tile1 = ["色相", "对比度", "亮度"]
        for i in range(3):
            for j in range(3):
                if j == 0:
                    label = tk.Label(self.color_frame, text=label_tile1[i], width=5, height=2)
                    label.grid(row=i, column=j, padx=2)
                else:
                    to = 255
                    scale = tk.Scale(self.color_frame, from_=0, to=to, orient=tk.HORIZONTAL, width = 10)
                    if j==1:
                        scale.set(value=self.lower[i])
                    else:
                        scale.set(value=self.upper[i])
                    scale.grid(row=i,column=j, padx=3)
                    self.scale_cor_list.append(scale)
                    
        # 新建一个image控件
        # 新建一个空白图片大小320*240
        # 创建一个空白图像
        width, height = 320, 240
        # 新建一个空白图片
        self.blank_image1 = Image.new('RGB', (width, height), "black")
        self.image_color_seg = ImageTk.PhotoImage(self.blank_image1)
        self.image_label = tk.Label(self.color_frame, image=self.image_color_seg)
        self.image_label.grid(row=3, column=0, columnspan=3, padx=2, pady=2)
        # self.canvas_color = tk.Canvas(self.colorset_win, bg='#CDC9A5', height=240, width=320)
        # self.canvas_color.grid(row=3, column=0, columnspan=3, padx=2, pady=2)
    
    def save(self):
        print("save ok")
        hsv_threshold = np.array([self.lower, self.upper])
        self.lane_conf.save_config(hsv_threshold, self.transform_trapezoid, self.dst_size, self.r_rect, 
                                   self.lane_info)
        
    def perspect_bar_name_init(self):
        self.win_perspective_name = "perspective"
        self.top_width_per_bar = "top_width"
        self.height_per_bar = "height"
        self.lane_mid = "lane_center"
        self.lane_wide = "lane_wide"

    def perspect_init(self):
        # 透视变换参数名称初始化
        self.perspect_bar_name_init()
        btn1 = tk.Button(self.persp_frame, text="保存", width=10, height=2, command=self.save)
        btn1.grid(row=0, column=0, padx=2, pady=2)
        label_tile2 = ["视角转换", "道路信息"]
        for i in range(2):
            for j in range(3):
                if j == 0:
                    label = tk.Label(self.persp_frame, text=label_tile2[i], width=7, height=2)
                    label.grid(row=i+1, column=j, padx=2)
                else:
                    # 创建Scale
                    to = 255
                    if i==0:
                        if j == 0:
                            to = 320
                        else:
                            to = 240
                    else:
                        to = 80
                    scale = tk.Scale(self.persp_frame, from_=0, to=to, orient=tk.HORIZONTAL, width = 10)
                    if i == 0:
                        scale.set(value=self.r_rect[j-1])
                    else:
                        scale.set(value=self.lane_info[j-1])
                    scale.grid(row=i+1,column=j, padx=3)
                    self.scale_pes_list.append(scale)
        width, height = 320, 240
        # 新建一个空白图片
        self.blank_image2 = Image.new('RGB', (width, height), "black")
        self.image_tmp = ImageTk.PhotoImage(self.blank_image2)
        self.image_label_perspect = tk.Label(self.persp_frame, image=self.image_tmp)
        self.image_label_perspect.grid(row=4, column=0, columnspan=3, padx=2, pady=2)
        # self.canvas_perspect = tk.Canvas(self.perspect_win, bg='#CDC9A5', height=240, width=320)
        # self.canvas_perspect.grid(row=3, column=0, columnspan=3, padx=2, pady=2)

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

    def perspective_dis(self, image):
        self.image_tmp = ImageTk.PhotoImage(image)
        self.image_label_perspect.config(image=self.image_tmp)

    def get_perspective_bar(self):
        top_width = self.scale_pes_list[0].get()
        height = self.scale_pes_list[1].get()
        return top_width, height

    def get_lane_bar(self):
        lane_mid = self.scale_pes_list[2].get()
        lane_wide = self.scale_pes_list[3].get()
        return lane_mid, lane_wide

    @staticmethod
    def draw_lane_lines(image, lane_info):
        mid = lane_info[0] * 4
        width = lane_info[1] * 4
        # print(mid)
        # print(width)
        line_width = 4 * 4
        point_color = (255, 0, 0)
        thickness = 1
        line_type = 4
        image_dis = np.copy(image)
        lane1 = [(int(mid-width/2-line_width/2), 0), (int(mid-width/2+line_width/2), 239)]
        # print(lane1[0])
        cv2.rectangle(image_dis, lane1[0], lane1[1], point_color, thickness, line_type)
        lane2 = [(int(mid+width/2-line_width/2), 0), (int(mid+width/2+line_width/2), 239)]
        cv2.rectangle(image_dis, lane2[0], lane2[1], point_color, thickness, line_type)
        return image_dis

    def display(self, image):

        self.r_rect = self.get_perspective_bar()
        # print(r_rect)
        self.lane_info = self.get_lane_bar()
        perspective_image, self.transform_trapezoid, self.dst_size = self.image_perspective.\
            transform_set(image, self.r_rect[0],self.r_rect[1])
        image_perspective = self.draw_lane_lines(perspective_image, self.lane_info)
        image_perspective = cv2.cvtColor(image_perspective, cv2.COLOR_BGR2RGB)
        image_perspective = Image.fromarray(image_perspective)
        self.perspective_dis(image_perspective)

        self.lower, self.upper = self.get_color_bar()
        # print(lower, upper)
        mask = self.color_detect.get_mask(perspective_image, self.lower, self.upper)
        test = Image.fromarray(mask)
        # ImageShow显示图片
        # ImageShow.show(test)
        self.color_dis(test)
        key_v = None
        return key_v

    def update(self):
        image = self.image_update()
        image = cv2.resize(image, dsize=(320, 240))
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
        # self.transform_trapezoid = None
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
        # print
        # img_transformed = cv2.warpPerspective(image, self.transform_trapezoid, tuple(self.dst_image_size))
        img_transformed = self.transform(image)
        return img_transformed, self.transform_trapezoid, tuple(self.dst_image_size)

    def transform(self, image):  # 图像透视化处理
        image = cv2.warpPerspective(image, self.transform_trapezoid, tuple(self.dst_image_size))
        image = cv2.resize(image, dsize=(self.WIDTH, self.HEIGHT))
        return image


class ImageColorSeg:
    def __init__(self, hsv_low, hsv_high):
        # self.h_low, self.s_low, self.v_low = hsv_low
        # self.h_up, self.s_up, self.v_up = hsv_high
        self.lower = hsv_low
        self.upper = hsv_high

    def get_mask(self, image, lower_params=None, upper_params=None):
        hsv_img = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)  # 转换位HSV格式
        if lower_params is None:
            lower_params = self.lower
        if upper_params is None:
            upper_params = self.upper
        mask = cv2.inRange(hsv_img, lower_params, upper_params)  # 创建mask
        return mask


def up_image():
    path = get_path_relative("image_data", "0831135850.jpg")
    img_t = cv2.imread(path)
    img_t = cv2.resize(img_t, dsize=(320, 240))
    return img_t

from camera import Camera
cam = None
start = 0
def cam_update():
    global start, cam
    if start == 0:
        cam = Camera(2)
        start = 1
    img_t = cam.read()
    return img_t

def gui_set_threshold():
    global cam
    lane_gui = LaneDetectGui()
    lane_gui.set_image_func(cam_update)

    lane_gui.work()
    if cam is not None:
        cam.close()
    # cv2.rectangle(img_t, (20, 20), (40, 80), (255, 0, 0), 2, 2)
    # cv2.imshow("tt", img_t)
    # cv2.waitKey(0)
    # while True:
    #     key = lane_gui.display(img_t)
    #     if key == 27 or key == ord('q'):
    #         break
    # lane_gui.close()


if __name__ == "__main__":
    gui_set_threshold()
    # params_cfg = LaneConfig2()
    # print(params_cfg)
    # params_cfg.save_cfg()
    # params_cfg.save_config()
    # params_cfg.save_json()
