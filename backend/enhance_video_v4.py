
import sys
import os
import cv2
import torch
import numpy as np
import subprocess
from pathlib import Path

# Compatibility fix for torchvision / BasicSR
import torchvision.transforms.functional as F
sys.modules["torchvision.transforms.functional_tensor"] = F

from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer
from gfpgan import GFPGANer

# ---------------- SETTINGS ----------------

MAX_SECONDS = 5
OUTPUT_SCALE = 3
FACE_WEIGHT = 0.35
ORIGINAL_BLEND = 0.25
LIGHTING_STRENGTH = 0.35

# -------------------------------------------

def natural_lighting_correction(image):
    """Gentle correction of uneven illumination and harsh highlights."""

    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    luminance, a, b = cv2.split(lab)

    background = cv2.GaussianBlur(
        luminance,
        (0, 0),
        sigmaX=45,
        sigmaY=45
    )

    background = np.maximum(background.astype(np.float32), 1)

    gain = 128.0 / background
    gain = np.clip(
        1.0 + (gain - 1.0) * LIGHTING_STRENGTH,
        0.88,
        1.12
    )

    corrected = luminance.astype(np.float32) * gain
    corrected = np.clip(corrected, 0, 255).astype(np.uint8)

    # Gently soften extreme highlights
    highlight_mask = corrected > 210
    corrected[highlight_mask] = (
        corrected[highlight_mask] * 0.85
        + 210 * 0.15
    ).astype(np.uint8)

    corrected_lab = cv2.merge([corrected, a, b])
    result = cv2.cvtColor(corrected_lab, cv2.COLOR_LAB2BGR)

    # Slight saturation reduction for a more natural look
    hsv = cv2.cvtColor(result, cv2.COLOR_BGR2HSV)
    hsv[:, :, 1] = np.clip(
        hsv[:, :, 1].astype(np.float32) * 0.97,
        0,
        255
    ).astype(np.uint8)

    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def main():
    if len(sys.argv) < 3:
        print("Usage: python enhance_video_v4.py input.mp4 output.mp4")
        return

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    if not os.path.exists(input_path):
        raise FileNotFoundError(input_path)

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is not available.")

    print("GPU:", torch.cuda.get_device_name(0))
    print("Loading AI enhancement models...")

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
        model_path="backend/models/RealESRGAN_x4plus.pth",
        model=model,
        tile=128,
        tile_pad=10,
        pre_pad=0,
        half=True,
        gpu_id=0
    )

    face_enhancer = GFPGANer(
        model_path="backend/models/GFPGANv1.4.pth",
        upscale=4,
        arch="clean",
        channel_multiplier=2,
        bg_upsampler=upsampler
    )

    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        raise RuntimeError("Could not open input video.")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = min(
        int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        int(fps * MAX_SECONDS)
    )

    output_width = width * OUTPUT_SCALE
    output_height = height * OUTPUT_SCALE

    temp_video = str(Path(output_path).with_name("v4_temp_video.mp4"))

    writer = cv2.VideoWriter(
        temp_video,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (output_width, output_height)
    )

    if not writer.isOpened():
        raise RuntimeError("Could not create temporary video.")

    print("Processing", total_frames, "frames...")

    frame_number = 0

    try:
        while frame_number < total_frames:
            success, frame = cap.read()

            if not success:
                break

            frame = natural_lighting_correction(frame)

            _, _, restored = face_enhancer.enhance(
                frame,
                has_aligned=False,
                only_center_face=False,
                paste_back=True,
                weight=FACE_WEIGHT
            )

            if restored is None:
                restored = cv2.resize(
                    frame,
                    (output_width, output_height),
                    interpolation=cv2.INTER_CUBIC
                )

            original = cv2.resize(
                frame,
                (output_width, output_height),
                interpolation=cv2.INTER_CUBIC
            )

            restored = cv2.resize(
                restored,
                (output_width, output_height),
                interpolation=cv2.INTER_LANCZOS4
            )

            final = cv2.addWeighted(
                restored,
                1.0 - ORIGINAL_BLEND,
                original,
                ORIGINAL_BLEND,
                0
            )

            writer.write(final)

            frame_number += 1

            if frame_number % 15 == 0:
                print(
                    f"Processed {frame_number}/{total_frames} frames"
                )

    finally:
        cap.release()
        writer.release()

    print("Adding original audio...")

    command = [
        "ffmpeg",
        "-y",
        "-i", temp_video,
        "-i", input_path,
        "-map", "0:v:0",
        "-map", "1:a?",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "16",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        output_path
    ]

    subprocess.run(command, check=True)

    if os.path.exists(temp_video):
        os.remove(temp_video)

    print("V4 TEST COMPLETE:", output_path)


if __name__ == "__main__":
    main()
