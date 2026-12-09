import streamlit as st
import json
from pathlib import Path
from datetime import datetime, date

# =========================
# KONFIGURASI DASAR
# =========================
st.set_page_config(
    page_title="TEMANI",
    layout="wide"
)

DATA_FILE = Path("data.json")


# =========================
# DATA
# =========================
def data_awal():
    return {
        "obat": [
            {
                "nama": "Paracetamol",
                "unit": 1,
                "satuan": "Tablet",
                "jam": "08:00",
                "stok": 20,
                "pengingat": True
            }
        ],
        "anggota_keluarga": ["Andi", "Sinta", "Rani"],
        "tugas_keluarga": [
            {
                "judul": "Cek stok Paracetamol",
                "anggota": "Andi",
                "status": "Belum selesai"
            }
        ],
        "komentar": [
            {
                "anggota": "Sinta",
                "isi": "Ibu sudah minum obat pagi ini.",
                "waktu": datetime.now().strftime("%d/%m/%Y %H:%M")
            }
        ],
        "log_pengingat": []
    }


def baca_data():
    if not DATA_FILE.exists():
        data = data_awal()
        DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return data

    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except:
        data = data_awal()
        DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return data


def simpan_data(data):
    DATA_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


if "data" not in st.session_state:
    st.session_state.data = baca_data()

if "menu" not in st.session_state:
    st.session_state.menu = "Beranda"

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False


# =========================
# IKON SVG KHUSUS (BUATAN SENDIRI)
# =========================
def icon_svg(nama, ukuran=20):
    ikon = {
        "logo": f"""
        <svg width="{ukuran}" height="{ukuran}" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M12 20C12 20 4 15.2 4 9.7C4 7 6 5 8.8 5C10.5 5 11.5 5.9 12 6.6C12.5 5.9 13.5 5 15.2 5C18 5 20 7 20 9.7C20 15.2 12 20 12 20Z" fill="currentColor"/>
            <rect x="8.5" y="10" width="7" height="4" rx="2" fill="white"/>
            <rect x="10" y="8.5" width="4" height="7" rx="2" fill="white"/>
        </svg>
        """,
        "jadwal": f"""
        <svg width="{ukuran}" height="{ukuran}" viewBox="0 0 24 24" fill="none">
            <rect x="4" y="5" width="16" height="15" rx="3" stroke="currentColor" stroke-width="2"/>
            <path d="M8 3V7M16 3V7M4 10H20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        """,
        "stok": f"""
        <svg width="{ukuran}" height="{ukuran}" viewBox="0 0 24 24" fill="none">
            <path d="M12 3L19 7V17L12 21L5 17V7L12 3Z" stroke="currentColor" stroke-width="2"/>
            <path d="M5 7L12 11L19 7M12 11V21" stroke="currentColor" stroke-width="2"/>
        </svg>
        """,
        "pengingat": f"""
        <svg width="{ukuran}" height="{ukuran}" viewBox="0 0 24 24" fill="none">
            <path d="M12 22C13.1 22 14 21.1 14 20H10C10 21.1 10.9 22 12 22Z" fill="currentColor"/>
            <path d="M18 16H6L8 13V10C8 7.8 9.8 6 12 6C14.2 6 16 7.8 16 10V13L18 16Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
            <path d="M12 3V5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        """,
        "keluarga": f"""
        <svg width="{ukuran}" height="{ukuran}" viewBox="0 0 24 24" fill="none">
            <circle cx="8" cy="9" r="3" stroke="currentColor" stroke-width="2"/>
            <circle cx="16" cy="9" r="3" stroke="currentColor" stroke-width="2"/>
            <path d="M4 19C4.5 16.8 6.2 15.5 8 15.5C9.8 15.5 11.5 16.8 12 19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <path d="M12 19C12.5 16.8 14.2 15.5 16 15.5C17.8 15.5 19.5 16.8 20 19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        """,
        "komentar": f"""
        <svg width="{ukuran}" height="{ukuran}" viewBox="0 0 24 24" fill="none">
            <path d="M5 6H19C20.1 6 21 6.9 21 8V14C21 15.1 20.1 16 19 16H11L7 19V16H5C3.9 16 3 15.1 3 14V8C3 6.9 3.9 6 5 6Z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
        </svg>
        """,
        "check": f"""
        <svg width="{ukuran}" height="{ukuran}" viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="2"/>
            <path d="M8 12.5L10.8 15L16 9.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        """
    }
    return ikon.get(nama, "")


