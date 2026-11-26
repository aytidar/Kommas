# Yayasan Al-Islam Tambakbayan Yogyakarta — Website

Website resmi Yayasan Al-Islam Tambakbayan Yogyakarta.
Dibangun dengan **Python Flask + SQLite** (tanpa Node.js, mudah dijalankan di server apapun).

---

## Cara Menjalankan (Development)

### 1. Prasyarat
- Python 3.9 atau lebih baru
- pip

### 2. Install dependensi
```bash
cd alislam-web
pip3 install -r requirements.txt
```

### 3. Inisialisasi database
```bash
python3 init_db.py
```
Perintah ini membuat database SQLite dan akun admin awal.

### 4. Jalankan server
```bash
python3 app.py
```
Website tersedia di: **http://localhost:5000**
Panel admin di: **http://localhost:5000/admin/**

---

## Login Admin

| Field    | Nilai    |
|----------|----------|
| Username | `admin`  |
| Password | `admin123` |

> ⚠️ **WAJIB ganti password setelah login pertama!**
> ```bash
> python3 change_password.py admin <password_baru>
> ```

---

## Langkah Awal Setelah Deploy

1. **Isi rekening bank** di Admin → Pengaturan
2. **Upload gambar QRIS** di Admin → Pengaturan
3. **Isi nomor WhatsApp pengurus** di Admin → Pengaturan (format: `628xxxxxxxxx`)
4. **Tambah jadwal harian panti** di Admin → Profil Panti
5. **Isi visi, misi, dan data anak** di Admin → Profil Panti
6. **Ganti password admin**
7. Upload logo yayasan ke `static/images/logo-yayasan.png`

---

## Deploy ke Produksi

### Opsi 1: VPS / Server Linux (dengan Gunicorn + Nginx)
```bash
pip3 install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```
Konfigurasikan Nginx sebagai reverse proxy ke port 8000.

### Opsi 2: Shared Hosting dengan cPanel Python
Buat `passenger_wsgi.py`:
```python
from app import app as application
```

### Opsi 3: Railway / Render / Fly.io
Tambahkan `Procfile`:
```
web: gunicorn app:app
```
Pastikan `SECRET_KEY` di-set sebagai environment variable.

### Environment Variables untuk Produksi
```bash
SECRET_KEY=<string-acak-panjang>
```

---

## Struktur Folder
```
alislam-web/
├── app.py                  # Aplikasi utama Flask
├── requirements.txt        # Dependensi Python
├── init_db.py             # Script init database
├── change_password.py     # Script ganti password admin
├── database/
│   ├── schema.sql         # Skema database
│   └── alislam.db         # Database SQLite (dibuat otomatis)
├── static/
│   ├── css/main.css       # Stylesheet utama
│   ├── js/main.js         # JavaScript utama
│   ├── images/            # Logo dan gambar statis
│   │   └── logo-yayasan.png  ← LETAKKAN LOGO DI SINI
│   └── uploads/           # File unggahan (QRIS, bukti donasi, dll)
└── templates/
    ├── base.html           # Template dasar (header + footer)
    ├── beranda.html        # Halaman utama
    ├── tentang.html        # /tentang-kami/
    ├── amal-usaha.html     # /amal-usaha/
    ├── kontak.html         # /kontak/
    ├── taman-asuhan.html   # /taman-asuhan-al-islam
    ├── tk-alislam.html     # /tk-al-islam
    ├── sd-alislam.html     # /sd-al-islam
    ├── taman-literasi.html # /taman-literasi-al-quran/
    ├── sekolah-quran.html  # /sekolah-quran/
    ├── ppak-yai.html       # /ppak-yai/
    ├── donasi.html         # /donasi
    ├── donasi-terima-kasih.html
    ├── kegiatan.html       # /kegiatan
    ├── kegiatan-detail.html
    ├── karya-anak.html     # /karya-anak
    ├── transparansi.html   # /transparansi
    ├── transparansi-detail.html
    ├── 404.html
    └── admin/
        ├── base.html
        ├── login.html
        ├── dashboard.html
        ├── donasi.html
        ├── kebutuhan.html / kebutuhan-form.html
        ├── kegiatan.html / kegiatan-form.html
        ├── karya.html / karya-form.html
        ├── transparansi.html / transparansi-form.html
        ├── panti-profil.html
        └── pengaturan.html
```

---

## 📋 Daftar Placeholder yang Harus Diisi

Semua item di bawah **tidak boleh berisi data fiktif** dan harus diisi oleh pengurus sebelum website dipublikasikan:

