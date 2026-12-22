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

## UNSW-NB15 -- downloaded by the user from the official SharePoint folder (2026-12-15)
- File `OneDrive_2_15-12-2026.zip` (copied to `data/raw/unsw_nb15/`), SHA-256 `8d68cf90bc6626d0fe9c9a9a7c396c16aa9be1120f5eda3da57938e78d7df1b7`. Extracted (PDF skipped) to `data/raw/unsw_nb15/extracted/`.
- Raw flow CSVs (no header; 49 columns from `NUSW-NB15_features.csv`, latin-1 encoded): `UNSW-NB15_1.csv` ... `_4.csv`, 2,540,044 rows (700,001 / 700,001 / 700,001 / 440,044), SHA-256 in `data/raw/unsw_nb15/csv.sha256`.
- Time: `Stime` and `Ltime` are epoch seconds. Capture spans 2015-01-22 11:49 to 19:44 UTC (file 1, and the start of file 2), then a gap to 2015-02-18 (end of file 2, files 3 and 4, to 12:21 UTC). Rows are nearly but not strictly sorted by `Stime`.
- The pre-processed training/testing split CSVs (`OneDrive_1`) have no timestamps and are not used.
- Licence: free for academic research, cite the UNSW papers.

## CIC-IDS2017 -- not downloaded
The official download link goes to a "CIC DATASET DOWNLOAD FORM" page (`cicresearch.ca/CICDataset/CIC-IDS-2017/`) that asks for personal details. I have not submitted it: entering the user's personal data into a
form was not part of the download approval. The full set is about 51 GB over five capture days (3-7 July 2017); only about 21 GB of disk is free, so only the `MachineLearningCSV.zip` labelled-flow CSVs are feasible.

## Protocol 15 additions (OpenML via sklearn.datasets.fetch_openml, pulled 2026-12-22; standing user approval for downloads; data_home `data/raw/openml_p15/`, gitignored; read only as data)
Source `https://www.openml.org/data/v1/download/<file id>` (ARFF, gzip). Streams built by `scripts/build_openml_p15.py` (output `outputs/openml_p15/`, outcome-free facts in docs/kdd_realworld_new_task_facts.json).
- bank-marketing (id 1461), file 1586218, 462,400 bytes, SHA-256 `5125d63dca41a414cdef05d9551c108f6c8e7a14360e6af08f9d9b2b2e369806`; 45,211 rows, row order = contact-date order.
- eeg-eye-state (id 1471), file 1587924, 413,947 bytes, SHA-256 `f95fb697c2c7c42be65be5c105810bde2de767cbf3b00b2490cd0e21e37ae9ae`; 14,980 rows, recording order.
- creditcard (id 1597), file 1673544, 68,511,645 bytes, SHA-256 `c9ce6a6ae0ea221709cebe33f51f5a5c08376b8ec3dff40b1ecab3cfe56dafef`; 284,807 rows ordered by `Time`; first 200,000 used.
- KDDCup99 (id 1113), file 53996, 1,911,773 bytes, SHA-256 `7cda2df998511f8f0fc33226b0407e584ca8b180d3e447b1ec9244103abb9b5c`; 494,020 rows in file order; first 200,000 used.
Disagreements per task (frozen early model vs refit reference): bank:YES 2,773 of 36,169; bank:NO 233; creditcard 160,000 events (FRAUD, LEGIT 96); kdd99:NORMAL 3,155 of 160,000, SMURF 100, NEPTUNE 35; eeg:C1 2,006 of 11,984, eeg:C2 259.
