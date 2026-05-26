import os
import subprocess

# 使用相对路径
output_path = "./output"
sibr_path = "./gaussian-splatting/SIBR_viewers/install/bin/SIBR_gaussianViewer_app"

# 获取最新文件夹
folders = os.listdir(output_path)
latest = max(folders, key=lambda x: os.path.getmtime(f"{output_path}/{x}"))

# 运行
subprocess.run(f"{sibr_path} -m {output_path}/final", shell=True)
