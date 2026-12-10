"""Halaman dashboard TEMANI. UI publik dan saklar tetap berada di app.py."""
import json
from datetime import date, datetime
from html import escape
from pathlib import Path

import streamlit as st
import database_temani as db


def keluarga():
    return st.session_state.user_role == "Keluarga"


def anggota():
    return [a["nama"] for a in db.baca("SELECT nama FROM anggota WHERE peran='Keluarga' ORDER BY nama")]


def status(k):
    if k["konfirmasi"]:
        return "Sudah diminum"
    if db.usia_jadwal(k) < 0:
        return "Terjadwal"
    if not k["aktif"]:
        return "Pengingat nonaktif — belum dikonfirmasi"
    if k["permintaan"]:
        return "Pengingat tambahan diminta"
    if db.usia_jadwal(k) >= db.JEDA:
        return "Perlu tindak lanjut — belum dikonfirmasi"
    return "Menunggu konfirmasi"


@st.fragment(run_every="3s")
def notifikasi():
    """Dipanggil di semua menu dashboard; tidak hanya di halaman Pengingat."""
    events = []
    nama = st.session_state.user_name
    for k in db.jadwal_hari_ini():
        usia = db.usia_jadwal(k)
        if not k["aktif"] or k["konfirmasi"] or usia < 0:
            continue
        # Notifikasi pertama untuk semua akun, kedua khusus penanggung jawab.
        if usia < db.JEDA:
            events.append({"key": f'{k["id"]}:{k["jatuh_tempo"]}:awal', "message": "Jadwal obat telah tiba. Buka TEMANI.", "sound": False})
            st.info(f'{k["nama"]} · {k["jam"]} — menunggu konfirmasi.')
        if usia >= db.JEDA and keluarga() and k["petugas"] == nama:
            events.append({"key": f'{k["id"]}:{k["jatuh_tempo"]}:lanjut', "message": "Jadwal obat belum dikonfirmasi. Periksa TEMANI.", "sound": False})
            st.warning(f'{k["nama"]} · {k["jam"]} — perlu tindak lanjut.')
        if not keluarga() and k["permintaan"]:
            umur = (db.sekarang() - datetime.fromisoformat(k["permintaan"])).total_seconds()
            if umur <= 120:
                events.append({"key": f'{k["id"]}:{k["jatuh_tempo"]}:alarm', "message": "Keluarga meminta pengingat tambahan. Periksa jadwal obat.", "sound": True})
                st.warning(f'Pengingat dari {k["pengirim"]}: periksa jadwal {k["nama"]}.')
    data = {"mode": "demo" if db.DEMO else "normal", "user": nama,
            "role": st.session_state.user_role, "events": events}
    # Jangan memasukkan teks pengguna sebagai HTML/JS mentah.
    payload = json.dumps(data).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    js = (Path(__file__).parent / "assets" / "notifikasi_obat.js").read_text(encoding="utf-8")
    js = js.replace("__DATA_TEMANI__", payload)
    st.html(f'''<div id="temani-notifikasi-v5">
        <button type="button" data-izin style="padding:8px 14px;cursor:pointer">Aktifkan notifikasi dan suara</button>
        <button type="button" data-stop hidden style="padding:8px 14px;cursor:pointer">Matikan bunyi</button>
        <small data-status style="display:block;margin-top:5px"></small>
        </div><script>{js}\n// {db.sekarang().isoformat()}\n</script>''', unsafe_allow_javascript=True)


