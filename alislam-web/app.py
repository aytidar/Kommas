import os
import sqlite3
import csv
import io
import uuid
from datetime import datetime, date
from functools import wraps
from flask import (Flask, render_template, request, redirect, url_for,
                   session, flash, jsonify, send_file, abort, g)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'alislam-secret-change-in-production')

DATABASE = os.path.join(os.path.dirname(__file__), 'database', 'alislam.db')
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'pdf'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ── Database helpers ────────────────────────────────────────────────────────

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA foreign_keys=ON")
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def query_db(sql, args=(), one=False):
    cur = get_db().execute(sql, args)
    rv = cur.fetchall()
    cur.close()
    return (rv[0] if rv else None) if one else rv

def execute_db(sql, args=()):
    db = get_db()
    cur = db.execute(sql, args)
    db.commit()
    return cur.lastrowid

def init_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    with open(os.path.join(os.path.dirname(__file__), 'database', 'schema.sql')) as f:
        db.executescript(f.read())
    db.close()

# ── Auth helpers ─────────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ── Context processor ─────────────────────────────────────────────────────────

@app.context_processor
def inject_settings():
    settings = {}
    rows = query_db("SELECT key, value FROM settings")
    for row in rows:
        settings[row['key']] = row['value']
    return dict(site_settings=settings)

# ═══════════════════════════════════════════════════════════════════════════════
# PUBLIC ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/')
def beranda():
    kegiatan = query_db("SELECT * FROM kegiatan ORDER BY tanggal DESC LIMIT 3")
    karya = query_db("SELECT * FROM karya_anak ORDER BY created_at DESC LIMIT 3")
    transparansi = query_db("SELECT * FROM transparansi ORDER BY periode DESC LIMIT 1", one=True)
    return render_template('beranda.html', kegiatan=kegiatan, karya=karya, transparansi=transparansi)

@app.route('/tentang-kami/')
def tentang():
    return render_template('tentang.html')

@app.route('/amal-usaha/')
def amal_usaha():
    return render_template('amal-usaha.html')

@app.route('/kontak/')
def kontak():
    return render_template('kontak.html')

@app.route('/taman-asuhan-al-islam')
def taman_asuhan():
    profil = query_db("SELECT * FROM panti_profil LIMIT 1", one=True)
    jadwal = query_db("SELECT * FROM jadwal_kegiatan ORDER BY urutan")
    return render_template('taman-asuhan.html', profil=profil, jadwal=jadwal)

@app.route('/tk-al-islam')
def tk_alislam():
    return render_template('tk-alislam.html')

@app.route('/sd-al-islam')
def sd_alislam():
    return render_template('sd-alislam.html')

@app.route('/taman-literasi-al-quran/')
def taman_literasi():
    return render_template('taman-literasi.html')

@app.route('/sekolah-quran/')
def sekolah_quran():
    return render_template('sekolah-quran.html')

@app.route('/ppak-yai/')
def ppak_yai():
    return render_template('ppak-yai.html')

# ── Kegiatan ─────────────────────────────────────────────────────────────────

@app.route('/kegiatan')
def kegiatan():
    page = request.args.get('page', 1, type=int)
    per_page = 9
    offset = (page - 1) * per_page
    items = query_db("SELECT * FROM kegiatan ORDER BY tanggal DESC LIMIT ? OFFSET ?", (per_page, offset))
    total = query_db("SELECT COUNT(*) as c FROM kegiatan", one=True)['c']
    total_pages = (total + per_page - 1) // per_page
    return render_template('kegiatan.html', items=items, page=page, total_pages=total_pages)

@app.route('/kegiatan/<int:id_>')
def kegiatan_detail(id_):
    item = query_db("SELECT * FROM kegiatan WHERE id=?", (id_,), one=True)
    if not item:
        abort(404)
    return render_template('kegiatan-detail.html', item=item)

# ── Karya Anak ───────────────────────────────────────────────────────────────

