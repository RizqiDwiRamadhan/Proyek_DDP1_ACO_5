"""Penyimpanan bersama TEMANI. Semua akun membaca database yang sama."""
import json
import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

BASE = Path(__file__).parent
DEMO = os.getenv("TEMANI_DEMO") == "1"
DB = BASE / ("temani_latihan_v5.sqlite3" if DEMO else "temani_v5.sqlite3")
JEDA = 15 if DEMO else 15 * 60
WIB = timezone(timedelta(hours=7))


def sekarang():
    return datetime.now(WIB).replace(microsecond=0)


@contextmanager
def koneksi(tulis=False):
    db = sqlite3.connect(DB, timeout=15)
    db.row_factory = sqlite3.Row
    try:
        if tulis:
            db.execute("BEGIN IMMEDIATE")
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def baca(sql, nilai=()):
    with koneksi() as db:
        return [dict(row) for row in db.execute(sql, nilai)]


def ubah(sql, nilai=()):
    with koneksi(True) as db:
        db.execute(sql, nilai)


def inisialisasi():
    with koneksi(True) as db:
        # execute per perintah agar transaksi migrasi tetap utuh.
        tabel = [
            "CREATE TABLE IF NOT EXISTS pengaturan (id INTEGER PRIMARY KEY)",
            """CREATE TABLE IF NOT EXISTS anggota (
                nama TEXT PRIMARY KEY, peran TEXT NOT NULL)""",
            """CREATE TABLE IF NOT EXISTS obat (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT NOT NULL,
                unit INTEGER NOT NULL, satuan TEXT NOT NULL,
                jam TEXT NOT NULL, stok INTEGER NOT NULL CHECK(stok >= 0),
                catatan TEXT, aktif INTEGER, petugas TEXT, kontrol TEXT,
                arsip INTEGER DEFAULT 0)""",
            """CREATE TABLE IF NOT EXISTS konsumsi (
                id INTEGER PRIMARY KEY AUTOINCREMENT, obat_id INTEGER NOT NULL,
                tanggal TEXT NOT NULL, jam TEXT NOT NULL, jatuh_tempo TEXT NOT NULL,
                nama TEXT NOT NULL, unit INTEGER NOT NULL, satuan TEXT NOT NULL,
                petugas TEXT, konfirmasi TEXT, pengirim TEXT, permintaan TEXT,
                potong INTEGER DEFAULT 0, selisih INTEGER DEFAULT 0, lama INTEGER DEFAULT 0,
                UNIQUE(obat_id, tanggal, jam))""",
            """CREATE TABLE IF NOT EXISTS tugas (
                id INTEGER PRIMARY KEY AUTOINCREMENT, judul TEXT,
                anggota TEXT, status TEXT, tenggat TEXT)""",
            """CREATE TABLE IF NOT EXISTS komentar (
                id INTEGER PRIMARY KEY AUTOINCREMENT, anggota TEXT,
                isi TEXT, waktu TEXT)""",
        ]
        for sql in tabel:
            db.execute(sql)
        # Kolom baru ditambahkan juga pada database V5 yang sudah terisi.
        kolom_anggota = [row["name"] for row in db.execute("PRAGMA table_info(anggota)")]
        if "hubungan" not in kolom_anggota:
            db.execute("ALTER TABLE anggota ADD COLUMN hubungan TEXT NOT NULL DEFAULT ''")
        if db.execute("SELECT id FROM pengaturan WHERE id=1").fetchone():
            return
        for nama, peran in [("Ibu Ratna", "Lansia"), ("Andi", "Keluarga"),
                            ("Sinta", "Keluarga"), ("Rani", "Keluarga")]:
            db.execute("INSERT INTO anggota(nama,peran) VALUES (?,?)", (nama, peran))
        if DEMO:
            data = {"obat": [{"nama": "Obat Demo", "dosis": "1 tablet",
                             "jam": [], "stok": 20, "aktif": True}]}
        else:
            file = BASE / "temani_data_v4.json"
            data = json.loads(file.read_text(encoding="utf-8")) if file.exists() else {}
            if not isinstance(data, dict):
                raise ValueError("Format JSON V4 tidak dikenal.")
        for nama in data.get("anggota_keluarga", []):
            db.execute("INSERT OR IGNORE INTO anggota(nama,peran) VALUES (?, 'Keluarga')", (nama,))
        ids = {}
        for item in data.get("obat", []):
            # V4 menyimpan dosis sebagai teks. Jangan menebak dosis yang ambigu.
            dosis = re.fullmatch(r"\s*([1-9]\d*)\s+(.+?)\s*", item.get("dosis", ""))
            if not dosis or not re.fullmatch(r"[A-Za-z]+", dosis[2]):
                raise ValueError("Dosis V4 tidak dapat dimigrasikan: " + item["nama"])
            jam = item.get("jam", [])
            if isinstance(jam, str):
                jam = [jam]
            jam = sorted({datetime.strptime(j, "%H:%M").strftime("%H:%M") for j in jam})
            cur = db.execute("""INSERT INTO obat(nama,unit,satuan,jam,stok,catatan,aktif,petugas,kontrol)
                VALUES(?,?,?,?,?,?,?,?,?)""", (item["nama"], int(dosis[1]), dosis[2],
                json.dumps(jam), int(item.get("stok", 0)), item.get("catatan", ""),
                int(item.get("aktif", True)), "Andi", item.get("kontrol")))
            ids.setdefault(item["nama"], []).append(cur.lastrowid)
        for t in data.get("tugas", []):
            db.execute("INSERT INTO tugas(judul,anggota,status) VALUES(?,?,?)",
                       (t["judul"], t["anggota"], t["status"]))
        for c in data.get("komentar", []):
            db.execute("INSERT INTO komentar(anggota,isi,waktu) VALUES(?,?,?)",
                       (c["anggota"], c["isi"], c["waktu"]))
        # Ambil status terakhir per jadwal; stok awal V4 tetap dipertahankan.
        akhir = {}
        for log in data.get("log_pengingat", []):
            akhir[(log.get("obat"), log.get("tanggal"), log.get("jam"))] = log
        for (nama, tanggal, jam), log in akhir.items():
            if log.get("status") != "Sudah diminum" or len(ids.get(nama, [])) != 1:
                continue
            try:
                waktu = datetime.fromisoformat(tanggal + "T" + jam).replace(tzinfo=WIB)
            except (ValueError, TypeError):
                continue
            o = db.execute("SELECT * FROM obat WHERE id=?", (ids[nama][0],)).fetchone()
            db.execute("""INSERT OR IGNORE INTO konsumsi
                (obat_id,tanggal,jam,jatuh_tempo,nama,unit,satuan,petugas,konfirmasi,lama)
                VALUES(?,?,?,?,?,?,?,?,?,1)""", (o["id"], tanggal, jam, waktu.isoformat(),
                nama, o["unit"], o["satuan"], o["petugas"], log.get("waktu_input") or "Migrasi V4"))
        db.execute("INSERT INTO pengaturan VALUES(1)")


