# KosKas: Pencatat dan Analisis Pengeluaran Anak Kos

Website pencatat pengeluaran untuk mahasiswa dan anak kos, dibuat dengan Python dan Streamlit sebagai Proyek Kelompok Dasar-Dasar Pemrograman 1.

Video demo: ISI (link YouTube)

## Latar Belakang

Uang bulanan anak kos sering habis sebelum akhir bulan tanpa tahu larinya ke mana. Pengeluaran kecil seperti jajan, kopi, dan ojek online jarang dicatat, sehingga baru terasa saat saldo sudah menipis.

KosKas membantu mencatat setiap pengeluaran dalam hitungan detik, menunjukkan ke mana uang pergi lewat grafik, dan memberi peringatan sebelum budget bulanan habis.

## Fitur

- **Catat pengeluaran per kategori.** Kategori: Makan, Transport, Jajan, Kuliah, Hiburan, Kos, dan Lainnya. Ada tombol cepat untuk pengeluaran yang sering terjadi (warteg, kopi, air galon, laundry).
- **Grafik bulanan.** Donat proporsi per kategori bulan ini, bar pengeluaran 6 bulan terakhir, dan tren harian 7 hari.
- **Peringatan budget.** Muncul otomatis saat pengeluaran mencapai 80% dari batas budget, dan berubah jadi peringatan merah saat budget terlampaui.
- **Riwayat transaksi.** Cari catatan, filter per bulan dan kategori, edit, hapus, dan ekspor ke CSV.
- **Analisis prediktif.** Rata-rata pengeluaran harian, perbandingan hari kerja dan akhir pekan, jatah harian aman, serta proyeksi sisa uang di akhir bulan.
- **Pengingat tagihan rutin kos.** Sewa, WiFi, dan listrik dengan hitungan hari menuju jatuh tempo.
- **Celengan darurat.** Pantau target tabungan dana darurat.

## Teknologi

| Bagian | Yang dipakai |
|---|---|
| Bahasa | Python |
| Tampilan web | [Streamlit](https://streamlit.io) |
| Pengolahan data | [pandas](https://pandas.pydata.org) |
| Grafik | [Altair](https://altair-viz.github.io) |
| Penyimpanan | File CSV (transaksi) dan JSON (pengaturan budget, tagihan, celengan) |

Streamlit, pandas, dan Altair adalah library di luar materi kelas. ISI (tulis satu atau dua kalimat tentang apa yang kalian pelajari dari library ini).

## Cara Menjalankan

Disarankan memakai Python 3.10 atau lebih baru.

1. Clone repo ini:
   ```bash
   git clone https://github.com/Project-DDP1/ddp1-KosKas.git
   cd ddp1-KosKas
   ```
2. Buat virtual environment.

   Mac atau Linux:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
   Windows:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install library:
   ```bash
   pip install -r requirements.txt
   ```
4. Jalankan aplikasi:
   ```bash
   streamlit run app.py
   ```
5. Buka `http://localhost:8501` di browser.

Untuk mencoba tanpa mengetik data satu per satu, buka sidebar, pilih **Alat demo**, lalu klik **Isi data contoh**.

## Cara Memakai

1. Buka **Tambah Pengeluaran**, pilih tombol cepat atau isi nominal dan kategori, lalu klik **Simpan Pengeluaran**.
2. Buka **Dashboard** untuk melihat total bulan ini, sisa budget, dan peringatan. Klik **Atur batas budget** untuk mengubah batas bulanan.
3. Buka **Analisis** untuk melihat grafik kategori, tren 6 bulan, dan prediksi akhir bulan.
4. Buka **Riwayat Transaksi** untuk mencari, mengedit, menghapus, atau mengekspor catatan.

## Tampilan

ISI (tambahkan screenshot setiap halaman. nanti dulu

```markdown
![Dashboard](docs/screenshots/dashboard.png)
![Tambah Pengeluaran](docs/screenshots/tambah.png)
![Analisis](docs/screenshots/analisis.png)
![Riwayat Transaksi](docs/screenshots/riwayat.png)
```

## Struktur Proyek

```
ddp1-KosKas/
├── app.py              # seluruh aplikasi: penyimpanan data, perhitungan, dan halaman
├── requirements.txt    # daftar library
├── .streamlit/
│   └── config.toml     # tema warna
└── data/               # dibuat otomatis saat aplikasi dipakai, tidak masuk repo
    ├── expenses.csv
    └── settings.json
```

## Anggota Kelompok

| Nama | NPM | Kontribusi |
| Aqiila Putri Khairunnisa | 2606887506 |
| Khalishaa Fatih Lengkoano | 2606748515 |
| Michael Bryan Prajogo | 2606748591 |

## Catatan

Data disimpan di komputer yang menjalankan aplikasi, jadi tiap orang memiliki catatan sendiri. Folder `data/` tidak diunggah ke GitHub.