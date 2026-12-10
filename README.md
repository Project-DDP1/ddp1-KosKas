# KosKas: Pencatat dan Analisis Pengeluaran Anak Kos

KosKas adalah website untuk membantu anak kos mencatat pengeluaran harian, memantau budget bulanan, dan melihat ke mana uang paling banyak habis. Dibuat dengan Python dan Streamlit sebagai Proyek Kelompok Dasar-Dasar Pemrograman 1 (DDP1), Fakultas Ilmu Komputer, Universitas Indonesia.

## Latar Belakang dan Bukti Masalah

Anak kos mengelola uang sendiri, tetapi pengeluaran kecil harian mudah terlupa dan tagihan rutin datang tiap bulan. Untuk memastikan masalah ini nyata, kami menyebar survei "Kebutuhan Pengelolaan Keuangan Anak Kos" dan mendapat 9 responden (mahasiswa semester 1-2, 7 di antaranya anak kos).

Temuan utama:

- Uang sering habis sebelum akhir bulan: 4 dari 7 responden memberi nilai 4 atau 5 (skala 1-5).
- 4 dari 7 responden kadang terlambat atau lupa membayar tagihan rutin.
- 6 dari 7 responden tidak punya dana darurat, atau punya tetapi sering terpakai untuk kebutuhan mendadak.
- Kendala mencatat pengeluaran: malas atau ribet mengetik (7 responden), lupa nominal (4), dan tidak tahu batas aman jajan per hari (3).
- Pengeluaran yang paling sering terlupa: makan harian atau warteg (6), kopi, jajan, dan camilan (5), serta transportasi (4).

Fitur yang paling dibutuhkan responden: tombol input cepat (7), peringatan batas budget (6), catatan utang-piutang (6), dan rekomendasi jatah aman harian (5). Hasil ini menjadi dasar fitur KosKas: input cepat, peringatan budget, utang piutang, tips hemat, dan celengan darurat.

Data survei lengkap: https://docs.google.com/spreadsheets/d/19yFl5TqrDyqweMGhFOzCPUe-FakyB6TN-osAscqqbqg/edit?resourcekey=&gid=1418659193#gid=1418659193

**Coba langsung (tanpa instalasi):** https://koskas.streamlit.app

> Catatan: di versi online, data disimpan sementara di server Streamlit Community Cloud. Akun dan catatan bisa hilang saat aplikasi dimulai ulang. Untuk data yang tersimpan terus, jalankan di komputer sendiri (lihat bagian "Cara menjalankan").


## Fitur

- **Login dan daftar akun.** Kata sandi disimpan dalam bentuk hash, dan setiap pengguna punya data sendiri.
- **Dashboard.** Total pengeluaran (minggu atau bulan ini), sisa budget, tren mingguan, dan peringatan otomatis saat pengeluaran mencapai 80% budget.
- **Tambah pengeluaran.** Input cepat lewat preset (warteg, kopi, laundry, dan lainnya), kategori, tanggal, catatan, dan nominal dengan titik ribuan otomatis.
- **Riwayat transaksi.** Cari catatan, filter bulan dan kategori, hapus baris, dan ekspor ke CSV.
- **Analisis.** Diagram per kategori, tren 6 bulan terakhir, dan prediksi pengeluaran akhir bulan.
- **Pengingat tagihan rutin kos** dan **celengan darurat** (mulai dari Rp 0 untuk pengguna baru).
- **Edit profil.** Nama, nama kos, semester, umur, dan email.

## Cara menjalankan di komputer sendiri

1. Pastikan Python 3.10 atau lebih baru sudah terpasang.
2. Unduh proyek ini:
   ```
   git clone https://github.com/Project-DDP1/ddp1-KosKas.git
   cd ddp1-KosKas
   ```
3. (Disarankan) buat virtual environment:
   ```
   python3 -m venv venv
   source venv/bin/activate
   ```
   Di Windows: `venv\Scripts\activate`
4. Pasang library yang dibutuhkan:
   ```
   pip install -r requirements.txt
   ```
5. Jalankan aplikasi:
   ```
   streamlit run app.py
   ```
6. Buka alamat yang muncul di terminal (biasanya http://localhost:8501).

## Akun demo

- Username: `demo`
- Password: `demo123`

Atau buat akun baru lewat tab Daftar di halaman login.

## Struktur proyek

| File | Fungsi |
|---|---|
| `app.py` | Halaman dan logika utama aplikasi |
| `auth.py` | Daftar akun, login, dan folder data per pengguna |
| `gaya.css` | Tampilan (warna, kartu kaca, font) |
| `.streamlit/config.toml` | Pengaturan tema Streamlit |
| `logo.png` | Logo KosKas |
| `requirements.txt` | Daftar library |

Data pengguna disimpan di folder `data/` (tidak ikut ke GitHub).

## Tim

Kelompok 12, kelas DDP1 F

| Nama | NPM | Peran |
|---|---|---|
| Aqiila Putri Khairunnisa | 2606887506 | Pengembangan utama: logika aplikasi (`app.py`), login dan data per pengguna, dashboard, tambah pengeluaran, riwayat, analisis, edit profil, tampilan (CSS), deploy, dan dokumentasi |
| Khaalishaa Fatih Lengkoano | 2606748515 | Desain: logo KosKas dan mockup Figma, serta masukan dan pengujian tampilan |
| Michael Bryan Prajogo | 2606748591 | Pengujian fitur dan masukan, editor video presentasi, merancang konsep video presentasi |

## Tautan

- Website: https://koskas.streamlit.app
- Video presentasi: https://youtu.be/Q86oDKjBgqI?si=gQjCrrBvmZ_Q48xr
