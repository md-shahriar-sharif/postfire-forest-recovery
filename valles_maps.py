"""Makes the two Valles Caldera maps in figures/.

    pip install rasterio matplotlib
    python valles_maps.py
Landsat comes from Google's public bucket and elevation from the AWS terrain tiles. No account is needed.
"""
import math, os, re, urllib.request, warnings
from concurrent.futures import ThreadPoolExecutor
import matplotlib.pyplot as plt, numpy as np, rasterio
from matplotlib.colors import LinearSegmentedColormap, LightSource
from matplotlib.patches import Circle, Rectangle
from rasterio.merge import merge
from rasterio.transform import from_origin
from rasterio.warp import Resampling, reproject, transform
from rasterio.windows import Window
from scipy.ndimage import binary_opening
from tower_data import BUCKET, STUDIES, list_scenes

warnings.simplefilter("ignore", RuntimeWarning)         # empty pixels in a median
UTM, SIZE = "EPSG:32613", 730                           # 730 pixels of 30 m
LEFT, TOP = 347805, 3983265
TOWERS = {"Burned tower": (35.8884, -106.5321), "Unburned tower": (35.8642, -106.5967)}
# name: years, months, satellite. The burn map starts in July 2011, after the Las Conchas fire next door.
PERIODS = {"before": ((2008, 2010), (6, 9), "LT05"), "after": ((2014, 2014), (6, 9), "LC08"),
           "latest": ((2019, 2021), (6, 9), "LC08"),
           "burn_before": ((2011, 2011), (7, 10), "LT05"), "burn_after": ((2013, 2013), (7, 10), "LC08")}
AIR = {"blue": (.165, .006), "green": (.090, .030), "red": (.048, .021), "nir": (.016, .010), "swir": (0, 0)}
INK, SAVED = "#191919", "/tmp/valles_maps.npz"


def read(job):
    period, scene = job
    name = scene.split("/")[-2]
    base = f"https://storage.googleapis.com/{BUCKET}/{scene}{name}"
    band = (dict(blue=2, green=3, red=4, nir=5, swir=7) if name.startswith("LC08")
            else dict(blue=1, green=2, red=3, nir=4, swir=7))

    def window(b):
        with rasterio.open(f"/vsicurl/{base}_B{b}.TIF") as f:
            box = Window(round((LEFT - f.transform.c) / 30), round((f.transform.f - TOP) / 30), SIZE, SIZE)
            return f.read(1, window=box, boundless=True, fill_value=1)

    qa = window("QA")
    bad = (qa & 1 == 1) | ((qa >> 4) & 1 == 1) | ((qa >> 7) & 3 == 3) | ((qa >> 9) & 3 == 3)
    if bad.mean() > 0.5:
        return None
    text = urllib.request.urlopen(base + "_MTL.txt", timeout=60).read().decode()
    value = lambda key: float(re.search(rf"\b{key} = (\S+)", text).group(1))
    sun = math.sin(math.radians(value("SUN_ELEVATION")))
    out = {}
    for color, b in band.items():
        toa = (window(b) * value(f"REFLECTANCE_MULT_BAND_{b}") + value(f"REFLECTANCE_ADD_BAND_{b}")) / sun
        air, gas = AIR[color]
        air, airmass = air * .70, 1 / sun + 1               # thinner air at this elevation
        clean = (toa / math.exp(-gas * airmass) - air * .75 * (1 + sun ** 2) / (4 * sun)) / math.exp(-air * airmass / 2)
        out[color] = np.where(bad, np.nan, clean).astype("float32")
    out["nirv"] = out["nir"] * (out["nir"] - out["red"]) / (out["nir"] + out["red"])
    out["burn"] = (out["nir"] - out["swir"]) / (out["nir"] + out["swir"])
    return period, out


