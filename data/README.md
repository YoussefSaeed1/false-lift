# Data

The raw files are not stored in this repo. Download them from Kaggle: [Retail Sales Data](https://www.kaggle.com/datasets/berkayalan/retail-sales-data), labelled CC0 by the uploader.

| File | Rows | Used for |
|---|---|---|
| `sales.csv` | 19,454,838 | Daily revenue per product and branch |
| `store_cities.csv` | 144 | Store type of each branch |

SHA-256 of `sales.csv`:

```
049021871734b9cf2382febd09d0397b667b65e367dab8ccd2874e8165a5384e
```

Both the Databricks job and `run_local.py` stop if the checksum is different.
