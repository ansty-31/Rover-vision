# 水下机器人视觉系统

基于双目视觉的水下机器人感知系统，集成**三维重建**、**目标识别**、**双目测距**和**视频录制**四大功能。

# 获取代码
```bash
git clone --recursive https://github.com/ansty-31/Rover-vision.git
```

## 项目结构

```
.
├── gaussian-3d-reconstruction/         # 三维重建 — 基于 3D Gaussian Splatting
│   ├── README.md               #   子项目文档
│   ├── requirements.txt        #   依赖列表
│   ├── run.py                  #   一键式工作流
│   ├── train_one.py            #   改进训练脚本
│   ├── convert_fix.py          #   改进 COLMAP 转换器
│   ├── conver_one.py           #   改进 COLMAP 转换器
│   ├── pre_deal.py             #   视频帧提取
│   ├── pre_process.py          #   帧预处理
│   ├── viewer.py               #   结果查看器
│   └── gaussian-splatting/     #   官方 3DGS 源码（Git Submodule）
├── Rover-Panel/                # 视频录制与双目测距 — 树莓派上位机
│   ├── README.md               #   子项目文档
│   ├── requirements.txt        #   依赖列表
│   └── top/                    #   核心代码
└── underwater-object-detection/                     # 目标识别 — 基于 YOLOv8
    ├── README.md               #   子项目文档
    ├── requirements.txt        #   依赖列表
    ├── train.py                #   训练脚本
    ├── detect.py               #   推理脚本
    └── download_weights.sh     #   权重下载脚本
```

## 模块概览

### 三维重建 (gaussian-3d-reconstruction)

基于 [3D Gaussian Splatting](https://github.com/graphdeco-inria/gaussian-splatting) 官方实现，针对水下双目视觉场景进行了改进：

- **三种工作流**：官方标准流程、优化快速流程、一键式自动化流程
- **双目友好**：支持视频交错帧提取，适配双目相机输入
- **上游依赖**：COLMAP（运动恢复结构）、SIBR（交互式查看器）
- 详见 [`gaussian-3d-reconstruction/README.md`](gaussian-3d-reconstruction/README.md)

### 视频录制与双目测距 (Rover-Panel)

上位机控制系统，提供视频采集、双目测距和机器人遥控功能：

- **双目 SGBM 测距**：基于 OpenCV 的半全局块匹配立体匹配算法
- **视频录制**：基于 ffmpeg 的无损流复制，支持多路摄像头并发录制
- **遥控控制**：游戏手柄 → STM32 指令转换，通过串口控制机器人
- **上游参考**：[Rover-Panel 完整版](https://github.com/laplace-oo/Rover-Panel.git)（含 Web UI）
- 详见 [`Rover-Panel/README.md`](Rover-Panel/README.md)

### 目标识别 (underwater-object-detection)

基于 [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) 的目标检测模块：

- 支持 YOLOv8 全系列模型（nano ~ xlarge）
- 针对水下目标（如螃蟹等）进行了训练
- 轻量级封装，纯调用官方 API
- 详见 [`underwater-object-detection/README.md`](underwater-object-detection/README.md)

## 环境说明

三个子项目各自使用独立的 conda 虚拟环境，互不冲突：

| 子项目 | conda 环境名（可参考） | Python 版本 | 关键依赖 |
|--------|-------------|------------|---------|
| gaussian-3d-reconstruction | `3dgs` | — | CUDA, COLMAP, SIBR |
| Rover-Panel | `mate3.7` | 3.7（建议） | OpenCV, ffmpeg, pygame |
| yolov8 | `yolov8` | — | ultralytics |

各环境的详细依赖见对应目录下的 `requirements.txt`。

## 引用与致谢

本项目引用或基于以下开源项目：

| 项目 | 用途 | 许可证 |
|------|------|--------|
| [graphdeco-inria/gaussian-splatting](https://github.com/graphdeco-inria/gaussian-splatting) | 三维重建核心算法 | 原始许可证 |
| [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) | 目标检测模型 | AGPL-3.0 |
| [laplace-oo/Rover-Panel](https://github.com/laplace-oo/Rover-Panel.git) | Rover-Panel 上游参考 | — |

各子模块内的 Git Submodule（如 simple-knn、diff-gaussian-rasterization 等）归属原项目，版权归原作者所有。

## 快速开始

1. 根据需求选择对应子项目
2. 配置对应的 conda 环境
3. 参照各子项目 README 中的快速开始章节

> 详细的安装和运行指南请查看各子项目目录下的 README.md。
