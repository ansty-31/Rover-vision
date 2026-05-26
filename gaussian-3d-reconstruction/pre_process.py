import cv2
import numpy as np
import os
import shutil

video_path = "./data/video.mp4"
output_dir = "./data/input"
window_size = 3
min_sharpness = 5.0

frame_interval = 2      # 每隔多少帧采样一次，可修改.


def get_sharpness(img):
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    return laplacian_var


def white_balance(img):
    result = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result = cv2.cvtColor(result, cv2.COLOR_LAB2BGR)
    return result

# === 主函数 ===
def main():
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        print("Error: Could not open video.")
        return
    
    frame_idx = 0
    saved_count = 0
    window_buffer = []

    print("开始筛选视频帧...")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 第一层过滤，直接跳过非间隔帧，大幅提升预处理速度
        if frame_idx % frame_interval != 0:
            frame_idx += 1
            continue

        sharpness = get_sharpness(frame)
        if sharpness < min_sharpness:
            frame_idx += 1
            continue

        # 保存
        balanced_frame = white_balance(frame)
        output_path = os.path.join(output_dir, f"{saved_count:04d}.jpg") # 用 saved_count 命名，保证连续性
        cv2.imwrite(output_path, balanced_frame)
        saved_count += 1
        frame_idx += 1

    cap.release()
    print(f"完成筛选。共保存 {saved_count} 帧到 {output_dir}。")

if __name__ == "__main__":
    main()
