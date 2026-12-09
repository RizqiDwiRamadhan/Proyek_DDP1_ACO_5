
import streamlit as st
import matplotlib.pyplot as plt

from jadwal_obat import tampilkan_jadwal_obat
from konfirmasi_dosis import tampilkan_konfirmasi_dosis
from tugas_keluarga import tampilkan_tugas_keluarga

from simulasi_30_hari import (
    buat_simulasi,
    simpan_simulasi,
    baca_riwayat_simulasi,
    hitung_ringkasan_simulasi,
    hitung_persentase_status,
    simpan_laporan_simulasi
)


st.set_page_config(
    page_title="TEMANI - Medicine Reminder",
    page_icon="💊",
    layout="wide"
)

st.title("TEMANI - Medicine Reminder")
st.caption("Aplikasi pengingat obat dan pengelolaan tugas keluarga.")

menu = st.sidebar.selectbox(
    "Pilih Menu",
    [
        "Jadwal Obat",
        "Konfirmasi Dosis",
        "Tugas Keluarga",
        "Simulasi dan Analisis 30 Hari"
    ]
)

if menu == "Jadwal Obat":
    tampilkan_jadwal_obat()

elif menu == "Konfirmasi Dosis":
    tampilkan_konfirmasi_dosis()

elif menu == "Tugas Keluarga":
    tampilkan_tugas_keluarga()

elif menu == "Simulasi dan Analisis 30 Hari":

    st.header("Simulasi dan Analisis 30 Hari")

    st.write(
        "Buat simulasi aktivitas konfirmasi obat "
        "menggunakan data pengguna fiktif."
    )

    # Memuat riwayat yang sudah tersimpan
    if "hasil_simulasi" not in st.session_state:
        st.session_state["hasil_simulasi"] = (
            baca_riwayat_simulasi()
        )

    # Tombol membuat simulasi baru
    if st.button("Buat Simulasi 30 Hari", type="primary"):

        hasil = buat_simulasi(
            jumlah_hari=30,
            seed=42
        )

        simpan_simulasi(hasil)
        simpan_laporan_simulasi(hasil)

        st.session_state["hasil_simulasi"] = hasil

        st.success(
            "Simulasi dan laporan berhasil disimpan!"
        )

    data = st.session_state["hasil_simulasi"]

    if data is not None:

        ringkasan = hitung_ringkasan_simulasi(data)

        persentase = hitung_persentase_status(ringkasan)

        st.subheader("Ringkasan Simulasi")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Total Catatan",
                ringkasan["total_catatan"]
            )

        with col2:
            st.metric(
                "Jumlah Hari",
                data["metadata"]["jumlah_hari"]
            )

        st.divider()

        st.subheader("Distribusi Status")

        # Tabel ringkasan
        tabel = []

        for status, jumlah in ringkasan[
            "jumlah_status"
        ].items():

            tabel.append({
                "Status": status,
                "Jumlah": jumlah,
                "Persentase": f"{persentase[status]}%"
            })

        st.dataframe(
            tabel,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        # Grafik batang
        st.subheader("Grafik Distribusi Status")

        status = list(
            ringkasan["jumlah_status"].keys()
        )

        jumlah = list(
            ringkasan["jumlah_status"].values()
        )

        fig1, ax1 = plt.subplots(figsize=(10, 5))

        ax1.bar(status, jumlah)

        ax1.set_title("Distribusi Status Simulasi")
        ax1.set_xlabel("Status Konfirmasi")
        ax1.set_ylabel("Jumlah Catatan")

        ax1.tick_params(axis="x", rotation=15)

        fig1.tight_layout()

        st.pyplot(fig1)
        plt.close(fig1)

        # Grafik lingkaran
        st.subheader("Persentase Status")

        fig2, ax2 = plt.subplots(figsize=(8, 6))

        ax2.pie(
            jumlah,
            labels=status,
            autopct="%1.1f%%",
            startangle=90
        )

        ax2.set_title("Persentase Status Simulasi")

        fig2.tight_layout()

        st.pyplot(fig2)
        plt.close(fig2)

        st.success(
            "Laporan tersimpan di laporan_simulasi.json"
        )

    else:

        st.info(
            "Belum ada riwayat simulasi. "
            "Klik tombol Buat Simulasi 30 Hari "
            "untuk memulai."
        )