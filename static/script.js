/**
 * ============================================================
 * SCRIPT NAIVE BAYES - PREDIKSI PERSETUJUAN KREDIT
 * ============================================================
 * Menangani interaksi form, request ke backend Flask,
 * dan menampilkan hasil perhitungan secara visual.
 */

// Ambil elemen-elemen DOM yang dibutuhkan
const form = document.getElementById('form-prediksi');
const hasilSection = document.getElementById('hasil-section');
const cardKeputusan = document.getElementById('card-keputusan');
const progressContainer = document.getElementById('progress-container');
const detailPerhitungan = document.getElementById('detail-perhitungan');

/**
 * Helper: Format angka decimal menjadi 4 digit
 */
function fmt(num) {
    return Number(num).toFixed(4);
}

/**
 * Helper: Format probabilitas sebagai persen
 */
function fmtPercent(num) {
    return Number(num).toFixed(2) + '%';
}

/**
 * Event handler untuk submit form prediksi
 */
form.addEventListener('submit', async (e) => {
    e.preventDefault();

    // Ambil nilai dari form
    const dataUji = {
        penghasilan: document.getElementById('penghasilan').value,
        pekerjaan: document.getElementById('pekerjaan').value,
        riwayat: document.getElementById('riwayat').value
    };

    // Validasi sederhana
    if (!dataUji.penghasilan || !dataUji.pekerjaan || !dataUji.riwayat) {
        alert('Mohon lengkapi semua field.');
        return;
    }

    const btn = form.querySelector('.btn-primary');
    const originalText = btn.innerHTML;

    try {
        // Tampilkan loading
        btn.innerHTML = 'Memproses...';
        btn.disabled = true;

        // Kirim request ke backend Flask
        const response = await fetch('/prediksi', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(dataUji)
        });

        const hasil = await response.json();

        if (hasil.error) {
            alert('Error: ' + hasil.error);
            return;
        }

        // Render hasil
        renderHasil(hasil);

        // Tampilkan section dan scroll
        hasilSection.style.display = 'block';
        setTimeout(() => {
            hasilSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);

    } catch (err) {
        console.error(err);
        alert('Terjadi kesalahan: ' + err.message);
    } finally {
        // Restore button
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
});

/**
 * Render seluruh hasil perhitungan ke UI
 * @param {object} hasil - Response dari backend Flask
 */
function renderHasil(hasil) {
    renderKeputusan(hasil);
    renderProgressBar(hasil);
    renderDetailPerhitungan(hasil);
}

/**
 * Render card keputusan akhir (Disetujui / Ditolak)
 */
function renderKeputusan(hasil) {
    const isApproved = hasil.keputusan === 'Disetujui';
    const className = isApproved ? 'approved' : 'rejected';
    const persen = fmtPercent(hasil.persentase[hasil.keputusan]);

    cardKeputusan.className = `card-keputusan ${className}`;
    cardKeputusan.innerHTML = `
        <div class="keputusan-tag">Keputusan Akhir</div>
        <div class="keputusan-text">Kredit ${hasil.keputusan}</div>
        <div class="keputusan-sub">
            Berdasarkan algoritma Naive Bayes dengan tingkat keyakinan
            <strong>${persen}</strong>
        </div>
    `;
}

/**
 * Render progress bar untuk visualisasi probabilitas tiap kelas
 */
function renderProgressBar(hasil) {
    progressContainer.innerHTML = '';

    // Urutkan kelas: kelas pemenang dulu
    const kelasList = Object.keys(hasil.persentase).sort((a, b) => {
        return hasil.persentase[b] - hasil.persentase[a];
    });

    kelasList.forEach(kelas => {
        const persen = hasil.persentase[kelas];
        const className = kelas === 'Disetujui' ? 'approved' : 'rejected';

        const item = document.createElement('div');
        item.className = 'progress-item';
        item.innerHTML = `
            <div class="progress-label">
                <span>${kelas}</span>
                <span class="progress-value">${fmtPercent(persen)}</span>
            </div>
            <div class="progress-bar">
                <div class="progress-fill ${className}" data-target="${persen}"></div>
            </div>
        `;
        progressContainer.appendChild(item);
    });

    // Animasi progress bar setelah elemen dibuat
    setTimeout(() => {
        document.querySelectorAll('.progress-fill').forEach(bar => {
            const target = parseFloat(bar.dataset.target);
            bar.style.width = target + '%';
        });
    }, 100);
}

/**
 * Render detail langkah perhitungan untuk setiap kelas
 */
function renderDetailPerhitungan(hasil) {
    detailPerhitungan.innerHTML = '';

    // Tampilkan data uji terlebih dahulu
    const dataUjiBlock = document.createElement('div');
    dataUjiBlock.className = 'kelas-block';
    dataUjiBlock.innerHTML = `
        <div class="kelas-title">Data Uji</div>
        <div class="calc-step">
            <strong>Penghasilan:</strong> ${hasil.data_uji.penghasilan}<br>
            <strong>Pekerjaan:</strong> ${hasil.data_uji.pekerjaan}<br>
            <strong>Riwayat Kredit:</strong> ${hasil.data_uji.riwayat}
        </div>
    `;
    detailPerhitungan.appendChild(dataUjiBlock);

    // STEP 1: Tampilkan Prior Probability
    const priorBlock = document.createElement('div');
    priorBlock.className = 'kelas-block';
    let priorHtml = `<div class="kelas-title">Langkah 1 &mdash; Prior Probability P(Kelas)</div>`;
    Object.keys(hasil.prior).forEach(kelas => {
        const p = hasil.prior[kelas];
        priorHtml += `<div class="calc-step">${p.rumus}</div>`;
    });
    priorBlock.innerHTML = priorHtml;
    detailPerhitungan.appendChild(priorBlock);

    // STEP 2 & 3: Likelihood dan Posterior tiap kelas
    Object.keys(hasil.hasil_per_kelas).forEach((kelas) => {
        const data = hasil.hasil_per_kelas[kelas];
        const className = kelas === 'Disetujui' ? 'approved' : 'rejected';

        const block = document.createElement('div');
        block.className = `kelas-block ${className}`;

        let html = `
            <div class="kelas-title">Perhitungan untuk Kelas: ${kelas}</div>

            <div class="calc-step label">Likelihood</div>
            <div class="calc-step">${data.likelihood.penghasilan.rumus}</div>
            <div class="calc-step">${data.likelihood.pekerjaan.rumus}</div>
            <div class="calc-step">${data.likelihood.riwayat.rumus}</div>

            <div class="calc-step label">Posterior Probability</div>
            <div class="calc-step">
                P(${kelas}|X) = P(${kelas}) &times; P(Penghasilan|${kelas}) &times; P(Pekerjaan|${kelas}) &times; P(Riwayat|${kelas})
            </div>
            <div class="calc-step">${data.rumus_posterior}</div>

            <div class="posterior-box">
                P(${kelas}|X) = <strong>${fmt(data.posterior)}</strong>
                &nbsp; (${fmtPercent(hasil.persentase[kelas])} setelah normalisasi)
            </div>
        `;
        block.innerHTML = html;
        detailPerhitungan.appendChild(block);
    });

    // STEP 4: Kesimpulan
    const kesimpulan = document.createElement('div');
    kesimpulan.className = 'kelas-block';
    const winner = hasil.keputusan;
    const winnerProb = hasil.hasil_per_kelas[winner].posterior;
    kesimpulan.innerHTML = `
        <div class="kelas-title">Kesimpulan</div>
        <div class="calc-step">
            Karena <strong>P(${winner}|X) = ${fmt(winnerProb)}</strong>
            adalah nilai posterior <strong>tertinggi</strong>,
            maka keputusan akhir prediksi adalah:
        </div>
        <div class="posterior-box">
            Kredit <strong>${winner}</strong>
        </div>
    `;
    detailPerhitungan.appendChild(kesimpulan);
}

/**
 * Hamburger menu - toggle slide-in panel
 */
const hamburgerBtn = document.getElementById('hamburger-btn');
const navMenu = document.getElementById('nav-menu');
const navOverlay = document.getElementById('nav-overlay');

function toggleMenu(forceClose = false) {
    const isActive = navMenu.classList.contains('active');
    const shouldOpen = forceClose ? false : !isActive;

    hamburgerBtn.classList.toggle('active', shouldOpen);
    navMenu.classList.toggle('active', shouldOpen);
    navOverlay.classList.toggle('active', shouldOpen);
    document.body.classList.toggle('menu-open', shouldOpen);
    hamburgerBtn.setAttribute('aria-expanded', shouldOpen);
}

hamburgerBtn.addEventListener('click', () => toggleMenu());
navOverlay.addEventListener('click', () => toggleMenu(true));

// Tutup menu saat menekan ESC
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && navMenu.classList.contains('active')) {
        toggleMenu(true);
    }
});

/**
 * Smooth scroll untuk navbar - tutup menu setelah klik
 */
document.querySelectorAll('.nav-menu a').forEach(link => {
    link.addEventListener('click', (e) => {
        const href = link.getAttribute('href');
        if (href.startsWith('#')) {
            e.preventDefault();
            // Tutup menu dulu, lalu scroll
            toggleMenu(true);
            setTimeout(() => {
                const target = document.querySelector(href);
                if (target) {
                    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
                }
            }, 250);
        }
    });
});

/**
 * Intersection Observer untuk efek fade saat elemen masuk viewport
 */
const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.style.opacity = '1';
            entry.target.style.transform = 'translateY(0)';
        }
    });
}, { threshold: 0.1 });

document.querySelectorAll('.fade-in').forEach(el => {
    observer.observe(el);
});
