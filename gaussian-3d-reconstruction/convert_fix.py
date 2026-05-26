import os
import shutil
import logging
from argparse import ArgumentParser

parser = ArgumentParser("Colmap converter")
parser.add_argument("--no_gpu", action='store_true')
parser.add_argument("--skip_matching", action='store_true')
parser.add_argument("--source_path", "-s", required=True, type=str)
parser.add_argument("--camera", default="OPENCV", type=str)
parser.add_argument("--colmap_executable", default="", type=str)
parser.add_argument("--resize", action="store_true")
parser.add_argument("--magick_executable", default="", type=str)
args = parser.parse_args()

colmap_command = '"{}"'.format(args.colmap_executable) if args.colmap_executable else "colmap"
magick_command = '"{}"'.format(args.magick_executable) if args.magick_executable else "magick"
use_gpu = 1 if not args.no_gpu else 0

# 如果不跳过匹配
if not args.skip_matching:
    os.makedirs(os.path.join(args.source_path, "distorted", "sparse"), exist_ok=True)

    # Feature extraction
    feat_cmd = f'{colmap_command} feature_extractor ' \
               f'--database_path {args.source_path}/distorted/database.db ' \
               f'--image_path {args.source_path}/input ' \
               f'--ImageReader.single_camera 1 ' \
               f'--ImageReader.camera_model {args.camera} ' \
               f'--SiftExtraction.use_gpu {use_gpu}'
    exit_code = os.system(feat_cmd)
    if exit_code != 0:
        logging.error(f"Feature extraction failed with code {exit_code}. Exiting.")
        exit(exit_code)

    # Sequential matcher
    match_cmd = f'{colmap_command} sequential_matcher ' \
                f'--database_path {args.source_path}/distorted/database.db ' \
                f'--SiftMatching.use_gpu {use_gpu}'
    exit_code = os.system(match_cmd)
    if exit_code != 0:
        logging.error(f"Feature matching failed with code {exit_code}. Exiting.")
        exit(exit_code)

    # Mapper
    mapper_cmd = f'{colmap_command} mapper ' \
                 f'--database_path {args.source_path}/distorted/database.db ' \
                 f'--image_path {args.source_path}/input ' \
                 f'--output_path {args.source_path}/distorted/sparse ' \
                 f'--Mapper.init_min_tri_angle 0.5 ' \
                 f'--Mapper.min_num_matches 5 ' \
                 f'--Mapper.ba_global_function_tolerance 0.000001'
    exit_code = os.system(mapper_cmd)
    if exit_code != 0:
        logging.error(f"Mapper failed with code {exit_code}. Exiting.")
        exit(exit_code)

# 自动选择最大子模型
sparse_dir = os.path.join(args.source_path, "distorted", "sparse")
sub_models = [d for d in os.listdir(sparse_dir) if os.path.isdir(os.path.join(sparse_dir, d))]
if sub_models:
    max_model = max(sub_models, key=lambda d: len(os.listdir(os.path.join(sparse_dir, d))))
    for d in sub_models:
        if d != max_model:
            shutil.rmtree(os.path.join(sparse_dir, d))
    os.rename(os.path.join(sparse_dir, max_model), os.path.join(sparse_dir, "0"))

# Image undistortion
img_undist_cmd = f'{colmap_command} image_undistorter ' \
                 f'--image_path {args.source_path}/input ' \
                 f'--input_path {args.source_path}/distorted/sparse/0 ' \
                 f'--output_path {args.source_path} ' \
                 f'--output_type COLMAP'
exit_code = os.system(img_undist_cmd)
if exit_code != 0:
    logging.error(f"Image undistortion failed with code {exit_code}. Exiting.")
    exit(exit_code)

# ---------- 确保 sparse/0 存在，并移动 bin 文件 ----------
sparse_dir = os.path.join(args.source_path, "sparse")
os.makedirs(os.path.join(sparse_dir, "0"), exist_ok=True)

for bin_file in ["cameras.bin", "images.bin", "points3D.bin"]:
    src = os.path.join(sparse_dir, bin_file)
    dst = os.path.join(sparse_dir, "0", bin_file)
    if os.path.exists(src):
        shutil.move(src, dst)


# 可选 resize
if args.resize:
    print("Copying and resizing...")
    os.makedirs(os.path.join(args.source_path, "images_2"), exist_ok=True)
    os.makedirs(os.path.join(args.source_path, "images_4"), exist_ok=True)
    os.makedirs(os.path.join(args.source_path, "images_8"), exist_ok=True)
    files = os.listdir(os.path.join(args.source_path, "images"))
    for file in files:
        src = os.path.join(args.source_path, "images", file)
        for scale, folder in [(50, "images_2"), (25, "images_4"), (12.5, "images_8")]:
            dst = os.path.join(args.source_path, folder, file)
            shutil.copy2(src, dst)
            exit_code = os.system(f'{magick_command} mogrify -resize {scale}% {dst}')
            if exit_code != 0:
                logging.error(f"Resize {scale}% failed with code {exit_code}. Exiting.")
                exit(exit_code)

print("Done. Converted dataset is ready for training.")
