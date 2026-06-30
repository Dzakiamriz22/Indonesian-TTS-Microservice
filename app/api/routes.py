import os
import tempfile
from fastapi import APIRouter, Form, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from app.core import config
from app.services.tts_service import tts_service

router = APIRouter()

DEFAULT_PROMPT = os.path.join(config.PROMPTS_DIR, "audio.wav")

def remove_file(path: str):
    if path and os.path.exists(path):
        try:
            os.unlink(path)
        except Exception:
            pass

@router.post("")
async def api_tts_clone(background_tasks: BackgroundTasks, text: str = Form(...), audio_file: UploadFile = File(None)):
    if tts_service.model is None:
        raise HTTPException(status_code=503, detail="Model is still loading or failed to load.")
    
    use_default = True
    temp_input_path = None
    
    if audio_file is not None:
        use_default = False
        _, ext = os.path.splitext(audio_file.filename)
        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
            tmp.write(await audio_file.read())
            temp_input_path = tmp.name
    
    prompt_path = temp_input_path if not use_default else DEFAULT_PROMPT
    
    if not os.path.exists(prompt_path):
        if temp_input_path:
            os.unlink(temp_input_path)
        raise HTTPException(status_code=400, detail="File suara default tidak ditemukan dan tidak ada file diunggah.")

    try:
        output_path = tts_service.generate_clone(text, prompt_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal generate audio: {str(e)}")
    finally:
        if temp_input_path and os.path.exists(temp_input_path):
            os.unlink(temp_input_path)

    # Karena kita sudah menggunakan sistem Cache Pintar (MD5), 
    # file tidak dihapus agar request berikutnya dengan teks yang sama 
    # bisa dilayani secara instan tanpa perlu generate ulang 45 detik.
    return FileResponse(output_path, media_type="audio/wav", filename=os.path.basename(output_path))