@app.route('/karya-anak')
def karya_anak():
    items = query_db("SELECT * FROM karya_anak ORDER BY created_at DESC")
    settings = {}
    rows = query_db("SELECT key, value FROM settings WHERE key IN ('youtube_url','instagram_url')")
    for r in rows:
        settings[r['key']] = r['value']
    return render_template('karya-anak.html', items=items, settings=settings)

# ── Transparansi ─────────────────────────────────────────────────────────────

@app.route('/transparansi')
def transparansi():
    items = query_db("SELECT * FROM transparansi ORDER BY periode DESC")
    return render_template('transparansi.html', items=items)

@app.route('/transparansi/<int:id_>')
def transparansi_detail(id_):
    item = query_db("SELECT * FROM transparansi WHERE id=?", (id_,), one=True)
    if not item:
        abort(404)
    rincian = query_db("SELECT * FROM transparansi_rincian WHERE transparansi_id=? ORDER BY id", (id_,))
    return render_template('transparansi-detail.html', item=item, rincian=rincian)

# ── Donasi ───────────────────────────────────────────────────────────────────

@app.route('/donasi')
def donasi():
    kebutuhan = query_db("SELECT * FROM kebutuhan WHERE aktif=1 ORDER BY urutan")
    for k in kebutuhan:
        k = dict(k)
    settings = {}
    rows = query_db("SELECT key, value FROM settings WHERE key IN ('bank_name','bank_account','bank_holder','whatsapp_number','qris_image')")
    for r in rows:
        settings[r['key']] = r['value']
    # Recalculate terkumpul from verified donations
    kebutuhan_list = []
    for k in kebutuhan:
        k = dict(k)
        result = query_db(
            "SELECT COALESCE(SUM(nominal),0) as total FROM donasi WHERE kebutuhan_id=? AND status='terverifikasi'",
            (k['id'],), one=True)
        k['terkumpul_verified'] = result['total'] if result else 0
        kebutuhan_list.append(k)
    return render_template('donasi.html', kebutuhan=kebutuhan_list, settings=settings)

@app.route('/donasi/konfirmasi', methods=['POST'])
def donasi_konfirmasi():
    # Honeypot check
    if request.form.get('website'):
        return redirect(url_for('donasi'))

    # Rate limiting (simple session-based)
    last_submit = session.get('last_donation_submit')
    if last_submit:
        diff = (datetime.now() - datetime.fromisoformat(last_submit)).total_seconds()
        if diff < 60:
            flash('Mohon tunggu sebentar sebelum mengirim konfirmasi lagi.', 'error')
            return redirect(url_for('donasi'))

    nama = request.form.get('nama', '').strip()
    is_anonim = request.form.get('is_anonim') == '1'
    nominal_str = request.form.get('nominal', '0').replace('.', '').replace(',', '')
    tujuan = request.form.get('tujuan', 'Umum')
    kebutuhan_id = request.form.get('kebutuhan_id') or None
    metode = request.form.get('metode', '')
    tanggal_transfer = request.form.get('tanggal_transfer', '')
    whatsapp = request.form.get('whatsapp', '').strip()
    pesan = request.form.get('pesan', '').strip()

    try:
        nominal = int(nominal_str)
    except ValueError:
        nominal = 0

    if nominal <= 0:
        flash('Nominal donasi tidak valid.', 'error')
        return redirect(url_for('donasi'))

    # File upload
    bukti_path = None
    if 'bukti' in request.files:
        file = request.files['bukti']
        if file and file.filename and allowed_file(file.filename):
            file.seek(0, 2)
            size = file.tell()
            file.seek(0)
            if size <= MAX_FILE_SIZE:
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                bukti_path = filename

    display_name = 'Hamba Allah' if is_anonim else (nama or 'Hamba Allah')

    rowid = execute_db(
        """INSERT INTO donasi (nama, is_anonim, nominal, tujuan, kebutuhan_id, metode,
           tanggal_transfer, whatsapp, pesan, bukti_path, status, created_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,'menunggu',datetime('now','localtime'))""",
        (display_name, 1 if is_anonim else 0, nominal, tujuan, kebutuhan_id,
         metode, tanggal_transfer, whatsapp, pesan, bukti_path)
    )
    session['last_donation_submit'] = datetime.now().isoformat()

    # Build WA message
    wa_number = query_db("SELECT value FROM settings WHERE key='whatsapp_number'", one=True)
    wa_num = (wa_number['value'] if wa_number else '').replace('+', '').replace('-', '').replace(' ', '')
    msg = (f"Assalamualaikum, saya ingin mengkonfirmasi donasi:\n"
           f"Nama: {display_name}\n"
           f"Nominal: Rp {nominal:,}\n"
           f"Tujuan: {tujuan}\n"
           f"Metode: {metode}\n"
           f"Tanggal Transfer: {tanggal_transfer}\n"
           f"No. Konfirmasi: #{rowid}\n\n"
           f"Jazakumullah khairan.")
    import urllib.parse
    wa_link = f"https://wa.me/{wa_num}?text={urllib.parse.quote(msg)}" if wa_num else '#'

    return render_template('donasi-terima-kasih.html',
                           nama=display_name, nominal=nominal, tujuan=tujuan,
                           rowid=rowid, wa_link=wa_link)

