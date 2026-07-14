from dotenv import load_dotenv
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import google.generativeai as genai
import sqlite3
import hashlib
import os

# Muat file .env
load_dotenv()

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# --- 🔑 KONFIGURASI AI GEMINI ASLI ---
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')

# --- 🔒 SISTEM KEAMANAN MANDIRI (Pengganti Bcrypt) ---
def hash_password(password: str) -> str:
    """Mengubah password mentah menjadi hash SHA-256 yang aman dengan Salt"""
    # Menggunakan salt statis sederhana agar mudah disinkronkan dengan akun sampel database lokal
    salt = "perusahaan_salt_secure_123"
    db_password = password + salt
    return hashlib.sha256(db_password.encode('utf-8')).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Mengecek apakah password input cocok dengan yang ada di database"""
    return hash_password(plain_password) == hashed_password


# --- 🗄️ INISIALISASI DATABASE SQLITE ---
def init_db():
    conn = sqlite3.connect("perusahaan.db")
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS pengguna (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        nama_lengkap TEXT NOT NULL,
        role TEXT NOT NULL
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cuti (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nama TEXT NOT NULL,
        inisial TEXT NOT NULL,
        tanggal TEXT NOT NULL,
        alasan TEXT NOT NULL,
        analisis_ai TEXT NOT NULL,
        status TEXT NOT NULL,
        notif TEXT DEFAULT ''
    )
    """)
    
    # Bikin Akun Sampel Otomatis menggunakan Hash Baru
    cursor.execute("SELECT COUNT(*) FROM pengguna")
    if cursor.fetchone()[0] == 0:
        hash_karyawan = hash_password("rahasia123")
        hash_hrd = hash_password("admin123")
        
        cursor.executemany("""
        INSERT INTO pengguna (username, password_hash, nama_lengkap, role) VALUES (?, ?, ?, ?)
        """, [
            ("ahmad", hash_karyawan, "Ahmad Abdullah", "karyawan"),
            ("hrd", hash_hrd, "HRD Administrator", "hrd")
        ])
        conn.commit()
    conn.close()

init_db()

# --- 🧠 FUNGSI ANALISIS ALASAN CUTI ---
def analisis_alasan_cuti(alasan: str):
    prompt = f"""
    Anda adalah asisten HRD pintar yang bertugas menganalisis alasan cuti karyawan berikut: "{alasan}".
    Berikan penilaian objektif dalam 1 kalimat pendek dengan aturan:
    1. Jika alasan berupa: Sakit, Musibah, Pernikahan, Melahirkan, atau Kedukaan, berikan status: [LAYAK DISETUJUI] diikuti alasan singkatnya.
    2. Jika alasan berupa: Liburan, Acara Keluarga, Mudik, atau Keperluan Pribadi yang tidak mendesak, berikan status: [BUTUH DIKONFIRMASI] karena perlu menyesuaikan dengan beban kerja tim.
    3. Jika alasan tidak masuk akal atau terlalu singkat, berikan status: [PERLU DITINJAU] Alasan kurang jelas.
    """
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"ERROR GEMINI ASLI: {e}")
        alasan_lower = alasan.lower()
        if any(k in alasan_lower for k in ["sakit", "operasi", "rawat", "medis", "dokter", "demam", "nikah", "duka", "meninggal"]):
            return "[LAYAK DISETUJUI] Alasan penting atau kondisi medis mendesak (Analisis Cadangan)."
        elif any(k in alasan_lower for k in ["liburan", "jalan-jalan", "wisata", "bali", "mudik", "acara", "keluarga"]):
            return "[BUTUH DIKONFIRMASI] Agenda personal/liburan, perlu disesuaikan dengan jadwal tim (Analisis Cadangan)."
        else:
            return "[PERLU DITINJAU] Alasan kurang mendesak atau terlalu singkat, disarankan HRD verifikasi manual (Analisis Cadangan)."

# --- 🚪 1. ROUTE GERBANG LOGIN ---
@app.get("/", response_class=HTMLResponse)
async def halaman_login(request: Request, error: str = None):
    return templates.TemplateResponse(request=request, name="login.html", context={"error": error})

