"""Pengujian algoritma simulasi kelompok dan ekspor terpisah."""
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from simulasi_30_hari import (buat_simulasi, simpan_simulasi, baca_riwayat_simulasi,
                             hitung_ringkasan_simulasi, hitung_persentase_status,
                             simpan_laporan_simulasi)


def uji():
    data = buat_simulasi(tanggal_mulai=date(2026, 12, 9), jumlah_hari=30, seed=42)
    assert data == buat_simulasi(tanggal_mulai=date(2026, 12, 9), jumlah_hari=30, seed=42)
    ringkasan = hitung_ringkasan_simulasi(data)
    assert ringkasan['total_catatan'] == 180
    assert sum(ringkasan['jumlah_status'].values()) == 180
    assert abs(sum(hitung_persentase_status(ringkasan).values()) - 100) <= 0.03
    with TemporaryDirectory() as folder:
        riwayat = Path(folder) / 'riwayat.json'
        laporan = Path(folder) / 'laporan.json'
        assert baca_riwayat_simulasi(lokasi=riwayat) is None
        simpan_simulasi(data, lokasi=riwayat)
        assert baca_riwayat_simulasi(lokasi=riwayat) == data
        simpan_laporan_simulasi(data, lokasi=laporan)
        assert json.loads(laporan.read_text(encoding='utf-8'))['total_catatan'] == 180
    print('LULUS: 180 catatan, seed konsisten, ringkasan, persentase dan ekspor terpisah.')


if __name__ == '__main__':
    uji()
