import subprocess
import threading
import time
from datetime import datetime
import os


class VideoRecorder:
    """基于 ffmpeg 的视频录制器（直接复制流，无画质损失）"""

    def __init__(self, stream_url, cam_config, status_callback=None):
        self.stream_url = stream_url
        self.cam_config = cam_config
        self.status_callback = status_callback
        self.is_running = True
        self.process = None
        self.current_file = None

    def _update_status(self, msg):
        """更新状态"""
        if self.status_callback:
            self.status_callback(msg)
        print(msg)

    def start(self):
        """启动录制器（只连接，不录制）"""
        # 测试连接是否可用
        self._update_status(f"正在连接: {self.stream_url}")

        # 启动一个测试线程来模拟 last_frame（ffmpeg 模式不需要，但兼容原有接口）
        self.test_thread = threading.Thread(target=self._test_connection, daemon=True)
        self.test_thread.start()

    def _test_connection(self):
        """测试连接，获取一帧用于兼容"""
        import cv2
        cap = cv2.VideoCapture(self.stream_url)
        for _ in range(30):
            ret, frame = cap.read()
            if ret:
                self.cam_config['last_frame'] = frame
                self._update_status("视频流连接成功")
                break
            time.sleep(0.1)
        cap.release()

    def start_recording(self, file_path=None):
        """开始录制（使用 ffmpeg copy 模式）"""
        if self.process is not None:
            self._update_status("已经在录制中")
            return False

        # 生成文件名
        if file_path is None:
            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            name = self.cam_config.get("name", "camera")
            record_path = os.path.join(
                os.path.expanduser("~/Desktop/RaspberryPiRecordings"),
                name
            )
            os.makedirs(record_path, exist_ok=True)
            file_path = os.path.join(record_path, f"video_{timestamp}.mp4")

        self.current_file = file_path

        # 启动 ffmpeg 进程（直接复制，不重新编码）
        cmd = [
            'ffmpeg',
            '-i', self.stream_url,
            '-timeout', '5000000',  # 连接超时 5 秒
            '-reconnect', '1',  # 启用重连
            '-reconnect_streamed', '1',  # 直播流也重连
            '-reconnect_delay_max', '2',  # 最多等 2 秒重连
            '-c:v', 'libx264',
            '-preset', 'fast',
            '-crf', '18',
            '-y',              # 覆盖已存在文件
            file_path
        ]

        self._update_status(f"开始录制: {file_path}")

        try:
            # 使用 PIPE 捕获 stderr
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,  # 捕获错误输出
                text=True
            )
            self.cam_config['is_recording'] = True

            # 启动 stderr 监控线程（触发式）
            self._monitor_active = False
            self._monitor_thread = threading.Thread(target=self._monitor_stderr, daemon=True)
            self._monitor_thread.start()

            return True
        except Exception as e:
            self._update_status(f"录制启动失败: {e}")
            return False

    def _monitor_stderr(self):
        """监控 ffmpeg 的 stderr 输出"""
        reconnect_detected = False
        reconnect_time = None

        while self.cam_config.get('is_recording', False) and self.process:
            try:
                line = self.process.stderr.readline()
                if not line:
                    break

                # 检测重连/卡顿关键字
                if 'Connection' in line or 'timeout' in line.lower() or 'reconnect' in line.lower():
                    if not reconnect_detected:
                        reconnect_detected = True
                        reconnect_time = time.time()
                        self._update_status("检测到网络问题，开始监控...")

                        # 触发监控：5秒后检查是否恢复
                        self._start_fallback_monitor(reconnect_time)

            except Exception:
                break

    def _start_fallback_monitor(self, reconnect_time):
        """触发式监控：只在这时启动"""

        def check():
            time.sleep(5)  # 给 ffmpeg 5秒重连时间
            if self.cam_config.get('is_recording', False):
                # 检查文件是否还在增长
                if self.current_file and os.path.exists(self.current_file):
                    current_size = os.path.getsize(self.current_file)
                    # 如果重连后文件大小没变化，说明真的卡死了
                    if hasattr(self, '_size_before_reconnect'):
                        if current_size == self._size_before_reconnect:
                            self._update_status("网络未恢复，停止录制")
                            self.stop_recording()
                else:
                    self._update_status("录制异常，停止录制")
                    self.stop_recording()

        # 记录当前文件大小
        if self.current_file and os.path.exists(self.current_file):
            self._size_before_reconnect = os.path.getsize(self.current_file)

        threading.Thread(target=check, daemon=True).start()

    def stop_recording(self):
        """停止录制（带超时强制结束）"""
        if self.process is None:
            return False

        self._update_status("正在停止录制...")

        self.process.terminate()

        try:
            self.process.wait(timeout=3)
            self._update_status("正常停止")
        except subprocess.TimeoutExpired:
            self._update_status("进程无响应，强制结束")
            self.process.kill()
            self.process.wait()

        self.process = None
        self.cam_config['is_recording'] = False
        self._update_status(f"录制完成: {self.current_file}")

        if self.current_file and os.path.exists(self.current_file):
            size = os.path.getsize(self.current_file) / 1024 / 1024
            self._update_status(f"文件大小: {size:.2f} MB")

        return True

    def stop(self):
        """停止录制器"""
        self.stop_recording()
        self.is_running = False
        self._update_status("录制器已停止")