@app.post("/login")
async def proses_login(username: str = Form(...), password: str = Form(...)):
    conn = sqlite3.connect("perusahaan.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM pengguna WHERE username = ?", (username.lower().strip(),))
    user = cursor.fetchone()
    conn.close()
    
    # Memanggil verifikasi password kustom buatan kita sendiri
    if user and verify_password(password, user["password_hash"]):
        if user["role"] == "hrd":
            return RedirectResponse(url="/dashboard-hrd", status_code=303)
        else:
            return RedirectResponse(url=f"/dashboard-karyawan?nama={user['nama_lengkap']}", status_code=303)
    
    return RedirectResponse(url="/?error=Username atau Password salah!", status_code=303)

# --- 🧑‍💼 2. DASHBOARD PORTAL KARYAWAN ---
@app.get("/dashboard-karyawan", response_class=HTMLResponse)
async def dashboard_karyawan(request: Request, nama: str):
    conn = sqlite3.connect("perusahaan.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM cuti WHERE nama = ? ORDER BY id DESC", (nama,))
    data_saya = cursor.fetchall()
    conn.close()
    
    return templates.TemplateResponse(
        request=request, name="karyawan.html", context={"nama": nama, "riwayat_cuti": data_saya}
    )

@app.post("/ajukan-cuti")
async def ajukan_cuti(nama: str = Form(...), tanggal: str = Form(...), alasan: str = Form(...)):
    hasil_ai = analisis_alasan_cuti(alasan)
    inisial = "".join([k[0].upper() for k in nama.split()[:2]])
    
    conn = sqlite3.connect("perusahaan.db")
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO cuti (nama, inisial, tanggal, alasan, analisis_ai, status) 
    VALUES (?, ?, ?, ?, ?, 'Pending')
    """, (nama, inisial, tanggal, alasan, hasil_ai))
    conn.commit()
    conn.close()
    
    return RedirectResponse(url=f"/dashboard-karyawan?nama={nama}", status_code=303)

# --- 👑 3. DASHBOARD MONITOR ADMIN HRD ---
@app.get("/dashboard-hrd", response_class=HTMLResponse)
async def dashboard_hrd(request: Request):
    conn = sqlite3.connect("perusahaan.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM cuti ORDER BY id DESC")
    daftar_cuti = cursor.fetchall()
    
    cursor.execute("SELECT COUNT(*) FROM cuti")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM cuti WHERE status = 'Pending'")
    pending = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM cuti WHERE status = 'Disetujui'")
    disetujui = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM cuti WHERE status = 'Ditolak'")
    ditolak = cursor.fetchone()[0]
    conn.close()
    
    stats = {"total": total, "pending": pending, "disetujui": disetujui, "ditolak": ditolak}
    return templates.TemplateResponse(
        request=request, name="hrd.html", context={"daftar_cuti": daftar_cuti, "stats": stats}
    )

@app.get("/aksi/{cuti_id}/{status_baru}")
async def aksi_hrd(cuti_id: int, status_baru: str):
    conn = sqlite3.connect("perusahaan.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT tanggal FROM cuti WHERE id = ?", (cuti_id,))
    row = cursor.fetchone()
    
    if row:
        tanggal = row[0]
        notif_pesan = f"Pengajuan cuti Anda tanggal {tanggal} telah {status_baru.upper()} oleh HRD."
        cursor.execute("UPDATE cuti SET status = ?, notif = ? WHERE id = ?", (status_baru, notif_pesan, cuti_id))
        conn.commit()
        
    conn.close()
    return RedirectResponse(url="/dashboard-hrd", status_code=303)

# ROUTE KHUSUS HRD: MENAMBAHKAN KARYAWAN BARU ---
@app.post("/tambah-karyawan")
async def tambah_karyawan_oleh_hrd(
    username: str = Form(...), 
    password: str = Form(...), 
    nama_lengkap: str = Form(...)
):
    conn = sqlite3.connect("perusahaan.db")
    cursor = conn.cursor()
    
    # Enkripsi password menggunakan fungsi hash
    password_terenkripsi = hash_password(password)
    
    try:
        cursor.execute("""
        INSERT INTO pengguna (username, password_hash, nama_lengkap, role) 
        VALUES (?, ?, ?, 'karyawan')
        """, (username.lower().strip(), password_terenkripsi, nama_lengkap))
        conn.commit()
    except sqlite3.IntegrityError:
        # Jika username sudah ada, abaikan atau Anda bisa buat sistem notifikasi error
        pass
    finally:
        conn.close()
        
    # Setelah berhasil menambah, kembali ke halaman dashboard HRD
    return RedirectResponse(url="/dashboard-hrd", status_code=303)