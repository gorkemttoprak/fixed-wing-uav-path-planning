"""Boundary, regression and data consistency tests. Run with python -m unittest."""
import csv
import math
import random
import statistics
import unittest

from algoritmalar import rota_bul
from guvenlik import minimum_engel_mesafesi, segment_kare_mesafesi
from optimizasyon import yumusat
from study import MAPS, OUT, NARROW, WIDE, compare, measure, search, adaylari_ara


def read(name):
    with (OUT / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


class SearchTests(unittest.TestCase):
    def test_no_route(self):
        self.assertEqual(rota_bul("A*", (0, 0), (2, 0), 3, 1, {(1, 0)}), (None, 1))

    def test_blocked_goal(self):
        self.assertEqual(rota_bul("Dijkstra", (0, 0), (1, 0), 2, 1, {(1, 0)}), (None, 0))

    def test_zero_steps(self):
        self.assertEqual(rota_bul("A*", (0, 0), (0, 0), 1, 1, set()), ([(0, 0)], 1))

    def test_expansion_traces(self):
        for row in read("search.csv"):
            route, trace = search(row["scenario"], row["method"])
            self.assertEqual(len(route)-1, int(row["steps"]))
            self.assertEqual(len(set(trace)), len(trace))
            self.assertEqual(len(trace), int(row["expanded"]))
            self.assertEqual(trace[-1], route[-1])
            self.assertTrue(all(math.dist(a, b) == 1 for a, b in zip(route, route[1:])))

    def test_timing_tables(self):
        for prefix in ["timing", "rerun"]:
            rounds = read(prefix+"-rounds.csv")
            self.assertEqual(sum(int(r["Olcum_sayisi"]) for r in rounds), 8000)
            for row in read(prefix+"-summary.csv"):
                times = [float(r["Medyan_ms"]) for r in rounds
                         if all(row[k] == r[k] for k in ("Senaryo", "Algoritma"))]
                self.assertEqual(len(times), 5)
                self.assertAlmostEqual(statistics.median(times), float(row["Turlar_arasi_medyan_ms"]))
                path, trace = search(row["Senaryo"], row["Algoritma"])
                self.assertEqual((len(path)-1, len(trace)),
                                 (int(row["Ham_rota_birim"]), int(row["Incelenen_hucre"])))


class GeometryTests(unittest.TestCase):
    def test_distance_pruning(self):
        rng = random.Random(42)
        obstacles = MAPS[WIDE]
        for _ in range(100):
            points = [(rng.uniform(0, 19), rng.uniform(0, 19)) for _ in range(4)]
            exact = min(segment_kare_mesafesi(a, b, o) for a, b in zip(points, points[1:])
                        for o in obstacles)
            self.assertAlmostEqual(minimum_engel_mesafesi(points, obstacles)[0], exact)

    def test_turn(self):
        points, radius, _ = yumusat([(0, 0), (1, 0), (1, 1)], .9)
        self.assertAlmostEqual(radius, .9/math.sqrt(2))
        self.assertEqual(points[-1], (1, 1))

    def test_bad_sample_count(self):
        with self.assertRaises(ValueError):
            yumusat([(0, 0), (1, 0)], .6, ornek=0)

    def test_wide(self):
        initial, selected = compare()
        self.assertLess(initial["ust_m"], 55)
        self.assertGreater(selected["alt_m"], 55)
        self.assertAlmostEqual(selected["poligon_m"], 150)
        self.assertAlmostEqual(selected["length_m"]-initial["length_m"], 320.877, places=3)

    def test_narrow(self):
        sweep = adaylari_ara(MAPS[NARROW], 50)
        self.assertIsNone(sweep["secilen"])
        v = min(sweep["sinirdakiler"], key=lambda row: row["uzunluk"])
        report = measure(NARROW, v["rota"], v["d"])
        self.assertLess(report["alt_m"], 50)
        self.assertGreater(report["ust_m"], 50)
