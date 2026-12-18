
import os
import sys
import argparse
import cv2
import torch
import torchvision.transforms.functional as F

# Compatibility fix for BasicSR
sys.modules["torchvision.transforms.functional_tensor"] = F

from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer
from gfpgan import GFPGANer

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")

REALESRGAN_PATH = os.path.join(MODEL_DIR, "RealESRGAN_x4plus.pth")
GFPGAN_PATH = os.path.join(MODEL_DIR, "GFPGANv1.4.pth")


def enhance_image(input_path, output_path):
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Input not found: {input_path}")

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU not available")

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
        upscale=2,
        arch="clean",
        channel_multiplier=2,
        bg_upsampler=upsampler,
        device=torch.device("cuda")
    )

    image = cv2.imread(input_path, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Could not read input image")

    print("Original:", image.shape[1], "x", image.shape[0])
    print("Running face restoration + background enhancement...")

    _, _, restored = face_restorer.enhance(
        image,
        has_aligned=False,
        only_center_face=False,
        paste_back=True,
        weight=0.40
    )

    if restored is None:
        raise RuntimeError("AI restoration returned no image")

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    if not cv2.imwrite(output_path, restored):
        raise RuntimeError("Could not save enhanced image")

    print("SUCCESS!")
    print("Enhanced:", restored.shape[1], "x", restored.shape[0])
    print("Saved:", output_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input")
    parser.add_argument("output")
    args = parser.parse_args()

    enhance_image(args.input, args.output)
