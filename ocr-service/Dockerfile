FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    poppler-utils \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py ocr_engine.py ./

# โมเดล mount จาก volume หรือ build แยก — ไม่ copy ใน image เพื่อลดขนาด
ENV OCR_MODEL_PATH=/models/Typhoon-OCR-HighDetail-Model
ENV PORT=8001

EXPOSE 8001
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]
