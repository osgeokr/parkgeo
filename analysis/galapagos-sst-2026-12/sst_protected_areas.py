"""Daily mean SST (deg C) inside WDPCA boundaries, from ESA SST CCI v3 (0.05 deg).
Each sea cell is weighted by the share of the cell inside the boundary x cos(latitude)."""
import zipfile, io, glob, os, csv, datetime as dt
import numpy as np, netCDF4 as nc, shapefile, shapely
from shapely.geometry import shape
from shapely.ops import unary_union
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = {11753:('Galapagos','Galapagos_MR'), 4735:('Korea','Taeanhaean'), 30712:('Korea','Byeonsanbando'),
         4736:('Korea','Dadohaehaesang'), 766:('Korea','Hallyeohaesang')}
def boundary(i):
    geoms, info = [], None
    with zipfile.ZipFile(glob.glob(f'{ROOT}/data/wdpca/*_{i}_shp.zip')[0]) as z:
        for n in [x for x in z.namelist() if x.endswith('.zip')]:
            with zipfile.ZipFile(io.BytesIO(z.read(n))) as q:
                for s in [x for x in q.namelist() if x.endswith('polygons.shp')]:
                    b = s[:-4]
                    r = shapefile.Reader(shp=io.BytesIO(q.read(s)), dbf=io.BytesIO(q.read(b+'.dbf')), shx=io.BytesIO(q.read(b+'.shx')), encoding='utf-8')
                    for sr in r.iterShapeRecords():
                        geoms.append(shapely.make_valid(shape(sr.shape.__geo_interface__))); info = sr.record.as_dict()
    return unary_union(geoms), info
def weights(g, la, lo, h=0.025):
    X, Y = np.meshgrid(lo, la)
    c = shapely.box(X-h, Y-h, X+h, Y+h); shapely.prepare(g)
    f = np.zeros(X.shape); inside = shapely.contains(g, c); f[inside] = 1
    e = shapely.intersects(g, c) & ~inside
    f[e] = shapely.area(shapely.intersection(c[e], g)) / (4*h*h)
    return f * np.cos(np.deg2rad(Y)), f
if __name__ == '__main__':
    for region in ('Galapagos', 'Korea'):
        files = sorted(glob.glob(f'{ROOT}/data/cci/*{region}*.nc'))
        d = nc.Dataset(files[0]); la, lo = np.array(d['latitude'][:],float), np.array(d['longitude'][:],float)
        sea = ~np.ma.getmaskarray(d['analysed_sst'][0])
        W = {}
        for i,(r,name) in SITES.items():
            if r != region: continue
            g, info = boundary(i); w, f = weights(g, la, lo); w = np.where(sea, w, 0)
            print(i, name, 'W %.3f S %.3f E %.3f N %.3f' % g.bounds, 'cells touched', int(((f>0)&sea).sum()), 'equiv. sea cells %.1f' % f[sea].sum(), 'sea share of boundary %.2f' % (f[sea].sum()/f.sum()))
            W[name] = w/w.sum()
        rows = {}
        for fn in files:
            d = nc.Dataset(fn); T = nc.num2date(d['time'][:], d['time'].units)
            for k in range(0, len(T), 1000):
                a = np.ma.filled(d['analysed_sst'][k:k+1000].astype('f8'), 273.15) - 273.15
                u = np.ma.filled(d['analysed_sst_uncertainty'][k:k+1000].astype('f8'), 0)
                S = {n:(np.tensordot(a, w, 2), np.tensordot(u, w, 2)) for n,w in W.items()}
                for j,t in enumerate(T[k:k+1000]):
                    rows[dt.date(t.year,t.month,t.day).isoformat()] = [round(float(x[j]),4) for n in W for x in S[n]]
        with open(f'{ROOT}/analysis/results/daily_sst_{region}.csv','w',newline='') as o:
            c = csv.writer(o); c.writerow(['date']+[f'{n}_{v}' for n in W for v in ('sst_c','mean_cell_uncertainty_k')])
            for k in sorted(rows): c.writerow([k]+rows[k])
        print(region, len(rows), 'days')
