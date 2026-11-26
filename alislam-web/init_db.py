#!/usr/bin/env python3
"""
Initialize or reset the database.
Usage: python3 init_db.py
"""
import sqlite3
import os
from werkzeug.security import generate_password_hash

DATABASE = os.path.join(os.path.dirname(__file__), 'database', 'alislam.db')
SCHEMA = os.path.join(os.path.dirname(__file__), 'database', 'schema.sql')

def init():
    os.makedirs(os.path.dirname(DATABASE), exist_ok=True)
    db = sqlite3.connect(DATABASE)
    with open(SCHEMA) as f:
        db.executescript(f.read())
    # Ensure default admin password is set properly
    pw = generate_password_hash('admin123', method='pbkdf2:sha256')
    db.execute("UPDATE admin_users SET password_hash=? WHERE username='admin'", (pw,))
    db.commit()
    db.close()
    print("✅ Database berhasil dibuat/diperbarui.")
    print("🔐 Login admin: username=admin, password=admin123")
    print("⚠️  SEGERA ganti password setelah login pertama!")
    print("   python3 change_password.py admin <password_baru>")

if __name__ == '__main__':
    init()
