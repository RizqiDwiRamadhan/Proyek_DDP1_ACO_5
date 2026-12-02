
import streamlit as st

from jadwal_obat import tampilkan_jadwal_obat
from konfirmasi_dosis import tampilkan_konfirmasi_dosis
from tugas_keluarga import tampilkan_tugas_keluarga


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
        "Tugas Keluarga"
    ]
)

if menu == "Jadwal Obat":
    tampilkan_jadwal_obat()

elif menu == "Konfirmasi Dosis":
    tampilkan_konfirmasi_dosis()

elif menu == "Tugas Keluarga":
    tampilkan_tugas_keluarga()
