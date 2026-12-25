"""Otomatik aday rota arama (2B geometrik deney).

Mevcut moduler simulatorun diger dosyalarini degistirmez.
Engel yakininda donus yapmayi cezalandiran yon-duyarli A* ile
farkli adaylar bulur; Bezier yaricapi ve engel mesafesi ile sinar.
Tum olasi rotalari aramaz, gercek ucus guvenligini kanitlamaz.
"""
import heapq
from functools import lru_cache

from haritalar import BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK, OLCEK_M
from optimizasyon import yumusat, uzunluk, koseleri_bul
from guvenlik import minimum_engel_mesafesi, nokta_kare_mesafesi

D_DEGERLERI = (0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90)


def alternatif_rota(engeller, donus_cezasi, yakin_donus_cezasi, duz_guvenlik_cezasi=0.0):
    """Yon tutan A*: birim adim + donus/yakin-engel donusu cezasi.

    Ek guvenlik cezasi ile yalniz donuslerde degil, her adimda
    engel yakinligini maliyete ekleyerek genis gecit ortasini tesvik eder.
    Degisik agirliklar farkli uzunlukta da rotalar uretebilir.
    Bu fonksiyon yalnizca aday rotayi arar; son karar geometri
    kontrolleri ile verilir.
    """
    yonler = ((1, 0), (0, 1), (-1, 0), (0, -1))

    @lru_cache(maxsize=None)
    def nokta_uzakligi(x, y):
        return min((nokta_kare_mesafesi((x, y), e) for e in engeller),
                   default=float('inf'))

    s = (BASLANGIC[0], BASLANGIC[1], -1)
    onceki = {}
    en_iyi = {s: 0.0}
    sira = 0
    kuyruk = [(abs(s[0]-HEDEF[0])+abs(s[1]-HEDEF[1]), 0, s)]
    kapali = set()

    while kuyruk:
        _, _, mevcut = heapq.heappop(kuyruk)
        if mevcut in kapali:
            continue
        kapali.add(mevcut)
        x, y, onceki_yon = mevcut
        if (x, y) == HEDEF:
            rota = [(x, y)]
            while mevcut != s:
                mevcut = onceki[mevcut]
                rota.append((mevcut[0], mevcut[1]))
            return rota[::-1]

        for yeni_yon, (dx, dy) in enumerate(yonler):
            nx, ny = x+dx, y+dy
            if not (0 <= nx < GENISLIK and 0 <= ny < YUKSEKLIK):
                continue
            if (nx, ny) in engeller:
                continue
            donus = int(onceki_yon != -1 and onceki_yon != yeni_yon)
            # Engellerin yakininda yer alan donuslere ek maliyet.
            uzaklik = nokta_uzakligi(x, y)
            yakinlik = max(0.0, 2.5-uzaklik)
            sonraki_uzaklik = nokta_uzakligi(nx, ny)
            orta_hattan_sapma = max(0.0, 1.5-sonraki_uzaklik)
            adim_maliyeti = (1 + donus_cezasi*donus
                            + yakin_donus_cezasi*donus*yakinlik
                            + duz_guvenlik_cezasi*orta_hattan_sapma)
            aday_maliyet = en_iyi[mevcut] + adim_maliyeti
            komsu = (nx, ny, yeni_yon)
            if aday_maliyet + 1e-10 < en_iyi.get(komsu, float('inf')):
                en_iyi[komsu] = aday_maliyet
                onceki[komsu] = mevcut
                h = abs(nx-HEDEF[0]) + abs(ny-HEDEF[1])
                sira += 1
                heapq.heappush(kuyruk, (aday_maliyet+h, sira, komsu))
    return None


def hesapla(rota, d, engeller, gerekli_r):
    yumu, r_birim, mesaj = yumusat(rota, d)
    if not yumu:
        return None
    r_m = r_birim * OLCEK_M
    if r_m < gerekli_r:
        return None
    mesafe_birim, _ = minimum_engel_mesafesi(yumu, engeller)
    mesafe_m = mesafe_birim * OLCEK_M
    return {
        'rota': rota,
        'yumusak': yumu,
        'd': d,
        'uzunluk': uzunluk(yumu),
        'R_m': r_m,
        'engel_m': mesafe_m,
        'donus': len(koseleri_bul(rota))-2,
    }
