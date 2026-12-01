import streamlit as st
from penyimpanan import baca_data, simpan_data
import streamlit as st


def tampilkan_jadwal_obat():

    st.title("TEMANI - Medicine Reminder")
    st.header("Jadwal Obat")
    st.caption("Gunakan data obat fiktif untuk simulasi.")

    if "daftar_obat" not in st.session_state:
        data = baca_data()
        st.session_state.daftar_obat = data["daftar_obat"]

    nama = st.text_input("Nama Obat")

    dosis = st.number_input(
        "Jumlah unit per jadwal",
        min_value=1,
        value=1,
        step=1
    )

    satuan = st.selectbox(
        "Satuan obat",
        ["Tablet", "Kapsul", "mL"]
    )

    jam = st.time_input("Jam Minum Obat")

    if st.button("Tambah Jadwal"):

        nama = nama.strip()
        jam_teks = jam.strftime("%H:%M")

        duplikat = False
        satuan_berbeda = False

        for obat in st.session_state.daftar_obat:

            if obat["nama"].lower() == nama.lower():

                if obat["jam"] == jam_teks:
                    duplikat = True

                if obat["satuan"] != satuan:
                    satuan_berbeda = True

        if not nama:
            st.warning("Nama obat harus diisi!")

        elif duplikat:
            st.warning("Jadwal obat tersebut sudah ada!")

        elif satuan_berbeda:
            st.warning("Gunakan satuan yang sama untuk obat yang sama!")

        else:

            obat = {
                "nama": nama.title(),
                "dosis": dosis,
                "satuan": satuan,
                "jam": jam_teks
            }

            st.session_state.daftar_obat.append(obat)
            data = baca_data()
            data["daftar_obat"] = st.session_state.daftar_obat
            simpan_data(data)

            st.success("Jadwal berhasil ditambahkan!")

    st.divider()
    st.subheader("Daftar Jadwal Obat")

    if not st.session_state.daftar_obat:
        st.info("Belum ada jadwal obat.")

    for i, obat in enumerate(st.session_state.daftar_obat):

        with st.container(border=True):

            st.subheader(obat["nama"])

            st.write(
                "Dosis:",
                obat["dosis"],
                obat["satuan"]
            )

            st.write("Jam minum:", obat["jam"])

            if st.button("Hapus jadwal", key=f"hapus-{i}"):
                st.session_state.daftar_obat.pop(i)

                data = baca_data()
                data["daftar_obat"] = st.session_state.daftar_obat
                simpan_data(data)

                st.rerun()


if __name__ == "__main__":
    tampilkan_jadwal_obat()