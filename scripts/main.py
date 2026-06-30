import os

def main():
    print("="*50)
    print("Chatterbox-TTS CPU Evaluation Project")
    print("="*50)
    print("\nProyek ini berisi kumpulan script untuk mengevaluasi kualitas")
    print("dan performa model TTS grandhigh/Chatterbox-TTS-Indonesian")
    print("di lingkungan CPU (tanpa CUDA).\n")
    print("Script yang tersedia:")
    print("1. download_model.py : Mengunduh checkpoint model ke cache lokal")
    print("2. generate.py       : Test inferensi pada satu teks")
    print("3. clone.py          : Test voice cloning dengan audio prompt")
    print("4. benchmark.py      : Menjalankan 30+ kalimat dan menyimpan hasil CSV")
    print("\nSilakan jalankan script tersebut secara individual.")
    print("Contoh: python benchmark.py")

if __name__ == "__main__":
    main()
