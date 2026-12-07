from datetime import date
from simulasi_30_hari import (
    buat_simulasi,
    STATUS_VALID
)


def test_jumlah_data_simulasi():
    hasil = buat_simulasi(
        tanggal_mulai=date(2026, 1, 1),
        jumlah_hari=30,
        seed=42
    )

    assert len(hasil["riwayat"]) == 180


def test_semua_status_valid():
    hasil = buat_simulasi(
        tanggal_mulai=date(2026, 1, 1),
        seed=42
    )

    for catatan in hasil["riwayat"]:
        assert catatan["status"] in STATUS_VALID


def test_simulasi_konsisten():
    hasil_1 = buat_simulasi(
        tanggal_mulai=date(2026, 1, 1),
        seed=42
    )

    hasil_2 = buat_simulasi(
        tanggal_mulai=date(2026, 1, 1),
        seed=42
    )

    assert hasil_1 == hasil_2


def test_tanggal_simulasi():
    hasil = buat_simulasi(
        tanggal_mulai=date(2026, 1, 1),
        jumlah_hari=30,
        seed=42
    )

    tanggal = {
        item["tanggal"]
        for item in hasil["riwayat"]
    }

    assert len(tanggal) == 30


def test_tidak_ada_jadwal_duplikat():
    hasil = buat_simulasi(
        tanggal_mulai=date(2026, 1, 1),
        seed=42
    )

    kunci = [
        (
            item["patient_id"],
            item["tanggal"],
            item["nama_obat"],
            item["jam"]
        )
        for item in hasil["riwayat"]
    ]

    assert len(kunci) == len(set(kunci))


def test_jumlah_hari_tidak_boleh_nol():
    try:
        buat_simulasi(jumlah_hari=0)
        assert False, "Seharusnya menghasilkan ValueError"

    except ValueError:
        assert True

import json
import simulasi_30_hari as modul


def test_simpan_simulasi(tmp_path, monkeypatch):
    monkeypatch.setattr(
        modul,
        "__file__",
        str(tmp_path / "simulasi_30_hari.py")
    )

    data = modul.buat_simulasi(
        jumlah_hari=30,
        seed=42
    )

    lokasi = modul.simpan_simulasi(data)

    assert lokasi.exists()

    with open(lokasi, "r", encoding="utf-8") as file:
        hasil = json.load(file)

    assert hasil == data

def test_baca_riwayat_simulasi(tmp_path, monkeypatch):
    import json
    import simulasi_30_hari as modul

    monkeypatch.setattr(
        modul,
        "__file__",
        str(tmp_path / "simulasi_30_hari.py")
    )

    data = modul.buat_simulasi(
        jumlah_hari=30,
        seed=42
    )

    modul.simpan_simulasi(data)

    hasil = modul.baca_riwayat_simulasi()

    assert hasil == data

def test_baca_riwayat_tidak_tersedia(tmp_path, monkeypatch):
    import simulasi_30_hari as modul

    monkeypatch.setattr(
        modul,
        "__file__",
        str(tmp_path / "simulasi_30_hari.py")
    )

    hasil = modul.baca_riwayat_simulasi()

    assert hasil is None

def test_hitung_ringkasan_simulasi():
    from simulasi_30_hari import hitung_ringkasan_simulasi

    data = {
        "riwayat": [
            {"status": "Sudah"},
            {"status": "Sudah"},
            {"status": "Belum Yakin"},
            {"status": "Terlewat"},
            {"status": "Perlu Dicek"}
        ]
    }

    hasil = hitung_ringkasan_simulasi(data)

    assert hasil["total_catatan"] == 5

    assert hasil["jumlah_status"]["Sudah"] == 2
    assert hasil["jumlah_status"]["Belum Yakin"] == 1
    assert hasil["jumlah_status"]["Terlewat"] == 1
    assert hasil["jumlah_status"]["Perlu Dicek"] == 1

def test_hitung_persentase_status():
    from simulasi_30_hari import (
        hitung_persentase_status
    )

    ringkasan = {
        "total_catatan": 10,
        "jumlah_status": {
            "Sudah": 6,
            "Belum Yakin": 2,
            "Terlewat": 1,
            "Perlu Dicek": 1
        }
    }

    hasil = hitung_persentase_status(ringkasan)

    assert hasil["Sudah"] == 60.0
    assert hasil["Belum Yakin"] == 20.0
    assert hasil["Terlewat"] == 10.0
    assert hasil["Perlu Dicek"] == 10.0

def test_tampilkan_laporan_simulasi(capsys):
    from simulasi_30_hari import tampilkan_laporan_simulasi

    data = {
        "metadata": {
            "jumlah_hari": 2
        },
        "riwayat": [
            {"status": "Sudah"},
            {"status": "Sudah"},
            {"status": "Belum Yakin"},
            {"status": "Terlewat"}
        ]
    }

    tampilkan_laporan_simulasi(data)

    hasil = capsys.readouterr()

    assert "LAPORAN SIMULASI" in hasil.out
    assert "Total catatan" in hasil.out
    assert "Sudah" in hasil.out
    assert "Belum Yakin" in hasil.out
    assert "Terlewat" in hasil.out
    assert "Perlu Dicek" in hasil.out

def test_simpan_laporan_simulasi(tmp_path, monkeypatch):
    import json
    import simulasi_30_hari as modul

    monkeypatch.setattr(
        modul,
        "__file__",
        str(tmp_path / "simulasi_30_hari.py")
    )

    data = modul.buat_simulasi(
        jumlah_hari=30,
        seed=42
    )

    lokasi = modul.simpan_laporan_simulasi(data)

    assert lokasi.exists()

    with open(lokasi, "r", encoding="utf-8") as file:
        laporan = json.load(file)

    assert laporan["total_catatan"] == 180
    assert "jumlah_status" in laporan
    assert "persentase_status" in laporan