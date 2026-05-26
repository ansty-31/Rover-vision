# 三维重建 — 基于 3D Gaussian Splatting

基于 [graphdeco-inria/gaussian-splatting](https://github.com/graphdeco-inria/gaussian-splatting) 官方实现，针对水下双目视觉场景进行了改进和扩展。支持从视频/图像输入到三维高斯模型训练、新视角渲染的完整流程。

## 项目结构

```
.
├── run.py                  ⭐ 一键式工作流编排
├── train_one.py            ⭐ 改进训练脚本（7K 迭代，显存友好）
├── convert_fix.py          ⭐ 改进转换器（改进保留）
├── conver_one.py           ⭐ 改进转换器（改进匹配）
├── viewer.py               ⭐ 简化查看器入口
├── pre_deal.py             ⭐ 视频帧提取（基于ffmpeg）
├── pre_process.py          ⭐ 帧预处理（基于opencv）
├── data/                   输入数据目录
├── output/                 模型输出目录
├── requirements.txt
│
└── gaussian-splatting/     🔗 Git Submodule — 官方 3D Gaussian Splatting
    ├── train.py            📚 官方标准训练脚本（30K 迭代）
    ├── convert.py          📚 官方 COLMAP 转换器
    ├── render.py           📚 新视角合成渲染
    ├── metrics.py          📚 PSNR/SSIM/LPIPS 评估
    ├── full_eval.py        📚 完整评估脚本
    ├── scene/              📚 场景与高斯模型模块
    ├── gaussian_renderer/  📚 可微渲染引擎
    ├── arguments/          📚 命令行参数管理
    ├── utils/              📚 工具函数库
    ├── lpipsPyTorch/       📚 LPIPS 感知损失（第三方库）
    ├── SIBR_viewers/       🔗 Git Submodule — INRIA 交互式查看器
    └── submodules/         🔗 Git Submodule — CUDA 加速库
        ├── diff-gaussian-rasterization/
        ├── simple-knn/
        └── fused-ssim/
```

> 图例：⭐ 原创/改进代码　📚 官方源码　🔗 外部 Git Submodule

## 三种工作流

### 工作流 1：一键式自动化（推荐新手使用）

```bash
python run.py
```

依次执行：视频帧处理 → COLMAP 转换（改进版）→ 训练（官方标准，5K 迭代）→ 查看结果。适合快速体验完整流程。

### 工作流 2：官方标准流程

```bash
# 第一步：COLMAP 重建
python gaussian-splatting/convert.py -s data/

# 第二步：训练高斯模型（30K 迭代）
python gaussian-splatting/train.py -s data/ --iterations 30000
```

使用 exhaustive matcher，精度最高但速度较慢。

### 工作流 3：快速优化流程

```bash
# 第一步：视频帧预处理
python pre_process.py

# 第二步：快速转换（sequential matcher，速度快 3-5 倍）
python convert_one.py -s data/

# 第三步：快速训练（7K 迭代，显存友好）
python train_one.py -s data/ --iterations 7000
```

适合 GPU 显存有限（如 16GB）或需要快速迭代实验的场景。

## 环境配置

### 系统依赖

| 依赖 | 用途 | 安装方式 |
|------|------|---------|
| CUDA 11.8+ | GPU 加速 | NVIDIA 官网 |
| COLMAP | 运动恢复结构（SfM） | `apt install colmap` 或[源码编译](https://colmap.github.io/) |
| ImageMagick | 图像处理 | `apt install imagemagick` |
| ffmpeg | 视频帧截取（可选）| `apt install ffmpeg`|

### Python 环境

```bash
# 创建并激活 conda 环境
conda create -n 3dgs python=3.10
conda activate 3dgs

# 安装 PyTorch（CUDA 11.8）
pip install torch==2.3.0 torchvision==0.18.0 --index-url https://download.pytorch.org/whl/cu118

# 安装 Python 依赖
pip install -r requirements.txt
# 注意 pytorch 版本和 CUDA 版本对应，避免依赖冲突
```

### 编译 CUDA 子模块

三个子模块使用 `pip install` 编译，无需手动 cmake：

```bash
# 按顺序编译（必须在 3dgs 环境下）
pip install gaussian-splatting/submodules/diff-gaussian-rasterization
pip install gaussian-splatting/submodules/simple-knn
pip install gaussian-splatting/submodules/fused-ssim
```
若上述方式失败，采取下述方式
```bash
cd gaussian-splatting/submodules/diff-gaussian-rasterization
python setup.py
```

### SIBR 查看器（可选）

仅当需要交互式查看训练结果时安装：

```bash
# Ubuntu 依赖
sudo apt install -y libglew-dev libassimp-dev libboost-all-dev libgtk-3-dev \
  libopencv-dev libglfw3-dev libavdevice-dev libavcodec-dev libeigen3-dev \
  libxxf86vm-dev libembree-dev

# 编译
cd gaussian-splatting/SIBR_viewers
cmake -Bbuild . -DCMAKE_BUILD_TYPE=Release
cmake --build build -j16 --target install
```

## 数据准备

### 视频输入

将视频放入 `data/` 目录(若没有请创建)，修改 `pre_deal.py` 中的视频路径后运行：

```bash
python pre_deal.py        # 视频 → 交错帧（基于ffmpeg）
# 或 python pre_process.py     # 帧标准化（基于opencv）
```

### 图像输入

直接将图像放入 `data/input/` 目录（JPEG/PNG 格式）(若没有请创建)，可跳过帧提取步骤。

## 原创 vs 引用代码说明

| 类别 | 文件 | 说明 |
|------|------|------|
| ⭐ **原创** | `run.py`, `viewer.py`, `pre_deal.py`, `pre_process.py`, `conver_one.py` | 完全自主开发 |
| ⭐ **改进** | `train_one.py`, `convert_fix.py` | 基于官方源码修改（参数优化 + 匹配算法改进） |
| 📚 **官方** | `gaussian-splatting/train.py`, `gaussian-splatting/convert.py`, `gaussian-splatting/render.py`, `gaussian-splatting/metrics.py`, `gaussian-splatting/full_eval.py` | 来自 [graphdeco-inria/gaussian-splatting](https://github.com/graphdeco-inria/gaussian-splatting) |
| 🔗 **外部** | `gaussian-splatting/SIBR_viewers/`, `gaussian-splatting/submodules/`, `gaussian-splatting/scene/`, `gaussian-splatting/gaussian_renderer/`, `gaussian-splatting/arguments/`, `gaussian-splatting/utils/`, `gaussian-splatting/lpipsPyTorch/` | 官方核心库及第三方库 |

## 常见问题

### CUDA 编译失败

确保 CUDA 11.8 已安装且 `nvcc -V` 可正常输出。如遇到 `diff_gaussian_rasterization` 编译错误，检查：
- `CUDA_HOME` 或 `CUDA_ROOT` 环境变量是否指向 CUDA 安装目录
- gcc/g++ 版本是否 ≤ 12（CUDA 11.8 不支持 gcc 13+）

### 显存不足

- 使用工作流 3（`train_one.py`，默认 batch_size=4，分辨率缩放 2）
- 或添加参数 `--data_device cpu`

## 参考与致谢

- 本项目基于 [graphdeco-inria/gaussian-splatting](https://github.com/graphdeco-inria/gaussian-splatting)（INRIA GRAPHDECO 研究组）
- 原始许可证详见官方仓库的 LICENSE.md
- 所有 Git Submodule 归属原项目作者，版权归原作者所有