# =========================
# CSS / TEMA
# =========================
def pasang_css():
    if st.session_state.dark_mode:
        bg = "#162018"
        surface = "#1f2a21"
        soft = "#27352b"
        text = "#edf3ee"
        subtext = "#b8c6bb"
        border = "#324034"
        accent = "#9fd28f"
        accent2 = "#7bb26c"
        hero = "#213524"
    else:
        bg = "#f5f7f2"
        surface = "#ffffff"
        soft = "#edf3ea"
        text = "#173d32"
        subtext = "#5f6f65"
        border = "#d9e3da"
        accent = "#84b96b"
        accent2 = "#2f7d46"
        hero = "#cfe6b1"

    st.markdown(
        f"""
        <style>
        .stApp {{
            background: {bg};
            color: {text};
        }}

        .block-container {{
            padding-top: 1rem;
            max-width: 1200px;
        }}

        h1, h2, h3, h4, h5, h6, p, label, div {{
            color: {text};
        }}

        .temani-nav {{
            background: {hero};
            border: 1px solid {border};
            border-radius: 28px;
            padding: 1rem 1.25rem;
            margin-bottom: 1rem;
            box-shadow: 0 10px 25px rgba(0,0,0,0.06);
        }}

        .temani-brand {{
            display:flex;
            align-items:center;
            gap:10px;
            font-size: 2rem;
            font-weight: 800;
        }}

        .temani-subbrand {{
            font-size: 0.9rem;
            color: {subtext};
            margin-top: 4px;
        }}

        .hero {{
            background: linear-gradient(135deg, {surface}, {soft});
            border: 1px solid {border};
            border-radius: 28px;
            padding: 2rem;
            margin-bottom: 1rem;
            box-shadow: 0 12px 30px rgba(0,0,0,0.05);
        }}

        .hero-badge {{
            display:inline-block;
            background:{soft};
            border:1px solid {border};
            color:{accent2};
            padding:8px 14px;
            border-radius:999px;
            font-weight:600;
            font-size:0.9rem;
            margin-bottom: 1rem;
        }}

        .hero-title {{
            font-size: 3.2rem;
            line-height: 1.1;
            font-weight: 800;
            margin-bottom: 1rem;
        }}

        .hero-desc {{
            color:{subtext};
            font-size:1.1rem;
            line-height:1.6;
            margin-bottom:1.25rem;
        }}

        .fitur-chip {{
            display:inline-flex;
            align-items:center;
            gap:8px;
            background:{surface};
            border:1px solid {border};
            color:{text};
            padding:10px 14px;
            border-radius:16px;
            margin:6px 8px 0 0;
            font-weight:600;
        }}

        .preview-card {{
            background:{surface};
            border:1px solid {border};
            border-radius:24px;
            padding:1.25rem;
            box-shadow: 0 12px 30px rgba(0,0,0,0.07);
        }}

        .mini-item {{
            background:{soft};
            border:1px solid {border};
            border-radius:18px;
            padding:14px;
            margin-top:12px;
        }}

        .section-title {{
            display:flex;
            align-items:center;
            gap:10px;
            font-size:1.5rem;
            font-weight:800;
            margin-bottom:0.5rem;
        }}

        .muted {{
            color:{subtext};
        }}

        .card-box {{
            background:{surface};
            border:1px solid {border};
            border-radius:22px;
            padding:1rem;
            box-shadow: 0 8px 20px rgba(0,0,0,0.04);
        }}

        .comment-box {{
            background:{soft};
            border:1px solid {border};
            border-radius:18px;
            padding:0.9rem 1rem;
            margin-bottom:0.6rem;
        }}

        .tag-selesai {{
            display:inline-block;
            background:#dff2df;
            color:#1d6a33;
            border-radius:999px;
            padding:4px 10px;
            font-size:0.85rem;
            font-weight:700;
        }}

        .tag-belum {{
            display:inline-block;
            background:#fff1d8;
            color:#9a6a00;
            border-radius:999px;
            padding:4px 10px;
            font-size:0.85rem;
            font-weight:700;
        }}

        .info-pill {{
            display:inline-block;
            background:{soft};
            border:1px solid {border};
            color:{text};
            border-radius:999px;
            padding:8px 12px;
            margin-right:8px;
            margin-bottom:8px;
        }}

        .lamp-note {{
            background:{surface};
            border:1px dashed {border};
            border-radius:18px;
            padding:12px 14px;
            color:{subtext};
            margin-bottom:1rem;
        }}

        /* Memperhalus widget streamlit */
        .stTextInput input,
        .stNumberInput input,
        .stSelectbox select,
        .stTimeInput input {{
            border-radius: 14px !important;
        }}

        /* Radio horizontal tampil seperti navbar */
        div[role="radiogroup"] {{
            gap: 0.4rem;
        }}

        div[role="radiogroup"] label {{
            background: {surface};
            border: 1px solid {border};
            padding: 0.55rem 1rem;
            border-radius: 14px;
        }}

        /* Tombol */
        .stButton > button {{
            border-radius: 14px;
            font-weight: 700;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )


# =========================
# UTIL
# =========================
def refresh_data():
    st.session_state.data = baca_data()


def simpan_session():
    simpan_data(st.session_state.data)


def header_section(title, icon_name, desc=None):
    st.markdown(
        f"""
        <div class="section-title">
            <span style="color:#2f7d46">{icon_svg(icon_name, 24)}</span>
            <span>{title}</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    if desc:
        st.markdown(f'<p class="muted">{desc}</p>', unsafe_allow_html=True)


# =========================
# NAVBAR ATAS
# =========================
def navbar():
    st.markdown(
        f"""
        <div class="temani-nav">
            <div class="temani-brand" style="color:#173d32;">
                <span style="color:#4f9a5e;">{icon_svg("logo", 36)}</span>
                <span>TEMANI</span>
            </div>
            <div class="temani-subbrand">Pengingat obat untuk lansia dan kolaborasi keluarga</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    nav = st.radio(
        "Navigasi",
        ["Beranda", "Jadwal Obat", "Obat & Stok", "Pengingat", "Kolaborasi Keluarga", "Ringkasan"],
        horizontal=True,
        label_visibility="collapsed",
        key="menu_radio"
    )
    st.session_state.menu = nav

    kiri, kanan = st.columns([5, 1.4])
    with kanan:
        if st.button("Ganti Tema", use_container_width=True):
            st.session_state.dark_mode = not st.session_state.dark_mode
            st.rerun()

    st.markdown(
        """
        <div class="lamp-note">
            <b>Catatan saklar lampu:</b> navbar sudah dipindahkan ke atas.
            Jika komponen saklar lampu fisika kamu sudah jadi, ukurannya bisa dibesarkan sekitar <b>15%–20%</b>.
        </div>
        """,
        unsafe_allow_html=True
    )


# =========================
# HERO BERANDA
# =========================
def halaman_beranda():
    kiri, kanan = st.columns([1.2, 0.95], gap="large")

    with kiri:
        st.markdown(
            """
            <div class="hero">
                <div class="hero-badge">PENGINGAT OBAT UNTUK LANSIA</div>
                <div class="hero-title">Obat teratur.<br>Hati lebih tenang.</div>
                <div class="hero-desc">
                    TEMANI membantu lansia dan keluarga mengelola jadwal minum obat,
                    memantau persediaan, membagi tugas perawatan, dan saling berinteraksi
                    langsung dalam satu website sederhana.
                </div>
                <div class="fitur-chip">Pengingat harian</div>
                <div class="fitur-chip">Kolaborasi keluarga</div>
                <div class="fitur-chip">Komentar antar anggota</div>
                <div class="fitur-chip">Stok obat lebih terpantau</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button("Mulai gunakan TEMANI", type="primary"):
            st.session_state.menu = "Pengingat"
            st.rerun()

    with kanan:
        st.markdown(
            f"""
            <div class="preview-card">
                <div style="font-size:1.1rem;font-weight:800;margin-bottom:10px;">Rutinitas Hari Ini</div>

                <div class="mini-item">
                    <div style="display:flex;align-items:center;gap:10px;font-weight:700;">
                        <span style="color:#2f7d46;">{icon_svg("pengingat", 22)}</span>
                        Waktunya minum obat
                    </div>
                    <div class="muted">Jadwal tersusun rapi dan mudah dipahami.</div>
                </div>

                <div class="mini-item">
                    <div style="display:flex;align-items:center;gap:10px;font-weight:700;">
                        <span style="color:#2f7d46;">{icon_svg("keluarga", 22)}</span>
                        Tugas keluarga terbagi
                    </div>
                    <div class="muted">Setiap anggota punya peran untuk merawat lansia.</div>
                </div>

                <div class="mini-item">
                    <div style="display:flex;align-items:center;gap:10px;font-weight:700;">
                        <span style="color:#2f7d46;">{icon_svg("komentar", 22)}</span>
                        Komentar keluarga
                    </div>
                    <div class="muted">Anggota keluarga bisa memberi update cepat.</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("### Fitur Utama")
    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown(
            f"""
            <div class="card-box">
                <div class="section-title">
                    <span style="color:#2f7d46;">{icon_svg("pengingat", 22)}</span>
                    <span>Pengingat</span>
                </div>
                <div class="muted">
                    Menampilkan jadwal minum obat harian dengan tombol konfirmasi
                    agar lansia dan keluarga bisa memantau konsumsi obat.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            f"""
            <div class="card-box">
                <div class="section-title">
                    <span style="color:#2f7d46;">{icon_svg("keluarga", 22)}</span>
                    <span>Kolaborasi Keluarga</span>
                </div>
                <div class="muted">
                    Anggota keluarga dapat berbagi tugas seperti cek stok,
                    mengingatkan jadwal, atau mendampingi kontrol.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            f"""
            <div class="card-box">
                <div class="section-title">
                    <span style="color:#2f7d46;">{icon_svg("komentar", 22)}</span>
                    <span>Live Comment Sederhana</span>
                </div>
                <div class="muted">
                    Komentar akan langsung tersimpan dan tampil di website setelah dikirim.
                    Cukup sederhana untuk demonstrasi.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )


# =========================
# JADWAL OBAT
# =========================
def halaman_jadwal_obat():
    header_section("Jadwal Obat", "jadwal", "Tambah jadwal obat untuk lansia.")

    with st.form("form_jadwal"):
        nama = st.text_input("Nama obat")
        unit = st.number_input("Jumlah unit per jadwal", min_value=1, value=1)
        satuan = st.selectbox("Satuan", ["Tablet", "Kapsul", "Sirup"])
        jam = st.time_input("Jam minum obat")
        stok = st.number_input("Stok awal", min_value=0, value=10)
        aktif = st.checkbox("Aktifkan sebagai pengingat", value=True)

        submit = st.form_submit_button("Simpan jadwal")

        if submit:
            if nama.strip():
                st.session_state.data["obat"].append(
                    {
                        "nama": nama.strip(),
                        "unit": int(unit),
                        "satuan": satuan,
                        "jam": jam.strftime("%H:%M"),
                        "stok": int(stok),
                        "pengingat": aktif
                    }
                )
                simpan_session()
                st.success("Jadwal obat berhasil ditambahkan.")
                st.rerun()
            else:
                st.warning("Nama obat belum diisi.")

    st.divider()
    st.subheader("Daftar Jadwal Obat")

    if not st.session_state.data["obat"]:
        st.info("Belum ada jadwal obat.")
    else:
        for i, obat in enumerate(st.session_state.data["obat"]):
            with st.container(border=True):
                st.markdown(f"**{obat['nama']}**")
                st.write(f"Jam: {obat['jam']}")
                st.write(f"Takaran: {obat['unit']} {obat['satuan']}")
                st.write(f"Stok: {obat['stok']}")
                st.write(f"Pengingat: {'Aktif' if obat['pengingat'] else 'Nonaktif'}")

                if st.button(f"Hapus {obat['nama']}", key=f"hapus_obat_{i}"):
                    del st.session_state.data["obat"][i]
                    simpan_session()
                    st.rerun()


# =========================
# OBAT & STOK
# =========================
def halaman_stok():
    header_section("Obat & Stok", "stok", "Pantau persediaan obat yang tersedia.")

    daftar_nama = [o["nama"] for o in st.session_state.data["obat"]]

    if not daftar_nama:
        st.info("Belum ada data obat. Tambahkan dulu di menu Jadwal Obat.")
        return

    pilih = st.selectbox("Pilih obat", daftar_nama)
    obat = next(o for o in st.session_state.data["obat"] if o["nama"] == pilih)

    st.markdown(
        f"""
        <div class="card-box">
            <div class="info-pill">Nama: {obat['nama']}</div>
            <div class="info-pill">Jadwal: {obat['jam']}</div>
            <div class="info-pill">Takaran: {obat['unit']} {obat['satuan']}</div>
            <div class="info-pill">Stok saat ini: {obat['stok']}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    stok_baru = st.number_input("Ubah stok", min_value=0, value=int(obat["stok"]))
    if st.button("Simpan perubahan stok"):
        obat["stok"] = int(stok_baru)
        simpan_session()
        st.success("Stok berhasil diperbarui.")
        st.rerun()


# =========================
# PENGINGAT
# =========================
def halaman_pengingat():
    header_section("Pengingat", "pengingat", "Halaman utama reminder obat harian.")

    obat_aktif = [o for o in st.session_state.data["obat"] if o["pengingat"]]

    if not obat_aktif:
        st.info("Belum ada pengingat aktif.")
        return

    hari_ini = date.today().strftime("%d/%m/%Y")
    st.caption(f"Hari ini: {hari_ini}")

    for i, obat in enumerate(obat_aktif):
        col1, col2 = st.columns([4, 2])
        with col1:
            with st.container(border=True):
                st.markdown(f"### {obat['nama']}")
                st.write(f"Jam minum: **{obat['jam']}**")
                st.write(f"Dosis: **{obat['unit']} {obat['satuan']}**")
                st.write(f"Stok tersedia: **{obat['stok']}**")

        with col2:
            st.write("")
            st.write("")
            if st.button("Sudah diminum", key=f"sudah_{i}", use_container_width=True):
                st.session_state.data["log_pengingat"].append(
                    {
                        "obat": obat["nama"],
                        "status": "Sudah diminum",
                        "tanggal": hari_ini,
                        "waktu": datetime.now().strftime("%H:%M")
                    }
                )
                simpan_session()
                st.success(f"{obat['nama']} ditandai sudah diminum.")
                st.rerun()

            if st.button("Lewat / belum", key=f"belum_{i}", use_container_width=True):
                st.session_state.data["log_pengingat"].append(
                    {
                        "obat": obat["nama"],
                        "status": "Belum diminum",
                        "tanggal": hari_ini,
                        "waktu": datetime.now().strftime("%H:%M")
                    }
                )
                simpan_session()
                st.warning(f"{obat['nama']} ditandai belum diminum.")
                st.rerun()

    st.divider()
    st.subheader("Riwayat Pengingat")
    for log in reversed(st.session_state.data["log_pengingat"][-10:]):
        st.write(f"- {log['tanggal']} {log['waktu']} | {log['obat']} | {log['status']}")


# =========================
# KOLABORASI KELUARGA
# =========================
def halaman_keluarga():
    header_section(
        "Kolaborasi Keluarga",
        "keluarga",
        "Pembagian tugas dan komentar antar anggota keluarga."
    )

    tab1, tab2 = st.tabs(["Anggota & Tugas", "Komentar Keluarga"])

    with tab1:
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("Tambah anggota keluarga")
            with st.form("form_anggota"):
                nama_anggota = st.text_input("Nama anggota")
                submit_anggota = st.form_submit_button("Tambah anggota")
                if submit_anggota:
                    if nama_anggota.strip():
                        st.session_state.data["anggota_keluarga"].append(nama_anggota.strip())
                        simpan_session()
                        st.success("Anggota keluarga ditambahkan.")
                        st.rerun()

            st.write("**Daftar anggota:**")
            for a in st.session_state.data["anggota_keluarga"]:
                st.write(f"- {a}")

        with c2:
            st.subheader("Tambah tugas keluarga")
            with st.form("form_tugas"):
                judul = st.text_input("Judul tugas")
                anggota = st.selectbox("Ditugaskan ke", st.session_state.data["anggota_keluarga"])
                submit_tugas = st.form_submit_button("Tambah tugas")
                if submit_tugas:
                    if judul.strip():
                        st.session_state.data["tugas_keluarga"].append(
                            {
                                "judul": judul.strip(),
                                "anggota": anggota,
                                "status": "Belum selesai"
                            }
                        )
                        simpan_session()
                        st.success("Tugas keluarga berhasil ditambahkan.")
                        st.rerun()

        st.divider()
        st.subheader("Daftar tugas keluarga")
        tugas = st.session_state.data["tugas_keluarga"]

        if not tugas:
            st.info("Belum ada tugas keluarga.")
        else:
            for i, t in enumerate(tugas):
                col1, col2 = st.columns([4, 1.2])
                with col1:
                    status_html = (
                        '<span class="tag-selesai">Selesai</span>'
                        if t["status"] == "Selesai"
                        else '<span class="tag-belum">Belum selesai</span>'
                    )
                    st.markdown(
                        f"""
                        <div class="card-box">
                            <b>{t['judul']}</b><br>
                            Penanggung jawab: {t['anggota']}<br>
                            {status_html}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                with col2:
                    if t["status"] != "Selesai":
                        if st.button("Tandai selesai", key=f"selesai_{i}", use_container_width=True):
                            st.session_state.data["tugas_keluarga"][i]["status"] = "Selesai"
                            simpan_session()
                            st.rerun()

    with tab2:
        st.info(
            "Live comment sederhana: komentar akan langsung tersimpan dan tampil setelah dikirim. "
            "Untuk demo, ini sudah cukup menunjukkan interaksi antar anggota keluarga."
        )

        with st.form("form_komentar"):
            anggota = st.selectbox("Nama anggota", st.session_state.data["anggota_keluarga"], key="pilih_anggota_komentar")
            isi = st.text_area("Tulis komentar")
            submit_komentar = st.form_submit_button("Kirim komentar")

            if submit_komentar:
                if isi.strip():
                    st.session_state.data["komentar"].append(
                        {
                            "anggota": anggota,
                            "isi": isi.strip(),
                            "waktu": datetime.now().strftime("%d/%m/%Y %H:%M")
                        }
                    )
                    simpan_session()
                    st.success("Komentar berhasil dikirim.")
                    st.rerun()

        st.subheader("Komentar terbaru")
        for k in reversed(st.session_state.data["komentar"][-20:]):
            st.markdown(
                f"""
                <div class="comment-box">
                    <b>{k['anggota']}</b> • <span class="muted">{k['waktu']}</span><br>
                    {k['isi']}
                </div>
                """,
                unsafe_allow_html=True
            )


# =========================
# RINGKASAN
# =========================
def halaman_ringkasan():
    header_section("Ringkasan", "check", "Gambaran cepat kondisi aplikasi TEMANI.")

    total_obat = len(st.session_state.data["obat"])
    total_anggota = len(st.session_state.data["anggota_keluarga"])
    total_tugas = len(st.session_state.data["tugas_keluarga"])
    tugas_selesai = len([t for t in st.session_state.data["tugas_keluarga"] if t["status"] == "Selesai"])

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jumlah obat", total_obat)
    c2.metric("Anggota keluarga", total_anggota)
    c3.metric("Total tugas", total_tugas)
    c4.metric("Tugas selesai", tugas_selesai)

    st.divider()

    st.subheader("Obat yang dipantau")
    for obat in st.session_state.data["obat"]:
        st.write(f"- {obat['nama']} | {obat['jam']} | stok {obat['stok']} | pengingat {'aktif' if obat['pengingat'] else 'nonaktif'}")


# =========================
# RENDER UTAMA
# =========================
pasang_css()
navbar()

if st.session_state.menu == "Beranda":
    halaman_beranda()
elif st.session_state.menu == "Jadwal Obat":
    halaman_jadwal_obat()
elif st.session_state.menu == "Obat & Stok":
    halaman_stok()
elif st.session_state.menu == "Pengingat":
    halaman_pengingat()
elif st.session_state.menu == "Kolaborasi Keluarga":
    halaman_keluarga()
elif st.session_state.menu == "Ringkasan":
    halaman_ringkasan()