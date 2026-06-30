import os
import time
from app.core import config # Set HF_HOME environment variable
import pandas as pd
import psutil
from app.core.config import OUTPUT_DIR, BASE_DIR
from sample_texts import SAMPLES
from scripts.generate import load_model, generate_audio

def get_ram_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

def run_benchmark():
    print("="*50)
    print("MEMULAI BENCHMARK EVALUASI TTS (CPU)")
    print("="*50)
    
    try:
        model = load_model()
    except Exception as e:
        print(f"Gagal memuat model: {e}")
        return

    results = []
    
    for i, sample in enumerate(SAMPLES, 1):
        name = sample["name"]
        text = sample["text"]
        char_len = len(text)
        
        print(f"\n[{i}/{len(SAMPLES)}] Memproses: {name} ({char_len} chars)")
        
        output_filename = f"bench_{name}.wav"
        
        ram_before = get_ram_usage()
        
        try:
            # Menggunakan generate_audio yang mengembalikan path, infer_time, ram, sr
            import time
            start_infer = time.time()
            wav = model.generate(text)
            infer_time = time.time() - start_infer
            
            # Hitung durasi audio (frames / sample_rate)
            # asumsikan shape: [frames] atau [channels, frames]
            if wav.dim() == 1:
                frames = wav.shape[0]
                wav = wav.unsqueeze(0)
            else:
                frames = wav.shape[1]
            
            audio_duration = frames / model.sr
            
            # Simpan
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            import torchaudio
            torchaudio.save(output_path, wav, model.sr)
            
            ram_after = get_ram_usage()
            ram_diff = ram_after - ram_before
            
            status = "Sukses"
            
            print(f" - Durasi Audio: {audio_duration:.2f} s")
            print(f" - Inferensi   : {infer_time:.2f} s")
            print(f" - RAM Diff    : {ram_diff:.2f} MB (Total: {ram_after:.2f} MB)")
            
        except Exception as e:
            print(f" - GAGAL: {e}")
            audio_duration = 0
            infer_time = 0
            ram_after = get_ram_usage()
            status = "Gagal"

        results.append({
            "Nama Sample": name,
            "Karakter": char_len,
            "Teks": text,
            "Durasi Audio (s)": round(audio_duration, 2),
            "Lama Inference (s)": round(infer_time, 2),
            "RAM Akhir (MB)": round(ram_after, 2),
            "Status": status
        })

    # Simpan ke CSV
    csv_path = os.path.join(BASE_DIR, "benchmark.csv")
    df = pd.DataFrame(results)
    df.to_csv(csv_path, index=False)
    
    print("="*50)
    print(f"BENCHMARK SELESAI!")
    print(f"Total berhasil: {len(df[df['Status'] == 'Sukses'])} / {len(df)}")
    print(f"Hasil disimpan di: {csv_path}")
    print("="*50)

if __name__ == "__main__":
    run_benchmark()
