"""4 komşulu kare ızgarada birim hareket maliyetiyle A* ve Dijkstra."""
import heapq


def rota_bul(ad, baslangic, hedef, genislik, yukseklik, engeller, *, trace=None):
    """Return path and expansion count. Optionally record queue removals after deduplication."""
    if not all(0 <= x < genislik and 0 <= y < yukseklik for x, y in (baslangic, hedef)):
        raise ValueError("Start and goal must lie inside the grid")
    if ad not in ("Dijkstra", "A*"):
        raise ValueError("Algoritma Dijkstra veya A* olmali")
    if baslangic in engeller or hedef in engeller:
        return None, 0

    def h(p):
        return (abs(p[0]-hedef[0]) + abs(p[1]-hedef[1])) if ad == "A*" else 0

    heap = [(h(baslangic), h(baslangic), 0, baslangic)]
    maliyet = {baslangic: 0}
    onceki = {}
    ziyaret = set()
    while heap:
        _, _, g, p = heapq.heappop(heap)
        if p in ziyaret or g != maliyet[p]:
            continue
        ziyaret.add(p)
        if trace is not None:
            trace.append(p)
        if p == hedef:
            rota = [p]
            while rota[-1] != baslangic:
                rota.append(onceki[rota[-1]])
            rota.reverse()
            return rota, len(ziyaret)
        x, y = p
        for k in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if not (0 <= k[0] < genislik and 0 <= k[1] < yukseklik):
                continue
            if k in engeller or k in ziyaret:
                continue
            yeni_g = g + 1
            if yeni_g < maliyet.get(k, float('inf')):
                maliyet[k] = yeni_g
                onceki[k] = p
                hk = h(k)
                heapq.heappush(heap, (yeni_g+hk, hk, yeni_g, k))
    return None, len(ziyaret)
