from ringkasan import tampilkan_ringkasan   
import streamlit as st
from jadwal_obat import tampilkan_jadwal_obat
from stok_obat import tampilkan_stok_obat

st.set_page_config(
    page_title="Uji Integrasi TEMANI",
    page_icon="💚"
)

menu = st.sidebar.radio(
    "Menu",
    [
        "Jadwal Obat",
        "Obat & Stok",
        "Ringkasan Sebelum Kontrol"
    ]
)

if menu == "Jadwal Obat":
    tampilkan_jadwal_obat()

elif menu == "Obat & Stok":
    tampilkan_stok_obat()

elif menu == "Ringkasan Sebelum Kontrol":
    tampilkan_ringkasan()