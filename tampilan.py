"""Lapisan tampilan TEMANI. Tidak membaca atau menulis data obat."""
from pathlib import Path

import streamlit as st


CSS = Path(__file__).with_name("tampilan.css")
LOGO = '''<svg viewBox="0 0 40 40" width="40" height="40" fill="none" aria-hidden="true">
<path d="M20 33C16 30 5 23 5 14a8 8 0 0 1 15-4 8 8 0 0 1 15 4c0 9-11 16-15 19Z" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/>
<path d="M11 20h5l3-6 4 12 3-6h3" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'''


def pasang_tampilan():
    """Panggil sekali, setelah st.set_page_config()."""
    st.html("<style>" + CSS.read_text(encoding="utf-8") + "</style>")


def tampilkan_identitas():
    """Identitas sidebar, sebelum menu radio yang sudah ada."""
    with st.sidebar:
        st.html(f'''<div class="temani-brand">{LOGO}<div>
        <strong>TEMANI</strong><span>Rutinitas sehat keluarga</span>
        </div></div><div class="temani-menu-label">MENU UTAMA</div>''')


def tampilkan_beranda():
    """Opsional: pembuka tanpa autentikasi. CTA membuka aplikasi."""
    st.html(f'''<div class="temani-landing">
      <div class="temani-landing-brand">{LOGO}<span>TEMANI</span></div>
      <div class="temani-eyebrow">PENGINGAT OBAT UNTUK KELUARGA</div>
      <h1>Obat teratur.<br>Hati lebih tenang.</h1>
      <p>Atur jadwal minum obat, pantau persediaan, dan siapkan kebutuhan sebelum kontrol dalam satu tempat.</p>
    </div>''')
    st.button("Mulai gunakan TEMANI", type="primary", key="temani_masuk",
              on_click=masuk_aplikasi)
    st.html('''<div class="temani-feature-list">
       <div><span>01 / JADWAL</span><h3>Rutinitas yang jelas</h3><p>Catat nama obat, jumlah unit, dan jam minum.</p></div>
       <div><span>02 / PERSEDIAAN</span><h3>Stok lebih terpantau</h3><p>Catat persediaan yang tersedia.</p></div>
       <div><span>03 / KONTROL</span><h3>Siapkan kunjungan</h3><p>Lihat ringkasan persediaan sebelum kontrol.</p></div>
    </div><p class="temani-demo-note">Proyek edukasi dengan data simulasi, bukan rekomendasi medis.</p>''')


def masuk_aplikasi():
    st.session_state["temani_masuk_aplikasi"] = True
