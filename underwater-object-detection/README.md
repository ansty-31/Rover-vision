# 目标识别 — 基于 YOLOv8

基于 [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) 的水下目标检测模块，针对水下生物（如螃蟹等）进行了训练。

## 项目结构

```
.
├── train.py              # 训练脚本
├── detect.py             # 推理脚本
├── download_weights.sh   # 预训练权重下载脚本
├── requirements.txt
└── README.md
```

## 模型权重说明

| 模型 | 大小 | 参数量 | 适用场景 |
|------|------|--------|---------|
| yolo26n.pt | 5.5 MB | 2.6M | 极速部署 |
| yolov8n.pt | 6.5 MB | 3.2M | 轻量级（推荐入门） |
| yolov8s.pt | 22.6 MB | 11.2M | 速度与精度平衡 |
| yolov8m.pt | 52.1 MB | 25.9M | 精度优先 |
| yolov8l.pt | 87.8 MB | 43.7M | 高精度 |
| yolov8x.pt | 136.9 MB | 68.2M | 研究级精度 |


## 环境配置

```bash
conda create -n yolov8 python=3.10
conda activate yolov8
pip install -r requirements.txt
```

## 训练

```bash
python train.py
```

训练脚本使用 `yolov8n.pt` 作为起点，100 轮训练，batch size 4（适配 RTX 4060 8GB 显存）。

使用前需修改 `train.py` 中的数据集路径：

```python
model.train(
    data="./data/data.yaml",   # 替换为你的数据集配置
    epochs=100,
    imgsz=640,
    batch=4,
    device=0
)
```

## 推理

```bash
python detect.py
```

使用前需修改 `detect.py` 中的模型路径和测试图片路径：

```python
model = YOLO('runs/detect/<exp>/weights/best.pt')  # 训练输出的模型
results = model("path/to/test/image.png", save=True)
```

## 数据集准备

数据集需按 YOLO 格式组织，并创建 `data.yaml` 配置文件：

```yaml
# data.yaml 示例
path: ./dataset
train: images/train
val: images/val
names:
  0: crab
```

## 与官方项目的关系

本项目是 Ultralytics YOLOv8 的薄包装器（52 行代码），100% 调用官方 API，未修改模型架构。所有识别能力来自官方预训练权重的微调。

| 方面 | 说明 |
|------|------|
| 代码量 | 52 行（纯调用） |
| 依赖 | `from ultralytics import YOLO` |
| 原创部分 | 数据集准备、超参配置、训练策略 |
| 官方仓库 | [ultralytics/ultralytics](https://github.com/ultralytics/ultralytics) |

## 快速开始

1. 准备数据集并创建 `data.yaml`
2. 修改 `train.py` 中的 `data` 路径
3. 运行训练：`python train.py`
4. 训练完成后修改 `detect.py` 中的模型路径进行推理
