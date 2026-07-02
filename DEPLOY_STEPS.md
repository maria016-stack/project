# Deploying PayBench TZ to Render (free)

Nothing in main.py, templates, or your logic has been changed. This folder
is just the `paybench_dashboard` app, cleaned up for deployment (the large
.pkl model files were removed because main.py never loads them — it only
reads `models/pri_table.csv` and `models/model_metrics.json`, which are
still here).

## Step 1 — Push this folder to GitHub

1. Go to https://github.com and log in (or create a free account).
2. Click the **+** icon (top right) → **New repository**.
3. Name it e.g. `paybench-tz` → Public → **Create repository**.
4. On the new repo page, click **uploading an existing file**.
5. Drag in every file/folder from this deploy package (main.py,
   requirements.txt, templates/, static/, models/, data/, .gitignore).
6. Scroll down → **Commit changes**.

## Step 2 — Deploy on Render

1. Go to https://render.com and sign up (you can use your GitHub account).
2. Click **New +** → **Web Service**.
3. Connect your GitHub account, select the `paybench-tz` repo.
4. Fill in:
   - **Name:** paybench-tz
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Choose the **Free** instance type → **Create Web Service**.
6. Wait 2-5 minutes for the first build. Render gives you a public URL like:
   `https://paybench-tz.onrender.com`

That URL is your public link — put it on the System Demonstration slide.

## Notes

- Free tier "sleeps" after 15 min of no traffic. First open after sleeping
  takes ~30-60 seconds to wake up — normal, not a bug. Open it a minute or
  two before your presentation starts.
- Login credentials are unchanged (e.g. M-Pesa / mpesa123, etc.)
