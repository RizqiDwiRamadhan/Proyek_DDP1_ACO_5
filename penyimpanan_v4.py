"""Penyimpanan demo terpisah. Tidak membaca atau mengubah data.json lama."""
import sqlite3
from pathlib import Path
from contextlib import closing
from datetime import datetime, timezone, timedelta
import hashlib
import secrets
import hmac

DB = Path(__file__).with_name('temani_demo_v4.sqlite3')
WIB = timezone(timedelta(hours=7))


def sekarang():
    return datetime.now(WIB)


def koneksi():
    db = sqlite3.connect(DB, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys=ON')
    return db


def baca(sql, parameter=()):
    with closing(koneksi()) as db:
        return [dict(row) for row in db.execute(sql, parameter)]


def tulis(sql, parameter=()):
    with closing(koneksi()) as db, db:
        db.execute(sql, parameter)


def hash_pin(pin, salt):
    return hashlib.pbkdf2_hmac('sha256', pin.encode(), bytes.fromhex(salt), 150000).hex()


def tambah_anggota(nama, pin, peran='Keluarga'):
    salt = secrets.token_hex(16)
    tulis('INSERT INTO anggota VALUES (?, ?, ?, ?)', (nama, peran, salt, hash_pin(pin, salt)))


def masuk(nama, pin):
    rows = baca('SELECT * FROM anggota WHERE nama=?', (nama,))
    if rows and hmac.compare_digest(rows[0]['pin_hash'], hash_pin(pin, rows[0]['salt'])):
        return {'nama': rows[0]['nama'], 'peran': rows[0]['peran']}
    return None


def inisialisasi():
    with closing(koneksi()) as db, db:
        db.executescript('''
        CREATE TABLE IF NOT EXISTS anggota(nama TEXT PRIMARY KEY, peran TEXT NOT NULL, salt TEXT NOT NULL, pin_hash TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS obat(id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT UNIQUE NOT NULL, satuan TEXT NOT NULL, stok INTEGER NOT NULL DEFAULT 0, kontrol TEXT);
        CREATE TABLE IF NOT EXISTS jadwal(id INTEGER PRIMARY KEY AUTOINCREMENT, obat_id INTEGER NOT NULL REFERENCES obat(id) ON DELETE CASCADE, jam TEXT NOT NULL, unit INTEGER NOT NULL, aktif INTEGER NOT NULL DEFAULT 1, UNIQUE(obat_id,jam));
        CREATE TABLE IF NOT EXISTS log(jadwal_id INTEGER REFERENCES jadwal(id) ON DELETE CASCADE, tanggal TEXT, status TEXT, anggota TEXT, waktu TEXT, PRIMARY KEY(jadwal_id,tanggal));
        CREATE TABLE IF NOT EXISTS tugas(id INTEGER PRIMARY KEY AUTOINCREMENT, judul TEXT NOT NULL, anggota TEXT REFERENCES anggota(nama), tenggat TEXT, selesai INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS komentar(id INTEGER PRIMARY KEY AUTOINCREMENT, anggota TEXT REFERENCES anggota(nama), isi TEXT, waktu TEXT);
        ''')
        if not db.execute('SELECT 1 FROM anggota LIMIT 1').fetchone():
            for nama, peran in [('Ibu Ratna','Lansia'),('Andi','Keluarga'),('Sinta','Keluarga'),('Rani','Keluarga')]:
                salt = secrets.token_hex(16)
                db.execute('INSERT OR IGNORE INTO anggota VALUES (?,?,?,?)',(nama,peran,salt,hash_pin('123456',salt)))


def daftar_jadwal():
    return baca('SELECT j.*, o.nama, o.satuan, o.stok, o.kontrol FROM jadwal j JOIN obat o ON o.id=j.obat_id ORDER BY j.jam,o.nama')


def konfirmasi(jadwal_id, status, anggota, waktu=None):
    """Satu konfirmasi per jadwal per hari; stok tetap dicatat manual."""
    waktu = waktu or sekarang()
    if status not in ('Sudah diminum','Belum yakin','Terlewat'):
        raise ValueError('Status tidak valid')
    with closing(koneksi()) as db, db:
        jadwal = db.execute('SELECT jam,aktif FROM jadwal WHERE id=?',(jadwal_id,)).fetchone()
        if not jadwal or not jadwal['aktif'] or jadwal['jam'] > waktu.strftime('%H:%M'):
            return False
        db.execute('''INSERT INTO log VALUES (?,?,?,?,?) ON CONFLICT(jadwal_id,tanggal) DO UPDATE SET status=excluded.status, anggota=excluded.anggota, waktu=excluded.waktu''', (jadwal_id,waktu.date().isoformat(),status,anggota,waktu.isoformat(timespec='seconds')))
        return True
