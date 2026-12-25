"""Sinirli rota aramasi ve matematiksel hata payli geometrik kontrol."""
import csv
import math
from datetime import datetime
from pathlib import Path

from algoritmalar import rota_bul
from haritalar import BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK, OLCEK_M, HIZ_M_S, MAKS_YATIS_DERECE
from optimizasyon import koseleri_bul, uzunluk, gerekli_yaricap
from otomatik_rota_arama import alternatif_rota, hesapla, D_DEGERLERI
from dogrulama import geometrik_dogrula
from gorsellestirme import goster_alternatif


def ilk_dogrulama(v, esik_m):
    """hesapla() N=100 kiris orneklemesini yapmis; tekrar hesaplamadan
    konservatif alt/ust uzaklik siniri hesaplanabilir."""
    n = 100
    hata = math.sqrt(2) * v['d'] * OLCEK_M / (4*n*n) if v['donus'] else 0.0
    alt = max(0.0, v['engel_m'] - hata)
    ust = v['engel_m'] + hata
    if alt >= esik_m:
        durum = 'DOGRULANDI'
    elif ust < esik_m:
        durum = 'YETERSIZ'
    else:
        durum = 'SINIRDA / DOGRULANAMADI'
    return alt, ust, durum


def adaylari_ara(engeller, sinir, d_degerleri=D_DEGERLERI):
    """Tum olasi rotalar degil, farkli agirliklarla bulunan adaylar taranir."""
    gerekli_r = gerekli_yaricap(HIZ_M_S, MAKS_YATIS_DERECE)
    aday_rotalar = []
    gorulen = set()

    def ekle(rota):
        if rota is not None and tuple(rota) not in gorulen:
            gorulen.add(tuple(rota))
            aday_rotalar.append(rota)

    for ad in ('Dijkstra', 'A*'):
        rota, _ = rota_bul(ad, BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK, engeller)
        ekle(rota)

    for duz_guvenlik_cezasi in (0.0, 1.0, 2.0):
        for donus_cezasi in (0.0, 0.1, 1.0, 3.0):
            for yakin_donus_cezasi in (0.0, 1.0, 3.0, 10.0):
                ekle(alternatif_rota(engeller, donus_cezasi, yakin_donus_cezasi,
                                     duz_guvenlik_cezasi=duz_guvenlik_cezasi))

    testler = []
    for rota in aday_rotalar:
        for d in d_degerleri:
            v = hesapla(rota, d, engeller, gerekli_r)
            if v is None:  # Donus yaricapi veya yumusatma yetersiz
                continue
            alt, ust, durum = ilk_dogrulama(v, sinir)
            v['alt_m'] = alt
            v['ust_m'] = ust
            v['dogrulama_durumu'] = durum
            testler.append(v)

    # N=100 alt siniriyla matematiksel olarak dogrulanmis adaylar.
    uygunlar = [v for v in testler if v['dogrulama_durumu']=='DOGRULANDI']
    sinirdakiler = [v for v in testler if v['dogrulama_durumu']=='SINIRDA / DOGRULANAMADI']
    secilen = min(uygunlar, key=lambda v: (v['uzunluk'], -v['alt_m'])) if uygunlar else None
    return {'aday_sayisi': len(aday_rotalar), 'testler': testler,
            'uygunlar': uygunlar, 'sinirdakiler': sinirdakiler, 'secilen': secilen}


