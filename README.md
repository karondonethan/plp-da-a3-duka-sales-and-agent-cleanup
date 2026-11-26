\# Duka Sales Exploration and Agent Network Clean-Up



Two analytics engagements in one repository.



\## Engagement 1 · Duka Electronics

Half-year (Jan–Jun 2026) sales exploration of 1,000 orders: inspection, derived columns, branch and product rankings, weekend vs weekday, best/worst month, a Premium online filter and an Excel cross-check.



\### Duka Executive Summary

\- Duka Electronics earned \*\*KES 71.79 million\*\* from \*\*1,000 orders\*\* between 1 January and 29 June 2026, an average of \*\*KES 71,792\*\* per order.

\- Nairobi led all branches with \*\*KES 26.11 million (36.4% of revenue)\*\* from 376 orders, almost double second-placed Mombasa at KES 14.00 million.

\- Laptops generated \*\*KES 41.5 million (57.9% of revenue)\*\* from only 639 units, while Tablets sold the most units at \*\*691\*\*.

\- Weekends delivered \*\*277 orders (27.7%)\*\* and KES 19.94 million, with an average order value (KES 71,972) almost identical to weekdays.

\- April was the best month at \*\*KES 13.52 million\*\* and June the worst at KES 10.90 million, a gap of \*\*24.0%\*\*, while \*\*83 Premium online orders\*\* from Nairobi and Mombasa contributed KES 10.22 million.



\## Engagement 2 · Mobile money agent network

Audit, clean, merge and summarise an unreliable transaction extract.



| | Rows |

|---|---|

| Raw `agent\_transactions.csv` | \*\*612\*\* |

| After cleaning (`outputs/agent\_transactions\_clean.csv`) | \*\*600\*\* |

| Removed | 12 duplicate `txn\_id` rows |



Merge: 600 rows in, 600 out (left join). 7 transactions reference unknown agent `AG099` and are kept with `county = "Unknown"`.



\## How to reproduce

&#x20;   pip install -r requirements.txt

&#x20;   python generate\_data.py

&#x20;   jupyter notebook duka\_sales\_exploration.ipynb   (Run All)

&#x20;   jupyter notebook agent\_cleanup.ipynb            (Run All)



Raw CSVs are regenerated, not committed.



\## Files

\- `generate\_data.py`: both generators, unchanged (seeds 2026 and 44)

\- `duka\_sales\_exploration.ipynb`, `agent\_cleanup.ipynb`: the two notebooks

\- `cleaning\_pipeline.py`: `clean\_agent\_data(txns, agents)` returns `(clean\_df, log)`

\- `excel/duka\_branch\_summary.xlsx`: SUMIFS, XLOOKUP and PivotTable of revenue by branch and channel

\- `outputs/`: `premium\_online\_coast\_capital.csv`, `agent\_transactions\_clean.csv`