def daftar_obat():
    return baca("SELECT * FROM obat WHERE arsip=0 ORDER BY id")


def buat_jadwal():
    """Satu catatan per obat, tanggal dan jam. Aman dipanggil banyak sesi."""
    if DEMO:
        return
    hari = sekarang().date().isoformat()
    with koneksi(True) as db:
        for o in db.execute("SELECT * FROM obat WHERE arsip=0"):
            for jam in json.loads(o["jam"]):
                due = datetime.fromisoformat(hari + "T" + jam).replace(tzinfo=WIB)
                db.execute("""INSERT OR IGNORE INTO konsumsi
                    (obat_id,tanggal,jam,jatuh_tempo,nama,unit,satuan,petugas)
                    VALUES(?,?,?,?,?,?,?,?)""", (o["id"], hari, jam, due.isoformat(),
                    o["nama"], o["unit"], o["satuan"], o["petugas"]))


def jadwal_demo():
    if not DEMO:
        return
    with koneksi(True) as db:
        o = db.execute("SELECT * FROM obat WHERE arsip=0 LIMIT 1").fetchone()
        if not o:
            return
        t = sekarang()
        db.execute("""INSERT OR IGNORE INTO konsumsi
            (obat_id,tanggal,jam,jatuh_tempo,nama,unit,satuan,petugas)
            VALUES(?,?,?,?,?,?,?,?)""", (o["id"], t.date().isoformat(), t.strftime("%H:%M:%S"),
            t.isoformat(), o["nama"], o["unit"], o["satuan"], o["petugas"]))


def jadwal_hari_ini():
    buat_jadwal()
    return baca("""SELECT k.*, o.aktif, o.stok FROM konsumsi k JOIN obat o ON o.id=k.obat_id
        WHERE k.tanggal=? AND (o.arsip=0 OR k.konfirmasi IS NOT NULL) ORDER BY k.jatuh_tempo""",
        (sekarang().date().isoformat(),))


def usia_jadwal(k):
    return (sekarang() - datetime.fromisoformat(k["jatuh_tempo"])).total_seconds()


def konfirmasi(id_jadwal):
    """Transaksi atomik: satu konfirmasi, satu pengurangan stok."""
    with koneksi(True) as db:
        k = db.execute("SELECT * FROM konsumsi WHERE id=?", (id_jadwal,)).fetchone()
        if not k or k["konfirmasi"] or usia_jadwal(k) < 0:
            return False
        o = db.execute("SELECT * FROM obat WHERE id=? AND arsip=0", (k["obat_id"],)).fetchone()
        if not o:
            return False
        # Tetap catat laporan jika stok tidak cukup; tandai selisih untuk rekonsiliasi.
        potong = min(o["stok"], k["unit"])
        db.execute("UPDATE obat SET stok=stok-? WHERE id=?", (potong, o["id"]))
        db.execute("UPDATE konsumsi SET konfirmasi=?,potong=?,selisih=? WHERE id=?",
                   (sekarang().isoformat(), potong, k["unit"]-potong, id_jadwal))
        return True


