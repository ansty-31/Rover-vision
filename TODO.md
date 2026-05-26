# TODO — 规模化改进清单

---

## 🔴 高风险 / 高收益（影响可移植性和可维护性）

### 1. 配置参数外部化

当前关键参数硬编码在源码中，更换硬件或网络环境需改代码。

- [ ] **Rover-Panel — IP 和摄像头配置** (`top/config.py`)
  - `__4B_RASPI_IP`、`__STREAM_URL` 硬编码
  - 建议：抽取到 `config/hardware.yaml`，运行时加载
- [ ] **Rover-Panel — 双目标定参数** (`top/sgbm.py` L14-27)
  - 内参矩阵 K、畸变 D、外参 R/T 硬编码
  - 建议：抽取到 `config/stereo_calib.yaml`，提供标定说明
- [ ] **Rover-Panel — SGBM 算法参数** (`top/sgbm.py` L96-108)
  - blockSize、numDisparities 等写死
  - 建议：抽取到 `config/sgbm_params.yaml`
- [ ] **gaussian-3d-reconstruction — 路径硬编码**
  - `pre_deal.py` L6-7: 视频/输出路径硬编码
  - `pre_process.py` L6-7: 同上
  - `viewer.py` L5-6: 输出/SIBR 路径硬编码
  - 建议：创建 `config/paths.yaml` 或改用命令行参数（argparse）

### 2. gaussian-3d-reconstruction 工作流整理

根目录 12 个入口脚本混杂，新用户难以区分。

- [ ] 整理目录结构（当前自定义脚本位于根目录，官方源码在 `gaussian-splatting/` 子模块中）：
  ```
  .
  ├── gaussian-splatting/   # 官方代码（Git Submodule）
  │   ├── train.py, convert.py, render.py, metrics.py, full_eval.py
  │   ├── scene/, gaussian_renderer/, arguments/, utils/, lpipsPyTorch/
  │   └── SIBR_viewers/, submodules/
  ├── train_one.py          # 改进训练（需在 gaussian-splatting/ 路径下运行）
  ├── convert_fix.py        # 改进 COLMAP 转换
  ├── conver_one.py         # 改进 COLMAP 转换
  ├── run.py                # 一键式编排
  ├── pre_deal.py, pre_process.py  # 帧处理
  └── viewer.py             # 结果查看
  ```
- [ ] 同步修正 `train_one.py` 的 import 路径（当前依赖 `gaussian-splatting/` 在 PYTHONPATH 中）
- [ ] 标记每个文件来源（`# [OFFICIAL]` / `# [OUR_MOD]` / `# [OURS]`）

### 3. 编译脚本化

CUDA 子模块编译步骤多，对新手不友好。

- [ ] 创建 `gaussian-3d-reconstruction/install.sh`
  ```bash
  # 一键安装：pip install -r requirements.txt + 编译 3 个子模块 + 检查 CUDA
  ```
- [ ] 添加编译失败的常见问题诊断（gcc 版本、CUDA_HOME 等）

---

## 🟡 中风险 / 中收益（提升健壮性和开发体验）

### 4. 错误处理与日志

- [ ] **Rover-Panel — recorder.py**: ffmpeg 进程异常退出时无告警，添加 stderr 日志记录
- [ ] **Rover-Panel — control_server.py**: TCP 断连无重试机制
- [ ] **gaussian-3d-reconstruction — run.py**: subprocess 调用无返回值检查，任一环节失败仍继续执行

### 5. 测试覆盖

- [ ] 各子项目添加 smoke test（验证环境配置正确、基本功能可用）
  - `gaussian-3d-reconstruction/`: 验证 `import scene` 和 CUDA 子模块加载
  - `Rover-Panel/`: 验证 OpenCV + pygame 可用
  - `underwater-object-detection/`: 验证 `from ultralytics import YOLO` 并可加载模型
- [ ] 添加 pytest 框架和 CI 配置（`.github/workflows/`）

---

## 🟢 低风险 / 长期优化

- [ ] Docker 开发环境（避免 CUDA 版本冲突）
- [ ] 性能基准测试脚本（训练速度、推理帧率、测距精度）
- [ ] 多平台兼容测试（x86_64 + ARM/树莓派）
- [ ] API 文档生成（Sphinx / pdoc）
- [ ] 选择合适的开源许可证并添加到各子项目

---


*TODO 整理时间：2026-05-24 
