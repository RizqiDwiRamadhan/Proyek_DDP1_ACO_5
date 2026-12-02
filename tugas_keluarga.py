
import streamlit as st
from penyimpanan import baca_data, simpan_data


def tampilkan_tugas_keluarga():

    st.title("TEMANI - Medicine Reminder")
    st.header("Pembagian Tugas Keluarga")
    st.caption("Kelola pembagian tugas antaranggota keluarga.")

    data = baca_data()

    # ==========================
    # DAFTAR ANGGOTA KELUARGA
    # ==========================

    st.subheader("Daftar Anggota Keluarga")

    anggota = data.setdefault("anggota_keluarga", [])

    if not anggota:
        st.info("Belum ada anggota keluarga.")
    else:
        for orang in anggota:
            with st.container(border=True):
                st.subheader(orang["nama"])
                st.write("Hubungan:", orang["hubungan"])

    # ==========================
    # TAMBAH ANGGOTA KELUARGA
    # ==========================

    st.divider()
    st.subheader("Tambah Anggota Keluarga")

    nama = st.text_input("Nama Anggota")

    hubungan = st.selectbox(
        "Hubungan Keluarga",
        ["Ayah", "Ibu", "Anak", "Saudara", "Lainnya"]
    )

    if st.button("Tambah Anggota"):

        nama = nama.strip()

        if not nama:
            st.warning("Nama anggota harus diisi!")

        elif any(
            a["nama"].lower() == nama.lower()
            for a in anggota
        ):
            st.warning("Anggota tersebut sudah terdaftar!")

        else:
            anggota.append({
                "nama": nama,
                "hubungan": hubungan
            })

            simpan_data(data)
            st.success("Anggota keluarga berhasil ditambahkan!")
            st.rerun()

    # ==========================
    # BAGIKAN TUGAS KELUARGA
    # ==========================

    st.divider()
    st.subheader("Bagikan Tugas Keluarga")

    if not anggota:
        st.info("Tambahkan anggota keluarga terlebih dahulu.")

    else:
        daftar_nama = [orang["nama"] for orang in anggota]

        nama_tugas = st.text_input("Nama Tugas")

        penanggung_jawab = st.selectbox(
            "Pilih Anggota Keluarga",
            daftar_nama
        )

        if st.button("Bagikan Tugas"):

            nama_tugas = nama_tugas.strip()

            if not nama_tugas:
                st.warning("Nama tugas harus diisi!")

            else:
                tugas = data.setdefault("daftar_tugas", [])

                duplikat = any(
                    t["nama_tugas"].lower() == nama_tugas.lower()
                    and t["penanggung_jawab"] == penanggung_jawab
                    for t in tugas
                )

                if duplikat:
                    st.warning("Tugas tersebut sudah dibagikan!")

                else:
                    tugas.append({
                        "nama_tugas": nama_tugas,
                        "penanggung_jawab": penanggung_jawab,
                        "status": "Belum Selesai"
                    })

                    simpan_data(data)
                    st.success("Tugas berhasil dibagikan!")

    # ==========================
    # DAFTAR TUGAS KELUARGA
    # ==========================

    st.divider()
    st.subheader("Daftar Tugas Keluarga")

    daftar_tugas = data.get("daftar_tugas", [])
    
    if not daftar_tugas:
        st.info("Belum ada tugas yang dibagikan.")

    else:
        for tugas in daftar_tugas:
            with st.container(border=True):
                st.write("Nama tugas:", tugas["nama_tugas"])
                st.write("Penanggung jawab:", tugas["penanggung_jawab"])
                st.write("Status:", tugas["status"])


if __name__ == "__main__":
    tampilkan_tugas_keluarga()
