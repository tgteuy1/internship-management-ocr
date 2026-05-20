# คู่มือ Deploy — Internship OCR System

โปรเจกต์แยกเป็น **3 ส่วน** เพื่อให้ host บนเว็บได้จริง โดย **ไม่รัน AI บน Vercel**

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Frontend       │────▶│  Backend (Flask) │────▶│  OCR Service    │
│  Vercel         │     │  Railway/Render  │     │  VPS / RunPod   │
│  Next.js        │     │  MongoDB, Mail   │     │  PyTorch+LoRA   │
└─────────────────┘     └──────────────────┘     └─────────────────┘
```

## ทำไมแยกแบบนี้?

| ส่วน | Host แนะนำ | เหตุผล |
|------|------------|--------|
| **frontend/** | [Vercel](https://vercel.com) | Static/Next.js ไม่รองรับ PyTorch, timeout สั้น |
| **backend/** | Railway, Render, Fly.io | Flask + MongoDB + session, ไม่โหลดโมเดล |
| **ocr-service/** | Railway (CPU), RunPod, VPS | ต้องการ RAM สูง (2–8 GB+) และเวลาประมวลผลนาน |

**ห้าม** ใส่ `torch` + โมเดล OCR บน Vercel — จะ build ไม่ผ่านหรือ timeout

---

## 1) OCR Service (รันก่อน)

```powershell
cd ocr-service
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# แก้ OCR_MODEL_PATH ชี้ไป ../models/Typhoon-OCR-HighDetail-Model
uvicorn main:app --host 0.0.0.0 --port 8001
```

ทดสอบ: `GET http://localhost:8001/health`

### Deploy OCR (เลือกอย่างใดอย่างหนึ่ง)

- **Railway / Render (CPU)** — ตั้ง `OCR_MODEL_PATH` mount volume หรือดึงจาก HuggingFace (`danicabeau/TyphoonOCR`) ตอน start
- **RunPod Serverless / GPU Pod** — เร็วกว่า CPU มาก จ่ายตามใช้
- **Replicate / Hugging Face Inference** — ถ้าอยากไม่ดูแลเซิร์ฟเอง (ต้องปรับ `ocr_client.py` ให้เรียก API ของพวกนั้น)

ตั้ง `OCR_API_KEY` เป็นค่าลับ — Backend ต้องใส่ค่าเดียวกัน

---

## 2) Backend (Flask API)

```powershell
cd backend
copy config.example.py config.py
copy .env.example .env
# ใส่ MONGODB_URI, OCR_SERVICE_URL, FRONTEND_URL, วาง serviceAccountKey.json
pip install -r requirements.txt
python app.py
```

ตัวแปรสำคัญ:

| ตัวแปร | ตัวอย่าง |
|--------|----------|
| `FRONTEND_URL` | `https://your-app.vercel.app` |
| `OCR_SERVICE_URL` | `https://ocr-xxx.railway.app` |
| `OCR_API_KEY` | ตรงกับ OCR service |
| `MONGODB_URI` | MongoDB Atlas |

Deploy: ชี้ root ไปโฟลเดอร์ `backend` บน Railway — ใช้ `Procfile` + `wsgi.py`

---

## 3) Frontend (Vercel)

```powershell
cd frontend
npm install
copy .env.example .env.local
# BACKEND_URL = URL ของ Flask หลัง deploy
# NEXT_PUBLIC_* = Firebase config
npm run dev
```

### ตั้งค่า Vercel

1. Import repo — **Root Directory** = `frontend`
2. Environment Variables:
   - `BACKEND_URL` = `https://your-backend.railway.app`
   - `NEXT_PUBLIC_API_URL` = ค่าเดียวกัน (สำหรับ login fetch)
   - `NEXT_PUBLIC_FIREBASE_*` = จาก Firebase Console
3. Deploy

`next.config.mjs` จะ **proxy** เส้นทาง `/upload`, `/hod`, `/api/...` ไป Backend — หน้า Jinja เดิมใช้งานได้โดยไม่ต้องเขียน React ใหม่ทั้งหมดในครั้งเดียว

---

## ลำดับการ Deploy ที่แนะนำ

1. MongoDB Atlas + Firebase (มีอยู่แล้ว)
2. Deploy **ocr-service** → ได้ URL + ตั้ง API key
3. Deploy **backend** → ใส่ `OCR_SERVICE_URL`, `FRONTEND_URL` (ใส่ทีหลังได้)
4. Deploy **frontend** บน Vercel → ใส่ `BACKEND_URL`
5. กลับไปแก้ Backend `FRONTEND_URL` = URL Vercel จริง → redeploy

---

## ทางเลือก OCR แบบไม่ดูแลเซิร์ฟเอง

ถ้าไม่อยาก host โมเดลเอง:

1. **Replicate** — สร้าง model API จาก Docker ของ Typhoon
2. **Hugging Face Inference Endpoints** — deploy `typhoon-ai/typhoon-ocr1.5-2b` + LoRA
3. **Google Document AI / Azure Form Recognizer** — เปลี่ยน parser (ต้องแก้โค้ด)

ประหยัดทรัพยากรสุดสำหรับเว็บหลัก: Backend เรียก OCR แบบ **HTTP ครั้งเดียวต่อการอัปโหลด** ไม่โหลดโมเดลใน memory ของ Flask

---

## โครงสร้างโฟลเดอร์

```
ProjectFlask-main/
├── frontend/          ← Vercel (Next.js + proxy)
├── backend/           ← Railway/Render (Flask, ไม่มี torch)
├── ocr-service/       ← VPS/GPU (FastAPI + Typhoon)
├── models/            ← LoRA weights (ไม่ขึ้น Vercel)
├── app.py             ← โค้ดเดิม (legacy) แนะนำใช้ backend/ แทน
└── DEPLOYMENT.md
```

---

## ปัญหาที่พบบ่อย

- **OCR Connection refused** — ยังไม่รัน ocr-service หรือ `OCR_SERVICE_URL` ผิด
- **Login แล้วเด้งออก** — `FRONTEND_URL` / CORS / cookie `Secure` ไม่ตรง (production ต้อง HTTPS)
- **Upload ช้า** — OCR บน CPU ใช้เวลา 1–5 นาที/ไฟล์ ปกติ; ใช้ GPU หรือลด `MAX_LONG_SIDE` ใน `ocr_engine.py`
