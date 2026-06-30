import os
import time
from app.core import config # Set HF_HOME environment variable
from huggingface_hub import hf_hub_download
from app.core.config import MODEL_REPO, CHECKPOINT_FILENAME, BASE_DIR

def download_safetensors():
    print(f"Loading/Downloading model checkpoint from HuggingFace...")
    print(f"Repo: {MODEL_REPO}")
    print(f"Filename: {CHECKPOINT_FILENAME}")
    
    start_time = time.time()
    
    try:
        # Download (or load from cache) the checkpoint
        checkpoint_path = hf_hub_download(repo_id=MODEL_REPO, filename=CHECKPOINT_FILENAME)
        end_time = time.time()
        
        print(f"\nModel checkpoint loaded successfully!")
        print(f"Path: {checkpoint_path}")
        print(f"Time taken: {end_time - start_time:.2f} seconds")
        return checkpoint_path
    except Exception as e:
        print(f"\nError downloading model: {e}")
        print("\nSolusi:")
        print("1. Pastikan koneksi internet Anda stabil.")
        print("2. Coba jalankan skrip ini kembali.")
        return None

if __name__ == "__main__":
    download_safetensors()
