"""Web map tiles for the ParkGeo 3D page on GEM-15 v1.1 at Bukhansan National Park.

Usage: python parkgeo_gem15_3d_tiles.py <data dir> <out dir>

Inputs (same as parkgeo_gem15_hero.py):
  <data dir>/GEM15_DSM_Bukhansan.tif    GEM-15 v1.1 DSM, EPSG:32652, 15 m, band 1 = dsm
  <data dir>/GEM15_DTM_Bukhansan.tif    GEM-15 v1.1 DTM, same grid
  <data dir>/wdpa/*-polygons.shp        Bukhansan National Park boundary (WDPCA, WDPA ID 10932)

Outputs in <out dir>, web mercator XYZ tiles of 256 px, zoom 9 to 13 (z13 is about 15 m per px here):
  dsm/{z}/{x}/{y}.png, dtm/...    elevation in Terrarium encoding (MapLibre raster-dem)
  dsmc/, dtmc/                     the cyclic colours of the GEM-15 Earth Engine app, repeating every 100 m
  dsmh/, dtmh/                     elevation tints, green to brown to white, one ramp from 0 to 850 m (page default)
  hm/                              heightmap, DSM minus DTM, 0 to 25 m (white to dark green, under 2 m transparent)
  boundary.geojson                 park boundary in WGS 84
  mask.geojson                     everything outside the clip rectangle, to grey out the edge-repeated terrain
  meta.json                        bounds and zoom range

Elevations are sampled bilinearly from the 15 m cells. Cells with no value in the DSM take the DTM value,
and any still empty take the nearest cell, so the 3D surface has no holes; the colour tiles keep those cells
transparent so readers can see where GEM-15 has no value. Outside the clip rectangle the terrain repeats the
edge value and the colour tiles are transparent.
"""
import json, math, sys
from glob import glob
from pathlib import Path

import geopandas as gpd
import numpy as np
import tifffile
from PIL import Image
from pyproj import Transformer
from scipy import ndimage

DATA, OUT = Path(sys.argv[1]), Path(sys.argv[2])
HERE = Path(__file__).resolve().parent
ZMIN, ZMAX, TS = 9, 13, 256
R = 6378137.0
TO_UTM = Transformer.from_crs(3857, 32652, always_xy=True)
TO_LL = Transformer.from_crs(32652, 4326, always_xy=True)


def read(path):
    with tifffile.TiffFile(path) as tif:
        page = tif.pages[0]
        a = page.asarray().astype("float32")
        tie = page.tags["ModelTiepointTag"].value
        px = page.tags["ModelPixelScaleTag"].value[0]
    if a.ndim == 3:
        a = a[..., 0]
    return a, tie[3], tie[4], px


dsm, ox, oy, px = read(DATA / "GEM15_DSM_Bukhansan.tif")
dtm = read(DATA / "GEM15_DTM_Bukhansan.tif")[0]
nrow, ncol = dsm.shape
valid_dsm, valid_dtm = np.isfinite(dsm), np.isfinite(dtm)


def filled(a, b=None):
    a = a.copy()
    if b is not None:
        a[~np.isfinite(a)] = b[~np.isfinite(a)]
    bad = ~np.isfinite(a)
    if bad.any():
        idx = ndimage.distance_transform_edt(bad, return_distances=False, return_indices=True)
        a = a[tuple(idx)]
    return a


dtm_f = filled(dtm)
dsm_f = filled(dsm, dtm_f)
hm = np.where(valid_dsm & valid_dtm, dsm - dtm, np.nan)


def cycle_stops():
    stops = []
    for line in (HERE / "GEM15_Cyclic_100m_ColorMap.txt").read_text().splitlines():
        if not line or line[0] in "#I":
            continue
        v, r, g, b = line.split(",")[:4]
        if float(v) <= 100:
            stops.append((min(float(v), 100.0), (int(r), int(g), int(b))))
    return stops


CYC = cycle_stops()
GREENS = [(0, (255, 255, 255)), (12.5, (116, 196, 118)), (25, (0, 68, 27))]
TINTS = [(0, (91, 138, 82)), (100, (163, 184, 108)), (250, (230, 214, 144)), (425, (201, 162, 107)),
         (640, (156, 115, 86)), (780, (217, 207, 199)), (850, (255, 255, 255))]