# ── Copy link API ─────────────────────────────────────────────────────────────

@app.route('/api/copy-rekening')
def api_copy_rekening():
    row = query_db("SELECT value FROM settings WHERE key='bank_account'", one=True)
    return jsonify({'account': row['value'] if row else ''})

# ═══════════════════════════════════════════════════════════════════════════════
# ADMIN ROUTES
# ═══════════════════════════════════════════════════════════════════════════════

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = query_db("SELECT * FROM admin_users WHERE username=?", (username,), one=True)
        if user and check_password_hash(user['password_hash'], password):
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return redirect(url_for('admin_dashboard'))
        error = 'Username atau password salah.'
    return render_template('admin/login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

@app.route('/admin/')
@login_required
def admin_dashboard():
    total_donasi = query_db("SELECT COUNT(*) as c FROM donasi", one=True)['c']
    total_verified = query_db("SELECT COALESCE(SUM(nominal),0) as s FROM donasi WHERE status='terverifikasi'", one=True)['s']
    total_kegiatan = query_db("SELECT COUNT(*) as c FROM kegiatan", one=True)['c']
    total_karya = query_db("SELECT COUNT(*) as c FROM karya_anak", one=True)['c']
    return render_template('admin/dashboard.html',
                           total_donasi=total_donasi, total_verified=total_verified,
                           total_kegiatan=total_kegiatan, total_karya=total_karya)

# ── Admin: Donasi ─────────────────────────────────────────────────────────────

@app.route('/admin/donasi')
@login_required
def admin_donasi():
    status_filter = request.args.get('status', '')
    if status_filter:
        items = query_db("SELECT d.*, k.nama as kebutuhan_nama FROM donasi d LEFT JOIN kebutuhan k ON d.kebutuhan_id=k.id WHERE d.status=? ORDER BY d.created_at DESC", (status_filter,))
    else:
        items = query_db("SELECT d.*, k.nama as kebutuhan_nama FROM donasi d LEFT JOIN kebutuhan k ON d.kebutuhan_id=k.id ORDER BY d.created_at DESC")
    return render_template('admin/donasi.html', items=items, status_filter=status_filter)

@app.route('/admin/donasi/<int:id_>/status', methods=['POST'])
@login_required
def admin_donasi_status(id_):
    new_status = request.form.get('status')
    if new_status in ('menunggu', 'terverifikasi', 'ditolak'):
        execute_db("UPDATE donasi SET status=? WHERE id=?", (new_status, id_))
    return redirect(url_for('admin_donasi'))

@app.route('/admin/donasi/export')
@login_required
def admin_donasi_export():
    items = query_db("SELECT d.id, d.nama, d.nominal, d.tujuan, d.metode, d.tanggal_transfer, d.status, d.created_at FROM donasi d ORDER BY d.created_at DESC")
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Nama', 'Nominal', 'Tujuan', 'Metode', 'Tanggal Transfer', 'Status', 'Dibuat'])
    for row in items:
        writer.writerow([row['id'], row['nama'], row['nominal'], row['tujuan'],
                         row['metode'], row['tanggal_transfer'], row['status'], row['created_at']])
    output.seek(0)
    return send_file(io.BytesIO(output.getvalue().encode('utf-8-sig')),
                     mimetype='text/csv',
                     as_attachment=True,
                     download_name=f'donasi_{date.today()}.csv')

# ── Admin: Kebutuhan ──────────────────────────────────────────────────────────

@app.route('/admin/kebutuhan')
@login_required
def admin_kebutuhan():
    items = query_db("SELECT * FROM kebutuhan ORDER BY urutan")
    return render_template('admin/kebutuhan.html', items=items)

@app.route('/admin/kebutuhan/tambah', methods=['GET', 'POST'])
@login_required
def admin_kebutuhan_tambah():
    if request.method == 'POST':
        execute_db(
            "INSERT INTO kebutuhan (nama, deskripsi, target, terkumpul, urutan, aktif) VALUES (?,?,?,0,?,1)",
            (request.form['nama'], request.form['deskripsi'],
             int(request.form.get('target', 0)),
             int(request.form.get('urutan', 99)))
        )
        flash('Kebutuhan berhasil ditambahkan.', 'success')
        return redirect(url_for('admin_kebutuhan'))
    return render_template('admin/kebutuhan-form.html', item=None)

@app.route('/admin/kebutuhan/<int:id_>/edit', methods=['GET', 'POST'])
@login_required
def admin_kebutuhan_edit(id_):
    item = query_db("SELECT * FROM kebutuhan WHERE id=?", (id_,), one=True)
    if not item:
        abort(404)
    if request.method == 'POST':
        execute_db(
            "UPDATE kebutuhan SET nama=?, deskripsi=?, target=?, urutan=?, aktif=? WHERE id=?",
            (request.form['nama'], request.form['deskripsi'],
             int(request.form.get('target', 0)),
             int(request.form.get('urutan', 99)),
             1 if request.form.get('aktif') else 0,
             id_)
        )
        flash('Kebutuhan berhasil diperbarui.', 'success')
        return redirect(url_for('admin_kebutuhan'))
    return render_template('admin/kebutuhan-form.html', item=item)

@app.route('/admin/kebutuhan/<int:id_>/hapus', methods=['POST'])
@login_required
def admin_kebutuhan_hapus(id_):
    execute_db("DELETE FROM kebutuhan WHERE id=?", (id_,))
    flash('Kebutuhan berhasil dihapus.', 'success')
    return redirect(url_for('admin_kebutuhan'))

# ── Admin: Kegiatan ───────────────────────────────────────────────────────────

@app.route('/admin/kegiatan')
@login_required
def admin_kegiatan():
    items = query_db("SELECT * FROM kegiatan ORDER BY tanggal DESC")
    return render_template('admin/kegiatan.html', items=items)

@app.route('/admin/kegiatan/tambah', methods=['GET', 'POST'])
@login_required
def admin_kegiatan_tambah():
    if request.method == 'POST':
        gambar_path = None
        if 'gambar' in request.files:
            file = request.files['gambar']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"kegiatan_{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                gambar_path = filename
        execute_db(
            "INSERT INTO kegiatan (judul, tanggal, ringkasan, isi, gambar_path) VALUES (?,?,?,?,?)",
            (request.form['judul'], request.form['tanggal'],
             request.form['ringkasan'], request.form['isi'], gambar_path)
        )
        flash('Kegiatan berhasil ditambahkan.', 'success')
        return redirect(url_for('admin_kegiatan'))
    return render_template('admin/kegiatan-form.html', item=None)

@app.route('/admin/kegiatan/<int:id_>/edit', methods=['GET', 'POST'])
@login_required
def admin_kegiatan_edit(id_):
    item = query_db("SELECT * FROM kegiatan WHERE id=?", (id_,), one=True)
    if not item:
        abort(404)
    if request.method == 'POST':
        gambar_path = item['gambar_path']
        if 'gambar' in request.files:
            file = request.files['gambar']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"kegiatan_{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                gambar_path = filename
        execute_db(
            "UPDATE kegiatan SET judul=?, tanggal=?, ringkasan=?, isi=?, gambar_path=? WHERE id=?",
            (request.form['judul'], request.form['tanggal'],
             request.form['ringkasan'], request.form['isi'], gambar_path, id_)
        )
        flash('Kegiatan berhasil diperbarui.', 'success')
        return redirect(url_for('admin_kegiatan'))
    return render_template('admin/kegiatan-form.html', item=item)

@app.route('/admin/kegiatan/<int:id_>/hapus', methods=['POST'])
@login_required
def admin_kegiatan_hapus(id_):
    execute_db("DELETE FROM kegiatan WHERE id=?", (id_,))
    flash('Kegiatan berhasil dihapus.', 'success')
    return redirect(url_for('admin_kegiatan'))

# ── Admin: Karya Anak ─────────────────────────────────────────────────────────

@app.route('/admin/karya-anak')
@login_required
def admin_karya():
    items = query_db("SELECT * FROM karya_anak ORDER BY created_at DESC")
    return render_template('admin/karya.html', items=items)

@app.route('/admin/karya-anak/tambah', methods=['GET', 'POST'])
@login_required
def admin_karya_tambah():
    if request.method == 'POST':
        execute_db(
            "INSERT INTO karya_anak (judul, pembuat, video_url, created_at) VALUES (?,?,?,datetime('now','localtime'))",
            (request.form['judul'], request.form['pembuat'], request.form['video_url'])
        )
        flash('Karya berhasil ditambahkan.', 'success')
        return redirect(url_for('admin_karya'))
    return render_template('admin/karya-form.html', item=None)

@app.route('/admin/karya-anak/<int:id_>/edit', methods=['GET', 'POST'])
@login_required
def admin_karya_edit(id_):
    item = query_db("SELECT * FROM karya_anak WHERE id=?", (id_,), one=True)
    if not item:
        abort(404)
    if request.method == 'POST':
        execute_db(
            "UPDATE karya_anak SET judul=?, pembuat=?, video_url=? WHERE id=?",
            (request.form['judul'], request.form['pembuat'], request.form['video_url'], id_)
        )
        flash('Karya berhasil diperbarui.', 'success')
        return redirect(url_for('admin_karya'))
    return render_template('admin/karya-form.html', item=item)

@app.route('/admin/karya-anak/<int:id_>/hapus', methods=['POST'])
@login_required
def admin_karya_hapus(id_):
    execute_db("DELETE FROM karya_anak WHERE id=?", (id_,))
    flash('Karya berhasil dihapus.', 'success')
    return redirect(url_for('admin_karya'))

# ── Admin: Transparansi ───────────────────────────────────────────────────────

@app.route('/admin/transparansi')
@login_required
def admin_transparansi():
    items = query_db("SELECT * FROM transparansi ORDER BY periode DESC")
    return render_template('admin/transparansi.html', items=items)

@app.route('/admin/transparansi/tambah', methods=['GET', 'POST'])
@login_required
def admin_transparansi_tambah():
    if request.method == 'POST':
        lampiran_path = None
        if 'lampiran' in request.files:
            file = request.files['lampiran']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"transparansi_{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                lampiran_path = filename
        tid = execute_db(
            "INSERT INTO transparansi (periode, total_masuk, jumlah_donatur, catatan, lampiran_path) VALUES (?,?,?,?,?)",
            (request.form['periode'], int(request.form.get('total_masuk', 0)),
             int(request.form.get('jumlah_donatur', 0)),
             request.form.get('catatan', ''), lampiran_path)
        )
        # rincian
        nama_list = request.form.getlist('rincian_nama')
        nominal_list = request.form.getlist('rincian_nominal')
        for n, v in zip(nama_list, nominal_list):
            if n.strip():
                try:
                    execute_db("INSERT INTO transparansi_rincian (transparansi_id, kategori, nominal) VALUES (?,?,?)",
                               (tid, n.strip(), int(v.replace('.','').replace(',','') or 0)))
                except Exception:
                    pass
        flash('Laporan transparansi berhasil ditambahkan.', 'success')
        return redirect(url_for('admin_transparansi'))
    return render_template('admin/transparansi-form.html', item=None, rincian=[])

@app.route('/admin/transparansi/<int:id_>/edit', methods=['GET', 'POST'])
@login_required
def admin_transparansi_edit(id_):
    item = query_db("SELECT * FROM transparansi WHERE id=?", (id_,), one=True)
    if not item:
        abort(404)
    rincian = query_db("SELECT * FROM transparansi_rincian WHERE transparansi_id=?", (id_,))
    if request.method == 'POST':
        lampiran_path = item['lampiran_path']
        if 'lampiran' in request.files:
            file = request.files['lampiran']
            if file and file.filename and allowed_file(file.filename):
                ext = file.filename.rsplit('.', 1)[1].lower()
                filename = f"transparansi_{uuid.uuid4().hex}.{ext}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                lampiran_path = filename
        execute_db(
            "UPDATE transparansi SET periode=?, total_masuk=?, jumlah_donatur=?, catatan=?, lampiran_path=? WHERE id=?",
            (request.form['periode'], int(request.form.get('total_masuk', 0)),
             int(request.form.get('jumlah_donatur', 0)),
             request.form.get('catatan', ''), lampiran_path, id_)
        )
        execute_db("DELETE FROM transparansi_rincian WHERE transparansi_id=?", (id_,))
        nama_list = request.form.getlist('rincian_nama')
        nominal_list = request.form.getlist('rincian_nominal')
        for n, v in zip(nama_list, nominal_list):
            if n.strip():
                try:
                    execute_db("INSERT INTO transparansi_rincian (transparansi_id, kategori, nominal) VALUES (?,?,?)",
                               (id_, n.strip(), int(v.replace('.','').replace(',','') or 0)))
                except Exception:
                    pass
        flash('Laporan berhasil diperbarui.', 'success')
        return redirect(url_for('admin_transparansi'))
    return render_template('admin/transparansi-form.html', item=item, rincian=rincian)

@app.route('/admin/transparansi/<int:id_>/hapus', methods=['POST'])
@login_required
def admin_transparansi_hapus(id_):
    execute_db("DELETE FROM transparansi_rincian WHERE transparansi_id=?", (id_,))
    execute_db("DELETE FROM transparansi WHERE id=?", (id_,))
    flash('Laporan berhasil dihapus.', 'success')
    return redirect(url_for('admin_transparansi'))

# ── Admin: Panti Profil ───────────────────────────────────────────────────────

@app.route('/admin/panti-profil', methods=['GET', 'POST'])
@login_required
def admin_panti_profil():
    profil = query_db("SELECT * FROM panti_profil LIMIT 1", one=True)
    jadwal = query_db("SELECT * FROM jadwal_kegiatan ORDER BY urutan")
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'update_profil':
            if profil:
                execute_db(
                    "UPDATE panti_profil SET visi=?, misi=?, total_anak=?, putra=?, putri=?, deskripsi_asrama=? WHERE id=?",
                    (request.form['visi'], request.form['misi'],
                     int(request.form.get('total_anak', 0)),
                     int(request.form.get('putra', 0)),
                     int(request.form.get('putri', 0)),
                     request.form.get('deskripsi_asrama', ''),
                     profil['id'])
                )
            else:
                execute_db(
                    "INSERT INTO panti_profil (visi, misi, total_anak, putra, putri, deskripsi_asrama) VALUES (?,?,?,?,?,?)",
                    (request.form['visi'], request.form['misi'],
                     int(request.form.get('total_anak', 0)),
                     int(request.form.get('putra', 0)),
                     int(request.form.get('putri', 0)),
                     request.form.get('deskripsi_asrama', ''))
                )
            flash('Profil panti berhasil disimpan.', 'success')
        elif action == 'tambah_jadwal':
            execute_db(
                "INSERT INTO jadwal_kegiatan (jam, kegiatan, urutan) VALUES (?,?,?)",
                (request.form['jam'], request.form['kegiatan'], int(request.form.get('urutan', 99)))
            )
            flash('Jadwal berhasil ditambahkan.', 'success')
        elif action == 'hapus_jadwal':
            execute_db("DELETE FROM jadwal_kegiatan WHERE id=?", (request.form['jadwal_id'],))
            flash('Jadwal berhasil dihapus.', 'success')
        return redirect(url_for('admin_panti_profil'))
    return render_template('admin/panti-profil.html', profil=profil, jadwal=jadwal)

# ── Admin: Pengaturan ─────────────────────────────────────────────────────────

@app.route('/admin/pengaturan', methods=['GET', 'POST'])
@login_required
def admin_pengaturan():
    if request.method == 'POST':
        for key in ['bank_name', 'bank_account', 'bank_holder', 'whatsapp_number',
                    'youtube_url', 'instagram_url', 'facebook_url']:
            value = request.form.get(key, '')
            existing = query_db("SELECT id FROM settings WHERE key=?", (key,), one=True)
            if existing:
                execute_db("UPDATE settings SET value=? WHERE key=?", (value, key))
            else:
                execute_db("INSERT INTO settings (key, value) VALUES (?,?)", (key, value))

        # QRIS image
        if 'qris_image' in request.files:
            file = request.files['qris_image']
            if file and file.filename and file.filename.rsplit('.', 1)[-1].lower() in ('jpg', 'jpeg', 'png'):
                filename = f"qris_{uuid.uuid4().hex}.{file.filename.rsplit('.',1)[-1].lower()}"
                file.save(os.path.join(UPLOAD_FOLDER, filename))
                existing = query_db("SELECT id FROM settings WHERE key='qris_image'", one=True)
                if existing:
                    execute_db("UPDATE settings SET value=? WHERE key='qris_image'", (filename,))
                else:
                    execute_db("INSERT INTO settings (key, value) VALUES ('qris_image',?)", (filename,))

        flash('Pengaturan berhasil disimpan.', 'success')
        return redirect(url_for('admin_pengaturan'))
    return render_template('admin/pengaturan.html')

# ── Sitemap ───────────────────────────────────────────────────────────────────

@app.route('/sitemap.xml')
def sitemap():
    base = request.host_url.rstrip('/')
    urls = ['/', '/tentang-kami/', '/amal-usaha/', '/kontak/', '/donasi',
            '/taman-asuhan-al-islam', '/tk-al-islam', '/sd-al-islam',
            '/taman-literasi-al-quran/', '/sekolah-quran/', '/ppak-yai/',
            '/kegiatan', '/karya-anak', '/transparansi']
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in urls:
        xml += f'  <url><loc>{base}{u}</loc></url>\n'
    xml += '</urlset>'
    from flask import Response
    return Response(xml, mimetype='application/xml')

# ── 404 ───────────────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

# ── Init + Run ────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    if not os.path.exists(DATABASE):
        init_db()
    app.run(debug=True, port=5000)
