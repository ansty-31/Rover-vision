# Rover-Panel — 视频录制与双目测距

树莓派上位机控制系统，提供水下机器人的视频采集、双目立体测距和遥控功能。

> 本项目是 [laplace-oo/Rover-Panel](https://github.com/laplace-oo/Rover-Panel.git) 的功能精简版，移除了 UI，保留核心算法和控制逻辑。

## 项目结构

```
.
├── top/
│   ├── recorder.py              # 视频录制器（ffmpeg 流复制）
│   ├── recorder_main.py         # 录制器命令行入口
│   ├── sgbm.py                  # 双目 SGBM 立体测距
│   ├── re_control.py            # 游戏手柄 → STM32 遥控指令
│   ├── control_server.py        # TCP 网络控制客户端
│   ├── depth_http_decoder.py    # 深度图 HTTP 解码
│   └── config.py                # 摄像头与网络配置
├── requirements.txt
└── README.md
```

## 功能模块

### 1. 视频录制（`recorder.py` + `recorder_main.py`）

基于 ffmpeg 的无损流复制，支持多路摄像头并发录制：

```bash
python recorder_main.py
# 交互式选择摄像头（0-2），启动/停止录制
```

- 从 HTTP MJPEG 流采集视频
- 直接复制 H.264 码流，无转码损失
- 网络中断检测与自动停录

### 2. 双目 SGBM 测距（`sgbm.py`）

基于 OpenCV 半全局块匹配（SGBM）的立体视觉测距：

```
输入图像(2560×720) → 切割左右目 → 畸变校正 → SGBM 立体匹配 → 3D 点云 → 点击测距
```

- 硬件参数已标定（基线约 60mm，1280×720）
- 鼠标点击画面任意点，实时输出 XYZ 坐标和距离（单位：米）
- 双目相机标定参数内嵌在脚本中
- 视频或图片路径加载，需在代码里调试

### 3. 遥控控制（`re_control.py` + `control_server.py`）

游戏手柄 → STM32 控制指令的协议转换：

```
手柄摇杆/按钮 → 量化编码(0-255) → 11字节控制帧 → 串口/UART → STM32
```

- 支持 8 轴 + 12 按钮的通用游戏手柄
- 控制帧协议：`[0xA5] [摇杆×4] [滚轮] [按钮组×2] [保留×3]`

### 4. 深度图解码（`depth_http_decoder.py`）

从树莓派 HTTP 接口获取深度传感器数据的轻量客户端。

## 系统架构

```
┌──────────────────────────────────┐
│   上位机 (Python 3.7+)           │
├──────────────────────────────────┤
│  Rover-Panel/top/               │
│  ├─ recorder.py       HTTP 摄像头流采集
│  ├─ sgbm.py           双目测距计算
│  ├─ re_control.py     手柄输入读取
│  └─ recorder_main.py  控制逻辑编排
└──────────────┬───────────────────┘
               │ 树莓派端
               ▼
┌──────────────────────────────────┐
│   STM32 MCU (C 嵌入式)           │
│   电机驱动 / 传感器读取 / 反馈    │
└──────────────────────────────────┘
```

## 环境配置

### 系统依赖

```bash
sudo apt install ffmpeg
```

### Python 环境

```bash
conda create -n mate3.7 python=3.7
conda activate mate3.7
pip install -r requirements.txt
```

## 配置修改

首次使用前，按实际情况修改 `top/config.py`：

```python
# 修改为树莓派实际 IP
__4B_RASPI_IP = '192.168.x.x'

# 修改为实际摄像头流地址
__STREAM_URL = [
    "http://<IP>:8080/stream",   # 前置
    "http://<IP>:8081/stream",   # 双目
    "http://<IP>:8082/stream"    # 后置
]
```

双目相机参数（`top/sgbm.py` 第 14-27 行）更换摄像头时需重新标定。

## 与上游项目的关系

| 方面 | 本项目 | 上游 |
|------|--------|------|
| 仓库 | ansty-31/Rover-Panel | [laplace-oo/Rover-Panel](https://github.com/laplace-oo/Rover-Panel.git) |
| 定位 | 无 UI、纯功能实现 | 完整 Web 上位机 |
| 关系 | 功能精简版 | 功能完整版（平行开发） |

## 快速开始

1. 修改 `top/config.py` 中的 IP 地址和摄像头配置
2. 确认树莓派摄像头流可访问：`ffplay http://<IP>:8080/stream`
3. 启动录制：`python top/recorder_main.py`
4. 双目测距：`python top/sgbm.py`
5. 遥控功能：连接手柄后运行 `python top/control_server.py`