def koreksi(id_jadwal):
    with koneksi(True) as db:
        k = db.execute("SELECT * FROM konsumsi WHERE id=?", (id_jadwal,)).fetchone()
        if not k or not k["konfirmasi"] or k["lama"] or k["tanggal"] != sekarang().date().isoformat():
            return False
        db.execute("UPDATE obat SET stok=stok+? WHERE id=?", (k["potong"], k["obat_id"]))
        db.execute("""UPDATE konsumsi SET konfirmasi=NULL,potong=0,selisih=0
                      WHERE id=?""", (id_jadwal,))
        return True


def minta_alarm(id_jadwal, anggota):
    with koneksi(True) as db:
        k = db.execute("""SELECT k.*,o.aktif,o.arsip FROM konsumsi k JOIN obat o ON o.id=k.obat_id
                           WHERE k.id=?""", (id_jadwal,)).fetchone()
        if (not k or k["konfirmasi"] or k["permintaan"] or not k["aktif"] or k["arsip"]
                or usia_jadwal(k) < JEDA or k["petugas"] != anggota
                or k["tanggal"] != sekarang().date().isoformat()):
            return False
        db.execute("UPDATE konsumsi SET permintaan=?,pengirim=? WHERE id=?",
                   (sekarang().isoformat(), anggota, id_jadwal))
        return True


# Validasi kontribusi kelompok: jadwal tidak boleh ganda dan satuan konsisten.
def simpan_jadwal_obat(nama, unit, satuan, jam, stok, catatan, aktif, petugas, kontrol=None):
    nama = nama.strip()
    if not nama or not jam or unit < 1 or stok < 0:
        raise ValueError("Nama, dosis, jam, dan stok harus valid.")
    try:
        jam = sorted({datetime.strptime(j, "%H:%M").strftime("%H:%M") for j in jam})
    except (ValueError, TypeError):
        raise ValueError("Jam harus berformat HH:MM.") from None
    with koneksi(True) as db:
        lama = db.execute("SELECT * FROM obat WHERE nama=? COLLATE NOCASE AND arsip=0", (nama,)).fetchall()
        if len(lama) > 1:
            raise ValueError("Ada beberapa data dengan nama sama. Periksa data lama sebelum menambah jadwal.")
        if lama:
            obat = lama[0]
            if obat["satuan"].casefold() != satuan.casefold():
                raise ValueError("Gunakan satuan yang sama untuk obat yang sama.")
            if obat["unit"] != unit:
                raise ValueError("Versi ini memakai dosis yang sama pada semua jam untuk satu obat.")
            jam_lama = set(json.loads(obat["jam"]))
            jam_baru = set(jam) - jam_lama
            if not jam_baru:
                raise ValueError("Jadwal obat tersebut sudah ada.")
            # Jangan mereset stok fisik atau metadata lama saat menambah jam.
            db.execute("UPDATE obat SET jam=? WHERE id=?", (json.dumps(sorted(jam_lama | jam_baru)), obat["id"]))
            return obat["id"]
        hasil = db.execute("""INSERT INTO obat(nama,unit,satuan,jam,stok,catatan,aktif,petugas,kontrol)
            VALUES(?,?,?,?,?,?,?,?,?)""", (nama, int(unit), satuan, json.dumps(jam), int(stok), catatan,
            int(aktif), petugas, kontrol.isoformat() if kontrol else None))
        return hasil.lastrowid


def tambah_anggota(nama, hubungan):
    nama = nama.strip()
    if not nama:
        raise ValueError("Nama anggota harus diisi.")
    with koneksi(True) as db:
        if db.execute("SELECT 1 FROM anggota WHERE nama=? COLLATE NOCASE", (nama,)).fetchone():
            raise ValueError("Anggota tersebut sudah terdaftar.")
        db.execute("INSERT INTO anggota(nama,peran,hubungan) VALUES (?, 'Keluarga', ?)", (nama, hubungan))


def tambah_tugas(judul, anggota, tenggat=None):
    judul = judul.strip()
    if not judul:
        raise ValueError("Nama tugas harus diisi.")
    with koneksi(True) as db:
        if not db.execute("SELECT 1 FROM anggota WHERE nama=? AND peran='Keluarga'", (anggota,)).fetchone():
            raise ValueError("Pilih anggota keluarga yang terdaftar.")
        if db.execute("""SELECT 1 FROM tugas WHERE judul=? COLLATE NOCASE AND anggota=?
            AND status != 'Selesai' AND tenggat IS ?""", (judul, anggota, tenggat.isoformat() if tenggat else None)).fetchone():
            raise ValueError("Tugas tersebut sudah dibagikan.")
        db.execute("INSERT INTO tugas(judul,anggota,status,tenggat) VALUES (?,?,'Belum selesai',?)",
                   (judul, anggota, tenggat.isoformat() if tenggat else None))
