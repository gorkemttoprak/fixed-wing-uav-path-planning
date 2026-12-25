"""Dijkstra/A* tekrar edilebilir olcumleri, mevcut IHA projesine eklenecek dosya.

Calistirma: Bu dosyayi toplu_deneyler.py ile ayni klasore koyup calistirin.
Her senaryo/algoritma icin 5 bagimsiz tur x 200 zamanlama yapar.
Yalnizca rota_bul() fonksiyonunun suresini olcer.
"""
import csv
import random
import statistics
import time
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from algoritmalar import rota_bul
from haritalar import haritalari_olustur, BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK

TUR_SAYISI = 5
TUR_BASINA_OLCUM = 200
ISINMA = 15
ALGORITMALAR = ('Dijkstra', 'A*')
TOHUM = 20261028


def rota_cagir(algoritma, engeller):
    return rota_bul(algoritma, BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK, engeller)


def calistir():
    senaryolar = haritalari_olustur()
    rastgele = random.Random(TOHUM)
    sonuclar = []
    referans = {}
    print('=== TEKRARLANABILIR PERFORMANS TESTI ===')
    print(f'{TUR_SAYISI} bagimsiz tur x {TUR_BASINA_OLCUM} olcum = '
          f'{TUR_SAYISI * TUR_BASINA_OLCUM} zamanlama / senaryo / algoritma')
    print('Olculen bolum: SADECE rota_bul() fonksiyonu.\n')

    for tur in range(1, TUR_SAYISI + 1):
        isler = [(s, a) for s in senaryolar for a in ALGORITMALAR]
        rastgele.shuffle(isler)
        print(f'--- Tur {tur}/{TUR_SAYISI} ---')
        for senaryo, algoritma in isler:
            engeller = senaryolar[senaryo]
            for _ in range(ISINMA):
                rota_cagir(algoritma, engeller)
            sureler = []
            for _ in range(TUR_BASINA_OLCUM):
                bas = time.perf_counter_ns()
                rota, ziyaret = rota_cagir(algoritma, engeller)
                sureler.append((time.perf_counter_ns() - bas) / 1_000_000)
            anahtar = (senaryo, algoritma)
            imza = (len(rota) - 1 if rota else None, ziyaret)
            if anahtar in referans and referans[anahtar] != imza:
                raise RuntimeError(f'Rota/ziyaret sayisi degisti: {anahtar}')
            referans[anahtar] = imza
            kayit = {
                'Tur': tur, 'Senaryo': senaryo, 'Algoritma': algoritma,
                'Rota_uzunlugu_birim': imza[0] if imza[0] is not None else '',
                'Incelenen_hucre': ziyaret,
                'Medyan_ms': round(statistics.median(sureler), 6),
                'Ortalama_ms': round(statistics.mean(sureler), 6),
                'Standart_sapma_ms': round(statistics.stdev(sureler), 6),
                'Min_ms': round(min(sureler), 6),
                'Maks_ms': round(max(sureler), 6),
                'Olcum_sayisi': len(sureler),
            }
            sonuclar.append(kayit)
            print(f'{senaryo:23s} | {algoritma:8s} | '
                  f'medyan={kayit["Medyan_ms"]:.4f} ms')

    ozet = []
    for senaryo in senaryolar:
        for algoritma in ALGORITMALAR:
            satirlar = [r for r in sonuclar if r['Senaryo'] == senaryo and r['Algoritma'] == algoritma]
            medyanlar = [r['Medyan_ms'] for r in satirlar]
            ozet.append({
                'Senaryo': senaryo, 'Algoritma': algoritma,
                'Tur_sayisi': TUR_SAYISI,
                'Toplam_olcum': TUR_SAYISI * TUR_BASINA_OLCUM,
                'Turlar_arasi_medyan_ms': round(statistics.median(medyanlar), 6),
                'Tur_medyan_std_ms': round(statistics.stdev(medyanlar), 6),
                'En_kucuk_tur_medyani_ms': round(min(medyanlar), 6),
                'En_buyuk_tur_medyani_ms': round(max(medyanlar), 6),
                'Incelenen_hucre': referans[(senaryo, algoritma)][1],
                'Ham_rota_birim': referans[(senaryo, algoritma)][0],
            })
    out = Path(__file__).resolve().parent / 'ciktilar'
    out.mkdir(exist_ok=True)
    zaman = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    ayrinti = out / f'performans_5_tur_ayrinti_{zaman}.csv'
    ozet_csv = out / f'performans_5_tur_ozet_{zaman}.csv'
    for path, rows in [(ayrinti, sonuclar), (ozet_csv, ozet)]:
        with path.open('w', encoding='utf-8-sig', newline='') as f:
            yazici = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            yazici.writeheader()
            yazici.writerows(rows)

    labels = list(senaryolar)
    xs = list(range(len(labels)))
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    for idx, algoritma in enumerate(ALGORITMALAR):
        vals = [next(r for r in ozet if r['Senaryo']==s and r['Algoritma']==algoritma) for s in labels]
        y = [r['Turlar_arasi_medyan_ms'] for r in vals]
        e = [r['Tur_medyan_std_ms'] for r in vals]
        bars = ax.bar([x + (-.19 if idx == 0 else .19) for x in xs], y,
                      width=.36, label=algoritma, yerr=e, capsize=4)
        ax.bar_label(bars, fmt='%.3f', padding=5, fontsize=9)
    ax.set_xticks(xs, labels, rotation=12, ha='right')
    ax.set_ylabel('Tur medyanlarinin medyani (ms)')
    ax.set_title('Dijkstra ve A* - 5 tur / senaryo (hata cubugu: tur medyanlarinin std)')
    ax.grid(axis='y', alpha=.2)
    ax.legend()
    fig.tight_layout()
    grafik = out / f'performans_5_tur_grafik_{zaman}.png'
    fig.savefig(grafik, dpi=180)
    plt.close(fig)

    print('\n=== 5 TURUN OZETI ===')
    for r in ozet:
        print(f'{r["Senaryo"]:23s} | {r["Algoritma"]:8s} | '
              f'medyan={r["Turlar_arasi_medyan_ms"]:.4f} ms | '
              f'turlar arasi std={r["Tur_medyan_std_ms"]:.4f} ms')
    print('\nKaydedildi:')
    print(ayrinti)
    print(ozet_csv)
    print(grafik)
    print('\nNOT: Hata cubugu guven araligi degildir; tur medyanlarinin standart sapmasidir.')
    print('NOT: Bu yalnizca rota arama zamanidir; genel planlayici veya ucus modeli suresi degildir.')


if __name__ == '__main__':
    calistir()
