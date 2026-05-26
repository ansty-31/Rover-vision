from ultralytics import YOLO
import time

print("开始训练crab检测模型...")

# 1. 加载预训练模型
model = YOLO("yolov8n.pt")  # 自动下载或加载本地模型

# 2. 开始训练（最简配置）
results = model.train(
    data="./data/data.yaml",  # 数据集配置文件路径
    epochs=100,     # 训练轮数
    imgsz=640,      # 图像尺寸
    batch=4,        # 你发现的RTX4060最佳batch
    device=0        # GPU设备
)

print(f"结果保存在: runs/train/ 目录下")
# 注意：使用ultralytics库训练时，权重文件一般会默认保存在ultralytics目录下的runs/train/子目录中，可在model.train()参数中设置输出路径。
