# Render Deployment Guide — OKARS Inference Backend

Deploy the FastAPI inference service to Render (no Docker required).

## Prerequisites

1. GitHub: Push all code to your repo
2. Render account: https://render.com
3. Frontend URL: Note your Vercel frontend URL (e.g., `https://autoprix.vercel.app`)

## Steps

### 1. Push code to GitHub

```bash
git add .
git commit -m "chore: add Render deployment files"
git push origin main
```

### 2. Create a Web Service on Render

- Go to https://dashboard.render.com
- Click **New +** → **Web Service**
- Select "Build and deploy from a Git repository"
- Connect your GitHub account and select this repo
- Choose branch: `main`

### 3. Configure the Web Service

Fill in these fields:

| Field | Value |
|-------|-------|
| **Name** | `okars-inference` (or similar) |
| **Environment** | `Python 3` |
| **Build Command** | `pip install -r inference/requirements.txt` |
| **Start Command** | (leave blank — Render detects Procfile) |
| **Plan** | Free (or Paid if you need better performance) |

### 4. Add Environment Variables

Render will read environment variables from the web service dashboard. Click **Environment** and add:

| Key | Value |
|-----|-------|
| `FRONTEND_URL` | Your Vercel frontend URL, e.g. `https://autoprix.vercel.app` |

Do **not** commit `.env` — Render reads from the dashboard.

### 5. Deploy

- Click **Deploy**
- Wait for build to complete (2–3 min)
- Render will show you the service URL, e.g. `https://okars-inference.onrender.com`

### 6. Test the deployment

```bash
curl -X GET https://okars-inference.onrender.com/health
```

Expected response:
```json
{"status": "ok", "model_version": "1.0.0"}
```

Then test prediction:

```bash
curl -X POST https://okars-inference.onrender.com/estimate \
  -H "Content-Type: application/json" \
  -d '{
    "make": "Renault",
    "model": "Clio 4",
    "year": 2019,
    "km": 45000,
    "fuel": "essence",
    "transmission": "manuelle",
    "wilaya": "الجزائر"
  }'
```

Expected response:
```json
{
  "p10": 1250000,
  "p50": 1500000,
  "p90": 1750000,
  "currency": "DZD",
  "model_version": "1.0.0",
  "confidence": "high",
  "mdape": 8.2
}
```

### 7. Update your Vercel frontend

Update your frontend's API base URL to point to Render:

```javascript
// Before (localhost)
const API_BASE = "http://localhost:8000";

// After (Render)
const API_BASE = "https://okars-inference.onrender.com";
```

Then redeploy your frontend on Vercel.

## Troubleshooting

### Build fails: "no such file or directory: Procfile"

Procfile must be in the repo root. Verify:
```bash
ls -la Procfile
```

### Build fails: "ModuleNotFoundError: inference"

The Render build command expects `inference/requirements.txt`. Verify the file exists:
```bash
ls -la inference/requirements.txt
```

### CORS errors in browser

Check that `FRONTEND_URL` env var matches your Vercel domain exactly (include protocol):
```
✓ https://autoprix.vercel.app
✓ https://my-app-abc123.vercel.app
✗ autoprix.vercel.app (missing https://)
✗ https://autoprix.vercel.app/ (trailing slash)
```

### "Models not found" error

The `models/` directory must contain:
- `lgbm_q10.pkl`
- `lgbm_q50.pkl`
- `lgbm_q90.pkl`
- `metadata.json`
- `cat_levels.json`

Verify they're committed to git and not in `.gitignore`.

## Updating the deployment

After code changes:

1. Push to `main`:
   ```bash
   git push origin main
   ```

2. Render auto-redeploys (check **Deploys** tab on dashboard)

3. Or manually trigger by clicking **Manual Deploy** in Render dashboard

## Cost

- **Free tier**: 750 hours/month (enough for ~1 service running continuously)
- **Paid tier**: $12/month for always-on service
- See https://render.com/pricing

## Performance notes

- Models load at startup (takes ~3 sec on free tier)
- Predictions typically respond in <100ms
- Free tier may have spin-down after 15 min of inactivity (first request will be slow)
- Consider upgrading to Paid tier if you expect consistent traffic

---

Last updated: 2026-05-01
