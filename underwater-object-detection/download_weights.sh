#!/bin/bash
# 下载 YOLOv8 预训练权重

echo "下载 YOLOv8 预训练权重..."

wget -q --show-progress https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8n.pt
wget -q --show-progress https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8s.pt
wget -q --show-progress https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8m.pt
wget -q --show-progress https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8l.pt
wget -q --show-progress https://github.com/ultralytics/assets/releases/download/v8.2.0/yolov8x.pt

echo "下载完成！"
