"""Makes the two small tables (GPP and NIRv) used by each tower notebook.

You only need this to rebuild them from the original files:
    pip install rasterio pandas
    python tower_data.py valles FOLDER_WITH_THE_AMERIFLUX_ZIPS
    python tower_data.py flagstaff FOLDER_WITH_THE_AMERIFLUX_ZIPS
Landsat images are read from Google's public bucket, so no account is needed.
That bucket stops in 2021.
"""
import glob, io, json, math, os, re, sys, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, rasterio
from rasterio.warp import transform
from rasterio.windows import Window

# latitude, longitude, air pressure compared with sea level (lower at high elevation)
STUDIES = {
    "valles": dict(
        sites={"US-Vcm": (35.8884, -106.5321, .69),     # burned in 2013
               "US-Vcp": (35.8642, -106.5967, .74)},    # unburned
        paths=["033/035", "034/035"], years=(2007, 2021), sensors=["LT05", "LE07", "LC08"]),
    "flagstaff": dict(
        sites={"US-Fwf": (35.4454, -111.7718, .77),     # burned in 1996
               "US-Fuf": (35.0890, -111.7620, .77),     # unburned
               "US-Fmf": (35.1426, -111.7273, .77)},    # thinned in September 2006
        paths=["037/035", "037/036", "038/035"], years=(2005, 2010), sensors=["LT05", "LE07"]),
}
RADII = [100, 250, 500, 1000]               # meters around each tower
BUCKET = "gcp-public-data-landsat"
HALF = 34                                   # pixels read on each side of the tower
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN="EMPTY_DIR", GDAL_HTTP_MAX_RETRY="4")


def tower_table(study, folder):
    tables = []
    for site in study["sites"]:
        path = glob.glob(f"{folder}/AMF_{site}_FLUXNET_*.zip")[0]
        with zipfile.ZipFile(path) as z:
            name = next(n for n in z.namelist() if "FLUXMET_MM" in n and "BIF" not in n)
            d = pd.read_csv(io.BytesIO(z.read(name)), na_values=-9999)
        month = d["TIMESTAMP"].astype(str)
        table = pd.DataFrame({"month": month.str[:4] + "-" + month.str[4:], "site": site,
                              "gpp": d["GPP_NT_VUT_REF"], "quality": d["NEE_VUT_REF_QC"]})
        if "GPP_DT_VUT_REF" in d:                       # US-Vcm has no daytime version
            table.insert(3, "gpp_daytime", d["GPP_DT_VUT_REF"])
        tables.append(table)
    return pd.concat(tables).dropna(subset=["gpp"]).round(4)


def list_scenes(study):
    scenes = []
    for sensor in study["sensors"]:
        for path in study["paths"]:
            token = ""
            while token is not None:
                url = (f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?delimiter=/"
                       f"&maxResults=1000&prefix={sensor}/01/{path}/" + (f"&pageToken={token}" if token else ""))
                page = json.load(urllib.request.urlopen(url, timeout=60))
                scenes += page.get("prefixes", [])
                token = page.get("nextPageToken")
    first, last = study["years"]
    year = lambda s: int(s.split("/")[-2].split("_")[3][:4])
    return [s for s in scenes if s.endswith("T1/") and first <= year(s) <= last]


def surface(toa, band, sun, pressure, landsat8):
    """Remove air scattering and gas absorption, for a clear day."""
    if landsat8:
        air, gas = {"red": (.0485, .021), "nir": (.0155, 0)}[band]
    else:
        air, gas = {"red": (.0480, .021), "nir": (.0170, .021)}[band]
    air = air * pressure
    airmass = 1 / sun + 1
    haze = air * .75 * (1 + sun ** 2) / (4 * sun)
    return (toa / math.exp(-gas * airmass) - haze) / math.exp(-air * airmass / 2)


def measure(study, scene):
    name = scene.split("/")[-2]
    landsat8 = name.startswith("LC08")
    bands = dict(green=3, red=4, nir=5, swir=6) if landsat8 else dict(green=2, red=3, nir=4, swir=5)
    base = f"https://storage.googleapis.com/{BUCKET}/{scene}{name}"
    text = urllib.request.urlopen(base + "_MTL.txt", timeout=60).read().decode()
    value = lambda key: float(re.search(rf"\b{key} = (\S+)", text).group(1))
    sun = math.sin(math.radians(value("SUN_ELEVATION")))
    files = {b: rasterio.open(f"/vsicurl/{base}_B{b}.TIF") for b in ["QA", *bands.values()]}
    rows = []
    for site, (lat, lon, pressure) in study["sites"].items():
        f = files["QA"]
        (x,), (y,) = transform("EPSG:4326", f.crs, [lon], [lat])
        row, col = f.index(x, y)
        if not (HALF < row < f.height - HALF and HALF < col < f.width - HALF):
            continue
        box = Window(col - HALF, row - HALF, 2 * HALF + 1, 2 * HALF + 1)
        qa = f.read(1, window=box)
        if (qa & 1).all():
            continue
        toa = {color: (files[b].read(1, window=box) * value(f"REFLECTANCE_MULT_BAND_{b}")
                       + value(f"REFLECTANCE_ADD_BAND_{b}")) / sun for color, b in bands.items()}
        snow_index = (toa["green"] - toa["swir"]) / (toa["green"] + toa["swir"])
        snow = ((qa >> 9) & 3 == 3) | ((snow_index > 0.4) & (toa["nir"] > 0.11))
        bad = (qa & 1 == 1) | ((qa >> 4) & 1 == 1) | ((qa >> 7) & 3 == 3) | ((qa >> 2) & 3 > 0)
        good = ~bad & ~snow
        red = surface(toa["red"], "red", sun, pressure, landsat8)
        nir = surface(toa["nir"], "nir", sun, pressure, landsat8)
        nirv = nir * (nir - red) / (nir + red)
        cx, cy = f.xy(row, col)
        yy, xx = np.mgrid[-HALF:HALF + 1, -HALF:HALF + 1] * 30
        distance = np.hypot(xx - (x - cx), yy + (y - cy))
        for radius in RADII:
            near = distance <= radius
            if good[near].mean() >= 0.5:            # at least half of the circle must be clear
                date = name.split("_")[3]
                rows.append((f"{date[:4]}-{date[4:6]}-{date[6:]}", site, name[:4], radius,
                             good[near].mean(), nirv[near & good].mean()))
    for f in files.values():
        f.close()
    return rows


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    name, folder = sys.argv[1:3]
    study = STUDIES[name]
    tower_table(study, folder).to_csv(f"data/{name}_gpp.csv", index=False)
    scenes = list_scenes(study)
    print(len(scenes), "Landsat images to check")
    with ThreadPoolExecutor(24) as pool:
        rows = [r for part in pool.map(lambda s: measure(study, s), scenes) for r in part]
    table = pd.DataFrame(rows, columns=["date", "site", "sensor", "radius", "clear", "nirv"])
    table.sort_values(["site", "radius", "date", "sensor"]).round(5).to_csv(f"data/{name}_nirv.csv", index=False)
    print(len(table), "rows saved")
