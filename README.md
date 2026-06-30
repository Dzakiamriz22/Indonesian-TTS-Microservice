# 🎙️ Indonesian Text-to-Speech (TTS) Microservice

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.138-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-AI-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![License](https://img.shields.io/badge/License-Apache%202.0-green.svg?style=for-the-badge)

Selamat datang di repositori **Indonesian TTS Microservice**. Sistem ini adalah layanan *Text-to-Speech* berbasis AI mutakhir yang dirancang khusus untuk menghasilkan suara berbahasa Indonesia dengan intonasi natural tingkat manusia. Sangat cocok diintegrasikan untuk kebutuhan *Customer Service Otomatis*, *Asisten Virtual*, hingga *Sistem Notifikasi*.

Ditenagai oleh framework **FastAPI** untuk performa maksimal dan didesain agar sangat efisien secara komputasi (*VPS & Production Ready*).

---

## 📑 Daftar Isi
- [Fitur Unggulan](#-fitur-unggulan)
- [Mulai Cepat (Local Development)](#-mulai-cepat-local-development)
  - [1. Instalasi (Pertama Kali)](#1-instalasi-pertama-kali)
  - [2. Menjalankan Layanan (Penggunaan Sehari-hari)](#2-menjalankan-layanan-penggunaan-sehari-hari)
- [Panduan Deployment (Docker & VPS)](#-panduan-deployment-docker--vps)
- [Dokumentasi API](#-dokumentasi-api--penggunaan)
- [Arsitektur Sistem](#-arsitektur-sistem)
- [Praktik Terbaik (Best Practices)](#-praktik-terbaik-best-practices)
- [Etika & Risiko](#-aturan-penggunaan-etika--risiko-disclaimer)

---

## ✨ Fitur Unggulan

- **🇮🇩 Artikulasi Natural**: Menghasilkan suara bahasa Indonesia dengan gaya bicara yang sangat alami, bukan sekadar "suara robot".
- **🧠 Zero-Shot Voice Cloning**: Mampu meniru gaya dan nada suara target hanya dengan menggunakan sampel file audio `.wav` berdurasi 5-10 detik.
- **⚡ Smart MD5 Caching**: Mengingat setiap kalimat yang pernah di-*generate*. Teks yang sama akan dikembalikan dari *cache* dalam hitungan milidetik, menghemat 100% beban komputasi CPU/GPU.
- **🛡️ Anti-Hallucination**: Dilengkapi algoritma *Sentence Chunking* otomatis. Paragraf panjang akan dipecah menjadi kalimat pendek dan digabung kembali dengan jeda napas (*silence padding*) 0.4 detik agar terdengar mulus dan mencegah error AI.
- **🐳 Docker Ready**: Siap di-deploy ke lingkungan VPS Linux manapun tanpa khawatir bentrok *library* audio (ffmpeg/libsndfile).
- **🖥️ Web UI Tester**: Tersedia antarmuka antarmuka grafis (GUI) bawaan untuk melakukan pengetesan suara secara langsung melalui browser.

---

## 🚀 Mulai Cepat (Local Development)

Panduan ini ditujukan bagi Anda yang ingin menjalankan atau mengembangkan microservice ini secara lokal di komputer / laptop Anda.

### Prasyarat Sistem
- Python 3.10 atau versi lebih baru.
- *(Opsional)* NVIDIA GPU + CUDA Toolkit untuk proses generasi suara instan (*real-time*).

### 1. Instalasi (Pertama Kali)
Lakukan langkah-langkah di bawah ini **hanya satu kali** saat Anda baru pertama kali mengunduh repositori ini.

**A. Clone Repositori**
```bash
git clone https://github.com/Dzakiamriz22/Indonesian-TTS-Microservice.git
cd Indonesian-TTS-Microservice
```

**B. Buat & Aktifkan Virtual Environment (VENV)**
```bash
python -m venv venv

# Untuk Mac/Linux:
source venv/bin/activate  

# Untuk Windows (Command Prompt / PowerShell):
venv\Scripts\activate     
```

**C. Instalasi Dependensi (Pilih Sesuai Perangkat Anda)**
> 💡 **Penting:** PyTorch memiliki ukuran yang sangat besar. Pilihlah metode instalasi yang paling sesuai untuk menghindari penuhnya kapasitas hardisk (Drive C) Anda.

* Opsi 1: **Tanpa GPU / Hemat Storage (Direkomendasikan untuk Laptop)**
  ```bash
  pip install --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt
  ```
* Opsi 2: **Memiliki GPU NVIDIA (CUDA)**
  ```bash
  pip install -r requirements.txt
  ```

---

### 2. Menjalankan Layanan (Penggunaan Sehari-hari)
Setelah proses instalasi di atas selesai, Anda tidak perlu mengulanginya lagi. Jika esok hari Anda menyalakan komputer dan ingin menjalankan sistem ini kembali, cukup ikuti 2 langkah mudah ini:

1. **Buka Terminal di Folder Project & Aktifkan VENV**
   ```bash
   # Windows
   venv\Scripts\activate     

   # Mac/Linux
   source venv/bin/activate  
   ```
   *(Pastikan ada tulisan `(venv)` di sebelah kiri prompt terminal Anda).*

2. **Jalankan Server API FastAPI**
   ```bash
   uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
   
🎉 **Selesai!** Layanan kini telah berjalan. Buka [http://127.0.0.1:8000](http://127.0.0.1:8000) di browser Anda untuk mengakses Web UI tester.

---

## 🐳 Panduan Deployment (Docker & VPS)

Untuk skala produksi (Production), kami sangat merekomendasikan penggunaan Docker untuk mencegah masalah dependensi pustaka audio (*ffmpeg/libsndfile*).

### 1. Build Image Docker
* **Untuk lingkungan VPS (GPU/CUDA)**:
  ```bash
  docker build -t chatterbox-tts-id .
  ```
* **Untuk lingkungan Lokal (Hemat Storage / CPU-only)**:
  ```bash
  docker build --build-arg USE_CPU=1 -t chatterbox-tts-id .
  ```

### 2. Menjalankan Container
Gunakan perintah berikut untuk menjalankan layanan di latar belakang (*detached mode*). Kami melakukan *volume mounting* (`-v`) agar model AI yang berukuran besar (>2GB) tidak perlu diunduh ulang setiap kali *container* direstart.

```bash
docker run -d -p 8000:8000 \
  --name tts-api \
  -v "$(pwd)/models:/code/models" \
  -v "$(pwd)/output:/code/output" \
  chatterbox-tts-id
```

---

## 🔌 Dokumentasi API & Penggunaan

Layanan ini menggunakan arsitektur RESTful API dengan format `multipart/form-data`.

### Endpoint: `POST /tts`
Endpoint utama untuk mengonversi teks menjadi file audio (WAV).

**Parameter Request:**
- `text` *(string, wajib)*: Teks berbahasa Indonesia yang ingin disintesis.
- `audio_file` *(file audio, opsional)*: File `.wav` atau `.mp3` (durasi 5-10 detik) yang akan dijadikan referensi untuk *Voice Cloning*. Jika dikosongkan, sistem akan menggunakan suara default.

### Contoh Permintaan (Request)

**Menggunakan cURL (Terminal):**
```bash
curl -X 'POST' \
  'http://localhost:8000/tts' \
  -H 'accept: application/json' \
  -H 'Content-Type: multipart/form-data' \
  -F 'text=Halo! Perkenalkan, saya adalah asisten virtual Anda hari ini.'
```

**Menggunakan Python (Requests):**
Sangat cocok untuk dihubungkan dengan *backend* Node.js, Python, atau PHP Anda.
```python
import requests

url = "http://localhost:8000/tts"
payload = {'text': 'Halo! Perkenalkan, saya adalah asisten virtual Anda hari ini.'}

# Hapus tanda pagar di bawah jika ingin menggunakan fitur Voice Cloning
# files = {'audio_file': open('sampel_suara_rani.wav', 'rb')} 

response = requests.post(url, data=payload) # Tambahkan parameter `files=files` jika menggunakan Voice Cloning

if response.status_code == 200:
    with open("hasil_output.wav", "wb") as f:
        f.write(response.content)
    print("Audio berhasil disintesis dan disimpan!")
else:
    print("Gagal:", response.text)
```

### Format Balasan (Response)
Sistem **TIDAK** mengembalikan JSON. Sistem ini melakukan metode *Direct Streaming* data **Binary Audio (`audio/wav`)**. 
Hal ini memungkinkan aplikasi Anda untuk langsung memutar (*playback*) hasil audio tanpa harus mem-parsing JSON terlebih dahulu.

- **Status Code:** `200 OK`
- **Content-Type:** `audio/wav`

---

## 📂 Arsitektur Sistem

Struktur direktori didesain sedemikian rupa agar modular dan mudah dirawat:

```text
.
├── app/
│   ├── api/routes.py       # Definisi Routing API
│   ├── core/config.py      # Konfigurasi Sistem (Environment)
│   ├── services/           # Logika Bisnis (Model TTS, Chunking, Caching)
│   └── templates/          # Halaman Antarmuka Web (UI)
├── scripts/                # Alat utilitas untuk benchmark & pengujian manual
├── models/                 # [Otomatis] Direktori penyimpanan Model AI (~2 GB)
├── output/                 # [Otomatis] Direktori penyimpanan Cache Audio (.wav)
├── prompts/                # Koleksi file referensi suara bawaan
├── Dockerfile              # Konfigurasi sistem kontainerisasi
└── requirements.txt        # Daftar dependensi modul Python
```

---

## 💡 Praktik Terbaik (Best Practices)

Kualitas audio yang dihasilkan sangat bergantung pada tata bahasa teks masukan (*input*). Algoritma *Sentence Chunking* pada sistem ini mendeteksi tanda baca (titik `.`, koma `,`, tanda tanya `?`, dan tanda seru `!`) untuk mengambil napas.

✅ **Contoh Teks Terstruktur (Direkomendasikan):**
> *"Halo! Selamat datang di layanan pelanggan kami. Ada yang bisa saya bantu hari ini? Mohon siapkan nomor referensi Anda, agar kami dapat memprosesnya dengan cepat."*

❌ **Contoh Teks Buruk (Dihindari):**
> *"halo selamat datang di layanan pelanggan kami ada yang bisa saya bantu hari ini mohon siapkan nomor referensi anda agar kami dapat memprosesnya dengan cepat"*

**Dampak Teks Buruk:** Model akan mencoba membaca keseluruhan paragraf dalam satu tarikan napas. Ini akan menyebabkan suara terdengar sangat terburu-buru, terdistorsi, atau bahkan model AI mengalami "halusinasi" (*babbling*) di ujung kalimat. Selalu berikan tanda baca yang baik dan benar!

---

## ⚠️ Aturan Penggunaan, Etika & Risiko (Disclaimer)

Microservice ini memiliki teknologi **Zero-Shot Voice Cloning** yang sangat kuat. Sebagai *developer* atau institusi pengadopsi, Anda **WAJIB** menyetujui ketentuan berikut:

1. **Prinsip Persetujuan (Consent):** Dilarang keras melakukan kloning suara figur publik, pejabat, atau individu tanpa izin tertulis (*explicit consent*). Gunakanlah sampel suara dari internal perusahaan yang telah setuju suaranya dijadikan asisten.
2. **Kejahatan Siber:** Penyalahgunaan teknologi ini untuk rekayasa sosial (*Social Engineering*), penipuan (*Scam*), atau pemerasan (*Deepfake audio*) adalah tindakan kriminal murni. Penulis dan kontributor repositori ini terlepas dari segala tuntutan hukum akibat penyalahgunaan alat ini oleh pihak ketiga.

---

## 🙏 Penghargaan & Atribusi

Proyek sumber terbuka (*Open Source*) ini berdiri di atas inovasi luar biasa dari para peneliti AI di seluruh dunia:

1. [**grandhigh**](https://huggingface.co/grandhigh) - Atas kontribusinya melakukan *fine-tuning* dataset Indonesia pada model Chatterbox.
2. **Resemble AI** - Atas arsitektur model revolusioner [Chatterbox-TTS](https://github.com/resemble-ai/chatterbox).
3. **Google (Conneau et al.)** - Atas inisiatif dataset bahasa universal (FLEURS).

## 📄 Lisensi
Sistem ini menggunakan **Apache License 2.0**. Anda bebas untuk menggunakan, memodifikasi, dan mendistribusikan kode ini untuk keperluan komersial (Production) maupun pribadi, asalkan tetap menyertakan atribusi yang tepat.
