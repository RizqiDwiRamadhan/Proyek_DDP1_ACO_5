"""Uji logika tanpa Streamlit; database sementara, bukan data pengguna."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

import database_temani as db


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

        # Integrasi V6: validasi jadwal dan hubungan keluarga.
        id_obat = db.simpan_jadwal_obat('obat a', 1, 'tablet', ['08:00', '12:00'], 99, '', True, 'Andi')
        assert len(db.daftar_obat()) == 1
        assert db.daftar_obat()[0]['id'] == id_obat
        assert db.daftar_obat()[0]['stok'] == 10
        assert json.loads(db.daftar_obat()[0]['jam']) == ['08:00', '12:00', '20:00']
        for unit, satuan, jam in [(1, 'tablet', ['08:00']), (1, 'mL', ['13:00']), (2, 'tablet', ['13:00'])]:
            try:
                db.simpan_jadwal_obat('Obat A', unit, satuan, jam, 0, '', True, 'Andi')
            except ValueError:
                pass
            else:
                raise AssertionError('Jadwal tidak valid diterima.')
        db.tambah_anggota('Dina', 'Anak')
        assert db.baca("SELECT hubungan FROM anggota WHERE nama='Dina'")[0]['hubungan'] == 'Anak'
        db.tambah_tugas('Beli obat', 'Dina')
        for fungsi, argumen in [(db.tambah_anggota, ('dina', 'Anak')), (db.tambah_tugas, ('beli obat', 'Dina'))]:
            try:
                fungsi(*argumen)
            except ValueError:
                pass
            else:
                raise AssertionError('Duplikat diterima.')
        db.inisialisasi()
        assert len(db.baca("SELECT * FROM tugas WHERE anggota='Dina'")) == 1
        # Simulasikan DB V5 yang belum punya kolom hubungan.
        with db.koneksi(True) as conn:
            conn.execute('ALTER TABLE anggota DROP COLUMN hubungan')
        db.inisialisasi()
        assert db.baca("SELECT nama, hubungan FROM anggota WHERE nama='Dina'") == [{'nama': 'Dina', 'hubungan': ''}]
        assert db.daftar_obat()[0]['stok'] == 10
        print('LULUS: integrasi jadwal, validasi duplikasi, hubungan keluarga, tugas, dan upgrade skema V5.')


if __name__ == '__main__':
    uji()
