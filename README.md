# Fixed-wing UAV path planning

[**Türkçe**](README.tr.md) · [Experiment data](results/) · [Turn geometry](results/geometry.png) · [Run locally](#run-locally)

How much extra distance does it take to clear an obstacle? In a simulated three-wall passage, the shortest grid path came too close to a wall after smoothing. A **321 m detour** increased minimum clearance from **48.99 m to 150.00 m**, meeting the 55 m requirement.

![A fixed-wing aircraft follows the blue route while a cursor tracks distance to the nearest obstacle. The dashed line shows the initial smoothed A* route.](results/route.gif)

The aircraft follows the tangent of the selected path at constant distance per frame. The plot tracks clearance along the route. Playback is accelerated and the aircraft symbol is illustrative. [Static figure](results/geometry.png)

## Which route meets both constraints?

Both routes meet the **39.73 m** turn-radius requirement. Only the alternative passes the clearance check. The solver compares smoothed lengths after it filters candidates by radius and clearance.

| Wide passage | Initial A* | Selected alternative |
|---|---:|---:|
| Grid steps before smoothing | 60 | 64 |
| Corner trim in grid units | 0.60 | 0.90 |
| Smoothed path length | 5,841.75 m | 6,162.63 m |
| Minimum turn radius | 42.43 m | 63.64 m |
| Minimum clearance, polyline estimate | 48.99 m | 150.00 m |
| Conservative lower bound | 48.98955 m | 149.99980 m |
| Clearance ≥ 55 m | Fail | Pass |

The extra **5.49%** in smoothed length reflects changes to both the route and the corner trim. It cannot be attributed to smoothing alone. [Validation records](results/validation.csv)

## How much of the map does A* explore?

On the two-wall map, both algorithms return a 38-step path. A* expands **240 fewer cells (66.3%)**. The replay advances by two expansions per frame until each search reaches its goal. It compares search effort independently of processor speed.

![Two-wall search replay showing Dijkstra expanding 362 cells and A* expanding 122.](results/search.gif)

| 20 × 20 grid | Steps, both | Dijkstra cells | A* cells | Reduction |
|---|---:|---:|---:|---:|
| Open | 38 | 400 | 39 | 90.3% |
| Two walls | 38 | 362 | 122 | 66.3% |
| Narrow zigzag | 64 | 343 | 268 | 21.9% |
| Wide zigzag | 60 | 349 | 267 | 23.5% |

Each cell has up to four neighbors. A move costs one unit. The count includes the start and the goal. Equal-length routes can pass through different cells, as shown by the [corner coordinates](results/search.csv).

### Runtime across five rounds

Each round shuffles the eight map and algorithm pairs, warms up each pair with 15 calls and measures 200 calls to the search function. Each benchmark contains **8,000 timed searches**. Values below are medians of the five round medians, in milliseconds.

| Map | Original Dijkstra | Original A* | Rerun Dijkstra | Rerun A* |
|---|---:|---:|---:|---:|
| Open | 0.6906 | 0.0820 | 0.3019 | 0.0364 |
| Two walls | 0.6426 | 0.2744 | 0.2899 | 0.1198 |
| Narrow zigzag | 0.6073 | 0.5967 | 0.2762 | 0.2680 |
| Wide zigzag | 0.5933 | 0.5831 | 0.2790 | 0.2771 |

The open and two-wall cases show a clear timing advantage for A*. The gaps shrink on the zigzag maps. In the wide rerun the gap was 0.0019 ms, smaller than the round-to-round standard deviation for either method. Compare within each run because the environments differ. Timing excludes smoothing, clearance checks and rendering.

[Original measurements](results/timing-rounds.csv) · [Original summary](results/timing-summary.csv) · [Rerun measurements](results/rerun-rounds.csv) · [Rerun summary](results/rerun-summary.csv)

## Mathematical model

### Grid search

For a node $n=(x,y)$ with cost $g(n)$ from the start and goal $(x_g,y_g)$, A* uses Manhattan distance. Dijkstra uses $h=0$.

$$
f(n)=g(n)+h(n),\qquad h(n)=|x-x_g|+|y-y_g|
$$

The priority queue breaks ties by smaller $h$, then smaller $g$, then coordinates. The heuristic is admissible here because each step can reduce the Manhattan distance by at most one.

### Corner smoothing

For each right-angle corner $P_1$, trim a distance $d$ along the incoming and outgoing segments to obtain $P_0$ and $P_2$. Reject overlapping trims. The quadratic Bézier curve is

$$
B(t)=(1-t)^2P_0+2t(1-t)P_1+t^2P_2,\quad 0\leq t\leq1.
$$

With scale $S=100$ m per grid unit, the smallest radius occurs at $t=1/2$. The reference radius comes from a coordinated level turn at $V=15$ m/s and bank limit $\phi=30^\circ$.

$$
R_{\min}=\frac{Sd}{\sqrt{2}},\qquad
R_{\rm required}=\frac{V^2}{9.81\tan\phi}\approx39.73\text{ m}.
$$

For $d=0.90$, the modeled minimum radius is 63.64 m. Tangent direction is continuous at joins, but curvature can jump.

### Clearance and numerical uncertainty

Obstacles are closed unit squares. The code measures the minimum distance $c_N$ between all polyline segments and obstacle squares, including intersections. For $N$ equal parameter intervals per turn, quadratic interpolation bounds the chord error. Distance to a fixed obstacle set changes by at most that error.

$$
\varepsilon_N=\frac{S\sqrt{2}\,d}{4N^2},\qquad
\max(0,c_N-\varepsilon_N)\leq c_{\min}\leq c_N+\varepsilon_N.
$$

A candidate passes when its lower bound reaches the threshold and its radius meets the reference. An upper bound below the threshold rules it out. Otherwise clearance remains unresolved.

| Passage | Threshold | Distinct grid routes | Radius-qualified pairs | Pass | Unresolved | Below threshold |
|---|---:|---:|---:|---:|---:|---:|
| Narrow | 50 m | 7 | 49 | 0 | 21 | 28 |
| Wide | 55 m | 11 | 77 | 21 | 0 | 56 |

The sweep adds heading-dependent turn and proximity costs using 48 weight combinations. It deduplicates routes, including the two baseline searches, and tries eight trim values from 0.55 to 0.90. Each row of the [candidate table](results/candidates.csv) represents one route and trim pair after filtering. The shortest passing pair at $N=100$ is checked again at $N=400$.

In the narrow passage, the shortest borderline candidate still spans **49.99980–50.00020 m** at $N=400$. This leaves the 50 m threshold unresolved. A limited sweep cannot establish global optimality or rule out other feasible paths.

## Run locally

Tested with Python 3.12. Use a virtual environment if desired.

```bash
git clone https://github.com/gorkemttoprak/fixed-wing-uav-path-planning.git
cd fixed-wing-uav-path-planning
python -m pip install -r requirements.txt
python study.py
python -m unittest -v
```

| Command | Output |
|---|---|
| `python main.py` | Interactive Turkish simulator. Enter `4`, `3`, `0.60`, `55` for the wide-passage comparison. |
| `python study.py` | Rebuild the search, candidate and validation CSVs in `results/`. |
| `python animate.py` | Rebuild both GIFs using the solver outputs. |
| `python tekrarlanabilir_performans.py` | Run a fresh benchmark and write timestamped files to `ciktilar/`. |
| `python testler.py` and `python son_kontrol.py` | Run the original geometry and scenario checks. |

## Scope

This is a mechatronics capstone simulation of a point moving in a two-dimensional map. Speed, bank and scale are scenario assumptions. The model omits wind, terrain, aircraft dimensions, roll dynamics, tracking error and navigation uncertainty. The results describe the simulated geometry and do not establish real-world flight safety.
