
import sys
import torch
import torchvision.transforms.functional as F

# Compatibility fix for the installed BasicSR version
sys.modules["torchvision.transforms.functional_tensor"] = F

from basicsr.archs.rrdbnet_arch import RRDBNet
from realesrgan import RealESRGANer

MODEL_PATH = "backend/models/RealESRGAN_x4plus.pth"

print("Checking GPU...")

if not torch.cuda.is_available():
    raise RuntimeError("CUDA GPU not available!")

print("GPU:", torch.cuda.get_device_name(0))
print("Loading Real-ESRGAN model...")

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
    half=False,
    device=torch.device("cuda")
)

print("SUCCESS: Real-ESRGAN model loaded!")
print("GPU memory allocated:",
      round(torch.cuda.memory_allocated(0) / 1024**2), "MB")
