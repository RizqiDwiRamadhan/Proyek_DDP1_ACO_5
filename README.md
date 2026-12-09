# TEMANI — Smart Medication & Family Care Companion

TEMANI adalah prototipe pengingat obat untuk lansia dan koordinasi perawatan keluarga, dibuat untuk demonstrasi Dasar-Dasar Pemrograman. Gunakan data fiktif; bukan sistem medis produksi.

## Menjalankan aplikasi

Python dengan Streamlit 1.67 (versi yang digunakan pada pengembangan V5), atau versi kompatibel yang lebih baru dalam seri 1.x.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py --server.port 8503
```

Mode demonstrasi: jeda 15 detik menggantikan 15 menit, database latihan terpisah.

```powershell
$env:TEMANI_DEMO = "1"
python -m streamlit run app.py --server.port 8503
```

Kembali ke mode normal setelah menghentikan server:

```powershell
Remove-Item Env:TEMANI_DEMO -ErrorAction SilentlyContinue
```

Gunakan Chrome biasa untuk Ibu Ratna (Lansia) dan Edge biasa untuk Andi (Keluarga). PIN demo: 123456. Aktifkan notifikasi di kedua browser dan suara pada akun lansia. Keluarga membuat jadwal demo, menerima pengingat lanjutan, lalu dapat meminta pengingat suara. Lansia mengonfirmasi setelah benar-benar mengonsumsi obat fiktif dalam skenario demo.

## Fitur aktif

- Jadwal obat: penambahan jam untuk obat yang sama, validasi duplikat dan satuan. Dosis per obat seragam untuk semua jam dalam model saat ini. Stok awal hanya digunakan ketika obat baru dibuat.
- Pengingat dan konfirmasi dosis: satu konfirmasi per jadwal; stok dikurangi satu kali. Koreksi tersedia sesuai aturan database. Pengingat keluarga setelah 15 menit tanpa konfirmasi.
- Obat & stok: pemantauan dan pembaruan stok fisik.
- Kolaborasi keluarga: hubungan anggota, penanggung jawab, tugas manual, pemantauan otomatis, dan komentar.
- Ringkasan sebelum kontrol: estimasi stok dan konfirmasi.
- Simulasi 30 hari: tiga pengguna fiktif, dua jadwal per hari (180 catatan), status probabilistik, tabel, grafik batang, diagram lingkaran, dan ekspor JSON. Kategori simulasi lama dipertahankan secara terpisah dari status konfirmasi aktual.
- Hero, About, sign in dan saklar tema tetap menggunakan desain V5.

## Struktur kode aktif

| File | Fungsi |
|---|---|
| `app.py` | Entry point tunggal: halaman publik, login, navbar dan navigasi |
| `halaman_dashboard.py` | Pengingat, jadwal, stok, tugas, komentar dan ringkasan |
| `database_temani.py` | SQLite, jadwal, konfirmasi, validasi dan transaksi stok |
| `halaman_simulasi.py` | Antarmuka Streamlit untuk simulasi |
| `simulasi_30_hari.py` | Algoritma probabilitas dan pengolahan laporan kontribusi anggota |
| `notifikasi_obat.js` | Notifikasi browser dan suara |
| `saklar_tema.py`, `saklar_tema.js` | Saklar gelap/terang dengan animasi |
| `ikon_temani.py` | Ikon dan ilustrasi SVG |
| `tampilan_dasar.css`, `tampilan_beranda.css` | CSS tampilan, layout dan tema |
| `uji_integrasi_temani.py` | Pengujian logika database dengan data sementara |
| `uji_simulasi_temani.py` | Pengujian simulasi tanpa Streamlit |

Kode JSON lama dipertahankan untuk histori kontribusi dan kompatibilitas pengujian. `arsip_kode_lama/app_json.py`, `jadwal_obat.py`, `konfirmasi_dosis.py`, `tugas_keluarga.py`, `stok_obat.py`, `ringkasan.py`, `penyimpanan.py`, `penyimpanan_v4.py`, `uji_integrasi.py`, `tampilan.py`, dan `tampilan.css` bukan entry point atau jalur penyimpanan aktif aplikasi V6. Jangan menjalankan aplikasi lama untuk memperbarui data V6.

## Penyimpanan dan batasan

Nama database lama `temani_v5.sqlite3` dan `temani_latihan_v5.sqlite3` sengaja tidak diganti agar tidak kehilangan data. Kolom `hubungan` ditambahkan tanpa menghapus catatan. Data `data.json` dari aplikasi kelompok lama tidak diimpor otomatis, karena mungkin bertabrakan dengan stok dan konfirmasi yang sudah ada. Migrasi V4 bawaan tetap tersedia untuk database baru. Data hasil simulasi V6 ditulis ke `hasil_simulasi/` (diabaikan Git) dan tidak dimasukkan ke SQLite pengguna. Laporan/grafik contoh lama yang sudah ada di Git tetap dipertahankan.

Notifikasi dan suara bergantung pada izin browser dan sesi aktif. Push notification mobile, notifikasi ketika website ditutup, autentikasi produksi, dan alarm native HP belum tersedia. PIN demo tidak cocok untuk data kesehatan asli. Foto hero yang ada perlu dipastikan lisensinya sebelum publikasi.

## Pengujian

```powershell
python uji_integrasi_temani.py
python uji_simulasi_temani.py
python -m pytest tests
```

Tes lama dipertahankan; jalankan untuk mendeteksi dampak pada kontribusi lama. Pengujian dua browser tetap diperlukan untuk notifikasi dan audio.