def ramp(values, stops):
    out = np.zeros(values.shape + (3,), "uint8")
    vals = [s[0] for s in stops]
    for c in range(3):
        out[..., c] = np.interp(values, vals, [s[1][c] for s in stops])
    return out


def tile_pixels(z, x, y):
    """Fractional (row, col) on the 15 m grid for each pixel centre of a tile."""
    n = 2 ** z
    size = 2 * math.pi * R / n
    mx = -math.pi * R + (x + (np.arange(TS) + 0.5) / TS) * size
    my = math.pi * R - (y + (np.arange(TS) + 0.5) / TS) * size
    MX, MY = np.meshgrid(mx, my)
    ux, uy = TO_UTM.transform(MX, MY)
    return (oy - uy) / px - 0.5, (ux - ox) / px - 0.5


def sample(a, r, c, order):
    rr, cc = np.clip(r, 0, nrow - 1), np.clip(c, 0, ncol - 1)
    return ndimage.map_coordinates(a, [rr, cc], order=order, mode="nearest")


def terrarium(e):
    v = np.clip(e, -1000, 9000) + 32768.0
    rgb = np.stack([np.floor(v / 256), np.floor(v) % 256, np.floor((v - np.floor(v)) * 256)], -1)
    return Image.fromarray(rgb.astype("uint8"), "RGB")


def rgba(rgb, alpha):
    return Image.fromarray(np.dstack([rgb, alpha.astype("uint8")]), "RGBA")


def save(img, layer, z, x, y):
    p = OUT / layer / str(z) / str(x)
    p.mkdir(parents=True, exist_ok=True)
    img.save(p / f"{y}.png")


# Tile range from the clip rectangle corners.
x0, x1 = ox, ox + ncol * px
y1, y0 = oy, oy - nrow * px
lons, lats = TO_LL.transform([x0, x1, x0, x1], [y0, y0, y1, y1])
west, east, south, north = min(lons), max(lons), min(lats), max(lats)


def tx(lon, z):
    return int((lon + 180) / 360 * 2 ** z)


def ty(lat, z):
    r = math.radians(lat)
    return int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2 ** z)


count = 0
for z in range(ZMIN, ZMAX + 1):
    for x in range(tx(west, z), tx(east, z) + 1):
        for y in range(ty(north, z), ty(south, z) + 1):
            r, c = tile_pixels(z, x, y)
            inside = (r >= -0.5) & (r <= nrow - 0.5) & (c >= -0.5) & (c <= ncol - 0.5)
            save(terrarium(sample(dsm_f, r, c, 1)), "dsm", z, x, y)
            save(terrarium(sample(dtm_f, r, c, 1)), "dtm", z, x, y)
            ri = np.clip(np.rint(r), 0, nrow - 1).astype(int)
            ci = np.clip(np.rint(c), 0, ncol - 1).astype(int)
            for name, arr, ok in (("dsmc", dsm_f, valid_dsm), ("dtmc", dtm_f, valid_dtm)):
                e = sample(arr, r, c, 1)
                alpha = (inside & ok[ri, ci]) * 255
                save(rgba(ramp(np.mod(e, 100.0), CYC), alpha), name, z, x, y)
                save(rgba(ramp(np.clip(e, 0, 850), TINTS), alpha), name[:3] + "h", z, x, y)
            h = hm[ri, ci]
            hv = np.nan_to_num(h, nan=0.0)
            alpha = (inside & np.isfinite(h) & (hv >= 2)) * 255
            save(rgba(ramp(np.clip(hv, 0, 25), GREENS), alpha), "hm", z, x, y)
            count += 1

park = gpd.read_file(glob(str(DATA / "wdpa" / "*-polygons.shp"))[0]).to_crs(4326)
(OUT / "boundary.geojson").write_text(park[["geometry"]].to_json())
ring = [TO_LL.transform(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0))]
mask = {"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [
    [[-180, -85], [180, -85], [180, 85], [-180, 85], [-180, -85]], [list(c) for c in ring[::-1]]]}}
(OUT / "mask.geojson").write_text(json.dumps(mask))
(OUT / "meta.json").write_text(json.dumps(
    {"bounds": [west, south, east, north], "minzoom": ZMIN, "maxzoom": ZMAX, "tiles": count}, indent=1))
print(count, "tiles per layer", [round(v, 5) for v in (west, south, east, north)])
