# Baku Clinch Checker (Streamlit, 4 Teams)

Assign finishing positions for **McLaren, Ferrari, Mercedes, Red Bull** at Baku and get a **clinch check** for the Constructors' title. No fastest-lap logic; uses standard race points 25–18–15–12–10–8–6–4–2–1.

## 1) Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run baku_clinch_app_v2.py
```

Open the URL printed by Streamlit (usually http://localhost:8501).

## 2) Deploy on Streamlit Community Cloud (fastest)

1. Push this folder to a **public GitHub repo**.
2. Go to share.streamlit.io → New app → Select your repo.
3. Set **Main file**: `baku_clinch_app_v2.py`.
4. Deploy.

## 3) Deploy on Render.com

### Option A: One-click via `render.yaml`

1. Push to GitHub.
2. On Render → **New** → **Blueprint** → point to your repo.
3. Render reads `render.yaml` and creates a **Web Service** (Python).
4. Deploy.

### Option B: Manual Web Service

- **Start Command**:
  ```
  streamlit run baku_clinch_app_v2.py --server.address 0.0.0.0 --server.port $PORT
  ```
- **Build Command**: `pip install -r requirements.txt`

## 4) Docker (portable anywhere)

```bash
docker build -t baku-clinch:latest .
docker run --rm -p 8501:8501 baku-clinch:latest
```

Visit http://localhost:8501. If serving under a subpath behind a reverse proxy, pass `--server.baseUrlPath /baku-clinch` or set `STREAMLIT_SERVER_BASEURLPATH` env var and proxy `/baku-clinch/` to container port 8501.

## 5) Reverse proxy (Nginx snippet)

```nginx
location /baku-clinch/ {
    proxy_pass http://127.0.0.1:8501/;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
    proxy_set_header Host $host;
}
```

Make sure Streamlit runs with `--server.baseUrlPath /baku-clinch` when using a subpath.

---

**Points model**: Field total at Baku is 101 (no FL). Remaining per-team maximum after Baku is 346 based on the schedule. The clinch rule checks `McLaren_after_Baku > max(rival_after_Baku + 346)` (ties don't clinch).
