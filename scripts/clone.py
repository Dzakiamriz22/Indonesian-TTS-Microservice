import os
import time
from app.core import config # Set HF_HOME environment variable
import tempfile
import torch
import torchaudio
import psutil
from chatterbox.tts import ChatterboxTTS
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file
from app.core.config import MODEL_REPO, CHECKPOINT_FILENAME, DEVICE, OUTPUT_DIR, PROMPTS_DIR

def get_ram_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

def ensure_wav_mono(audio_path):
    waveform, sample_rate = torchaudio.load(audio_path)
    if waveform.shape[0] > 1:
        waveform = waveform.mean(dim=0, keepdim=True)
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    torchaudio.save(tmp.name, waveform, sample_rate)
    tmp.close()
    return tmp.name

def load_model():
    print(f"Loading model on {DEVICE.upper()}...")
    start_load = time.time()
    
    model = ChatterboxTTS.from_pretrained(device=DEVICE)
    checkpoint_path = hf_hub_download(repo_id=MODEL_REPO, filename=CHECKPOINT_FILENAME)
    t3_state = load_file(checkpoint_path, device=DEVICE)
    model.t3.load_state_dict(t3_state)
    
    end_load = time.time()
    print(f"Model loaded in {end_load - start_load:.2f} seconds")
    return model

def clone_voice(model, text, audio_prompt_path, output_filename="clone_output.wav"):
    print(f"\nCloning voice using prompt: {audio_prompt_path}")
    print(f"Generating audio for text: '{text}'")
    
    # Konversi input audio ke spesifikasi yang tepat (WAV Mono)
    mono_wav_path = ensure_wav_mono(audio_prompt_path)
    
    ram_before = get_ram_usage()
    start_infer = time.time()
    
    # Generate dengan clone prompt
    wav = model.generate(text, audio_prompt_path=mono_wav_path)
    
    end_infer = time.time()
    ram_after = get_ram_usage()
    
    # Hapus file temporary mono wav
    if mono_wav_path != audio_prompt_path:
        os.unlink(mono_wav_path)
        
    if wav.dim() == 1:
        wav = wav.unsqueeze(0)
    
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    print(f"Saving...")
    torchaudio.save(output_path, wav, model.sr)
    
    print(f"Inference time: {end_infer - start_infer:.2f} seconds")
    print(f"RAM Usage: {ram_after - ram_before:.2f} MB (Current: {ram_after:.2f} MB)")
    print(f"Done. Saved to {output_path}")

if __name__ == "__main__":
    try:
        # Untuk test, silakan letakkan file audio.wav di dalam direktori prompts/
        test_prompt = os.path.join(PROMPTS_DIR, "audio.wav")
        test_text = "Halo, nama saya adalah kecerdasan buatan hasil kloning suara Anda."
        
        if not os.path.exists(test_prompt):
            print(f"Menunggu file {test_prompt}...")
            print(f"Buat file WAV pendek (contoh rekaman suara) lalu simpan ke: {test_prompt}")
            print(f"Kemudian jalankan script ini lagi.")
        else:
            model = load_model()
            clone_voice(model, test_text, test_prompt)
    except Exception as e:
        print(f"\nError: {e}")
        print("\nSolusi:")
        print("Pastikan file audio.wav valid dan merupakan file audio yang dapat dibaca torchaudio.")
