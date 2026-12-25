"""Bitirme projesi yazilimi icin hizli ve tekrar edilebilir son kontrol.

Bu dosya, kullanici girdisi istemez; internet veya harici donanim kullanmaz.
Ornek senaryolardaki bilinen algoritma ve 2B geometri sonuclarini denetler.
"""

from algoritmalar import rota_bul
from dogrulama import geometrik_dogrula
from haritalar import BASLANGIC, GENISLIK, HEDEF, YUKSEKLIK, haritalari_olustur
from optimizasyon import gerekli_yaricap
from otomatik_entegre import adaylari_ara

BEKLENEN = {
    'Engelsiz': (38, 400, 39),
    'Iki duvar': (38, 362, 122),
    'Zigzag - dar gecit': (64, 343, 268),
    'Zigzag - genis gecit': (60, 349, 267),
}


def calistir():
    print('=== IHA BITIRME - SON YAZILIM KONTROLU ===')
    haritalar = haritalari_olustur()
    assert set(haritalar) == set(BEKLENEN), 'Harita listesi degismis'
    for ad, engeller in haritalar.items():
        beklenen_uzunluk, d_hucre, a_hucre = BEKLENEN[ad]
        for algoritma, beklenen_hucre in [('Dijkstra', d_hucre), ('A*', a_hucre)]:
            rota, ziyaret = rota_bul(algoritma, BASLANGIC, HEDEF,
                                    GENISLIK, YUKSEKLIK, engeller)
            assert rota is not None and rota[0] == BASLANGIC and rota[-1] == HEDEF
            assert len(rota)-1 == beklenen_uzunluk, (ad, algoritma, 'Rota uzunlugu degisti')
            assert ziyaret == beklenen_hucre, (ad, algoritma, 'Incelenen hucre degisti')
            assert all(p not in engeller for p in rota)
        print(f'[OK] {ad}: ham rota uzunlugu {beklenen_uzunluk}')

    dar = haritalar['Zigzag - dar gecit']
    test_dar = adaylari_ara(dar, 50.0)
    assert len(test_dar['uygunlar']) == 0
    assert len(test_dar['sinirdakiler']) == 21
    print('[OK] Dar gecit, 50 m: sinirda adaylar dogrulanmis sayilmadi')

    genis = haritalar['Zigzag - genis gecit']
    test_genis = adaylari_ara(genis, 55.0)
    assert len(test_genis['uygunlar']) == 21
    secilen = test_genis['secilen']
    assert secilen is not None
    rapor = geometrik_dogrula(secilen['rota'], genis, secilen['d'], 55.0, 400)
    assert rapor['durum'] == 'DOGRULANDI'
    assert rapor['alt_m'] >= 55.0
    assert rapor['yaricap_m'] >= gerekli_yaricap(15, 30)
    print(f'[OK] Genis gecit, 55 m: alt sinir {rapor["alt_m"]:.5f} m')

    print('\nSONUC: TUM YAZILIM KONTROLLERI BASARILI')
    print('KAPSAM: Bu testler yalnizca 2B geometri ve tanimli deney senaryolaridir.')
    print('Gercek sabit kanatli IHA ucus dinamiklerinin veya ucus guvenliginin kaniti degildir.')


if __name__ == '__main__':
    calistir()
