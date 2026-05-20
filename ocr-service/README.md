# OCR Service (Typhoon API)

Microservice สำหรับอ่านเอกสาร PDF/รูป — แยกจาก Backend เพื่อไม่กิน RAM ของเว็บหลัก

- `POST /api/ocr` — อัปโหลดไฟล์ + `doc_type` (application_form | acceptance_letter)
- `GET /health`

ดู [DEPLOYMENT.md](../DEPLOYMENT.md) สำหรับการ deploy
