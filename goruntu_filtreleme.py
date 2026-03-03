"""
=============================================================
  BİYOMEDİKAL RÖNTGEN GÖRÜNTÜLERİNDE FİLTRELEME ANALİZİ
  - Ortalama Filtre (5x5)
  - Medyan Filtre  (3x3)
  - Gaussian Filtre (5x5, sigma=1)
=============================================================
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
from skimage.metrics import peak_signal_noise_ratio as psnr
from skimage.metrics import structural_similarity as ssim

# ─────────────────────────────────────────────
# 1) GÖRÜNTÜYÜ YÜKLE ve GRİ TONLAMAYA ÇEVİR
# ─────────────────────────────────────────────
img_path = "img1.png"
img_bgr  = cv2.imread(img_path)

if img_bgr is None:
    raise FileNotFoundError(f"Görüntü bulunamadı: {img_path}")

# Gri tona çevir (röntgen analizi için)
img_gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

print("=" * 60)
print("  RÖNTGEN GÖRÜNTÜSİ FİLTRELEME ANALİZİ")
print("=" * 60)
print(f"  Görüntü boyutu : {img_gray.shape[1]} x {img_gray.shape[0]} piksel")
print(f"  Renk kanalı    : Gri tonlama (L-kanal)")
print("=" * 60)

# ─────────────────────────────────────────────
# 2) FİLTRELER
# ─────────────────────────────────────────────

# --- 2.1 Ortalama Filtre (5x5) ---
kernel_mean = np.ones((5, 5), np.float32) / 25
img_mean = cv2.filter2D(img_gray, -1, kernel_mean)

# --- 2.2 Medyan Filtre (3x3) ---
img_median = cv2.medianBlur(img_gray, 3)

# --- 2.3 Gaussian Filtre (5x5, sigma=1) ---
img_gaussian = cv2.GaussianBlur(img_gray, (5, 5), sigmaX=1, sigmaY=1)

# ─────────────────────────────────────────────
# 3) NİCEL METRİKLER
# ─────────────────────────────────────────────
def hesapla_metrikler(orijinal, filtrelenmis, isim):
    psnr_val = psnr(orijinal, filtrelenmis, data_range=255)
    ssim_val = ssim(orijinal, filtrelenmis, data_range=255)
    std_orig = orijinal.std()
    std_filt = filtrelenmis.std()
    yumusatma = ((std_orig - std_filt) / std_orig) * 100

    print(f"\n  [{isim}]")
    print(f"    PSNR            : {psnr_val:.2f} dB")
    print(f"    SSIM            : {ssim_val:.4f}")
    print(f"    Std (Orijinal)  : {std_orig:.2f}")
    print(f"    Std (Filtrelenmiş): {std_filt:.2f}")
    print(f"    Yumuşatma Oranı : %{yumusatma:.1f}")
    return psnr_val, ssim_val, yumusatma

print("\n  PERFORMANS METRİKLERİ")
print("-" * 60)
psnr_mean,     ssim_mean,     yum_mean     = hesapla_metrikler(img_gray, img_mean,     "Ortalama Filtre  (5x5)")
psnr_median,   ssim_median,   yum_median   = hesapla_metrikler(img_gray, img_median,   "Medyan Filtre    (3x3)")
psnr_gaussian, ssim_gaussian, yum_gaussian = hesapla_metrikler(img_gray, img_gaussian, "Gaussian Filtre  (5x5, σ=1)")

# ─────────────────────────────────────────────
# 4) KENAR TESPİTİ (Filtrelerin kenar koruma kıyası)
# ─────────────────────────────────────────────
edge_orig     = cv2.Canny(img_gray,    50, 150)
edge_mean     = cv2.Canny(img_mean,    50, 150)
edge_median   = cv2.Canny(img_median,  50, 150)
edge_gaussian = cv2.Canny(img_gaussian,50, 150)

def kenar_skoru(ref, filt):
    """Kenar piksel örtüşme oranı (%)"""
    ref_bool  = ref  > 0
    filt_bool = filt > 0
    kesisim   = np.logical_and(ref_bool, filt_bool).sum()
    return (kesisim / (ref_bool.sum() + 1e-6)) * 100

ks_mean     = kenar_skoru(edge_orig, edge_mean)
ks_median   = kenar_skoru(edge_orig, edge_median)
ks_gaussian = kenar_skoru(edge_orig, edge_gaussian)

print("\n  KENAR KORUMA ORANLARI (Orijinal ile örtüşme)")
print("-" * 60)
print(f"    Ortalama Filtre  : %{ks_mean:.1f}")
print(f"    Medyan Filtre    : %{ks_median:.1f}")
print(f"    Gaussian Filtre  : %{ks_gaussian:.1f}")

# ─────────────────────────────────────────────
# 5) RAPOR ÖZET
# ─────────────────────────────────────────────
print("\n" + "=" * 60)
print("  SONUÇ RAPORU")
print("=" * 60)

print("""
  [1] ORTALAMA FİLTRE (5x5 Aritmetik Ortalama)
  ──────────────────────────────────────────────
  • Her pikseli komşu 25 pikselin ortalamasıyla değiştirir.
  • Gürültüyü bastırır; ancak yüksek-frekans kenar
    bilgisini de azaltır ("bulanıklaştırma" etkisi).
  • Tuz-biber gürültüsüne karşı zayıf performans gösterir
    çünkü aykırı değerleri ortalamaya dahil eder.
