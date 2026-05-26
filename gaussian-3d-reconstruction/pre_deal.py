#!/usr/bin/env python3
import os
import subprocess
import shutil

video_path = "./data/video.mp4"
output_dir = "./data/input"

os.makedirs(output_dir, exist_ok=True)

# 清空输出目录（如果已有文件）
for f in os.listdir(output_dir):
    os.remove(os.path.join(output_dir, f))

# ================== 方法1：简单直接的交错抽帧 ==================
print("▶ 交错抽帧（获取更多视角）")

# 临时目录
temp_all = "temp_all_frames"
os.makedirs(temp_all, exist_ok=True)

# 步骤1：先抽较高帧率（例如4fps，是目标2fps的两倍）
target_fps = 2
high_fps = target_fps * 2  # 4fps

cmd = f'ffmpeg -i "{video_path}" -vf fps={high_fps} -q:v 1 "{temp_all}/%06d.jpg"'
subprocess.run(cmd, shell=True, check=True)

# 步骤2：交错分配到两个目录
temp_a = "temp_group_a"
temp_b = "temp_group_b"
os.makedirs(temp_a, exist_ok=True)
os.makedirs(temp_b, exist_ok=True)

# 获取所有图像
all_frames = sorted([f for f in os.listdir(temp_all) if f.endswith('.jpg')])

print(f"📊 抽到 {len(all_frames)} 张图像")

# 分成两组
for i, frame in enumerate(all_frames):
    src = os.path.join(temp_all, frame)

    if i % 2 == 0:  # 偶数索引去A组
        dst = os.path.join(temp_a, frame)
    else:  # 奇数索引去B组
        dst = os.path.join(temp_b, frame)

    shutil.copy2(src, dst)

print(f"📊 A组: {len(os.listdir(temp_a))} 张, B组: {len(os.listdir(temp_b))} 张")

# 步骤3：提升B组图像质量（如果需要）
print("▶ 提升B组图像质量...")

# 将B组的JPEG转换为更高质量的PNG
temp_b_png = "temp_b_png"
os.makedirs(temp_b_png, exist_ok=True)

for frame in os.listdir(temp_b):
    if frame.endswith('.jpg'):
        src = os.path.join(temp_b, frame)
        dst_name = os.path.splitext(frame)[0] + ".png"
        dst = os.path.join(temp_b_png, dst_name)

        # 转换并轻微锐化
        cmd = f'ffmpeg -i "{src}" -vf "unsharp=3:3:0.5" -q:v 1 "{dst}"'
        subprocess.run(cmd, shell=True, capture_output=True)

# 步骤4：合并两组图像（交错）
print("▶ 合并两组图像...")

# 获取两组图像
group_a = sorted([f for f in os.listdir(temp_a) if f.endswith('.jpg')])
group_b = sorted([f for f in os.listdir(temp_b_png) if f.endswith('.png')])

# 确保数量一致（如果B组少，用A组补）
if len(group_b) < len(group_a):
    print(f"⚠ B组图像较少，用A组图像补全")
    # 复制一些A组图像到B组
    for i in range(len(group_a) - len(group_b)):
        src_frame = group_a[i]
        src_path = os.path.join(temp_a, src_frame)
        dst_name = f"extra_{i:03d}.png"
        dst_path = os.path.join(temp_b_png, dst_name)

        # 转换A组图像为PNG
        cmd = f'ffmpeg -i "{src_path}" -q:v 1 "{dst_path}"'
        subprocess.run(cmd, shell=True, capture_output=True)

    group_b = sorted([f for f in os.listdir(temp_b_png) if f.endswith('.png')])

# 交错合并
frame_count = 0
for i in range(max(len(group_a), len(group_b))):
    # A组图像（JPEG）
    if i < len(group_a):
        src = os.path.join(temp_a, group_a[i])
        dst = os.path.join(output_dir, f"{frame_count:06d}.jpg")
        shutil.copy2(src, dst)
        frame_count += 1

    # B组图像（PNG）
    if i < len(group_b):
        src = os.path.join(temp_b_png, group_b[i])
        dst = os.path.join(output_dir, f"{frame_count:06d}.png")
        shutil.copy2(src, dst)
        frame_count += 1

# 步骤5：统一转换为PNG格式（可选）
print("▶ 统一格式为PNG...")

# 将所有图像转换为PNG（确保格式一致）
final_dir = output_dir + "_final"
os.makedirs(final_dir, exist_ok=True)

for i, fname in enumerate(sorted(os.listdir(output_dir)), start=1):
    src = os.path.join(output_dir, fname)
    dst = os.path.join(final_dir, f"{i:06d}.png")

    cmd = f'ffmpeg -i "{src}" -q:v 1 "{dst}"'
    subprocess.run(cmd, shell=True, capture_output=True)

# 清理临时目录
for temp_dir in [temp_all, temp_a, temp_b, temp_b_png]:
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)

# 替换目录
shutil.rmtree(output_dir)
shutil.move(final_dir, output_dir)

print(f"\n✅ 完成！")
print(f"📊 总图像数: {len(os.listdir(output_dir))}")
print(f"📁 输出目录: {output_dir}")
print(f"🎯 图像格式: PNG")
