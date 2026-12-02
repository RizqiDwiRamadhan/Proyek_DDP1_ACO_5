
import streamlit as st
from datetime import date
from penyimpanan import baca_data
from stok_obat import StokObat


def tampilkan_ringkasan():
    st.header("Ringkasan Sebelum Kontrol")
    st.caption("Ringkasan persediaan seluruh obat.")

    data = baca_data()

    daftar_obat = data.get("daftar_obat", [])
    stok_obat = data.get("stok_obat", {})

    if not daftar_obat:
        st.warning("Belum ada jadwal obat.")
        return

    daftar_nama = []

    for obat in daftar_obat:
        if obat["nama"] not in daftar_nama:
            daftar_nama.append(obat["nama"])

    for nama in daftar_nama:

        with st.container(border=True):
            st.subheader(nama)

            if nama not in stok_obat:
                st.info("Data persediaan belum disimpan.")
                continue

            jadwal = []

            for item in daftar_obat:
                if item["nama"] == nama:
                    jadwal.append(item)

            satuan = jadwal[0]["satuan"]

            valid = True

            for item in jadwal:
                if item["satuan"] != satuan or item["dosis"] <= 0:
                    valid = False

            if not valid:
                st.error("Periksa dosis dan satuan obat.")
                continue

            persediaan = stok_obat[nama]

            obat = StokObat(
                nama,
                persediaan["stok_awal"],
                jadwal,
                date.fromisoformat(
                    persediaan["tanggal_kontrol"]
                )
            )

            st.write("Jadwal konsumsi:")

            for item in jadwal:
                st.write(
                    item["jam"],
                    "-",
                    item["dosis"],
                    item["satuan"]
                )

            st.write(
                "Tanggal kontrol:",
                obat.tanggal_kontrol
            )

            col1, col2 = st.columns(2)

            col1.metric(
                "Stok saat ini",
                f"{obat.stok_awal} {satuan}"
            )

            col2.metric(
                "Kebutuhan harian",
                f"{obat.kebutuhan_harian()} {satuan}"
            )

            col3, col4 = st.columns(2)

            col3.metric(
                "Estimasi bertahan",
                f"{obat.estimasi_hari()} hari"
            )

            col4.metric(
                "Sisa hari kontrol",
                f"{obat.sisa_hari_kontrol()} hari"
            )

            if obat.sisa_hari_kontrol() < 0:
                st.info(obat.gap_alert())

            elif obat.kekurangan_stok() > 0:
                st.warning(obat.gap_alert())

                st.write(
                    "Perkiraan kekurangan:",
                    obat.kekurangan_stok(),
                    satuan
                )

            else:
                st.success(obat.gap_alert())

    st.caption(
        "Ringkasan berdasarkan data fiktif "
        "dan bukan rekomendasi medis."
    )
