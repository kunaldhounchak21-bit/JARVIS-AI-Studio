
import sys
import os
import argparse
import cv2
import torch
import torchvision.transforms.functional as F

# Compatibility fix
sys.modules["torchvision.transforms.functional_tensor"] = F

from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer

MODEL_PATH = "backend/models/RealESRGAN_x4plus.pth"


def enhance_image(input_path, output_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError(f"Input image not found: {input_path}")

    if not torch.cuda.is_available():
        raise RuntimeError("NVIDIA CUDA GPU not available")

    print("GPU:", torch.cuda.get_device_name(0))
    print("Loading AI enhancement model...")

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
        model_path=MODEL_PATH,
        model=model,
        tile=256,
        tile_pad=10,
        pre_pad=0,
        half=True,
        device=torch.device("cuda")
    )

    image = cv2.imread(input_path, cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Could not read input image")

    print("Original dimensions:", image.shape[1], "x", image.shape[0])
    print("Enhancing image with Real-ESRGAN...")

    enhanced, _ = upsampler.enhance(image, outscale=2)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    if not cv2.imwrite(output_path, enhanced):
        raise RuntimeError("Could not save enhanced image")

    print("SUCCESS!")
    print("Enhanced dimensions:", enhanced.shape[1], "x", enhanced.shape[0])
    print("Saved to:", output_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Input image path")
    parser.add_argument("output", help="Output image path")
    args = parser.parse_args()

    enhance_image(args.input, args.output)
