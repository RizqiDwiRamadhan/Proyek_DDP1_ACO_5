import matplotlib.pyplot as plt

from simulasi_30_hari import (
    buat_simulasi,
    hitung_ringkasan_simulasi
)


def tampilkan_grafik_simulasi(data):

    ringkasan = hitung_ringkasan_simulasi(data)

    status = list(
        ringkasan["jumlah_status"].keys()
    )

    jumlah = list(
        ringkasan["jumlah_status"].values()
    )

    # Grafik batang
    plt.figure(figsize=(10, 5))

    plt.bar(status, jumlah)

    plt.title("Distribusi Status Simulasi")
    plt.xlabel("Status Konfirmasi")
    plt.ylabel("Jumlah Catatan")

    plt.xticks(rotation=15)
    plt.tight_layout()
    plt.savefig(
    "grafik_distribusi_status.png",
    dpi=300,
    bbox_inches="tight"
)
    plt.show()

    # Grafik lingkaran
    plt.figure(figsize=(7, 7))

    plt.pie(
        jumlah,
        labels=status,
        autopct="%1.1f%%",
        startangle=90
    )

    plt.title("Persentase Status Simulasi")

    plt.tight_layout()
    plt.savefig(
    "grafik_persentase_status.png",
    dpi=300,
    bbox_inches="tight"
)
    plt.show()


if __name__ == "__main__":

    hasil = buat_simulasi(
        jumlah_hari=30,
        seed=42
    )

    tampilkan_grafik_simulasi(hasil)