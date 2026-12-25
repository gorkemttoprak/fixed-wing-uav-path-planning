"""Köşeleri kuadratik Bézier parçalarıyla yumuşatma; yalnızca geometrik model."""
import math


def uzunluk(rota):
    return sum(math.dist(a, b) for a, b in zip(rota, rota[1:]))


def koseleri_bul(rota):
    """Ardışık aynı yönlü hücreleri kaldırarak düz çizgi köşelerini döndür."""
    if len(rota) <= 2:
        return list(rota)
    koseler = [rota[0]]
    for a, b, c in zip(rota, rota[1:], rota[2:]):
        v1 = (b[0] - a[0], b[1] - a[1])
        v2 = (c[0] - b[0], c[1] - b[1])
        if v1 != v2:
            koseler.append(b)
    koseler.append(rota[-1])
    return koseler


def yumusat(rota, d=0.60, ornek=100):
    """(polyline, minimum Bézier yarıçapı, açıklama).

    Bağlantı doğruları ve köşeler arasındaki sıra korunur. Komşu dönüşlerin
    giriş-çıkış bölgeleri örtüşüyorsa geçersiz uyarısı verir.
    """
    if not isinstance(ornek, int) or ornek < 1:
        raise ValueError("Use at least one chord per turn")
    if not math.isfinite(d):
        raise ValueError("The trim distance must be finite")
    if not rota:
        return [], float('nan'), 'Rota bulunamadi'
    if d <= 0:
        return [], float('nan'), 'Yumusatma mesafesi pozitif olmali'
    koseler = koseleri_bul(rota)
    if len(koseler) <= 2:
        return [(float(x),float(y)) for x,y in koseler], float('inf'), 'Donus yok'

    # Her iç köşenin iki yanından d birim kullanacağız.
    # Aynı doğru parçasının iki ucunda dönüş varsa toplam 2d uzunluğa sığmalı.
    uzunluklar = [math.dist(a,b) for a,b in zip(koseler,koseler[1:])]
    for i, l in enumerate(uzunluklar):
        gerekli = d * ((i > 0) + (i < len(uzunluklar)-1))
        if l < gerekli - 1e-9:
            return [], float('nan'), f'Donusler cok yakin: {i+1}. duz parca {l:.2f}, gereken {gerekli:.2f}'

    p = [(float(koseler[0][0]),float(koseler[0][1]))]
    min_r = float('inf')
    for i in range(1,len(koseler)-1):
        a, b, c = koseler[i-1:i+2]
        la = math.dist(a,b)
        lb = math.dist(b,c)
        u = ((b[0]-a[0])/la,(b[1]-a[1])/la)
        v = ((c[0]-b[0])/lb,(c[1]-b[1])/lb)
        # 4-yönlü ızgara için 90 derece dönüş veya dönüşsüz beklenir.
        if abs(u[0]*v[0]+u[1]*v[1]) > 1e-8:
            return [], float('nan'), 'Beklenmeyen donus acisi'
        p0=(b[0]-d*u[0],b[1]-d*u[1])
        p2=(b[0]+d*v[0],b[1]+d*v[1])
        if math.dist(p[-1],p0)>1e-10:
            p.append(p0)
        # Bézier B(t)=(1-t)^2 P0+2(1-t)t P1+t^2 P2
        for j in range(1,ornek+1):
            t=j/ornek
            p.append(((1-t)**2*p0[0]+2*(1-t)*t*b[0]+t*t*p2[0],
                      (1-t)**2*p0[1]+2*(1-t)*t*b[1]+t*t*p2[1]))
        # 90° dönüşlerde bu Bézier geometrisinin en küçük yarıçapı
        min_r = min(min_r,d/math.sqrt(2))
    if math.dist(p[-1],koseler[-1])>1e-10:
        p.append((float(koseler[-1][0]),float(koseler[-1][1])))
    return p, min_r, 'OK'


def gerekli_yaricap(hiz, yatis_derece):
    if hiz <= 0 or not (0 < yatis_derece < 90):
        raise ValueError('Hiz pozitif, yatis acisi 0 ile 90 arasinda olmali')
    return hiz*hiz/(9.81*math.tan(math.radians(yatis_derece)))
