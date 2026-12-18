
import os
import sys
import cv2
import torch
import subprocess
import argparse
import torchvision.transforms.functional as F

# BasicSR compatibility
sys.modules["torchvision.transforms.functional_tensor"] = F

from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer
from gfpgan import GFPGANer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

REALESRGAN_PATH = os.path.join(MODEL_DIR, "RealESRGAN_x4plus.pth")
GFPGAN_PATH = os.path.join(MODEL_DIR, "GFPGANv1.4.pth")

# Export settings
OUTPUT_SCALE = 3
FACE_RESTORATION_WEIGHT = 0.35
ORIGINAL_DETAIL_BLEND = 0.25


def enhance_video(input_path, output_path):

    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Video not found: {input_path}")

    if not os.path.isfile(REALESRGAN_PATH):
        raise FileNotFoundError("Real-ESRGAN model missing")

    if not os.path.isfile(GFPGAN_PATH):
        raise FileNotFoundError("GFPGAN model missing")

    if not torch.cuda.is_available():
        raise RuntimeError("NVIDIA CUDA GPU not available")

    print("\nJARVIS NATURAL AI ENHANCER")
    print("GPU:", torch.cuda.get_device_name(0))
    print("Loading AI models...")

    model = RRDBNet(
        num_in_ch=3,
        num_out_ch=3,
        num_feat=64,
        num_block=23,
        num_grow_ch=32,
        scale=4
    )

    upsampler = RealESRGANer(
        scale=4,
        model_path=REALESRGAN_PATH,
        model=model,
        tile=128,
        tile_pad=10,
        pre_pad=0,
        half=True,
        device=torch.device("cuda")
    )

    face_restorer = GFPGANer(
        model_path=GFPGAN_PATH,
        upscale=4,
        arch="clean",
        channel_multiplier=2,
        bg_upsampler=upsampler,
        device=torch.device("cuda")
    )

    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        raise RuntimeError("Could not open input video")

    fps = cap.get(cv2.CAP_PROP_FPS)
    if not fps or fps <= 0:
        fps = 30.0

    original_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    original_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    target_width = original_width * OUTPUT_SCALE
    target_height = original_height * OUTPUT_SCALE

    print("Original resolution:", original_width, "x", original_height)
    print("Output resolution:", target_width, "x", target_height)
    print("Duration:", round(total_frames / fps, 2), "seconds")
    print("Total frames:", total_frames)

    os.makedirs(
        os.path.dirname(os.path.abspath(output_path)),
        exist_ok=True
    )

    silent_path = os.path.splitext(output_path)[0] + "_silent.mp4"

    writer = cv2.VideoWriter(
        silent_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (target_width, target_height)
    )

    if not writer.isOpened():
        cap.release()
        raise RuntimeError("Could not create temporary video")

    try:
        for frame_number in range(total_frames):

            success, frame = cap.read()

            if not success:
                print("Video ended at frame:", frame_number)
                break

            # AI face and background restoration
            _, _, restored = face_restorer.enhance(
                frame,
                has_aligned=False,
                only_center_face=False,
                paste_back=True,
                weight=FACE_RESTORATION_WEIGHT
            )

            if restored is None:
                raise RuntimeError(
                    f"AI restoration failed at frame {frame_number}"
                )

            enhanced_frame = cv2.resize(
                restored,
                (target_width, target_height),
                interpolation=cv2.INTER_LANCZOS4
            )

            original_frame = cv2.resize(
                frame,
                (target_width, target_height),
                interpolation=cv2.INTER_LANCZOS4
            )

            # Preserve some original texture
            natural_frame = cv2.addWeighted(
                enhanced_frame,
                1.0 - ORIGINAL_DETAIL_BLEND,
                original_frame,
                ORIGINAL_DETAIL_BLEND,
                0
            )

            writer.write(natural_frame)

            if (frame_number + 1) % 15 == 0:
                percent = ((frame_number + 1) / total_frames) * 100

                print(
                    f"Progress: {frame_number + 1}/{total_frames} "
                    f"({percent:.1f}%)"
                )

    finally:
        cap.release()
        writer.release()

    print("\nAI processing completed.")
    print("Combining original audio...")

    command = [
        "ffmpeg", "-y",
        "-i", silent_path,
        "-i", input_path,
        "-map", "0:v:0",
        "-map", "1:a?",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "16",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_path
    ]

    subprocess.run(command, check=True)

    if os.path.exists(silent_path):
        os.remove(silent_path)

    print("\n================================")
    print("JARVIS AI ENHANCEMENT SUCCESS!")
    print("Output:", output_path)
    print("Resolution:", target_width, "x", target_height)
    print("Frames processed:", total_frames)
    print("================================")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument("input")
    parser.add_argument("output")

    args = parser.parse_args()

    enhance_video(args.input, args.output)

