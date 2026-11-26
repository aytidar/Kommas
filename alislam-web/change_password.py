#!/usr/bin/env python3
"""
Utility to change admin password.
Usage: python3 change_password.py <username> <new_password>
"""
import sys
import sqlite3
import os
from werkzeug.security import generate_password_hash

DATABASE = os.path.join(os.path.dirname(__file__), 'database', 'alislam.db')

def change_password(username, new_password):
    if len(new_password) < 8:
        print("Error: Password minimal 8 karakter.")
        return False
    pw_hash = generate_password_hash(new_password, method='pbkdf2:sha256')
    db = sqlite3.connect(DATABASE)
    cur = db.execute("UPDATE admin_users SET password_hash=? WHERE username=?", (pw_hash, username))
    db.commit()
    if cur.rowcount == 0:
        print(f"Error: User '{username}' tidak ditemukan.")
        db.close()
        return False
    db.close()
    print(f"✅ Password untuk '{username}' berhasil diperbarui.")
    return True

def create_user(username, password):
    if len(password) < 8:
        print("Error: Password minimal 8 karakter.")
        return False
    pw_hash = generate_password_hash(password, method='pbkdf2:sha256')
    db = sqlite3.connect(DATABASE)
    try:
        db.execute("INSERT INTO admin_users (username, password_hash) VALUES (?,?)", (username, pw_hash))
        db.commit()
        print(f"✅ User '{username}' berhasil dibuat.")
    except Exception as e:
        print(f"Error: {e}")
        db.close()
        return False
    db.close()
    return True

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Penggunaan:")
        print("  Ganti password : python3 change_password.py <username> <password_baru>")
        print("  Buat user baru : python3 change_password.py --create <username> <password>")
        sys.exit(1)

    if sys.argv[1] == '--create':
        if len(sys.argv) < 4:
            print("Penggunaan: python3 change_password.py --create <username> <password>")
            sys.exit(1)
        create_user(sys.argv[2], sys.argv[3])
    else:
        change_password(sys.argv[1], sys.argv[2])
