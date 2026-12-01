
import streamlit as st
from datetime import date, timedelta
from penyimpanan import baca_data, simpan_data


class StokObat:
    def __init__(self, nama, stok_awal, jadwal, tanggal_kontrol):
        self.nama = nama
        self.stok_awal = stok_awal
        self.jadwal = jadwal
        self.tanggal_kontrol = tanggal_kontrol

    def frekuensi_harian(self):
        return len(self.jadwal)

    def kebutuhan_harian(self):
        total = 0

        for obat in self.jadwal:
            total += obat["dosis"]

        return total

    def estimasi_hari(self):
        return self.stok_awal // self.kebutuhan_harian()

    def sisa_hari_kontrol(self):
        return (self.tanggal_kontrol - date.today()).days

    def kebutuhan_sampai_kontrol(self):
        hari = max(0, self.sisa_hari_kontrol())
        return hari * self.kebutuhan_harian()

    def kekurangan_stok(self):
        kekurangan = self.kebutuhan_sampai_kontrol() - self.stok_awal
        return max(0, kekurangan)

    def gap_alert(self):
        if self.sisa_hari_kontrol() < 0:
            return "Tanggal kontrol sudah lewat"

        elif self.kekurangan_stok() > 0:
            return "Stok diperkirakan tidak cukup"

        else:
            return "Stok diperkirakan cukup"


def ambil_jadwal_obat(nama):
    daftar_jadwal = []

    for obat in st.session_state.daftar_obat:
        if obat["nama"] == nama:
            daftar_jadwal.append(obat)

    return daftar_jadwal


def tampilkan_stok_obat():
    st.header("Obat & Stok")
    st.caption("Estimasi persediaan menggunakan data fiktif.")

    data = baca_data()

    if "daftar_obat" not in st.session_state:
        st.session_state.daftar_obat = data.get("daftar_obat", [])

    if not st.session_state.daftar_obat:
        st.warning("Tambahkan jadwal obat terlebih dahulu.")
        return

    daftar_nama = []

    for obat in st.session_state.daftar_obat:
        if obat["nama"] not in daftar_nama:
            daftar_nama.append(obat["nama"])

    nama = st.selectbox("Pilih obat", daftar_nama)

    jadwal = ambil_jadwal_obat(nama)
    satuan = jadwal[0]["satuan"]

    # Memastikan dosis dan satuan konsisten
    for item in jadwal:
        if item["satuan"] != satuan or item["dosis"] <= 0:
            st.error("Periksa kembali dosis dan satuan pada jadwal obat.")
            return

    st.subheader("Jadwal konsumsi")

    for obat in jadwal:
        st.write(
            obat["jam"],
            "-",
            obat["dosis"],
            obat["satuan"]
        )

    # Mengambil data persediaan dari JSON
    if "stok_obat" not in data:
        data["stok_obat"] = {}

    stok_tersimpan = data["stok_obat"].get(nama, {})

    stok_awal = st.number_input(
        "Jumlah stok saat ini",
        min_value=0,
        value=stok_tersimpan.get("stok_awal", 20),
        step=1,
        key=f"stok-{nama}"
    )

    tanggal_kontrol = st.date_input(
        "Tanggal kontrol",
        value=date.fromisoformat(
            stok_tersimpan.get(
                "tanggal_kontrol",
                str(date.today() + timedelta(days=7))
            )
        ),
        key=f"kontrol-{nama}"
    )

    # Menyimpan persediaan ke JSON
    if st.button("Simpan persediaan"):
        data["stok_obat"][nama] = {
            "stok_awal": stok_awal,
            "tanggal_kontrol": str(tanggal_kontrol)
        }

        simpan_data(data)
        st.success("Data persediaan berhasil disimpan.")

    # Membuat objek StokObat
    obat = StokObat(
        nama,
        stok_awal,
        jadwal,
        tanggal_kontrol
    )

    st.divider()
    st.subheader("Estimasi Persediaan")

    col1, col2 = st.columns(2)

    col1.metric(
        "Frekuensi harian",
        f"{obat.frekuensi_harian()} kali"
    )

    col2.metric(
        "Kebutuhan harian",
        f"{obat.kebutuhan_harian()} {satuan}"
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Estimasi stok bertahan",
        f"{obat.estimasi_hari()} hari"
    )

    col4.metric(
        "Sisa hari menuju kontrol",
        f"{obat.sisa_hari_kontrol()} hari"
    )

    st.write(
        "Kebutuhan sampai kontrol:",
        obat.kebutuhan_sampai_kontrol(),
        satuan
    )

    st.divider()
    st.subheader("Gap Alert")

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
        "Hasil merupakan estimasi simulasi, "
        "bukan rekomendasi pengobatan."
    )
