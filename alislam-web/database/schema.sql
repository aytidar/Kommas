-- Al-Islam Yogyakarta Database Schema

CREATE TABLE IF NOT EXISTS admin_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    key TEXT UNIQUE NOT NULL,
    value TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS kebutuhan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    deskripsi TEXT DEFAULT '',
    target INTEGER DEFAULT 0,
    terkumpul INTEGER DEFAULT 0,
    urutan INTEGER DEFAULT 99,
    aktif INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS donasi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    is_anonim INTEGER DEFAULT 0,
    nominal INTEGER NOT NULL,
    tujuan TEXT DEFAULT 'Umum',
    kebutuhan_id INTEGER REFERENCES kebutuhan(id),
    metode TEXT DEFAULT '',
    tanggal_transfer TEXT DEFAULT '',
    whatsapp TEXT DEFAULT '',
    pesan TEXT DEFAULT '',
    bukti_path TEXT,
    status TEXT DEFAULT 'menunggu',
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS kegiatan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    judul TEXT NOT NULL,
    tanggal TEXT NOT NULL,
    ringkasan TEXT DEFAULT '',
    isi TEXT DEFAULT '',
    gambar_path TEXT
);

CREATE TABLE IF NOT EXISTS karya_anak (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    judul TEXT NOT NULL,
    pembuat TEXT NOT NULL,
    video_url TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS transparansi (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    periode TEXT NOT NULL,
    total_masuk INTEGER DEFAULT 0,
    jumlah_donatur INTEGER DEFAULT 0,
    catatan TEXT DEFAULT '',
    lampiran_path TEXT,
    created_at TEXT DEFAULT (datetime('now','localtime'))
);

CREATE TABLE IF NOT EXISTS transparansi_rincian (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    transparansi_id INTEGER NOT NULL REFERENCES transparansi(id),
    kategori TEXT NOT NULL,
    nominal INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS panti_profil (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    visi TEXT DEFAULT '',
    misi TEXT DEFAULT '',
    total_anak INTEGER DEFAULT 0,
    putra INTEGER DEFAULT 0,
    putri INTEGER DEFAULT 0,
    deskripsi_asrama TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS jadwal_kegiatan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    jam TEXT NOT NULL,
    kegiatan TEXT NOT NULL,
    urutan INTEGER DEFAULT 99
);

-- Default admin user: username=admin, password=admin123 (GANTI setelah deploy!)
-- Password hash diperbarui oleh init_db.py setelah tabel dibuat
INSERT OR IGNORE INTO admin_users (username, password_hash)
VALUES ('admin', 'placeholder_updated_by_init_db');

-- Default settings (placeholder values)
INSERT OR IGNORE INTO settings (key, value) VALUES ('bank_name', '[ISI NAMA BANK]');
INSERT OR IGNORE INTO settings (key, value) VALUES ('bank_account', '[ISI NO. REKENING]');
INSERT OR IGNORE INTO settings (key, value) VALUES ('bank_holder', '[ISI NAMA PEMEGANG REKENING]');
INSERT OR IGNORE INTO settings (key, value) VALUES ('whatsapp_number', '[ISI NO. WHATSAPP PENGURUS]');
INSERT OR IGNORE INTO settings (key, value) VALUES ('qris_image', '');
INSERT OR IGNORE INTO settings (key, value) VALUES ('youtube_url', '');
INSERT OR IGNORE INTO settings (key, value) VALUES ('instagram_url', '');
INSERT OR IGNORE INTO settings (key, value) VALUES ('facebook_url', '');
