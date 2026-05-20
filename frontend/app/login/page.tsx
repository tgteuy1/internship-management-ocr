"use client";

import { useState } from "react";
import { initializeApp, getApps } from "firebase/app";
import {
  getAuth,
  GoogleAuthProvider,
  signInWithPopup,
} from "firebase/auth";

const firebaseConfig = {
  apiKey: process.env.NEXT_PUBLIC_FIREBASE_API_KEY,
  authDomain: process.env.NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN,
  projectId: process.env.NEXT_PUBLIC_FIREBASE_PROJECT_ID,
  storageBucket: process.env.NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET,
  messagingSenderId: process.env.NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID,
  appId: process.env.NEXT_PUBLIC_FIREBASE_APP_ID,
};

function getFirebaseAuth() {
  const app = getApps().length ? getApps()[0] : initializeApp(firebaseConfig);
  return getAuth(app);
}

export default function LoginPage() {
  const [loading, setLoading] = useState(false);

  async function handleGoogleLogin() {
    setLoading(true);
    try {
      const auth = getFirebaseAuth();
      const provider = new GoogleAuthProvider();
      const result = await signInWithPopup(auth, provider);
      const idToken = await result.user.getIdToken();

      const res = await fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ idToken }),
      });
      const data = await res.json();

      if (data.status === "success") {
        if (data.role === "hod") window.location.href = "/hod/dashboard";
        else if (data.role === "lecturer") window.location.href = "/lecturer/dashboard";
        else window.location.href = "/upload";
      } else {
        alert("เข้าสู่ระบบไม่สำเร็จ: " + (data.message || "Unknown error"));
      }
    } catch (e) {
      console.error(e);
      alert("เกิดข้อผิดพลาดในการเชื่อมต่อ");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        background: "linear-gradient(135deg, #4F46E5, #7C3AED)",
      }}
    >
      <div
        style={{
          background: "white",
          padding: "2.5rem",
          borderRadius: 16,
          boxShadow: "0 20px 40px rgba(0,0,0,0.15)",
          textAlign: "center",
          maxWidth: 400,
          width: "90%",
        }}
      >
        <h1 style={{ marginBottom: 8, fontSize: "1.5rem" }}>เข้าสู่ระบบ</h1>
        <p style={{ color: "#6B7280", marginBottom: 24, fontSize: "0.9rem" }}>
          ระบบจัดการการฝึกงาน — KMUTNB
        </p>
        <button
          onClick={handleGoogleLogin}
          disabled={loading}
          style={{
            width: "100%",
            padding: "12px 20px",
            border: "1px solid #E5E7EB",
            borderRadius: 10,
            background: "white",
            cursor: loading ? "wait" : "pointer",
            fontWeight: 600,
          }}
        >
          {loading ? "กำลังเข้าสู่ระบบ..." : "เข้าสู่ระบบด้วย Google"}
        </button>
        <p style={{ marginTop: 16, fontSize: "0.75rem", color: "#9CA3AF" }}>
          หน้าอื่นๆ (/upload, /hod, ...) ถูก proxy ไป Backend อัตโนมัติ
        </p>
      </div>
    </main>
  );
}
