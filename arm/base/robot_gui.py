import time
import tkinter as tk
from tkinter import filedialog, messagebox
import json

import queue
import threading
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))) 
# 导入自定义log模块
from log_info import logger

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from robot_arm import RobotArm, read_json, save_json

def get_path_relative(file_name):
    local_dir = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(local_dir, file_name)

class GuiApp:
    def __init__(self):
        self.arm = RobotArm()
        self.root_win = tk.Tk()
        # self.root_win.title('Options')
        self.set_title()
        self.root_win.geometry('380x400')
        self.root_win.bind('<KeyPress>', self.on_key_press)
        self.new_action()
        self.selected_action_index = 0
        self.copy_index = None

        self.servo_enable = tk.BooleanVar()
        self.servo_enable.set(True)

        self.servo_queue = queue.Queue(10)
        self.offset_set = [0,0,0,0]
        self.angle_now = [0, 0, 0, 0]
        for i in range(4):
            self.angle_now[i] = self.arm.angle_now[i]


        self.create_menubar()
        self.create_action_frame()
        self.create_angle_frame()
        self.create_enable_frame()
        self.create_play_frame()

        self.create_offset_frame()

        self._play_flag = False
        self._stop_flag = False
        self.servo_thread = threading.Thread(target=self.update_servo_thread)
        self.servo_thread.daemon = True
        self.servo_thread.start()
        

        self.root_win.mainloop()
        self.close()

    def set_title(self, title=None):
        app = "ArmGui"
        if title is not None:
            app = app + "   " + title
        self.root_win.title(app)

    # 定义打开函数open_file,选择文件的目录
    def open_file(self):
        # 打开文件处理对象
        try:
            
            dir_now = os.path.abspath(os.path.dirname(__file__))
            self.file_path = filedialog.askopenfilename(initialdir=dir_now, filetypes=[("JSON files", "*.json")])
            # 使用json打开文件
            with open(self.file_path, 'r') as f:
                self.action_list = json.load(f)
                f.close()
            file_name = os.path.basename(self.file_path)
            self.set_title(file_name)
            logger.info("Open file {}".format(self.file_path))
        except Exception as e:
            logger.error(e)
            messagebox.showerror("Error", "Open file error")

    def new_action(self):
        # 新建一个20组5列的列表
        self.action_list = [[0 for i in range(5)] for j in range(20)]
        self.set_title("New")
        logger.info("new action")
        # print(self.action_list)

    def new_file(self):
        self.new_action()
        self.file_path = None

    def save_file(self):
        try:
            # 打开文件处理对象
            save_path = filedialog.asksaveasfilename(filetypes=[("JSON files", "*.json")])
            if len(save_path) < 5 or ".json" != save_path[-5:]:
                save_path = save_path + ".json"
            # 保存self.action_list到json文件
            with open(save_path, 'w') as f:
                json.dump(self.action_list, f)
                f.close()
            self.file_path = save_path
            file_name = os.path.basename(self.file_path)
            self.set_title(file_name)
            logger.info(save_path)
        except Exception as e:
            logger.error(e)
            messagebox.showerror("Error", "Save file error")
            self.file_path = None

    def create_enable_frame(self):
        self.enable_frame = tk.LabelFrame(self.root_win, text="enable")
        self.enable_frame.config(width=100, height=100)
        self.enable_box = tk.Checkbutton(self.enable_frame, text="enable", variable=self.servo_enable, command=self.on_enable_change)
        # self.enable_box = tk.Checkbutton(self.enable_frame, text="enable", variable=self.servo_enable)
        self.enable_box.pack()
        self.enable_frame.grid(row=2, column=1, sticky='nw')
        self.enable_box.select()

    def create_play_frame(self):
        self.play_frame = tk.LabelFrame(self.root_win, text="motion_state")
        self.play_frame.config(width=100, height=100)
        self.play_button = tk.Button(self.play_frame, text="play", command=self.play_action)
        self.play_button.pack()
        self.play_frame.grid(row=3, column=1, sticky='nw')
        
    def play_action(self):
        if self._play_flag:
            self._play_flag = False
            # print("stop")
            self.play_button.config(text="play")
        else:
            # print("play")
            # 播支后，将按钮变为停止
            self.play_button.config(text="stop")
            self._play_flag = True
            self.play_button.config(command=self.play_action)
            self.play_thread = threading.Thread(target=self.play_action_thread)
            self.play_thread.start()

    def play_action_thread(self):
        # print("targ start!!")
        for i in range(20):

            if self._play_flag is False:
                break
            if self.action_list[i] == [0, 0, 0, 0, 0]:
                break
            # logger.info("step{}".format(i))
            self.do_action(self.action_list[i])
        self._play_flag = False
        self.play_button.config(text="play")
        self.play_button.config(command=self.play_action)

    def delay(self, time_t):
        start_time = time.time()
        while time.time() - start_time < time_t:
            pass
        return

    def on_enable_change(self):
        logger.info("".format(self.servo_enable.get()))

    def create_menubar(self):
        menubar = tk.Menu(self.root_win)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label="Open", command=self.open_file)
        filemenu.add_command(label="New", command=self.new_file)
        filemenu.add_command(label="Save", command=self.save_file)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.root_win.quit)
        menubar.add_cascade(label="File", menu=filemenu)
        self.root_win.config(menu=menubar)
        
    def create_action_frame(self):
        self.list_frame = tk.LabelFrame(self.root_win, text="action")
        self.list_frame.config(width=40, height=400)
        # 创建20个的列表，列表可以滚动显示
        self.list_box = tk.Listbox(self.list_frame, width=20, height=20)
        self.list_box.pack(side=tk.LEFT, fill=tk.BOTH)
        self.scrollbar = tk.Scrollbar(self.list_frame, orient=tk.VERTICAL, command=self.list_box.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.list_box.config(yscrollcommand=self.scrollbar.set)
        self.list_frame.grid(row=0, column=0, rowspan=5)
        self.list_box.bind('<<ListboxSelect>>', self.on_option_selected)
        for i in range(20):
            self.list_box.insert(tk.END, f'Action {i}')
            self.list_box.itemconfig(i, bg='lightblue')
            self.list_box.itemconfig(i, fg='black')

    def create_angle_frame(self):
        self.angles_frame = tk.LabelFrame(self.root_win, text="angles")
        self.angles_frame.config(width=150, height=150)
        self.angles_frame.grid(row=0, column=1,sticky='n', rowspan=2)
        self.angle_list=[]
        self.angle_name = ["rotate", "big", "small", "grab", "time"]
        self.angle_var_list = []
        for i in range(5):
            label_tmp = tk.Label(self.angles_frame, text=self.angle_name[i])
            label_tmp.grid(row=i, column=0)

            servo_tmp = tk.StringVar()
            servo_tmp.set(0)
            # servo_tmp.
            # servo_tmp.trace_add("read", self.get_data)
            # servo_tmp.trace("w", self.get_data)
            self.angle_var_list.append(servo_tmp)
            _from = -150
            _to = 150
            if i==4:
                _from = 0
                _to = 20000
            angle_box = tk.Spinbox(self.angles_frame, from_=_from, to=_to, increment=1, width=10, textvariable=servo_tmp, command=self.get_data)

            # angle_box.setvar(str(0))
            angle_box.grid(row=i, column=1)
            # 者按下Enter时触发事件

            angle_box.bind("<Return>", self.get_data)
            angle_box.bind("<FocusOut>", self.get_data)
            # angle_box值在鼠标离开时失去focus
            self.angle_list.append(angle_box)
        
        for i in range(5):
            pass
            # self.angle_var_list[i].add()
            # self.angle_var_list[i].trace("w", self.get_data)
    def create_offset_frame(self):
        self.offset_frame = tk.LabelFrame(self.root_win, text="offset")
        self.offset_frame.config(width=150, height=150)
        self.offset_frame.grid(row=0, column=2,sticky='n', rowspan=2)
        self.offset_list=[]
        self.offset_name = ["rotate", "big", "small", "grab"]
        for i in range(4):
            label_tmp = tk.Label(self.offset_frame, text=self.offset_name[i])
            label_tmp.grid(row=i, column=0)

            servo_offset = tk.StringVar()
            servo_offset.set(0)
            angle_box = tk.Spinbox(self.offset_frame, from_=-10, to=10, increment=1, width=10, textvariable=servo_offset, command=self.get_offset)
            angle_box.grid(row=i, column=1)
            self.offset_list.append(angle_box)

    def on_key_press(self, event):
        # print(event.keycode)
        # print(event.keysym)
        # print(event.state)
        state_self = [4, 6, 12, 14]
        if event.state in state_self and event.keysym in ['c', 'C']:  # 67 is the ASCII value for 'C'
            logger.info("Ctrl+C was pressed")
            self.copy_index = self.selected_action_index
        elif event.state in state_self and event.keysym in ['v', 'V']:  # 86 is the ASCII value for 'v'and event.keysym == 'v' 
            logger.info('Ctrl+V was pressed')
            if self.copy_index != None:
                target_index = self.selected_action_index
                for i in range(5):
                    self.action_list[target_index][i] = self.action_list[self.copy_index][i]

                self.set_angle(self.action_list[target_index])
        elif event.state in state_self and event.keysym in ['s', 'S']:  # 83 is the ASCII value for 'S'
            logger.info('Ctrl+S was pressed')
            if self.file_path is not None:
                save_name = self.file_path
                with open(save_name, 'w') as f:
                    json.dump(self.action_list, f)
                    f.close()
                logger.info(save_name)
                

    def on_option_selected(self, event):
        try:
            self.selected_action_index = self.list_box.curselection()[0]
            angles = self.action_list[self.selected_action_index]
            # print("new angles", angles)
            self.set_angle(angles)
            # print(f"Selected item: {self.list_box.get(self.selected_action_index)}")
        except Exception as e:
            pass

    def check_angle_set(self, angle_set):
        for i in range(4):
            if angle_set[i] < -150 or angle_set[i] > 150:
                return False
        if angle_set[4]<0:
            return False
        return True
    
    def set_angle(self, angle_set):
        # print("set", angle_set)
        tmp_list = []
        for i in range(5):
            tmp_list.append(angle_set[i])
        for i in range(5):
            self.angle_var_list[i].set(tmp_list[i])
        # print("set", angle_set)
        if self.servo_enable.get():
            self.servo_queue.put(angle_set)
            # self.arm.to_angle(angle_set)
    def get_offset(self, *args):
        try:
            for i in range(5):
                self.offset_set[i] = int(self.offset_list[i].get())
        except Exception as e:
            pass

    def get_data(self, *args):
        # print(args)
        try:
            angle_set = []
            for i in range(5):
                angle_set.append(int(self.angle_list[i].get()))
            assert(self.check_angle_set(angle_set))
            if self.servo_enable.get():
                self.arm.set_servo_relative_four(angle_set)
            index = self.selected_action_index
            for i in range(5):
                self.action_list[index][i] = angle_set[i]
            # print(angle_set)
        except Exception as e:
            pass
    
    # 多线程后台更新舵机值
    def update_servo_thread(self):
        while True:
            if self._stop_flag:
                break
            if self.servo_queue.empty() == False:
                angle_set = self.servo_queue.get()
                # print(angle_set)
                time_t = angle_set[4]
                speed = []
                # print("angle_now:", end="")
                # print(self.angle_now)
                for i in range(4):
                    if time_t != 0:
                        speed.append((abs(angle_set[i] - self.angle_now[i]))*1000 / time_t / 3.5)
                        # tt = abs(angle_set[i] - self.angle_now[i])
                        # print(str(i) + ":" + str(tt))
                        self.angle_now[i] = angle_set[i]
                    else:
                        self.angle_now[i] = angle_set[i]
                        speed.append(50)
                self.arm.set_servo_relative_four(angle_set, speed)
            time.sleep(0.01)

    def do_action(self, angle_set):
        # print(angle_set)
        time_t = angle_set[4]
        angle_tmp = [0, 0, 0, 0]
        for i in range(4):
            if angle_set[i] != 0:
                angle_tmp[i] = angle_set[i] + self.offset_set[i]
            else:
                angle_tmp[i] = 0
        speed = []
        # print("angle_now:", end="")
        # print(self.angle_now)
        for i in range(4):
            if time_t != 0:
                if i == 0:
                    speed.append((abs(angle_tmp[i] - self.angle_now[i]))*1000 / time_t / 3.5 * 1.5*1.3)
                else:
                    speed.append((abs(angle_tmp[i] - self.angle_now[i]))*1000 / time_t / 3.5*1.3)
                # tt = abs(angle_set[i] - self.angle_now[i])
                # print(str(i) + ":" + str(tt))
                self.angle_now[i] = angle_tmp[i]
            else:
                self.angle_now[i] = angle_tmp[i]
                speed.append(50)
        self.arm.set_servo_relative_four(angle_tmp, speed)
        self.delay(float(time_t) / 1000 + 0.05)

    def save_options(self):
        options_data = {'Options': self.options, 'Values': self.values}
        with open('options.json', 'w') as f:
            json.dump(options_data, f)

    def close(self):
        self._stop_flag = True
        self.servo_thread.join()

if __name__ == '__main__':

    app = GuiApp()

