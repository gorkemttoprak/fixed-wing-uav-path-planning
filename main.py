"""Bu dosyayi calistirin: harita/algoritma sec, karsilastir, CSV ve PNG kaydet."""
import csv
import statistics
import time
from pathlib import Path
from datetime import datetime

from algoritmalar import rota_bul
from haritalar import (haritalari_olustur, GENISLIK, YUKSEKLIK, BASLANGIC,
                       HEDEF, OLCEK_M, HIZ_M_S, MAKS_YATIS_DERECE)
from optimizasyon import (yumusat, uzunluk, koseleri_bul,
                          gerekli_yaricap)
from guvenlik import minimum_engel_mesafesi
from dogrulama import geometrik_dogrula
from gorsellestirme import goster


def secim(metin,varsayilan,minimum,maksimum):
    giris=input(f'{metin} [{varsayilan}]: ').strip()
    if not giris:
        return varsayilan
    try:
        sayi=int(giris)
    except ValueError:
        print('Gecersiz secim, varsayilan kullanildi.')
        return varsayilan
    return sayi if minimum<=sayi<=maksimum else varsayilan


def parametre(metin,varsayilan,alt,ust):
    giris=input(f'{metin} [{varsayilan}]: ').strip().replace(',','.')
    try:
        val=float(giris) if giris else varsayilan
    except ValueError:
        val=varsayilan
    if not alt<=val<=ust:
        print('Deger aralik disi, varsayilan kullanildi.')
        return varsayilan
    return val


