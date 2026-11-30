
import streamlit as st

def tampilkan_jadwal_obat():

    st.title("TEMANI - Medicine Reminder")
    st.header("Jadwal Obat")

    # Menyimpan daftar obat
    if "daftar_obat" not in st.session_state:
        st.session_state.daftar_obat = []

    # Input obat
    nama = st.text_input("Nama Obat")
    dosis = st.text_input("Dosis")
    jam = st.time_input("Jam Minum Obat")

    # Menambahkan obat
    if st.button("Tambah Jadwal"):

        if nama and dosis:

            obat = {
                "nama": nama,
                "dosis": dosis,
                "jam": jam.strftime("%H:%M")
            }

            st.session_state.daftar_obat.append(obat)

            st.success("Jadwal berhasil ditambahkan!")

        else:
            st.warning("Nama obat dan dosis harus diisi!")

    # Menampilkan daftar obat
    st.subheader("Daftar Jadwal Obat")

    for obat in st.session_state.daftar_obat:
        st.write(
            obat["nama"],
            "-",
            obat["dosis"],
            "-",
            obat["jam"]
        )


if __name__ == "__main__":
    tampilkan_jadwal_obat()

