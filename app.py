"""
Aplikasi Web Naive Bayes - Prediksi Persetujuan Kredit
======================================================
Aplikasi Flask untuk memprediksi persetujuan kredit menggunakan
algoritma Naive Bayes dengan perhitungan probabilitas yang detail.

Author: Mahasiswa
Studi Kasus: Persetujuan Kredit berdasarkan Penghasilan, Pekerjaan, dan Riwayat Kredit
"""

from flask import Flask, render_template, request, jsonify
from collections import Counter

app = Flask(__name__)

# ============================================================
# DATASET TRAINING - 20 data sesuai studi kasus
# ============================================================
# Setiap baris merepresentasikan satu data nasabah dengan
# atribut: Penghasilan, Pekerjaan, Riwayat Kredit, dan label Kredit
DATASET = [
    {"no": 1,  "penghasilan": "Tinggi", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 2,  "penghasilan": "Rendah", "pekerjaan": "Kontrak",    "riwayat": "Buruk", "kredit": "Ditolak"},
    {"no": 3,  "penghasilan": "Sedang", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 4,  "penghasilan": "Tinggi", "pekerjaan": "Wiraswasta", "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 5,  "penghasilan": "Rendah", "pekerjaan": "Kontrak",    "riwayat": "Buruk", "kredit": "Ditolak"},
    {"no": 6,  "penghasilan": "Sedang", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 7,  "penghasilan": "Tinggi", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 8,  "penghasilan": "Rendah", "pekerjaan": "Wiraswasta", "riwayat": "Buruk", "kredit": "Ditolak"},
    {"no": 9,  "penghasilan": "Sedang", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 10, "penghasilan": "Tinggi", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 11, "penghasilan": "Rendah", "pekerjaan": "Kontrak",    "riwayat": "Buruk", "kredit": "Ditolak"},
    {"no": 12, "penghasilan": "Sedang", "pekerjaan": "Wiraswasta", "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 13, "penghasilan": "Tinggi", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 14, "penghasilan": "Rendah", "pekerjaan": "Kontrak",    "riwayat": "Buruk", "kredit": "Ditolak"},
    {"no": 15, "penghasilan": "Sedang", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 16, "penghasilan": "Tinggi", "pekerjaan": "Wiraswasta", "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 17, "penghasilan": "Rendah", "pekerjaan": "Kontrak",    "riwayat": "Buruk", "kredit": "Ditolak"},
    {"no": 18, "penghasilan": "Sedang", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 19, "penghasilan": "Tinggi", "pekerjaan": "Tetap",      "riwayat": "Baik",  "kredit": "Disetujui"},
    {"no": 20, "penghasilan": "Rendah", "pekerjaan": "Wiraswasta", "riwayat": "Buruk", "kredit": "Ditolak"},
]


def hitung_prior(dataset):
    """
    Menghitung Prior Probability untuk setiap kelas.

    Prior Probability adalah probabilitas munculnya suatu kelas
    tanpa memperhatikan atribut/fitur lainnya.

    Rumus: P(Kelas) = jumlah data kelas / total data

    Returns:
        dict: prior probability untuk setiap kelas
    """
    total = len(dataset)
    # Menghitung jumlah kemunculan tiap kelas
    counter = Counter([d["kredit"] for d in dataset])

    prior = {}
    for kelas, jumlah in counter.items():
        prior[kelas] = {
            "jumlah": jumlah,
            "total": total,
            "probabilitas": jumlah / total,
            "rumus": f"P({kelas}) = {jumlah}/{total} = {jumlah/total:.4f}"
        }
    return prior


def hitung_likelihood(dataset, fitur, nilai, kelas):
    """
    Menghitung Likelihood P(Fitur=Nilai | Kelas).

    Likelihood adalah probabilitas munculnya suatu nilai fitur
    dengan syarat kelasnya sudah diketahui.

    Rumus: P(Fitur=Nilai | Kelas) = jumlah(Fitur=Nilai DAN Kelas) / jumlah(Kelas)

    Args:
        dataset: list data training
        fitur: nama atribut (penghasilan/pekerjaan/riwayat)
        nilai: nilai dari atribut
        kelas: kelas target (Disetujui/Ditolak)

    Returns:
        dict: detail perhitungan likelihood
    """
    # Filter data yang termasuk dalam kelas target
    data_kelas = [d for d in dataset if d["kredit"] == kelas]
    jumlah_kelas = len(data_kelas)

    # Hitung berapa data dalam kelas yang punya fitur=nilai
    jumlah_match = len([d for d in data_kelas if d[fitur] == nilai])

    # Hindari pembagian dengan nol
    probabilitas = jumlah_match / jumlah_kelas if jumlah_kelas > 0 else 0

    return {
        "fitur": fitur,
        "nilai": nilai,
        "kelas": kelas,
        "jumlah_match": jumlah_match,
        "jumlah_kelas": jumlah_kelas,
        "probabilitas": probabilitas,
        "rumus": f"P({fitur}={nilai} | {kelas}) = {jumlah_match}/{jumlah_kelas} = {probabilitas:.4f}"
    }


def prediksi_naive_bayes(dataset, data_uji):
    """
    Melakukan prediksi menggunakan algoritma Naive Bayes.

    Langkah-langkah:
    1. Hitung Prior Probability tiap kelas
    2. Hitung Likelihood tiap fitur untuk tiap kelas
    3. Hitung Posterior (Prior × hasil kali Likelihood)
    4. Pilih kelas dengan posterior tertinggi
    5. Normalisasi untuk mendapat persentase

    Args:
        dataset: list data training
        data_uji: dict berisi penghasilan, pekerjaan, riwayat

    Returns:
        dict: hasil lengkap perhitungan dan keputusan
    """
    # 1. Hitung Prior Probability
    prior = hitung_prior(dataset)

    # 2. Hitung Likelihood dan Posterior tiap kelas
    hasil_per_kelas = {}
    for kelas in prior.keys():
        # Hitung likelihood untuk setiap fitur
        like_penghasilan = hitung_likelihood(dataset, "penghasilan", data_uji["penghasilan"], kelas)
        like_pekerjaan   = hitung_likelihood(dataset, "pekerjaan",   data_uji["pekerjaan"],   kelas)
        like_riwayat     = hitung_likelihood(dataset, "riwayat",     data_uji["riwayat"],     kelas)

        # 3. Hitung Posterior Probability
        # Rumus: P(Kelas|X) ∝ P(Kelas) × P(Penghasilan|Kelas) × P(Pekerjaan|Kelas) × P(Riwayat|Kelas)
        posterior = (
            prior[kelas]["probabilitas"]
            * like_penghasilan["probabilitas"]
            * like_pekerjaan["probabilitas"]
            * like_riwayat["probabilitas"]
        )

        hasil_per_kelas[kelas] = {
            "prior": prior[kelas],
            "likelihood": {
                "penghasilan": like_penghasilan,
                "pekerjaan":   like_pekerjaan,
                "riwayat":     like_riwayat,
            },
            "posterior": posterior,
            "rumus_posterior": (
                f"P({kelas}|X) = {prior[kelas]['probabilitas']:.4f} × "
                f"{like_penghasilan['probabilitas']:.4f} × "
                f"{like_pekerjaan['probabilitas']:.4f} × "
                f"{like_riwayat['probabilitas']:.4f} = {posterior:.6f}"
            )
        }

    # 4. Tentukan kelas pemenang (posterior tertinggi)
    keputusan = max(hasil_per_kelas, key=lambda k: hasil_per_kelas[k]["posterior"])

    # 5. Normalisasi untuk persentase (agar total = 100%)
    total_posterior = sum(h["posterior"] for h in hasil_per_kelas.values())
    persentase = {}
    for kelas, h in hasil_per_kelas.items():
        if total_posterior > 0:
            persentase[kelas] = (h["posterior"] / total_posterior) * 100
        else:
            persentase[kelas] = 0

    return {
        "data_uji": data_uji,
        "prior": prior,
        "hasil_per_kelas": hasil_per_kelas,
        "keputusan": keputusan,
        "persentase": persentase,
        "total_posterior": total_posterior
    }


# ============================================================
# ROUTES
# ============================================================

@app.route("/")
def index():
    """Halaman utama: tampilkan dataset dan form input"""
    return render_template("index.html", dataset=DATASET)


@app.route("/prediksi", methods=["POST"])
def prediksi():
    """
    Endpoint API untuk melakukan prediksi.
    Menerima data uji via JSON dan mengembalikan hasil perhitungan.
    """
    try:
        data = request.get_json()

        # Validasi input
        data_uji = {
            "penghasilan": data.get("penghasilan", "").strip(),
            "pekerjaan":   data.get("pekerjaan", "").strip(),
            "riwayat":     data.get("riwayat", "").strip(),
        }

        # Cek semua field terisi
        if not all(data_uji.values()):
            return jsonify({"error": "Semua field harus diisi"}), 400

        # Lakukan prediksi
        hasil = prediksi_naive_bayes(DATASET, data_uji)
        return jsonify(hasil)

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/dataset")
def dataset_api():
    """API endpoint untuk mendapatkan dataset training"""
    return jsonify(DATASET)


if __name__ == "__main__":
    # Jalankan server Flask dalam mode debug
    app.run(debug=True, host="0.0.0.0", port=5000)
