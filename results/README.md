# Simulation results

[Project overview](../README.md) · [Türkçe](../README.tr.md)

## Route geometry

![Initial and selected routes with the minimum turn radius](geometry.png)

[Route replay](route.gif) · [126 candidate pairs](candidates.csv) · [400-chord checks](validation.csv)

Each candidate pairs a grid route with a corner trim. Distances and radii are in metres. Grid coordinates are in cells. The clearance labels are DOGRULANDI (passes), YETERSIZ (below threshold) and SINIRDA / DOGRULANAMADI (unresolved). Comparisons use full precision before rounding for export.

## Search effort

![Dijkstra and A* on the two-wall grid](expansions.png)

[Search replay](search.gif) · [Route corners and cell counts](search.csv)

## Timing data

| Run | Five rounds of 200 calls per map and algorithm | Summary |
|---|---|---|
| Original project | [Round statistics](timing-rounds.csv) | [Medians and spread](timing-summary.csv) |
| Python 3.12 rerun | [Round statistics](rerun-rounds.csv) | [Medians and spread](rerun-summary.csv) |

Times are in milliseconds. Each round records summary statistics for one map and algorithm pair. The two runs use different environments. The replay does not represent wall-clock timing.
