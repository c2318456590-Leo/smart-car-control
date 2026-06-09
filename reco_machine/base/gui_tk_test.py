# coding:utf-8
import tkinter as tk
from PIL import Image, ImageTk

class ImageWindows:
    def __init__(self):
        self.window1 = tk.Tk()
        self.window2 = tk.Tk()

        self.image_tk1 = None
        self.image_tk2 = None
        
        self.label1 = tk.Label(self.window1)
        self.label2 = tk.Label(self.window2)
        
        self.display_blank_images()

    def display_blank_images(self):
        image1 = Image.new('RGB', (400, 300), 'white')
        self.image_tk1 = ImageTk.PhotoImage(image1)
        self.label1.config(image=self.image_tk1)
        self.label1.pack()

        self.window1.update()  # 刷新窗口

        image2 = Image.new('RGB', (400, 300), 'white')
        self.image_tk2 = ImageTk.PhotoImage(image2)
        self.label2.config(image=self.image_tk2)
        self.label2.pack()

        self.window2.update()  # 刷新窗口

        def run(self):
            self.window1.mainloop()
            self.window2.mainloop()

# 创建ImageWindows对象
image_windows = ImageWindows()

# 启动两个窗口的Tkinter主循环
image_windows.run()