from pathlib import Path
import streamlit as st

# Komponen V2: JavaScript dimuat sebagai modul, bukan melalui st.html().
file_js = Path(__file__).with_name("saklar_tema.js")
saklar = st.components.v2.component(
    "temani_saklar_fullscreen",
    html='<p id="temani-theme-mount" role="status">Memuat saklar tema...</p>',
    js=file_js.read_text(encoding="utf-8"),
    isolate_styles=False,
)

def tampilkan_saklar_tema():
    saklar(key="temani_saklar")
