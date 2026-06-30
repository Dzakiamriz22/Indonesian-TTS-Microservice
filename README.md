# 🎙️ Indonesian TTS Microservice

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.138-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-Apache%202.0-green.svg)

Microservice **Text-to-Speech (TTS)** berbahasa Indonesia berkualitas tinggi yang dirancang khusus untuk berbagai kebutuhan otomatisasi suara, seperti *Customer Service* otomatis, Asisten Virtual, atau integrasi aplikasi pihak ketiga. Sistem ini dibangun menggunakan framework **FastAPI** dan didukung oleh model AI kloning suara mutakhir.

Sistem ini didesain agar sangat modular, tahan terhadap *AI Hallucination* pada teks LLM yang panjang, dan sangat hemat *resource* komputasi (VPS Ready).

---

## ✨ Fitur Utama

- **🇮🇩 Suara Natural Bahasa Indonesia**: Menghasilkan artikulasi dan intonasi tingkat manusia, ideal untuk interaksi suara otomatis.
- **🧠 Zero-Shot Voice Cloning**: Mampu meniru gaya dan nada suara target hanya dari file `.wav` berdurasi 5-10 detik.
- **⚡ Smart Caching (MD5)**: Mengingat teks yang pernah di-*generate*. Request dengan teks & prompt yang sama akan langsung dikembalikan dalam hitungan milidetik dari *cache*, menghemat 100% beban CPU/GPU.
- **🛡️ Anti-Hallucination (Sentence Chunking)**: Otomatis memecah paragraf panjang dari LLM menjadi kalimat-kalimat pendek, lalu menggabungkannya kembali dengan jeda napas buatan (*silence padding*) 0.4 detik agar terdengar sangat natural dan bebas *looping*.
- **🐳 Production-Ready (Docker)**: Konfigurasi `Dockerfile` industri yang mengisolasi dependensi audio (ffmpeg/libsndfile) sehingga 100% aman di-deploy ke VPS Linux manapun.
- **🖥️ Web UI Terintegrasi**: Datang dengan antarmuka web (*tester*) sederhana di *root* untuk memudahkan pengujian suara.

---

## 📂 Arsitektur Direktori

```text
.
├── app/
│   ├── api/routes.py       # Definisi Endpoint API (POST /tts)
│   ├── core/config.py      # Konfigurasi sistem (Path & Environment)
│   ├── services/           # Logika AI (Chunking, MD5 Caching, Inference)
│   └── templates/          # Tampilan Web UI (index.html)
├── scripts/                # Kumpulan skrip CLI bawaan (benchmark, uji coba manual)
├── models/                 # [Dihiraukan Git] Folder otomatis untuk model AI (2.1 GB)
├── output/                 # [Dihiraukan Git] Tempat penyimpanan sementara & cache (.wav)
├── prompts/                # Tempat menyimpan file referensi suara (.wav/.mp3)
├── Dockerfile              # Resep build untuk kontainer VPS
└── requirements.txt        # Dependensi Python
```

---

## 🚀 Panduan Instalasi (Lokal)

### Prasyarat
- Python 3.10 atau lebih baru.
- *(Opsional)* NVIDIA GPU + CUDA Toolkit untuk kecepatan *real-time*.

### Langkah-langkah
1. **Clone Repositori:**
   ```bash
   git clone https://github.com/Dzakiamriz22/Indonesian-TTS-Microservice.git
   cd Indonesian-TTS-Microservice
   ```
2. **Setup Virtual Environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Mac/Linux
   venv\Scripts\activate     # Windows
   ```
3. **Instalasi Pustaka:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Jalankan Server API:**
   ```bash
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
   *Buka `http://127.0.0.1:8000` di browser untuk mengakses Web UI.*

---

## 🐳 Panduan Deployment (VPS / Docker)

Deployment paling direkomendasikan untuk mencegah isu OS atau pustaka Audio bawaan.

1. **Build Image Docker:**
   ```bash
   docker build -t chatterbox-tts-id .
   ```
2. **Jalankan Container:**
   ```bash
   docker run -d -p 8000:8000 --name tts-api -v "$(pwd)/models:/code/models" -v "$(pwd)/output:/code/output" chatterbox-tts-id
   ```
   *(Penambahan `-v` bertujuan agar model 2GB tidak perlu di-download ulang jika container di-restart).*

---

## 🔌 API Reference & Penggunaan

API ini menggunakan metode RESTful dan menerima `multipart/form-data`. Sistem Anda dapat berkomunikasi dengan microservice ini melalui HTTP POST.

### `POST /tts`
Menghasilkan (atau mengambil dari cache) suara dari teks yang diberikan.

**Parameter:**
- `text` *(string, required)*: Teks yang ingin diubah menjadi suara.
- `audio_file` *(file, optional)*: File `.wav` atau `.mp3` berdurasi 5-10 detik sebagai referensi (*Voice Cloning*). Jika dikosongkan, API akan menggunakan suara bawaan di folder `prompts/`.

### 1. Contoh Request (cURL)
```bash
curl -X 'POST' \
  'http://localhost:8000/tts' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'text=Halo! Perkenalkan, saya adalah asisten virtual. Semoga suara yang dihasilkan terdengar alami, jelas, dan nyaman didengar. Terima kasih.'
```

