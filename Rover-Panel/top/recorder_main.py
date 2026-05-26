#!/usr/bin/env python3
"""
命令行视频录制程序（ffmpeg 版本）
用法: python recorder_main.py

运行后：
  输入数字 0/1/2 选择摄像头，立即开始录制
  录制中按 Enter 停止录制（不退出）
  停止后可重新选择摄像头继续录制
  按 q 退出程序
"""

import sys
import os
import time
import select
import signal
from datetime import datetime
import config
from recorder import VideoRecorder

# 提取配置
CAM_CONFIGS = config.__CAM_CONFIGS
STREAM_URL = config.__STREAM_URL
RECORD_DIR = config.__RECORD_DIR


class CliRecorder:
    def __init__(self, cam_index):
        self.cam_index = cam_index
        self.cam_name = CAM_CONFIGS[cam_index]['name']
        self.stream_url = STREAM_URL[cam_index]
        self.recorder = None
        self.recording = False
        self.running = True

    def status_callback(self, msg):
        print(f"[{self.cam_name}] {msg}")

    def start(self):
        """启动录制器"""
        print(f"正在连接 {self.cam_name}: {self.stream_url}")

        self.recorder = VideoRecorder(
            stream_url=self.stream_url,
            cam_config=CAM_CONFIGS[self.cam_index],
            status_callback=self.status_callback
        )
        self.recorder.start()

        # 等待连接
        for _ in range(30):
            if CAM_CONFIGS[self.cam_index].get("last_frame") is not None:
                print("✓ 视频流连接成功")
                return True
            time.sleep(0.2)

        print("✗ 视频流连接失败")
        return False

    def start_recording(self):
        """开始录制"""
        if self.recording:
            print("已经在录制中")
            return

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        record_path = os.path.join(RECORD_DIR, self.cam_name)
        os.makedirs(record_path, exist_ok=True)
        file_path = os.path.join(record_path, f"video_{timestamp}.mp4")

        self.recorder.start_recording(file_path)
        self.recording = True
        print(f"✓ 正在录制... 保存到: {file_path}")
        print("  按 Enter 停止录制")

    def stop_recording(self):
        """停止录制"""
        if not self.recording:
            return
        self.recorder.stop_recording()
        self.recording = False
        print("✓ 录制已停止，可重新选择摄像头")

    def stop(self):
        """停止录制器"""
        if self.recording:
            self.stop_recording()
        if self.recorder:
            self.recorder.stop()

    def is_recording(self):
        return self.recording


def show_cameras():
    """显示可用摄像头"""
    print("\n可用摄像头:")
    for i in range(3):
        name = CAM_CONFIGS[i]['name']
        url = STREAM_URL[i]
        print(f"  {i}: {name}")
        print(f"     {url}")
    print("-" * 50)


def main():
    print("=" * 50)
    print("    命令行视频录制程序 (ffmpeg)")
    print("=" * 50)

    cli = None

    while True:
        # 显示摄像头列表
        show_cameras()

        # 输入选择
        choice = input("请输入摄像头索引 (0/1/2) 开始录制，输入 q 退出: ").strip()

        if choice.lower() == 'q':
            print("退出程序")
            break

        if choice not in ['0', '1', '2']:
            print("无效输入，请输入 0、1 或 2\n")
            continue

        cam_index = int(choice)

        # 创建录制器
        cli = CliRecorder(cam_index)

        # 连接
        if not cli.start():
            print("连接失败，请检查摄像头状态\n")
            continue

        # 开始录制
        cli.start_recording()

        # 等待 Enter 停止录制（非阻塞）
        print("\n等待输入... (按 Enter 停止录制)")

        while cli.is_recording():
            # 非阻塞检查输入
            if select.select([sys.stdin], [], [], 0.1)[0]:
                key = sys.stdin.readline().strip()
                if key == '':
                    cli.stop_recording()
                elif key.lower() == 'q':
                    cli.stop_recording()
                    print("退出程序")
                    cli.stop()
                    return

            time.sleep(0.05)

        # 停止录制器
        cli.stop()

        print("\n" + "=" * 50)
        print("录制完成，可以继续选择其他摄像头")
        print("=" * 50 + "\n")

    # 清理
    if cli:
        cli.stop()
    print("程序已退出")


if __name__ == "__main__":
    main()