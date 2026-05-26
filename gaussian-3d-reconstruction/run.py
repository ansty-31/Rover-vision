#!/usr/bin/env python3
import subprocess

#视频帧处理
command = f'python pre_deal.py'
subprocess.run(command, shell=True)

#图像转换
command = f'python convert_fix.py -s data'
subprocess.run(command, shell=True)

#高斯泼溅
command = f'python ./gaussian-splatting/train.py -s data --iterations 5000'
subprocess.run(command, shell=True)


#查看效果
command = f'python viewer.py'
subprocess.run(command, shell=True)
