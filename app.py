import base64
from html import escape
from pathlib import Path

import streamlit as st

from ikon_temani import HERO_ART, ikon as ikon_svg
from saklar_tema import tampilkan_saklar_tema
import database_temani as db
from halaman_dashboard import (notifikasi, halaman_pengingat, halaman_jadwal,
                          halaman_stok, halaman_kolaborasi, halaman_ringkasan)

from halaman_simulasi import halaman_simulasi


def gambar_svg(svg, kelas="", ukuran=None):
    """Menampilkan SVG sebagai gambar, bukan teks HTML mentah."""
    # Gambar SVG terpisah tidak mewarisi warna CSS dari halaman.
    warna = {
        "currentColor": "#2f7d46",
        "var(--v-ink)": "#193d30",
        "var(--v-accent)": "#256446",
        "var(--v-lime)": "#c9dda0",
        "var(--v-paper)": "#ffffff",
        "var(--v-line)": "#d4ded2",
        "var(--v-muted)": "#52665b",
    }
    for asal, pengganti in warna.items():
        svg = svg.replace(asal, pengganti)

    encoded = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    lebar = f'width="{ukuran}"' if ukuran else ""
    alt = "Ilustrasi jam pengingat obat" if kelas == "tm-hero-art" else ""

    return f"""
        <img src="data:image/svg+xml;base64,{encoded}"
             class="{kelas}" {lebar} alt="{alt}">
    """


def ikon(nama, ukuran=22):
    """Membaca ikon dari ikon_temani.py dan mengatur ukurannya."""
    try:
        svg = ikon_svg(nama)
    except KeyError:
        # Ikon check belum tersedia pada versi ikon_temani.py yang lama.
        svg = ikon_svg("logo")

    return gambar_svg(svg, ukuran=ukuran)


# =========================================================
# KONFIGURASI DASAR
# =========================================================
st.set_page_config(
    page_title="TEMANI",
    layout="wide"
)

BASE_DIR = Path(__file__).parent
CSS_FILE = BASE_DIR / "tampilan_dasar.css"
CSS_FULL = BASE_DIR / "tampilan_beranda.css"
HERO_IMAGE = BASE_DIR / "assets" / "hero-lansia.png"

MENU_ITEMS = [
    "Pengingat",
    "Jadwal Obat",
    "Obat & Stok",
    "Kolaborasi Keluarga",
    "Ringkasan",
    "Simulasi 30 Hari",
]


# =========================================================
# STATE
# =========================================================
def init_state():
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False

    if "user_name" not in st.session_state:
        st.session_state.user_name = ""

    if "user_role" not in st.session_state:
        st.session_state.user_role = ""

    if "menu" not in st.session_state:
        st.session_state.menu = "Pengingat"

    if "show_login_form" not in st.session_state:
        st.session_state.show_login_form = False


# =========================================================
# TAMPILAN / CSS
# =========================================================
def inject_css():
    # CSS asli tetap digunakan; aturan tambahan hanya untuk layout dan tema.
    st.html(CSS_FILE)
    st.html(CSS_FULL)


# =========================================================
# UTIL HERO BACKGROUND
# =========================================================
def gambar_background():
    """Membaca foto dari folder assets."""

    if not HERO_IMAGE.is_file():
        return ""

    encoded = base64.b64encode(
        HERO_IMAGE.read_bytes()
    ).decode("utf-8")

    return f"""
        <img
            class="tm-hero-bg"
            src="data:image/png;base64,{encoded}"
            alt=""
        >
    """

def section_title(judul, icon_name, deskripsi=""):

    st.html(
        f"""
        <div class="tm-section-title">
            {ikon(icon_name, 22)}
            <span>{escape(judul)}</span>
        </div>
        """
    )

    if deskripsi:
        st.caption(deskripsi)


# =========================================================
# AUTENTIKASI
# =========================================================
def login_user(nama, pin):
    akun = db.baca("SELECT * FROM anggota WHERE nama=?", (nama,))
    if akun and pin == "123456":
        st.session_state.logged_in = True
        st.session_state.user_name = nama
        st.session_state.user_role = akun[0]["peran"]
        st.session_state.menu = "Pengingat"
        st.session_state.show_login_form = False
        return True
    return False


def logout_user():
    st.session_state.logged_in = False
    st.session_state.user_name = ""
    st.session_state.user_role = ""
    st.session_state.menu = "Pengingat"
    st.session_state.show_login_form = False


# =========================================================
# NAVBAR PUBLIK
# =========================================================