| # | Placeholder | Di mana mengisinya | Keterangan |
|---|-------------|-------------------|------------|
| 1 | `[ISI NAMA BANK]` | Admin → Pengaturan → Nama Bank | Contoh: Bank BRI, BCA, Mandiri |
| 2 | `[ISI NO. REKENING]` | Admin → Pengaturan → Nomor Rekening | Nomor rekening resmi yayasan |
| 3 | `[ISI NAMA PEMEGANG REKENING]` | Admin → Pengaturan → Atas Nama | Nama sesuai buku tabungan |
| 4 | `[ISI NO. WHATSAPP PENGURUS]` | Admin → Pengaturan → WhatsApp | Format: 628xxxxxxxxx (tanpa + atau spasi) |
| 5 | `[Gambar QRIS]` | Admin → Pengaturan → Upload QRIS | File JPG/PNG gambar QR |
| 6 | `[ISI EMAIL YAYASAN]` | File `templates/kontak.html` baris form action | Email penerima pesan dari halaman kontak |
| 7 | `[Visi Panti]` | Admin → Profil Panti → Visi | Visi Taman Asuhan Al-Islam |
| 8 | `[Misi Panti]` | Admin → Profil Panti → Misi | Misi Taman Asuhan Al-Islam |
| 9 | `[Total Anak Asuh]` | Admin → Profil Panti → Total Anak | Jumlah total anak asuh saat ini |
| 10 | `[Jumlah Putra]` | Admin → Profil Panti → Putra | Jumlah anak asuh putra |
| 11 | `[Jumlah Putri]` | Admin → Profil Panti → Putri | Jumlah anak asuh putri |
| 12 | `[Kondisi Asrama]` | Admin → Profil Panti → Kondisi Asrama | Deskripsi asrama anak SMA dan SD/SMP |
| 13 | `[Jadwal Harian]` | Admin → Profil Panti → Jadwal | Jadwal kegiatan harian panti |
| 14 | `[URL YouTube]` | Admin → Pengaturan → YouTube | URL kanal YouTube yayasan (opsional) |
| 15 | `[URL Instagram]` | Admin → Pengaturan → Instagram | URL profil Instagram (opsional) |
| 16 | `[URL Facebook]` | Admin → Pengaturan → Facebook | URL halaman Facebook (opsional) |
| 17 | `[Logo Yayasan]` | File: `static/images/logo-yayasan.png` | File gambar logo yayasan |
| 18 | `[SECRET_KEY]` | Environment variable `SECRET_KEY` | String acak panjang untuk produksi |
| 19 | `[Kebutuhan Donasi]` | Admin → Kebutuhan | Daftar kebutuhan bulan ini |
| 20 | `[Laporan Transparansi]` | Admin → Transparansi | Laporan keuangan bulanan |

---

## Fitur Utama

### Website Publik
- ✅ Beranda dengan semua section sesuai spesifikasi
- ✅ 10 halaman unit amal usaha
- ✅ Halaman /donasi dengan alur konfirmasi lengkap
- ✅ Form konfirmasi donasi → tombol WhatsApp otomatis terisi
- ✅ /taman-asuhan-al-islam dengan data dari admin
- ✅ /kegiatan (daftar + detail) dengan paginasi
- ✅ /karya-anak dengan lazy-load video YouTube/Instagram
- ✅ /transparansi dengan grafik batang sederhana
- ✅ Proteksi spam: honeypot + rate limit sesi

### Panel Admin (/admin/)
- ✅ Login aman dengan hash password (Werkzeug PBKDF2)
- ✅ Dashboard ringkasan
- ✅ Kelola konfirmasi donasi (Menunggu/Terverifikasi/Ditolak)
- ✅ Ekspor donasi ke CSV
- ✅ Kelola kebutuhan donasi + progres bar otomatis
- ✅ Kelola kegiatan/berita + upload gambar
- ✅ Kelola karya anak (URL YouTube/Instagram)
- ✅ Kelola laporan transparansi + rincian
- ✅ Kelola profil panti + jadwal harian
- ✅ Pengaturan rekening, QRIS, WhatsApp, media sosial

### SEO & Aksesibilitas
- ✅ Meta title + description tiap halaman
- ✅ Open Graph untuk /donasi
- ✅ /sitemap.xml
- ✅ Semua gambar ada alt text
- ✅ Navigasi keyboard-friendly
- ✅ ARIA labels pada elemen interaktif
- ✅ Privasi anak: hanya nama depan + inisial di karya anak
