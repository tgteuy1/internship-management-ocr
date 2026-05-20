"""
Typhoon OCR Microservice — รันแยกจาก Backend เพื่อไม่กิน RAM/CPU ของเว็บหลัก
Deploy บน Railway / Render / VPS / RunPod (แนะนำมี GPU ถ้าต้องการเร็ว)
"""
import os
import tempfile
from typing import Optional

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ocr_engine import process_document_ocr

API_KEY = os.getenv("OCR_API_KEY", "")
ALLOWED_ORIGINS = os.getenv("OCR_CORS_ORIGINS", "*").split(",")

app = FastAPI(title="Typhoon OCR API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS if ALLOWED_ORIGINS != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _check_api_key(x_api_key: Optional[str]):
    if API_KEY and x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


class HealthResponse(BaseModel):
    status: str
    service: str


@app.get("/health", response_model=HealthResponse)
def health():
    return HealthResponse(status="ok", service="typhoon-ocr")


@app.post("/api/ocr")
async def ocr_document(
    file: UploadFile = File(...),
    file_type: str = Form("pdf"),
    doc_type: str = Form("application_form"),
    x_api_key: Optional[str] = Header(None, alias="X-API-Key"),
):
    """
    อัปโหลด PDF/รูป → คืน JSON ข้อมูลที่ parse แล้ว
    doc_type: application_form | acceptance_letter
    """
    _check_api_key(x_api_key)

    suffix = ".pdf" if file_type.lower() == "pdf" else os.path.splitext(file.filename or "")[1] or ".jpg"
    fd, temp_path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)

    try:
        content = await file.read()
        with open(temp_path, "wb") as f:
            f.write(content)

        result = process_document_ocr(temp_path, file_type, doc_type)
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "OCR failed"))
        return result
    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "8001"))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=False)
