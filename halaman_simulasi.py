"""Halaman simulasi kelompok: data fiktif, terpisah dari database obat."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import streamlit as st

from simulasi_30_hari import (
    buat_simulasi,
    simpan_simulasi,
    baca_riwayat_simulasi,
    hitung_ringkasan_simulasi,
    hitung_persentase_status,
    simpan_laporan_simulasi,
)

HASIL = Path(__file__).parent / "hasil_simulasi"
RIWAYAT = HASIL / "riwayat_simulasi.json"
LAPORAN = HASIL / "laporan_simulasi.json"


def halaman_simulasi():
    st.subheader("Simulasi dan Analisis 30 Hari")
    st.caption("Tiga pengguna fiktif, dua jadwal per hari. Tidak mengubah stok atau riwayat konsumsi pengguna TEMANI.")
    if "hasil_simulasi" not in st.session_state:
        st.session_state.hasil_simulasi = baca_riwayat_simulasi(lokasi=RIWAYAT)

    if st.button("Buat Simulasi 30 Hari", type="primary"):
        data = buat_simulasi(jumlah_hari=30, seed=42)
        HASIL.mkdir(exist_ok=True)
        simpan_simulasi(data, lokasi=RIWAYAT)
        simpan_laporan_simulasi(data, lokasi=LAPORAN)
        st.session_state.hasil_simulasi = data
        st.success("Simulasi dan laporan berhasil dibuat.")

    data = st.session_state.hasil_simulasi
    if data is None:
        st.info("Klik Buat Simulasi 30 Hari untuk memulai.")
        return

    ringkasan = hitung_ringkasan_simulasi(data)
    persentase = hitung_persentase_status(ringkasan)
    jumlah_status = ringkasan["jumlah_status"]
    kiri, kanan = st.columns(2)
    kiri.metric("Total catatan", ringkasan["total_catatan"])
    kanan.metric("Jumlah hari", data["metadata"]["jumlah_hari"])

    st.subheader("Distribusi status")
    tabel = []
    for status, jumlah in jumlah_status.items():
        tabel.append({"Status": status, "Jumlah": jumlah,
                      "Persentase": f"{persentase[status]}%"})
    st.dataframe(tabel, hide_index=True, use_container_width=True)

    status = list(jumlah_status)
    jumlah = list(jumlah_status.values())
    kiri, kanan = st.columns(2)
    with kiri:
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.bar(status, jumlah, color="#2f7d46")
        ax.set_ylabel("Jumlah catatan")
        ax.set_title("Distribusi status")
        ax.tick_params(axis="x", rotation=20)
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    with kanan:
        fig, ax = plt.subplots(figsize=(6, 4))
        if sum(jumlah):
            ax.pie(jumlah, labels=status, autopct="%1.1f%%", startangle=90)
        ax.set_title("Persentase status")
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    # Ekspor data sesi ini, bukan file yang mungkin ditulis sesi lain.
    laporan = {"metadata": data["metadata"], "total_catatan": ringkasan["total_catatan"],
               "jumlah_status": jumlah_status, "persentase_status": persentase}
    st.download_button("Unduh laporan simulasi (JSON)",
                       json.dumps(laporan, ensure_ascii=False, indent=4),
                       file_name="laporan_simulasi.json", mime="application/json")
    st.caption("Kategori status di sini adalah model simulasi lama, bukan status konsumsi aktual.")