def buka_login():
    """Menampilkan halaman Sign In setelah tombol ditekan."""
    st.session_state.show_login_form = True


def kembali_beranda():
    st.session_state.show_login_form = False


def render_public_nav():
    with st.container(key="temani_public_header"):
        kiri, kanan = st.columns([5, 1], vertical_alignment="center")

        with kiri:
            st.html(
                f"""
                <div class="tm-brand">
                    <div class="tm-brand-logo">{ikon("logo", 40)}</div>
                    <div class="tm-brand-text">
                        <div class="tm-brand-name">TEMANI</div>
                        <div class="tm-brand-tagline">
                            Temani rutinitas sehat keluarga
                        </div>
                    </div>
                </div>
                """
            )

        with kanan:
            if st.session_state.show_login_form:
                st.button("Kembali", key="kembali_home",
                          on_click=kembali_beranda)
            else:
                st.button("Sign In", type="primary", key="buka_signin",
                          on_click=buka_login)


def render_public_hero():

    background = gambar_background()

    jam = gambar_svg(
        HERO_ART,
        kelas="tm-hero-art"
    )

    st.html(
        f"""
        <section class="tm-hero">

            {background}

            <div class="tm-hero-overlay"></div>

            <div class="tm-hero-content">

                <div class="tm-hero-kicker">
                    PENGINGAT OBAT UNTUK LANSIA
                </div>

                <h1 class="tm-hero-title">
                    <span class="accent">TEMANI</span>
                    <br>
                    Obat teratur.
                    <br>
                    Hati lebih tenang.
                </h1>

                <p class="tm-hero-desc">
                    TEMANI membantu lansia dan keluarga
                    mengatur pengingat minum obat,
                    memantau persediaan, dan membagi
                    tugas perawatan.
                </p>

            </div>

            <div class="tm-hero-visual">
                {jam}
            </div>

        </section>
        """
    )


# =========================================================
# ABOUT WEBSITE — ditampilkan setelah hero
# =========================================================
FITUR_TEMANI = [
    ("jam", "Pengingat obat",
     "Pengingat terjadwal, konfirmasi konsumsi, dan tindak lanjut keluarga."),
    ("obat", "Jadwal obat",
     "Tambahkan nama obat, dosis, waktu minum, dan catatan."),
    ("stok", "Obat & stok",
     "Stok tercatat berkurang otomatis setelah konfirmasi konsumsi."),
    ("keluarga", "Kolaborasi keluarga",
     "Bagi tugas perawatan kepada anggota keluarga dan tandai progresnya."),
    ("komentar", "Komentar keluarga",
     "Bagikan catatan perawatan dan informasi kepada anggota keluarga."),
    ("ringkasan", "Ringkasan",
     "Lihat gambaran obat yang dipantau, anggota keluarga, dan tugas perawatan."),
    ("ringkasan", "Simulasi 30 hari",
     "Uji pola konfirmasi tiga pengguna fiktif dan lihat grafik hasil simulasi."),
]


def render_about():
    # Satu blok HTML utuh agar tidak muncul raw code.
    daftar_fitur = ""
    for nomor, (nama_ikon, judul, deskripsi) in enumerate(FITUR_TEMANI, 1):
        daftar_fitur += f"""
            <article class="tm-feature">
                <span class="tm-feature-number">{nomor:02d}</span>
                <div class="tm-feature-icon">{ikon(nama_ikon, 30)}</div>
                <div>
                    <h3>{judul}</h3>
                    <p>{deskripsi}</p>
                </div>
            </article>
        """

    st.html(
        f"""
        <section class="tm-about" id="tentang">
            <div class="tm-about-intro">
                <div>
                    <p class="tm-about-label">TENTANG WEBSITE</p>
                    <h2>Merawat bersama.<br>Lebih tenang setiap hari.</h2>
                </div>
                <div class="tm-about-copy">
                    <p>TEMANI adalah website pengingat obat yang membantu
                    lansia menjalani rutinitas konsumsi obat dan memudahkan
                    keluarga berkoordinasi dalam perawatan sehari-hari.</p>
                    <p>Jadwal, persediaan, tugas, dan catatan keluarga
                    tersedia dalam satu ruang yang mudah digunakan.</p>
                </div>
            </div>

            <div class="tm-about-features">
                <div>
                    <p class="tm-about-label">FITUR WEBSITE</p>
                    <h2>Satu ruang untuk<br>kebutuhan bersama.</h2>
                    <p class="tm-about-description">Tujuh bagian yang saling
                    melengkapi untuk mendukung rutinitas lansia dan keluarga.</p>
                </div>
                <div class="tm-feature-list">{daftar_fitur}</div>
            </div>

            <div class="tm-about-how">
                <h2>Cara menggunakan TEMANI</h2>
                <div class="tm-about-steps">
                    <div><span>01</span><h3>Masuk ke akun</h3>
                        <p>Pilih akun lansia atau anggota keluarga.</p></div>
                    <div><span>02</span><h3>Atur jadwal</h3>
                        <p>Masukkan obat dan jam sesuai instruksi resep.</p></div>
                    <div><span>03</span><h3>Pantau bersama</h3>
                        <p>Catat konsumsi, perbarui stok, dan bagi tugas.</p></div>
                </div>
            </div>

            <footer class="tm-about-footer">
                <strong>TEMANI</strong>
                <p>Proyek demonstrasi pendidikan. Gunakan data fiktif.
                Bukan pengganti saran tenaga kesehatan.</p>
            </footer>
        </section>
        """
    )


