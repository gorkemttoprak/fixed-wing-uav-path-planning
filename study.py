"""Regenerate the deterministic CSV tables and provide data for the replays."""
import csv
from pathlib import Path

from algoritmalar import rota_bul
from dogrulama import geometrik_dogrula
from haritalar import (BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK, OLCEK_M,
                       HIZ_M_S, MAKS_YATIS_DERECE, haritalari_olustur)
from optimizasyon import gerekli_yaricap, koseleri_bul, uzunluk
from otomatik_entegre import adaylari_ara

OUT = Path(__file__).resolve().parent / "results"
MAPS = haritalari_olustur()
TWO = "Iki duvar"
NARROW = "Zigzag - dar gecit"
WIDE = "Zigzag - genis gecit"
LIMITS = {NARROW: 50, WIDE: 55}
RADIUS = gerekli_yaricap(HIZ_M_S, MAKS_YATIS_DERECE)


def search(name, method):
    trace = []
    route, count = rota_bul(method, BASLANGIC, HEDEF, GENISLIK, YUKSEKLIK,
                            MAPS[name], trace=trace)
    if route is None or len(trace) != count:
        raise RuntimeError(f"Unexpected result on {name}")
    return route, trace


def measure(name, route, trim):
    report = geometrik_dogrula(route, MAPS[name], trim, LIMITS[name], 400)
    if not report["nokta"]:
        raise ValueError(report["aciklama"])
    report["length_m"] = uzunluk(report["nokta"]) * OLCEK_M
    report["trim"] = trim
    report["steps"] = len(route) - 1
    return report


def compare(sweep=None):
    if sweep is None:
        sweep = adaylari_ara(MAPS[WIDE], LIMITS[WIDE])
    pick = sweep["secilen"]
    if pick is None:
        raise RuntimeError("No wide-passage candidate passed")
    initial = measure(WIDE, search(WIDE, "A*")[0], 0.60)
    selected = measure(WIDE, pick["rota"], pick["d"])
    if selected["alt_m"] < LIMITS[WIDE] or selected["yaricap_m"] < RADIUS:
        raise RuntimeError("Selected candidate failed the 400-chord check")
    return initial, selected


def write(name, rows):
    with (OUT / name).open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run():
    OUT.mkdir(exist_ok=True)
    searches, candidates, checks = [], [], []
    for name in MAPS:
        for method in ("Dijkstra", "A*"):
            route, visited = search(name, method)
            searches.append(dict(scenario=name, method=method, steps=len(route)-1,
                                 expanded=len(visited), corners=koseleri_bul(route)))
    write("search.csv", searches)
    for name, limit in LIMITS.items():
        sweep = adaylari_ara(MAPS[name], limit)
        print(name, "raw routes", sweep["aday_sayisi"], "tested", len(sweep["testler"]),
              "pass", len(sweep["uygunlar"]), "borderline", len(sweep["sinirdakiler"]))
        for v in sweep["testler"]:
            candidates.append(dict(scenario=name, limit_m=limit, trim=v["d"],
                corners=koseleri_bul(v["rota"])[1:-1], length_m=round(v["uzunluk"]*OLCEK_M, 6),
                radius_m=round(v["R_m"], 6), lower_m=round(v["alt_m"], 6),
                upper_m=round(v["ust_m"], 6), clearance_check=v["dogrulama_durumu"],
                selected=v is sweep["secilen"]))
        if name == NARROW:
            pick = min(sweep["sinirdakiler"], key=lambda v: (v["uzunluk"], -v["engel_m"]))
            reports = [("borderline", measure(name, pick["rota"], pick["d"]))]
        else:
            reports = zip(("initial", "selected"), compare(sweep))
        for label, r in reports:
            checks.append(dict(scenario=name, route=label, trim=r["trim"], steps=r["steps"],
                length_m=round(r["length_m"], 6), radius_m=round(r["yaricap_m"], 6),
                clearance_m=round(r["poligon_m"], 6), lower_m=round(r["alt_m"], 6),
                upper_m=round(r["ust_m"], 6), clearance_check=r["durum"]))
    write("candidates.csv", candidates)
    write("validation.csv", checks)


if __name__ == "__main__":
    run()
