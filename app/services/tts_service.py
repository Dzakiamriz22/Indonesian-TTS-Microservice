import os
import time
import tempfile
import torch
import torchaudio

# config must be imported early to set HF_HOME and torch.load patch
from app.core import config 
from chatterbox.tts import ChatterboxTTS
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file

class TTSService:
    def __init__(self):
        self.model = None

    def load_model(self):
        if self.model is not None:
            return
            
        print(f"Loading model on {config.DEVICE.upper()} (this takes some time)...")
        start_time = time.time()
        
        # Enable TF32 for Ampere and Ada Lovelace GPUs (RTX 4000) for faster matrix multiplications
        if torch.cuda.is_available():
            torch.backends.cuda.matmul.allow_tf32 = True
            torch.backends.cudnn.allow_tf32 = True
            
        # Initialize architecture on target device
        self.model = ChatterboxTTS.from_pretrained(device=config.DEVICE)
        checkpoint_path = hf_hub_download(repo_id=config.MODEL_REPO, filename=config.CHECKPOINT_FILENAME)
        
        # Load state dict to CPU first to avoid double VRAM allocation
        t3_state = load_file(checkpoint_path, device="cpu")
        self.model.t3.load_state_dict(t3_state)
        
        # Force disable output_attentions to enable PyTorch SDPA (FlashAttention/Scaled Dot Product Attention)
        for attr in ["t3", "s3gen", "ve"]:
            if hasattr(self.model, attr):
                sub_model = getattr(self.model, attr)
                if hasattr(sub_model, "config"):
                    sub_model.config.output_attentions = False
                    sub_model.config.attn_implementation = "sdpa"
        
        # Free CPU memory and clear CUDA cache to minimize VRAM footprint
        del t3_state
        import gc
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
        print(f"Model successfully loaded in {time.time() - start_time:.2f} seconds!")

    def ensure_wav_mono(self, audio_path: str) -> str:
        waveform, sample_rate = torchaudio.load(audio_path)
        if waveform.shape[0] > 1:
            waveform = waveform.mean(dim=0, keepdim=True)
        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        torchaudio.save(tmp.name, waveform, sample_rate)
        tmp.close()
        return tmp.name

    def split_sentences(self, text: str):
        import re
        # Memecah teks berdasarkan titik, tanda tanya, atau seru.
        raw_sentences = re.split(r'(?<=[.!?])\s+', text.strip())
        sentences = [s.strip() for s in raw_sentences if s.strip()]
        
        # Gabungkan kalimat yang terlalu pendek (<= 3 kata) ke kalimat berikutnya
        # Hal ini mencegah error AI (index out of range) jika input kata terlalu pendek seperti "Halo!"
        merged = []
        buffer = ""
        for s in sentences:
            if buffer:
                buffer += " " + s
            else:
                buffer = s
                
            if len(buffer.split()) >= 3:
                merged.append(buffer)
                buffer = ""
                
        if buffer:
            if merged:
                merged[-1] += " " + buffer
            else:
                merged.append(buffer)
                
        return merged

    def generate_clone(self, text: str, prompt_path: str) -> str:
        if self.model is None:
            raise RuntimeError("Model is not loaded.")
            
        import hashlib
        # Membuat hash unik berdasarkan teks dan nama file prompt
        unique_string = f"{text}_{os.path.basename(prompt_path)}"
        file_hash = hashlib.md5(unique_string.encode('utf-8')).hexdigest()
        output_filename = f"cache_{file_hash}.wav"
        output_path = os.path.join(config.OUTPUT_DIR, output_filename)
        
        # Cek apakah audio untuk kalimat ini sudah pernah dibuat sebelumnya (Cache Hit)
        if os.path.exists(output_path):
            print(f"Cache hit! Menggunakan file yang sudah ada: {output_filename}")
            return output_path
            
        mono_prompt = self.ensure_wav_mono(prompt_path)
        
        try:
            sentences = self.split_sentences(text)
            all_wavs = []
            
            # Buat jeda hening (silence) selama 0.4 detik untuk diselipkan antar kalimat
            sr = self.model.sr
            silence = torch.zeros(1, int(sr * 0.4))
            
            device_type = "cuda" if config.DEVICE.startswith("cuda") else "cpu"
            dtype = torch.bfloat16 if device_type == "cuda" and torch.cuda.is_bf16_supported() else torch.float16 if device_type == "cuda" else torch.float32
            
            for i, sentence in enumerate(sentences):
                print(f"Generating chunk {i+1}/{len(sentences)}: {sentence}")
                
                if device_type == "cuda":
                    with torch.autocast(device_type=device_type, dtype=dtype):
                        wav = self.model.generate(sentence, audio_prompt_path=mono_prompt)
                else:
                    wav = self.model.generate(sentence, audio_prompt_path=mono_prompt)
                
                if wav.dim() == 1:
                    wav = wav.unsqueeze(0)
                    
                all_wavs.append(wav)
                all_wavs.append(silence)
                
            # Gabungkan semua kepingan audio, buang silence di akhir
            if all_wavs:
                final_wav = torch.cat(all_wavs[:-1], dim=1)
            else:
                final_wav = torch.zeros(1, sr)
                
            torchaudio.save(output_path, final_wav, sr)
            return output_path
        finally:
            if mono_prompt != prompt_path:
                os.unlink(mono_prompt)

# Global singleton instance
tts_service = TTSService()
