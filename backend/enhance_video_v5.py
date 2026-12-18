
import sys
import os
import cv2
import math
import time
import shutil
import tempfile
import subprocess
import numpy as np
import torch

from pathlib import Path

# ==========================================
# JARVIS V5.1 - NATURAL FACE + SHARP DETAIL
# ==========================================

MAX_SECONDS = 30

OUTPUT_SCALE = 3
TILE_SIZE = 128

# Image blending
ORIGINAL_BLEND = 0.25

# Natural lighting
LIGHTING_STRENGTH = 0.35
HIGHLIGHT_THRESHOLD = 210
HIGHLIGHT_REDUCTION = 0.15

# Detail sharpening
SHARPEN_STRENGTH = 0.65
SHARPEN_SIGMA = 1.0
NOISE_THRESHOLD = 2.0

# Export
VIDEO_CRF = 17
VIDEO_PRESET = "medium"
AUDIO_BITRATE = "192k"


# ==========================================
# COMPATIBILITY
# ==========================================

import torchvision.transforms.functional as F

sys.modules[
    "torchvision.transforms.functional_tensor"
] = F

from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer


# ==========================================
# NATURAL LIGHTING CORRECTION
# ==========================================

def natural_lighting_correction(image):

    lab = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2LAB
    )

    luminance, a, b = cv2.split(lab)

    background = cv2.GaussianBlur(
        luminance,
        (0, 0),
        sigmaX=45,
        sigmaY=45
    )

    background = np.maximum(
        background.astype(np.float32),
        1.0
    )

    gain = 128.0 / background

    gain = np.clip(
        1.0 + (gain - 1.0) * LIGHTING_STRENGTH,
        0.88,
        1.12
    )

    corrected = (
        luminance.astype(np.float32) * gain
    )

    corrected = np.clip(
        corrected,
        0,
        255
    ).astype(np.uint8)

    # Gentle highlight reduction
    mask = corrected > HIGHLIGHT_THRESHOLD

    corrected[mask] = (
        corrected[mask].astype(np.float32)
        * (1.0 - HIGHLIGHT_REDUCTION)
        + HIGHLIGHT_THRESHOLD * HIGHLIGHT_REDUCTION
    ).astype(np.uint8)

    result = cv2.cvtColor(
        cv2.merge([corrected, a, b]),
        cv2.COLOR_LAB2BGR
    )

    # Slight saturation reduction
    hsv = cv2.cvtColor(
        result,
        cv2.COLOR_BGR2HSV
    )

    hsv[:, :, 1] = np.clip(
        hsv[:, :, 1].astype(np.float32) * 0.97,
        0,
        255
    ).astype(np.uint8)

    return cv2.cvtColor(
        hsv,
        cv2.COLOR_HSV2BGR
    )


# ==========================================
# NATURAL DETAIL SHARPENING
# ==========================================

def natural_detail_sharpen(image):

    lab = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2LAB
    )

    luminance, a, b = cv2.split(lab)

    blurred = cv2.GaussianBlur(
        luminance,
        (0, 0),
        sigmaX=SHARPEN_SIGMA
    )

    detail = (
        luminance.astype(np.float32)
        - blurred.astype(np.float32)
    )

    # Suppress tiny noise variations
    detail[
        np.abs(detail) < NOISE_THRESHOLD
    ] = 0

    sharpened = (
        luminance.astype(np.float32)
        + detail * SHARPEN_STRENGTH
    )

    sharpened = np.clip(
        sharpened,
        0,
        255
    ).astype(np.uint8)

    return cv2.cvtColor(
        cv2.merge([sharpened, a, b]),
        cv2.COLOR_LAB2BGR
    )


# ==========================================
# LOAD AI ENGINE
# ==========================================

def load_ai_engine():

    if not torch.cuda.is_available():
        raise RuntimeError(
            "NVIDIA CUDA GPU is unavailable."
        )

    print("\nGPU:", torch.cuda.get_device_name(0))

    model_path = Path(
        "backend/models/RealESRGAN_x4plus.pth"
    )

    if not model_path.exists():
        raise FileNotFoundError(
            f"Missing AI model: {model_path}"
        )

    print("Loading Real-ESRGAN...")

    model = RRDBNet(
        num_in_ch=3,
        num_out_ch=3,
        num_feat=64,
        num_block=23,
        num_grow_ch=32,
        scale=4
    )

    engine = RealESRGANer(
        scale=4,
        model_path=str(model_path),
        model=model,
        tile=TILE_SIZE,
        tile_pad=10,
        pre_pad=0,
        half=True,
        gpu_id=0
    )

    print("AI engine ready.")

    return engine


# ==========================================
# ENHANCE INDIVIDUAL FRAME
# ==========================================

def enhance_frame(
    frame,
    engine,
    output_width,
    output_height
):

    # 1. Natural lighting
    corrected = natural_lighting_correction(
        frame
    )

    # 2. AI upscaling
    # GFPGAN intentionally disabled to protect teeth.
    enhanced, _ = engine.enhance(
        corrected,
        outscale=OUTPUT_SCALE
    )

    # 3. Match output dimensions
    if (
        enhanced.shape[1] != output_width
        or enhanced.shape[0] != output_height
    ):

        enhanced = cv2.resize(
            enhanced,
            (output_width, output_height),
            interpolation=cv2.INTER_LANCZOS4
        )

    # 4. Original detail preservation
    original = cv2.resize(
        corrected,
        (output_width, output_height),
        interpolation=cv2.INTER_CUBIC
    )

    final = cv2.addWeighted(
        enhanced,
        1.0 - ORIGINAL_BLEND,
        original,
        ORIGINAL_BLEND,
        0
    )

    # 5. Controlled sharpening
    final = natural_detail_sharpen(final)

    return final


