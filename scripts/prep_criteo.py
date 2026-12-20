"""U09: convert the Criteo attribution TSV to parquet and print basic facts. Usage: prep_criteo.py"""
import numpy as np, pandas as pd
src = "data/criteo/criteo_attribution_dataset.tsv.gz"
d = pd.read_csv(src, sep="\t", dtype={"timestamp": np.int64, "uid": np.int64, "campaign": np.int64, "conversion": np.int8, "conversion_timestamp": np.int64, "attribution": np.int8, "click": np.int8, "cost": np.float32, "cpo": np.float32,
                                      **{f"cat{i}": np.int64 for i in range(1, 10)}}, usecols=["timestamp", "uid", "campaign", "conversion", "conversion_timestamp", "attribution", "click", "cost", "cpo"] + [f"cat{i}" for i in range(1, 10)])
d.to_parquet("data/criteo/imps.parquet", index=False)
c = d[d.conversion == 1]
print("rows", len(d), "conversions", len(c), "attributed", int(d.attribution.sum()), "clicks", int(d.click.sum()), "span s", int(d.timestamp.max()), "campaigns", d.campaign.nunique())
lag = (c.conversion_timestamp - c.timestamp); print("conversion delay s quantiles", lag.quantile([.1, .5, .9, .99]).round(0).tolist())
print("cost mean", float(d.cost.mean()), "cpo mean (attributed)", float(d[d.attribution == 1].cpo.mean()))
