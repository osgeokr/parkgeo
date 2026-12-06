# SpeciesNet on a laptop

Output files and code behind [Google's free camera trap AI runs on an ordinary laptop, and one country code can change its answers](https://parkgeo.org/2026/12/speciesnet-camera-trap-ai-laptop-test/).

- `results/out_pc_nocountry.json`, `out_pc_true_country.json`, `out_pc_kor.json`: SpeciesNet output for the 12 test images, run three ways (no country code, the real country of each photo, `--country KOR`).
- `results/instances_true_country_pc.json`: the per-photo country list used for the second run.
- `test_images/`: the two test photos drawn in the figures.
- `parkgeo_speciesnet_figures.py`: draws the two article figures from the output files.
- `figures/`: the figures as published.

```
pip install speciesnet
python -m speciesnet.scripts.run_model --folders test_images --predictions_json out_pc_nocountry.json
python -m speciesnet.scripts.run_model --folders test_images --predictions_json out_pc_kor.json --country KOR
python parkgeo_speciesnet_figures.py results test_images fonts figures
```

Run on 6 December 2026 with speciesnet 5.0.6, model v4.0.3a, Python 3.13.13, Windows 11, Intel Core Ultra 5 225H, no GPU.

The 12 test images are in the [SpeciesNet repository](https://github.com/google/cameratrapai/tree/main/test_data). Sources and licences (all CDLA-Permissive-1.0) are listed in its `test_data/README.md`; the two photos included here are from Snapshot Serengeti.
