import tkinter as tk
import time
import os, sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))) 
# 导入自定义log模块
from log_info import logger

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from robot_arm import RobotArm, read_json, save_json

def get_path_relative(*args):
    
    local_dir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(local_dir, *args)

class AdoptArm:
    def __init__(self) -> None:
        self.file_path = get_path_relative("arm_cfg.json")
        self.json_data = read_json(self.file_path)

        self.angle_init = tuple(self.json_data["init"])
        logger.info("init angle".format(self.angle_init))
        self.arm_t = RobotArm()

        self.angle_set = self.json_data["init"]
        self.arm_t.set_arm_servo(*self.angle_set[:3], speed=40)
        time.sleep(0.5)
        # logger.info(self.angle_set[3])
        self.arm_t.set_grab_servo(self.angle_set[3], 40)

        self.root = tk.Tk()
        self.root.title("robot adopt")
        self.root.geometry('300x200+300+300')

        # 四个名字
        self.servo_name = ["rotate", "big", "small", "grab"]
        self.create_servo_ctl()
        self.root.mainloop()

    def create_servo_ctl(self):
        # 循环四个进行创建
        self.servo_ctls = []
        for i in range(len(self.servo_name)):
            label_tmp = tk.Label(self.root, text=self.servo_name[i])
            label_tmp.grid(row=i, column=0)

            servo_tmp = tk.StringVar()
            servo_tmp.set(0)
            spinbox_tmp = tk.Spinbox(self.root, from_=-180, to=180, increment=1, width=10, command=self.get_data, textvariable=servo_tmp)
            spinbox_tmp.grid(row=i, column=1)
            self.servo_ctls.append(spinbox_tmp)
        

    def get_data(self):
        # print("rotate", rotate.get(), "big", big.get(), "small", small.get(), "grab", grab.get())
        for i in range(len(self.servo_name)):
            self.angle_set[i] = self.angle_init[i] - int(self.servo_ctls[i].get())

            logger.info("{}, {}".format(self.servo_name[i], self.angle_set[i]))

            self.json_data["init"][i] = int(self.angle_set[i])

        self.arm_t.set_arm_servo(self.angle_set[0], self.angle_set[1], self.angle_set[2], speed=40)
        self.arm_t.set_grab_servo(self.angle_set[3], 40)
        save_json(self.file_path, self.json_data)


if __name__ == "__main__":
    AdoptArm()