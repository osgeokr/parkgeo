"""NISAR L2 GCOV: subset (one or more frames), HH/HV composite, park boundary overlay.

Usage:
  python nisar_gcov_park.py <out_prefix> <lon_min> <lat_min> <lon_max> <lat_max> <boundary.geojson> <gcov1.h5> [<gcov2.h5> ...]

Outputs (prefix = out_prefix):
  _HH_HV_dB.tif            2-band GeoTIFF, band 1 = HH gamma0 dB, band 2 = HV gamma0 dB (10 m)
  _RGB_HH_HV_ratio.png     composite R=HH, G=HV, B=HH/HV ratio (2x2 looks, 20 m)
  _RGB_HH_HV_ratio_boundary.png   same with the park boundary drawn
  _small.png versions      quarter-size previews
  _stats.csv               backscatter summary inside / outside the boundary
Frames are mosaicked on their common grid; where frames overlap the first file given wins.
Requires: h5py, numpy, pyproj, rasterio, pillow
"""
import csv, json, os, sys
import h5py
import numpy as np
import rasterio
from rasterio.transform import from_origin
from pyproj import Transformer
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
out_prefix = sys.argv[1]
lon0, lat0, lon1, lat1 = map(float, sys.argv[2:6])
boundary_path = sys.argv[6]
h5_paths = sys.argv[7:]
GRID = "/science/LSAR/GCOV/grids/frequencyA"

# ---- output grid from the first file's projection and spacing
with h5py.File(h5_paths[0], "r") as f:
    epsg = int(f[GRID]["projection"][()])
    dx = float(f[GRID]["xCoordinateSpacing"][()])
    dy = abs(float(f[GRID]["yCoordinateSpacing"][()]))
tf = Transformer.from_crs(4326, epsg, always_xy=True)
xs, ys = tf.transform([lon0, lon0, lon1, lon1], [lat0, lat1, lat0, lat1])
x_min = np.floor(min(xs) / dx) * dx + dx / 2          # pixel centres snapped to the product grid
y_max = np.ceil(max(ys) / dy) * dy - dy / 2
ncol = int(round((max(xs) - x_min) / dx)) + 1
nrow = int(round((y_max - min(ys)) / dy)) + 1
hh = np.full((nrow, ncol), np.nan, dtype="float32")
hv = np.full((nrow, ncol), np.nan, dtype="float32")
print(f"EPSG:{epsg}  output {nrow} x {ncol} px at {dx:g} m")

for path in h5_paths:
    with h5py.File(path, "r") as f:
        g = f[GRID]
        assert int(g["projection"][()]) == epsg, "frames must share one projection"
        x, y = g["xCoordinates"][:], g["yCoordinates"][:]
        off_c = int(round((x_min - x[0]) / dx))        # column of output col 0 in this file
        off_r = int(round((y[0] - y_max) / dy))        # row of output row 0 in this file
        assert abs((x_min - x[0]) / dx - off_c) < 1e-3 and abs((y[0] - y_max) / dy - off_r) < 1e-3, "grids not aligned"
        r0, r1 = max(off_r, 0), min(off_r + nrow, len(y))
        c0, c1 = max(off_c, 0), min(off_c + ncol, len(x))
        if r0 >= r1 or c0 >= c1:
            print("no overlap:", os.path.basename(path)); continue
        a_hh, a_hv = g["HHHH"][r0:r1, c0:c1], g["HVHV"][r0:r1, c0:c1]
        t_hh = hh[r0 - off_r:r1 - off_r, c0 - off_c:c1 - off_c]
        t_hv = hv[r0 - off_r:r1 - off_r, c0 - off_c:c1 - off_c]
        fill = np.isnan(t_hh) & np.isfinite(a_hh)
        t_hh[fill], t_hv[fill] = a_hh[fill], a_hv[fill]
        t0 = f["/science/LSAR/identification/zeroDopplerStartTime"][()].decode()[:19]
        print(f"{os.path.basename(path)[:44]}...  start {t0}  filled {100 * fill.sum() / hh.size:.1f}% of output")
print(f"no-data share of output: {100 * np.isnan(hh).mean():.2f}%")

def to_db(a):
    out = np.full(a.shape, np.nan, dtype="float32")
    ok = np.isfinite(a) & (a > 0)
    out[ok] = 10.0 * np.log10(a[ok])
    return out