""")

print("""
  [2] MEDYAN FİLTRE (3x3)
  ──────────────────────────────────────────────
  • Her pikseli komşu piksellerin ORTANCA değeriyle değiştirir.
  • Tuz-biber (iletim hattı) gürültüsüne karşı en etkili
    yöntemdir; aykırı değerleri tamamen elemine eder.
  • Doğrusal olmadığından kenarları ortalama filtreye göre
    çok daha iyi korur — biyomedikal doku sınırları net kalır.
  • 3x3 pencere, ince doku detaylarını riske atmadan
    parazit gürültüsünü temizler.
""")

print("""
  [3] GAUSSIAN FİLTRE (5x5, sigma=1)
  ──────────────────────────────────────────────
  • Gauss ağırlık fonksiyonuyla merkeze yakın piksellere
    daha fazla ağırlık verir (doğal yumuşatma).
  • sigma=1 → dar dağılım; aşırı bulanıklaştırmadan kaçınır.
  • Rastgele (Gaussian) gürültüye karşı teorik olarak
    en uygun doğrusal filtredir.
  • Ortalama filtreye göre daha doğal bir görüntü üretir;
    kenar geçişlerini halka/çan eğrisi şeklinde yumuşatır.
""")

print("=" * 60)
print("  KARŞILAŞTIRMALI ÖZET TABLOSU")
print("=" * 60)
print(f"  {'Filtre':<25} {'PSNR(dB)':>9} {'SSIM':>8} {'Yumuşatma':>12} {'Kenar Koruma':>13}")
print(f"  {'-'*25} {'-'*9} {'-'*8} {'-'*12} {'-'*13}")
print(f"  {'Ortalama (5x5)':<25} {psnr_mean:>9.2f} {ssim_mean:>8.4f} {yum_mean:>11.1f}% {ks_mean:>12.1f}%")
print(f"  {'Medyan (3x3)':<25} {psnr_median:>9.2f} {ssim_median:>8.4f} {yum_median:>11.1f}% {ks_median:>12.1f}%")
print(f"  {'Gaussian (5x5,σ=1)':<25} {psnr_gaussian:>9.2f} {ssim_gaussian:>8.4f} {yum_gaussian:>11.1f}% {ks_gaussian:>12.1f}%")
print("=" * 60)

# ─────────────────────────────────────────────
# 6) GÖRSELLEŞTİRME — Ana Panel (2 satır x 4 sütun)
# ─────────────────────────────────────────────
fig, axes = plt.subplots(2, 4, figsize=(20, 10))
fig.suptitle(
    "Biyomedikal Röntgen Görüntüsü — Filtreleme Analizi\n"
    "(Üst Satır: Filtrelenmiş Görüntüler | Alt Satır: Kenar Haritaları)",
    fontsize=14, fontweight="bold", y=1.01
)

# Renk haritası: röntgen tarzı
cmap_xray = "gray"

# Üst satır — filtrelenmiş görüntüler
images_top = [img_gray, img_mean, img_median, img_gaussian]
titles_top = [
    "Orijinal Görüntü",
    "Ortalama Filtre\n(5×5)",
    "Medyan Filtre\n(3×3)",
    f"Gaussian Filtre\n(5×5, σ=1)"
]

for ax, img, title in zip(axes[0], images_top, titles_top):
    ax.imshow(img, cmap=cmap_xray)
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.axis("off")

# Alt satır — kenar haritaları
images_bot = [edge_orig, edge_mean, edge_median, edge_gaussian]
kr_vals    = [100, ks_mean, ks_median, ks_gaussian]
titles_bot = [
    "Kenar Haritası\n(Orijinal)",
    f"Kenar Haritası\n(Ortalama) — Koruma: %{ks_mean:.1f}",
    f"Kenar Haritası\n(Medyan) — Koruma: %{ks_median:.1f}",
    f"Kenar Haritası\n(Gaussian) — Koruma: %{ks_gaussian:.1f}"
]

for ax, img, title in zip(axes[1], images_bot, titles_bot):
    ax.imshow(img, cmap="hot")
    ax.set_title(title, fontsize=10)
    ax.axis("off")

plt.tight_layout()
plt.savefig("filtreleme_analizi.png", dpi=150, bbox_inches="tight")
print("\n  [+] Ana panel kaydedildi: filtreleme_analizi.png")

# ─────────────────────────────────────────────
# 7) GÖRSELLEŞTİRME — Histogram Karşılaştırması
# ─────────────────────────────────────────────
fig2, axes2 = plt.subplots(1, 4, figsize=(20, 4))
fig2.suptitle("Piksel Yoğunluk Histogramları", fontsize=13, fontweight="bold")

hist_images = [img_gray, img_mean, img_median, img_gaussian]
hist_titles = ["Orijinal", "Ortalama (5×5)", "Medyan (3×3)", "Gaussian (5×5,σ=1)"]
colors      = ["steelblue", "tomato", "seagreen", "darkorange"]

for ax, im, title, color in zip(axes2, hist_images, hist_titles, colors):
    ax.hist(im.ravel(), bins=256, range=(0, 256), color=color, alpha=0.8, edgecolor="none")
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_xlabel("Piksel Değeri")
    ax.set_ylabel("Frekans")
    ax.set_xlim(0, 255)
    ax.grid(True, linestyle="--", alpha=0.4)

plt.tight_layout()
plt.savefig("histogram_karsilastirma.png", dpi=150, bbox_inches="tight")
print("  [+] Histogram paneli kaydedildi: histogram_karsilastirma.png")

# ─────────────────────────────────────────────
# 8) GÖRSELLEŞTİRME — Çubuk Grafik (Metrikler)
# ─────────────────────────────────────────────
fig3, axes3 = plt.subplots(1, 3, figsize=(15, 5))
fig3.suptitle("Filtre Performans Metrikleri", fontsize=13, fontweight="bold")

filtreler = ["Ortalama\n(5×5)", "Medyan\n(3×3)", "Gaussian\n(5×5,σ=1)"]
bar_colors = ["tomato", "seagreen", "darkorange"]

# PSNR
axes3[0].bar(filtreler, [psnr_mean, psnr_median, psnr_gaussian], color=bar_colors, edgecolor="black", width=0.5)
axes3[0].set_title("PSNR (dB) — Yüksek = İyi", fontweight="bold")
axes3[0].set_ylabel("dB")
axes3[0].set_ylim(0, max(psnr_mean, psnr_median, psnr_gaussian) * 1.15)
for i, v in enumerate([psnr_mean, psnr_median, psnr_gaussian]):
    axes3[0].text(i, v + 0.3, f"{v:.2f}", ha="center", fontweight="bold")

# SSIM
axes3[1].bar(filtreler, [ssim_mean, ssim_median, ssim_gaussian], color=bar_colors, edgecolor="black", width=0.5)
axes3[1].set_title("SSIM — Yüksek = İyi", fontweight="bold")
axes3[1].set_ylabel("SSIM Skoru")
axes3[1].set_ylim(0, 1.1)
for i, v in enumerate([ssim_mean, ssim_median, ssim_gaussian]):
    axes3[1].text(i, v + 0.01, f"{v:.4f}", ha="center", fontweight="bold")

# Kenar Koruma
axes3[2].bar(filtreler, [ks_mean, ks_median, ks_gaussian], color=bar_colors, edgecolor="black", width=0.5)
axes3[2].set_title("Kenar Koruma Oranı (%)", fontweight="bold")
axes3[2].set_ylabel("%")
axes3[2].set_ylim(0, 120)
for i, v in enumerate([ks_mean, ks_median, ks_gaussian]):
    axes3[2].text(i, v + 1, f"%{v:.1f}", ha="center", fontweight="bold")

plt.tight_layout()
plt.savefig("metrik_grafik.png", dpi=150, bbox_inches="tight")
print("  [+] Metrik grafik kaydedildi: metrik_grafik.png")

plt.show()
print("\n  ✓ Tüm analizler tamamlandı.")
