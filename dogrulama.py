"""2B poligon-kare mesafesi ve kuadratik Bezier yaklasim hata siniri.

Sonuc bir *geometrik model* sertifikasidir; ucus dinamiklerini, surekli
curvature/ivme kisitlarini veya seyrusefer belirsizligini kapsamaz.
"""
import math

from guvenlik import minimum_engel_mesafesi
from haritalar import OLCEK_M
from optimizasyon import koseleri_bul, yumusat


def geometrik_dogrula(rota, engeller, d, esik_m, ornek=400):
    """Engel uzakligi icin iki tarafli guvenli hata araligi hesaplar.

    Kuadratik Bezier'in N parcali kiris yaklasimiyla Hausdorff mesafesi
    en cok ||P0 - 2P1 + P2|| / (4 N^2). 90 derece esit d modelinde
    bu norm sqrt(2)*d'dir. Duz parcalarda hata sifirdir.
    Engel kumesine minimum mesafe 1-Lipschitz oldugundan sonuc
    [d_poligon-eps, d_poligon+eps] araligindadir.
    """
    nokta, yaricap_birim, mesaj = yumusat(rota, d, ornek=ornek)
    if not nokta:
        return {'durum': 'YUMUSATMA GECERSIZ', 'aciklama': mesaj,
                'alt_m': None, 'ust_m': None, 'poligon_m': None,
                'hata_m': None, 'yaricap_m': None, 'nokta': []}
    poligon_birim, _ = minimum_engel_mesafesi(nokta, engeller)
    donus_sayisi = max(0, len(koseleri_bul(rota))-2)
    hata_m = (math.sqrt(2) * d * OLCEK_M / (4 * ornek * ornek)
              if donus_sayisi else 0.0)
    poligon_m = poligon_birim * OLCEK_M
    alt_m = max(0.0, poligon_m-hata_m)
    ust_m = poligon_m+hata_m
    # Tolerans eklenmez: sinirda kalan aday dogrulandi denmez.
    if alt_m >= esik_m:
        durum = 'DOGRULANDI'
    elif ust_m < esik_m:
        durum = 'YETERSIZ'
    else:
        durum = 'SINIRDA / DOGRULANAMADI'
    return {'durum': durum, 'aciklama': '', 'alt_m': alt_m,
            'ust_m': ust_m, 'poligon_m': poligon_m, 'hata_m': hata_m,
            'yaricap_m': yaricap_birim * OLCEK_M, 'nokta': nokta,
            'ornek': ornek}
