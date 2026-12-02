
import streamlit as st
from datetime import date
from penyimpanan import baca_data, simpan_data


def tampilkan_konfirmasi_dosis():

    st.title("TEMANI - Medicine Reminder")
    st.header("Konfirmasi Konsumsi Obat")
    st.caption("Catat status konsumsi obat harian.")

    # Membaca data dari JSON
    data = baca_data()

    daftar_obat = data.get("daftar_obat", [])
    riwayat = data.get("riwayat_konfirmasi", {})

    st.subheader("Daftar Obat Hari Ini")

    # Memeriksa apakah ada jadwal obat
    if not daftar_obat:
        st.info("Belum ada jadwal obat.")
        return

    tanggal = date.today().isoformat()

    # Menampilkan jadwal dan status obat
    for obat in daftar_obat:

        kunci = (
            f"{tanggal}|"
            f"{obat['nama']}|{obat['jam']}"
        )

        status = riwayat.get(kunci, "Belum dikonfirmasi")

        with st.container(border=True):

            st.subheader(obat["nama"])

            st.write(
                "Dosis:",
                obat["dosis"],
                obat["satuan"]
            )

            st.write("Jam minum:", obat["jam"])
            st.caption(f"Status: {status}")

    # Memilih jadwal yang akan dikonfirmasi
    st.divider()
    st.subheader("Konfirmasi Konsumsi Obat")

    indeks = st.selectbox(
        "Pilih jadwal obat",
        range(len(daftar_obat)),
        format_func=lambda i: (
            f"{daftar_obat[i]['nama']} - "
            f"{daftar_obat[i]['jam']}"
        )
    )

    obat = daftar_obat[indeks]

    status_baru = st.selectbox(
        "Status konsumsi",
        [
            "Sudah Diminum",
            "Belum Diminum",
            "Terlewat"
        ]
    )

    # Menyimpan konfirmasi
    if st.button("Simpan Konfirmasi"):

        kunci = (
            f"{tanggal}|"
            f"{obat['nama']}|{obat['jam']}"
        )

        riwayat[kunci] = status_baru

        data["riwayat_konfirmasi"] = riwayat

        simpan_data(data)

        st.success("Konfirmasi berhasil disimpan!")

        st.rerun()


    # Menampilkan riwayat konfirmasi
    st.divider()
    st.subheader("Riwayat Konfirmasi")

    if not riwayat:
        st.info("Belum ada riwayat konfirmasi.")
    else:
        for kunci, status in riwayat.items():
            tanggal_riwayat, nama_obat, jam_obat = kunci.split("|")

            with st.container(border=True):
                st.write("Tanggal:", tanggal_riwayat)
                st.write("Nama obat:", nama_obat)
                st.write("Jam minum:", jam_obat)
                st.write("Status:", status)


if __name__ == "__main__":
    tampilkan_konfirmasi_dosis()
