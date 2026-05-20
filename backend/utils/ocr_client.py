"""เรียก OCR ผ่าน HTTP — Backend ไม่โหลด PyTorch"""
import os
import requests

OCR_SERVICE_URL = os.getenv("OCR_SERVICE_URL", "http://127.0.0.1:8001").rstrip("/")
OCR_API_KEY = os.getenv("OCR_API_KEY", "")
OCR_TIMEOUT = int(os.getenv("OCR_TIMEOUT", "600"))


def process_document_ocr(file_path, file_type, doc_type="application_form", progress_callback=None):
    """
    ส่งไฟล์ไป OCR Microservice แล้วคืนผลแบบเดิม { success, data, error? }
    progress_callback ไม่รองรับผ่าน HTTP (ใช้ polling ในอนาคตได้)
    """
    headers = {}
    if OCR_API_KEY:
        headers["X-API-Key"] = OCR_API_KEY

    filename = os.path.basename(file_path)
    with open(file_path, "rb") as f:
        files = {"file": (filename, f, "application/octet-stream")}
        data = {"file_type": file_type, "doc_type": doc_type}
        try:
            resp = requests.post(
                f"{OCR_SERVICE_URL}/api/ocr",
                files=files,
                data=data,
                headers=headers,
                timeout=OCR_TIMEOUT,
            )
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.ConnectionError:
            return {
                "success": False,
                "error": f"ไม่สามารถเชื่อมต่อ OCR Service ที่ {OCR_SERVICE_URL} — ตรวจสอบว่า ocr-service รันอยู่",
            }
        except requests.exceptions.HTTPError as e:
            detail = ""
            try:
                detail = e.response.json().get("detail", str(e))
            except Exception:
                detail = str(e)
            return {"success": False, "error": detail}
        except Exception as e:
            return {"success": False, "error": str(e)}
