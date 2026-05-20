# Internship Management + Typhoon OCR

ระบบจัดการฝึกงาน พร้อม OCR เอกสารภาษาไทย (Typhoon + LoRA)

## โครงสร้างใหม่ (แยก Frontend / Backend / OCR)

| โฟลเดอร์ | หน้าที่ |
|----------|---------|
| [`frontend/`](frontend/) | Next.js — deploy บน **Vercel** |
| [`backend/`](backend/) | Flask API + MongoDB — deploy บน **Railway / Render** |
| [`ocr-service/`](ocr-service/) | Typhoon OCR API — deploy บน **VPS / RunPod / Railway CPU** |

รายละเอียดการ deploy: **[DEPLOYMENT.md](DEPLOYMENT.md)**

## รันในเครื่อง (3 เทอร์มินัล)

```powershell
# Terminal 1 — OCR
cd ocr-service
pip install -r requirements.txt
uvicorn main:app --port 8001

# Terminal 2 — Backend
cd backend
copy config.example.py config.py
pip install -r requirements.txt
python app.py

# Terminal 3 — Frontend
cd frontend
npm install
npm run dev
```

เปิด http://localhost:3000/login

## โค้ดเดิม (root)

ไฟล์ `app.py`, `routes/`, `templates/` ที่ root ยังเป็นเวอร์ชัน monolith เดิม — แนะนำพัฒนาต่อที่ `backend/` + `frontend/` แทน