def elevation():
    n = 2 ** 12
    tile = lambda lat, lon: (int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n))
    (x0, y0), (x1, y1) = tile(36.02, -106.72), tile(35.75, -106.40)
    files = [rasterio.open(f"/vsicurl/https://s3.amazonaws.com/elevation-tiles-prod/geotiff/12/{x}/{y}.tif")
             for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
    mosaic, where = merge(files)
    out = np.zeros((SIZE, SIZE), "float32")
    reproject(mosaic[0].astype("float32"), out, src_transform=where, src_crs=files[0].crs,
              dst_transform=from_origin(LEFT, TOP, 30, 30), dst_crs=UTM, resampling=Resampling.bilinear)
    return out


def load():
    if os.path.exists(SAVED):
        return dict(np.load(SAVED))
    jobs = []
    for scene in list_scenes({**STUDIES["valles"], "sensors": ["LT05", "LC08"]}):
        date = scene.split("/")[-2].split("_")[3]
        for period, (years, months, sensor) in PERIODS.items():
            if (scene.startswith(sensor) and years[0] <= int(date[:4]) <= years[1]
                    and months[0] <= int(date[4:6]) <= months[1]):
                jobs.append((period, scene))
    with ThreadPoolExecutor(16) as pool:
        images = [r for r in pool.map(read, jobs) if r]
    layers = {"elevation": elevation()}
    for period in PERIODS:                                  # the middle value of all clear images
        found = [img for p, img in images if p == period]
        print(period, len(found), "images")
        for layer in ["red", "green", "blue", "nirv", "burn"]:
            layers[f"{period}_{layer}"] = np.nanmedian([img[layer] for img in found], axis=0)
    np.savez(SAVED, **layers)
    return layers


def tower_km():
    lat, lon = zip(*TOWERS.values())
    xs, ys = transform("EPSG:4326", UTM, lon, lat)
    return {name: ((x - LEFT) / 1000, (TOP - y) / 1000) for name, x, y in zip(TOWERS, xs, ys)}


def label(ax, x, y, text, size, **kw):
    ax.text(x, y, text, fontsize=size, color=INK, fontweight="bold", va="center",
            bbox=dict(facecolor="white", edgecolor="none", alpha=.88, pad=3), zorder=6, **kw)


def scale_bar(ax, x, y, km, size):
    ax.add_patch(Rectangle((x - .3, y - .75), km + .6, 1.1, facecolor="white", alpha=.88, zorder=5))
    ax.plot([x, x + km], [y, y], color=INK, linewidth=3, solid_capstyle="butt", zorder=6)
    ax.text(x + km / 2, y - .15, f"{km} km", ha="center", va="bottom", fontsize=size, color=INK, zorder=6)


def frame(ax, box):
    ax.set_xlim(box[0], box[1])
    ax.set_ylim(box[3], box[2])
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_color("#8a8984")


KM = SIZE * .03
EXTENT = (0, KM, KM, 0)


def where_map(d, towers):
    drop = d["burn_before_burn"] - d["burn_after_burn"]
    burned = binary_opening(np.nan_to_num(drop) > .1, iterations=1)
    shade = LightSource(315, 45).hillshade(d["elevation"], vert_exag=1.5, dx=30, dy=30)
    orange = LinearSegmentedColormap.from_list("burn", ["#fbd9c4", "#eb6834", "#7a2408"])

    fig = plt.figure(figsize=(13.33, 7.5))
    ax = fig.add_axes([.03, .07, .70, .82])
    ax.imshow(shade, cmap="gray", vmin=-.25, vmax=1.05, extent=EXTENT, interpolation="bilinear")
    image = ax.imshow(np.where(burned, drop, np.nan), cmap=orange, vmin=.1, vmax=.9, alpha=.85, extent=EXTENT, interpolation="nearest")
    x, y = towers["Burned tower"]
    ax.plot(x, y, marker="^", markersize=15, color=INK, markeredgecolor="white", markeredgewidth=2, zorder=7)
    label(ax, x + .55, y, "Burned tower (US-Vcm)\n3,030 m", 11)
    x, y = towers["Unburned tower"]
    ax.plot(x, y, marker="^", markersize=15, color="#257de0", markeredgecolor="white", markeredgewidth=2, zorder=7)
    label(ax, x - .55, y, "Unburned tower (US-Vcp)\n2,500 m", 11, ha="right")
    frame(ax, (.8, 21.1, 3.6, 17.2))
    scale_bar(ax, 1.5, 16.6, 4, 11)
    ax.annotate("N", (20.3, 4.3), (20.3, 5.9), ha="center", fontsize=13, fontweight="bold", color=INK,
                arrowprops=dict(arrowstyle="-|>", color=INK, linewidth=2), zorder=6)
    fig.text(.03, .925, "Where the 2013 Thompson Ridge fire burned", fontsize=19, fontweight="bold", color=INK)

    bar = fig.colorbar(image, cax=fig.add_axes([.765, .30, .018, .26]))
    bar.set_ticks([.1, .5, .9], labels=["Low", "", "High"])
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, labelsize=11, colors=INK)
    fig.text(.765, .585, "How strongly it burned", fontsize=12, fontweight="bold", color=INK)
    fig.text(.765, .11, "Burn strength is my estimate: the drop in\nLandsat's burn index (NBR) from late 2011\nto late 2013. It isn't the official fire boundary,\nand small patches outside the main area\nmay be other changes.",
             fontsize=9.5, color="#5c5b57", va="bottom", linespacing=1.45)

    small = fig.add_axes([.765, .645, .15, .245])           # New Mexico, simplified outline
    nm = np.array([(-109.05, 37), (-103.0, 37), (-103.06, 32), (-106.62, 32), (-106.53, 31.78), (-108.21, 31.78), (-108.21, 31.33), (-109.05, 31.33), (-109.05, 37)])
    small.fill(nm[:, 0], nm[:, 1], facecolor="#eeedea", edgecolor="#8a8984", linewidth=1)
    small.plot(-106.56, 35.88, marker="s", markersize=8, color="#eb6834", markeredgecolor=INK)
    small.text(-106.2, 35.88, "This map", fontsize=10.5, va="center", color=INK)
    small.text(-106.1, 33.4, "New Mexico", fontsize=10.5, ha="center", color="#5c5b57")
    small.set_aspect(1 / math.cos(math.radians(34.5)))
    small.axis("off")
    fig.savefig("figures/valles_map_fire.png", dpi=300)
    plt.close(fig)