def render_login_form():

    section_title(
        "Sign In",
        "check",
        "Masuk menggunakan akun demo."
    )

    with st.form("form_login"):

        nama_opsi = [akun["nama"] for akun in db.baca("SELECT nama FROM anggota ORDER BY peran DESC, nama")]

        nama = st.selectbox("Pilih akun", nama_opsi)

        pin = st.text_input(
            "PIN demo",
            type="password",
            value="123456"
        )

        submit = st.form_submit_button(
            "Masuk",
            type="primary"
        )

        if submit:
            if login_user(nama, pin):
                st.success("Sign in berhasil.")
                st.rerun()
            else:
                st.error("Nama akun atau PIN salah.")

    st.caption("Akun demo menggunakan PIN: 123456")


# =========================================================
# NAVBAR DASHBOARD
# =========================================================
def render_app_nav():
    with st.container(key="temani_dashboard_header"):
        kiri, kanan = st.columns([5, 2])

        with kiri:
            st.html(
                f"""
                <div class="tm-appbar">
                    <div class="tm-brand">
                        <div class="tm-brand-logo">{ikon("logo", 30)}</div>
                        <div class="tm-brand-text">
                            <div class="tm-brand-name" style="font-size:1.7rem;">TEMANI</div>
                            <div class="tm-brand-tagline">Dashboard pengingat obat dan kolaborasi keluarga</div>
                        </div>
                    </div>
                </div>
                """
            )

        with kanan:
            st.html(
                f"""
                <div class="tm-user-box">
                    <div class="tm-user-name">{escape(st.session_state.user_name)}</div>
                    <div class="tm-user-role">{escape(st.session_state.user_role)}</div>
                </div>
                """
            )
            if st.button("Keluar", use_container_width=True):
                logout_user()
                st.rerun()

    st.write("")
    menu_cols = st.columns(len(MENU_ITEMS))
    for idx, item in enumerate(MENU_ITEMS):
        with menu_cols[idx]:
            aktif = st.session_state.menu == item
            if st.button(
                item,
                use_container_width=True,
                type="primary" if aktif else "secondary",
                key=f"menu_{item}"
            ):
                st.session_state.menu = item
                st.rerun()


# =========================================================
# HALAMAN PUBLIK
# =========================================================
def halaman_publik():
    render_public_nav()

    if st.session_state.show_login_form:
        with st.container(key="temani_login"):
            render_login_form()
    else:
        render_public_hero()
        render_about()


# =========================================================
# HALAMAN DASHBOARD
# =========================================================
def halaman_dashboard():
    render_app_nav()
    notifikasi()
    st.write("")

    if st.session_state.menu == "Pengingat":
        halaman_pengingat()
    elif st.session_state.menu == "Jadwal Obat":
        halaman_jadwal()
    elif st.session_state.menu == "Obat & Stok":
        halaman_stok()
    elif st.session_state.menu == "Kolaborasi Keluarga":
        halaman_kolaborasi()
    elif st.session_state.menu == "Ringkasan":
        halaman_ringkasan()
    elif st.session_state.menu == "Simulasi 30 Hari":
        halaman_simulasi()


# =========================================================
# MAIN
# =========================================================
try:
    db.inisialisasi()
except (ValueError, OSError) as error:
    st.error(f"Data lama tidak bisa dimigrasikan: {error}. File JSON tetap aman.")
    st.stop()

init_state()
inject_css()
tampilkan_saklar_tema()

if st.session_state.logged_in:
    halaman_dashboard()
else:
    halaman_publik()
