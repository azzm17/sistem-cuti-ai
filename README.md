# Smart Leave AI

Smart Leave AI adalah aplikasi web sederhana untuk mengelola pengajuan cuti karyawan dengan bantuan AI. Aplikasi ini menyediakan dua portal utama:

- Portal karyawan untuk mengajukan cuti dan melihat status riwayat pengajuan
- Dashboard HRD untuk melihat daftar pengajuan, menilai alasan cuti, serta menyetujui atau menolak pengajuan

Project ini dibangun menggunakan FastAPI, SQLite, dan integrasi AI Gemini untuk memberikan analisis awal terhadap alasan cuti.

## Fitur Utama

- Login terpisah untuk karyawan dan HRD
- Form pengajuan cuti dengan tanggal dan alasan detail
- Analisis otomatis alasan cuti menggunakan AI Gemini
- Dashboard HRD dengan statistik pengajuan:
  - Total pengajuan
  - Menunggu verifikasi
  - Disetujui
  - Ditolak
- Aksi approve/reject langsung dari dashboard HRD
- Notifikasi pemberitahuan setelah pengajuan diproses oleh HRD
- Fitur penambahan karyawan baru oleh HRD
- Penyimpanan data lokal menggunakan SQLite

## Teknologi yang Digunakan

- Python
- FastAPI
- Jinja2 Templates
- SQLite
- Google Generative AI (Gemini)
- Python-dotenv
- Tailwind CSS (untuk tampilan frontend)

## Struktur Project

```text
sistem-cuti-ai/
├── main.py
├── templates/
│   ├── login.html
│   ├── karyawan.html
│   └── hrd.html
├── perusahaan.db
└── README.md
```

## Cara Menjalankan Aplikasi

1. Pastikan Python sudah terinstal di komputer Anda.
2. Buat environment virtual:

```bash
python -m venv .venv
```

3. Aktifkan environment virtual:

Windows:
```bash
.venv\Scripts\activate
```

4. Install dependency yang diperlukan:

```bash
pip install fastapi uvicorn python-dotenv google-generativeai
```

5. Buat file `.env` di root project dan tambahkan API key Gemini:

```env
GEMINI_API_KEY=your_api_key_here
```

6. Jalankan aplikasi:

```bash
uvicorn main:app --reload
```

7. Buka browser dan akses:

```text
http://127.0.0.1:8000
```

## Akun Demo

Saat aplikasi pertama kali dijalankan, sistem akan membuat akun demo otomatis:

- Admin HRD
  - Username: `hrd`
  - Password: `admin123`

- Karyawan
  - Username: `ahmad`
  - Password: `rahasia123`

## Alur Penggunaan

### Untuk Karyawan

1. Masuk menggunakan akun karyawan
2. Isi form pengajuan cuti
3. Kirim pengajuan
4. Lihat hasil analisis AI dan status pengajuan

### Untuk HRD

1. Masuk menggunakan akun HRD
2. Lihat daftar pengajuan cuti
3. Cek hasil analisis AI
4. Setujui atau tolak pengajuan
5. Tambahkan akun karyawan baru jika diperlukan

## Catatan Project

Project ini dibuat sebagai demo atau prototype sistem manajemen cuti yang sederhana. Data disimpan secara lokal menggunakan SQLite, sehingga cocok untuk pengembangan awal dan pembelajaran.

## Keunggulan Aplikasi

- Cepat dan mudah dipahami
- Mendukung alur kerja cuti yang terstruktur
- Menggabungkan sistem HRD dan AI dalam satu aplikasi
- Cocok sebagai dasar untuk pengembangan aplikasi perusahaan yang lebih kompleks

## Penutup

Smart Leave AI adalah solusi sederhana namun fungsional untuk membantu perusahaan mengelola pengajuan cuti dengan lebih modern, terorganisir, dan berbasis otomatisasi AI.