# ==========================================
# VIDEO PROCESSING
# ==========================================

def process_video(input_path, output_path):

    input_file = Path(input_path).resolve()
    output_file = Path(output_path).resolve()

    if not input_file.is_file():
        raise FileNotFoundError(input_file)

    if input_file == output_file:
        raise ValueError(
            "Input and output cannot be the same file."
        )

    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "FFmpeg is not installed or not in PATH."
        )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    cap = cv2.VideoCapture(str(input_file))

    if not cap.isOpened():
        raise RuntimeError(
            "Cannot open input video."
        )

    fps = cap.get(cv2.CAP_PROP_FPS)

    if not math.isfinite(fps) or fps <= 0:
        fps = 30.0

    width = int(
        cap.get(cv2.CAP_PROP_FRAME_WIDTH)
    )

    height = int(
        cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
    )

    source_frames = int(
        cap.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    if width <= 0 or height <= 0 or source_frames <= 0:
        cap.release()

        raise RuntimeError(
            "Invalid video dimensions or frame count."
        )

    total_frames = min(
        source_frames,
        int(math.ceil(fps * MAX_SECONDS))
    )

    duration = total_frames / fps

    output_width = width * OUTPUT_SCALE
    output_height = height * OUTPUT_SCALE

    print("\n" + "=" * 55)
    print("JARVIS V5.1 - NATURAL FACE ENGINE")
    print("=" * 55)

    print(f"Input: {width}x{height}")
    print(
        f"Output: {output_width}x{output_height}"
    )

    print(f"FPS: {fps:.2f}")
    print(f"Duration: {duration:.2f}s")
    print(f"Frames: {total_frames}")

    print("\nNatural lighting: ON")
    print("AI upscaling: ON")
    print("Face reconstruction: OFF")
    print("Detail sharpening: ON")
    print("Maximum duration: 30 seconds")

    engine = load_ai_engine()

    temp_handle = tempfile.NamedTemporaryFile(
        suffix="_v5_temp.mp4",
        prefix="jarvis_",
        dir=str(output_file.parent),
        delete=False
    )

    temp_video = temp_handle.name
    temp_handle.close()

    writer = cv2.VideoWriter(
        temp_video,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (output_width, output_height)
    )

    if not writer.isOpened():

        cap.release()
        os.remove(temp_video)

        raise RuntimeError(
            "Could not initialize video writer."
        )

    frame_number = 0
    start_time = time.time()

    print("\nStarting enhancement...\n")

    try:

        while frame_number < total_frames:

            success, frame = cap.read()

            if not success:
                break

            result = enhance_frame(
                frame,
                engine,
                output_width,
                output_height
            )

            writer.write(result)

            frame_number += 1

            if (
                frame_number % 15 == 0
                or frame_number == total_frames
            ):

                elapsed = time.time() - start_time

                progress = (
                    frame_number / total_frames
                ) * 100

                average_fps = (
                    frame_number / elapsed
                    if elapsed > 0 else 0
                )

                remaining = (
                    (total_frames - frame_number)
                    / average_fps
                    if average_fps > 0 else 0
                )

                print(
                    f"Progress: {progress:.1f}% | "
                    f"{frame_number}/{total_frames} | "
                    f"ETA: {remaining:.0f}s"
                )

    except Exception:

        cap.release()
        writer.release()

        if os.path.exists(temp_video):
            os.remove(temp_video)

        raise

    finally:

        cap.release()
        writer.release()

    if frame_number == 0:

        if os.path.exists(temp_video):
            os.remove(temp_video)

        raise RuntimeError(
            "No frames were processed."
        )

    actual_duration = frame_number / fps

    print("\nAI enhancement complete.")
    print("Combining original audio...")

    command = [
        "ffmpeg",
        "-y",

        "-i", temp_video,
        "-i", str(input_file),

        "-map", "0:v:0",
        "-map", "1:a?",

        "-map_metadata", "1",

        "-c:v", "libx264",
        "-preset", VIDEO_PRESET,
        "-crf", str(VIDEO_CRF),

        "-pix_fmt", "yuv420p",

        "-c:a", "aac",
        "-b:a", AUDIO_BITRATE,

        "-t", f"{actual_duration:.6f}",

        "-movflags", "+faststart",

        str(output_file)
    ]

    try:

        subprocess.run(
            command,
            check=True
        )

        if (
            not output_file.exists()
            or output_file.stat().st_size == 0
        ):

            raise RuntimeError(
                "Output file is invalid."
            )

    except Exception:

        if output_file.exists():
            output_file.unlink()

        raise

    finally:

        if os.path.exists(temp_video):
            os.remove(temp_video)

    torch.cuda.empty_cache()

    elapsed = time.time() - start_time

    print("\n" + "=" * 55)
    print("JARVIS V5.1 COMPLETE")
    print("=" * 55)

    print("Output:", output_file)
    print("Duration:", f"{actual_duration:.2f}s")
    print(
        "Resolution:",
        f"{output_width}x{output_height}"
    )

    print("Frames:", frame_number)
    print("Time:", f"{elapsed:.1f}s")

    print(
        "Size:",
        f"{output_file.stat().st_size / (1024 * 1024):.2f} MB"
    )

    print("=" * 55)


# ==========================================
# MAIN
# ==========================================

if __name__ == "__main__":

    if len(sys.argv) != 3:

        print(
            "Usage: python enhance_video_v5.py "
            "input.mp4 output.mp4"
        )

        sys.exit(1)

    try:

        process_video(
            sys.argv[1],
            sys.argv[2]
        )

    except KeyboardInterrupt:

        print("\nProcessing cancelled.")
        sys.exit(1)

    except Exception as error:

        print("\nV5.1 ERROR:", str(error))
        sys.exit(1)
