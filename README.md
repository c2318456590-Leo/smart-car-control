# Smart Car Control System

智能车控制系统，包含机械臂控制、视觉识别、车辆控制等模块。

## 功能特性

- **车辆控制**: 串口通信、控制器封装
- **机械臂控制**: 多自由度机械臂动作控制
- **视觉识别**: 车道线检测、目标检测
- **C++ 扩展**: 车道线识别核心算法
- **日志系统**: 完整的日志记录

## 环境依赖

```
opencv-python
numpy
PyYAML
pyserial
```

## 目录结构

```
smart-car-control/
├── car_cfg.yaml              # 主配置文件
├── walk_lane.py              # 车道线行走
├── work_start.py             # 主程序入口
├── arm/                      # 机械臂控制模块
│   └── base/
│       ├── robot_arm.py       # 机械臂控制
│       ├── robot_gui.py       # 机械臂GUI
│       └── actions/          # 动作文件
├── camera/                   # 相机模块
├── vehicle/                  # 车辆控制模块
│   └── base/
│       ├── controller1.py     # 控制器1
│       ├── controller2.py     # 控制器2
│       └── serial_wrap.py     # 串口封装
├── reco_machine/             # 识别模块
│   └── base/
│       ├── lane_gui.py        # 车道线GUI
│       └── lane_lib/          # C++车道线库
└── tools/                    # 工具模块
```

## 使用方法

```bash
pip install -r requirements.txt
python work_start.py
```

## 配置说明

主要配置文件 `car_cfg.yaml` 包含:
- 车辆参数
- 机械臂参数
- 相机参数
