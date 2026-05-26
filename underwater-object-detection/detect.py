from ultralytics import YOLO
import cv2

# 加载你训练好的模型
model = YOLO('../ultralytics/runs/detect/5-crab/weights/best.pt')

# 推理整个文件夹
results = model("./data/test-5.png", save=True) # 测试图片

# 访问结果
for i, result in enumerate(results):
    print(f"\n图片 {i + 1}: {result.path}")

    if result.boxes is not None:
        # 获取边界框信息
        xyxy = result.boxes.xyxy  # [x1, y1, x2, y2]
        xywh = result.boxes.xywh  # [中心x, 中心y, 宽, 高]
        confs = result.boxes.conf  # 置信度
        cls_ids = result.boxes.cls.int()  # 类别ID

        # 获取类别名称（对应你的data.yaml中names顺序）
        names = [result.names[cid.item()] for cid in cls_ids]

        print(f"  检测到 {len(xyxy)} 个目标：")
        for j, (box, conf, name) in enumerate(zip(xyxy, confs, names)):
            print(f"    {name}: 置信度 {conf:.2f}, 位置 {box[:4].tolist()}")
    else:
        print("  未检测到目标")

img = cv2.imread("./runs/detect/crab5/test-5.jpg")
cv2.imshow('img', img)
cv2.waitKey(0)
cv2.destroyAllWindows()