@st.fragment(run_every="3s")
def halaman_pengingat():
    st.subheader("Pengingat")
    st.caption("Konfirmasi hanya setelah obat benar-benar diminum. Belum dikonfirmasi tidak berarti belum diminum.")
    if db.DEMO:
        st.info("Mode demo terpisah: 15 detik mewakili 15 menit. Data fiktif.")
        if keluarga() and st.button("Buat jadwal demo sekarang"):
            db.jadwal_demo()
            st.rerun()
    jadwal = db.jadwal_hari_ini()
    if not jadwal:
        st.info("Belum ada jadwal hari ini.")
    for k in jadwal:
        with st.container(border=True):
            st.subheader(k["nama"])
            st.write(f'Jadwal {k["jam"]} · {k["unit"]} {k["satuan"]}')
            st.write(f'Penanggung jawab: {k["petugas"]}')
            st.write(f'Stok tercatat: {k["stok"]} {k["satuan"]}')
            if k["konfirmasi"]:
                st.success(status(k))
            else:
                st.write(status(k))
            if not keluarga():
                if st.button("Sudah diminum", key=f'konfirmasi_{k["id"]}', type="primary",
                             disabled=bool(k["konfirmasi"]) or db.usia_jadwal(k) < 0):
                    db.konfirmasi(k["id"])
                    st.rerun()
            elif k["petugas"] == st.session_state.user_name:
                boleh = k["aktif"] and not k["konfirmasi"] and not k["permintaan"] and db.usia_jadwal(k) >= db.JEDA
                if st.button("Bunyikan Pengingat Lansia", key=f'alarm_{k["id"]}', disabled=not boleh):
                    db.minta_alarm(k["id"], st.session_state.user_name)
                    st.rerun()
                if k["permintaan"] and not k["konfirmasi"]:
                    st.caption("Permintaan tercatat; bunyi pada perangkat belum tentu berhasil.")
    st.divider()
    st.subheader("Riwayat konsumsi obat")
    for k in db.baca("SELECT * FROM konsumsi WHERE konfirmasi IS NOT NULL ORDER BY id DESC LIMIT 30"):
        st.write(f'{k["tanggal"]} | {k["jam"]} | {k["nama"]} | Sudah diminum')
        if k["lama"]:
            st.caption("Catatan migrasi V4 atau stok telah disesuaikan manual; tidak dikurangi ulang.")
        else:
            st.caption(f'Stok dikurangi {k["potong"]} {k["satuan"]}.')
        if k["selisih"]:
            st.warning("Stok tercatat tidak cukup saat konfirmasi. Periksa persediaan fisik.")
        if not keluarga() and not k["lama"] and k["tanggal"] == db.sekarang().date().isoformat():
            if st.button("Koreksi konfirmasi", key=f'koreksi_{k["id"]}', help="Batalkan catatan yang salah, bukan instruksi mengulang dosis."):
                db.koreksi(k["id"])
                st.rerun()


def halaman_jadwal():
    st.subheader("Jadwal Obat")
    st.caption("Data fiktif untuk demo. Masukkan jadwal sesuai resep, bukan saran dari aplikasi.")
    if keluarga():
        with st.form("jadwal_v5"):
            nama = st.text_input("Nama obat")
            unit = st.number_input("Jumlah unit per jadwal", min_value=1, value=1)
            satuan = st.selectbox("Satuan", ["tablet", "kapsul", "mL"])
            jam = st.text_input("Jam konsumsi (HH:MM, pisahkan dengan koma)", "08:00, 20:00")
            stok = st.number_input("Stok awal", min_value=0, value=10)
            catatan = st.text_input("Catatan resep")
            petugas = st.selectbox("Penanggung jawab pengingat", anggota())
            kontrol = st.date_input("Tanggal kontrol (opsional)", value=None)
            st.caption("Untuk obat yang sudah terdaftar, jam baru ditambahkan tanpa mengubah stok dan pengaturan lama.")
            aktif = st.checkbox("Aktifkan pengingat", value=True)
            if st.form_submit_button("Simpan jadwal", type="primary"):
                try:
                    jam_list = sorted({datetime.strptime(j.strip(), "%H:%M").strftime("%H:%M") for j in jam.split(",")})
                    if not nama.strip():
                        raise ValueError()
                except ValueError:
                    st.error("Isi nama dan jam yang valid, misalnya 08:00, 20:00.")
                else:
                    try:
                        db.simpan_jadwal_obat(nama, unit, satuan, jam_list, stok,
                                             catatan, aktif, petugas, kontrol)
                    except ValueError as error:
                        st.warning(str(error))
                    else:
                        db.buat_jadwal()
                        st.rerun()
    else:
        st.caption("Pengaturan jadwal dikelola melalui akun keluarga.")
    for o in db.daftar_obat():
        with st.container(border=True):
            st.subheader(o["nama"])
            st.write(f'{o["unit"]} {o["satuan"]} · {", ".join(json.loads(o["jam"])) or "Jadwal demo"}')
            st.write(f'Stok: {o["stok"]} · {o["catatan"] or "Tanpa catatan"}')
            st.write(f'Penanggung jawab: {o["petugas"]}')
            st.write("Pengingat aktif" if o["aktif"] else "Pengingat nonaktif")
            if keluarga():
                if st.button("Nonaktifkan pengingat" if o["aktif"] else "Aktifkan pengingat", key=f'aktif_{o["id"]}'):
                    db.ubah("UPDATE obat SET aktif=1-aktif WHERE id=?", (o["id"],))
                    st.rerun()
                if st.button("Arsipkan obat", key=f'arsip_{o["id"]}'):
                    db.ubah("UPDATE obat SET arsip=1, aktif=0 WHERE id=?", (o["id"],))
                    st.rerun()


