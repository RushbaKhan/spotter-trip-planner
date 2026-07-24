# Easy Deploy Guide (Beginner Friendly)

You need **2 free websites**:
1. **Render** → runs the Python/Django backend
2. **Vercel** → runs the React frontend (what reviewers open in browser)

Both connect to your GitHub — no command-line deploy needed after setup.

---

## Part 1 — Backend on Render (15 min)

### 1. Create account
- Go to https://render.com
- Click **Get Started for Free**
- Sign up with **GitHub** (easiest)

### 2. Create web service
- Dashboard → **New +** → **Web Service**
- Connect your GitHub account if asked
- Select repo: **spotter-trip-planner**
- Click **Connect**

### 3. Fill in these settings EXACTLY

| Setting | Value |
|---------|-------|
| **Name** | `spotter-backend` (anything is fine) |
| **Region** | pick closest to you |
| **Branch** | `main` |
| **Root Directory** | `backend` |
| **Runtime** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn spotter.wsgi --bind 0.0.0.0:$PORT` |
| **Instance Type** | Free |

### 4. Add Environment Variables

Click **Advanced** → **Add Environment Variable**:

| Key | Value |
|-----|-------|
| `DJANGO_SECRET_KEY` | any long random text, e.g. `my-secret-key-abc123xyz` |
| `DEBUG` | `false` |
| `DJANGO_ALLOWED_HOSTS` | `*` |
| `CORS_ALLOW_ALL` | `true` |

### 5. Deploy
- Click **Create Web Service**
- Wait 3–5 minutes until status says **Live**
- Copy your URL — looks like:
  `https://spotter-backend-xxxx.onrender.com`

### 6. Test backend
Open in browser:
```
https://YOUR-BACKEND-URL.onrender.com/api/health/
```
You should see: `{"status":"ok"}`

---

## Part 2 — Frontend on Vercel (10 min)

### 1. Create account
- Go to https://vercel.com
- Sign up with **GitHub**

### 2. Import project
- Click **Add New…** → **Project**
- Find **spotter-trip-planner** → **Import**

### 3. Configure project

| Setting | Value |
|---------|-------|
| **Framework Preset** | Vite |
| **Root Directory** | Click **Edit** → set to `frontend` |

### 4. Add Environment Variable

| Key | Value |
|-----|-------|
| `VITE_API_BASE_URL` | your Render backend URL (NO trailing slash) |

Example:
```
https://spotter-backend-xxxx.onrender.com
```

### 5. Deploy
- Click **Deploy**
- Wait ~2 minutes
- Copy your URL — looks like:
  `https://spotter-trip-planner.vercel.app`

### 6. Test the app
- Open your Vercel URL
- Click **Plan Trip**
- Wait up to 30 seconds (free Render servers "wake up" after sleep)
- You should see map + log sheets

---

## Part 3 — What to submit

```
GitHub:  https://github.com/RushbaKhan/spotter-trip-planner
Live:    https://YOUR-APP.vercel.app
Loom:    https://www.loom.com/share/XXXXX
```

---

## Common problems

### "Repository not found" on git push
Create the empty repo on GitHub first at https://github.com/new

### Frontend loads but trip fails
- Check `VITE_API_BASE_URL` is set correctly on Vercel
- Redeploy Vercel after changing env vars (Deployments → ⋯ → Redeploy)
- Test backend health URL directly

### Very slow first request
Render free tier sleeps after 15 min idle. First click takes ~30 sec — normal.

### CORS error in browser
Set `CORS_ALLOW_ALL=true` on Render backend, then redeploy backend.

---

## No money needed
Both Render and Vercel have free tiers. No credit card required for basic use.
