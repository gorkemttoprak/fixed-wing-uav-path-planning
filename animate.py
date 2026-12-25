"""Render two original, data-driven GIFs without a display or FFmpeg."""
import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.colors import ListedColormap
from matplotlib.patches import Polygon, Rectangle
from PIL import Image
import numpy as np

from guvenlik import nokta_kare_mesafesi
from haritalar import OLCEK_M
from study import MAPS, OUT, TWO, WIDE, LIMITS, compare, search

PAPER, INK, MUTED = "#FAF9F5", "#182D39", "#465E68"
BLUE, RUST, GRID, WALL = "#205F78", "#AB5034", "#D5DBD9", "#485960"
plt.rcParams.update({"font.size": 12, "text.color": INK, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": GRID,
                     "xtick.color": MUTED, "ytick.color": MUTED})


def label(fig, x, y, text, size=12, color=INK, *, title=False, align="left"):
    return fig.text(x, y, text, fontsize=size, color=color, ha=align, va="center",
                    fontfamily="DejaVu Serif" if title else "DejaVu Sans",
                    weight="bold" if title else "normal")


def grid(fig, left, bottom, width, scenario):
    w, h = fig.get_size_inches()
    ax = fig.add_axes([left, bottom, width, width*w/h], facecolor="#fffefa")
    ax.set(xlim=(-.5, 19.5), ylim=(-.5, 19.5))
    ax.set_xticks([0, 5, 10, 15, 19])
    ax.set_yticks([0, 5, 10, 15, 19])
    ax.tick_params(length=0, labelsize=9, pad=6)
    for c in np.arange(.5, 19, 1):
        ax.axvline(c, lw=.4, color=GRID, zorder=1)
        ax.axhline(c, lw=.4, color=GRID, zorder=1)
    for x, y in sorted(MAPS[scenario]):
        ax.add_patch(Rectangle((x-.5, y-.5), 1, 1, color=WALL, lw=0, zorder=2))
    for x, marker, color in [(0, "o", PAPER), (19, "D", INK)]:
        ax.plot(x, x, marker, ms=8, mfc=color, mec=INK, mew=1.7, zorder=5)
    return ax


def capture(fig):
    fig.canvas.draw()
    rgb = np.asarray(fig.canvas.buffer_rgba())[:, :, :3]
    # A stable palette keeps labels and graph lines from flickering.
    return Image.fromarray(rgb).quantize(palette=fig.palette, dither=Image.Dither.NONE)


def prepare(fig):
    fig.canvas.draw()
    image = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[:, :, :3])
    fig.palette = image.quantize(colors=240)


def save(fig, frames, name, interval):
    frames[0].save(OUT / name, save_all=True, append_images=frames[1:],
                   loop=0, duration=[interval]*(len(frames)-1)+[1800],
                   disposal=1, optimize=False)
    plt.close(fig)


