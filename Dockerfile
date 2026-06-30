# Gunakan image Python ringan
FROM python:3.10-slim

# Install library OS yang dibutuhkan untuk pemrosesan audio (libsndfile dll)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsndfile1 \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Atur working directory di dalam container
WORKDIR /code

# Copy requirements terlebih dahulu untuk cache layer Docker
COPY requirements.txt .

# Install pustaka Python (Mendukung opsi CPU-only untuk local dev)
ARG USE_CPU=0
RUN pip install --no-cache-dir --upgrade pip && \
    if [ "$USE_CPU" = "1" ] ; then \
        pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt ; \
    else \
        pip install --no-cache-dir -r requirements.txt ; \
    fi

# Copy seluruh kode aplikasi
COPY . .

# Eksekusi script agar model terunduh ke dalam image (opsional, agar saat runtime tidak perlu download)
# RUN python scripts/download_model.py

# Expose port yang digunakan Uvicorn
EXPOSE 8000

# Jalankan server FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