# ---- GeoTIFF (dB)
transform = from_origin(x_min - dx / 2, y_max + dy / 2, dx, dy)
tif_path = out_prefix + "_HH_HV_dB.tif"
if os.path.exists(tif_path):
    print("GeoTIFF already exists, kept as is:", tif_path)
else:
    with rasterio.open(tif_path, "w", driver="GTiff", height=nrow, width=ncol, count=2, dtype="float32",
                       crs=f"EPSG:{epsg}", transform=transform, nodata=np.nan,
                       compress="deflate", predictor=3, tiled=True) as dst:
        dst.write(to_db(hh), 1); dst.set_band_description(1, "HH gamma0 dB")
        dst.write(to_db(hv), 2); dst.set_band_description(2, "HV gamma0 dB")

# ---- boundary rings in pixel coordinates of the 10 m grid
gj = json.load(open(boundary_path, encoding="utf-8"))
polys = []
for feat in gj["features"]:
    geom = feat["geometry"]
    polys += geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
def ring_px(ring, scale=1.0):
    lon, lat = np.array(ring)[:, 0], np.array(ring)[:, 1]
    px, py = tf.transform(lon, lat)
    return list(zip(((px - (x_min - dx / 2)) / dx / scale).tolist(), (((y_max + dy / 2) - py) / dy / scale).tolist()))

# ---- composite (2x2 looks, averaged in linear power)
n = 2
def looks(a, n):
    h, w = (a.shape[0] // n) * n, (a.shape[1] // n) * n
    return np.nanmean(a[:h, :w].reshape(h // n, n, w // n, n), axis=(1, 3))
def scale(a, lo, hi):
    return np.nan_to_num(np.clip((a - lo) / (hi - lo), 0, 1), nan=0.0)
hh2, hv2 = to_db(looks(hh, n)), to_db(looks(hv, n))
R, G = scale(hh2, -17, -2), scale(hv2, -24, -9)       # stretch set from land pixels; open water goes black
B = scale(hh2 - hv2, 2, 14) * R                        # HH/HV ratio in dB, weighted by HH to keep noisy water dark
rgb = Image.fromarray((np.dstack([R, G, B]) * 255).astype("uint8"))
def save(img, path):
    img.save(path)
    img.resize((img.width // 4, img.height // 4), Image.LANCZOS).save(path.replace(".png", "_small.png"))
save(rgb, out_prefix + "_RGB_HH_HV_ratio.png")
over = rgb.copy(); d = ImageDraw.Draw(over)
for poly in polys:
    for ring in poly:
        pts = ring_px(ring, n)
        d.line(pts + pts[:1], fill=(255, 255, 255), width=5)
        d.line(pts + pts[:1], fill=(0, 0, 0), width=1)
save(over, out_prefix + "_RGB_HH_HV_ratio_boundary.png")

# ---- inside / outside statistics (10 m pixels)
mask_img = Image.new("L", (ncol, nrow), 0); md = ImageDraw.Draw(mask_img)
for poly in polys:
    md.polygon(ring_px(poly[0]), fill=1)
    for hole in poly[1:]:
        md.polygon(ring_px(hole), fill=0)
inside = np.array(mask_img, dtype=bool)
hh_db, hv_db = to_db(hh), to_db(hv)
land = hv_db > -20                                     # rough land / water split on HV
rows = [("zone", "pixels", "area_km2", "HH_dB_p25", "HH_dB_median", "HH_dB_p75", "HV_dB_p25", "HV_dB_median", "HV_dB_p75")]
for name, m in (("park_all", inside), ("park_HV_gt_-20dB", inside & land), ("outside_HV_gt_-20dB", ~inside & land), ("outside_HV_le_-20dB", ~inside & ~land & np.isfinite(hv_db))):
    if m.sum() == 0: continue
    q = lambda a: np.round(np.nanpercentile(a[m], [25, 50, 75]), 2).tolist()
    rows.append((name, int(m.sum()), round(m.sum() * dx * dy / 1e6, 2), *q(hh_db), *q(hv_db)))
with open(out_prefix + "_stats.csv", "w", newline="", encoding="utf-8") as fcsv:
    csv.writer(fcsv).writerows(rows)
for r in rows: print(*r, sep="\t")
print("done")
