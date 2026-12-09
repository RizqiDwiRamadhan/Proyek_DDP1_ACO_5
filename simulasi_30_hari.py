
import json
import random

from datetime import date, timedelta
from pathlib import Path

 
PENGGUNA = [
    {
        # Ibu Ratna	: Rutin mengonfirmasi jadwal
        "id": "P001",
        "nama": "Ibu Ratna",
        "jadwal": [
            {"obat": "Obat A", "jam": "08:00"},
            {"obat": "Obat B", "jam": "20:00"}
        ],
        "peluang": {
            "sudah": 0.90,
            "yakin": 0.05,
            "terlewat": 0.03
        }
    },
    {
        # Bapak Suryo : Kadang lupa memberikan konfirmasi
        "id": "P002",
        "nama": "Bapak Suryo",
        "jadwal": [
            {"obat": "Obat A", "jam": "08:00"},
            {"obat": "Obat C", "jam": "20:00"}
        ],
        "peluang": {
            "sudah": 0.65,
            "yakin": 0.15,
            "terlewat": 0.10
        }
    },
    {
        # Ibu Aminah : Beberapa kali merasa tidak yakin
        "id": "P003",
        "nama": "Ibu Aminah",
        "jadwal": [
            {"obat": "Obat B", "jam": "08:00"},
            {"obat": "Obat C", "jam": "20:00"}
        ],
        "peluang": {
            "sudah": 0.80,
            "yakin": 0.10,
            "terlewat": 0.05
        }
    }
]


STATUS_VALID = [
    "Sudah",
    "Belum Yakin",
    "Terlewat",
    "Perlu Dicek"
]


def tentukan_status(peluang, rng):
    """
    Menentukan status konfirmasi berdasarkan
    probabilitas simulasi.
    """

    angka = rng.random()

    if angka < peluang["sudah"]:
        return "Sudah"

    elif angka < peluang["sudah"] + peluang["yakin"]:
        return "Belum Yakin"

    elif angka < (
        peluang["sudah"]
        + peluang["yakin"]
        + peluang["terlewat"]
    ):
        return "Terlewat"

    return "Perlu Dicek"


def buat_simulasi(
    tanggal_mulai=None,
    jumlah_hari=30,
    seed=42
):
    """
    Membuat riwayat simulasi aktivitas selama
    jumlah_hari untuk seluruh pengguna fiktif.
    """

    if jumlah_hari <= 0:
        raise ValueError("Jumlah hari harus lebih dari 0.")

    if tanggal_mulai is None:
        tanggal_mulai = date.today()

    rng = random.Random(seed)

    riwayat = []

    for hari in range(jumlah_hari):

        tanggal = tanggal_mulai + timedelta(days=hari)

        for pengguna in PENGGUNA:

            for jadwal in pengguna["jadwal"]:

                status = tentukan_status(
                    pengguna["peluang"],
                    rng
                )

                catatan = {
                    "patient_id": pengguna["id"],
                    "nama_pengguna": pengguna["nama"],
                    "tanggal": tanggal.isoformat(),
                    "nama_obat": jadwal["obat"],
                    "jam": jadwal["jam"],
                    "status": status
                }

                riwayat.append(catatan)

    return {
        "metadata": {
            "tanggal_mulai": tanggal_mulai.isoformat(),
            "jumlah_hari": jumlah_hari,
            "seed": seed,
            "jenis_data": "Data fiktif untuk pengujian"
        },
        "riwayat": riwayat
    }


def simpan_simulasi(data, lokasi=None):
    """
    Menyimpan hasil simulasi ke file JSON terpisah.
    Tidak mengubah data.json milik aplikasi utama.
    """

    lokasi = Path(lokasi) if lokasi is not None else Path(__file__).parent / "riwayat_simulasi.json"

    with open(lokasi, "w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    return lokasi

def baca_riwayat_simulasi(lokasi=None):
    """
    Membaca riwayat simulasi dari file JSON.
    """

    lokasi = Path(lokasi) if lokasi is not None else Path(__file__).parent / "riwayat_simulasi.json"

    if not lokasi.exists():
        return None

    with open(lokasi, "r", encoding="utf-8") as file:
        return json.load(file)

def hitung_ringkasan_simulasi(data):
    """
    Menghitung jumlah setiap status
    dari hasil simulasi.
    """

    ringkasan = {
        status: 0
        for status in STATUS_VALID
    }

    for catatan in data["riwayat"]:
        status = catatan["status"]
        ringkasan[status] += 1

    return {
        "total_catatan": len(data["riwayat"]),
        "jumlah_status": ringkasan
    }

def hitung_persentase_status(ringkasan):
    """
    Menghitung persentase setiap status simulasi.
    """

    total = ringkasan["total_catatan"]

    if total == 0:
        return {
            status: 0
            for status in STATUS_VALID
        }

    return {
        status: round(jumlah / total * 100, 2)
        for status, jumlah
        in ringkasan["jumlah_status"].items()
    }

def tampilkan_laporan_simulasi(data):
    """
    Menampilkan laporan hasil simulasi.
    """

    ringkasan = hitung_ringkasan_simulasi(data)
    persentase = hitung_persentase_status(ringkasan)

    print("\n" + "=" * 40)
    print("       LAPORAN SIMULASI")
    print("=" * 40)

    print("Total catatan :", ringkasan["total_catatan"])
    print("Jumlah hari   :", data["metadata"]["jumlah_hari"])

    print("\nRINGKASAN STATUS")
    print("-" * 40)

    for status, jumlah in ringkasan["jumlah_status"].items():
        persen = persentase[status]

        print(
            f"{status:<18}: "
            f"{jumlah:>3} ({persen:>6.2f}%)"
        )

    print("=" * 40)

def simpan_laporan_simulasi(data, lokasi=None):
    """
    Menyimpan ringkasan simulasi ke JSON.
    """

    ringkasan = hitung_ringkasan_simulasi(data)
    persentase = hitung_persentase_status(ringkasan)

    laporan = {
        "metadata": data["metadata"],
        "total_catatan": ringkasan["total_catatan"],
        "jumlah_status": ringkasan["jumlah_status"],
        "persentase_status": persentase
    }

    lokasi = Path(lokasi) if lokasi is not None else Path(__file__).parent / "laporan_simulasi.json"

    with open(lokasi, "w", encoding="utf-8") as file:
        json.dump(
            laporan,
            file,
            indent=4,
            ensure_ascii=False
        )

    return lokasi

if __name__ == "__main__":

    hasil = buat_simulasi()

    lokasi = simpan_simulasi(hasil)

    print("Simulasi 30 hari berhasil dibuat.")
    print("Jumlah catatan:", len(hasil["riwayat"]))
    print("Lokasi file:", lokasi)

    print("\nContoh hasil:")

    for catatan in hasil["riwayat"][:5]:
        print(catatan)

