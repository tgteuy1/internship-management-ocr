import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Internship Management System",
  description: "ระบบจัดการการฝึกงาน KMUTNB",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="th">
      <body style={{ margin: 0, fontFamily: "'Noto Sans Thai', sans-serif" }}>
        {children}
      </body>
    </html>
  );
}
