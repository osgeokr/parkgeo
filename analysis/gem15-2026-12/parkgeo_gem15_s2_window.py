"""Satellite panel for the GEM-15 lead figure: EOxCloudless 2025 (Sentinel-2) warped onto the Eunpyeong window.

Usage: python parkgeo_gem15_s2_window.py <capture png> <west> <south> <east> <north> <out png>

<capture png> is a browser capture of the EOxCloudless 2025 layer (WMTS s2cloudless-2025_3857, zoom 14) drawn
north up in web mercator, with no other layers, and west/south/east/north are the map bounds of that capture in
degrees (MapLibre map.getBounds()). The capture used for the article covers 126.89508 to 126.95442 E and
37.62807 to 37.65193 N at 1545 x 784 px.

The output is the window of parkgeo_gem15_hero.py (EPSG:32652, x 315,100 to 318,700 m, y 4,166,700 to
4,169,100 m) at 3 m per px, 1200 x 800 px, sampled bilinearly from the capture.
EOxCloudless 2025 by EOX IT Services GmbH (contains modified Copernicus Sentinel data 2025), CC BY-NC-SA 4.0.
"""
import math, sys

import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy import ndimage

CAP = sys.argv[1]
WEST, SOUTH, EAST, NORTH = (float(v) for v in sys.argv[2:6])
OUT = sys.argv[6]
X0, X1, Y0, Y1, RES = 315100, 318700, 4166700, 4169100, 3
W, H = (X1 - X0) // RES, (Y1 - Y0) // RES

img = np.asarray(Image.open(CAP).convert("RGB")).astype("float32")
ch, cw = img.shape[:2]
to_ll = Transformer.from_crs(32652, 4326, always_xy=True)
xs = X0 + (np.arange(W) + 0.5) * RES
ys = Y1 - (np.arange(H) + 0.5) * RES
X, Y = np.meshgrid(xs, ys)
lon, lat = to_ll.transform(X, Y)


def merc_y(lat_deg):
    return np.log(np.tan(np.pi / 4 + np.radians(lat_deg) / 2))


col = (lon - WEST) / (EAST - WEST) * cw - 0.5
row = (merc_y(NORTH) - merc_y(lat)) / (merc_y(NORTH) - merc_y(SOUTH)) * ch - 0.5
assert col.min() >= 0 and col.max() <= cw - 1 and row.min() >= 0 and row.max() <= ch - 1, "capture too small"
out = np.dstack([ndimage.map_coordinates(img[..., c], [row, col], order=1) for c in range(3)])
Image.fromarray(np.clip(out, 0, 255).astype("uint8")).save(OUT)
print("window ok", W, H)
