# เชื่อม GitHub — [@tgteuy1](https://github.com/tgteuy1)

## 1) สร้าง Repository บน GitHub (ทำครั้งเดียว)

1. เปิด https://github.com/new (ล็อกอินบัญชี **tgteuy1**)
2. ตั้งชื่อ repo เช่น **`internship-management-ocr`**
3. เลือก **Private** หรือ Public ตามต้องการ
4. **ไม่** ติ๊ก "Add a README" (repo ว่าง)
5. กด **Create repository**

## 2) Remote ในเครื่อง (ตั้งแล้วในโปรเจกต์นี้)

```text
origin → https://github.com/tgteuy1/internship-management-ocr.git
```

ถ้าตั้งชื่อ repo คนละชื่อ แก้ด้วย:

```powershell
git remote set-url origin https://github.com/tgteuy1/ชื่อ-repo-ของคุณ.git
```

## 3) Push โค้ด

```powershell
cd d:\Project_OCR\ProjectFlask-main\ProjectFlask-main
git push -u origin main
```

ครั้งแรก GitHub จะถามล็อกอิน — ใช้ **Personal Access Token** แทนรหัสผ่าน  
สร้าง token: GitHub → Settings → Developer settings → Personal access tokens → Generate (scope: `repo`)

## 4) Deploy จาก GitHub

| ส่วน | Root ใน repo | Platform |
|------|----------------|----------|
| หน้าบ้าน | `frontend` | Vercel → Import repo |
| หลังบ้าน | `backend` | Railway → Root Directory `backend` |
| โมเดล | `ocr-service` | Railway → Root Directory `ocr-service` |

---

**ไฟล์ที่ไม่ขึ้น Git (ตาม .gitignore):** `.env`, `serviceAccountKey.json`, `config.py`, `node_modules`, น้ำหนักโมเดล `.safetensors`