def calistir():
    senaryolar=haritalari_olustur()
    adlar=list(senaryolar)
    print('\n==== IHA ROTA PLANLAMA - GENEL SIMULATOR ====')
    for i,ad in enumerate(adlar,1):
        print(f'{i}. {ad}')
    s=secim('Senaryo numarasi',2,1,len(adlar))
    ad=adlar[s-1]
    engeller=senaryolar[ad]
    print('\n1. Dijkstra\n2. A*\n3. Ikisini karsilastir')
    sec=secim('Algoritma secimi',3,1,3)
    algoritmalar=['Dijkstra','A*'] if sec==3 else (['Dijkstra'] if sec==1 else ['A*'])
    d=parametre('Bezier yumusatma mesafesi (harita birimi)',0.60,0.01,3)
    sinir=parametre('Gerekli engel mesafesi (metre)',20.0,0,300)
    ihtiyac=gerekli_yaricap(HIZ_M_S,MAKS_YATIS_DERECE)

    cikti=Path(__file__).resolve().parent/'ciktilar'
    cikti.mkdir(exist_ok=True)
    print('\nSenaryo:',ad,'| Engel hucre:',len(engeller))
    print(f'Sabit hiz {HIZ_M_S} m/s, azami yatis {MAKS_YATIS_DERECE} derece, 1 birim {OLCEK_M:.0f} m')
    print(f'Gerekli yaricap {ihtiyac:.2f} m | Gereken engel mesafesi {sinir:.2f} m')
    print('Not: Basitlestirilmis 2B geometrik simülasyon, ucus guvenligi kaniti degildir.\n')

    sonuclar={}
    satirlar=[]
    for algoritma in algoritmalar:
        rota,hucre=rota_bul(algoritma,BASLANGIC,HEDEF,GENISLIK,YUKSEKLIK,engeller)
        # Tek çalıştırmanın sapmalarına karşı tekrarlı ölçüm (ısınma dahil değildir)
        for _ in range(5):
            rota_bul(algoritma,BASLANGIC,HEDEF,GENISLIK,YUKSEKLIK,engeller)
        sure=[]
        for _ in range(100):
            t=time.perf_counter()
            rota_bul(algoritma,BASLANGIC,HEDEF,GENISLIK,YUKSEKLIK,engeller)
            sure.append(1000*(time.perf_counter()-t))
        medyan_ms=statistics.median(sure)
        if rota is None:
            print(algoritma,': Rota bulunamadi.')
            continue
        yumusak,min_r_birim,mesaj=yumusat(rota,d)
        orijinal=uzunluk(rota)
        if not yumusak:
            durum='YUMUSATMA GECERSIZ'
            sm_len=None
            R=None
            engel=None
            engel_ok=False
            donus_ok=False
        else:
            sm_len=uzunluk(yumusak)
            R=min_r_birim*OLCEK_M
            en_kucuk,_=minimum_engel_mesafesi(yumusak,engeller)
            engel=en_kucuk*OLCEK_M
            engel_ok=(engel>=sinir-1e-9)
            donus_ok=(R>=ihtiyac-1e-9)
            dogrulama = geometrik_dogrula(rota, engeller, d, sinir, ornek=400)
            durum = ('DOGRULANDI' if donus_ok and dogrulama['durum']=='DOGRULANDI'
                     else 'KOSUL YETERSIZ' if not donus_ok or dogrulama['durum']=='YETERSIZ'
                     else 'SINIRDA / DOGRULANAMADI')
        donus=len(koseleri_bul(rota))-2
        print(f'=== {algoritma} ===')
        print(f'Rota {orijinal:.3f} birim | Donus {donus} | Incelenen hucre {hucre} | Medyan {medyan_ms:.4f} ms')
        if not yumusak:
            print('Yumusatma reddedildi:',mesaj)
        else:
            print(f'Yumusatilmis {sm_len:.3f} birim | Yaricap {R:.2f} m | Engel mesafesi {engel:.2f} m')
            print('Donus kosulu:', 'UYGUN' if donus_ok else 'YETERSIZ',
                  '| Ilk ornekleme:', 'UYGUN' if engel_ok else 'YETERSIZ')
            print(f'Dogrulama N=400 | Engel mesafesi alt/ust: '
                  f'{dogrulama["alt_m"]:.5f} / {dogrulama["ust_m"]:.5f} m'
                  f' | Sonuc: {durum}')
        print()
        sonuclar[algoritma]={'rota':rota,'yumusak':yumusak,'hucre':hucre,'durum':durum}
        satirlar.append([ad,algoritma,len(engeller),orijinal,donus,hucre,
                         round(medyan_ms,5),d,round(sm_len,4) if sm_len is not None else '',
                         round(R,2) if R is not None else '',
                         round(engel,2) if engel is not None else '',durum])
    if not sonuclar:
        return

    # Uygun olmayan rotalarda alternatif guzergah aramasini otomatik baslat.
    # Tek bir arama yeterli: adaylar secilen algoritmadan bagimsiz
    # yon-duyarli A* ile uretilecek ve ayni geometrik kosullarla sinanacak.
    basarisizlar = [ad0 for ad0, veri in sonuclar.items()
                    if veri['durum'] != 'DOGRULANDI']
    if basarisizlar:
        print('Geometrik kosul dogrulanamadi veya yetersiz:', ', '.join(basarisizlar))
        print('Otomatik alternatif guzergah aramasi baslatiliyor...')
        from otomatik_entegre import otomatik_ara_ve_kaydet
        ilk = 'A*' if 'A*' in sonuclar else next(iter(sonuclar))
        otomatik_ara_ve_kaydet(
            ad, engeller, sinir,
            sonuclar[ilk]['rota'], sonuclar[ilk]['yumusak'], cikti
        )
    else:
        print('Secilen algoritmalarin geometrik kosullari dogrulandi; alternatif arama gerekmiyor.')
    csv_yol=cikti/'sonuclar_dogrulama_gecmisi.csv'
    dosya_var=csv_yol.exists()
    an=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(csv_yol,'a',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f)
        if not dosya_var:
            writer.writerow(['Zaman','Istenen_guvenlik_m','Senaryo','Algoritma','Engel_hucresi',
                             'Ham_rota_birim','Donus','Incelenen_hucre','Medyan_ms','Bezier_d',
                             'Yumusak_rota_birim','Min_yaricap_m','Min_engel_mesafesi_m','Durum'])
        for satir in satirlar:
            writer.writerow([an,sinir]+satir)
    print('Deney gecmisi CSV:',csv_yol)
    damga=datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    png=cikti/f'rota_{s}_{sec}_{damga}.png'
    print('Grafik kaydedilecek:',png)
    goster(ad,sonuclar,engeller,BASLANGIC,HEDEF,GENISLIK,YUKSEKLIK,png)


if __name__=='__main__':
    try:
        calistir()
    except (EOFError,KeyboardInterrupt):
        print('\nIslem iptal edildi.')