def halaman_stok():
    st.subheader("Obat & Stok")
    obat = db.daftar_obat()
    if not obat:
        st.info("Belum ada obat.")
        return
    pilihan = st.selectbox("Pilih obat", obat, format_func=lambda o: f'{o["nama"]} (#{o["id"]})')
    st.metric("Stok tercatat", f'{pilihan["stok"]} {pilihan["satuan"]}')
    st.caption("Stok berkurang sekali setelah konfirmasi konsumsi. Periksa dengan jumlah fisik secara berkala.")
    if keluarga():
        with st.form(f'stok_{pilihan["id"]}'):
            stok = st.number_input("Jumlah stok fisik", min_value=0, value=pilihan["stok"])
            kontrol = st.date_input("Tanggal kontrol", value=date.fromisoformat(pilihan["kontrol"]) if pilihan["kontrol"] else None)
            if st.form_submit_button("Simpan persediaan", type="primary"):
                # Koreksi riwayat lama setelah reset stok harus dilakukan manual.
                with db.koneksi(True) as conn:
                    conn.execute("UPDATE obat SET stok=?,kontrol=? WHERE id=?", (int(stok), kontrol.isoformat() if kontrol else None, pilihan["id"]))
                    conn.execute("UPDATE konsumsi SET lama=1 WHERE obat_id=? AND konfirmasi IS NOT NULL", (pilihan["id"],))
                st.rerun()


@st.fragment(run_every="3s")
def daftar_tugas():
    st.subheader("Pemantauan jadwal otomatis")
    for k in db.jadwal_hari_ini():
        if k["aktif"] or k["konfirmasi"]:
            st.write(f'{k["jam"]} · {k["nama"]} · {k["petugas"]} — {status(k)}')
    st.subheader("Tugas keluarga")
    for t in db.baca("SELECT * FROM tugas ORDER BY id DESC"):
        with st.container(border=True):
            st.write(t["judul"])
            st.caption(f'{t["anggota"]} · {t["status"]} · {t["tenggat"] or "Tanpa tenggat"}')
            if keluarga() and t["anggota"] == st.session_state.user_name and t["status"] != "Selesai":
                if st.button("Tandai selesai", key=f'tugas_{t["id"]}'):
                    db.ubah("UPDATE tugas SET status='Selesai' WHERE id=?", (t["id"],))
                    st.rerun()


@st.fragment(run_every="3s")
def komentar_terbaru():
    for c in db.baca("SELECT * FROM komentar ORDER BY id DESC LIMIT 30"):
        with st.container(border=True):
            st.text(c["anggota"] + " · " + c["waktu"])
            st.text(c["isi"])


