# 🩻 Röntgen Görüntüsü Filtreleme Analizi

Biyomedikal görüntüleme sistemlerinden gelen röntgen görüntülerinde iletim hattı parazitleri nedeniyle oluşan yoğun gürültünün giderilmesi amacıyla üç farklı filtreleme yöntemi uygulanmış ve karşılaştırılmıştır.

---

## 📌 Senaryo

Bir röntgen görüntüleme sisteminde iletim hattındaki parazitler görüntüye yoğun gürültü katmaktadır. Bu gürültüler doktorların doku kenarlarını net görmesini engellemektedir. Amaç; gürültüyü bastırırken kenar bilgisini mümkün olduğunca korumaktır.

---

## 🔧 Uygulanan Filtreler

### 1. Ortalama Filtre (5×5)
- Her pikseli komşu **25 pikselin aritmetik ortalamasıyla** değiştirir.
- Genel gürültüyü bastırır fakat kenarları da bulanıklaştırır.
- Tuz-biber gürültüsüne karşı **zayıf** performans gösterir (aykırı değerleri ortalamaya dahil eder).

### 2. Medyan Filtre (3×3)
- Her pikseli komşu piksellerin **ortanca (median) değeriyle** değiştirir.
- İletim hattı kaynaklı **tuz-biber gürültüsüne** karşı en etkili yöntemdir.
- Doğrusal olmayan yapısı sayesinde kenarları ortalama filtreye göre çok daha iyi korur.

### 3. Gaussian Filtre (5×5, σ=1)
- **Gauss ağırlık fonksiyonu** ile merkeze yakın piksellere daha fazla ağırlık verir.
- σ=1 → dar dağılım; aşırı bulanıklaştırmadan kaçınır.
- Rastgele (Gaussian) gürültüye karşı teorik olarak en uygun doğrusal filtredir.

---

## 📊 Performans Metrikleri

| Filtre | PSNR (dB) | SSIM | Yumuşatma | Kenar Koruma |
|---|---|---|---|---|
| Ortalama (5×5) | 23.63 | 0.3689 | %5.6 | %0.8 |
| Medyan (3×3) | 23.68 | 0.4136 | %3.7 | %6.6 |
| **Gaussian (5×5, σ=1)** | **24.73** | **0.5230** | %5.1 | **%9.2** |

> **PSNR:** Sinyal-gürültü oranı — yüksek olması daha iyi.  
> **SSIM:** Yapısal benzerlik indeksi — 1'e yakın olması daha iyi.  
> **Kenar Koruma:** Canny kenar tespiti ile orijinal görüntüyle örtüşme oranı.

---

## 🖼️ Görsel Çıktılar

### Filtre Karşılaştırması + Kenar Haritaları
![Filtreleme Analizi](filtreleme_analizi.png)

### Piksel Yoğunluk Histogramları
![Histogram Karşılaştırması](histogram_karsilastirma.png)

### Performans Metrikleri Grafikleri
![Metrik Grafik](metrik_grafik.png)

---

## 🚀 Kurulum ve Çalıştırma

```bash
# Sanal ortam oluştur
python -m venv .venv
.venv\Scripts\activate

# Gerekli paketleri kur
pip install opencv-python numpy matplotlib scikit-image

# Betiği çalıştır
python goruntu_filtreleme.py
```

---

## 📁 Dosya Yapısı

```
📦 goruntu-filtreleme-analizi
 ┣ 📜 goruntu_filtreleme.py       # Ana Python betiği
 ┣ 🖼️ img1.png                    # Orijinal röntgen görüntüsü
 ┣ 🖼️ filtreleme_analizi.png      # Filtre karşılaştırma paneli
 ┣ 🖼️ histogram_karsilastirma.png # Histogram grafikleri
 ┣ 🖼️ metrik_grafik.png           # Performans metrikleri grafikleri
 ┗ 📜 README.md
```

---

## 🛠️ Kullanılan Teknolojiler

- **Python 3.12**
- **OpenCV** — Görüntü işleme ve filtreleme
- **NumPy** — Sayısal hesaplamalar
- **Matplotlib** — Görselleştirme
- **scikit-image** — PSNR / SSIM metrik hesaplama
