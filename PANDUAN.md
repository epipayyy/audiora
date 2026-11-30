# Audiora – Katalog Musik Indonesia

Implementasi dan Analisis Perbandingan Algoritma Sorting dan Searching pada Aplikasi Katalog Musik Indonesia.

## Isi folder
| File | Fungsi |
| --- | --- |
| `index.html` | Aplikasi web (HTML, CSS, JavaScript dalam satu file) |
| `data.js` | Dataset yang dibaca aplikasi (dibuat dari file CSV) |
| `dataset/dataset_audiora_final_15000.csv` | Dataset lagu dari MusicBrainz (judul, artis, tahun, durasi) |
| `ambil_dataset.py` | Skrip pengambil data dari API MusicBrainz |
| `buat_data_js.py` | Skrip pengubah CSV menjadi `data.js` |

## Menjalankan aplikasi
1. Ekstrak ZIP.
2. Buka `index.html` dengan browser (Chrome, Edge, atau Firefox). Tidak perlu server, internet, atau instalasi apa pun.

## Mengganti atau menambah dataset
**Cara cepat:** klik tombol **Muat CSV lain** di Dashboard, lalu pilih file CSV. Berlaku sampai halaman ditutup.

**Cara permanen:**
1. Atur `TARGET_DATA` di `ambil_dataset.py` (mis. 15000), lalu jalankan `python ambil_dataset.py`. Skrip bisa dilanjutkan jika terhenti, progres tersimpan di `progress_audiora.json`.
2. Letakkan CSV hasilnya di folder `dataset/`.
3. Jalankan `python buat_data_js.py`, lalu muat ulang `index.html`.

Kolom CSV wajib: `judul_lagu`, `artis`, `tahun_rilis`, `durasi_detik`. Pemisah koma, titik koma, atau tab; encoding UTF-8 atau Windows-1252 dikenali otomatis.

## Ukuran dataset
| Kategori | Rentang tugas | Tersedia jika dataset memiliki |
| --- | --- | --- |
| Small | 100–900 | minimal 100 lagu |
| Medium | 1.000–9.000 | minimal 1.000 lagu |
| Large | 10.000–15.000 | minimal 10.000 lagu |

Kategori yang belum terpenuhi ditampilkan "belum tersedia".

## Cara memakai
- **Dashboard:** ringkasan dataset, hasil validasi, dan pilihan ukuran dataset yang dipakai katalog.
- **Katalog Musik:** pilih Searching atau Sorting, kategori (Small/Medium/Large, sama dengan Dashboard), atribut, dan algoritma, lalu jalankan. Kolom kata kunci hanya muncul pada Searching. Setelah dijalankan, muncul analisis algoritma yang dipakai (cara kerja, waktu, jumlah perbandingan, kompleksitas). Pencarian mencocokkan nilai yang sama persis (tahun 4 digit, durasi `3:45` atau detik).
- **Analisis Algoritma:** pilih jenis, atribut, ukuran dataset, dan algoritma, lalu jalankan benchmark. Hasil: tabel waktu dan jumlah perbandingan, kompleksitas, akurasi, grafik garis (skala logaritmik atau linear), dan analisis perbandingan antar algoritma.

## Algoritma
- Sorting: Bubble, Selection, Insertion, Merge.
- Searching: Linear, Binary, Jump, Interpolation (hanya atribut angka), Hash.
- Descending didapat dengan membalik hasil ascending.

## Metode pengukuran
- Waktu memakai `performance.now()`. Pada dataset kecil, pengukuran diulang lalu dirata-rata agar tidak terbaca 0.
- Waktu searching = rata-rata per pencarian dari 100 kueri acak. Binary, Jump, dan Interpolation memakai data yang sudah terurut; pengurutan awal dan pembuatan tabel hash tidak dihitung.
- Akurasi: hasil sorting diperiksa benar-benar terurut, hasil searching dibandingkan dengan Linear Search.
- Hasil bisa sedikit berbeda antar-komputer dan antar-percobaan. Ulangi beberapa kali untuk laporan.
