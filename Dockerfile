# Gunakan image Python ringan berbasis Debian (stabil untuk ML/PyTorch)
FROM python:3.11-slim

# Install library OS yang dibutuhkan untuk pemrosesan audio, git, dan build-essential
RUN apt-get update && apt-get install -y --no-install-recommends \
    libsndfile1 \
    ffmpeg \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Atur working directory di dalam container
WORKDIR /code

# Copy requirements terlebih dahulu untuk cache layer Docker
COPY requirements.txt .

# Install pustaka Python dengan dukungan CUDA 12.1 atau CPU-only
ARG USE_CPU=0
RUN pip install --no-cache-dir --upgrade pip && \
    if [ "$USE_CPU" = "1" ] ; then \
        pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cpu -r requirements.txt ; \
    else \
        pip install --no-cache-dir --extra-index-url https://download.pytorch.org/whl/cu121 -r requirements.txt ; \
    fi

# Copy seluruh kode aplikasi
COPY . .

# Expose port yang digunakan Uvicorn
EXPOSE 8000

# Jalankan server FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
