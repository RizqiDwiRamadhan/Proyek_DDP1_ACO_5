"""Tampilan TEMANI: ikon, gambar hero, CSS, dan saklar tema."""
import base64
from html import escape
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).parent / "assets"
HERO_IMAGE = ASSETS / "hero-lansia.png"


def inject_css():
    st.html(ASSETS / "gaya_temani.css")


ICON = {
    "logo": """
        <path d="M12 20 4.8 13a5 5 0 0 1 7.2-7 5 5 0 0 1 7.2 7Z"/>
        <path d="M8 12h2l1-2 2 4 1-2h2"/>
    """,

    "jam": """
        <circle cx="12" cy="12" r="8"/>
        <path d="M12 7v5l3 2"/>
        <path d="M7 3L5 5"/>
        <path d="M17 3l2 2"/>
        <path d="M8 20l-1.5 2"/>
        <path d="M16 20l1.5 2"/>
    """,

    "obat": """
        <path d="M9 5.5a2.5 2.5 0 0 1 3.5 0l4 4a2.5 2.5 0 0 1 0 3.5l-2 2a2.5 2.5 0 0 1-3.5 0l-4-4a2.5 2.5 0 0 1 0-3.5z"/>
        <path d="M9 15l6-6"/>
    """,

    "stok": """
        <path d="M12 3l7 4v10l-7 4-7-4V7z"/>
        <path d="M5 7l7 4 7-4"/>
        <path d="M12 11v10"/>
    """,

    "keluarga": """
        <circle cx="8" cy="9" r="2.5"/>
        <circle cx="16" cy="9" r="2.5"/>
        <path d="M3.5 18c.8-2.6 2.7-4 4.5-4s3.7 1.4 4.5 4"/>
        <path d="M11.5 18c.8-2.6 2.7-4 4.5-4s3.7 1.4 4.5 4"/>
    """,

    "komentar": """
        <path d="M5 6h14a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2h-7l-4 3v-3H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2z"/>
    """,

    "ringkasan": """
        <rect x="5" y="5" width="14" height="14" rx="2"/>
        <path d="M9 10h6"/>
        <path d="M9 14h6"/>
        <path d="M9 18h4"/>
    """,

    "check": """
        <circle cx="12" cy="12" r="9"/>
        <path d="M8 12.5l2.4 2.4L16 9.5"/>
    """,

    "logout": """
        <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
        <path d="M16 17l5-5-5-5"/>
        <path d="M21 12H9"/>
    """
}


def ikon_svg(nama: str, ukuran: int = 20, kelas: str = "") -> str:
    """
    Menghasilkan string SVG berdasarkan nama ikon.
    """
    isi = ICON.get(nama, ICON["logo"])
    return f"""
    <svg
        class="{kelas}"
        aria-hidden="true"
        viewBox="0 0 24 24"
        width="{ukuran}"
        height="{ukuran}"
        fill="none"
        stroke="currentColor"
        stroke-width="1.8"
        stroke-linecap="round"
        stroke-linejoin="round"
        xmlns="http://www.w3.org/2000/svg"
    >
        {isi}
    </svg>
    """


HERO_ART = """
<svg
    class="tm-hero-art"
    viewBox="0 0 520 520"
    role="img"
    aria-label="Ilustrasi jam alarm pengingat obat"
    xmlns="http://www.w3.org/2000/svg"
>
    <defs>
        <linearGradient id="clockBody" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#ffd94d"/>
            <stop offset="100%" stop-color="#f0b400"/>
        </linearGradient>

        <linearGradient id="clockFace" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#ffffff"/>
            <stop offset="100%" stop-color="#f4f4f4"/>
        </linearGradient>
    </defs>

    <!-- bayangan -->
    <ellipse cx="260" cy="452" rx="138" ry="24" fill="rgba(0,0,0,0.12)"/>

    <!-- lonceng kiri -->
    <path
        d="M145 120 C120 60, 180 30, 220 85 L190 145 Z"
        fill="url(#clockBody)"
        stroke="#303030"
        stroke-width="6"
    />

    <!-- lonceng kanan -->
    <path
        d="M375 120 C400 60, 340 30, 300 85 L330 145 Z"
        fill="url(#clockBody)"
        stroke="#303030"
        stroke-width="6"
    />

    <!-- pegangan atas -->
    <rect
        x="240"
        y="58"
        width="40"
        height="32"
        rx="12"
        fill="#f3f3f3"
        stroke="#303030"
        stroke-width="6"
    />
    <line
        x1="260"
        y1="90"
        x2="260"
        y2="118"
        stroke="#303030"
        stroke-width="6"
        stroke-linecap="round"
    />

    <!-- kaki -->
    <line
        x1="185"
        y1="395"
        x2="155"
        y2="438"
        stroke="#d6a100"
        stroke-width="16"
        stroke-linecap="round"
    />
    <line
        x1="335"
        y1="395"
        x2="365"
        y2="438"
        stroke="#d6a100"
        stroke-width="16"
        stroke-linecap="round"
    />

    <!-- body utama -->
    <circle
        cx="260"
        cy="260"
        r="170"
        fill="url(#clockBody)"
        stroke="#303030"
        stroke-width="8"
    />

    <!-- muka jam -->
    <circle
        cx="260"
        cy="260"
        r="128"
        fill="url(#clockFace)"
        stroke="#303030"
        stroke-width="6"
    />

    <!-- titik penanda jam -->
    <circle cx="260" cy="148" r="8" fill="#4a4a4a"/>
    <circle cx="339" cy="180" r="8" fill="#4a4a4a"/>
    <circle cx="372" cy="260" r="8" fill="#4a4a4a"/>
    <circle cx="339" cy="340" r="8" fill="#4a4a4a"/>
    <circle cx="260" cy="372" r="8" fill="#4a4a4a"/>
    <circle cx="180" cy="340" r="8" fill="#4a4a4a"/>
    <circle cx="148" cy="260" r="8" fill="#4a4a4a"/>
    <circle cx="180" cy="180" r="8" fill="#4a4a4a"/>

    <!-- jarum -->
    <line
        x1="260"
        y1="260"
        x2="260"
        y2="182"
        stroke="#4a4a4a"
        stroke-width="18"
        stroke-linecap="round"
    />
    <line
        x1="260"
        y1="260"
        x2="322"
        y2="260"
        stroke="#4a4a4a"
        stroke-width="18"
        stroke-linecap="round"
    />

    <!-- pusat jarum -->
    <circle cx="260" cy="260" r="22" fill="#4a4a4a"/>

    <!-- aksen medis -->
    <rect x="244" y="112" width="32" height="10" rx="5" fill="#2f7d46" opacity="0.95"/>
    <rect x="255" y="101" width="10" height="32" rx="5" fill="#2f7d46" opacity="0.95"/>
</svg>
"""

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
    """Mengubah SVG menjadi gambar yang aman ditampilkan."""
    return gambar_svg(ikon_svg(nama), ukuran=ukuran)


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


file_js = ASSETS / "saklar_tema.js"
saklar = st.components.v2.component(
    "temani_saklar_fullscreen",
    html='<p id="temani-theme-mount" role="status">Memuat saklar tema...</p>',
    js=file_js.read_text(encoding="utf-8"),
    isolate_styles=False,
)

def tampilkan_saklar_tema():
    saklar(key="temani_saklar")
