"""Uji logika tanpa Streamlit; database sementara, bukan data pengguna."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import penyimpanan_v5 as db


def uji():
    with TemporaryDirectory() as folder:
        db.BASE = Path(folder)
        db.DB = db.BASE / "uji.sqlite3"
        db.DEMO = True
        db.JEDA = 15
        t = datetime(2026, 12, 7, 8, 0, tzinfo=db.WIB)
        db.sekarang = lambda: t
        db.inisialisasi()
        db.jadwal_demo()
        db.jadwal_demo()
        k = db.jadwal_hari_ini()[0]
        assert len(db.jadwal_hari_ini()) == 1
        assert not db.minta_alarm(k['id'], 'Andi')
        t += timedelta(seconds=15)
        assert not db.minta_alarm(k['id'], 'Sinta')
        assert db.minta_alarm(k['id'], 'Andi')
        assert not db.minta_alarm(k['id'], 'Andi')
        assert db.jadwal_hari_ini()[0]['pengirim'] == 'Andi'
        with ThreadPoolExecutor(max_workers=4) as pool:
            hasil = list(pool.map(db.konfirmasi, [k['id']] * 4))
        assert hasil.count(True) == 1
        assert db.daftar_obat()[0]['stok'] == 19
        assert not db.minta_alarm(k['id'], 'Andi')
        assert db.koreksi(k['id'])
        assert not db.koreksi(k['id'])
        assert db.daftar_obat()[0]['stok'] == 20
        assert db.konfirmasi(k['id'])
        assert db.daftar_obat()[0]['stok'] == 19
        db.jadwal_demo()
        k2 = db.jadwal_hari_ini()[-1]
        db.ubah('UPDATE obat SET stok=0')
        assert db.konfirmasi(k2['id'])
        assert db.daftar_obat()[0]['stok'] == 0
        assert db.jadwal_hari_ini()[-1]['selisih'] == 1
        print('LULUS: jeda, penanggung jawab, alarm satu kali, konfirmasi paralel, koreksi, stok nol.')

        db.DB = db.BASE / 'migrasi.sqlite3'
        db.DEMO = False
        db.JEDA = 900
        lama = {'obat': [{'nama': 'Obat A', 'dosis': '1 tablet', 'jam': ['08:00', '20:00'], 'stok': 10}],
                'log_pengingat': [{'obat': 'Obat A', 'tanggal': '2026-12-07', 'jam': '08:00', 'status': 'Sudah diminum', 'waktu_input': '08:01'}] * 2,
                'komentar': [{'anggota': 'Andi', 'isi': 'uji', 'waktu': '08:00'}],
                'tugas': [{'judul': 'uji tugas', 'anggota': 'Andi', 'status': 'Belum selesai'}]}
        sumber = db.BASE / 'temani_data_v4.json'
        sumber.write_text(json.dumps(lama))
        db.inisialisasi()
        db.inisialisasi()
        jadwal = db.jadwal_hari_ini()
        assert len(jadwal) == 2
        assert sum(bool(k['konfirmasi']) for k in jadwal) == 1
        assert db.daftar_obat()[0]['stok'] == 10
        assert not db.konfirmasi(jadwal[0]['id'])
        assert not db.koreksi(jadwal[0]['id'])
        assert not db.konfirmasi(jadwal[1]['id'])
        assert json.loads(sumber.read_text()) == lama
        assert len(db.baca('SELECT * FROM komentar')) == 1
        assert len(db.baca('SELECT * FROM tugas')) == 1
        print('LULUS: migrasi satu kali, deduplikasi log, stok lama utuh, jadwal masa depan, komentar dan tugas.')


if __name__ == '__main__':
    uji()
