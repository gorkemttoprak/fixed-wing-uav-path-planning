"""Hizli dogrulama: python testler.py"""
import math
from algoritmalar import rota_bul
from haritalar import haritalari_olustur, BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK
from optimizasyon import yumusat, koseleri_bul, gerekli_yaricap
from guvenlik import minimum_engel_mesafesi, segment_kare_mesafesi


def test():
    h=haritalari_olustur()
    for ad,engeller in h.items():
        hesap=[]
        for algoritma in ('Dijkstra','A*'):
            rota,hucre=rota_bul(algoritma,BASLANGIC,HEDEF,GENISLIK,YUKSEKLIK,engeller)
            assert rota is not None and rota[0]==BASLANGIC and rota[-1]==HEDEF
            assert all(p not in engeller for p in rota)
            hesap.append(len(rota))
            sm,r,mesaj=yumusat(rota,0.60)
            if sm:
                assert sm[0] == BASLANGIC and sm[-1] == HEDEF
                min_clear,_=minimum_engel_mesafesi(sm,engeller)
                assert min_clear >= 0
        assert hesap[0]==hesap[1],(ad,hesap)
    assert abs(gerekli_yaricap(15,30)-39.727)<0.01
    assert segment_kare_mesafesi((0,0),(2,0),(1,0)) == 0.0
    assert abs(segment_kare_mesafesi((0,2),(2,2),(1,0))-1.5)<1e-10
    # Yakin kose durumunda d=0.6 sirasiz/ortusen egri yapamaz.
    t=[(0,0),(0,1),(1,1),(1,2)]
    yeni,_,uyari=yumusat(t,0.6)
    assert not yeni and 'cok yakin' in uyari
    print('TESTLER BASARILI: Haritalar, arama, yumuşatma ve engel geometrisi')


if __name__=='__main__':
    test()
