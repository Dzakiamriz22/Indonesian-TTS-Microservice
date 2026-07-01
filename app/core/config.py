import os

# Path Direktori (app/core/config.py, so root is two levels up)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
PROMPTS_DIR = os.path.join(BASE_DIR, "prompts")
MODELS_DIR = os.path.join(BASE_DIR, "models")

# Set HuggingFace Cache Dir
os.environ["HF_HOME"] = MODELS_DIR
# Set PyTorch Cache Dir (untuk berjaga-jaga jika ada model torch hub)
os.environ["TORCH_HOME"] = MODELS_DIR

# Pastikan folder ada
os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(PROMPTS_DIR, exist_ok=True)
os.makedirs(MODELS_DIR, exist_ok=True)

# Konfigurasi Model
MODEL_REPO = "grandhigh/Chatterbox-TTS-Indonesian"
CHECKPOINT_FILENAME = "t3_cfg.safetensors"

# Konfigurasi Device & CUDA Memory Fraction
import torch

DEVICE = os.getenv("DEVICE", "cuda" if torch.cuda.is_available() else "cpu")

# Limit GPU memory fraction per process if configured
CUDA_MEMORY_FRACTION = os.getenv("CUDA_MEMORY_FRACTION")
if CUDA_MEMORY_FRACTION and DEVICE.startswith("cuda"):
    try:
        fraction = float(CUDA_MEMORY_FRACTION)
        torch.cuda.set_per_process_memory_fraction(fraction)
        print(f"Set CUDA memory fraction limit to {fraction}")
    except Exception as e:
        print(f"Failed to set CUDA memory fraction limit: {e}")

# Monkey patch torch.load to force CPU loading if CUDA is not available
if not torch.cuda.is_available():
    original_torch_load = torch.load
    def safe_torch_load(*args, **kwargs):
        kwargs.setdefault('map_location', 'cpu')
        return original_torch_load(*args, **kwargs)
    torch.load = safe_torch_load
