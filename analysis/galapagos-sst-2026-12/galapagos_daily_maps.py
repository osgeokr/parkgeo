"""Daily SST maps, 1 June to 12 December, for the 1991-2020 average and four El Nino years (ESA SST CCI v3).
Writes results/galapagos_daily_jun_dec.npz: int16 hundredths of a degree C, -9999 on land."""
import datetime as dt, glob, os
import netCDF4 as nc, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YEARS, N = (1982, 1997, 2015, 2026), 195
out, tot, cnt = {}, None, 0
for fn in sorted(glob.glob(f'{ROOT}/data/cci/*Galapagos*.nc')):
    d = nc.Dataset(fn); v = d['analysed_sst']; t = d['time']
    days = [x.date() if hasattr(x, 'date') else dt.date(x.year, x.month, x.day) for x in nc.num2date(t[:], t.units, only_use_cftime_datetimes=False)]
    ix = {x: i for i, x in enumerate(days)}; la, lo = np.array(d['latitude'][:]), np.array(d['longitude'][:])
    for y in range(1982, 2027):
        if dt.date(y, 6, 1) not in ix or not (y in YEARS or 1991 <= y <= 2020): continue
        i = ix[dt.date(y, 6, 1)]; assert days[i+N-1] == dt.date(y, 12, 12)
        a = np.ma.filled(v[i:i+N].astype('f8'), np.nan); a = a-273.15 if np.nanmean(a) > 100 else a
        if y in YEARS: out[f'y{y}'] = a
        if 1991 <= y <= 2020: tot = a.copy() if tot is None else tot+a; cnt += 1
out['clim'] = tot/cnt; print('years in average', cnt)
np.savez_compressed(f'{ROOT}/analysis/results/galapagos_daily_jun_dec.npz', la=la, lo=lo, **{k: np.where(np.isnan(a), -9999, np.round(a*100)).astype('i2') for k, a in out.items()})
for k, a in out.items(): print(k, a.shape, np.nanmin(a).round(2), np.nanmax(a).round(2))