def otomatik_ara_ve_kaydet(senaryo, engeller, sinir, eski_rota, eski_yumusak, cikti):
    print('\n===== OTOMATIK ALTERNATIF ROTA ARAMA =====')
    print('Senaryo:', senaryo)
    print(f'Istenen engele uzaklik: {sinir:.2f} m')
    sonuc = adaylari_ara(engeller, sinir)
    print('Benzersiz ham rota adayi:', sonuc['aday_sayisi'])
    print('Donus yaricapi uygun kombinasyon:', len(sonuc['testler']))
    print('N=100 ile geometrik mesafesi DOGRULANAN kombinasyon:', len(sonuc['uygunlar']))
    print('SINIRDA / DOGRULANAMAYAN kombinasyon:', len(sonuc['sinirdakiler']))

    cikti = Path(cikti)
    cikti.mkdir(parents=True, exist_ok=True)
    damga = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    yol = cikti / f'dogrulanmis_adaylar_{damga}.csv'
    with yol.open('w', newline='', encoding='utf-8-sig') as f:
        wr = csv.writer(f)
        wr.writerow(['Senaryo', 'Istenen_engel_m', 'Bezier_d', 'Ham_uzunluk_birim',
                     'Yumusak_uzunluk_birim', 'Donus_sayisi', 'Min_yaricap_m',
                     'N100_poligon_mesafe_m', 'Mesafe_alt_sinir_m', 'Mesafe_ust_sinir_m',
                     'Geometrik_dogrulama', 'Donus_koordinatlari'])
        for v in sonuc['testler']:
            wr.writerow([senaryo, sinir, v['d'], round(uzunluk(v['rota']),4),
                         round(v['uzunluk'],4), v['donus'], round(v['R_m'],4),
                         round(v['engel_m'],5), round(v['alt_m'],5), round(v['ust_m'],5),
                         v['dogrulama_durumu'], str(koseleri_bul(v['rota'])[1:-1])])
    print('Dogrulama aday tablosu:', yol)

    secilen = sonuc['secilen']
    if secilen is None:
        if sonuc['sinirdakiler']:
            aday = min(sonuc['sinirdakiler'], key=lambda v: (v['uzunluk'], -v['engel_m']))
            rapor = geometrik_dogrula(aday['rota'], engeller, aday['d'], sinir, 400)
            print('\n===== EN KISA SINIRDAKI ADAYIN HASSAS KONTROLU =====')
            print(f'Bezier d: {aday["d"]:.2f} | N=400 mesafe araligi: '
                  f'{rapor["alt_m"]:.5f} - {rapor["ust_m"]:.5f} m')
            print('Sonuc:', rapor['durum'])
            if rapor['durum']=='DOGRULANDI':
                secilen = aday
        if secilen is None:
            print('SONUC: Bu ornekleme hassasiyetinde hicbir aday kesin olarak dogrulanamadi.')
            print('Sinirda adaylar guvenli olarak sunulmaz; bu bir imkansizlik kaniti degildir.')
            return None

    # Secilen rotayi N=400 ile bir kez daha kontrol et.
    hassas = geometrik_dogrula(secilen['rota'], engeller, secilen['d'], sinir, 400)
    if hassas['durum'] != 'DOGRULANDI':
        print('SONUC: Secilen aday daha hassas kontrolde dogrulanamadi.')
        print('Alt sinir:', hassas['alt_m'], 'm; sinirda rota kabul edilmedi.')
        return None

    print('\n===== SECILEN DOGRULANMIS ADAY =====')
    print('Donus koordinatlari:', koseleri_bul(secilen['rota'])[1:-1])
    print(f'Bezier d: {secilen["d"]:.2f}')
    print(f'Ham rota: {uzunluk(secilen["rota"]):.3f} birim')
    print(f'Yumusatilmis rota: {secilen["uzunluk"]:.3f} birim')
    print(f'Minimum donus yaricapi: {secilen["R_m"]:.2f} m')
    print(f'Poligon engel mesafesi N=400: {hassas["poligon_m"]:.5f} m')
    print(f'Kesin geometrik alt sinir: {hassas["alt_m"]:.5f} m')
    print('SONUC: Modellenen 2B engeller ve Bezier egri yaklasimi icin DOGRULANDI.')
    print('Not: Gercek ucus guvenligi, tum rotalarin arastirilmasi ve dinamik uygunluk kanitlanmaz.')

    png = cikti / f'dogrulanmis_alternatif_{damga}.png'
    goster_alternatif(senaryo, engeller, eski_rota, eski_yumusak, secilen,
                      BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK, png)
    print('Karsilastirma grafigi:', png)
    return secilen
