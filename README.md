# Naive Bayes - Prediksi Persetujuan Kredit

Aplikasi web Python Flask yang mengimplementasikan algoritma **Naive Bayes Classifier** untuk memprediksi persetujuan kredit berdasarkan tiga atribut: **Penghasilan**, **Pekerjaan**, dan **Riwayat Kredit**.

🌐 **Live demo:** [https://bayes.krisnazx.dev](https://bayes.krisnazx.dev)

## Fitur

- Form input data uji yang interaktif
- Perhitungan **Prior Probability** otomatis dari dataset training
- Perhitungan **Likelihood** untuk setiap fitur per kelas
- Perhitungan **Posterior Probability** dengan langkah-langkah lengkap
- Keputusan akhir prediksi (Disetujui / Ditolak) dengan tingkat keyakinan
- Tampilan dataset training (20 sampel data)
- Penjelasan konsep Naive Bayes (Prior, Likelihood, Posterior)
- Progress bar visualisasi probabilitas tiap kelas
- UI modern dengan tema Saweria-inspired (neo-brutalism, palet orange-cream-teal)
- Navbar hamburger dengan slide-in panel
- Responsive di semua ukuran layar (desktop, tablet, mobile)
- Tabel dataset yang berubah jadi card stack di mobile (lebih readable)

## Studi Kasus

**Prediksi Persetujuan Kredit** berdasarkan data nasabah:

| Atribut | Nilai |
|---------|-------|
| Penghasilan | Tinggi / Sedang / Rendah |
| Pekerjaan | Tetap / Kontrak / Wiraswasta |
| Riwayat Kredit | Baik / Buruk |
| **Output** | **Disetujui / Ditolak** |

**Rumus Naive Bayes:**

```
P(Kelas|X) = P(Kelas) × P(X1|Kelas) × P(X2|Kelas) × P(X3|Kelas)
```

Kelas dengan posterior probability tertinggi menjadi keputusan akhir.

## Tech Stack

- **Backend:** Python 3.10+ dengan Flask 3.0
- **Frontend:** HTML5, CSS3 (custom), Vanilla JavaScript (ES6+)
- **Production server:** Gunicorn 21.2 (WSGI)
- **Reverse proxy:** Nginx
- **SSL:** Let's Encrypt (Certbot)
- **Hosting:** VPS Ubuntu 22.04 + Cloudflare CDN
- **Fonts:** Fredoka (heading) + Nunito (body) + JetBrains Mono (code)

## Struktur Project

```
.
├── app.py                  # Backend Flask + logika Naive Bayes
├── requirements.txt        # Python dependencies
├── README.md               # Dokumentasi ini
├── deploy/
│   └── setup.sh            # Script deployment ke VPS
├── templates/
│   └── index.html          # Halaman utama
└── static/
    ├── style.css           # Styling (tema Saweria-inspired)
    └── script.js           # Logic interaksi & rendering hasil
```

## Cara Menjalankan Lokal

### 1. Install dependency

```bash
pip install -r requirements.txt
```

### 2. Jalankan aplikasi Flask

```bash
python app.py
```

### 3. Buka browser

```
http://localhost:5000
```

## Endpoint API

| Method | Path | Deskripsi |
|--------|------|-----------|
| GET | `/` | Halaman utama (HTML) |
| POST | `/prediksi` | Endpoint prediksi (JSON) |
| GET | `/dataset` | Dataset training (JSON) |

**Contoh request `/prediksi`:**

```json
POST /prediksi
Content-Type: application/json

{
  "penghasilan": "Sedang",
  "pekerjaan": "Tetap",
  "riwayat": "Baik"
}
```

**Response berisi:**
- `keputusan` — kelas terpilih (Disetujui / Ditolak)
- `prior` — probabilitas tiap kelas
- `hasil_per_kelas` — likelihood + posterior tiap kelas dengan rumus
- `persentase` — probabilitas terenormalisasi dalam persen

## Dataset Training

20 sampel data yang digunakan untuk melatih model. Lihat variabel `DATASET` di `app.py` atau buka aplikasi untuk melihat tabel lengkap.

| No | Penghasilan | Pekerjaan | Riwayat | Kredit |
|----|-------------|-----------|---------|--------|
| 1 | Tinggi | Tetap | Baik | Disetujui |
| 2 | Rendah | Kontrak | Buruk | Ditolak |
| ... | ... | ... | ... | ... |
| 20 | Rendah | Wiraswasta | Buruk | Ditolak |

## Deployment ke VPS

Aplikasi sudah ter-deploy di:

- **Domain:** `bayes.krisnazx.dev`
- **Server:** Gunicorn (2 workers) di `127.0.0.1:5000`
- **Reverse proxy:** Nginx dengan SSL Let's Encrypt
- **CDN:** Cloudflare

### Setup Production

1. Upload file project ke `/home/ubuntu/bayes-app/`
2. Buat virtual environment:
   ```bash
   python3 -m venv venv
   ./venv/bin/pip install -r requirements.txt
   ```
3. Buat systemd service di `/etc/systemd/system/bayes-app.service` (lihat `deploy/setup.sh`)
4. Konfigurasi nginx reverse proxy
5. Pasang SSL: `sudo certbot --nginx -d bayes.krisnazx.dev`

### Maintenance Commands

```bash
# Status service
sudo systemctl status bayes-app

# Lihat log realtime
sudo journalctl -u bayes-app -f

# Restart setelah update kode
sudo systemctl restart bayes-app

# Lihat akses log nginx
sudo tail -f /var/log/nginx/bayes-app.access.log
```

## Catatan Teknis

### Zero-Frequency Problem

Dataset training memiliki pola yang cukup kaku, sehingga kombinasi data uji tertentu (contoh: `Tinggi + Kontrak + Buruk`) bisa menghasilkan probabilitas nol untuk semua kelas. Ini dikenal sebagai **zero-frequency problem** dalam Naive Bayes.

Solusi standar: **Laplace Smoothing** — menambahkan 1 ke setiap count likelihood:

```
P(X | Kelas) = (count(X, Kelas) + 1) / (count(Kelas) + k)
```

dengan `k` = jumlah nilai unik fitur. Implementasi saat ini belum menggunakan smoothing untuk menjaga kesederhanaan demonstrasi perhitungan manual.

## Tugas Mata Kuliah

Aplikasi ini dibuat untuk presentasi tugas **Statistika** dengan fokus pada perhitungan probabilitas Naive Bayes secara manual menggunakan Python tanpa library machine learning eksternal (tidak menggunakan scikit-learn).

Semua perhitungan dilakukan dari nol di `app.py` agar mudah dijelaskan langkah demi langkah ke dosen.
