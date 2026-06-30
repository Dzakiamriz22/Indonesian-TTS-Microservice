import os
import time
from app.core import config # Set HF_HOME environment variable
import torch
import torchaudio
import psutil
from chatterbox.tts import ChatterboxTTS
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file
from app.core.config import MODEL_REPO, CHECKPOINT_FILENAME, DEVICE, OUTPUT_DIR

def get_ram_usage():
    process = psutil.Process(os.getpid())
    mem_info = process.memory_info()
    return mem_info.rss / (1024 * 1024)  # Convert to MB

def load_model():
    print(f"Loading model on {DEVICE.upper()}...")
    start_load = time.time()
    
    # 1. Init architecture
    model = ChatterboxTTS.from_pretrained(device=DEVICE)
    
    # 2. Get checkpoint path
    checkpoint_path = hf_hub_download(repo_id=MODEL_REPO, filename=CHECKPOINT_FILENAME)
    
    # 3. Load state dict ke CPU
    t3_state = load_file(checkpoint_path, device=DEVICE)
    model.t3.load_state_dict(t3_state)
    
    end_load = time.time()
    print(f"Model loaded in {end_load - start_load:.2f} seconds")
    return model

def generate_audio(model, text, output_filename="generate_output.wav"):
    print(f"\nGenerating audio for text: '{text}'")
    
    ram_before = get_ram_usage()
    start_infer = time.time()
    
    # Generate tensor audio
    # Pastikan generate berjalan di CPU
    wav = model.generate(text)
    
    end_infer = time.time()
    ram_after = get_ram_usage()
    
    # torchaudio.save expects [channels, frames]
    if wav.dim() == 1:
        wav = wav.unsqueeze(0)
    
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    print(f"Saving...")
    torchaudio.save(output_path, wav, model.sr)
    
    infer_time = end_infer - start_infer
    print(f"Inference time: {infer_time:.2f} seconds")
    print(f"RAM Usage: {ram_after - ram_before:.2f} MB (Current: {ram_after:.2f} MB)")
    print(f"Sample Rate: {model.sr} Hz")
    print(f"Done. Saved to {output_path}")
    
    return output_path, infer_time, ram_after, model.sr

if __name__ == "__main__":
    try:
        model = load_model()
        text_to_test = "Ini adalah pengujian Text to Speech menggunakan prosesor CPU tanpa mengandalkan GPU."
        generate_audio(model, text_to_test)
    except Exception as e:
        print(f"\nError: {e}")
        print("\nSolusi Kemungkinan:")
        print("1. Jika Error OOM (Out Of Memory): Tutup aplikasi lain, model ini cukup berat.")
        print("2. Jika module tidak ditemukan: Jalankan 'pip install -r requirements.txt'.")