def change_map(d, towers, percent):
    green = LinearSegmentedColormap.from_list("green", ["#f7f4ea", "#a9d3ae", "#3f9a63", "#0b4a2b"])
    columns = [("before", "Before the fire", "2008 to 2010"), ("after", "One year after", "2014"), ("latest", "Six to eight years after", "2019 to 2021")]
    fig = plt.figure(figsize=(13.33, 7.5))
    wide, high, top = .285, .355, .490
    for i, (period, title, years) in enumerate(columns):
        left = .055 + i * (wide + .012)
        color = np.dstack([d[f"{period}_{c}"] for c in ["red", "green", "blue"]])
        for row, base in enumerate([top, top - high - .012]):
            ax = fig.add_axes([left, base, wide, high])
            if row == 0:
                ax.imshow(np.clip(color / .16, 0, 1) ** .62, extent=EXTENT, interpolation="bilinear")
            else:
                image = ax.imshow(d[f"{period}_nirv"], cmap=green, vmin=0, vmax=.2, extent=EXTENT, interpolation="bilinear")
            frame(ax, (4.6, 18.4, 6.0, 15.67))
            for name, (x, y) in towers.items():
                ax.add_patch(Circle((x, y), .25, fill=False, color="white", linewidth=4))
                ax.add_patch(Circle((x, y), .25, fill=False, color=INK, linewidth=1.8))
            if i == 0 and row == 0:
                x, y = towers["Burned tower"]
                label(ax, x - .1, y - .85, "Burned tower", 10, ha="center")
                x, y = towers["Unburned tower"]
                label(ax, x + .1, y + .85, "Unburned tower", 10, ha="center")
                scale_bar(ax, 14.8, 15.2, 3, 10)
        fig.text(left, .885, title, fontsize=14, fontweight="bold", color=INK)
        fig.text(left, .857, years, fontsize=11, color="#5c5b57")
        g, n = percent[period]
        for x, dot, text in [(left, "#1f7a4d", f"Greenness {n}%"), (left + .138, "#257de0", f"Photosynthesis {g}%")]:
            fig.add_artist(plt.Line2D([x + .005], [.091], marker="s", markersize=9, color=dot))
            fig.text(x + .014, .091, text, fontsize=12, fontweight="bold", color=INK, va="center")
    fig.text(.055, .935, "Green again, but not the same forest", fontsize=20, fontweight="bold", color=INK)
    fig.text(.045, top + high / 2, "What it looks like", rotation=90, ha="right", va="center", fontsize=12, color=INK)
    fig.text(.045, top - .012 - high / 2, "Greenness (NIRv)", rotation=90, ha="right", va="center", fontsize=12, color=INK)
    bar = fig.colorbar(image, cax=fig.add_axes([.945, top - .012 - high + .04, .012, high - .08]))
    bar.set_ticks([0, .1, .2])
    bar.outline.set_visible(False)
    bar.ax.tick_params(length=0, labelsize=10, colors=INK)
    fig.text(.055, .018, "Percentages are for the burned tower, compared with its own average in 2007 to 2012, without the unburned-tower correction. Photosynthesis is tower GPP.\n"
                         "Maps show June to September, the middle value of all clear Landsat images. Circles are 250 m around each tower.",
             fontsize=9.5, color="#5c5b57", linespacing=1.5)
    fig.savefig("figures/valles_map_change.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    layers, towers = load(), tower_km()
    where_map(layers, towers)
    # Burned tower only, from section 6 of valles_caldera_towers.ipynb ("without the unburned site")
    change_map(layers, towers, {"before": (100, 100), "after": (42, 76), "latest": (51, 115)})
