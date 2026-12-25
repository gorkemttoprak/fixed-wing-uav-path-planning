"""Birim ızgaradaki deney haritaları (1 hücre = 100 m varsayımı)."""

GENISLIK = 20
YUKSEKLIK = 20
BASLANGIC = (0, 0)
HEDEF = (19, 19)
OLCEK_M = 100.0
HIZ_M_S = 15.0
MAKS_YATIS_DERECE = 30.0


def haritalari_olustur():
    return {
        "Engelsiz": set(),
        "Iki duvar": (
            {(7, y) for y in range(20) if y != 10}
            | {(13, y) for y in range(5, 20) if y != 15}
        ),
        "Zigzag - dar gecit": (
            {(5, y) for y in range(20) if y != 3}
            | {(10, y) for y in range(20) if y != 16}
            | {(15, y) for y in range(20) if y != 3}
        ),
        "Zigzag - genis gecit": (
            {(5, y) for y in range(20) if y not in (2, 3, 4)}
            | {(10, y) for y in range(20) if y not in (15, 16, 17)}
            | {(15, y) for y in range(20) if y not in (2, 3, 4)}
        ),
    }