def halaman_kolaborasi():
    st.subheader("Kolaborasi Keluarga")
    tab1, tab2 = st.tabs(["Tugas Keluarga", "Komentar Keluarga"])
    with tab1:
        st.subheader("Daftar anggota keluarga")
        for orang in db.baca("SELECT nama, hubungan FROM anggota WHERE peran='Keluarga' ORDER BY nama"):
            st.write(f'{orang["nama"]} — {orang["hubungan"] or "Hubungan belum diisi"}')
        if keluarga():
            with st.form("anggota_v5"):
                nama = st.text_input("Nama anggota baru")
                hubungan = st.selectbox("Hubungan keluarga", ["Ayah", "Ibu", "Anak", "Saudara", "Lainnya"])
                if st.form_submit_button("Tambah anggota"):
                    try:
                        db.tambah_anggota(nama, hubungan)
                    except ValueError as error:
                        st.warning(str(error))
                    else:
                        st.rerun()
            with st.form("tugas_v5"):
                judul = st.text_input("Judul tugas")
                petugas = st.selectbox("Ditugaskan ke", anggota())
                tenggat = st.date_input("Tenggat", value=None)
                if st.form_submit_button("Tambah tugas"):
                    try:
                        db.tambah_tugas(judul, petugas, tenggat)
                    except ValueError as error:
                        st.warning(str(error))
                    else:
                        st.rerun()
            obat = db.daftar_obat()
            if obat:
                with st.form("petugas_v5"):
                    o = st.selectbox("Obat yang dipantau", obat, format_func=lambda o: f'{o["nama"]} (#{o["id"]})')
                    petugas = st.selectbox("Penanggung jawab baru", anggota())
                    if st.form_submit_button("Simpan penanggung jawab"):
                        with db.koneksi(True) as conn:
                            conn.execute("UPDATE obat SET petugas=? WHERE id=?", (petugas, o["id"]))
                            conn.execute("UPDATE konsumsi SET petugas=? WHERE obat_id=? AND konfirmasi IS NULL AND permintaan IS NULL", (petugas, o["id"]))
                        st.rerun()
        daftar_tugas()
    with tab2:
        if keluarga():
            with st.form("komentar_v5", clear_on_submit=True):
                isi = st.text_area("Tulis komentar")
                if st.form_submit_button("Kirim komentar") and isi.strip():
                    db.ubah("INSERT INTO komentar(anggota,isi,waktu) VALUES(?,?,?)", (st.session_state.user_name, isi.strip(), db.sekarang().strftime("%d/%m/%Y %H:%M")))
                    st.rerun()
        komentar_terbaru()


@st.fragment(run_every="3s")
def halaman_ringkasan():
    st.subheader("Ringkasan sebelum kontrol")
    jadwal = db.jadwal_hari_ini()
    jatuh = [k for k in jadwal if db.usia_jadwal(k) >= 0]
    st.metric("Konfirmasi jadwal yang telah tiba hari ini", f'{sum(bool(k["konfirmasi"]) for k in jatuh)}/{len(jatuh)}')
    for o in db.daftar_obat():
        with st.container(border=True):
            st.subheader(o["nama"])
            harian = len(json.loads(o["jam"])) * o["unit"]
            st.write(f'Stok tercatat: {o["stok"]} {o["satuan"]}')
            if harian:
                hari = o["stok"] // harian
                st.write(f'Estimasi persediaan: {hari} hari penuh berdasarkan jadwal tercatat.')
                if hari <= 3:
                    st.warning("Persediaan tercatat menipis. Periksa stok fisik dan rencana isi ulang.")
                if o["kontrol"]:
                    sisa = (date.fromisoformat(o["kontrol"]) - db.sekarang().date()).days
                    st.write(f'Tanggal kontrol: {o["kontrol"]}')
                    if sisa >= 0 and o["stok"] <= sisa * harian:
                        st.warning("Stok mungkin tidak cukup sampai kontrol.")
            st.caption("Estimasi administratif, bukan rekomendasi medis.")
