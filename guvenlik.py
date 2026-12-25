"""Polyline parçaları ve 1x1 kapalı kare engeller arasında geometrik mesafe.

Eğri yaklaşımının hata sınırı dogrulama.py içinde ayrıca değerlendirilir.
"""
import math


def nokta_kare_mesafesi(p, kare):
    return math.hypot(max(abs(p[0]-kare[0])-.5,0),
                      max(abs(p[1]-kare[1])-.5,0))


def nokta_segment_mesafesi(p, a, b):
    vx,vy=b[0]-a[0],b[1]-a[1]
    ll=vx*vx+vy*vy
    if ll == 0:
        return math.dist(p,a)
    t=max(0,min(1,((p[0]-a[0])*vx+(p[1]-a[1])*vy)/ll))
    return math.hypot(p[0]-a[0]-t*vx,p[1]-a[1]-t*vy)


def segment_kare_kesisir(a,b,kare):
    """Liang-Barsky segment-kare kesişim testi (kenarlar dahil)."""
    xmin, xmax=kare[0]-.5,kare[0]+.5
    ymin, ymax=kare[1]-.5,kare[1]+.5
    dx,dy=b[0]-a[0],b[1]-a[1]
    lo,hi=0.0,1.0
    for p,q in ((-dx,a[0]-xmin),(dx,xmax-a[0]),(-dy,a[1]-ymin),(dy,ymax-a[1])):
        if abs(p)<1e-14:
            if q<0:
                return False
        else:
            r=q/p
            if p<0:
                lo=max(lo,r)
            else:
                hi=min(hi,r)
            if lo>hi:
                return False
    return True


def segment_kare_mesafesi(a,b,kare):
    if segment_kare_kesisir(a,b,kare):
        return 0.0
    ex,ey=kare
    koseler=[(ex-.5,ey-.5),(ex-.5,ey+.5),(ex+.5,ey-.5),(ex+.5,ey+.5)]
    return min(nokta_kare_mesafesi(a,kare),nokta_kare_mesafesi(b,kare),
               *(nokta_segment_mesafesi(p,a,b) for p in koseler))


def minimum_engel_mesafesi(rota,engeller):
    if not rota or len(rota)<2:
        return float('nan'),None
    if not engeller:
        return float('inf'),None
    minimum=float('inf')
    yakin=None
    for a,b in zip(rota,rota[1:]):
        # Distance between the segment bounding box and the obstacle is a
        # lower bound. Skip exact intersection tests that cannot improve the minimum.
        x0, x1 = sorted((a[0], b[0]))
        y0, y1 = sorted((a[1], b[1]))
        for kare in engeller:
            x, y = kare
            if (x < x0 - .5 - minimum or x > x1 + .5 + minimum or
                    y < y0 - .5 - minimum or y > y1 + .5 + minimum):
                continue
            d=segment_kare_mesafesi(a,b,kare)
            if d<minimum:
                minimum=d
                yakin=kare
    return minimum,yakin
