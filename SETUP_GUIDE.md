# PayBench TZ — Two-Part Workflow

This project now has **two separate parts**, exactly as discussed:

```
1) PayBench_Model_Training.ipynb   ← Run this FIRST in Jupyter Notebook
2) paybench_simple/                ← Then run this in PyCharm (FastAPI)
```

---

## PART 1 — Train models in Jupyter Notebook

1. Put `PayBench_Model_Training.ipynb` and `tanzania_payments_2026_enhanced.csv`
   in the **same folder**.
2. Open Jupyter Notebook, open this file.
3. Run every cell from top to bottom (Cell → Run All).
4. At the end, a new folder called `models/` will be created containing:
   - `failure_model.pkl`
   - `failure_encoders.pkl`
   - `fraud_model.pkl`
   - `fraud_encoders.pkl`
   - `pri_table.csv`
   - `model_metrics.json`

This is the ONLY place scikit-learn is used. Training happens once, here.

---

## PART 2 — Run the dashboard in PyCharm

1. Copy the **entire `models/` folder** you just created into the
   `paybench_simple/` folder (next to `main.py`).
2. Your folder should look like this:

```
paybench_simple/
├── main.py
├── requirements.txt
├── data/
│   └── tanzania_payments_2026_enhanced.csv
├── models/                  ← copied from the notebook
│   ├── failure_model.pkl
│   ├── failure_encoders.pkl
│   ├── fraud_model.pkl
│   ├── fraud_encoders.pkl
│   ├── pri_table.csv
│   └── model_metrics.json
├── templates/
│   ├── login.html
│   └── dashboard.html
└── static/
```

3. In PyCharm terminal:
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

4. Open the URL shown in the terminal (e.g. `http://127.0.0.1:8000`).

**Note:** `main.py` does NOT install or use scikit-learn. It only reads
`pri_table.csv` and `model_metrics.json` — both plain files. This avoids
all the "no module named sklearn" errors you were getting before.

---

## Login credentials (demo)

| Platform     | Password   |
|--------------|------------|
| M-Pesa       | mpesa123   |
| Tigo Pesa    | tigo123    |
| Airtel Money | airtel123  |
| Halopesa     | halo123    |
| Azam Pesa    | azam123    |
| NMB Bank     | nmb123     |
| CRDB Bank    | crdb123    |
| NBC Bank     | nbc123     |

---

## Why this is simpler

| Before | Now |
|---|---|
| Models trained inside FastAPI on every restart | Models trained once, in notebook |
| Needed scikit-learn installed in PyCharm | Only needs fastapi, uvicorn, pandas |
| Slow startup (~10-20s every reload) | Instant startup |
| Hard to debug training errors in FastAPI | Easy to debug — Jupyter shows everything |