def flight():
    base, selected = compare()
    fig = plt.figure(figsize=(11.6, 5.9), dpi=100, facecolor=PAPER)
    ax = grid(fig, .052, .09, .418, WIDE)
    label(fig, .516, .876, "Wide passage", 25, title=True)
    label(fig, .517, .804, "Smoothed routes   /   100 m per cell", 13, MUTED)
    ax.plot(*zip(*base["nokta"]), color=RUST, ls=(0, (3, 2)), lw=2.1, zorder=3)
    path = np.array(selected["nokta"])
    distances = np.r_[0, np.linalg.norm(np.diff(path, axis=0), axis=1).cumsum()] * OLCEK_M
    total = distances[-1]
    ax.plot(*path.T, color="#8BAFBB", lw=3, zorder=3)
    line, = ax.plot(*path.T, color=BLUE, lw=3, zorder=4)
    # Original top view. Nose points along +x in the local frame.
    side = [(23, 0), (19, 2.5), (6, 3), (-2, 23), (-6, 23), (-4, 3),
            (-15, 1.6), (-20, 8), (-22, 8), (-21, 0)]
    shape = np.array(side + [(x, -y) for x, y in side[-2:0:-1]]) / 22
    plane = Polygon(shape + [8, 9], closed=True, fc=INK, ec="white", lw=1.25,
                    clip_on=False, zorder=7, joinstyle="round")
    ax.add_patch(plane)
    for x, name, color, r in [(.518, "Initial A*", RUST, base), (.758, "Selected", BLUE, selected)]:
        label(fig, x, .686, name, 14, color, title=True)
        label(fig, x, .608, f'{r["length_m"]/1000:.3f} km', 20, color, title=True)
        label(fig, x, .54, f'{r["poligon_m"]:.2f} m min. clearance', 11, MUTED)
    label(fig, .518, .415, "Clearance along selected route", 14, title=True)
    graph = fig.add_axes([.562, .135, .397, .217], facecolor=PAPER)
    # Evaluate distance to the closest closed obstacle square along arc length.
    s = np.linspace(0, total, 1201)
    xy = np.column_stack([np.interp(s, distances, v) for v in path.T])
    clearance = np.array([min(nokta_kare_mesafesi(p, o) for o in MAPS[WIDE])
                          * OLCEK_M for p in xy])
    graph.set(xlim=(0, total/1000), ylim=(0, 510), yticks=[0, 150, 300, 450])
    graph.tick_params(labelsize=10, length=0, pad=5)
    graph.grid(axis="y", color=GRID, lw=.6)
    graph.fill_between(s/1000, 0, clearance, color="#DFEBEE")
    graph.plot(s/1000, clearance, color=BLUE, lw=1.8)
    graph.axhline(LIMITS[WIDE], lw=1.4, color=RUST, ls="--")
    graph.text(.17, 68, "55 m limit", color=RUST, fontsize=10, backgroundcolor=PAPER)
    label(fig, .51, .344, "m", 10, MUTED)
    label(fig, .966, .099, "km", 10, MUTED)
    cursor = graph.axvline(0, color=INK, lw=1)
    dot, = graph.plot(0, clearance[0], "o", ms=7, color=INK, mec=PAPER)
    prepare(fig)
    frames = []
    for position in np.linspace(0, total, 241):
        j = min(np.searchsorted(distances, position, side="right"), len(path)-1)
        p = np.array([np.interp(position, distances, v) for v in path.T])
        u, v = (path[j]-path[j-1]) / np.linalg.norm(path[j]-path[j-1])
        plane.set_xy(shape @ np.array([[u, v], [-v, u]]) + p)
        line.set_data(*np.vstack([path[:j], p]).T)
        cursor.set_xdata([position/1000]*2)
        dot.set_data([position/1000], [np.interp(position, s, clearance)])
        frames.append(capture(fig))
    save(fig, frames, "route.gif", 50)


def expansion():
    fig = plt.figure(figsize=(10.6, 5.85), dpi=100, facecolor=PAPER)
    panels = []
    for left, method, color, shade in [(.057, "Dijkstra", RUST, "#EBCDBF"),
                                      (.556, "A*", BLUE, "#BDDAE4")]:
        route, trace = search(TWO, method)
        ax = grid(fig, left, .137, .395, TWO)
        label(fig, left, .924, method, 20, color, title=True)
        counter = label(fig, left+.395, .922, f"{len(trace)} cells", 14, color, align="right")
        order = np.full((20, 20), np.inf)
        for i, (x, y) in enumerate(trace, start=1):
            order[y, x] = i
        image = ax.imshow(np.isfinite(order), origin="lower", zorder=0, vmin=0, vmax=1,
                          cmap=ListedColormap(["#FFFEFA", shade]), interpolation="nearest")
        line, = ax.plot(*zip(*route), color=color, lw=3, zorder=3)
        line.set_path_effects([pe.Stroke(linewidth=5, foreground="white"), pe.Normal()])
        panels.append((counter, order, image, line, len(trace)))
    label(fig, .5, .034, "Two walls     /     Equal expansion budgets     /     38 steps on both paths",
          12, MUTED, align="center")
    prepare(fig)
    frames = []
    for n in range(0, max(p[-1] for p in panels)+2, 2):
        for counter, order, image, line, count in panels:
            image.set_data(order <= n)
            line.set_visible(n >= count)
            counter.set_text(f"{min(n, count)} cells")
        frames.append(capture(fig))
    save(fig, frames, "search.gif", 40)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    flight()
    expansion()