### 2. Contoh Request (Python `requests`)
Sangat cocok untuk diintegrasikan ke *backend* sistem Anda:
```python
import requests

url = "http://localhost:8000/tts"
payload = {'text': 'Halo! Perkenalkan, saya adalah asisten virtual. Semoga suara yang dihasilkan terdengar alami, jelas, dan nyaman didengar. Terima kasih.'}
# files = {'audio_file': open('suara_cs_rani.wav', 'rb')} # Uncomment untuk clone suara custom

response = requests.post(url, data=payload) # tambahkan files=files jika clone
if response.status_code == 200:
    with open("hasil_output.wav", "wb") as f:
        f.write(response.content)
    print("Audio berhasil disimpan!")
```

### Contoh Output (Response)
Server **TIDAK** mengembalikan teks JSON, melainkan langsung melakukan *streaming* data **Binary Audio (`audio/wav`)**. 
Hal ini mempermudah sistem Anda untuk langsung memutar (*stream*) hasilnya.

Status Code: `200 OK`  
Content-Type: `audio/wav`

---

## 📝 Contoh Skenario (Input Teks & Output)

Untuk mendapatkan hasil yang paling optimal dan natural, Anda **wajib** memperhatikan format tanda baca. Sistem ini memotong kalimat (*Sentence Chunking*) berdasarkan tanda baca (titik `.`, tanda tanya `?`, dan seru `!`) untuk merangkai audio.

### 🎧 Contoh Skenario & Hasil Audio

**✅ Teks yang Sangat Baik (Best Practice):**
> *"Halo! Perkenalkan, saya adalah asisten virtual. Semoga suara yang dihasilkan terdengar alami, jelas, dan nyaman didengar. Terima kasih."*

Klik tautan di bawah ini untuk mendengarkan langsung sampel audio dari teks di atas:
👉 **[Dengarkan Hasil Audio (WAV)](assets/hasil_clone.wav)**
*(Sistem akan mendeteksi 4 kalimat terpisah dan menyelipkan jeda napas buatan selama 0.4 detik di antaranya, sehingga audio terdengar bersih, natural, dan 100% bebas halusinasi).*

**❌ Teks yang Kurang Baik:**
> *"halo perkenalkan saya budi dari asuransi x kami ingin menawarkan promo menarik untuk anda hari ini apakah anda ada waktu"*
> **Hasil Output:** AI akan memproses teks yang terlalu panjang sekaligus. Suara akan terdengar terburu-buru, kekurangan napas, dan memiliki risiko tinggi mengalami halusinasi (*ngelantur*) di akhir audio.

---

## ⚠️ Aturan Penggunaan, Etika, & Risiko (Disclaimer)

Mengingat Microservice ini ditenagai oleh model Generative AI yang memiliki kemampuan **Zero-Shot Voice Cloning**, Anda (sebagai *developer* atau instansi) wajib memahami aturan main dan risikonya:

1. **Persetujuan Suara (Consent):** Anda **dilarang keras** melakukan kloning terhadap suara tokoh publik, selebritas, politikus, atau individu manapun tanpa izin (*explicit consent*) dari pemilik suara asli. Gunakanlah sampel suara dari karyawan/agen Anda sendiri yang telah memberikan izin.
2. **Deepfake & Penipuan (Scam):** Penyalahgunaan teknologi API ini untuk tujuan kejahatan siber, *Social Engineering*, pemerasan, atau penyebaran hoaks adalah pelanggaran serius dan sepenuhnya berada di luar tanggung jawab *developer* proyek ini. Pengguna tunduk pada hukum ITE yang berlaku di negaranya. 

---

## 🙏 Atribusi & Penghargaan (Tribute)

Microservice ini tidak akan terwujud tanpa dedikasi dari komunitas Open Source dan para peneliti AI. Sistem ini ditenagai oleh model [grandhigh/Chatterbox-TTS-Indonesian](https://huggingface.co/grandhigh/Chatterbox-TTS-Indonesian), yang merupakan hasil *fine-tuning* bahasa Indonesia dari arsitektur dasar Chatterbox.

Kami memberikan kredit dan atribusi penuh kepada pihak-pihak berikut:

1. **Model Penulis & Fine-Tuner**: [grandhigh](https://huggingface.co/grandhigh) atas usahanya melatih model ini untuk bahasa Indonesia menggunakan dataset gabungan (Espeak-ID, FLEURS, dan ind_famal).
2. **Model Dasar (Base Architecture)**: Tim **Resemble AI** yang telah menciptakan arsitektur [Chatterbox-TTS](https://github.com/resemble-ai/chatterbox).
3. **Dataset (FLEURS)**: Google dan tim peneliti (Conneau et al.) yang menciptakan dataset *Few-shot Learning Evaluation of Universal Representations of Speech* (FLEURS).

### Sitasi Riset
```bibtex
@misc{chatterboxtts2025,
  author       = {{Resemble AI}},
  title        = {{Chatterbox-TTS}},
  year         = {2025},
  howpublished = {\url{https://github.com/resemble-ai/chatterbox}},
}

@article{fleurs2022arxiv,
  title = {FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech},
  author = {Conneau, Alexis and Ma, Min and Khanuja, Simran and Zhang, Yu and Axelrod, Vera and Dalmia, Siddharth and Riesa, Jason and Rivera, Clara and Bapna, Ankur},
  journal={arXiv preprint arXiv:2205.12446},
  year = {2022},
}
```

## 📄 Lisensi
Sistem Microservice API ini dan model AI di dalamnya dilisensikan di bawah [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0). Anda bebas untuk menggunakan, memodifikasi, dan mendistribusikannya untuk keperluan komersial maupun non-komersial dengan menyertakan atribusi yang sesuai.
