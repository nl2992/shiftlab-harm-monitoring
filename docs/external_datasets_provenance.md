# External datasets: provenance (Phase 5)

User approval for downloading Gas Sensor Array Drift, UNSW-NB15 and CIC-IDS2017 was given 2026-12-15. Raw data lives under `data/raw/` (gitignored). Treated as untrusted data:
extracted into its own directory, never executed, read only as text.

## Gas Sensor Array Drift (UCI dataset 224) -- downloaded
- URL `https://archive.ics.uci.edu/static/public/224/gas+sensor+array+drift+dataset.zip`, pulled 2026-12-15T08:22Z, 9,989,262 bytes,
  SHA-256 `91e8f466f202e7a093d657673ce47311c3e90416f7df3057966058961c351fe4`; 10 files `Dataset/batch1.dat ... batch10.dat`, extracted to `data/raw/gas_sensor_drift/extracted/`.
- Facts (outcome-free): 13,910 rows; per batch 445, 1244, 1586, 161, 197, 2300, 3613, 294, 470, 3600; labels 1-6 (six gases, one class absent in some batches, batch 10 balanced at 600 each);
  128 features per row as `index:value` after a `gas;concentration` header. Collected over 36 months; batches are chronological, but the files give no per-row timestamp, so file order
  within a batch is treated as time order (an assumption).
- Licence: the UCI page lists CC BY 4.0 and also says research use only; research-only is treated as the binding restriction. Cite the source papers (Vergara et al. 2012; Rodriguez-Lujan et al. 2014).

## UNSW-NB15 -- not downloaded
Official source is a SharePoint folder (`unsw-my.sharepoint.com/...`), not a direct file URL; per-file sizes are not on the project page. Free academic use with citation of the authors' papers. Needs the folder opened in a browser;
I did not try to fetch it by script. Needed files if the user supplies them: `UNSW-NB15_1.csv` ... `_4.csv`, `UNSW-NB15_features.csv`.

## CIC-IDS2017 -- not downloaded
The official download link goes to a "CIC DATASET DOWNLOAD FORM" page (`cicresearch.ca/CICDataset/CIC-IDS-2017/`) that asks for personal details. I have not submitted it: entering the user's personal data into a
form was not part of the download approval. The full set is about 51 GB over five capture days (3-7 July 2017); only about 21 GB of disk is free, so only the `MachineLearningCSV.zip` labelled-flow CSVs are feasible.
